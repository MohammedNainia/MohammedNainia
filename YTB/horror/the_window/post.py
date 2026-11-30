"""Haru #12 "The Window" (blocky style): finish the silent render into the final reel.
    python post.py                frames from renders/ (blender/scenes/the_window.py, 24 fps) -> the_window_1080x1920.mp4
    python post.py --mix          only the sound (mix.wav)
    python post.py --frames 0,30  check frames (PNG) in check/ instead of the video
Voices: voice/*.wav laid out by voice/layout.json (voice/build_layout.py). Haru only.
Sound, no music: rain all night (heavy outside, muffled in), the shutters knocking, the candle, a match, thunder after
every flash, the thing's breathing (an animal, never a voice), the table creaking, something wet (kept low), the poker
swinging and landing, the window banging open, then silence and the first birds at dawn.
Picture: the hook, captions, rain streaks on the outside shots, a heavy vignette and grain. It stays DARK.
-18 LUFS, peaks under -3 dBTP. The last shot cuts back to frame 0."""
import os, sys, json, wave, glob, subprocess, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
HERE = os.path.dirname(os.path.abspath(__file__)); VO = os.path.join(HERE, 'voice')
SB = os.path.join(HERE, '..', 'sector_b13', 'sfx'); TF = os.path.join(HERE, '..', 'tooth_fairy', 'sfx_preview')
FRAMES = os.path.join(HERE, 'renders')
OUT, MIX = os.path.join(HERE, 'the_window_1080x1920.mp4'), os.path.join(HERE, 'mix.wav')
LAYL = json.load(open(os.path.join(VO, 'layout.json'))); LAY = {l['name']: l for l in LAYL}
WORDS = json.load(open(os.path.join(VO, 'words.json')))
W, H, FPS, RFPS = 1080, 1920, 24, 24
DUR = PIC = LAY['END']['start']
SR = 48000; N = int(DUR * SR)
args = sys.argv[1:]
rng = np.random.default_rng(1212)


def st(n): return LAY[n]['start']


def wt(word, line):
    a, b = LAY[line]['start'], LAY[line]['end']
    for w, s, e, o in WORDS:
        if a - 0.01 <= s <= b and w.lower().strip('.,?!') == word: return s
    return a


# the shot map (must match blender/scenes/the_window.py)
EXT = (3.0, st('n2') + 2.4)                          # the outside and the lane
CANDLE_LIT = st('n3') + 2.3 + 0.6                    # the match
DARK = (st('n6') - 1.6, st('n11'))                   # candle out until dawn
DAWN = st('n11')
FLASHES = [(st('n6') + 3.0, 1.0), (st('n7') + 0.4, 0.8), (st('n8') + 0.9, 0.9), (st('n9') + 1.0, 0.7), (st('n9') + 3.2, 1.0),
           (wt('banged', 'n10') + 0.05, 1.2), (st('n10') + 2.6, 0.5)]
BANG = wt('banged', 'n10')


# ---------------------------------------------------------------- sound helpers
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


def bed(path, a, b, af=None):
    x = load(path, af); L = int((b - a) * SR)
    y = np.resize(x, L) if len(x) < L else x[:L]
    return fade(rms_norm(y), 0.3, 0.3)


def clip(path, af=None, sec=None):
    x = load(path, af)
    if sec: x = x[:int(sec * SR)]
    return fade(rms_norm(x), 0.005, 0.08)


V = np.zeros(N); A = np.zeros(N); FX = np.zeros(N)


def put(bus, sig, at, gain_db=0.0):
    i = int(at * SR); n = min(len(sig), N - i)
    if n > 0 and i >= 0: bus[i:i + n] += sig[:n] * db(gain_db)


# ---------------------------------------------------------------- made here
def rain(sec, inside=True):
    s = tt(sec); n = rng.standard_normal(len(s))
    hiss = band(n, 800, 9000) if not inside else band(n, 300, 3000)
    drops = (rng.random(len(s)) < (0.004 if inside else 0.01)).astype(float) * rng.uniform(0.3, 1, len(s))
    tap = band(drops, 1500, 7000) * 6
    swell = 0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * s)
    return fade(rms_norm((hiss + tap) * swell), 0.5, 0.5)


