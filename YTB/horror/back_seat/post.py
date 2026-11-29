"""Haru #10 "The Back Seat" (blocky style): finish the silent render into the final reel.
    python post.py                frames from renders/full (blender/scenes/back_seat.py, 24 fps) -> back_seat_1080x1920.mp4
    python post.py --mix          only the sound (mix.wav)
    python post.py --frames 0,30  check frames (PNG) in check/ instead of the video
Voices: voice/*.wav laid out by voice/layout.json (voice/build_layout.py); the trucker is muffled by the car window.
Sounds: reused clips from sector_b13/sfx and tooth_fairy/sfx_preview, plus effects made here (engine, the truck's
diesel, a thump on every high-beam flash, the skid, the horn, the tape rewind into the replay). The man's breathing is
faintly there all drive and only clear in the replay. The replay picture is cooler and washed, with a rewind smear in.
-18 LUFS, peaks under -3 dBTP. Ends on the empty back seat and loops to frame 0 (her eyes in the mirror, the flash)."""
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
OUT, MIX = os.path.join(HERE, 'back_seat_1080x1920.mp4'), os.path.join(HERE, 'mix.wav')
LAYL = json.load(open(os.path.join(VO, 'layout.json'))); LAY = {l['name']: l for l in LAYL}
WORDS = json.load(open(os.path.join(VO, 'words.json')))
W, H, FPS, RFPS = 1080, 1920, 24, 24
DUR = PIC = 52.0
SR = 48000; N = int(DUR * SR)
args = sys.argv[1:]
rng = np.random.default_rng(1010)
REPLAY = (35.6, 45.5)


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


V = np.zeros(N); A = np.zeros(N); FX = np.zeros(N)


def put(bus, sig, at, gain_db=0.0):
    i = int(at * SR); n = min(len(sig), N - i)
    if n > 0: bus[i:i + n] += sig[:n] * db(gain_db)


def room(sig, amt=0.25, sec=0.35, damp=8):
    ir = rng.standard_normal(int(sec * SR)) * np.exp(-tt(sec) * damp); ir = lowp(ir, 4000); ir /= np.abs(ir).sum() / 4
    return sig + amt * np.convolve(sig, ir)[:len(sig)]


# ---------------------------------------------------------------- made here
def engine(sec, rpm_fn, inside=True):
    """a small car engine: a low pulse whose pitch follows rpm_fn(t), with road roar under it"""
    s = tt(sec); ks = s[::480]; f = np.interp(s, ks, np.array([rpm_fn(x) for x in ks]))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph) + 0.6 * lowp(rng.standard_normal(len(s)), 400)
    return fade(rms_norm(lowp(x, 700 if inside else 1500)), 0.2, 0.2)


def diesel(sec):
    s = tt(sec); ph = 2 * np.pi * np.cumsum(32 + 3 * np.sin(2 * np.pi * 0.4 * s)) / SR
    x = np.sign(np.sin(ph)) * 0.6 + np.sin(2 * ph) + 0.8 * lowp(rng.standard_normal(len(s)), 300)
    return fade(rms_norm(lowp(x, 500)), 0.3, 0.3)


def thump():
    s = tt(0.9); x = np.sin(2 * np.pi * (55 + 40 * np.exp(-s / 0.05)) * s) * np.exp(-s / 0.18)
    w = band(rng.standard_normal(len(s)), 300, 3000) * np.exp(-s / 0.12) * 0.25
    return fade(rms_norm(x + w), 0.002, 0.2)


def skid(sec=0.9):
    s = tt(sec); sq = np.sin(2 * np.pi * np.cumsum(1250 + 120 * np.sin(2 * np.pi * 9 * s)) / SR)
    x = band(rng.standard_normal(len(s)), 400, 3500) + 0.5 * sq
    return fade(rms_norm(x * np.sin(np.pi * s / sec) ** 0.5), 0.02, 0.2)


def horn(sec=0.8):
    s = tt(sec); x = np.sign(np.sin(2 * np.pi * 310 * s)) + np.sign(np.sin(2 * np.pi * 392 * s))
    return fade(rms_norm(band(x, 250, 2500)), 0.01, 0.08)


def rewind(sec=0.45):
    s = tt(sec); f = 2000 + 6000 * (s / sec)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 38 * s))) + 0.4 * band(rng.standard_normal(len(s)), 2000, 8000)
    return fade(rms_norm(x), 0.01, 0.05)


def hiss(sec=0.8):
    s = tt(sec); return fade(rms_norm(highp(rng.standard_normal(len(s)), 2500) * np.exp(-s / 0.35)), 0.005, 0.1)


def rev(dt):                                                             # engine pitch follows the drive's speed
    if dt < 23.4: return 46.0
    if dt < 25.0: return 46.0 + 26.0 * (dt - 23.4) / 1.6
    if dt < 28.6: return 72.0
    return max(20.0, 72.0 - 50.0 * (dt - 28.6) / 0.9)


