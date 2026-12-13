"""SCP-006 THE FOUNTAIN OF YOUTH (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp006_en_1920x1080.mp4 from the rendered picture (scp006_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa". Every effect is a real recording from Pixabay (sfx/picks.json), none made in code.
After "SCP-006" (unknown author, rewritten by Epic Phail Spy and Proxtown), SCP Wiki, https://scpwiki.com/scp-006, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, END, TEST_END, RULE_T, T
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp006_full_narration.mp4'); OUT = os.path.join(HERE, 'scp006_en_1920x1080.mp4')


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
    if len(x) <= 2 * k: k = max(1, len(x) // 4)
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
    if b - a > 0.2: put(A if bus is None else bus, fade(looped(name, b - a + fo), fi, fo), a, g)


def shot_range(name):
    i = [k for k, (_, n) in enumerate(SHOTS) if n == name][0]
    return SHOTS[i][0], (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TEST_END)


def shots(*names):
    for n in names: yield shot_range(n)


# ---------------------------------------------------------------- the beds, set by set
SPRING = ['A01', 'A09', 'A10', 'B08', 'B15', 'C02', 'D04', 'E14', 'F04', 'F07', 'G05', 'H01', 'I02', 'I05']
LAB = ['A02', 'C08', 'C09']
HAND = ['A03', 'C06', 'G16', 'I03']
FILE = ['A04', 'A05', 'A08', 'B11', 'C01', 'C03', 'C04', 'C05', 'C07', 'C12', 'D01', 'D02', 'D09', 'D10', 'D15', 'E01', 'E06', 'E10', 'E12', 'E13', 'E16',
        'F01', 'F02', 'F09', 'I01']
BURN = ['A06', 'E08', 'E09', 'E11', 'E15', 'F03', 'G10', 'G11', 'G12', 'G13', 'G15', 'H07']
BRIEF = ['A07', 'D03', 'D08', 'D14', 'F06']
MAP = ['B01', 'B09', 'B10', 'B13']
PLANT = ['B02', 'B03', 'B04', 'B05', 'B14']
INSIDE = ['B06', 'B07']
CHIMP = ['C10', 'C11']
SUIT = ['D05', 'G01']
POOL = ['D06', 'D07', 'G02', 'G03']
UNDER = ['G04', 'G06', 'G07', 'I04']                                  # close-ups underwater: the visor, the glove
O5 = ['D11', 'E04', 'F10', 'H03', 'H04']
FACES = ['D12', 'F05', 'G08', 'G14', 'G17', 'G18']
CARRY = ['E05', 'F08', 'H02']
DOOR = ['E07', 'H05', 'H06']
WORDS = ['B12', 'D13', 'E02', 'E03', 'G09']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']
INCIN = T('incineration', 258); BURN_T = 410.4                       # the empty room's fire; her fire


def beds():
    for a, b in shots(*SPRING): bed('trickle', a, b, -22); bed('amb_drone', a, b, -20)
    for a, b in shots(*LAB): bed('amb_room', a, b, -18); bed('lamp_buzz', a, b, -28)
    for a, b in shots(*HAND): bed('amb_drone', a, b, -18)
    for a, b in shots(*FILE): bed('amb_room', a, b, -18); bed('amb_drone', a, b, -22)
    for a, b in shots(*BURN): bed('amb_facility', a, b, -16); bed('lamp_buzz', a, b, -26); bed('amb_drone', a, b, -18)
    for a, b in shots(*BRIEF): bed('murmur', a, b, -26); bed('amb_room', a, b, -20)
    for a, b in shots(*MAP): bed('amb_room', a, b, -20); bed('clock', a, b, -30)
    for a, b in shots(*PLANT): bed('wind', a, b, -16); bed('amb_facility', a, b, -26)
    for a, b in shots(*INSIDE): bed('amb_facility', a, b, -16); bed('dark_wind', a, b, -26)
    for a, b in shots(*CHIMP): bed('amb_room', a, b, -18); bed('amb_drone', a, b, -22)
    for a, b in shots(*SUIT): bed('amb_room', a, b, -18); bed('lamp_buzz', a, b, -28)
    for a, b in shots(*POOL): bed('underwater', a, b, -14)
    for a, b in shots(*UNDER): bed('underwater', a, b, -15)
    for a, b in shots(*O5): bed('amb_drone', a, b, -14)
    for a, b in shots(*FACES): bed('amb_drone', a, b, -16)
    for a, b in shots(*CARRY): bed('amb_facility', a, b, -18); bed('car_idle', a, b, -28)
    for a, b in shots(*DOOR): bed('amb_facility', a, b, -16); bed('lamp_buzz', a, b, -26)
    for a, b in shots(*WORDS): bed('amb_drone', a, b, -26)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -24)
    a, b = shot_range('B14'); bed('dark_wind', a, b, -22)
    bed('alarm', 213.6, 218.6, -22, fi=0.2, fo=0.4)                                                 # D14 the screen flashes red
    bed('alarm', 353.0, 357.4, -24, fi=0.2, fo=0.2)                                                 # G09 the code is called on her
    bed('fire', INCIN, 260.2, -10, fi=0.05, fo=0.3)                                                 # E11 the empty room burns
    bed('fire', 277.9, 280.9, -14, fi=0.3, fo=0.3)                                                  # E15 fire for anyone it touches
    bed('fire', BURN_T, 412.6, -6, fi=0.05, fo=0.1)                                                 # H07 her fire, cut by the black
    for a, b in shots('BLK'): bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.4, b, -18, fi=1.0, fo=4.0)                   # the end screen, fading out


SILENCE = [(0.0, 0.2), (346.7, 347.5), (412.65, 415.0), (436.2, 436.9)]                         # near silence before the bubble, after the fire


# ---------------------------------------------------------------- the effects, on the picture's beats
def stamp(t0, g=0.0):                                                  # stamp_on/xstamp land at t0 + 0.2; the clip's thump is 0.55 s in
    fx('stamp', t0 - 0.35, g); fx('boom', t0 + 0.15, g - 4)


def bubble(t, g=-8): fx('bubble', t - 0.15, g, skip=4.25, dur=0.6, fo=0.2)          # one bubble (the clip's loudest pop is 4.39 s in)
def tick(t, g=-14): fx('marker', t, g, dur=0.45, fo=0.15)                            # a red tick or line on paper
def click(t, g=-10): fx('igniter', t - 0.44, g, dur=0.9, fo=0.2)                     # one igniter click (0.44 s in)
def whump(t, g=-2): fx('gas_ignite', t - 0.15, g, skip=4.2, dur=2.6, fo=0.8)         # the gas catches (4.38 s in)
def beats(t, n, step=0.8, g=-14):
    for k in range(n): fx('heartbeat', t + step * k, g, dur=0.45, fo=0.1)


def effects():
    # cold open
    fx('whoosh', 0.3, -22); bubble(3.4, -14)                                         # A01 the leaf lands
    fx('whisper', 6.8, -24)                                                          # A02 the cells
    fx('ring', 9.2, -28, dur=2.0, fo=0.8)                                            # A03 the scar fades
    for t0 in (11.4, 12.2, 13.0, 13.9): tick(t0)                                     # A04 four ticks
    stamp(T('safe', 15), -2)                                                         # A05 SAFE
    fx('door_slam', 18.5, -10); stamp(T('killed', 18), 0)                            # A06 CONTACT = TERMINATION
    fx('marker', 29.4, -12, dur=1.0, fo=0.3)                                         # A08 the tab circled
    fx('ring', 31.0, -24, dur=3.0, fo=1.2)                                           # A09 the truth
    fx('hit_whoosh', 34.9, -4); stamp(35.2, 0)                                       # A10 the title
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)                          # chapter cards
    # chapter 1: the factory that makes nothing
    fx('stamp', 45.6, -16, dur=0.8); fx('marker', 46.4, -14, dur=1.0, fo=0.3)        # B01 the pin, the line
    fx('whoosh', 47.6, -18)                                                          # B02 the plant
    fx('creak_metal', 59.4, -24, dur=1.6, fo=0.6)                                    # B06 the empty hall
    fx('trickle', 63.6, -16, dur=3.0, fi=1.5, fo=0.8)                                # B07 the water under the hatch
    fx('hit_whoosh', 66.2, -10)                                                      # B08 the spring revealed
    fx('stamp', T('nineteenth', 69) - 0.2, -10, dur=0.8)                             # B09 1800s
    fx('stamp', 73.8, -12, dur=0.8); fx('stamp', T('1991', 74) - 0.2, -6, dur=0.8)    # B10 1902, 1991
    fx('marker', T('political', 80), -12, dur=0.9, fo=0.3); stamp(T('political', 80) + 0.6, -2)   # B11
    fx('hit_whoosh', 83.3, -4); fx('boom', 83.6, -2)                                 # B12 1991
    t0 = T('fell', 86) - 0.2; fx('creak_metal', t0 - 0.1, -8, dur=1.2, fo=0.4); fx('boom', t0, -8)   # B13 the star cracks
    fx('clock', 90.0, -26, dur=5.5, fo=1.5)                                          # B14 a hundred years
    # chapter 2: the water
    fx('paper', 103.0, -12, dur=0.8)                                                 # C01 the lab sheet
    bubble(107.4, -16)                                                               # C02 simple mineral water
    stamp(T('health', 112), -2)                                                      # C03 "HEALTH"
    tick(T('dna', 115) + 0.3); tick(T('cells', 121) + 0.2); tick(126.6); tick(T('frighteningly', 126), -10)   # C04-C07
    fx('ring', 123.6, -28, dur=1.8, fo=0.8)                                          # C06 wounds close
    fx('whisper', 135.6, -22)                                                        # C08 the bacteria vanish
    fx('breath', 143.4, -24, dur=2.0, fo=0.8)                                        # C10 the old chimp turns young
    fx('ring', 146.5, -26, dur=2.5, fo=1.0)                                          # C11
    stamp(T('tested', 150) + 0.3, 0)                                                 # C12 TESTED ON PEOPLE?
    # chapter 3: the lie
    fx('paper', 157.1, -12, dur=0.8)                                                 # D01 the memo
    fx('whoosh', 176.0, -18)                                                         # D05 the suit
    fx('bubble', 180.4, -12, skip=0.4, dur=2.6, fo=0.8)                              # D06 lowered into the pool
    bubble(184.8, -6); beats(185.6, 3, 0.8, -16)                                     # D07 a single bubble
    fx('paper', 191.5, -12, dur=0.8)                                                 # D09 the clipboard
    fx('paper', 196.6, -12, dur=0.8); fx('marker', 198.0, -12, dur=0.9, fo=0.3)      # D10 the A tab, circled
    fx('whisper', 200.2, -18)                                                        # D11 the O5 eyes
    fx('radio', 203.6, -10); fx('radio', 205.6, -12)                                 # D12 the commander's radio
    fx('hit_whoosh', 208.9, -4); fx('boom', 209.2, -2); fx('radio', 209.0, -14)      # D13 PROCEDURE 006-Xi-12
    stamp(T('cover', 218), 0)                                                        # D15 COVER STORY
    # chapter 4: what happens if it touches you
    fx('marker', 224.2, -14, dur=0.8, fo=0.3); fx('marker', T('three', 224), -10, dur=1.0, fo=0.3)   # E01 THREE O5
    fx('boom', 229.7, -8)                                                            # E02 NOT ONE.
    fx('hit_whoosh', 230.7, -4); fx('boom', 231.0, -2)                               # E03 THREE.
    fx('whisper', 233.0, -22)                                                        # E04 the council
    fx('steps', 235.4, -18, skip=3.0, dur=4.0, fo=0.8)                               # E05 the guards carry it away
    fx('marker', 239.9, -14, dur=0.8, fo=0.3)                                        # E06 the last rule
    fx('door_slam', 242.9, -4)                                                       # E07 confined
    beats(248.0, 3, 0.9, -16)                                                        # E08 studied
    stamp(T('terminated', 251), 0)                                                   # E09 CONTACT = TERMINATION
    fx('marker', 255.0, -14, dur=0.8, fo=0.3)                                        # E10 which method
    click(INCIN - 0.75, -8); click(INCIN - 0.45, -10); whump(INCIN, 0); fx('burn_flash', INCIN, -6)   # E11 incineration
    fx('marker', 260.6, -14, dur=0.8, fo=0.3); stamp(T('report', 262) + 1.6, -2)    # E12 REPORT NOT IN FILE
    fx('marker', T('founder', 271) - 1.2, -12, dur=1.4, fo=0.3)                      # E13 the founder's line
    bubble(276.7, -14)                                                               # E14 safe water
    fx('burn_flash', 278.0, -10)                                                     # E15 fire
    # chapter 5: what the file doesn't say
    fx('paper', 287.9, -12, dur=0.8); fx('whoosh', 288.4, -16); stamp(289.6, 0)      # F01 NOT IN THE FILE
    click(297.0, -12); click(297.3, -14)                                             # F03 the pilots light
    beats(304.0, 2, 0.8, -14)                                                        # F05 because they would know
    fx('steps', 315.5, -20, skip=12.0, dur=3.5, fo=0.8)                              # F08 to the car
    fx('marker', 319.8, -12, dur=0.9, fo=0.3)                                        # F09 THREE O5 circled
    fx('whisper', 323.6, -16)                                                        # F10 eyes in the dark
    # chapter 6: one bubble
    fx('radio', 343.2, -22)                                                          # G05 the night dive
    bubble(347.65, -2); beats(348.3, 3, 0.7, -10)                                    # G06 one bubble rose from her glove
    fx('ring', 349.5, -16, dur=1.4, fo=0.6)                                          # G07 her visor
    fx('radio', 350.5, -8); fx('radio', 352.2, -12)                                  # G08 the commander says it
    fx('hit_whoosh', 352.6, -4); fx('boom', 352.9, -2)                               # G09 PROCEDURE 006-Xi-12
    fx('door_slam', 357.6, 0); fx('creak_metal', 358.3, -20, dur=1.2, fo=0.5)        # G10 the steel room
    fx('ring', 365.0, -26, dur=2.5, fo=1.0)                                          # G13 the white pieces
    beats(368.4, 4, 0.85, -12)                                                       # G14 she waited
    fx('ring', 374.4, -26, dur=2.4, fo=1.0)                                          # G16 the scar fades
    fx('whoosh', 377.9, -26)                                                         # G17 the deepest breath
    fx('boom', 381.3, -14)                                                           # G18 she understood
    # chapter 7: forever
    bubble(388.0, -16)                                                               # H01 never poison
    fx('steps', 390.5, -20, skip=20.0, dur=3.5, fo=0.8)                              # H02 to the car
    fx('whisper', 395.0, -20)                                                        # H03 they drink it
    fx('hit_whoosh', 398.4, -12)                                                     # H04 the shadow straightens
    t0 = T('terminated', 404); fx('lever', t0 - 0.55, -2, dur=1.2, fo=0.3); fx('boom', t0 + 0.3, -12)   # H06 the lever
    beats(408.4, 2, 1.0, -14); click(408.1, -8); click(408.4, -10)                   # H07 the pilots bloom on her face
    whump(BURN_T, 0); fx('burn_flash', BURN_T, -4)                                   #     then the fire
    # ending
    stamp(415.6, -2)                                                                 # I01 SAFE
    bubble(434.4, -10)                                                               # I05 one bubble reaches the surface
    fx('hit_whoosh', RULE_T - 0.3, -4); fx('stamp', RULE_T - 0.4, -2); fx('boom', RULE_T, -2)   # RULE 006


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
    covered = set(SPRING + LAB + HAND + FILE + BURN + BRIEF + MAP + PLANT + INSIDE + CHIMP + SUIT + POOL + UNDER + O5 + FACES + CARRY + DOOR + WORDS + CARDS + ['BLK', 'RULE'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=1280:720', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
