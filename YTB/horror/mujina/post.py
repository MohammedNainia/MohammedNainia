"""Haru #13 "Mujina" (paper cut-out, Yami Shibai style): picture from art/anim.py, sound and captions here.
    python post.py                ->  mujina_1080x1920.mp4 (+ _small)
    python post.py --mix          only the sound (mix.wav)
    python post.py --frames 0,44  check frames with captions in check/
Voices: voice/*.wav laid out by voice/layout.json (voice/build_layout.py). Haru (Samara X) and the seller (Professor).
No music. The moat water, the wind in the willow, the girl crying (sfx/cry1.mp3, Samara X with crying tags: the same
voice as Haru, which is the point) that stops dead at n6, paper slaps on the two reveals, running feet and breath, the
pot bubbling and the ladle at the stall, the lantern creaking and dying, birds at dawn.
-18 LUFS, peaks under -3 dBTP. The last shot cuts back to frame 0."""
import os, sys, json, wave, subprocess, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); VO = os.path.join(HERE, 'voice')
sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import st, en, wt

FF = imageio_ffmpeg.get_ffmpeg_exe()
SB = os.path.join(HERE, '..', 'sector_b13', 'sfx'); TF = os.path.join(HERE, '..', 'tooth_fairy', 'sfx_preview'); MY = os.path.join(HERE, 'sfx')
OUT, MIX = os.path.join(HERE, 'mujina_1080x1920.mp4'), os.path.join(HERE, 'mix.wav')
LAYL = json.load(open(os.path.join(VO, 'layout.json'))); LAY = {l['name']: l for l in LAYL}
WORDS = json.load(open(os.path.join(VO, 'words.json')))
W, H, FPS = 1080, 1920, 24
DUR = LAY['END']['start']
SR = 48000; N = int(DUR * SR)
args = sys.argv[1:]
rng = np.random.default_rng(1313)


