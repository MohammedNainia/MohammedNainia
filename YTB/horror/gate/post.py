"""Haru #18 "Don't Walk to the Gate", after SCP-001 "The Gate Guardian" (Dr Clef's proposal, SCP Wiki, CC BY-SA 3.0), our own design.
    py post.py                 ->  gate_en_1080x1920.mp4 (+ _small)
    py post.py --mix           only the sound (mix_en.wav)
    py post.py --frames 0,44   check frames with captions in check/
Voices: Haru (Samara X), the Guardian (dark male, pitched and doubled; pink italic captions), Artlist.
Sound: desert wind, a held choir chord for him, his two words land with a boom, the sweep of fire, the white burn,
room tone at home, birds in the garden behind the gate, hooves of light. -18 LUFS, peaks under -3 dBTP."""
import os, sys, json, wave, subprocess, re
LANG = 'en'
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); VO = os.path.join(HERE, 'voice')
sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import st, en, at, T_STAMP, T_TOWER, T_SWEEP, T_HEAD, T_BURN, T_FLASH, T_BLACK

FF = imageio_ffmpeg.get_ffmpeg_exe()
SB = os.path.join(HERE, '..', 'sector_b13', 'sfx'); TF = os.path.join(HERE, '..', 'tooth_fairy', 'sfx_preview')
OUT, MIX = os.path.join(HERE, 'gate_en_1080x1920.mp4'), os.path.join(HERE, 'mix_en.wav')
LAYL = json.load(open(os.path.join(VO, 'layout_en.json'))); LAY = {l['name']: l for l in LAYL}
WORDS = json.load(open(os.path.join(VO, 'words_en.json'), encoding='utf-8'))
W, H, FPS = 1080, 1920, 24
DUR = LAY['END']['start']
SR = 48000; N = int(DUR * SR)
args = sys.argv[1:]
rng = np.random.default_rng(1818)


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


def bed(path, sec, af=None, fi=0.3, fo=0.3):
    x = load(path, af); L = int(sec * SR)
    return fade(rms_norm(np.resize(x, L) if len(x) < L else x[:L]), fi, fo)


def cut(sig, sec, fo=0.0):
    y = sig[:int(sec * SR)].copy()
    return fade(y, 0, fo) if fo else y


V = np.zeros(N); A = np.zeros(N); FX = np.zeros(N); STG = np.zeros(N)


def put(bus, sig, at_, gain_db=0.0):
    i = int(at_ * SR); n = min(len(sig), N - i)
    if n > 0 and i >= 0: bus[i:i + n] += sig[:n] * db(gain_db)


# ---------------------------------------------------------------- made here
def boom(sec=3.0):
    s = tt(sec); f = 38 + 60 * np.exp(-s / 0.08)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s / 0.9) + 0.5 * lowp(rng.standard_normal(len(s)), 300) * np.exp(-s / 0.15)
    x += 0.35 * band(rng.standard_normal(len(s)), 800, 6000) * np.exp(-s / 0.03)
    return fade(rms_norm(np.tanh(3 * x / np.abs(x).max())), 0.0005, 0.5)


def braam(sec=3.0, f0=55):
    s = tt(sec); ph = np.cumsum(f0 * (1 - 0.03 * s / sec)) / SR
    x = sum(np.sign(np.sin(2 * np.pi * h * ph)) / h ** 1.2 for h in (1, 2, 3, 5))
    return fade(rms_norm(lowp(x, 900) * (1 - np.exp(-s / 0.04)) * np.exp(-s / 1.2)), 0.002, 0.6)


