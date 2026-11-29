"""Haru #11 "The Paw" (blocky style): finish the silent render into the final reel.
    python post.py                frames from renders/ (blender/scenes/the_paw.py, 24 fps) -> the_paw_1080x1920.mp4
    python post.py --mix          only the sound (mix.wav)
    python post.py --frames 0,30  check frames (PNG) in check/ instead of the video
Voices: voice/*.wav laid out by voice/layout.json (voice/build_layout.py); Mum's one line is pink italic.
Sounds: reused clips from sector_b13/sfx and tooth_fairy/sfx_preview, plus effects made here: the shop bell (frame 0
and the reset), a dry crack for each finger, the clock tick, a ringing silence while the world is frozen, slow neck
creaks as the heads turn, the world rushing back, Mum humming, a high sting for her eyeless face, the white-flash
whoosh, a nail scratching wood. No music.
Picture: the hook, captions, a WISH 1/3 counter, the freeze graded grey and cold, the white flash into the reset.
-18 LUFS, peaks under -3 dBTP. The last shot (her hand reaching for the paw) loops into frame 0."""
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
OUT, MIX = os.path.join(HERE, 'the_paw_1080x1920.mp4'), os.path.join(HERE, 'mix.wav')
LAYL = json.load(open(os.path.join(VO, 'layout.json'))); LAY = {l['name']: l for l in LAYL}
WORDS = json.load(open(os.path.join(VO, 'words.json')))
W, H, FPS, RFPS = 1080, 1920, 24, 24
DUR = PIC = 95.0
SR = 48000; N = int(DUR * SR)
args = sys.argv[1:]
rng = np.random.default_rng(1111)
CURL = (17.9, 35.6, 62.6)
FREEZE = (19.0, 37.8)
RESET = 63.8
FLASH = (62.85, 63.8)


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
def bell(sec=2.2):
    """a small brass shop bell: a few inharmonic partials, struck twice as the door swings"""
    s = tt(sec); x = np.zeros(len(s))
    for hit, g in ((0.0, 1.0), (0.16, 0.55), (0.34, 0.3)):
        k = s >= hit; u = s[k] - hit
        for f, a, d in ((2093, 1.0, 0.9), (2637, 0.6, 0.6), (3520, 0.4, 0.35), (5274, 0.25, 0.2)):
            x[k] += g * a * np.sin(2 * np.pi * f * u) * np.exp(-u / d)
    return fade(rms_norm(x), 0.001, 0.3)


def crack():
    """a dry finger joint snapping: two sharp clicks and a short splintery crackle"""
    s = tt(0.35); x = np.zeros(len(s))
    for at, g in ((0.0, 1.0), (0.035, 0.7)):
        k = s >= at; u = s[k] - at
        x[k] += g * highp(rng.standard_normal(k.sum()), 1500) * np.exp(-u / 0.006)
    cr = (rng.random(len(s)) < 0.02).astype(float) * np.exp(-s / 0.08)
    x += band(cr, 800, 5000) * 4
    x += 0.6 * np.sin(2 * np.pi * 140 * s) * np.exp(-s / 0.03)
    return fade(rms_norm(x), 0.0005, 0.05)


def tick():
    s = tt(0.06); return fade(rms_norm(band(rng.standard_normal(len(s)), 2500, 7000) * np.exp(-s / 0.004)), 0.0005, 0.01)


def ticks(a, b):
    x = np.zeros(int((b - a) * SR)); tk = tick()
    for k in range(int(b - a) + 1):
        i = int(k * SR); n = min(len(tk), len(x) - i)
        if n > 0: x[i:i + n] += tk[:n] * (1.0 if k % 2 == 0 else 0.8)
    return x


def ring(sec):
    """the ringing in your ears when everything goes silent"""
    s = tt(sec); x = np.sin(2 * np.pi * 7400 * s) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * s)) + 0.3 * band(rng.standard_normal(len(s)), 6000, 9000)
    return fade(rms_norm(x), 1.0, 0.8)


def creak(sec=1.4):
    """a slow neck turn: a dry, stuttering wooden creak"""
    s = tt(sec); f = 90 + 40 * np.sin(np.pi * s / sec)
    pulses = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.97).astype(float)
    x = band(pulses + 0.15 * rng.standard_normal(len(s)), 300, 2200)
    return fade(rms_norm(x * np.sin(np.pi * s / sec)), 0.05, 0.2)


