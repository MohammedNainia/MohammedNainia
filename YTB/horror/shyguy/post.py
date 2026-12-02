"""Haru #17 "Don't Look at Its Face", after SCP-096 ("The Shy Guy" by Dr Dan, SCP Wiki, CC BY-SA 3.0), our own creature.
    py post.py                 ->  shyguy_en_1080x1920.mp4 (+ _small)
    py post.py --mix           only the sound (mix_en.wav)
    py post.py --frames 0,44   check frames with captions in check/
Voice: Haru (Samara X), Artlist. No music: sea and gulls on the photo, room tone,
far screams that come closer every night, the silence, a breath on the glass, its scream. Scare hits on their own bus, ducked under the voice. -18 LUFS, peaks under -3 dBTP."""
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
from anim import st, en, at, T_SAW, T_FACE

FF = imageio_ffmpeg.get_ffmpeg_exe()
SB = os.path.join(HERE, '..', 'sector_b13', 'sfx'); TF = os.path.join(HERE, '..', 'tooth_fairy', 'sfx_preview')
OUT, MIX = os.path.join(HERE, 'shyguy_en_1080x1920.mp4'), os.path.join(HERE, 'mix_en.wav')
LAYL = json.load(open(os.path.join(VO, 'layout_en.json'))); LAY = {l['name']: l for l in LAYL}
WORDS = json.load(open(os.path.join(VO, 'words_en.json'), encoding='utf-8'))
W, H, FPS = 1080, 1920, 24
DUR = LAY['END']['start']
SR = 48000; N = int(DUR * SR)
args = sys.argv[1:]
rng = np.random.default_rng(1717)


def db(x): return 10 ** (x / 20)
def lowp(x, f, o=2): return sosfilt(butter(o, f, 'lowpass', fs=SR, output='sos'), x)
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
def engine(sec, rpm):
    """the car: an engine hum whose pitch follows rpm(t) (0..1), plus road roar"""
    s = tt(sec); r = rpm(s); f0 = 28 + 34 * r
    ph = np.cumsum(f0) / SR
    x = sum(np.sin(2 * np.pi * h * ph) / h for h in (1, 2, 3, 4, 6)) * (0.6 + 0.4 * r)
    roar = lowp(rng.standard_normal(len(s)), 300) * (0.3 + 0.9 * r)
    return fade(rms_norm(x * 0.6 + roar), 0.3, 0.05)


def screech(sec=1.2):
    s = tt(sec); f = 1800 + 400 * np.sin(2 * np.pi * 3 * s)
    x = band(rng.standard_normal(len(s)), 1500, 4500) * 0.5 + 0.5 * np.sin(np.cumsum(2 * np.pi * f / SR))
    return fade(rms_norm(x * np.exp(-s / 0.6)), 0.02, 0.3)


def clang():
    """something heavy landing on a car bonnet: a low boom and a sheet-metal ring"""
    s = tt(1.4); n = rng.standard_normal(len(s))
    x = np.sin(2 * np.pi * (55 + 50 * np.exp(-s / 0.03)) * s) * np.exp(-s / 0.18) + band(n, 150, 2500) * np.exp(-s / 0.05)
    x += 0.35 * sum(np.sin(2 * np.pi * f * s) for f in (310, 470, 830, 1290)) * np.exp(-s / 0.5)
    return fade(rms_norm(x), 0.0005, 0.3)


def clack():
    s = tt(0.2); x = band(rng.standard_normal(len(s)), 800, 5000) * np.exp(-s / 0.012) + np.sin(2 * np.pi * 600 * s) * np.exp(-s / 0.03)
    return fade(rms_norm(x), 0.0003, 0.05)


def glass_hit():
    s = tt(1.0); n = rng.standard_normal(len(s))
    x = np.sin(2 * np.pi * (60 + 60 * np.exp(-s / 0.02)) * s) * np.exp(-s / 0.1) + band(n, 2000, 9000) * np.exp(-s / 0.08) * 1.5
    tinkle = (rng.random(len(s)) < 0.003).astype(float) * np.exp(-s / 0.3)
    return fade(rms_norm(x + band(tinkle, 3000, 10000) * 4), 0.0003, 0.05)