def db(x): return 10 ** (x / 20)
def lowp(x, f, o=2): return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x)
def highp(x, f, o=2): return sosfilt(butter(o, f, 'highpass', fs=SR, output='sos'), x)
def band(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def tt(sec): return np.arange(int(sec * SR)) / SR


def load(p, af=None):
    cmd = [FF, '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)


def rms_norm(x, ref=db(-20)):
    a = np.abs(x); act = a[a > a.max() * 0.05] if a.max() > 0 else a
    r = np.sqrt(np.mean(act ** 2)) if len(act) else 1.0
    return x * ref / max(r, 1e-9)


def fade(x, fin=0.05, fout=0.2):
    x = x.copy(); a, b = int(fin * SR), int(fout * SR)
    if a: x[:a] *= np.linspace(0, 1, min(a, len(x)))[:len(x[:a])]
    if b: x[-b:] *= np.linspace(1, 0, min(b, len(x)))[-len(x[-b:]):]
    return x


def bed(path, a, b, af=None, fi=0.3, fo=0.3):
    x = load(path, af); L = int((b - a) * SR)
    y = np.resize(x, L) if len(x) < L else x[:L]
    return fade(rms_norm(y), fi, fo)


def clip(path, af=None, sec=None):
    x = load(path, af)
    if sec: x = x[:int(sec * SR)]
    return fade(rms_norm(x), 0.005, 0.08)


V = np.zeros(N); A = np.zeros(N); FX = np.zeros(N)


def put(bus, sig, at, gain_db=0.0):
    i = int(at * SR); n = min(len(sig), N - i)
    if n > 0 and i >= 0: bus[i:i + n] += sig[:n] * db(gain_db)


def cut(sig, sec, fo=0.0):
    y = sig[:int(sec * SR)].copy()
    if fo: y = fade(y, 0, fo)
    return y


# ---------------------------------------------------------------- made here
def water(sec):
    """the moat lapping at the stone: slow swells of low noise with small wet clicks"""
    s = tt(sec); n = rng.standard_normal(len(s))
    sw = 0.55 + 0.45 * np.sin(2 * np.pi * 0.23 * s) * np.sin(2 * np.pi * 0.071 * s + 1)
    lap = lowp(n, 500) * sw ** 2
    clicks = (rng.random(len(s)) < 0.0012).astype(float) * rng.uniform(0.2, 1, len(s))
    return fade(rms_norm(lap + band(clicks, 600, 2500) * 3), 0.4, 0.4)


def slap():
    """a sheet of card slapped down"""
    s = tt(0.4); n = rng.standard_normal(len(s))
    x = band(n, 300, 4000) * np.exp(-s / 0.025) + 0.6 * lowp(n, 200) * np.exp(-s / 0.08)
    return fade(rms_norm(x), 0.0005, 0.1)


def bubbles(sec):
    s = tt(sec); x = np.zeros(len(s))
    t = 0.0
    while t < sec - 0.2:
        L = int(rng.uniform(0.02, 0.06) * SR); u = np.arange(L) / SR; f0 = rng.uniform(300, 900)
        b = np.sin(2 * np.pi * (f0 + 2000 * u) * u) * np.exp(-u / (L / SR / 3))
        i = int(t * SR); x[i:i + L] += b[:len(x) - i] * rng.uniform(0.2, 1); t += rng.exponential(0.07)
    x += 0.2 * lowp(rng.standard_normal(len(s)), 300)
    return fade(rms_norm(x), 0.3, 0.3)


def clink():
    s = tt(0.5); x = sum(np.sin(2 * np.pi * f * s) * np.exp(-s / d) for f, d in ((1800, 0.08), (2950, 0.05), (4100, 0.03)))
    return fade(rms_norm(x), 0.001, 0.1)


def creak(sec=1.2):
    s = tt(sec); f = 60 + 25 * np.sin(np.pi * s / sec)
    pulses = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.97).astype(float)
    return fade(rms_norm(band(pulses + 0.1 * rng.standard_normal(len(s)), 300, 2000) * np.sin(np.pi * s / sec)), 0.05, 0.2)


def footsteps(sec, rate=4.2):
    x = np.zeros(int(sec * SR)); t = 0.05
    while t < sec - 0.1:
        s = tt(0.12); k = band(rng.standard_normal(len(s)), 120, 2500) * np.exp(-s / 0.025) + np.sin(2 * np.pi * 70 * s) * np.exp(-s / 0.03)
        i = int(t * SR); x[i:i + len(k)] += k[:len(x) - i] * rng.uniform(0.6, 1); t += 1 / rate * rng.uniform(0.92, 1.08)
    return fade(rms_norm(x), 0.01, 0.1)


def whoosh_out(sec=0.5):
    s = tt(sec); x = band(rng.standard_normal(len(s)), 200, 1500) * np.exp(-s / 0.12)
    return fade(rms_norm(x), 0.002, 0.1)


# ---------------------------------------------------------------- the voices
for l in LAYL:
    if l['name'] == 'END': continue
    w = wave.open(os.path.join(VO, l['audio'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    put(V, rms_norm(x) * (db(-1) if l['name'].startswith('s') else 1), l['offset'])

# ---------------------------------------------------------------- the moat (night), the slope, the run
NIGHT_END = st('n10') - 0.2; STOP = wt('stopped', 'n6') + 0.15
put(A, water(NIGHT_END), 0.0, -24)
put(A, bed(os.path.join(SB, 'wind.mp3'), 0, NIGHT_END, 'lowpass=f=2500'), 0.0, -32)
cry = load(os.path.join(MY, 'cry1.mp3'), 'highpass=f=120,lowpass=f=6000')
cry_girl = rms_norm(np.resize(cry, int(STOP * SR)))
put(FX, np.concatenate([fade(cry_girl[:int(2.4 * SR)], 0.01, 0.4)]), 0.0, -18)               # frame 0: the sound inside 0.5 s
put(FX, fade(cry_girl[int(2.4 * SR):int(st('n2') * SR)], 0.8, 0.8), 2.4, -38)                 # far off up the slope
seg = cry_girl[int(st('n3') * SR) - int(0.3 * SR):]
put(FX, cut(fade(seg, 0.3, 0), STOP - st('n3') + 0.3), st('n3') - 0.3, -20)                   # ...and it stops dead
put(A, water(4.0), STOP, -20)                                                                 # two seconds of nothing but water
put(FX, slap(), st('n8'), -8)
put(FX, clip(os.path.join(TF, '02_drone.mp3'), 'lowpass=f=500', sec=14.0), st('n7') - 0.5, -32)
put(FX, footsteps(en('n9') - st('n9') + 0.6), st('n9') - 0.1, -17)
put(FX, bed(os.path.join(SB, 'breath.mp3'), 0, en('n9') - st('n9') + 0.8, 'highpass=f=200'), st('n9'), -28)
for a, d in ((st('n9') + 0.9, 0.25), (wt('dark', 'n9') - 0.05, 0.35)):                        # the black between: a gap in the feet
    i, j = int(a * SR), int((a + d) * SR); FX[i:j] *= 0.15

# ---------------------------------------------------------------- the stall
S0, S1 = st('n10') - 0.4, en('n14')
put(A, bed(os.path.join(SB, 'wind.mp3'), S0, S1, 'lowpass=f=1500'), S0, -36)
put(FX, bubbles(S1 - S0), S0, -30)
for k in range(10):                                                                           # the ladle on the pot while he stirs
    t0 = st('n10') + 1.0 + k * 0.75
    if t0 < wt('put', 'n13'): put(FX, clink(), t0 + rng.uniform(-0.1, 0.1), -36)
put(FX, clink(), wt('put', 'n13') + 0.3, -24)                                                 # he puts it down
put(FX, creak(1.6), st('n11') + 0.3, -30); put(FX, creak(1.2), st('n12') + 0.5, -28)
put(FX, bed(os.path.join(SB, 'breath.mp3'), 0, 2.8, 'highpass=f=200'), st('n11'), -32)
put(FX, clip(os.path.join(TF, '02_drone.mp3'), 'lowpass=f=500', sec=9.0), st('n13') - 0.3, -30)
put(FX, slap(), wt('smooth', 'n14'), -10)
put(FX, whoosh_out(), en('n14') - 0.05, -22)
i = int(en('n14') * SR); j = int((en('n14') + 0.5) * SR); A[i:j] = 0; FX[i:j] = 0                # the lantern dies: nothing

# ---------------------------------------------------------------- dawn, and back to the start
D0 = en('n14') + 0.5
put(A, water(DUR - D0), D0, -27)
put(A, bed(os.path.join(SB, 'birds.mp3'), D0, DUR, 'lowpass=f=5000', fi=1.5), D0, -33)
cry_h = load(os.path.join(MY, 'cry1.mp3'), 'highpass=f=150,lowpass=f=5000')
put(FX, fade(rms_norm(np.resize(cry_h, int((wt('hurt', 'n16') - D0) * SR))), 0.6, 0.4), D0, -26)
put(FX, footsteps(1.6, 2.2), st('n16') - 0.9, -30)                                            # the boy walking up

# ---------------------------------------------------------------- the scares: hits on every sudden move (own bus, ducked hard under the voice)
STG = np.zeros(N)


def boom(sec=3.0):
    """a sub hit: a falling sine and a burst of low noise"""
    s = tt(sec); f = 38 + 60 * np.exp(-s / 0.08)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s / 0.9) + 0.5 * lowp(rng.standard_normal(len(s)), 300) * np.exp(-s / 0.15)
    x += 0.35 * band(rng.standard_normal(len(s)), 800, 6000) * np.exp(-s / 0.03)
    x = np.tanh(3 * x / np.abs(x).max())                                       # harmonics a phone speaker can play
    return fade(rms_norm(x), 0.0005, 0.5)


def shriek(sec=2.2, base=1050):
    """the string stab: a close, beating cluster with vibrato, fast attack"""
    s = tt(sec); x = np.zeros(len(s))
    for k, df in enumerate((0, 63, 118, 171, 240)):
        f = (base + df) * (1 + 0.012 * np.sin(2 * np.pi * (5.5 + k * 0.7) * s))
        ph = np.cumsum(f) / SR
        x += sum(np.sin(2 * np.pi * h * ph) / h for h in (1, 2, 3, 4))
    x = band(x, 500, 7000) * (1 - np.exp(-s / 0.01)) * np.exp(-s / 0.7)
    return fade(rms_norm(x), 0.001, 0.4)


def braam(sec=3.0):
    """a low brassy swell, for the big reveals"""
    s = tt(sec); f = 55 * (1 - 0.03 * s / sec); ph = np.cumsum(f) / SR
    x = sum(np.sign(np.sin(2 * np.pi * h * ph)) / h ** 1.2 for h in (1, 2, 3, 5))
    x = lowp(x, 900) * (1 - np.exp(-s / 0.04)) * np.exp(-s / 1.2)
    return fade(rms_norm(x), 0.002, 0.6)


def swish(sec=0.18, lo=1500, hi=9000):
    """a paper card flicked into place"""
    s = tt(sec); x = band(rng.standard_normal(len(s)), lo, hi) * np.sin(np.pi * s / sec) ** 3
    return fade(rms_norm(x), 0.001, 0.02)


def flick():
    """a card snapping: the sharp crack of each held step in a turn"""
    s = tt(0.15); x = band(rng.standard_normal(len(s)), 2000, 9000) * np.exp(-s / 0.008) + 0.5 * band(rng.standard_normal(len(s)), 200, 1200) * np.exp(-s / 0.02)
    return fade(rms_norm(x), 0.0002, 0.03)


def riser(sec, top=1.0):
    """noise and a climbing tone that swell and stop dead"""
    s = tt(sec); e = (s / sec) ** 2.5
    f = 180 + 900 * (s / sec) ** 2; tone = np.sin(2 * np.pi * np.cumsum(f) / SR)
    x = (band(rng.standard_normal(len(s)), 400, 6000) * 0.8 + tone * 0.4) * e
    y = rms_norm(x) * top; y[-int(0.004 * SR):] *= np.linspace(1, 0, int(0.004 * SR)); return y


def thump():
    s = tt(0.5); x = np.sin(2 * np.pi * (50 + 40 * np.exp(-s / 0.03)) * s) * np.exp(-s / 0.12)
    return fade(rms_norm(x), 0.0005, 0.1)


def heartbeat(n, bpm=96):
    x = np.zeros(int((n * 60 / bpm + 0.6) * SR))
    for k in range(n):
        for d, g in ((0, 1.0), (0.22, 0.6)):
            i = int((k * 60 / bpm + d) * SR); b = thump() * g; x[i:i + len(b)] += b[:len(x) - i]
    return x


# frame 0: something in the first half second
put(STG, boom(2.5), 0.02, 0); put(STG, shriek(0.9, 1300), 0.02, -10)
# cuts and the details
put(STG, swish(0.35, 300, 4000), 2.35, -16)
for t0 in (st('n4') - 0.2, wt('her', 'n4'), wt('she', 'n4', 1)): put(STG, swish(), t0 - 0.03, -18)
# her hand lands, the crying stops dead, then two seconds of water: something builds under it
put(STG, thump(), wt('shoulder', 'n6'), -14)
put(STG, riser(st('n7') - (STOP + 0.4), 0.6), STOP + 0.4, -18)
# the sleeve drops in three steps; the turn in three snaps; the hand dragging down
for k in range(3): put(STG, swish(0.2, 800, 6000), wt('lowered', 'n7') + k * 0.3, -16)
for k in range(3): put(STG, flick(), wt('turned', 'n7') + k * 0.36, -4)
put(STG, shriek(1.4, 1500), wt('turned', 'n7') + 0.72, -20)                                   # a face, a hand over it
for k in range(7): put(STG, swish(0.22, 300, 2500), wt('wiped', 'n7') + k * (en('n7') + 0.2 - wt('wiped', 'n7')) / 7, -19)
# THE FIRST REVEAL: the gap before "No eyes" is silent but for this
put(STG, riser(0.7, 1.0), st('n8') - 0.75, -2)
put(STG, cut(boom(3.5), 1.3, 0.8), st('n8') - 0.05, 6)
put(STG, cut(shriek(2.6, 1050), 1.3, 0.8), st('n8') - 0.05, 2)
put(STG, cut(braam(3.5), 1.3, 0.8), st('n8') - 0.05, -6)
for w_ in ('nose', 'mouth'): put(STG, thump(), wt(w_, 'n8') - 0.02, -10)                    # the stepped zooms
# the run: a heartbeat, hits on the cuts to black and back
put(STG, heartbeat(9, 110), st('n9') - 0.1, -12)
for a, d in ((st('n9') + 0.9, 0.25), (wt('dark', 'n9') - 0.05, 0.35)):
    put(STG, swish(0.25, 300, 3000), a - 0.2, -12); put(STG, thump(), a + d, -8)
# the light, the stall
put(STG, riser(1.2, 0.4), st('n10') - 1.3, -22)
put(STG, flick(), st('s1') - 0.1, -16); put(STG, flick(), st('n12') - 0.1, -16)
# he turns: three snaps, and his hand over his face
t0 = st('s2') - 0.95
for k in range(3): put(STG, flick(), t0 + k * 0.35, -2)
put(STG, shriek(1.6, 900), t0 + 0.7, -14)
for k in range(6): put(STG, swish(0.22, 300, 2500), wt('wiped', 'n14') + k * (wt('smooth', 'n14') - wt('wiped', 'n14')) / 6, -18)
# THE SECOND REVEAL: smooth; then the lantern dies on the biggest hit, cut dead into the black
put(STG, thump(), wt('smooth', 'n14') - 0.02, -6)
put(STG, cut(boom(3.0), 0.5, 0.05), en('n14') - 0.02, 2)
put(STG, cut(shriek(1.5, 1250), 0.5, 0.05), en('n14') - 0.02, -2)
put(STG, cut(braam(2.0), 0.5, 0.05), en('n14') - 0.02, -4)
# dawn: the boy stops; the sleeve comes down; a riser into the loop (frame 0 hits again)
put(STG, thump(), wt('stopped', 'n16') + 0.2, -14)
put(STG, riser(DUR - wt('lowered', 'n16') + 0.2, 1.0), wt('lowered', 'n16') - 0.2, 0)
for k in range(2): put(STG, swish(0.25, 600, 5000), wt('lowered', 'n16') + k * 0.25, -14)

# ---------------------------------------------------------------- ducking and the final mix
env = uniform_filter1d(maximum_filter1d(np.abs(V), int(0.05 * SR)), int(0.25 * SR))
vo = np.clip(env / (env.max() * 0.08 + 1e-9), 0, 1)
duck = db(-5) ** vo
duck_stg = uniform_filter1d(db(-11) ** vo, int(0.06 * SR))                                   # the scares never cover her words
mix = V + A * duck + FX * (0.6 + 0.4 * duck) + STG * duck_stg
mix *= db(-3) / np.max(np.abs(V))                                                              # level set by the voice; the limiter takes the hits
w = int(0.005 * SR)
g = np.minimum(1.0, db(-4) / np.maximum(maximum_filter1d(np.abs(mix), 2 * w), 1e-9))
g = uniform_filter1d(minimum_filter1d(g, 2 * w), w); mix *= g
import scipy.io.wavfile as wf
wf.write(MIX, SR, (np.stack([mix, mix], 1) * 32767).astype(np.int16)); print('wrote', MIX)
if '--mix' in args: sys.exit()


def finish_audio(video_src):
    """loudnorm the mix to -18 LUFS and put it on the picture (video stream copied, not re-encoded)"""
    m = subprocess.run([FF, '-hide_banner', '-i', MIX, '-af', 'loudnorm=I=-18:TP=-3:LRA=15:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(re.findall(r'\{[^{}]*\}', m)[-1]); print('measured', j['input_i'], 'LUFS, peak', j['input_tp'], 'dBTP')
    ln = (f"loudnorm=I=-18:TP=-3:LRA=15:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run([FF, '-y', '-v', 'error', '-i', video_src, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', ln,
                    '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], check=True)
    small = OUT.replace('.mp4', '_small.mp4')
    subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-c:a', 'copy', '-movflags', '+faststart', small], check=True)
    m = subprocess.run([FF, '-hide_banner', '-i', OUT, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(re.findall(r'\{[^{}]*\}', m)[-1]); print('final', j['input_i'], 'LUFS, peak', j['input_tp'], 'dBTP')
    print('saved', OUT, small)


if '--remux' in args:                                                                          # new sound on the picture already rendered
    src = OUT.replace('.mp4', '.prev.mp4'); os.replace(OUT, src)
    finish_audio(src); os.remove(src); sys.exit()

# ---------------------------------------------------------------- picture: the hook and the captions
f_hook = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 82); f_cap = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 66)
f_other = ImageFont.truetype('C:/Windows/Fonts/arialbi.ttf', 66)
HOOK = ["I ran from the girl", "with no face.", "The man I ran to", "was worse."]
HOOK_END = st('n1') + 2.4
CHUNKS, i = [], 0
while i < len(WORDS):
    n = min(3, len(WORDS) - i) if len(WORDS) - i != 4 else 2
    for k in range(n - 1):
        if WORDS[i + k][0][-1:] in ',.?!:' or WORDS[i + k][3] != WORDS[i + k + 1][3]: n = k + 1; break
    CHUNKS.append(WORDS[i:i + n]); i += n


def overlay(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    ha = 1.0 if t < HOOK_END else max(0.0, 1 - (t - HOOK_END) / 0.3)
    if ha > 0:
        for k, line in enumerate(HOOK):
            d.text((W // 2, 230 + k * 100), line, font=f_hook, fill=(255, 255, 255, int(255 * ha)), stroke_width=8,
                   stroke_fill=(0, 0, 0, int(235 * ha)), anchor='mm')
    for ch in CHUNKS:
        if ch[0][1] - 0.05 <= t <= ch[-1][2] + 0.25:
            other = ch[0][3]
            d.text((W // 2, 1500), ' '.join(w for w, _, _, _ in ch), font=f_other if other else f_cap,
                   fill=(255, 150, 200) if other else (255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 235), anchor='mm')
            break
    return im


def picture(t): return overlay(anim.frame(t), t)


if '--frames' in args:
    os.makedirs(os.path.join(HERE, 'check'), exist_ok=True)
    for s in args[args.index('--frames') + 1].split(','):
        picture(float(s)).save(os.path.join(HERE, 'check', f'check_{float(s):05.1f}.png'))
    sys.exit()

enc = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', OUT + '.v.mp4'], stdin=subprocess.PIPE)
NF = int(DUR * FPS)
for f in range(NF):
    enc.stdin.write(np.asarray(picture(f / FPS), np.uint8).tobytes())
    if f % 240 == 0: print('frame', f, '/', NF, flush=True)
enc.stdin.close(); enc.wait()
m = subprocess.run([FF, '-hide_banner', '-i', MIX, '-af', 'loudnorm=I=-18:TP=-3:LRA=15:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(re.findall(r'\{[^{}]*\}', m)[-1]); print('measured', j['input_i'], 'LUFS, peak', j['input_tp'], 'dBTP')
ln = (f"loudnorm=I=-18:TP=-3:LRA=15:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run([FF, '-y', '-v', 'error', '-i', OUT + '.v.mp4', '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', ln,
                '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], check=True)
os.remove(OUT + '.v.mp4')
small = OUT.replace('.mp4', '_small.mp4')
subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-c:a', 'copy', '-movflags', '+faststart', small], check=True)
m = subprocess.run([FF, '-hide_banner', '-i', OUT, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(re.findall(r'\{[^{}]*\}', m)[-1]); print('final', j['input_i'], 'LUFS, peak', j['input_tp'], 'dBTP')
print('saved', OUT, small)
