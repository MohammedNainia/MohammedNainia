"""Haru #22 "Never Think of a Lock", after SCP-005 "Skeleton Key" (author unknown, SCP Wiki, CC BY-SA 3.0).
    py post.py                 ->  skeleton_en_1080x1920.mp4 (+ _small)
    py post.py --mix           only the sound (mix_en.wav)
    py post.py --frames 0,44   check frames with captions in check/
Voice: Haru (Samara X). Sounds: SFX Kit by Wyzowl (CC0, ../sfxkit), earlier packs (../sector_b13/sfx/SOURCES.md, tooth_fairy);
Haru's breathing, strain and gasp were performed by Artlist voices (sfx/). -18 LUFS, peaks under -3 dBTP."""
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
from anim import st, en, at, T_UNLOCK, T_PAD, T_SINK, T_GREEN1, T_TURN, T_STAMP, T_MOVE, T_TOUCH, T_CLICK, T_LIGHTS, T_CROSS, T_DOTS, T_OPENH, T_BLACK, T_SHOT, T_GRASS, T_CARD

FF = imageio_ffmpeg.get_ffmpeg_exe()
SB = os.path.join(HERE, '..', 'sector_b13', 'sfx'); TF = os.path.join(HERE, '..', 'tooth_fairy', 'sfx_preview')
OUT, MIX = os.path.join(HERE, 'skeleton_en_1080x1920.mp4'), os.path.join(HERE, 'mix_en.wav')
LAYL = json.load(open(os.path.join(VO, 'layout_en.json'))); LAY = {l['name']: l for l in LAYL}
WORDS = json.load(open(os.path.join(VO, 'words_en.json'), encoding='utf-8'))
W, H, FPS = 1080, 1920, 24
DUR = LAY['END']['start']
SR = 48000; N = int(DUR * SR)
args = sys.argv[1:]
rng = np.random.default_rng(2222)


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


KS = os.path.join(HERE, 'sfx')


def snd(name, sec=None, af=None, fi=0.01, fo=0.05):
    """a real sound, normalised; cut to sec if given"""
    x = rms_norm(load(name, af))
    if sec: x = x[:int(sec * SR)]
    return fade(x, fi, fo)


KIT = os.path.join(HERE, '..', 'sfxkit')                                                     # SFX Kit by Wyzowl, CC0


def kit(name, gain_sync=True):
    """an SFX Kit sound and its sync point (start it at the moment minus sync)"""
    meta = {s['id']: s for s in json.load(open(os.path.join(KIT, 'sounds.json'), encoding='utf-8'))}[name]
    return rms_norm(load(os.path.join(KIT, name + '.wav'))), meta['sync']['at']


def kput(bus, name, moment, gain_db=0.0):
    x, sy = kit(name); put(bus, x, moment - sy, gain_db)


def beep(n=2, f=1760):
    """a keypad's short double beep"""
    x = np.zeros(int(0.32 * SR)); s = tt(0.08)
    for k in range(n): b = np.sin(2 * np.pi * f * s) * np.sin(np.pi * s / 0.08) ** 0.5; i = int(k * 0.14 * SR); x[i:i + len(b)] += b
    return rms_norm(x)


def hum(sec, f=60):
    s = tt(sec); return fade(rms_norm(sum(np.sin(2 * np.pi * f * h * s) / h for h in (1, 2, 3)) + 0.2 * band(rng.standard_normal(len(s)), 100, 400)), 0.3, 0.3)


# ---------------------------------------------------------------- the voices
for l in LAYL:
    if l['name'] == 'END': continue
    w = wave.open(os.path.join(VO, LANG, l['audio'] + '.wav'))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    put(V, rms_norm(x), l['offset'])