def boom(sec=3.0):
    s = tt(sec); f = 38 + 60 * np.exp(-s / 0.08)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s / 0.9) + 0.5 * lowp(rng.standard_normal(len(s)), 300) * np.exp(-s / 0.15)
    x += 0.35 * band(rng.standard_normal(len(s)), 800, 6000) * np.exp(-s / 0.03)
    return fade(rms_norm(np.tanh(3 * x / np.abs(x).max())), 0.0005, 0.5)


def shriek(sec=2.2, base=1050):
    s = tt(sec); x = np.zeros(len(s))
    for k, df in enumerate((0, 63, 118, 171, 240)):
        f = (base + df) * (1 + 0.012 * np.sin(2 * np.pi * (5.5 + k * 0.7) * s)); ph = np.cumsum(f) / SR
        x += sum(np.sin(2 * np.pi * h * ph) / h for h in (1, 2, 3, 4))
    return fade(rms_norm(band(x, 500, 7000) * (1 - np.exp(-s / 0.01)) * np.exp(-s / 0.7)), 0.001, 0.4)


def braam(sec=3.0):
    s = tt(sec); ph = np.cumsum(55 * (1 - 0.03 * s / sec)) / SR
    x = sum(np.sign(np.sin(2 * np.pi * h * ph)) / h ** 1.2 for h in (1, 2, 3, 5))
    return fade(rms_norm(lowp(x, 900) * (1 - np.exp(-s / 0.04)) * np.exp(-s / 1.2)), 0.002, 0.6)


def swish(sec=0.2, lo=800, hi=7000):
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




# ---------------------------------------------------------------- made here
def scrape(sec=0.7, low=True):
    """stone dragged over a wooden floor: gritty noise in uneven grabs, with a low grind under it"""
    s = tt(sec); n = rng.standard_normal(len(s))
    grab = np.clip(uniform_filter1d((rng.random(len(s)) < 0.0015).astype(float), int(0.03 * SR)) * 40, 0, 1)
    x = band(n, 300, 3500) * (0.4 + 0.6 * grab) + (lowp(n, 140) * 3 if low else 0)
    return fade(rms_norm(x * np.sin(np.pi * s / sec) ** 0.5), 0.02, 0.08)


def beep(f=740, sec=0.18):
    s = tt(sec); return fade(rms_norm(np.sin(2 * np.pi * f * s) + 0.2 * np.sin(2 * np.pi * 2 * f * s)), 0.004, 0.03)


def tick():
    s = tt(0.05); return fade(rms_norm(band(rng.standard_normal(len(s)), 2000, 7000) * np.exp(-s / 0.004)), 0.0002, 0.01)


def crack():
    """a neck snapping: two dry cracks and a crunch"""
    s = tt(0.5); x = np.zeros(len(s))
    for d, g in ((0.0, 1.0), (0.035, 0.7), (0.07, 0.5)):
        i = int(d * SR); m = len(s) - i; ss = s[:m]
        x[i:] += g * band(rng.standard_normal(m), 600, 6000) * np.exp(-ss / 0.008)
    x += 0.6 * np.sin(2 * np.pi * 90 * s) * np.exp(-s / 0.05)
    return fade(rms_norm(x), 0.0002, 0.1)