def knock(g=1.0):
    s = tt(0.25); x = np.sin(2 * np.pi * 110 * s) * np.exp(-s / 0.03) + band(rng.standard_normal(len(s)), 200, 1500) * np.exp(-s / 0.02)
    return fade(rms_norm(x) * g, 0.001, 0.05)


def shutters(a, b):
    """the shutters knocking in the wind, irregular"""
    x = np.zeros(int((b - a) * SR)); t = 0.3
    while t < b - a - 0.3:
        k = knock(rng.uniform(0.4, 1)); i = int(t * SR); n = min(len(k), len(x) - i); x[i:i + n] += k[:n]
        if rng.random() < 0.4:
            k = knock(rng.uniform(0.3, 0.7)); i = int((t + 0.13) * SR); n = min(len(k), len(x) - i); x[i:i + n] += k[:n]
        t += rng.uniform(1.4, 4.0)
    return x


def thunder(sec=4.0, close=1.0):
    s = tt(sec); n = rng.standard_normal(len(s))
    crack = highp(n, 1500) * np.exp(-s / 0.06) * close
    roll = lowp(n, 180) * (np.exp(-s / 1.4) * (1 + 0.5 * np.sin(2 * np.pi * 2.3 * s)))
    return fade(rms_norm(crack * 0.6 + roll * 2.2), 0.003, 0.8)


def breath_animal(sec, rate=2.6):
    """fast, heavy panting: an animal that has been running; noise only, never a voice"""
    s = tt(sec); ph = (s * rate) % 1.0
    env = np.where(ph < 0.45, np.sin(np.pi * ph / 0.45), 0) + 0.7 * np.where(ph >= 0.5, np.sin(np.pi * (ph - 0.5) / 0.5), 0)
    n = rng.standard_normal(len(s))
    x = band(n, 250, 1400) * env ** 1.4 + 0.4 * lowp(n, 120) * env
    return fade(rms_norm(x), 0.3, 0.5)


def creak(sec=1.2):
    s = tt(sec); f = 70 + 30 * np.sin(np.pi * s / sec)
    pulses = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.96).astype(float)
    return fade(rms_norm(band(pulses + 0.1 * rng.standard_normal(len(s)), 250, 1800) * np.sin(np.pi * s / sec)), 0.05, 0.2)


def wet(sec=2.5):
    s = tt(sec); x = np.zeros(len(s))
    for _ in range(9):
        a = rng.uniform(0, sec - 0.3); k = (s > a) & (s < a + 0.25); u = s[k] - a
        x[k] += lowp(rng.standard_normal(k.sum()), 600) * np.sin(np.pi * u / 0.25) * rng.uniform(0.4, 1)
    return fade(rms_norm(x), 0.05, 0.2)


def whoosh(sec=0.35):
    s = tt(sec); x = band(rng.standard_normal(len(s)), 400, 3000) * np.sin(np.pi * s / sec) ** 2
    return fade(rms_norm(x), 0.002, 0.02)


def thud():
    s = tt(0.3); x = np.sin(2 * np.pi * (70 + 40 * np.exp(-s / 0.03)) * s) * np.exp(-s / 0.07) + 0.4 * lowp(rng.standard_normal(len(s)), 800) * np.exp(-s / 0.04)
    return fade(rms_norm(x), 0.001, 0.05)


def match():
    s = tt(1.2); x = band(rng.standard_normal(len(s)), 1500, 8000) * np.exp(-s / 0.08)
    x += 0.35 * band(rng.standard_normal(len(s)), 200, 2000) * np.clip(s / 0.1, 0, 1) * np.exp(-s / 0.6)
    return fade(rms_norm(x), 0.001, 0.2)


