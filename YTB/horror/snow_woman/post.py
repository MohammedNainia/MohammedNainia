"""Haru #14 "The Snow Woman" (paper cut-out, Yami Shibai style): picture from art/anim.py, sound and captions here.
    py post.py                ->  snow_woman_1080x1920.mp4 (+ _small)
    py post.py --mix          only the sound (mix.wav)
    py post.py --remux        new mix on the picture already rendered
    py post.py --frames 0,44  check frames with captions in check/
Voices: voice/*.wav laid out by voice/layout.json. Haru (Samara X); the snow woman and Mio (Gloom, the same voice).
No music. The blizzard, the dying fire, frost crackling over Dad's face, the city and the wind through Mio's open
window, then nothing at all once she shuts it. Scare hits on their own bus, ducked hard under the voice, loud in the gaps.
-18 LUFS, peaks under -3 dBTP. The last shot pulls back to frame 0."""
import os, sys, json, wave, subprocess, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); VO = os.path.join(HERE, 'voice')
sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import st, en, wt, SWAP

FF = imageio_ffmpeg.get_ffmpeg_exe()
SB = os.path.join(HERE, '..', 'sector_b13', 'sfx'); TF = os.path.join(HERE, '..', 'tooth_fairy', 'sfx_preview')
OUT, MIX = os.path.join(HERE, 'snow_woman_1080x1920.mp4'), os.path.join(HERE, 'mix.wav')
LAYL = json.load(open(os.path.join(VO, 'layout.json'))); LAY = {l['name']: l for l in LAYL}
WORDS = json.load(open(os.path.join(VO, 'words.json')))
W, H, FPS = 1080, 1920, 24
DUR = LAY['END']['start']
SR = 48000; N = int(DUR * SR)
args = sys.argv[1:]
rng = np.random.default_rng(1414)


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


V = np.zeros(N); A = np.zeros(N); FX = np.zeros(N); STG = np.zeros(N)


def put(bus, sig, at, gain_db=0.0):
    i = int(at * SR); n = min(len(sig), N - i)
    if n > 0 and i >= 0: bus[i:i + n] += sig[:n] * db(gain_db)


def cut(sig, sec, fo=0.0):
    y = sig[:int(sec * SR)].copy()
    if fo: y = fade(y, 0, fo)
    return y


# ---------------------------------------------------------------- made here
def blizzard(sec, howl=1.0):
    """wind: low roar plus a whistling howl that rises and falls"""
    s = tt(sec); n = rng.standard_normal(len(s))
    g = 0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * s) * np.sin(2 * np.pi * 0.05 * s + 2)
    roar = lowp(n, 400) * g
    f = 500 + 300 * np.sin(2 * np.pi * 0.11 * s) + 120 * np.sin(2 * np.pi * 0.37 * s)
    whistle = band(n, 300, 2400) * (0.5 + 0.5 * np.sin(np.cumsum(2 * np.pi * f / SR) * 0.002)) * g ** 3
    return fade(rms_norm(roar + howl * 0.5 * whistle), 0.6, 0.6)


def crackle(sec, rate=0.0006):
    """a fire nearly out: sparse pops and a low hiss"""
    s = tt(sec); pops = (rng.random(len(s)) < rate).astype(float) * rng.uniform(0.2, 1, len(s))
    return fade(rms_norm(band(pops, 800, 5000) * 3 + 0.15 * lowp(rng.standard_normal(len(s)), 250)), 0.3, 0.3)


def ice(sec):
    """frost forming: thin glassy ticks that thicken into a crackle"""
    s = tt(sec); p = 0.0002 + 0.004 * (s / sec) ** 2
    ticks = (rng.random(len(s)) < p).astype(float) * rng.uniform(0.3, 1, len(s))
    x = band(ticks, 3000, 11000) * 4 + 0.2 * band(rng.standard_normal(len(s)), 4000, 10000) * (s / sec)
    return fade(rms_norm(x), 0.05, 0.2)


def breath(sec=1.0):
    """a long, cold out-breath"""
    s = tt(sec); return fade(rms_norm(band(rng.standard_normal(len(s)), 300, 3500) * np.sin(np.pi * s / sec) ** 1.5), 0.05, 0.2)


def city(sec):
    s = tt(sec); x = lowp(rng.standard_normal(len(s)), 180) + 0.3 * band(rng.standard_normal(len(s)), 400, 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.09 * s))
    return fade(rms_norm(x), 0.5, 0.05)