# ---------------------------------------------------------------- the voices
for l in LAYL:
    if l['name'] == 'END': continue
    w = wave.open(os.path.join(VO, LANG, l['audio'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    put(V, rms_norm(x), l['offset'])

# ---------------------------------------------------------------- the sound
def far_scream(sec, base=700, dist=1.0):
    """its scream from far away: a high, wavering wail, filtered down and thinned out with distance (dist 1 = very far)"""
    x = shriek(sec, base) + 0.6 * shriek(sec, base * 1.5)
    x = lowp(x, lerp_(5000, 900, dist)) if dist > 0 else x
    return fade(rms_norm(x), 0.3 * dist + 0.01, 0.4)


def lerp_(a, b, x): return a + (b - a) * x


def squeak(sec=1.8):
    """skin dragged down wet glass"""
    s = tt(sec); f = 900 + 500 * np.sin(2 * np.pi * 1.3 * s) + 300 * rng.standard_normal(len(s)).cumsum() / SR
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * (rng.random(len(s)) < 0.3)) + band(rng.standard_normal(len(s)), 1500, 5000) * 0.3
    return fade(rms_norm(band(x, 600, 5000)), 0.1, 0.3)


T_QUIET = en('n8') - 0.4
put(A, bed(os.path.join(SB, 'wind.mp3'), st('n2'), 'highpass=f=200'), 0, -30)                       # the beach: sea air
put(A, bed(os.path.join(TF, '01_room_tone.mp3'), T_QUIET - st('n4') + 0.5), st('n4') - 0.3, -30)
put(A, bed(os.path.join(TF, '01_room_tone.mp3'), T_FACE - T_QUIET), T_QUIET, -40)                       # the silence after
put(FX, far_scream(4.5, 760, 1.0), T_SAW + 0.3, -30)                                                    # it starts: very far
put(FX, far_scream(5.0, 740, 1.0), st('n4') + 0.4, -24)
put(FX, far_scream(5.6, 720, 0.6), st('n5') - 0.2, -16)                                                 # louder: crying, running
put(FX, far_scream(4.6, 700, 0.35), st('n6'), -14)
put(FX, far_scream(5.0, 690, 0.15), st('n7') - 0.2, -10)
i0 = int(T_QUIET * SR); FX[i0:] *= 0                                                                      # then nothing
put(FX, bed(os.path.join(SB, 'breath2.mp3'), 1.3, 'lowpass=f=1800'), en('n8') + 0.1, -10)             # a wet breath on the glass
put(FX, squeak(2.2), st('n9') - 0.3, -14)
put(FX, cut(far_scream(2.0, 820, 0.0), 1.6, 0.4), T_FACE, -2)                                          # its scream, right here

put(STG, boom(2.5), 0.02, -2); put(STG, shriek(0.9, 1300), 0.02, -12)                                   # frame 0
put(STG, riser(T_SAW - (st('n3') - 0.2), 0.6), st('n3') - 0.2, -10)                                     # the zoom
put(STG, cut(boom(3.0), 1.2, 0.6), T_SAW, 4); put(STG, cut(shriek(1.6, 1150), 0.9, 0.6), T_SAW, -2)     # its face, one frame
put(STG, fade(rms_norm(load(os.path.join(TF, '02_drone.mp3'), 'lowpass=f=450')[:int((T_QUIET - st('n4')) * SR)]), 0.5, 0.3), st('n4'), -24)
put(STG, heartbeat(9, 104), st('n6'), -12)
put(STG, cut(braam(3.0), 1.4, 0.8), st('n9') - 0.2, -4)
put(STG, heartbeat(8, 128), st('n10') - 0.2, -10)
put(STG, riser(T_FACE - (st('n11') - 0.2), 0.9), st('n11') - 0.2, -4)
put(STG, cut(boom(2.5), 1.4, 0.6), T_FACE, 6); put(STG, cut(braam(3.0), 1.4, 0.6), T_FACE, 0)
i = int((DUR - 0.25) * SR); V[i:] = 0; A[i:] = 0; FX[i:] = 0; STG[i:] *= np.linspace(1, 0, N - i)       # black, nothing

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

# ---------------------------------------------------------------- picture: the hook, the captions, the card
def shape(s): return s
f_hook = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 84); f_cap = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 66)
f_card = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 200)
HOOK = ['I zoomed in on a photo.', "Now it's running to me."]
HOOK_END = en('n1') + 0.4
CHUNKS, i = [], 0
while i < len(WORDS):
    n = min(3, len(WORDS) - i) if len(WORDS) - i != 4 else 2
    for k in range(n - 1):
        if WORDS[i + k][0][-1:] in ',.?!:': n = k + 1; break
    CHUNKS.append(WORDS[i:i + n]); i += n


def overlay(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    if t >= T_FACE or T_SAW <= t < st('n4') - 0.35: return im       # nothing over its face or the black after it
    ha = 1.0 if t < HOOK_END else max(0.0, 1 - (t - HOOK_END) / 0.3)
    if ha > 0:
        for k, line in enumerate(HOOK):
            d.text((W // 2, 260 + k * 106), line, font=f_hook, fill=(255, 255, 255, int(255 * ha)), stroke_width=8,
                   stroke_fill=(0, 0, 0, int(235 * ha)), anchor='mm')
    if t < HOOK_END: return im
    for ch in CHUNKS:
        if ch[0][1] - 0.05 <= t <= ch[-1][2] + 0.25:
            d.text((W // 2, 1450), ' '.join(w for w, _, _, _ in ch), font=f_cap, fill=(255, 255, 255), stroke_width=7,
                   stroke_fill=(0, 0, 0, 235), anchor='mm')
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
