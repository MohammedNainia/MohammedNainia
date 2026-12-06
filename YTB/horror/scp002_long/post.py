"""SCP-002 THE LIVING ROOM (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp002_en_1920x1080.mp4 from the rendered picture (scp002_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa". Every effect is a real recording from Pixabay (sfx/picks.json), none made in code.
After "SCP-002" by Moto42, SCP Wiki, CC BY-SA 3.0."""
import os, sys, math, subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, END
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp002_full_narration.mp4'); OUT = os.path.join(HERE, 'scp002_en_1920x1080.mp4')


def db(x): return 10 ** (x / 20)
def lowp(x, f): return sosfilt(butter(2, f, 'lowpass', fs=SR, output='sos'), x)


_C = {}


def load(name):
    if name not in _C:
        p = os.path.join(SFX, name + '.mp3')
        x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(np.float64)
        a = np.abs(x); act = a[a > a.max() * 0.05]; r = np.sqrt(np.mean(act ** 2)) if len(act) else 1.0
        _C[name] = x * db(-20) / max(r, 1e-9)                         # every clip to the same loudness before the gains below
    return _C[name]


def fade(x, fi, fo):
    x = x.copy(); a, b = min(len(x), int(fi * SR)), min(len(x), int(fo * SR))
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[-b:] *= np.linspace(1, 0, b)
    return x


def looped(name, sec, xf=1.5):
    """a bed of any length: the clip repeated with crossfades"""
    x = load(name); L = int(sec * SR); k = int(xf * SR)
    if len(x) <= 2 * k: return np.resize(x, L)
    out = np.zeros(L + len(x)); pos = 0; ramp_ = np.linspace(0, 1, k)
    while pos < L:
        seg = x.copy(); seg[:k] *= ramp_; seg[-k:] *= ramp_[::-1]
        out[pos:pos + len(seg)] += seg; pos += len(x) - k
    return out[:L]


V = np.zeros(N); A = np.zeros(N); FX = np.zeros(N)


def put(bus, sig, t, g=0.0):
    i = int(t * SR); n = min(len(sig), N - i)
    if i < 0: sig = sig[-i:]; n = min(len(sig), N); i = 0
    if n > 0: bus[i:i + n] += sig[:n] * db(g)


def fx(name, t, g=0.0, dur=None, fo=0.3, fi=0.005, skip=0.0):
    x = load(name)[int(skip * SR):]; x = x[:int(dur * SR)] if dur else x
    put(FX, fade(x, fi, fo), t, g)


def bed(name, a, b, g, fi=0.6, fo=0.6, bus=None):
    put(A if bus is None else bus, fade(looped(name, b - a + fo), fi, fo), a, g)


# ---------------------------------------------------------------- the beds, shot by shot
def shot_range(name):
    i = [k for k, (_, n) in enumerate(SHOTS) if n == name][0]
    return SHOTS[i][0], (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END)


ROOM = ['A02', 'A03', 'A06', 'C11', 'D02', 'D03', 'D04', 'D06', 'D07', 'D08', 'D09', 'E02', 'E04', 'E05', 'E06', 'E07', 'F10', 'H02', 'H04']
CONTAIN = ['A04', 'B04', 'D05', 'F01', 'F03', 'F06', 'F08', 'H01', 'H03']
CRATER = ['B01', 'B02', 'B03', 'B05', 'B07']
VILLAGE = ['C01', 'C02', 'C03', 'C04', 'C05', 'C06', 'C07', 'C08', 'C09']
FILE = ['A05', 'A07', 'C10', 'D01', 'D10', 'E01', 'F02', 'G02', 'G03', 'G05']
SHIP = ['C12', 'G01', 'G04', 'G07']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6']


