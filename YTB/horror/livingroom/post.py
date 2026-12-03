"""Haru #19 "Don't Let Go", after SCP-002 "The Living Room" (SCP Wiki, author unknown, CC BY-SA 3.0), our own design.
    py post.py                 ->  livingroom_en_1080x1920.mp4 (+ _small)
    py post.py --mix           only the sound (mix_en.wav)
    py post.py --frames 0,44   check frames with captions in check/
Voices: Haru (Samara X), the partner as the room uses him (Mark, warped; pink italic caption), Artlist.
Sound: the room's signature is slow wet breathing and an old radio song playing inside the flesh. The hum of the power
dies on "died" and the radio plays on; red-light heartbeat; the radio comes close and cosy inside; it stops before
she melts, and only fabric creaks are left. -18 LUFS, peaks under -3 dBTP."""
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
from anim import st, en, at, T_STAMP, T_PHOTO, T_ALIVE, T_NEXT, T_TRUCK, T_GRIP, T_CABLE, T_CUT, T_RED, T_SLIP, T_FOUND, T_ROOM, T_WIN, T_MELT, T_END, T_SLOT, T_BLACK, STAGES

FF = imageio_ffmpeg.get_ffmpeg_exe()
SB = os.path.join(HERE, '..', 'sector_b13', 'sfx'); TF = os.path.join(HERE, '..', 'tooth_fairy', 'sfx_preview')
OUT, MIX = os.path.join(HERE, 'livingroom_en_1080x1920.mp4'), os.path.join(HERE, 'mix_en.wav')
LAYL = json.load(open(os.path.join(VO, 'layout_en.json'))); LAY = {l['name']: l for l in LAYL}
WORDS = json.load(open(os.path.join(VO, 'words_en.json'), encoding='utf-8'))
W, H, FPS = 1080, 1920, 24
DUR = LAY['END']['start']
SR = 48000; N = int(DUR * SR)
args = sys.argv[1:]
rng = np.random.default_rng(1919)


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


def radio(sec):
    """an old song on a cheap radio: a slow waltz in A minor, soft reedy tone, crackle and a little wow"""
    notes = [69, 72, 76, 74, 72, 71, 69, 64, 65, 69, 72, 71, 69, 68, 69, 0, 69, 72, 76, 79, 77, 76, 74, 72, 71, 72, 74, 76, 72, 69, 0, 0]
    beat = 0.42; s = tt(sec); x = np.zeros(len(s)); wow = 1 + 0.004 * np.sin(2 * np.pi * 0.7 * s)
    for k in range(int(sec / beat) + 1):
        n = notes[k % len(notes)]
        if not n: continue
        f = 440 * 2 ** ((n - 69) / 12); i0 = int(k * beat * SR); L = min(int(beat * 1.6 * SR), len(s) - i0)
        if L <= 0: break
        u = np.arange(L) / SR; ph = np.cumsum(f * wow[i0:i0 + L]) / SR
        x[i0:i0 + L] += (np.sin(2 * np.pi * ph) + 0.4 * np.sin(4 * np.pi * ph) + 0.2 * np.sign(np.sin(2 * np.pi * ph))) * np.exp(-u / 0.5) * (1 - np.exp(-u / 0.01))
        if k % 3 == 0:                                                     # the waltz bass
            fb = f / 4; x[i0:i0 + L] += 0.5 * np.sin(2 * np.pi * fb * u) * np.exp(-u / 0.35)
    x = band(x, 300, 3200, 4)
    cr = (rng.random(len(s)) < 0.0015) * rng.standard_normal(len(s)) * 2 + band(rng.standard_normal(len(s)), 1500, 6000) * 0.04
    return rms_norm(x + cr)


def breathing(sec, per=3.2):
    """the room breathing: slow, wet, enormous"""
    s = tt(sec); n = rng.standard_normal(len(s))
    env = (0.5 + 0.5 * np.sin(2 * np.pi * s / per - np.pi / 2)) ** 1.5
    x = lowp(n, 380) * env + band(n, 600, 2200) * env ** 3 * 0.25
    wet = (rng.random(len(s)) < 0.0008) * env
    x += band(wet * rng.standard_normal(len(s)) * 30, 800, 3000)
    return fade(rms_norm(x), 0.5, 0.5)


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