# ---------------------------------------------------------------- the sound (SFX Kit, CC0; Haru's breathing and gasp by Artlist voices; earlier packs)
WIND = os.path.join(SB, 'wind.mp3'); CRICK = os.path.join(SB, 'crickets.mp3'); STEPS = os.path.join(SB, 'steps.mp3'); DOOR = os.path.join(TF, '05_bedroom_door.mp3')
put(FX, cut(kit('mechanical-lock-light')[0], 0.6, 0.1), 0.0, -2)                                           # a dry click at 0.0
put(FX, swish(0.4, 800, 5000), 0.05, -18); put(STG, cut(boom(2.0), 1.2, 0.6), 0.02, -14)
kput(STG, 'reverse-whoosh-long-strong', 1.95, -14)                                                          # into the photo
put(A, bed(os.path.join(KIT, 'bass-rumble-long.wav'), T_PAD - 1.6, None, 0.6, 0.6), 1.6, -22)
kput(FX, 'mechanical-lock-heavy', T_UNLOCK, -2); put(FX, beep(), T_UNLOCK + 0.05, -14)                    # the case unlocks itself
kput(FX, 'mechanical-ratchet-heavy', T_UNLOCK + 0.25, -10); kput(STG, 'boom-hit-strong', T_UNLOCK, -10)
kput(FX, 'mechanical-ratchet-heavy', T_SINK, -6); kput(FX, 'mechanical-ratchet-light', T_SINK + 0.4, -8)  # it sinks into the keypad
kput(FX, 'mechanical-lock-heavy', T_GREEN1, -2); put(FX, beep(), T_GREEN1 + 0.05, -12)
kput(FX, 'mechanical-latch-heavy', T_TURN, -6); kput(STG, 'bass-sub-drop-long', T_TURN, -10)              # "it decides where it goes"
put(A, hum(st('n3') - st('n2') + 0.2), st('n2'), -26); kput(FX, 'digital-static', st('n2'), -10)           # CCTV
put(FX, cut(kit('digital-interference')[0], 1.5, 0.4), st('n2') + 2.2, -20)
put(FX, stamp(), T_STAMP, -4); kput(STG, 'cinematic-slam-big', T_STAMP, -6)                                 # REMOVAL = TERMINATION
put(A, hum(st('n5') - st('n4') + 0.2, 50), st('n4') - 0.1, -30)                                           # the test room
kput(FX, 'mechanical-lock-light', T_TOUCH, -4); put(FX, beep(), T_TOUCH + 0.05, -12)
put(A, bed(os.path.join(KIT, 'time-clock.wav'), T_CLICK - st('n5') + 0.2), st('n5') - 0.2, -24)          # a clock in the cell
put(FX, snd(os.path.join(HERE, 'sfx', 'haru_breath.mp3'), 6.0, 'highpass=f=150'), st('n5') + 1.5, -24)   # her breathing
i0 = int((st('n6') + 0.6) * SR); i1 = int(T_CLICK * SR); A[i0:i1] *= np.linspace(1, 0, i1 - i0) ** 2     # it drains to silence
kput(FX, 'mechanical-lock-heavy', T_CLICK, 2); put(FX, beep(), T_CLICK + 0.06, -10)                      # the door behind her clicks
kput(STG, 'boom-hit-strong', T_CLICK, -6); put(FX, snd(DOOR, 1.6, 'asetrate=44100*0.8,aresample=48000'), T_CLICK + 0.15, -8)
for k, tl in enumerate(T_LIGHTS):                                                                       # the corridor: click, beep, faster
    if tl > st('n8'): break
    kput(FX, 'mechanical-lock-light' if k % 2 else 'mechanical-lock-heavy', tl, -6 - (k % 2) * 3); put(FX, beep(1, 1600 + 60 * (k % 4)), tl + 0.04, -16)
kput(STG, 'riser-4s-soft', st('n8') - 0.25, -12); put(A, bed(os.path.join(KIT, 'bass-rumble-long.wav'), 6.0, None, 0.5, 0.8), st('n7'), -22)
put(FX, snd(os.path.join(HERE, 'sfx', 'haru_strain.mp3'), 4.0, 'highpass=f=150'), st('n8') - 0.3, -12)  # her hand won't open
put(STG, heartbeat(6, 110), st('n8'), -12); kput(FX, 'mechanical-ratchet-light', en('n8') - 0.2, -12)
put(A, bed(WIND, T_DOTS - st('n9') + 1.0, 'lowpass=f=2500'), st('n9') - 0.2, -22); put(A, bed(CRICK, T_DOTS - st('n9')), st('n9') - 0.2, -26)   # the yard at night
put(FX, bed(STEPS, st('n10') - st('n9'), 'atempo=0.8'), st('n9'), -18)
kput(FX, 'digital-breach', T_CROSS + 0.1, -4); kput(FX, 'digital-breach', T_CROSS + 1.05, -6); kput(FX, 'digital-breach', T_CROSS + 2.0, -8)   # she crosses: the alarm
put(STG, cut(braam(3.0, 44), 1.4, 0.8), T_CROSS + 0.1, -6)
put(FX, snd(os.path.join(HERE, 'sfx', 'haru_gasp.mp3'), 2.5), T_DOTS + 0.35, -6)                          # the first dot
i0 = int((T_DOTS + 1.6) * SR); i1 = int(T_BLACK * SR)
for bus in (A, STG, FX): bus[i0:i1] *= np.linspace(1, 0, i1 - i0) ** 2                                   # silence before it
i = int(T_BLACK * SR); A[i:] = 0; STG[i:] = 0; FX[i:] = 0; V[int((T_BLACK + 0.1) * SR):] = 0
put(FX, snd(os.path.join(KIT, 'impact-deep-hard.wav'), 1.5, 'lowpass=f=2500,aecho=0.8:0.9:500|1100:0.5|0.3'), T_SHOT, 2)   # one shot, far away
put(STG, snd(os.path.join(KIT, 'cinematic-thunder-big.wav'), 3.0, 'lowpass=f=700'), T_SHOT, -12)
put(A, bed(WIND, DUR - T_GRASS, 'lowpass=f=1500'), T_GRASS, -26)
kput(FX, 'mechanical-lock-light', T_GRASS + 0.5, -4)                                                       # the key in the grass, turning
kput(STG, 'boom-drop-soft' if False else 'bass-sub-drop-long', T_CARD, -8)                                 # the RULE card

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
HOOK = ['This key chooses', 'where it goes.']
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
            d.text((W // 2, 1740 + k * 96), line, font=f_hook, fill=(255, 255, 255, int(255 * ha)), stroke_width=8,
                   stroke_fill=(0, 0, 0, int(235 * ha)), anchor='mm')
    if t < HOOK_END: return im
    for ch in CHUNKS:
        if ch[0][1] - 0.05 <= t <= ch[-1][2] + 0.25:
            s = ' '.join(w for w, _, _, _ in ch); cy = 380 if st('n9') - 0.3 <= t < T_DOTS else 1450   # in the yard: up in the night sky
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