def beds():
    for n in ROOM:                                                    # the room: warm tone, a breathing drone, wet creaks of flesh far under
        a, b = shot_range(n); bed('amb_room', a, b, -12); bed('amb_drone', a, b, -16); bed('flesh', a, b, -28)
    for n in CONTAIN:                                                 # outside it: the site's hum
        a, b = shot_range(n); bed('amb_facility', a, b, -10 if n == 'F01' else -12); bed('amb_drone', a, b, -18)
    for n in CRATER:                                                  # the hills at night
        a, b = shot_range(n); bed('crickets', a, b, -10); bed('wind', a, b, -16)
    a, b = shot_range('B06'); bed('crickets', a, b, -18)
    for n in VILLAGE:                                                 # the village at dusk, a dog far off
        a, b = shot_range(n); bed('amb_village', a, b, -10); bed('wind', a, b, -14); bed('amb_drone', a, b, -22)
    for n in FILE:                                                    # the archive: quiet room, low drone
        a, b = shot_range(n); bed('amb_room', a, b, -18); bed('amb_drone', a, b, -18)
    for n in SHIP:                                                    # black sea, the hull creaking
        a, b = shot_range(n); bed('sea', a, b, -9); bed('ship_creak', a, b, -16); bed('amb_drone', a, b, -22)
    for n in CARDS:
        a, b = shot_range(n); bed('amb_drone', a, b, -22)
    a, b = shot_range('A01'); bed('amb_drone', a + 0.3, b, -14, fi=1.5)
    a, b = shot_range('E03'); bed('amb_drone', a, b, -28, fi=0.05)    # the re-hook at 3:30: near silence
    for n in ('F07', 'F09'):
        a, b = shot_range(n); bed('amb_facility', a, b, -16)
    a, b = shot_range('F04'); bed('amb_facility', a, 252.6, -10, fo=0.05); bed('amb_drone', a, b, -14)
    a, b = shot_range('F05'); bed('amb_drone', a, b, -16)
    a, b = shot_range('G06'); bed('amb_room', a, 327.6, -18); bed('wind', 327.6, b, -12); bed('amb_village', 327.6, b, -18)
    a, b = shot_range('G08'); bed('amb_drone', a, b, -26)
    bed('radio', 330.7, shot_range('G07')[1], -24, fi=1.5)          # a radio, warm, somewhere in that lit cabin
    bed('radio', 342.8, 347.2, -20, fi=1.0)                           # ...and through the hatch