def choir(sec, root=110, bright=0.5):
    """a held chord of many slightly detuned voices, 'ah', slowly breathing: him"""
    s = tt(sec); x = np.zeros(len(s))
    for ratio in (1, 1.5, 2, 2.4, 3):                                # root, fifth, octave, a minor third above, twelfth
        for d in (-0.6, 0, 0.7):
            f = root * ratio + d * ratio * 0.7; vib = 1 + 0.004 * np.sin(2 * np.pi * (4.6 + d) * s + ratio)
            ph = np.cumsum(f * vib) / SR
            x += sum(np.sin(2 * np.pi * h * ph) * (bright ** (h - 1)) / h for h in (1, 2, 3, 4)) / ratio
    x = band(x, 120, 3200) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.25 * s))
    return fade(rms_norm(x), 1.2, 1.0)


def swish(sec=0.3, lo=500, hi=6000):
    s = tt(sec); return fade(rms_norm(band(rng.standard_normal(len(s)), lo, hi) * np.sin(np.pi * s / sec) ** 3), 0.001, 0.02)


def riser(sec, top=1.0):
    s = tt(sec); e = (s / sec) ** 2.5; f = 180 + 900 * (s / sec) ** 2
    x = (band(rng.standard_normal(len(s)), 400, 6000) * 0.8 + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4) * e
    y = rms_norm(x) * top; y[-int(0.004 * SR):] *= np.linspace(1, 0, int(0.004 * SR)); return y


def thump():
    s = tt(0.5); return fade(rms_norm(np.sin(2 * np.pi * (50 + 40 * np.exp(-s / 0.03)) * s) * np.exp(-s / 0.12)), 0.0005, 0.1)


def heartbeat(n, bpm=96):
    x = np.zeros(int((n * 60 / bpm + 0.6) * SR))
    for k in range(n):
        for d, g in ((0, 1.0), (0.22, 0.6)):
            i = int((k * 60 / bpm + d) * SR); b = thump() * g; x[i:i + len(b)] += b[:len(x) - i]
    return x


def stamp():
    """a rubber stamp slammed on a desk: a dull thud and a paper slap"""
    s = tt(0.5); n = rng.standard_normal(len(s))
    x = np.sin(2 * np.pi * (90 + 60 * np.exp(-s / 0.02)) * s) * np.exp(-s / 0.07) + band(n, 1200, 6000) * np.exp(-s / 0.02) * 0.8
    return fade(rms_norm(x), 0.0003, 0.1)


def whoosh_fire(sec=1.6):
    """the sweep: a huge rushing whoosh with fire roaring after it"""
    s = tt(sec); n = rng.standard_normal(len(s))
    w = band(n, 200, 4000) * np.exp(-((s - 0.12) / 0.09) ** 2) * 2
    roar = lowp(n, 700) * np.exp(-s / 0.6) * (1 + 0.5 * (rng.random(len(s)) < 0.01))
    return fade(rms_norm(w + roar), 0.01, 0.4)


def tinnitus(sec, f=3600):
    s = tt(sec); return fade(rms_norm(np.sin(2 * np.pi * f * s) * (s / sec) ** 1.5), 0.3, 0.05)


def gallop(sec, bpm0=90, bpm1=200):
    """hooves of light coming closer: soft triplet thuds, faster and nearer"""
    x = np.zeros(int(sec * SR)); t = 0.0
    while t < sec - 0.3:
        k = t / sec; per = 60 / lerp_(bpm0, bpm1, k)
        for d in (0, per * 0.22, per * 0.44):
            i = int((t + d) * SR); b = thump() * lerp_(0.25, 1.0, k); x[i:i + len(b)] += b[:len(x) - i]
        t += per
    return lowp(x, 900)


def lerp_(a, b, x): return a + (b - a) * x


def sand(sec):
    """sand trickling out of a shoe: sparse grains"""
    s = tt(sec); g = (rng.random(len(s)) < 0.004).astype(float)
    return fade(rms_norm(band(g, 2500, 9000) + band(rng.standard_normal(len(s)), 3000, 8000) * 0.05), 0.2, 0.4)


