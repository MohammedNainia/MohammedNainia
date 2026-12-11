"""SCP-004 THE 12 RUSTY KEYS AND THE DOOR (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp004_en_1920x1080.mp4 from the rendered picture (scp004_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa". Every effect is a real recording from Pixabay (sfx/picks.json), none made in code.
After "SCP-004" by deusprogrammer, SCP Wiki, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, END, TEST_END, W_, RULE_T, G13_T
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp004_full_narration.mp4'); OUT = os.path.join(HERE, 'scp004_en_1920x1080.mp4')


def db(x): return 10 ** (x / 20)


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


def bed(name, a, b, g, fi=0.6, fo=0.6):
    if b - a > 0.2: put(A, fade(looped(name, b - a + fo), fi, fo), a, g)


def shot_range(name):
    i = [k for k, (_, n) in enumerate(SHOTS) if n == name][0]
    return SHOTS[i][0], (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TEST_END)


def shots(*names):
    for n in names: yield shot_range(n)


# ---------------------------------------------------------------- the beds, set by set
DOOR_NIGHT = ['A02', 'A03', 'A06', 'B13', 'C09', 'C10', 'G13', 'I01']      # the factory wall at night: wind, crickets far off
DOOR_DAY = ['B05', 'B06', 'B07', 'F01', 'F03', 'F04', 'F05', 'F07', 'F08']
FIELD = ['B01', 'B02', 'B08', 'B09', 'B12', 'B15']                          # summer 1949: birds and a breeze
LOCK = ['A01', 'A05']
KEYS = ['A04', 'A08', 'B04', 'C03', 'C05', 'D01', 'D08', 'E04', 'I02']
FACTORY = ['A07', 'B03', 'C01', 'C02', 'C04', 'C07', 'C08', 'D02', 'E01', 'E02', 'E03', 'E06', 'F10']
DARK7 = ['D03', 'D04', 'D05', 'D06', 'D07', 'D09', 'I03']                    # the key 7 room: endless black, no echo, nothing
SITE_LIT = ['G02', 'G03', 'G04', 'G05', 'G07', 'G12', 'H10', 'H11', 'H12', 'H13', 'H14', 'H15', 'H16']
SITE_DARK = ['H04', 'H05', 'H06', 'H07', 'H09']
OFFICE = ['D10', 'D11', 'D12', 'D13', 'D14']
GREEN = ['E09', 'E10', 'E11']
THERAPY = ['E07', 'E08', 'E12', 'E13']
FILE = ['A09', 'B10', 'B11', 'B14', 'C06', 'C11', 'C12', 'C13', 'C14', 'C15', 'E05', 'F02', 'F06', 'F09', 'F11', 'F12',
        'G01', 'G06', 'G08', 'G11', 'G14', 'H03', 'H08']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']
LAMPS_DIE = 444.2                                                     # the last lamp of Site-62 dies in H02
LAMPS_BACK = 492.3                                                    # ...and comes back in H13


def beds():
    for a, b in shots(*DOOR_NIGHT): bed('wind', a, b, -16); bed('crickets', a, b, -26); bed('amb_drone', a, b, -22)
    for a, b in shots(*DOOR_DAY): bed('wind', a, b, -20); bed('birds', a, b, -26); bed('amb_drone', a, b, -26)
    for a, b in shots(*FIELD): bed('birds', a, b, -18); bed('wind', a, b, -24)
    for a, b in shots(*LOCK): bed('amb_drone', a, b, -18)
    for a, b in shots(*KEYS): bed('amb_room', a, b, -18); bed('amb_drone', a, b, -18)
    for a, b in shots(*FACTORY): bed('amb_facility', a, b, -16); bed('wind', a, b, -28); bed('amb_drone', a, b, -20)
    for a, b in shots(*DARK7): bed('dark_wind', a, b, -18); bed('amb_drone', a, b, -14)
    for a, b in shots(*SITE_LIT): bed('lamp_buzz', a, b, -24); bed('amb_facility', a, b, -18)
    a, b = shot_range('H02'); bed('lamp_buzz', a, LAMPS_DIE, -24); bed('amb_facility', a, LAMPS_DIE, -18); bed('amb_drone', LAMPS_DIE, b, -14, fi=1.0)
    for a, b in shots(*SITE_DARK): bed('amb_drone', a, b, -13); bed('breath', a, b, -30)
    for a, b in shots(*OFFICE): bed('amb_room', a, b, -14); bed('amb_drone', a, b, -22)
    for a, b in shots(*GREEN): bed('amb_drone', a, b, -12); bed('flesh', a, b, -30)
    for a, b in shots(*THERAPY): bed('amb_room', a, b, -14); bed('amb_drone', a, b, -22)
    for a, b in shots(*FILE): bed('amb_room', a, b, -18); bed('amb_drone', a, b, -20)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -24)
    a, b = shot_range('H01'); bed('wind', a, b, -18); bed('amb_drone', a, b, -22)                # the city at night
    for a, b in shots('G09', 'G10'): bed('rain', a, b, -14); bed('wind', a, b, -26)              # the funeral
    a, b = shot_range('G05'); bed('pulse', a, b, -30)                                             # the servers
    a, b = shot_range('G14'); bed('alarm', a, 429.9, -16, fi=0.2, fo=0.05)                        # the warhead
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.6, b, -18, fi=1.0, fo=4.0)                 # the end screen, fading out


SILENCE = [(0.0, 0.3), (119.9, 120.4), (491.2, 492.3), (527.4, 528.3)]                          # near silence on the hard cuts to black


# ---------------------------------------------------------------- the effects, on the picture's beats
def stamp(t0, g=0.0):                                                  # stamp_on lands 0.2 s after t0
    fx('stamp', t0 + 0.15, g); fx('boom', t0 + 0.2, g - 4)


def key_in(t, g=-8):                                                   # the key slides in (t) and turns (t + 0.55)
    fx('key_insert', t, g); fx('key_turn', t + 0.35, g, skip=1.5, dur=0.6, fo=0.2)


def creak(t, g=-6, dur=0.9):                                           # the barn door swinging open
    fx('door_creak2', t, g, dur=dur, fo=0.25)


def jingle(t, g=-12, dur=2.2):
    fx('keys_jingle', t, g, skip=10.0, dur=dur, fo=0.5)


def effects():
    # cold open
    key_in(1.1, -4); fx('boom', 1.95, -14)                                           # A01 the key turns. click.
    fx('whoosh', 2.4, -14)                                                           # A02 the factory
    fx('creak_metal', 7.0, -24, dur=1.2, fo=0.4)                                     # A03 the rusted lock
    jingle(9.7, -12)                                                                 # A04 the twelve keys
    for i in range(8): key_in(12.0 + 0.4 * i, -10 - 0.4 * i)                         # A05 every one of them fits
    creak(15.45, -4); fx('boom', 15.6, -6); fx('dark_wind', 15.8, -6, dur=2.6, fo=1.0)   # A06 the door swings open on black
    fx('whoosh', 16.0, -8); fx('paper', 16.3, -14, dur=0.8)
    for k in range(4): fx('heartbeat', 19.2 + 0.8 * k, -14, dur=0.45, fo=0.1)        # A07 a mind broken
    fx('whisper', 19.6, -18)
    fx('lights_off', 23.8, -14, dur=0.5); fx('ring', 25.0, -18, dur=1.6, fo=0.8)     # A08 the keys go dark; key 7 glints
    fx('hit_whoosh', 26.9, -4); stamp(27.2, 0)                                       # A09 the title
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)                          # chapter cards
    # chapter 1: July 1949
    fx('creak_metal', 40.6, -24, dur=1.0, fo=0.3)                                    # B01 through the fence
    fx('creak_metal', 50.2, -10, dur=1.5, fo=0.4); fx('door_creak', 50.4, -14)       # B03 the lockbox lid
    jingle(53.0, -14)                                                                # B04 twelve rusted keys
    key_in(59.6, -10)                                                                # B05 they tried them on the door
    creak(62.95, -6); fx('dark_wind', 63.6, -16, dur=2.0, fo=0.8); fx('whisper', 64.2, -18)   # B06 one boy stepped through
    fx('hit_whoosh', 65.3, -6); fx('boom', 65.45, -8)                                # B07 and he was gone
    fx('run_grass', 67.7, -10, dur=3.0, fo=0.8)                                      # B08 his friends ran
    fx('paper', 75.5, -12, dur=0.8); fx('hit_whoosh', 76.5, -14)                     # B10 eight kilometres
    fx('paper', 78.5, -14, dur=0.8); fx('hit_whoosh', 79.5, -14)                     # B11 thirty-two
    creak(86.35, -6); fx('boom', 87.8, -4); fx('flesh', 87.8, -8, dur=1.5, fo=0.5)   # B13 pulled into pieces
    fx('whoosh', 88.0, -8); fx('dark_wind', 88.0, -10, dur=3.0, fo=1.0)
    fx('whoosh', 93.6, -14); fx('paper', 93.8, -12, dur=0.8); stamp(94.6, -2)        # B14 the Foundation
    # chapter 2: twelve men, twelve keys
    fx('typewriter', 106.0, -16, dur=1.5, fo=0.4)                                    # C01 test 1
    jingle(112.4, -16)                                                               # C03 one each
    fx('run_concrete', 116.0, -22, dur=1.8, fo=0.5); creak(117.15, -6)               # C04 one walks to the door
    fx('flesh', 119.4, -6, dur=0.5, fo=0.2); fx('boom', 119.8, -10)                  # C05 hard cut to black
    stamp(W_('multiple', 119) - 0.1, 0)
    fx('paper', 125.0, -12, dur=0.8); stamp(127.4, -2)                               # C06 two pieces found
    fx('whoosh', 130.0, -18)                                                         # C07 the gaps in the line
    for k in range(3): fx('heartbeat', 134.3 + 0.8 * k, -14, dur=0.45, fo=0.1)      # C08 two men came back
    fx('dark_wind', 136.0, -10, dur=6.0, fo=2.0); fx('voice_rev', 137.5, -14, dur=2.5, fo=1.0)   # C09 the black bends
    fx('ring', 142.5, -18, dur=4.0, fo=1.5); fx('whisper', 143.0, -16)               # C10 space works differently
    fx('paper', 146.9, -12, dur=0.8); fx('whoosh', 148.5, -14)                       # C11 the outline breaks apart
    fx('whoosh', 153.0, -14); fx('ring', 155.5, -20, dur=2.5, fo=1.0)                # C12 sometimes on Earth, sometimes not
    fx('paper', 157.2, -14, dur=0.8)                                                 # C13 the drop points
    fx('hit_whoosh', 161.5, -12); fx('hit_whoosh', 164.0, -12)                       # C14 at once; years later
    for k in range(7): fx('clock', 166.6 + 0.3 * k, -14, dur=0.25, fo=0.08)         # C15 seven question marks
    # chapter 3: key 7
    fx('ring', 173.0, -18, dur=2.0, fo=0.8)                                          # D01 key 7
    fx('boom', 182.4, -14)                                                           # D03 the lit frame in the black
    fx('switch_off', 188.3, -12); fx('switch_off', 188.9, -12)                       # D04 the torches come on
    fx('whoosh', 190.5, -20)                                                         # D05 the beam touches nothing
    fx('whoosh', 203.7, -14)                                                         # D07 the torches swing away
    for k in range(3): fx('heartbeat', 204.5 + 0.8 * k, -14, dur=0.45, fo=0.1)
    fx('ring', 207.2, -16, dur=1.5, fo=0.6); stamp(208.8, -2)                        # D08 KEY 7 ONLY
    key_in(220.4, -8); fx('door_creak', 221.2, -8)                                   # D11 the crate opens
    fx('dark_wind', 223.4, -10, dur=4.5, fo=1.5); fx('ring', 223.6, -20, dur=4.0, fo=1.5)   # D12 far too deep
    fx('door_slam', 231.3, -6); key_in(231.9, -8)                                    # D13 the lid shuts; the lock turns
    fx('door_slam', 236.15, -10); fx('boom', 236.2, -14)                             # D14 it shudders once
    # chapter 4: key 12
    fx('run_concrete', 242.0, -18, dur=3.5, fo=1.0); fx('boom', 247.2, -8)           # E01 a few steps, he falls
    for k in range(3): fx('heartbeat', 249.0 + 0.7 * k, -10, dur=0.45, fo=0.1)      # E02 no sound
    fx('ring', 249.0, -20, dur=2.0, fo=0.8)
    for k in range(6): fx('heartbeat', 251.4 + 0.6 * k, -12, dur=0.45, fo=0.1)      # E03 held down
    fx('voice_rev', 251.5, -16, dur=4.0, fo=1.5)
    fx('ring', 257.3, -18, dur=1.5, fo=0.6); fx('boom', 257.5, -14)                  # E04 key 12
    for k in range(16): fx('marker', 260.8 + 0.18 * k, -16, dur=0.15, fo=0.05)      # E05 the tally
    fx('boom', 266.5, -12)
    for k in range(6): fx('heartbeat', 267.8 + 0.7 * k, -12, dur=0.45, fo=0.1)      # E06 shaking
    fx('clock', 275.5, -22, dur=4.0, fo=1.0)                                         # E07 years later
    for k in range(3): fx('heartbeat', 281.0 + 0.8 * k, -12, dur=0.45, fo=0.1)      # E08 his eyes
    fx('boom', 284.6, -6); fx('breath', 284.8, -6, dur=4.5, fo=1.5)                  # E09 the green thing
    fx('flesh', 289.6, -10, dur=4.0, fo=1.2); fx('squish', 290.5, -14, dur=1.2, fo=0.4)   # E10 the skin
    fx('breath', 295.2, -8, dur=4.0, fo=1.2); fx('eye_wet', 295.4, -4, dur=0.9); fx('boom', 295.5, -10)   # E11 an eye opens
    fx('whisper', 300.0, -12); fx('voice_rev', 300.4, -14, dur=2.5, fo=1.0)         # E12 the memories
    fx('ring', 303.0, -20, dur=4.0, fo=1.5)                                          # E13 alone
    # chapter 5: still warm
    fx('paper', 315.5, -10, dur=0.8); fx('hit_whoosh', 316.0, -14)                   # F02 July 2
    for k in range(2): fx('heartbeat', 326.0 + 0.8 * k, -14, dur=0.45, fo=0.1)      # F04 the steam: warm
    fx('squish', 330.5, -14, dur=1.5, fo=0.5); fx('boom', 331.0, -14)               # F05 red under the sheet
    fx('paper', 333.0, -10, dur=0.8)                                                 # F06 July 4
    fx('whoosh', 338.5, -14)                                                         # F07 a second sheet
    fx('boom', 342.5, -14); fx('dark_wind', 342.3, -16, dur=3.0, fo=1.0)             # F08 the other thing the door does
    for k in range(6): fx('paper', 345.6 + 0.4 * k, -14, dur=0.4, fo=0.1)           # F09 the pages flip
    for k in range(6): fx('clock', 349.0 + 0.5 * k, -14, dur=0.3, fo=0.1)           # F10 his watch
    fx('typewriter', 353.3, -12, dur=1.0, fo=0.2); stamp(354.4, -2)                  # F11 VERIFIED
    stamp(W_('testing', 356) - 0.1, 0)                                               # F12 TESTING SUSPENDED
    # chapter 6: Site-62
    fx('paper', 365.6, -10, dur=0.8); fx('typewriter', 366.0, -16, dur=2.0, fo=0.5)   # G01 the memo
    for k in range(5): fx('breaker', 372.0 + 0.35 * k, -10 - k * 0.5)                # G02 the lights go up
    stamp(394.6, -2)                                                                 # G06 SITE-62
    fx('paper', 404.0, -12, dur=0.8)                                                 # G08 the badge
    fx('boom', 413.9, -16)                                                           # G10 the coffin
    fx('paper', 417.7, -12, dur=0.8); stamp(418.0, -2)                               # G11 CLONED
    for k in range(3): fx('heartbeat', 420.4 + 0.9 * k, -16, dur=0.45, fo=0.1)      # G12 the photo
    jingle(G13_T + 0.1, -6, 1.2); creak(G13_T + 1.3, -6)                             # G13 the keys in, the door shut
    fx('door_slam', G13_T + 2.0, -2); fx('boom', G13_T + 2.05, -6)
    fx('explosion', 429.5, -2, dur=2.5, fo=1.2); fx('ring', 429.95, -14, dur=3.0, fo=1.5)   # G14 the warhead
    # chapter 7: 53 minutes
    fx('gen_die', 436.6, -10)                                                        # H01 the city goes dark
    for k in range(6): fx('lights_off', 437.0 + 0.6 * k, -14, dur=0.4, fo=0.15)
    fx('gen_die2', 441.8, -10)                                                       # H02 Site-62 goes dark, lamp by lamp
    for k in range(5): fx('lights_off', 442.2 + 0.45 * k, -8, dur=0.5, fo=0.15)
    for k in range(12): fx('clock', 446.4 + 0.24 * k, -14, dur=0.2, fo=0.06)        # H03 fifty-three minutes
    for k in range(4): fx('heartbeat', 454.6 + 0.7 * k, -10, dur=0.45, fo=0.1)      # H05 one face
    fx('breath', 457.6, -12, dur=4.0, fo=1.2); fx('whisper', 458.0, -16)             # H06 the shapes
    fx('breath', 461.6, -4, dur=4.0, fo=1.0)                                         # H07 a slow breath, right next to them
    for k in range(4): fx('heartbeat', 461.8 + 0.7 * k, -12, dur=0.45, fo=0.1)
    fx('paper', 465.9, -12, dur=0.8); stamp(468.0, -2)                               # H08 ACCESS GRANTED
    fx('voice_rev', 472.0, -16, dur=2.5, fo=1.0); fx('flesh', 474.4, -16, dur=1.5, fo=0.5)   # H09 green like the creature
    fx('breath', 484.0, -14, dur=2.5, fo=1.0)                                        # H11 just outside the light
    for k in range(3): fx('lights_off', 487.5 + 1.1 * k, -18, dur=0.3, fo=0.1)      # H12 the lamps, holding
    fx('breaker', LAMPS_BACK, -4); fx('lights_off', LAMPS_BACK + 0.4, -14, dur=0.4)  # H13 the lights come back
    for k in range(3): fx('heartbeat', 493.0 + 0.8 * k, -14, dur=0.45, fo=0.1)
    fx('dark_wind', 494.8, -16, dur=2.2, fo=0.8)                                     # H14 the black beyond the last lamp
    # ending
    fx('creak_metal', 514.0, -22, dur=1.2, fo=0.4)                                   # I01 the door at night
    jingle(518.0, -18, 1.6); fx('ring', 519.6, -16, dur=2.0, fo=0.8)                 # I02 key 7 glints
    for t0 in (525.0, 525.6, 526.0, 526.6): fx('switch_off', t0, -12)                # I03 the torch flickers out
    fx('breath', 526.4, -6, dur=2.0, fo=0.8)
    fx('hit_whoosh', RULE_T - 0.3, -4); fx('stamp', RULE_T - 0.05, -2); fx('boom', RULE_T, -2)   # RULE 004


def voice():
    x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', os.path.join(HERE, 'voice', 'preview_en.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32).astype(np.float64)
    V[:min(N, len(x))] = x[:N]


def mix():
    voice(); beds(); effects()
    for a, b in SILENCE:                                              # near silence on the cuts to black
        i, j = int(a * SR), int(b * SR); A[i:j] *= db(-24); FX[i:j] *= db(-24)
    env = uniform_filter1d(maximum_filter1d(np.abs(V), int(0.05 * SR)), int(0.3 * SR))    # duck the beds under the voice
    duck = 1 - 0.55 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
    m = V * db(0) + A * duck + FX * (1 - 0.3 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1))
    m = m / max(np.abs(m).max(), 1e-9) * 0.7
    raw = os.path.join(HERE, 'mix_raw.wav')
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', raw], input=m.astype(np.float64).tobytes(), check=True)
    subprocess.run([FF, '-y', '-v', 'error', '-i', raw, '-af', 'loudnorm=I=-18:TP=-3.5:LRA=11', '-ar', str(SR), MIX], check=True)
    os.remove(raw); print('mix', MIX)


if __name__ == '__main__':
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=1280:720', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