def swell(sec, rise=True):
    """noise sweeping up (the world rushing back, the white flash)"""
    s = tt(sec); u = s / sec if rise else 1 - s / sec
    x = band(rng.standard_normal(len(s)), 300, 9000) * u ** 2.2
    return fade(rms_norm(x), 0.01, 0.03)


def sting(sec=2.6):
    s = tt(sec); x = sum(np.sin(2 * np.pi * f * s) for f in (1318, 1396, 1975)) * np.exp(-s / 1.6)
    x += 0.4 * band(rng.standard_normal(len(s)), 4000, 9000) * np.exp(-s / 0.5)
    return fade(rms_norm(x), 0.002, 0.6)


def hum(sec):
    """Mum humming a little tune at the counter, closed-mouth"""
    notes = [220, 247, 262, 247, 220, 196, 220, 247, 220]
    s = tt(sec); f = np.array([notes[min(int(v / (sec / len(notes))), len(notes) - 1)] for v in s[::240]])
    f = np.interp(s, s[::240], f); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    return fade(rms_norm(lowp(x, 900)), 0.2, 0.4)


def scratch(sec):
    """a nail dragged through wood, stroke after stroke"""
    s = tt(sec); stroke = (np.sin(2 * np.pi * 2.2 * s) > -0.2).astype(float)
    stroke = uniform_filter1d(stroke, int(0.02 * SR))
    x = band(rng.standard_normal(len(s)), 1800, 6500) * stroke * (0.7 + 0.3 * np.sin(2 * np.pi * 37 * s))
    return fade(rms_norm(x), 0.05, 0.2)


def patter(sec=0.6):
    """cereal landing in a bowl"""
    x = np.zeros(int(sec * SR)); tk = tick()
    for _ in range(26):
        i = int(rng.uniform(0, sec - 0.06) * SR); x[i:i + len(tk)] += tk * rng.uniform(0.3, 1)
    return fade(rms_norm(band(x, 1500, 6000)), 0.001, 0.1)