# ---------------------------------------------------------------- the voices
for l in LAYL:
    if l['name'] == 'END': continue
    w = wave.open(os.path.join(VO, l['audio'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    x = rms_norm(x); g = 0.0
    if l['name'] == 'tr1':                                             # shouting through her window
        x = room(lowp(highp(x, 180), 2600), 0.15); g = -1.5
    put(V, x, l['offset'], g)

# ---------------------------------------------------------------- ambience (ducks under the voice)
put(A, bed(os.path.join(TF, '09_bulb_buzz.mp3'), 5.2, 12.3, 'lowpass=f=3000'), 5.2, -30)   # the forecourt lights
put(A, bed(os.path.join(SB, 'crickets.mp3'), 5.2, 12.3), 5.2, -32)
put(A, bed(os.path.join(SB, 'crickets.mp3'), 28.2, 35.6), 28.2, -34)
put(A, bed(os.path.join(SB, 'crickets.mp3'), 45.5, 52.0), 45.5, -32)
for a, b, inside, dt0, sp in ((0, 5.2, True, 18.6, 0.5), (12.3, 14.6, False, 12.3, 1.0), (14.6, 28.6, True, 14.6, 1.0),
                              (35.6, 45.5, True, 17.2, 0.6)):
    put(A, engine(b - a, lambda x, dt0=dt0, sp=sp: rev(dt0 + x * sp), inside), a, -21 if inside else -26)
dl = diesel(28.6 - 14.6); put(A, dl * np.clip(np.linspace(-0.2, 1.6, len(dl)), 0.05, 1.0), 14.6, -18)   # the truck closing in
put(A, diesel(5.2), 0.0, -20); put(A, diesel(9.9), 35.6, -20)
put(A, diesel(6.0) * np.linspace(1, 0.4, int(6.0 * SR)), 28.6, -22)

# ---------------------------------------------------------------- effects
f1 = wt('flash', 17.0)
FLASH = [0.02, 2.75, 17.45, f1, wt('flash', f1 + 0.1), 22.6, 26.4, 36.7, 38.7, 41.35, 43.8]
for e in FLASH: put(FX, thump(), e, -12)
put(FX, clip(os.path.join(SB, 'lock.mp3'), 'highpass=f=300', sec=0.4), 5.4, -24)             # the nozzle clicks in
put(FX, fade(rms_norm(band(rng.standard_normal(int(1.2 * SR)), 300, 2500)), 0.1, 0.3), 5.6, -32)   # fuel running
put(FX, clip(os.path.join(SB, 'steps.mp3'), 'lowpass=f=3000', sec=1.6), 6.7, -26)
put(FX, clip(os.path.join(TF, '05_bedroom_door.mp3'), 'lowpass=f=2200', sec=1.2), 9.9, -27)   # a car door, very quiet
put(FX, horn(0.7), 26.0, -16)
put(FX, skid(), 28.6, -14)
put(FX, hiss(), 29.8, -22)                                                                      # the truck's air brakes
put(FX, clip(os.path.join(TF, '05_bedroom_door.mp3'), sec=0.8), 30.2, -16)                     # his cab door
put(FX, clip(os.path.join(SB, 'steps.mp3'), sec=1.6), 30.4, -16)                               # running at her car
put(FX, clip(os.path.join(TF, '11_door_knocks_variations.mp3'), 'lowpass=f=2200', sec=1.4), 31.95, -12)   # fists on the glass
def rasp(sec, period=3.4):
    """his breathing: slow, dry air through the nose, no voice in it at all (a recorded breath read as a moan):
    filtered noise only, a short inhale and a longer flat exhale, with a little grit on each exhale"""
    s = tt(sec); ph = (s % period) / period
    inh = np.clip(np.sin(np.pi * ph / 0.35), 0, 1) * (ph < 0.35)
    exh = np.clip(np.sin(np.pi * (ph - 0.42) / 0.5), 0, 1) * ((ph > 0.42) & (ph < 0.92))
    n = rng.standard_normal(len(s))
    x = band(n, 900, 3800) * inh * 0.6 + band(n, 350, 1600) * exh ** 1.5
    grit = (rng.random(len(s)) < 0.004).astype(float) * exh
    x = x + band(grit, 600, 2500) * 3.0
    return fade(rms_norm(x), 0.3, 0.6)


put(FX, rasp(10.0), 14.6, -44)                                                                  # there all along, barely
put(FX, rasp(9.9), 35.6, -24)                                                                   # and close in the replay
put(FX, rewind(), 35.2, -16)
put(FX, clip(os.path.join(TF, '05_bedroom_door.mp3'), sec=1.2), 45.9, -15)                     # the back door swings open
put(FX, clip(os.path.join(SB, 'steps.mp3'), 'lowpass=f=2500', sec=2.2), 46.4, -18)            # someone running off
put(FX, clip(os.path.join(TF, '02_drone.mp3'), 'lowpass=f=800', sec=3.0) * np.linspace(0.2, 1, int(3.0 * SR)), 49.3, -24)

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
HOOK = ["A truck followed me home", "last night, flashing its", "high beams the whole way."]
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


yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
VIG = (1 - 0.22 * np.clip(r - 0.5, 0, 1) ** 1.6)[..., None].astype(np.float32)


def grade(t):
    a = np.asarray(frame_at(t), np.float32)
    if REPLAY[0] <= t < REPLAY[1]:                                    # the replay: cooler and washed, like a memory
        g = a.mean(axis=2, keepdims=True); a = (a * 0.55 + g * 0.45) * np.array([0.92, 0.98, 1.08], np.float32)
    if 35.2 <= t < 35.6:                                              # rewind: rows tear sideways, the picture brightens
        k = (t - 35.2) / 0.4
        for y0 in range(0, H, 48):
            a[y0:y0 + 24] = np.roll(a[y0:y0 + 24], int(rng.integers(-120, 120) * k), axis=1)
        a = a * (1 + 0.8 * k)
    a = np.clip(a * VIG + rng.normal(0, 1.5, (H, W))[..., None], 0, 255)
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
