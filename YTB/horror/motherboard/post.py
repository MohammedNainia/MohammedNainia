"""Haru #20 "Never Let It Get Cold", after SCP-003 "Biological Motherboard" (Xian, rewritten by thedeadlymoose, SCP Wiki, CC BY-SA 3.0).
    py post.py                 ->  motherboard_en_1080x1920.mp4 (+ _small)
    py post.py --mix           only the sound (mix_en.wav)
    py post.py --frames 0,44   check frames with captions in check/
Voices: Haru (Samara X); the copy (Haru's own voice, a hair too clean; pink italic caption).
Sound: the board's signature is a fast dry clicking, like fingernails tapping, over a hum with a heartbeat in it. The generator's
fan winds down and dies; silence; in the dark the clicking spreads everywhere; it slows when she holds it; it stops when it has
finished; the copy hammers on the door; one beep and the lock. -18 LUFS, peaks under -3 dBTP."""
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
from anim import st, en, at, T_STAMP, T_PHOTO, T_ALIVE, T_NAIL, T_DIAL, T_PAGE, T_SKIN, T_ROOM, T_DEAD, T_FACE, T_TOUCH, T_LOCK, T_BLACK

FF = imageio_ffmpeg.get_ffmpeg_exe()
SB = os.path.join(HERE, '..', 'sector_b13', 'sfx'); TF = os.path.join(HERE, '..', 'tooth_fairy', 'sfx_preview')
OUT, MIX = os.path.join(HERE, 'motherboard_en_1080x1920.mp4'), os.path.join(HERE, 'mix_en.wav')
LAYL = json.load(open(os.path.join(VO, 'layout_en.json'))); LAY = {l['name']: l for l in LAYL}
WORDS = json.load(open(os.path.join(VO, 'words_en.json'), encoding='utf-8'))
W, H, FPS = 1080, 1920, 24
DUR = LAY['END']['start']
SR = 48000; N = int(DUR * SR)
args = sys.argv[1:]
rng = np.random.default_rng(2020)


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


def lerp_(a, b, x): return a + (b - a) * x


def hum(sec, f=50):
    s = tt(sec); return fade(rms_norm(sum(np.sin(2 * np.pi * f * h * s) / h for h in (1, 2, 3, 4, 6)) + band(rng.standard_normal(len(s)), 2000, 6000) * 0.02), 0.1, 0.02)


def bell(f=330, sec=3.0):
    s = tt(sec); return fade(rms_norm(sum(np.sin(2 * np.pi * f * r * s) * np.exp(-s / (1.2 / r)) / r for r in (1, 2.0, 2.76, 5.4))), 0.001, 0.5)


def typewriter(n, gap=0.11):
    x = np.zeros(int((n * gap + 0.3) * SR))
    for k in range(n):
        i = int((k * gap + rng.uniform(-0.02, 0.02)) * SR); s = tt(0.05)
        c = band(rng.standard_normal(len(s)), 1500, 7000) * np.exp(-s / 0.006) + np.sin(2 * np.pi * 180 * s) * np.exp(-s / 0.01) * 0.5
        x[max(0, i):max(0, i) + len(c)] += c[:len(x) - max(0, i)]
    return rms_norm(x)


def engine(sec):
    s = tt(sec); f = 32 + 2 * np.sin(2 * np.pi * 0.3 * s)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.6 + lowp(rng.standard_normal(len(s)), 200)
    return fade(rms_norm(lowp(x, 400)), 0.3, 0.4)


def creak(sec=0.5):
    """fabric stretching, stuffing creaking: a slow grainy squeak"""
    s = tt(sec); f = 220 + 160 * np.sin(np.pi * s / sec)
    grains = (rng.random(len(s)) < 0.03).astype(float)
    x = band(grains * rng.standard_normal(len(s)), 400, 2500) * np.sin(np.pi * s / sec) + 0.3 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * s / sec) ** 2
    return fade(rms_norm(x), 0.02, 0.1)


