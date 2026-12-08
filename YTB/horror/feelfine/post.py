"""SCP series reel 8 "I Feel Fine", after SCP-008 "Zombie Plague" (SCP Wiki, CC BY-SA 3.0).
    py post.py                 ->  feelfine_en_1080x1920.mp4 (+ _small)
    py post.py --mix           only the sound (mix_en.wav)
    py post.py --frames 0,44   check frames with captions in check/
Voices: Artlist "Spuds Oxley - Grandpa" (narrator) and "Shadow" (Reyes). Every effect is a real recording from Pixabay
(sfx/picks.json), none made in code. -18 LUFS, peaks under -3 dBTP."""
import os, sys, json, wave, subprocess, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.signal import butter, sosfilt
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); VO = os.path.join(HERE, 'voice'); RAW = os.path.join(HERE, 'sfx', 'raw')
sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import st, en, W_, T_PLAGUE, T_NOWAY, T_TORE, T_ONLY, T_BURN, T_KEPT, T_WALK, T_BURNS, T_DEAD, T_CUT, T_KNOCK, KNOCKS, T_FLIP, T_CARD, T_CTA

LANG = 'en'; FF = imageio_ffmpeg.get_ffmpeg_exe()
OUT, MIX = os.path.join(HERE, 'feelfine_en_1080x1920.mp4'), os.path.join(HERE, 'mix_en.wav')
LAYL = json.load(open(os.path.join(VO, 'layout_en.json'))); LAY = {l['name']: l for l in LAYL}
WORDS = json.load(open(os.path.join(VO, 'words_en.json'), encoding='utf-8'))
W, H, FPS = 1080, 1920, 24
DUR = LAY['END']['start']
SR = 48000; N = int(DUR * SR)
args = sys.argv[1:]


def db(x): return 10 ** (x / 20)


def load(name, af=None):
    p = os.path.join(RAW, name + '.mp3')
    cmd = [FF, '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)


def rms_norm(x, ref=db(-20)):
    a = np.abs(x); act = a[a > a.max() * 0.05] if a.max() > 0 else a
    r = np.sqrt(np.mean(act ** 2)) if len(act) else 1.0
    return x * ref / max(r, 1e-9)


def fade(x, fin=0.05, fout=0.2):
    x = x.copy(); a, b = min(int(fin * SR), len(x)), min(int(fout * SR), len(x))
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b)
    return x


V = np.zeros(N); A = np.zeros(N); FX = np.zeros(N)


def put(bus, sig, t, g=0.0):
    i = int(t * SR); n = min(len(sig), N - i)
    if n > 0 and i >= 0: bus[i:i + n] += sig[:n] * db(g)


def bed(name, a, b, g, af=None, fi=0.4, fo=0.4, skip=0.0):
    """loop a clip from a to b (seconds on our timeline), crossfading the joins"""
    x = rms_norm(load(name, af))[int(skip * SR):]; L = int((b - a) * SR); xf = int(0.3 * SR)
    out = np.zeros(L + xf); i = 0
    while i < L:
        seg = fade(x[:min(len(x), L + xf - i)], 0.3 if i else 0, 0.3); out[i:i + len(seg)] += seg; i += len(x) - xf
    put(A, fade(out[:L], fi, fo), a, g)


def fx(name, t, g=0.0, dur=None, skip=0.0, fi=0.005, fo=0.05, af=None, bus=None):
    """a one-shot: skip seconds into the clip, keep dur seconds, land at t"""
    x = rms_norm(load(name, af))[int(skip * SR):]
    if dur: x = x[:int(dur * SR)]
    put(FX if bus is None else bus, fade(x, fi, fo), t, g)