def slam():
    """a sash window banged shut: wood thump, glass rattle"""
    s = tt(0.8); n = rng.standard_normal(len(s))
    x = np.sin(2 * np.pi * (70 + 60 * np.exp(-s / 0.02)) * s) * np.exp(-s / 0.1) + band(n, 200, 3000) * np.exp(-s / 0.03)
    x += 0.4 * sum(np.sin(2 * np.pi * f * s) for f in (2300, 3400, 4700)) * np.exp(-s / 0.18) * (1 + np.sin(2 * np.pi * 31 * s)) / 2
    return fade(rms_norm(x), 0.0005, 0.2)


def boom(sec=3.0):
    s = tt(sec); f = 38 + 60 * np.exp(-s / 0.08)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s / 0.9) + 0.5 * lowp(rng.standard_normal(len(s)), 300) * np.exp(-s / 0.15)
    x += 0.35 * band(rng.standard_normal(len(s)), 800, 6000) * np.exp(-s / 0.03)
    x = np.tanh(3 * x / np.abs(x).max())
    return fade(rms_norm(x), 0.0005, 0.5)


def shriek(sec=2.2, base=1050):
    s = tt(sec); x = np.zeros(len(s))
    for k, df in enumerate((0, 63, 118, 171, 240)):
        f = (base + df) * (1 + 0.012 * np.sin(2 * np.pi * (5.5 + k * 0.7) * s))
        ph = np.cumsum(f) / SR
        x += sum(np.sin(2 * np.pi * h * ph) / h for h in (1, 2, 3, 4))
    x = band(x, 500, 7000) * (1 - np.exp(-s / 0.01)) * np.exp(-s / 0.7)
    return fade(rms_norm(x), 0.001, 0.4)


def braam(sec=3.0):
    s = tt(sec); f = 55 * (1 - 0.03 * s / sec); ph = np.cumsum(f) / SR
    x = sum(np.sign(np.sin(2 * np.pi * h * ph)) / h ** 1.2 for h in (1, 2, 3, 5))
    x = lowp(x, 900) * (1 - np.exp(-s / 0.04)) * np.exp(-s / 1.2)
    return fade(rms_norm(x), 0.002, 0.6)


def swish(sec=0.18, lo=1500, hi=9000):
    s = tt(sec); x = band(rng.standard_normal(len(s)), lo, hi) * np.sin(np.pi * s / sec) ** 3
    return fade(rms_norm(x), 0.001, 0.02)


def flick():
    s = tt(0.15); x = band(rng.standard_normal(len(s)), 2000, 9000) * np.exp(-s / 0.008) + 0.5 * band(rng.standard_normal(len(s)), 200, 1200) * np.exp(-s / 0.02)
    return fade(rms_norm(x), 0.0002, 0.03)


def riser(sec, top=1.0):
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


