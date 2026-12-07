"""SCP-003 THE BIOLOGICAL MOTHERBOARD (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp003_en_1920x1080.mp4 from the rendered picture (scp003_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa". Every effect is a real recording from Pixabay (sfx/picks.json), none made in code.
After "SCP-003" by Xian, rewritten by thedeadlymoose, SCP Wiki, CC BY-SA 3.0."""
import os, sys, math, subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, END
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp003_full_narration.mp4'); OUT = os.path.join(HERE, 'scp003_en_1920x1080.mp4')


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


BOARD = ['A01', 'A02', 'A04', 'A06', 'A07', 'A08', 'B06', 'C02', 'C03', 'C05', 'C07', 'C10', 'D02', 'D03', 'D04', 'E02', 'E03', 'E05',
         'F05', 'F06', 'G01', 'G03', 'H05', 'H07']
HAND = ['E01', 'E09', 'E10', 'E11', 'E12']
VAULT = ['A03', 'C08', 'C09', 'E06', 'E07', 'E08', 'F01', 'F03', 'F08', 'F09', 'G19', 'H03', 'H06']
STAR = ['D05', 'D06', 'D07', 'D08', 'D09', 'G04', 'G22']
GALLERY = ['G05', 'G06', 'G07', 'G08', 'G09', 'G10', 'G14', 'G16', 'G20', 'G21']
HEADS = ['G12', 'G13', 'G15']
VIEWERS = ['B01', 'B02', 'B03', 'B04']
FILE = ['A05', 'B05', 'C01', 'C04', 'C06', 'C11', 'D01', 'E04', 'E13', 'E14', 'F02', 'F04', 'F07', 'G02', 'G11', 'G17', 'G18', 'G23', 'H01', 'H04']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6']
GENS_OFF = (270.6, 368.3)                                             # the generators are dead from E07 until F08 lights them again
GENS_OFF2 = (420.7, 464.1)                                            # ...and in the breach, until Jackson's breaker


def gens_on(a, b):
    """the generator hum on [a, b], cut out where the power is off"""
    segs = [(a, b)]
    for o0, o1 in (GENS_OFF, GENS_OFF2):
        segs = [p for lo, hi in segs for p in ((lo, min(hi, o0)), (max(lo, o1), hi)) if p[1] - p[0] > 0.3]
    for lo, hi in segs: bed('gen_hum', lo, hi, -20, fo=0.4)


def beds():
    for n in BOARD + HAND:                                            # the board: a low drone, the processor's electric breath, wet growth far under
        a, b = shot_range(n); bed('amb_drone', a, b, -15); bed('pulse', a, b, -28); bed('flesh', a, b, -32)
    for n in VAULT:                                                   # the vault: the site's hum and the generators
        a, b = shot_range(n); bed('amb_facility', a, b, -13); bed('amb_drone', a, b, -21); gens_on(a, b)
    for n in STAR:                                                    # the brittle star: the drone, a swarm in the walls, clicking
        a, b = shot_range(n); bed('amb_drone', a, b, -13); bed('crawl2', a, b, -26); bed('clicks', a, b, -30)
    for n in GALLERY:                                                 # the observation gallery
        a, b = shot_range(n); bed('amb_room', a, b, -16); bed('amb_drone', a, b, -16); bed('flesh', a, b, -28)
    for n in HEADS:                                                   # her voice inside their heads
        a, b = shot_range(n); bed('amb_drone', a, b, -14); bed('voice_rev2', a, b, -24)
    for n in VIEWERS:                                                 # the dim viewing room
        a, b = shot_range(n); bed('amb_room', a, b, -12); bed('amb_drone', a, b, -22)
    for n in FILE:                                                    # the archive desk
        a, b = shot_range(n); bed('amb_room', a, b, -18); bed('amb_drone', a, b, -20)
    for n in CARDS:
        a, b = shot_range(n); bed('amb_drone', a, b, -24)
    a, b = shot_range('H02'); bed('amb_room', a, b, -16); bed('wind', a, b, -24)   # her paradise: bright, empty, wrong
    for n in ('E07', 'E08'): a, b = shot_range(n); bed('alarm', max(a, 270.7), b, -26, fi=0.3)
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -30)                    # the black: almost nothing
    a, b = shot_range('H08'); bed('amb_drone', a + 0.4, b, -18, fi=1.0, fo=3.0)   # the end screen: the drone, fading out


SILENCE = [(0.0, 0.3), (261.8, 263.8), (375.9, 377.9), (488.4, 490.6)]          # near silence before the re-hooks and in the black


# ---------------------------------------------------------------- the effects, on the picture's beats
def stamp(t0, g=0.0):                                                  # stamp_on lands 0.2 s after t0
    fx('stamp', t0 + 0.15, g); fx('boom', t0 + 0.2, g - 4)