# ---------------------------------------------------------------- the voices
for l in LAYL:
    if l['name'] == 'END': continue
    w = wave.open(os.path.join(VO, LANG, l['audio'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    put(V, rms_norm(x) * (1.15 if l['name'] in ('n4', 'n8') else 1.0), l['offset'])

# ---------------------------------------------------------------- the sound
T_HOME = st('n9') - 0.6
put(A, bed(os.path.join(SB, 'wind.mp3'), T_HOME - 0.2), 0, -24)                                         # the desert, all the way to the burn
put(A, bed(os.path.join(SB, 'steps.mp3'), st('n2') - 0.3, 'lowpass=f=1500'), 0, -32)                   # many feet in the sand
put(A, bed(os.path.join(TF, '01_room_tone.mp3'), st('n10') - 0.3 - T_HOME), T_HOME, -30)                 # home
put(A, bed(os.path.join(SB, 'wind.mp3'), st('n11') - st('n10') + 0.2), st('n10') - 0.3, -24)
put(A, bed(os.path.join(SB, 'birds.mp3'), T_BLACK - st('n11') + 0.3, 'highpass=f=300'), st('n11') - 0.3, -22)   # the garden

put(STG, choir(st('n2') - 0.1, 110, 0.5), 0.0, -14)                                                    # him: the chord
put(STG, choir(T_TOWER - st('n2') + 6, 110, 0.4) * 0.6, T_TOWER, -26)
put(STG, choir(st('n5') - st('n4') + 0.4, 98, 0.6), st('n4') - 0.3, -12)
put(STG, choir(st('n9') - st('n8') - 0.2, 104, 0.7), st('n8') - 0.4, -10)
put(STG, choir(T_FLASH - st('n11') + 0.3, 82, 0.6), st('n11') - 0.3, -16)                              # the chord again, lower: not him

put(STG, boom(2.5), 0.02, -4); put(STG, cut(braam(3.0, 49), 1.4, 0.6), 0.02, -10)                        # frame 0
put(FX, stamp(), T_STAMP, -4); put(STG, cut(boom(2.0), 0.9, 0.5), T_STAMP, -10)
for k in range(3): put(FX, swish(0.3), st('n3') - 0.25 + k * 1.8, -14)                                   # the photos
put(STG, cut(boom(3.0), 1.6, 0.7), st('n4') - 0.02, 4); put(STG, cut(braam(3.0, 41), 1.8, 0.8), st('n4'), -2)   # PREPARE
put(STG, riser(T_SWEEP - st('n5') + 0.4, 0.7), st('n5') - 0.4, -10)                                       # the man running
put(FX, bed(os.path.join(SB, 'steps.mp3'), T_SWEEP - st('n5') + 0.4, 'lowpass=f=2500'), st('n5') - 0.4, -18)
put(FX, whoosh_fire(1.8), T_SWEEP - 0.1, 0); put(STG, cut(boom(3.0), 2.2, 0.8), T_SWEEP, 4)                 # the sweep
put(FX, bed(os.path.join(SB, 'torch.mp3'), st('n7') - T_SWEEP - 0.3), T_SWEEP + 0.3, -22)                    # the scorch burning
put(STG, heartbeat(9, 92), st('n6'), -12)
put(FX, tinnitus(en('n7') - T_HEAD + 0.3), T_HEAD, -26)                                                    # inside her head
put(STG, cut(boom(3.0), 1.6, 0.7), st('n8') - 0.02, 5); put(STG, cut(braam(3.0, 37), 1.6, 0.8), st('n8'), 0)  # FORGET
put(STG, riser(en('n8') + 0.15 - T_BURN + 0.3, 1.0), T_BURN - 0.3, -6)                                     # the white burn
i0 = int((en('n8') + 0.15) * SR); i1 = int((st('n9') - 0.3) * SR)                                          # ... and it cuts to silence
for bus in (A, FX, STG): bus[i0:i1] *= 0.0
put(FX, sand(3.0), st('n9') - 0.5, -24)
put(STG, heartbeat(7, 70), st('n10') - 0.1, -14)                                                           # him, on his knees
put(FX, bed(os.path.join(SB, 'gate.mp3'), 2.0), st('n11') - 0.3, -14)                                      # the open gate
put(STG, gallop(T_FLASH - st('n11') - 0.6, 80, 220), st('n11') + 0.6, -8)                                 # they ride out
put(STG, riser(T_FLASH - st('n12') + 0.3, 1.0), st('n12') - 0.3, -6)
put(STG, cut(boom(2.5), 1.2, 0.5), T_FLASH, 6); put(STG, cut(braam(3.0, 44), 1.0, 0.5), T_FLASH, 0)
i = int(T_BLACK * SR); V[i:] = 0; A[i:] = 0; FX[i:] = 0; STG[i:] *= np.linspace(1, 0, N - i) ** 3              # black
put(STG, cut(boom(2.0), 1.2, 0.8), T_BLACK + 0.45, -8)                                                     # the RULE card

# ---------------------------------------------------------------- ducking and the final mix
env = uniform_filter1d(maximum_filter1d(np.abs(V), int(0.05 * SR)), int(0.25 * SR))
vo = np.clip(env / (env.max() * 0.08 + 1e-9), 0, 1)
duck = db(-5) ** vo; duck_stg = uniform_filter1d(db(-11) ** vo, int(0.06 * SR))
mix = V + A * duck + FX * (0.6 + 0.4 * duck) + STG * duck_stg
mix *= db(-3) / np.max(np.abs(V))
w = int(0.005 * SR)
g = np.minimum(1.0, db(-4) / np.maximum(maximum_filter1d(np.abs(mix), 2 * w), 1e-9))
mix *= uniform_filter1d(minimum_filter1d(g, 2 * w), w)
import scipy.io.wavfile as wf
wf.write(MIX, SR, (np.stack([mix, mix], 1) * 32767).astype(np.int16)); print('wrote', MIX)
if '--mix' in args: sys.exit()

# ---------------------------------------------------------------- picture: the hook, the captions (his in pink italic)
f_hook = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 72); f_cap = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 66)
f_oth = ImageFont.truetype('C:/Windows/Fonts/arialbi.ttf', 96)
HOOK = ['SCP-001:', "the one they can't contain."]
HOOK_END = en('n1') + 0.4
CHUNKS, i = [], 0
while i < len(WORDS):
    n = min(3, len(WORDS) - i) if len(WORDS) - i != 4 else 2
    for k in range(n - 1):
        if WORDS[i + k][0][-1:] in ',.?!:' or WORDS[i + k][3] != WORDS[i + k + 1][3]: n = k + 1; break
    CHUNKS.append(WORDS[i:i + n]); i += n


def overlay(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    if t >= T_BLACK: return im                                     # nothing over the black and the card
    ha = 1.0 if t < HOOK_END else max(0.0, 1 - (t - HOOK_END) / 0.3)
    if ha > 0:
        for k, line in enumerate(HOOK):
            d.text((W // 2, 260 + k * 106), line, font=f_hook, fill=(255, 255, 255, int(255 * ha)), stroke_width=8,
                   stroke_fill=(0, 0, 0, int(235 * ha)), anchor='mm')
    if t < HOOK_END: return im
    for ch in CHUNKS:
        if ch[0][1] - 0.05 <= t <= ch[-1][2] + 0.25:
            s = ' '.join(w for w, _, _, _ in ch)
            if ch[0][3]: d.text((W // 2, 1450), s, font=f_oth, fill=(255, 140, 190), stroke_width=8, stroke_fill=(0, 0, 0, 235), anchor='mm')
            else: d.text((W // 2, 1450), s, font=f_cap, fill=(255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 235), anchor='mm')
            break
    return im


def picture(t): return overlay(anim.frame(t), t)


if '--frames' in args:
    os.makedirs(os.path.join(HERE, 'check'), exist_ok=True)
    for s in args[args.index('--frames') + 1].split(','):
        picture(float(s)).save(os.path.join(HERE, 'check', f'{LANG}_{float(s):05.1f}.png'))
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
