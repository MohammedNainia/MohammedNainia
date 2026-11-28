"""Haru #9 "Humans Can Lick Too" (Roblox-style test): finish the silent render into the final reel.
    python post.py                frames from renders/full (blender/scenes/licked_hand.py, 24 fps) -> licked_hand_1080x1920.mp4
    python post.py --mix          only the sound (mix.wav)
    python post.py --frames 0,30  check frames (PNG) in check/ instead of the video
Voices: voice/*.wav laid out by voice/layout.json (voice/build_layout.py); the TV line is band-limited like a TV speaker.
Sounds: reused clips from sector_b13/sfx and tooth_fairy/sfx_preview, plus effects made here (licks, drips, the clock,
claws on the bathroom door, Mochi's whimper and paws). The voice leads, the room tone ducks 4 dB under it, the mix is
-18 LUFS with peaks under -3 dBTP. The reel ends on the eyes under the bed and loops straight back to frame 0 (the lick)."""
import os, sys, json, wave, glob, subprocess, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
HERE = os.path.dirname(os.path.abspath(__file__)); VO = os.path.join(HERE, 'voice')
SB = os.path.join(HERE, '..', 'sector_b13', 'sfx'); TF = os.path.join(HERE, '..', 'tooth_fairy', 'sfx_preview')
FRAMES = os.path.join(HERE, 'renders', 'full')
OUT, MIX = os.path.join(HERE, 'licked_hand_1080x1920.mp4'), os.path.join(HERE, 'mix.wav')
LAYL = json.load(open(os.path.join(VO, 'layout.json'))); LAY = {l['name']: l for l in LAYL}
WORDS = json.load(open(os.path.join(VO, 'words.json')))
W, H, FPS, RFPS = 1080, 1920, 24, 24                                  # output fps, render fps
DUR = PIC = 52.0
SR = 48000; N = int(DUR * SR)
args = sys.argv[1:]
rng = np.random.default_rng(909)
SHOT = dict(hook=(0, 4.5), sofa=(4.5, 7.6), tv=(7.6, 12.4), door=(12.4, 13.9), window=(13.9, 15.2), hall=(15.2, 17.0),
            basket=(17.0, 18.6), mid=(18.6, 24.2), clock2=(24.2, 25.4), two=(25.4, 29.4), clock4=(29.4, 30.4),
            four=(30.4, 36.0), kitchen=(36.0, 39.2), scratch=(39.2, 40.4), open=(40.4, 43.0), mirror=(43.0, 46.6),
            face=(46.6, 49.8), eyes=(49.8, 52.0))                        # same as the scene's T


def wt(word, after=0.0):
    for w, a, b, o in WORDS:
        if a >= after and w.lower().strip('.,?!') == word.lower(): return a
    raise KeyError(word)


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


V = np.zeros(N); A = np.zeros(N); FX = np.zeros(N)                  # voice, ambience (ducks), effects


def put(bus, sig, at, gain_db=0.0):
    i = int(at * SR); n = min(len(sig), N - i)
    if n > 0: bus[i:i + n] += sig[:n] * db(gain_db)


def room(sig, amt=0.25, sec=0.35, damp=8):
    ir = rng.standard_normal(int(sec * SR)) * np.exp(-tt(sec) * damp); ir = lowp(ir, 4000); ir /= np.abs(ir).sum() / 4
    return sig + amt * np.convolve(sig, ir)[:len(sig)]


# ---------------------------------------------------------------- made here
def lick(sec=0.45, low=350, high=2600, clicks=7):
    """a wet lick: a sticky noise swipe with little tongue clicks, darker and slower when sec is long"""
    n = int(sec * SR); x = np.arange(n) / SR
    env = np.sin(np.pi * x / sec) ** 0.6
    sw = band(rng.standard_normal(n), low, high) * env
    cl = np.zeros(n)
    for _ in range(clicks):
        i = int(rng.uniform(0.05, 0.95) * n); k = int(0.004 * SR)
        cl[i:i + k] += np.hanning(k) * rng.uniform(0.6, 1.4) * np.sin(2 * np.pi * rng.uniform(900, 1800) * np.arange(k) / SR)
    smack = np.zeros(n); k = int(0.03 * SR)
    smack[-k - 10:-10] = np.sin(2 * np.pi * np.linspace(180, 90, k) * np.arange(k) / SR) * np.hanning(k)
    return fade(rms_norm(sw * 0.8 + band(cl, 600, 4000) * 2.0 + smack * 1.2), 0.01, 0.05)