def flash():
    s = tt(0.9); return fade(rms_norm(band(rng.standard_normal(len(s)), 2000, 8000) * np.exp(-s / 0.01) + 0.3 * np.sin(2 * np.pi * (3000 + 3000 * s) * s) * np.exp(-s / 0.4)), 0.0005, 0.2)


def beep():
    s = tt(0.08); return fade(np.sin(2 * np.pi * 1800 * s) * 0.5, 0.002, 0.02)


def clicking(sec, rate0=40, rate1=40, dense=1.0):
    """fingernails tapping: dry clicks at a rate that can rise or fall"""
    s = tt(sec); x = np.zeros(len(s)); t = 0.0
    while t < sec - 0.02:
        r = rate0 + (rate1 - rate0) * t / sec
        i = int(t * SR); c = band(rng.standard_normal(int(0.012 * SR)), 1800, 7000) * np.exp(-np.arange(int(0.012 * SR)) / SR / 0.002)
        x[i:i + len(c)] += c[:len(x) - i] * rng.uniform(0.4, 1.0) * dense
        t += rng.exponential(1 / max(r, 1))
    return rms_norm(x)


def fan(sec, die=None):
    """the generator: a fan's rush and a 50 Hz hum; with die, it winds down over its last 'die' seconds"""
    s = tt(sec); f = np.ones(len(s))
    if die: f = np.clip((sec - s) / die, 0, 1)
    rush = lowp(rng.standard_normal(len(s)), 900) * f ** 1.5
    hm = sum(np.sin(2 * np.pi * np.cumsum(50 * h * (0.4 + 0.6 * f)) / SR) / h for h in (1, 2, 3)) * f
    return fade(rms_norm(rush * 0.6 + hm), 0.3, 0.05)


def knock(n, gap=0.32):
    x = np.zeros(int((n * gap + 0.5) * SR))
    for k in range(n):
        i = max(0, int((k * gap + rng.uniform(-0.03, 0.03)) * SR)); b = thump() * rng.uniform(0.7, 1.0)
        x[i:i + len(b)] += b[:len(x) - i]
        c = band(rng.standard_normal(int(0.05 * SR)), 300, 2500) * np.exp(-np.arange(int(0.05 * SR)) / SR / 0.01) * 0.6
        x[i:i + len(c)] += c[:len(x) - i]
    return rms_norm(x)


def beep(f=1500, sec=0.12):
    s = tt(sec); return fade(np.sin(2 * np.pi * f * s) * 0.5, 0.003, 0.02)


def lockclick():
    s = tt(0.25); return fade(rms_norm(band(rng.standard_normal(len(s)), 1500, 6000) * np.exp(-s / 0.008) + np.sin(2 * np.pi * 140 * s) * np.exp(-s / 0.03)), 0.0005, 0.05)


def shutter():
    s = tt(0.2); return fade(rms_norm(band(rng.standard_normal(len(s)), 2000, 7000) * (np.exp(-s / 0.006) + 0.6 * np.exp(-np.abs(s - 0.08) / 0.006))), 0.0005, 0.05)