# ---------------------------------------------------------------- the voices
for l in LAYL:
    if l['name'] == 'END': continue
    w = wave.open(os.path.join(VO, l['audio'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    x = rms_norm(x); g = 0.0
    if l['name'] == 'mum1': x = room(x, 0.2); g = -2.0
    put(V, x, l['offset'], g)

# ---------------------------------------------------------------- ambience (none during the freeze)
RT = os.path.join(TF, '01_room_tone.mp3')
put(A, bed(RT, 0, 11.0), 0.0, -32); put(A, bed(os.path.join(TF, '09_bulb_buzz.mp3'), 0, 11.0, 'lowpass=f=2500'), 0.0, -36)
put(A, bed(RT, RESET, DUR), RESET, -32); put(A, bed(os.path.join(TF, '09_bulb_buzz.mp3'), RESET, DUR, 'lowpass=f=2500'), RESET, -36)
put(A, bed(os.path.join(SB, 'birds.mp3'), 11.0, FREEZE[0]), 11.0, -30)                     # a morning outside the window
put(A, bed(RT, 11.0, FREEZE[0]), 11.0, -34)
put(A, bed(RT, FREEZE[1], 47.8), FREEZE[1], -34)                                             # back, but no birds now
put(A, bed(os.path.join(SB, 'wind.mp3'), 47.8, 63.0, 'lowpass=f=1500'), 47.8, -30)          # the street, silent but wind
put(A, ring(FREEZE[1] - FREEZE[0]), FREEZE[0], -40)
put(A, bed(os.path.join(TF, '02_drone.mp3'), 70.8, 91.0, 'lowpass=f=700'), 70.8, -30)       # under the scratches

# ---------------------------------------------------------------- effects
put(FX, bell(), 0.02, -14)                                                                    # frame 0
put(FX, bell(), RESET + 0.03, -13)
put(FX, clip(os.path.join(SB, 'steps.mp3'), 'lowpass=f=3000', sec=1.4), 11.1, -24)
put(FX, ticks(13.4, 19.0), 13.4, -24)
for c0 in CURL: put(FX, crack(), c0, -8)
put(FX, creak(1.6), 27.2, -20)                                                                # Mum's head
for i in range(6): put(FX, creak(1.3), 29.6 + i * 0.35, -26 - i)                             # the street's heads
put(FX, swell(0.9), FREEZE[1] - 0.9, -14)                                                     # sound rushes back
put(FX, patter(), FREEZE[1] + 1.35, -20)                                                      # the cereal lands
put(FX, ticks(FREEZE[1], 40.4), FREEZE[1], -24)
put(FX, hum(5.0), 40.3, -22)
put(FX, sting(), 43.55, -12)                                                                  # her face
put(FX, clip(os.path.join(TF, '07_barefoot_run.mp3'), sec=4.8), 55.4, -14)
put(FX, swell(FLASH[1] - FLASH[0]), FLASH[0], -10)
put(FX, scratch(4.0), 87.0, -18)
put(FX, clip(os.path.join(SB, 'breath2.mp3'), 'highpass=f=200', sec=2.0), 66.6, -26)         # her shaky breath out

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

# ---------------------------------------------------------------- picture: hook, captions, the wish counter
FONT = 'C:/Windows/Fonts/arialbd.ttf'; FONT_I = 'C:/Windows/Fonts/arialbi.ttf'
if not os.path.exists(FONT_I): FONT_I = FONT
f_hook = ImageFont.truetype(FONT, 80); f_cap = ImageFont.truetype(FONT, 66); f_oth = ImageFont.truetype(FONT_I, 66)
f_ctr = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 74)
HOOK = ["This paw gave me", "three wishes. Now I can", "never leave this shop."]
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
    if CURL[0] <= t < RESET:                                            # WISH n/3 (a little pop when a finger cracks)
        n = sum(t >= c0 for c0 in CURL); since = t - CURL[n - 1]
        sc = 1.0 + 0.35 * max(0.0, 1 - since / 0.25)
        f = f_ctr if sc < 1.01 else ImageFont.truetype('C:/Windows/Fonts/impact.ttf', int(74 * sc))
        d.text((W - 70, 210), f'WISH {n}/3', font=f, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0, 235), anchor='rm')
        bw = 190; x0 = W - 70 - bw; y0 = 262
        for k in range(3):                                              # three little bars: the fingers
            col = (220, 40, 40, 255) if k < n else (255, 255, 255, 110)
            d.rectangle((x0 + k * (bw // 3) + 6, y0, x0 + (k + 1) * (bw // 3) - 6, y0 + 14), fill=col, outline=(0, 0, 0, 200), width=3)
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
VIG2 = (1 - 0.45 * np.clip(r - 0.35, 0, 1) ** 1.3)[..., None].astype(np.float32)


def grade(t):
    a = np.asarray(frame_at(t), np.float32); vig = VIG
    if FREEZE[0] <= t < FREEZE[1]:                                     # the world stopped: grey and cold
        g = a.mean(axis=2, keepdims=True); a = (a * 0.3 + g * 0.7) * np.array([0.93, 0.98, 1.07], np.float32)
    elif FREEZE[1] <= t < RESET:                                        # nobody has eyes: a sickly warmth, darker edges
        a = a * np.array([1.04, 1.0, 0.9], np.float32); vig = VIG2
    elif t >= 70.8:                                                     # the scratches: cold
        g = a.mean(axis=2, keepdims=True); a = (a * 0.75 + g * 0.25) * np.array([0.95, 0.98, 1.05], np.float32)
    if FLASH[0] <= t < FLASH[1]:                                       # wish 3: burn to white
        k = ((t - FLASH[0]) / (FLASH[1] - FLASH[0])) ** 1.5; a = a * (1 - k) + 255 * k
    if RESET <= t < RESET + 0.35:                                       # and out of the white into the shop
        k = 1 - (t - RESET) / 0.35; a = a * (1 - k) + 255 * k
    for c0 in (CURL[0], CURL[1]):                                       # a jolt of light on each crack
        if c0 <= t < c0 + 0.12: a = a * 1.35
    a = np.clip(a * vig + rng.normal(0, 1.5, (H, W))[..., None], 0, 255)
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