def drip(f0=1100, f1=1900):
    s = tt(0.35); f = f0 + (f1 - f0) * (1 - np.exp(-s / 0.012))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s / 0.05)
    return fade(rms_norm(room(x, 0.5, 0.5, 6)), 0.001, 0.05)


def tick():
    k = int(0.012 * SR); x = band(rng.standard_normal(k), 2000, 6000) * np.hanning(k)
    return rms_norm(np.concatenate([x, np.zeros(int(0.03 * SR))]))


def claws(sec, strokes, lo=700, hi=4200):
    """claws on a wooden door, scratching to get out (as the tent claws in sector_b13, lower and woodier)"""
    s = np.zeros(int(sec * SR))
    for a, d in strokes:
        n = int(d * SR); x = np.arange(n) / SR
        grit = (rng.random(n) < (0.06 + 0.05 * np.sin(2 * np.pi * 21 * x))).astype(float) * rng.uniform(.4, 1, n)
        rasp = band(rng.standard_normal(n), lo, hi) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * x))
        env = np.sin(np.pi * x / d) ** 0.7
        i = int(a * SR); s[i:i + n] += (band(grit, 1200, 5000) * 1.3 + rasp * 0.7) * env
    return fade(rms_norm(s), 0.02, 0.15)


def whimper(sec=0.7, f0=820, f1=1250):
    s = tt(sec); u = s / sec
    f = f0 + (f1 - f0) * np.sin(np.pi * u * 0.8) + 25 * np.sin(2 * np.pi * 7 * s)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.35 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    x = band(x + 0.05 * rng.standard_normal(len(x)), 500, 3500) * np.sin(np.pi * u) ** 0.8
    return fade(rms_norm(room(x, 0.2)), 0.02, 0.1)


def paws(sec, rate=9):
    """little claws on a wooden floor"""
    s = np.zeros(int(sec * SR)); k = int(0.006 * SR)
    for i in range(int(sec * rate)):
        j = int((i / rate + rng.uniform(0, 0.03)) * SR)
        if j + k < len(s): s[j:j + k] += band(rng.standard_normal(k), 2500, 7000) * np.hanning(k) * rng.uniform(0.5, 1)
    return rms_norm(s)


def tv_hum(sec):
    s = tt(sec); x = 0.6 * np.sin(2 * np.pi * 60 * s) + 0.2 * np.sin(2 * np.pi * 15734 / 4 * s) + 0.3 * band(rng.standard_normal(len(s)), 1500, 6000)
    return fade(rms_norm(x), 0.05, 0.05)