# ---------------------------------------------------------------- the voices
for l in LAYL:
    if l['name'] == 'END': continue
    w = wave.open(os.path.join(VO, LANG, l['audio'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    put(V, rms_norm(x, db(-20 if l['name'] != 'r9' else -23)), l['offset'])

# ---------------------------------------------------------------- the beds
bed('amb_facility', 0.0, T_CARD, -17, fi=0.2)
bed('amb_drone', st('n5') - 0.2, T_FLIP, -21, fi=2.0)
bed('alarm', T_NOWAY, st('n2'), -30, af='lowpass=f=2500')                                 # far off, behind the sealed door
bed('heartbeat', st('r3'), T_KEPT, -24)
bed('clock', st('n4'), st('n5'), -20)
bed('steps2', T_WALK - 0.3, st('n6') - 0.1, -12, af='lowpass=f=700,highpass=f=80', fi=0.2)   # him pacing, behind his door
bed('furnace', T_BURNS - 0.3, st('n7') - 0.1, -14, fi=0.3)
bed('static', st('n7') - 0.1, T_DEAD + 0.15, -18, fo=0.05)
bed('heartbeat', T_KNOCK - 0.3, T_FLIP, -15, fi=0.5)
bed('ring', st('r9'), T_FLIP, -30, fi=1.0)
bed('fire', T_FLIP, T_CARD, -6, fi=0.02, fo=0.05, skip=2.4)                                 # 8:00:00: it burns
bed('amb_drone', T_CTA, DUR, -30, fi=0.8, fo=1.0)

# ---------------------------------------------------------------- the one-shots (each clip's hit point measured: stamp 0.55, glove 0.4)
fx('paper', 0.05, -14, dur=1.2)
fx('marker', T_PLAGUE + 0.1, -14, dur=0.6)                                                   # EUCLID ringed
fx('boom', T_NOWAY - 0.05, -8)                                                               # the sealed door
fx('glove', T_TORE + 0.15 - 0.4, -4)                                                         # the glove splits
fx('hit_whoosh', T_ONLY - 0.15, -14)                                                         # her eyes
fx('stamp', st('n4') - 0.55, -10)                                                            # three hours later: a hard cut
fx('whoosh', T_KEPT - 0.3, -18)
fx('burn_flash', T_BURNS - 0.1, -8)                                                          # the vents light
fx('lights_off', T_DEAD - 0.05, -10)                                                         # the radio dies
fx('snip', T_CUT, -2, skip=0.4, dur=0.5)                                                     # the line, cut
for k in range(1, 4): fx('beep', T_CUT + k * 0.14 + 0.25, -24 - 2 * k, dur=0.25)             # the timer starts
fx('beep', st('n8') - 0.55, -16, dur=0.3)
for k, t0 in enumerate(KNOCKS): fx('knock', t0 - 0.07, -1 + k, skip=1.30, dur=0.9)          # three slow knocks
fx('hit_whoosh', st('n10') - 0.15, -16)
fx('alarmbeep', T_FLIP - 0.02, -6, dur=1.2)                                                  # 08:00:00
fx('boom', T_FLIP + 0.15, -4)
fx('boom', T_CARD, -8)                                                                       # RULE 008
fx('whoosh', T_CTA - 0.2, -16)                                                               # the full-file card

# quiet before the knocks: the beds drop out under "Something knocked"
i0, i1 = int((T_KNOCK - 0.6) * SR), int((T_KNOCK - 0.2) * SR); A[i0:i1] *= np.linspace(1, 0.25, i1 - i0)
i2 = int((st('r9')) * SR); A[i1:i2] *= 0.25
i = int(T_CARD * SR); j = int(T_CTA * SR); A[i:j] *= 0.0                                     # the rule card: only the boom

# ---------------------------------------------------------------- ducking and the final mix
env = uniform_filter1d(maximum_filter1d(np.abs(V), int(0.05 * SR)), int(0.25 * SR))
vo = np.clip(env / (env.max() * 0.08 + 1e-9), 0, 1)
duck = db(-6) ** vo
mix = V + A * duck + FX * (0.65 + 0.35 * duck)
mix *= db(-3) / np.max(np.abs(V))
w = int(0.005 * SR)
g = np.minimum(1.0, db(-4) / np.maximum(maximum_filter1d(np.abs(mix), 2 * w), 1e-9))
mix *= uniform_filter1d(minimum_filter1d(g, 2 * w), w)
import scipy.io.wavfile as wf
wf.write(MIX, SR, (np.stack([mix, mix], 1) * 32767).astype(np.int16)); print('wrote', MIX)
if '--mix' in args: sys.exit()

# ---------------------------------------------------------------- picture: the hook, the captions (Reyes in pink italic)
f_hook = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 72); f_cap = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 66)
f_oth = ImageFont.truetype('C:/Windows/Fonts/arialbi.ttf', 96)
HOOK = ['It kills everyone', 'it touches.']
HOOK_END = T_NOWAY
CHUNKS, i = [], 0
while i < len(WORDS):
    n = min(3, len(WORDS) - i) if len(WORDS) - i != 4 else 2
    for k in range(n - 1):
        if WORDS[i + k][0][-1:] in ',.?!:' or WORDS[i + k][3] != WORDS[i + k + 1][3]: n = k + 1; break
    CHUNKS.append(WORDS[i:i + n]); i += n


def overlay(im, t):
    d = ImageDraw.Draw(im, 'RGBA')
    if t >= T_FLIP: return im                                       # nothing over the flash, the rule and the CTA card
    ha = 1.0 if t < HOOK_END else max(0.0, 1 - (t - HOOK_END) / 0.3)
    if ha > 0:
        for k, line in enumerate(HOOK):
            d.text((W // 2, 1700 + k * 96), line, font=f_hook, fill=(255, 255, 255, int(255 * ha)), stroke_width=8,
                   stroke_fill=(0, 0, 0, int(235 * ha)), anchor='mm')
    if t < HOOK_END: return im
    for ch in CHUNKS:
        if ch[0][1] - 0.05 <= t <= ch[-1][2] + 0.25:
            s = ' '.join(w[0] for w in ch); cy = 1450
            if ch[0][3]: d.text((W // 2, cy), s, font=f_oth, fill=(255, 140, 190), stroke_width=8, stroke_fill=(0, 0, 0, 235), anchor='mm')
            else: d.text((W // 2, cy), s, font=f_cap, fill=(255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0, 235), anchor='mm')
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