# ---------------------------------------------------------------- the effects, on the picture's beats
def effects():
    # cold open
    fx('wheel', 1.1, -4, dur=4.6, fo=0.8); fx('creak_metal', 5.4, -12, dur=1.4)          # A01 the wheel turns by itself
    fx('whoosh', 6.4, -8); fx('creak_metal', 6.5, -14, dur=1.0)                          # A02 through the hatch
    fx('whisper', 12.0, -14)                                                              # A03 the figure at the window
    fx('squish', 14.3, -12, dur=1.6, fo=0.6)                                              # A04 a face pushes out of the skin
    for k in range(7): fx('clock', 17.0 + k * 0.42, -10, dur=0.3, fo=0.1)               # A05 1 .. 7
    fx('stamp', 21.15, -2); fx('boom', 21.2, -6)                                          # STILL MISSING
    fx('eye_wet', 25.9, -8, dur=0.8)                                                      # A06 the beanbag eye opens
    fx('hit_whoosh', 28.1, -4); fx('stamp', 28.45, 0); fx('boom', 28.5, -4)               # A07 the title
    fx('squish', 29.5, -18, dur=3, fo=1); fx('whisper', 30.0, -14)
    for a, _ in [(shot_range(n)[0], n) for n in CARDS]: fx('boom', a + 0.3, -10)        # chapter cards
    # chapter 1
    fx('burn_flash', 38.6, -8); fx('whoosh', 40.7, -4)                                    # B01 the falling star
    fx('explosion', 41.3, 0); fx('boom', 41.35, -4); fx('ring', 41.6, -16, dur=3, fo=1.5)
    fx('rock_crack', 46.0, -4, dur=3.0, fo=1.0); fx('flesh', 46.4, -8, dur=2.4, fo=0.8)  # B02 the shell cracks, the flesh swells
    for k in range(20):                                                                   # B03 the vein pulses: a beat on each pulse
        tp = (math.pi / 2 + 2 * math.pi * (k + int(48.3 * 5.5 / (2 * math.pi)))) / 5.5
        if 48.3 <= tp < 53.7: fx('heartbeat', tp - 0.05, -10, dur=0.5, fo=0.1)
    fx('squish', 49.0, -16, dur=2.5, fo=1)
    fx('boom', 57.0, -12)                                                                 # B04 sixty cubic metres
    fx('glass', 61.25, -6); fx('run_grass', 62.4, -8, dur=2.2, fo=0.6)                    # B05 lantern dropped, he runs
    fx('geiger', 64.9, -20, dur=5.7, fo=0.1); fx('geiger', 70.6, -6, dur=3.2, fo=0.6, skip=8)   # B06 the needle climbs
    fx('whoosh', 73.4, -6); fx('whisper', 74.6, -14)                                     # B07 whip back, the shimmer
    # chapter 2
    fx('door_slam', 85.25, -4)                                                            # C03 the crate door
    for tc in (93.4, 94.6, 95.6): fx('door_slam', tc - 0.05, -6)                          # C05 one man, two, three
    for i in range(6): fx('lights_off', 106.6 + i * 0.9, -16, dur=0.5, fo=0.2)            # C07 windows go dark
    fx('whisper', 117.4, -10); fx('whoosh', 117.9, -4); fx('squish', 118.0, -6, dur=0.8); fx('boom', 118.1, -10)   # C08 pulled in
    fx('paper', 122.4, -8, dur=1.0); fx('typewriter', 123.0, -12, dur=4.0, fo=0.6)        # C10 the report
    for t0 in (129.4, 129.9, 130.6, 131.3, 131.8, 132.4, 133.0, 133.6, 134.3, 134.6, 135.0, 135.2, 135.4, 135.5):
        fx('pop', t0, -12, dur=0.45, fo=0.15)                                             # C11 furniture grows in
    fx('static', 131.3, -16, dur=1.5, fo=0.6)
    # chapter 3
    fx('wheel', 147.5, -4, dur=2.0, fo=0.4); fx('boom', 149.2, -12)                       # D01 the hatch
    fx('creak_metal', 149.4, -12, dur=1.2); fx('whoosh', 149.3, -10)                      # D02 step in
    fx('whisper', 155.0, -14)                                                             # D04 the figure
    fx('squish', 157.3, -10, dur=1.6, fo=0.6)                                             # D05 a face pushes out
    fx('hit_whoosh', 165.1, -4); fx('boom', 165.5, -6); fx('rock_crack', 165.5, -12, dur=0.8, fo=0.3)   # D07 bone
    fx('whoosh', 171.6, -10)                                                              # D09 whip
    for t0 in (176.9, 177.9, 178.4, 179.8, 180.6, 181.4): fx('typewriter', t0, -12, dur=0.25, fo=0.05)  # D10 DNA lanes
    fx('stamp', 182.0, -4)
    # chapter 4
    fx('paper', 186.5, -6, dur=1.0)                                                       # E01 the clipboard
    for t0 in (191.5, 192.6, 194.0, 195.3, 196.8, 199.0, 203.2, 205.3): fx('marker', t0 + 0.05, -14, dur=0.4, fo=0.1)
    fx('zap', 191.6, -18, dur=0.6); fx('static', 194.0, -14, dur=1.2, fo=0.4); fx('radio', 195.3, -12, dur=1.5, fo=0.5)
    fx('eye_wet', 196.8, -10, dur=0.8); fx('paper', 199.1, -12, dur=0.8); fx('squish', 205.4, -14, dur=1.0)
    fx('boom', 209.0, -10); fx('stamp', 210.25, -6); fx('boom', 210.3, -6)                # E03 7 people / 14 things
    fx('creak_metal', 221.8, -16, dur=1.1); fx('creak_metal', 224.4, -16, dur=1.4)       # E05 the gurney
    fx('squish', 226.8, -12, dur=3, fo=1); fx('whisper', 227.2, -10)                      # E06 faces fill the walls
    fx('eye_wet', 232.1, -4, dur=0.9); fx('hit_whoosh', 231.8, -6); fx('boom', 232.2, -8)   # E07 it wants guests
    # chapter 5
    fx('boom', 248.6, -12)                                                                # F03 a rumble
    fx('lights_off', 252.4, -4); fx('alarm', 252.8, -10, dur=5.0, fo=1.0)                 # F04 power out
    fx('blast_door', 254.0, -2); fx('boom', 254.6, -6); fx('run_concrete', 255.6, -8, dur=2.4, fo=0.6)
    for k in range(10): fx('zap', 259.5 + k * 0.5, -12, dur=0.3, fo=0.1)                 # F05 the strobes
    for k in range(6): fx('heartbeat', 266.4 + k * 0.85, -10, dur=0.5, fo=0.1)          # F06 walking in, hand in hand
    for k in range(5): fx('heartbeat', 271.4 + k * 0.6, -8, dur=0.45, fo=0.1)           # F07 the grip
    fx('ring', 274.8, -20, dur=6, fo=2); fx('whisper', 276.0, -10)                        # F08 their view
    fx('boom', 284.3, -8); fx('ring', 284.4, -16, dur=1.5, fo=1)                          # F09 the hand gone
    fx('squish', 287.0, -14, dur=2, fo=0.6); fx('hit_whoosh', 288.5, -4); fx('eye_wet', 288.8, -4, dur=0.9)   # F10 you are not outside
    # chapter 6
    fx('typewriter', 299.4, -8, dur=0.8, fo=0.1); fx('typewriter', 300.4, -8, dur=0.8, fo=0.1)   # G02 black bars
    fx('stamp', 307.35, 0); fx('boom', 307.4, -4)                                         # G03 TERMINATED
    fx('paper', 318.0, -8, dur=0.8); fx('paper', 321.9, -8, dur=0.8)                      # G05 the badges
    fx('quill', 320.8, -10, dur=1.0, fo=0.2); fx('quill', 322.8, -10, dur=1.0, fo=0.2)
    fx('stamp', 338.65, 0); fx('boom', 338.7, -2)                                         # G08 THE MULHAUSEN INCIDENT
    # ending
    fx('squish', 350.6, -12, dur=2.5, fo=1); fx('whisper', 351.0, -10)                    # H02 the walls full of faces
    fx('boom', 355.0, -14)                                                                # H03 getting ready
    fx('whisper', 362.6, -8); fx('ring', 362.5, -16, dur=3.5, fo=0.3)                     # H04 the figure comes closer
    for k in range(6): fx('heartbeat', 362.6 + k * 0.5, -8, dur=0.4, fo=0.1)
    fx('stamp', 366.95, -2); fx('boom', 367.0, -2)                                        # H05 RULE 002


def voice():
    x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', os.path.join(HERE, 'voice', 'preview_en.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32).astype(np.float64)
    V[:min(N, len(x))] = x[:N]


def mix():
    voice(); beds(); effects()
    env = uniform_filter1d(maximum_filter1d(np.abs(V), int(0.05 * SR)), int(0.3 * SR))    # duck the beds under the voice
    duck = 1 - 0.55 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
    m = V * db(0) + A * duck + FX * (1 - 0.3 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1))
    m = m / max(np.abs(m).max(), 1e-9) * 0.7
    raw = os.path.join(HERE, 'mix_raw.wav')
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', raw], input=m.astype(np.float64).tobytes(), check=True)
    subprocess.run([FF, '-y', '-v', 'error', '-i', raw, '-af', 'loudnorm=I=-18:TP=-3:LRA=11', '-ar', str(SR), MIX], check=True)
    os.remove(raw); print('mix', MIX)


if __name__ == '__main__':
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=1280:720', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