# ---------------------------------------------------------------- the voices
for l in LAYL:
    if l['name'] == 'END': continue
    w = wave.open(os.path.join(VO, l['audio'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    x = rms_norm(x); g = 0.0
    if l['name'] == 'tv1':                                             # through the TV speaker, across the room
        x = room(band(x, 280, 4200, 3), 0.18); g = -3.0
    put(V, x, l['offset'], g)

# ---------------------------------------------------------------- ambience (ducks under the voice)
TONE = os.path.join(TF, '01_room_tone.mp3')
NIGHT = [SHOT['hook'], (SHOT['basket'][0], SHOT['four'][1]), SHOT['eyes']]
for a, b in NIGHT:
    put(A, bed(TONE, a, b, 'lowpass=f=1200'), a, -30)                   # the house at night
    put(A, bed(os.path.join(SB, 'crickets.mp3'), a, b, 'lowpass=f=2500'), a, -38)   # outside the window, faint
put(A, bed(TONE, 4.5, 17.0), 4.5, -32)                                   # evening in the living room and hall
put(A, tv_hum(SHOT['tv'][1] - 4.5), 4.5, -40)
put(A, bed(os.path.join(SB, 'birds.mp3'), 36.0, 39.2), 36.0, -27)       # the morning
put(A, bed(TONE, 36.0, 49.8), 36.0, -31)

# ---------------------------------------------------------------- effects
put(FX, lick(0.55), 0.02, -12)                                            # frame 0: the lick (the loop lands on it)
put(FX, clip(os.path.join(TF, '13_lock_turns.mp3'), sec=0.9), SHOT['door'][0] + 0.35, -14)
put(FX, clip(os.path.join(SB, 'lock.mp3'), 'highpass=f=400', sec=0.5), SHOT['window'][0] + 0.35, -16)
put(FX, clip(os.path.join(SB, 'steps.mp3'), 'lowpass=f=3000', sec=1.8), SHOT['hall'][0], -22)
put(FX, paws(1.2), SHOT['hall'][0] + 0.2, -30)
d0 = wt('dripping', 17.0)
for k in range(8): put(FX, drip(1000 + 120 * (k % 3), 1800), d0 - 0.5 + k * 0.95, -27 - 2 * (k % 2))   # from the hall
t2 = wt('tongue', 19.0); put(FX, lick(0.6), t2 - 0.1, -14)
for s in np.arange(17.0, 36.0, 1.0): put(FX, tick(), s, -32)             # the bedroom clock all night
for s in (SHOT['clock2'][0], SHOT['clock4'][0]): put(FX, tick(), s + 0.05, -22)   # louder on the clock shots
put(FX, claws(4.2, [(0.0, 0.8), (1.2, 0.9), (2.5, 1.0)], 600, 3200), wt('scratching', 24.0) - 0.2, -27)   # far off: the bathroom
put(FX, lick(0.5), wt('lick', 26.0) - 0.05, -13)
put(FX, fade(rms_norm(load(os.path.join(SB, 'breath2.mp3'), 'lowpass=f=1400,atempo=0.8')[:int(2.6 * SR)]), 0.3, 0.6), wt('breathed', 30.0) - 0.4, -18)
put(FX, lick(3.0, 200, 1600, 18), wt('licked', 31.0) - 0.1, -11)          # the slow one: much bigger than a dog's
put(FX, clip(os.path.join(TF, '02_drone.mp3'), 'lowpass=f=900', sec=4.0) * np.linspace(0, 1, int(4.0 * SR)), 31.8, -24)
put(FX, claws(1.2, [(0.0, 0.5), (0.6, 0.5)]), SHOT['scratch'][0] + 0.1, -22)   # the marks on the door (memory)
put(FX, clip(os.path.join(TF, '05_bedroom_door.mp3'), sec=1.4), SHOT['open'][0] + 0.05, -14)
put(FX, paws(0.6, 14), SHOT['open'][0] + 0.6, -20); put(FX, whimper(), SHOT['open'][0] + 1.2, -18); put(FX, whimper(0.5, 900, 1150), SHOT['open'][0] + 2.0, -22)
put(FX, drip(1200, 2100), SHOT['mirror'][0] + 0.9, -18)                   # silence at the mirror, one drip into the sink
put(FX, clip(os.path.join(TF, '02_drone.mp3'), 'lowpass=f=700', sec=3.0) * np.linspace(0.2, 1, int(3.0 * SR)), SHOT['mirror'][0] + 0.4, -26)
put(FX, clip(os.path.join(TF, '06_creature_whisper.mp3'), 'lowpass=f=2500', sec=1.6), SHOT['eyes'][0] + 0.5, -18)   # the eyes open
put(FX, clip(os.path.join(TF, '02_drone.mp3'), sec=2.2) * np.linspace(0.3, 1, int(2.2 * SR)), SHOT['eyes'][0] - 0.2, -20)

# ---------------------------------------------------------------- ducking and the final mix
env = uniform_filter1d(maximum_filter1d(np.abs(V), int(0.05 * SR)), int(0.25 * SR))
duck = db(-4) ** np.clip(env / (env.max() * 0.08 + 1e-9), 0, 1)
mix = V + A * duck + FX
mix *= db(-3) / np.max(np.abs(mix))
mix *= db(5)
w = int(0.005 * SR)
g = np.minimum(1.0, db(-4) / np.maximum(maximum_filter1d(np.abs(mix), 2 * w), 1e-9))
g = uniform_filter1d(minimum_filter1d(g, 2 * w), w); mix *= g
st = np.stack([mix, mix], 1)
import scipy.io.wavfile as wf
wf.write(MIX, SR, (st * 32767).astype(np.int16)); print('wrote', MIX)
if '--mix' in args: sys.exit()

# ---------------------------------------------------------------- picture: hook and captions
FONT = 'C:/Windows/Fonts/arialbd.ttf'; FONT_I = 'C:/Windows/Fonts/arialbi.ttf'
if not os.path.exists(FONT_I): FONT_I = FONT
f_hook = ImageFont.truetype(FONT, 80); f_cap = ImageFont.truetype(FONT, 66); f_oth = ImageFont.truetype(FONT_I, 66)
HOOK = ["Something licked my hand", "last night.", "It wasn't my dog."]
HOOK_END = LAY['n1']['end'] + 0.4
CAPW = [w for w in WORDS if w[1] >= HOOK_END - 0.2]
CHUNKS, i = [], 0
while i < len(CAPW):
    n = min(3, len(CAPW) - i) if len(CAPW) - i != 4 else 2
    for k in range(n - 1):
        if CAPW[i + k][0][-1:] in ',.?!:' or CAPW[i + k][3] != CAPW[i + k + 1][3]: n = k + 1; break
    CHUNKS.append(CAPW[i:i + n]); i += n


def overlay(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    ha = 1.0 if t < HOOK_END else max(0.0, 1 - (t - HOOK_END) / 0.3)
    if ha > 0:
        for k, line in enumerate(HOOK):
            d.text((W // 2, 300 + k * 100), line, font=f_hook, fill=(255, 255, 255, int(255 * ha)), stroke_width=8,
                   stroke_fill=(0, 0, 0, int(235 * ha)), anchor='mm')
    if HOOK_END <= t < PIC:
        for ch in CHUNKS:
            if ch[0][1] - 0.05 <= t <= ch[-1][2] + 0.25:
                oth = ch[0][3]; s = ' '.join(w for w, _, _, _ in ch)
                d.text((W // 2, 1440), s, font=f_oth if oth else f_cap, fill=(255, 190, 215) if oth else (255, 255, 255),
                       stroke_width=7, stroke_fill=(0, 0, 0, 235), anchor='mm')
                break
    return im


frames = sorted(glob.glob(os.path.join(FRAMES, '[0-9][0-9][0-9][0-9].png')))
print('frames', len(frames))


def frame_at(t):
    if not frames: return Image.new('RGB', (W, H), (0, 0, 0))
    k = min(len(frames) - 1, int(round(t * RFPS))); return Image.open(frames[k]).convert('RGB')


if '--frames' in args:
    os.makedirs(os.path.join(HERE, 'check'), exist_ok=True)
    for s in args[args.index('--frames') + 1].split(','):
        t = float(s); overlay(frame_at(t), t).save(os.path.join(HERE, 'check', f'check_{t:05.1f}.png'))
    sys.exit()

# a light vignette only (the blocky look stays clean); captions over the top
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = (1 - 0.22 * np.clip(r - 0.5, 0, 1) ** 1.6)[..., None].astype(np.float32)
enc = subprocess.Popen([FF, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT + '.tmp.mp4'],
                       stdin=subprocess.PIPE)
for f in range(int(DUR * FPS)):
    t = f / FPS
    a = np.clip(np.asarray(frame_at(t), np.float32) * VIG + rng.normal(0, 1.5, (H, W))[..., None], 0, 255)
    im = overlay(Image.fromarray(a.astype(np.uint8)), t)
    enc.stdin.write(np.asarray(im, np.uint8).tobytes())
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