def effects():
    # cold open
    for k in range(6): fx('pulse', 0.6 + k * 0.4, -22, dur=0.35, fo=0.15)          # A01 the runes come on one by one
    fx('pulse', 3.6, -12, dur=2.0, fo=0.8)                                           # the processor wakes its light
    fx('whoosh', 5.9, -12); fx('crawl', 6.6, -24, dur=3.0, fo=1.0)                  # A02 across chitin, hair, nails
    fx('boom', 12.0, -16)                                                            # A03 the vault
    fx('pulse', 19.3, -14, dur=1.5, fo=0.6)                                          # A04 it sleeps
    fx('whoosh', 21.1, -10); fx('creak_metal', 21.2, -12, dur=1.2, fo=0.3)          # A05 the needle falls
    fx('crawl', 22.7, -8, dur=2.0, fo=0.5); fx('squish', 22.9, -12, dur=1.5, fo=0.5)   # A06 the edges creep
    fx('hit_whoosh', 25.6, -6); fx('eye_wet', 25.85, -4, dur=0.9); fx('boom', 25.9, -8)   # A07 every eye opens
    fx('hit_whoosh', 28.2, -4); stamp(28.5, 0)                                       # A08 the title
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)                          # chapter cards
    # chapter 1
    for k in range(9): fx('marker', 49.0 + k * 0.7, -16, dur=0.5, fo=0.15)          # B02 the pencils move by themselves
    stamp(52.1, -6)                                                                  # SRV-04 BETA
    fx('pulse', 60.6, -12, dur=2.0, fo=0.8); fx('whisper', 61.0, -16)                # B03 the same glowing tablet
    fx('static', 63.8, -24, dur=4.0, fo=1.0); fx('whisper', 64.5, -14)              # B04 rune light on her eyelids
    fx('whoosh', 68.0, -6)                                                           # B05 whip to the map
    for i in range(3): fx('paper', 71.2 + i * 0.5, -14, dur=0.5, fo=0.2)            # three other pins slide in
    for c in range(1):                                                               # B06 three short, three long
        for k0 in (0.0, 0.25, 0.5): fx('pulse', 74.4 + k0, -10, dur=0.13, fo=0.05)
        for k0 in (0.75, 1.3, 1.85): fx('pulse', 74.4 + k0, -10, dur=0.4, fo=0.1)
    # chapter 2
    fx('paper', 82.7, -6, dur=1.0); fx('whoosh', 85.2, -16)                          # C01 the card splits
    fx('crawl', 91.4, -26, dur=5.0, fo=1.5)                                          # C02 paths, chips, sockets
    fx('squish', 98.0, -16, dur=1.2, fo=0.4); fx('whoosh', 103.4, -14); fx('whoosh', 105.2, -14)   # C03 nail, hair, nails
    fx('typewriter', 108.4, -12, dur=3.2, fo=0.4)                                    # C04 the timeline
    fx('pulse', 116.6, -8, dur=1.5, fo=0.5); fx('eye_wet', 116.9, -6, dur=0.9); fx('boom', 117.0, -12)   # C05 alive, and aware
    fx('paper', 120.6, -10, dur=0.8)                                                 # C06 003-2
    fx('pulse', 127.2, -16, dur=5.0, fo=1.5); fx('whisper', 128.5, -18)             # C07 the runes, a pale light
    fx('creak_metal', 134.0, -12, dur=1.2, fo=0.4); fx('boom', 134.1, -14)          # C08 the cut-away
    fx('burn_flash', 143.0, -10); fx('zap', 144.1, -8, dur=0.4); fx('geiger', 145.4, -14, dur=1.4, fo=0.4)   # C09 heat, light, radiation
    fx('blast_door', 152.5, -10, dur=2.0, fo=0.6); fx('pulse', 152.6, -6, dur=1.0, fo=0.3); fx('boom', 152.7, -12)   # C10 a cage
    fx('gen_die2', 155.0, -12)                                                       # C11 running out of power
    # chapter 3
    fx('whoosh', 164.9, -16); fx('whoosh', 167.4, -16)                               # D01 35, then 100
    fx('crawl', 171.8, -8, dur=4.7, fo=1.0); fx('squish', 172.2, -14, dur=2.0, fo=0.6); fx('flesh', 172.0, -12, dur=5.0, fo=1.5)   # D02 it grows
    fx('crawl2', 178.4, -16, dur=6.6, fo=1.5); fx('rock_crack', 179.2, -14, dur=1.0, fo=0.4); fx('creak_metal', 181.0, -14, dur=1.2)   # D03 it eats
    for t0 in (189.3, 190.5, 191.8, 192.7): fx('hit_whoosh', t0 - 0.1, -12)          # D04 DEAD SKIN. HAIR. TEETH. NAILS.
    fx('boom', 194.6, -6); fx('clicks', 195.0, -12)                                  # D05 the brittle star
    fx('crawl', 199.8, -16, dur=3.8, fo=1.0)                                         # D06 up an arm
    for k in range(4): fx('eye_wet', 208.0 + k * 0.3, -10 - 2 * k, dur=0.8)          # D07 the eyes open along the arms
    fx('clicks', 208.2, -10)
    fx('whisper', 212.0, -16)                                                        # D08 the walls
    fx('zap', 220.8, -6, dur=0.5); fx('boom', 220.85, -10); fx('ring', 220.9, -16, dur=2.5, fo=1.0)   # D09 the tablet fights back
    fx('zap', 227.6, -6, dur=0.5); fx('boom', 227.65, -8); fx('squish', 227.7, -12, dur=1.0, fo=0.3)  # ...and pushes it back
    # chapter 4
    fx('glove', 232.5, -14); fx('crawl', 235.4, -18, dur=1.8, fo=0.6); fx('whisper', 235.8, -20)   # E01 a gloved hand; the hairs lean
    fx('pulse', 240.3, -12, dur=2.0, fo=0.6); fx('squish', 242.3, -12, dur=3.0, fo=1.0); fx('crawl', 242.5, -16, dur=3.5, fo=1.0)   # E02 the template
    fx('eye_wet', 247.8, -8, dur=0.9); fx('whisper', 248.0, -14)                    # E03 it tries to talk
    fx('whoosh', 255.6, -14)                                                         # E04 20% to 90%
    fx('pulse', 257.9, -12, dur=3.0, fo=1.0)                                         # E05 busy
    fx('gen_die', 269.3, -4)                                                         # E07 the generators die
    for k in range(7): fx('lights_off', 269.5 + k * 0.157, -12, dur=0.4, fo=0.15)
    fx('boom', 270.6, -12)
    for k in range(5): fx('heartbeat', 273.6 + k * 0.75, -12, dur=0.45, fo=0.1)     # E08 the guard
    fx('glove', 274.8, -4)                                                           # he pulls off the glove
    fx('whoosh', 277.1, -16); fx('squish', 277.85, -4, dur=1.0, fo=0.3); fx('boom', 277.9, -10)   # E09 bare palm on the board
    fx('crawl', 280.8, -10, dur=3.7, fo=0.8); fx('flesh', 281.0, -14, dur=3.5, fo=1.0)   # E10 hair curls round his fingers
    fx('pulse', 285.6, -14, dur=3.0, fo=1.0)                                         # E11 busy with him
    for k in range(8): fx('heartbeat', 285.8 + k * 0.9, -14, dur=0.45, fo=0.1)
    for k in range(4): fx('heartbeat', 293.2 + k * 1.0, -16, dur=0.45, fo=0.1)      # E12 your own hand
    stamp(300.5, 0)                                                                  # E13 STERILISATION
    fx('paper', 302.0, -8, dur=0.8); fx('hit_whoosh', 308.7, -8); stamp(308.9, -4)   # E14 the parasite, the red X
    # chapter 5
    fx('paper', 315.0, -14, dur=0.8); fx('typewriter', 317.0, -18, dur=3.0, fo=0.8)   # F01 white coats
    fx('paper', 320.7, -6, dur=1.0); fx('typewriter', 321.2, -14, dur=3.0, fo=0.6)   # F02 the printout
    fx('gen_die2', 334.0, -16)                                                       # F03 drained
    fx('paper', 337.9, -8, dur=0.8); stamp(343.6, -2)                                # F04 O5-10: CONTINUE
    fx('crawl', 347.4, -6, dur=1.6, fo=0.4); fx('squish', 347.5, -8, dur=1.5, fo=0.5)   # F05 it doubles
    fx('zap', 351.8, -4, dur=0.5); fx('burn_flash', 351.8, -6); fx('ring', 351.9, -14, dur=3.0, fo=1.5)   # the long blast
    fx('rock_crack', 354.7, -10, dur=1.6, fo=0.8); fx('whoosh', 354.8, -14)         # the growth falls to dust
    fx('gen_die2', 358.0, -10); fx('lights_off', 358.0, -12)                         # F06 the runes go grey
    for k in range(6): fx('clock', 360.2 + k * 0.37, -10, dur=0.3, fo=0.1)          # F07 three hours
    for k in range(7): fx('breaker', 368.3 + k * 0.33, -10 - k * 0.5)               # F08 seven generators, one after another
    for k in range(2): fx('heartbeat', 372.6 + k * 0.8, -14, dur=0.45, fo=0.1)      # F09 Gloria did it again
    # chapter 6
    fx('crawl', 378.1, -8, dur=4.0, fo=0.8)                                          # G01 it grew
    fx('zap', 382.2, -4, dur=0.5); fx('boom', 382.25, -6); fx('ring', 382.3, -14, dur=2.0, fo=1.0)   # the blast; it stops
    for k in range(4): fx('clock', 384.2 + k * 0.37, -10, dur=0.3, fo=0.1)          # G02 0:36
    fx('crawl', 386.9, -6, dur=2.4, fo=0.6); fx('squish', 387.0, -10, dur=1.5, fo=0.5); fx('clicks', 387.5, -12)   # G03 it kept growing
    fx('boom', 389.5, -12); fx('clicks', 390.0, -10)                                 # G04 a body
    fx('hit_whoosh', 394.4, -4); fx('glass', 394.7, 0); fx('boom', 394.75, -4); fx('crawl', 395.0, -8, dur=3.0, fo=1.0)   # G05 it breaks out
    fx('flesh', 399.9, -8, dur=1.6, fo=0.4); fx('squish', 400.2, -10, dur=1.2, fo=0.4)   # G06 wrapped in limbs
    for k in range(6): fx('clock', 405.3 + k * 0.38, -10, dur=0.3, fo=0.1)          # G07 fifteen minutes
    fx('flesh', 409.2, -8, dur=1.6, fo=0.5); fx('crawl', 409.3, -10, dur=1.5, fo=0.5); fx('boom', 410.8, -10)   # G08 a woman
    fx('crawl', 414.6, -10, dur=3.0, fo=0.8); fx('squish', 415.5, -14, dur=1.5, fo=0.5)   # G09 the tendrils
    fx('voice_rev', 419.9, -8, dur=2.0, fo=0.8)                                      # G10 she tried to speak
    fx('boom', 421.8, -8); fx('static', 421.8, -10, dur=0.6, fo=0.2)                 # G11 DATA EXPUNGED
    fx('ring', 426.6, -18, dur=5.0, fo=2.0); fx('whisper', 427.0, -14)               # G12 inside their heads
    for t0 in (432.5, 434.2, 436.0): fx('whoosh', t0, -14)                           # G13 his memories swirl
    fx('whisper', 433.0, -18)
    fx('paper', 439.2, -4, dur=1.0); fx('flesh', 439.2, -8, dur=2.2, fo=0.6); fx('squish', 441.4, -10, dur=1.0, fo=0.3)   # G14 torn apart, put back
    fx('voice_rev', 444.8, -16, dur=2.6, fo=1.0)                                     # G15 she does not understand pain
    fx('door_slam', 448.1, -6); fx('run_concrete', 448.4, -12, dur=2.0, fo=0.6)     # G16 the stranger and his squad
    fx('typewriter', 452.3, -14, dur=0.8, fo=0.2)
    fx('typewriter', 457.4, -10, dur=0.8, fo=0.2); stamp(458.5, 0)                   # G17 blacked out
    fx('lever', 461.4, -4, dur=1.2, fo=0.3); fx('breaker', 462.1, -2); fx('boom', 462.15, -10)   # G18 Jackson's breaker
    fx('burn_flash', 464.3, -14)                                                     # G19 the heat comes on
    fx('crawl', 467.8, -10, dur=2.2, fo=0.6); fx('squish', 468.0, -12, dur=1.5, fo=0.5)   # G20 it shrinks back
    for k in range(4): fx('heartbeat', 471.3 + k * 1.0, -14, dur=0.45, fo=0.1)      # G21 alive
    stamp(482.8, -2); stamp(485.7, -2)                                               # G23 REMOVED, SUSPENDED
    # ending
    fx('paper', 490.8, -10, dur=0.8)                                                 # H01 her photo
    fx('pop', 505.0, -10, dur=0.45, fo=0.15); fx('fly', 507.0, -6, dur=4.5, fo=1.5)   # H02 a dog, a housefly
    fx('paper', 514.3, -8, dur=0.8)                                                  # H04 the interview
    fx('crawl', 517.0, -12, dur=4.5, fo=1.0); fx('squish', 518.0, -14, dur=2.0, fo=0.6); fx('whisper', 523.5, -14)   # H05 a half-built person
    fx('pulse', 535.0, -10, dur=1.2, fo=0.6)                                         # H07 the light breathes once
    for k in range(2): fx('heartbeat', 535.2 + k * 0.8, -12, dur=0.45, fo=0.1)
    fx('hit_whoosh', 536.9, -4); fx('boom', 537.2, -2); fx('stamp', 537.15, -2)       # H08 RULE 003


def voice():
    x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', os.path.join(HERE, 'voice', 'preview_en.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32).astype(np.float64)
    V[:min(N, len(x))] = x[:N]


def mix():
    voice(); beds(); effects()
    for a, b in SILENCE:                                              # near silence before the re-hooks
        i, j = int(a * SR), int(b * SR); A[i:j] *= db(-24); FX[i:j] *= db(-24)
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