# ---------------------------------------------------------------- the voices
for l in LAYL:
    if l['name'] == 'END': continue
    w = wave.open(os.path.join(VO, l['audio'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    put(V, rms_norm(x), l['offset'])

# ---------------------------------------------------------------- the storm (all night), then dawn
r_in = rain(DAWN); r_out = rain(EXT[1] - EXT[0], inside=False)
put(A, r_in, 0.0, -27)
put(A, r_out, EXT[0], -20)                                                   # outside, loud
put(A, rain(8.0) * np.linspace(1, 0, int(8.0 * SR)), DAWN, -30)              # the rain stopping
put(A, bed(os.path.join(SB, 'birds.mp3'), DAWN + 2.0, DUR - 3.5, 'lowpass=f=4000'), DAWN + 2.0, -36)   # the first birds
put(A, bed(os.path.join(TF, '01_room_tone.mp3'), DAWN, DUR), DAWN, -34)
put(A, rain(3.5), DUR - 3.5, -27)                                            # back into the storm for the loop
put(FX, shutters(0.0, BANG - 0.2), 0.0, -24)
put(FX, knock(1.0), 0.02, -18)                                               # frame 0
for t0, s in FLASHES: put(FX, thunder(4.0, s), t0 + 0.5 + rng.uniform(0, 0.6), -14 + 4 * (s - 1))
put(FX, thunder(5.0, 0.3), 1.2, -24); put(FX, thunder(5.0, 0.4), EXT[0] + 0.8, -20)   # distant, in the opening

# ---------------------------------------------------------------- the night
put(FX, match(), CANDLE_LIT - 0.1, -20)
put(FX, clip(os.path.join(SB, 'steps.mp3'), 'lowpass=f=2500', sec=1.2), st('n2') + 2.6, -28)
put(FX, breath_animal(BANG - st('n7') + 0.3), st('n7') - 0.3, -22)          # from "Not her" until the window
put(FX, breath_animal(3.0, 2.2), DARK[0] + 1.0, -34)                         # faintly, before she wakes
put(FX, creak(1.4), st('n8') + 0.1, -18); put(FX, creak(1.0), st('n8') + 2.2, -20)
put(FX, wet(3.0), st('n8') + 1.4, -27)
for k in range(6):                                                           # the poker: swing, swing, a hit
    t0 = st('n9') + 1.2 + k * 0.62
    put(FX, whoosh(), t0, -16)
    if k in (1, 3, 4): put(FX, thud(), t0 + 0.28, -15)
put(FX, clip(os.path.join(TF, '11_door_knocks_variations.mp3'), sec=0.6), BANG, -9)   # the window bangs open
put(FX, clip(os.path.join(TF, '04_creature_steps.mp3'), 'lowpass=f=2000', sec=1.0), BANG + 0.15, -18)
put(FX, clip(os.path.join(TF, '02_drone.mp3'), 'lowpass=f=600', sec=8.0), st('n13') - 1.0, -30)   # under the teeth and the mark

# ---------------------------------------------------------------- ducking and the final mix
env = uniform_filter1d(maximum_filter1d(np.abs(V), int(0.05 * SR)), int(0.25 * SR))
duck = db(-5) ** np.clip(env / (env.max() * 0.08 + 1e-9), 0, 1)
mix = V + A * duck + FX
mix *= db(-3) / np.max(np.abs(mix))
mix *= db(5)
w = int(0.005 * SR)
g = np.minimum(1.0, db(-4) / np.maximum(maximum_filter1d(np.abs(mix), 2 * w), 1e-9))
g = uniform_filter1d(minimum_filter1d(g, 2 * w), w); mix *= g
st2 = np.stack([mix, mix], 1)
import scipy.io.wavfile as wf
wf.write(MIX, SR, (st2 * 32767).astype(np.int16)); print('wrote', MIX)
if '--mix' in args: sys.exit()

# ---------------------------------------------------------------- picture
FONT = 'C:/Windows/Fonts/arialbd.ttf'
f_hook = ImageFont.truetype(FONT, 80); f_cap = ImageFont.truetype(FONT, 66)
HOOK = ["I sat up all night", "with my nan's body.", "In the morning,", "she'd moved."]
HOOK_END = LAY['n1']['start'] + 3.6
CAPW = list(WORDS)                                            # the hook is not what she says, so caption every line
CHUNKS, i = [], 0
while i < len(CAPW):
    n = min(3, len(CAPW) - i) if len(CAPW) - i != 4 else 2
    for k in range(n - 1):
        if CAPW[i + k][0][-1:] in ',.?!:': n = k + 1; break
    CHUNKS.append(CAPW[i:i + n]); i += n


def overlay(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    ha = 1.0 if t < HOOK_END else max(0.0, 1 - (t - HOOK_END) / 0.3)
    if ha > 0:
        for k, line in enumerate(HOOK):
            d.text((W // 2, 300 + k * 100), line, font=f_hook, fill=(255, 255, 255, int(255 * ha)), stroke_width=8,
                   stroke_fill=(0, 0, 0, int(235 * ha)), anchor='mm')
    if t < PIC:
        for ch in CHUNKS:
            if ch[0][1] - 0.05 <= t <= ch[-1][2] + 0.25:
                d.text((W // 2, 1440), ' '.join(w for w, _, _, _ in ch), font=f_cap, fill=(255, 255, 255),
                       stroke_width=7, stroke_fill=(0, 0, 0, 235), anchor='mm')
                break
    return im


frames = sorted(glob.glob(os.path.join(FRAMES, '[0-9][0-9][0-9][0-9].png')))
print('frames', len(frames))


def frame_at(t):
    if not frames: return Image.new('RGB', (W, H), (0, 0, 0))
    k = min(len(frames) - 1, int(round(t * RFPS))); return Image.open(frames[k]).convert('RGB')


yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = (1 - 0.5 * np.clip(r - 0.3, 0, 1) ** 1.2)[..., None].astype(np.float32)
DROPS = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(40, 110), rng.uniform(1400, 2200)) for _ in range(260)]


def rain_streaks(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    for x, y, L, v in DROPS:
        yy_ = (y + v * t) % (H + 200) - 100; xx_ = (x + 0.12 * v * t) % W
        d.line((xx_, yy_, xx_ + L * 0.12, yy_ + L), fill=(170, 185, 210, 70), width=2)
    return im


def grade(t):
    im = frame_at(t)
    if EXT[0] <= t < EXT[1]: im = rain_streaks(im, t)
    a = np.asarray(im, np.float32)
    if DAWN <= t:                                                          # dawn: cold and colourless
        g = a.mean(axis=2, keepdims=True); a = (a * 0.55 + g * 0.45) * np.array([0.92, 0.97, 1.06], np.float32)
    a = np.clip(a * VIG + rng.normal(0, 2.2, (H, W))[..., None], 0, 255)
    return overlay(Image.fromarray(a.astype(np.uint8)), t)


if '--frames' in args:
    os.makedirs(os.path.join(HERE, 'check'), exist_ok=True)
    for s in args[args.index('--frames') + 1].split(','):
        t = float(s); grade(t).save(os.path.join(HERE, 'check', f'check_{t:05.1f}.png'))
    sys.exit()

enc = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT + '.tmp.mp4'],
                       stdin=subprocess.PIPE)
for f in range(int(DUR * FPS)):
    enc.stdin.write(np.asarray(grade(f / FPS), np.uint8).tobytes())
enc.stdin.close(); enc.wait()
m = subprocess.run([FF, '-hide_banner', '-i', MIX, '-af', 'loudnorm=I=-18:TP=-3:LRA=15:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(re.findall(r'\{[^{}]*\}', m)[-1]); print('measured', j['input_i'], 'LUFS, peak', j['input_tp'], 'dBTP')
ln = (f"loudnorm=I=-18:TP=-3:LRA=15:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run([FF, '-y', '-v', 'error', '-i', OUT + '.tmp.mp4', '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', ln,
                '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
os.remove(OUT + '.tmp.mp4')
small = OUT.replace('.mp4', '_small.mp4')
subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-c:a', 'copy', '-movflags', '+faststart', small], check=True)
m = subprocess.run([FF, '-hide_banner', '-i', OUT, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(re.findall(r'\{[^{}]*\}', m)[-1]); print('final', j['input_i'], 'LUFS, peak', j['input_tp'], 'dBTP')
print('saved', OUT, small)