# ---------------------------------------------------------------- the voices
for l in LAYL:
    if l['name'] == 'END': continue
    w = wave.open(os.path.join(VO, LANG, l['audio'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    put(V, rms_norm(x), l['offset'])

# ---------------------------------------------------------------- the sound
T_FANDIE = at('n5', 0.55)
put(FX, swish(0.4, 800, 5000), 0.0, -18); put(STG, cut(boom(2.0), 1.2, 0.6), 0.02, -12)                    # the file
put(FX, stamp(), T_STAMP, -4); put(STG, cut(boom(2.0), 0.9, 0.5), T_STAMP, -10)
put(STG, riser(T_ALIVE - T_PHOTO, 0.6), T_PHOTO, -14)
put(STG, cut(boom(3.0), 1.8, 0.8), T_ALIVE, -2); put(STG, cut(braam(3.0, 46), 1.4, 0.7), T_ALIVE, -8)       # it comes alive
put(A, fan(T_FANDIE + 1.2 - T_ALIVE, die=1.4), T_ALIVE, -28)                                               # the generator, until it dies
put(A, clicking(T_FANDIE - T_ALIVE, 12, 12) , T_ALIVE, -30)                                               # the board, quietly, while it is warm
put(STG, heartbeat(int((T_FANDIE - T_ALIVE) * 60 / 58), 58) * 0.6, T_ALIVE, -24)                            # the heartbeat inside its hum
put(FX, cut(boom(2.0), 0.4, 0.2) * 0.3, T_NAIL, -18)
put(FX, shutter(), st('n3') - 0.15, -12); put(A, bed(os.path.join(TF, '02_drone.mp3'), st('n4') - st('n3')), st('n3') - 0.2, -28)
put(FX, swish(0.35), T_PAGE - 0.2, -14)
put(FX, stamp(), T_SKIN, -4); put(STG, cut(boom(2.0), 0.9, 0.5), T_SKIN, -10)                             # the procedure
put(A, bed(os.path.join(TF, '01_room_tone.mp3'), st('n5') - T_ROOM), T_ROOM, -30)
for k in range(3): put(FX, beep(900, 0.08), at('n5', 0.55) + k * 0.35, -24)                                  # the dial dropping
put(STG, cut(boom(2.5), 1.4, 0.7), T_DEAD - 0.1, -8)
put(FX, cut(clicking(0.2, 20, 20), 0.03), T_DEAD + 0.5, -10)                                                # one click in the silence
put(A, clicking(st('n7') - st('n6') + 0.3, 6, 120, 1.0), st('n6') - 0.1, -14)                              # in the dark: it spreads
put(STG, heartbeat(10, 96), st('n6'), -12)
put(FX, thump() * 0.5, T_TOUCH - 0.35, -14)                                                               # the glove falls
put(A, clicking(st('n8') - T_TOUCH + 0.5, 120, 10, 1.0), T_TOUCH, -14)                                     # it slows when she holds it
put(STG, hum(st('n9') - T_TOUCH, 46), T_TOUCH, -26)
put(STG, riser(st('n9') - st('n8') + 0.2, 0.7), st('n8') - 0.2, -14)                                        # the shape rising
put(STG, cut(boom(3.0), 1.6, 0.8), st('n9') - 0.05, -4); put(STG, cut(braam(3.0, 41), 1.4, 0.7), st('n9'), -8)   # it finished
put(FX, bed(os.path.join(SB, 'steps.mp3'), 1.2, 'lowpass=f=2500'), st('n9') + 0.6, -18)                     # the copy's footsteps
put(FX, knock(9, 0.33), st('n10') - 0.2, -6)                                                               # hammering on the door
put(A, bed(os.path.join(SB, 'steps.mp3'), 3.0, 'lowpass=f=900'), st('n10') + 0.6, -24)                      # the guard coming, outside
i0 = int((en('n10') + 0.2) * SR); i1 = int((T_LOCK - 0.1) * SR)                                               # silence for her whisper
for bus in (A, FX, STG): bus[i0:i1] *= 0.15
put(FX, beep(1800, 0.12), T_LOCK - 0.05, -10); put(FX, lockclick(), T_LOCK + 0.1, -4)                     # the keypad, the lock
i = int(T_BLACK * SR); V[i:] = 0; A[i:] = 0; FX[i:] *= np.linspace(1, 0, N - i) ** 4; STG[i:] *= np.linspace(1, 0, N - i) ** 3
put(STG, cut(boom(2.0), 1.2, 0.8), T_BLACK + 0.3, -8)                                                       # the RULE card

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
HOOK = ['It is alive. And it learns you.']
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
            d.text((W // 2, 1790 + k * 106), line, font=f_hook, fill=(255, 255, 255, int(255 * ha)), stroke_width=8,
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