# ---------------------------------------------------------------- the voices
for l in LAYL:
    if l['name'] == 'END': continue
    w = wave.open(os.path.join(VO, l['audio'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    put(V, rms_norm(x) * (db(-1) if l['name'][0] in 'wm' else 1), l['offset'])

# ---------------------------------------------------------------- beds
T_STORM, T_HUT, T_LOOK, T_YEARS = st('n2') - 0.2, st('n3') - 0.2, st('n5') - 0.3, st('n6') - 0.6
T_FLAT, T_SHUT, T_END = st('n7') - 0.2, wt('window', 'n9') - 0.15, st('n10') - 0.3
put(A, bed(os.path.join(SB, 'wind.mp3'), 0, T_STORM, 'lowpass=f=1800'), 0, -34)                   # her room: wind outside
put(A, blizzard(T_HUT - T_STORM + 0.6), T_STORM - 0.2, -18)                                         # the mountain
put(A, cut(blizzard(T_LOOK - T_HUT + 0.4, 0.4), T_LOOK - T_HUT + 0.4, 0.4), T_HUT, -34)             # muffled through the hut walls
put(A, crackle(wt('his', 'n4') - T_HUT), T_HUT, -30)
put(A, blizzard(T_YEARS - T_LOOK, 1.4), T_LOOK, -24)                                               # her: the storm is her
put(A, bed(os.path.join(SB, 'wind.mp3'), T_YEARS, T_FLAT, 'lowpass=f=1500'), T_YEARS, -38)
put(A, city(T_SHUT - T_FLAT), T_FLAT, -32)
put(A, bed(os.path.join(SB, 'wind.mp3'), T_FLAT, T_SHUT, 'highpass=f=300'), T_FLAT, -30)          # wind through the open window
i = int(T_SHUT * SR); A[i:i + int(0.02 * SR)] *= np.linspace(1, 0, int(0.02 * SR)); A[i + int(0.02 * SR):int(T_END * SR)] = 0   # shut: nothing
put(A, bed(os.path.join(SB, 'wind.mp3'), T_END, DUR, 'lowpass=f=1800', fi=1.5), T_END, -34)       # snowing in her room

# ---------------------------------------------------------------- spot effects
put(FX, ice(en('n4') + 0.4 - wt('his', 'n4')), wt('his', 'n4'), -20)
put(FX, breath(1.1), wt('breathed', 'n4') - 0.1, -22)
put(FX, clip(os.path.join(TF, '02_drone.mp3'), 'lowpass=f=500', sec=9.0), st('w1') - 0.4, -30)
put(FX, slam(), T_SHUT, -10)
put(FX, breath(0.9), SWAP + 0.1, -24)
put(FX, clip(os.path.join(TF, '02_drone.mp3'), 'lowpass=f=400', sec=DUR - T_END), T_END, -32)

# ---------------------------------------------------------------- the scares (own bus, ducked hard under the voice)
put(STG, boom(2.5), 0.02, 0); put(STG, shriek(0.9, 1300), 0.02, -10)                               # frame 0
put(STG, swish(0.35, 300, 4000), T_STORM - 0.05, -14)
put(STG, swish(0.3, 300, 3000), T_HUT - 0.05, -16)
w0 = st('n4') - 0.2                                                                                # she is there: three snaps
for k in range(3): put(STG, flick(), w0 + k * 0.2, -6)
put(STG, shriek(1.4, 900), w0 + 0.6, -18)
put(STG, cut(braam(2.5), 1.6, 0.8), wt('his', 'n4') - 0.03, -8); put(STG, thump(), wt('his', 'n4') - 0.02, -8)
# THE FIRST REVEAL: her eyes open in a blank face
tl = wt('looked', 'n5') + 0.25
put(STG, riser(tl - (en('n4') + 0.05), 0.8), en('n4') + 0.05, -4)
put(STG, cut(boom(3.0), 1.4, 0.8), tl, 4); put(STG, cut(shriek(2.4, 1150), 1.4, 0.8), tl, 0); put(STG, cut(braam(3.0), 1.4, 0.8), tl, -6)
put(STG, swish(0.4, 200, 2500), T_YEARS, -14)
put(STG, flick(), T_FLAT, -16); put(STG, flick(), st('n8') - 0.2, -18); put(STG, flick(), st('n9') - 0.2, -14)
# she shuts the window: the slam is the hit
put(STG, swish(0.3, 400, 3000), T_SHUT - 0.35, -10); put(STG, cut(boom(2.0), 0.9, 0.5), T_SHUT, 0)
# THE SECOND REVEAL: "You promised." Then Mio's eyes are hers
put(STG, heartbeat(2, 70), en('n9') + 0.1, -10)
put(STG, cut(boom(3.5), 1.3, 0.8), SWAP, 6); put(STG, cut(shriek(2.6, 1050), 1.2, 0.8), SWAP, 2); put(STG, cut(braam(3.5), 1.3, 0.8), SWAP, -6)
put(STG, heartbeat(8, 64), st('n10') + 0.4, -12)                                                  # in bed, waiting
put(STG, riser(DUR - (en('n10') + 0.1), 1.0), en('n10') + 0.1, 0)                                 # into the loop: frame 0 hits again

# ---------------------------------------------------------------- ducking and the final mix
env = uniform_filter1d(maximum_filter1d(np.abs(V), int(0.05 * SR)), int(0.25 * SR))
vo = np.clip(env / (env.max() * 0.08 + 1e-9), 0, 1)
duck = db(-5) ** vo
duck_stg = uniform_filter1d(db(-11) ** vo, int(0.06 * SR))
mix = V + A * duck + FX * (0.6 + 0.4 * duck) + STG * duck_stg
mix *= db(-3) / np.max(np.abs(V))
w = int(0.005 * SR)
g = np.minimum(1.0, db(-4) / np.maximum(maximum_filter1d(np.abs(mix), 2 * w), 1e-9))
g = uniform_filter1d(minimum_filter1d(g, 2 * w), w); mix *= g
import scipy.io.wavfile as wf
wf.write(MIX, SR, (np.stack([mix, mix], 1) * 32767).astype(np.int16)); print('wrote', MIX)
if '--mix' in args: sys.exit()


def finish_audio(video_src):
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


if '--remux' in args:
    src = OUT.replace('.mp4', '.prev.mp4'); os.replace(OUT, src)
    finish_audio(src); os.remove(src); sys.exit()

# ---------------------------------------------------------------- picture: the hook and the captions
f_hook = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 82); f_cap = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 66)
f_other = ImageFont.truetype('C:/Windows/Fonts/arialbi.ttf', 66)
HOOK = ["She let me live,", "on one condition.", "Last night,", "I broke it."]
HOOK_END = en('n1') + 0.6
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
    if t < HOOK_END: return im                                      # the hook is on screen: no captions under it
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
finish_audio(OUT + '.v.mp4'); os.remove(OUT + '.v.mp4')