# ---------------------------------------------------------------- the voices
for l in LAYL:
    if l['name'] == 'END': continue
    w = wave.open(os.path.join(VO, LANG, l['audio'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    put(V, rms_norm(x) * (1.1 if l['name'] == 'n9' else 1.0), l['offset'])

# ---------------------------------------------------------------- the sound
put(FX, swish(0.4, 800, 5000), 0.0, -18)                                                                   # the page
put(STG, cut(boom(2.0), 1.2, 0.6), 0.02, -12)
put(FX, stamp(), T_STAMP, -4); put(STG, cut(boom(2.0), 0.9, 0.5), T_STAMP, -10)
put(STG, riser(T_ALIVE - T_PHOTO, 0.6), T_PHOTO, -14)                                                       # into the photo
put(STG, cut(boom(3.0), 1.8, 0.8), T_ALIVE, -2); put(STG, cut(braam(3.0, 46), 1.4, 0.7), T_ALIVE, -8)      # it comes alive

# the room's signature: breathing and the radio, from the moment it is alive to the moment she melts
RAD = radio(T_MELT - T_ALIVE + 0.2)
tr = np.arange(len(RAD)) / SR + T_ALIVE
close = np.clip((tr - st('n9')) / (T_ROOM - st('n9')), 0, 1)                                                # muffled outside, close inside
RAD = lowp(RAD, 900) * (1 - close) * 0.8 + RAD * close
gain = np.ones(len(tr))
for a0, a1, gdb in ((st('n2') - 0.2, st('n4') - 0.2, -14), (T_TRUCK, st('n4') - 0.2, -30)):                # quieter over the photos and the road
    m = (tr >= a0) & (tr < a1); gain[m] = db(gdb)
RAD *= gain
RAD[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))                                                  # it stops dead
put(A, RAD, T_ALIVE, -20)
put(A, breathing(T_MELT - T_ALIVE), T_ALIVE, -18)
put(A, hum(T_CUT - T_ALIVE), T_ALIVE, -30)                                                                  # the power's hum, until it dies
put(A, bed(os.path.join(TF, '02_drone.mp3'), T_CUT - T_ALIVE), T_ALIVE, -30)

put(A, bed(os.path.join(SB, 'wind.mp3'), T_TRUCK - st('n2') + 0.2, 'lowpass=f=2000'), st('n2') - 0.2, -26)   # Portugal
put(FX, bell(330), st('n2') + 0.3, -22)
put(STG, cut(boom(2.0), 1.4, 0.6), T_NEXT - 0.05, -8); put(FX, swish(0.35), T_NEXT - 0.3, -14)
put(FX, typewriter(18), st('n3') - 0.1, -18); put(FX, stamp(), at('n3', 0.3), -10)                         # the order
put(A, engine(st('n4') - T_TRUCK + 0.2), T_TRUCK - 0.1, -20)                                                # the truck at night
for k in range(4): put(FX, stamp() * 0.2, st('n5') - 0.1 + k * 0.5, -24)                                  # pins on the board
put(STG, cut(braam(3.0, 52), 1.2, 0.6), en('n5') - 0.4, -14)                                                # slot 8
put(FX, beep(), T_CABLE + 0.2, -20); put(FX, beep(), T_CABLE + 1.2, -20)                                    # the charge light
put(FX, bed(os.path.join(TF, '12_power_off.mp3'), 1.6), T_CUT - 0.05, -6)                                   # the power dies
put(STG, cut(boom(2.5), 1.4, 0.7), T_CUT, -6)
put(STG, heartbeat(10, 84), T_RED, -12)                                                                     # the red light
put(FX, bed(os.path.join(SB, 'breath2.mp3'), 2.0), T_SLIP - 0.4, -20)                                       # hers, when the hand goes
put(STG, riser(T_FOUND - T_SLIP, 0.7), T_SLIP, -12)
put(FX, creak(0.7), T_FOUND - 0.4, -10); put(STG, cut(boom(2.0), 1.0, 0.5), T_FOUND, -6)                   # it takes her hand
put(A, bed(os.path.join(TF, '01_room_tone.mp3'), T_MELT - T_ROOM + 0.3), T_ROOM - 0.1, -30)                 # someone's home
put(STG, cut(boom(2.5), 1.2, 0.6), T_ROOM, -10)
put(FX, bed(os.path.join(SB, 'steps.mp3'), T_MELT - T_WIN, 'lowpass=f=700'), T_WIN, -30)                   # the searchers, muffled
for k in range(len(STAGES)): put(FX, creak(0.55), T_MELT + 0.05 + k * 0.6, -6 - k)                          # she sinks, stage by stage
put(STG, bed(os.path.join(TF, '02_drone.mp3'), T_SLOT - T_MELT + 0.3), T_MELT, -26)
put(FX, flash(), T_SLOT - 0.05, -6); put(STG, cut(boom(2.0), 0.6, 0.3), T_SLOT, -12)                        # slot 8
i = int(T_BLACK * SR); V[i:] = 0; A[i:] = 0; FX[i:] = 0; STG[i:] *= np.linspace(1, 0, N - i) ** 3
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
HOOK = ['Never be alone with it.']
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
