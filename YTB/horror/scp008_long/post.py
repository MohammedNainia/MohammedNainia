"""SCP-008 THE ZOMBIE PLAGUE (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp008_en_1920x1080.mp4 from the rendered picture (scp008_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa"; Reyes: the Short's takes. Every effect is a real recording from Pixabay
(sfx/picks.json, reused from earlier episodes), none made in code.
After "SCP-008" (unknown author), SCP Wiki, https://scpwiki.com/scp-008, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, TEST_END, RULE_T, T, W_, ease, ramp, T_SCR, T_DEAD, T_CLOCK, KNOCKS
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp008_full_narration.mp4'); OUT = os.path.join(HERE, 'scp008_en_1920x1080.mp4')


def db(x): return 10 ** (x / 20)


_C = {}; _PK = {}


def load(name):
    if name not in _C:
        p = os.path.join(SFX, name + '.mp3')
        x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(np.float64)
        a = np.abs(x); act = a[a > a.max() * 0.05]; r = np.sqrt(np.mean(act ** 2)) if len(act) else 1.0
        _C[name] = x * db(-20) / max(r, 1e-9)                         # every clip to the same loudness before the gains below
    return _C[name]


def peak(name, within=3.0):
    """where the clip's hit is (s): the loudest 10 ms in its first few seconds"""
    if name not in _PK:
        x = np.abs(load(name)[:int(within * SR)]); _PK[name] = uniform_filter1d(x, int(0.01 * SR)).argmax() / SR
    return _PK[name]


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


def hit(name, t, g=0.0, dur=None, fo=0.3):
    """the clip's own hit lands on t"""
    p = peak(name); s = max(0.0, p - 0.08); fx(name, t - (p - s), g, dur=dur, fo=fo, skip=s)


def bed(name, a, b, g, fi=0.6, fo=0.6, bus=None, skip=0.0):
    if b - a > 0.2:
        x = looped(name, b - a + fo + skip)[int(skip * SR):]; put(A if bus is None else bus, fade(x, fi, fo), a, g)


def shot_range(name):
    i = [k for k, (_, n) in enumerate(SHOTS) if n == name][0]
    return SHOTS[i][0], (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TEST_END)


def shots(*names):
    for n in names: yield shot_range(n)


def shot_range(name):
    i = [k for k, (_, n) in enumerate(SHOTS) if n == name][0]
    return SHOTS[i][0], (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TEST_END)


def shots(*names):
    for n in names: yield shot_range(n)


# ---------------------------------------------------------------- the beds, set by set
GLOVE = ['A01', 'B02', 'B04', 'B07', 'E08', 'F05', 'F08', 'H04']
DESK = ['A02', 'B01', 'B10', 'B11', 'B14', 'B17', 'C11', 'D14']
DOOR = ['A03', 'A07', 'C12', 'G03', 'G07', 'G08', 'H08']
FILE = ['A04', 'B08', 'B09', 'B15', 'D01', 'D02', 'D05', 'D06', 'D07', 'D08', 'D09', 'D10', 'D11', 'D13', 'E03', 'E06', 'E07', 'E09', 'E10', 'E14', 'F01', 'I04']
CORR = ['A05', 'A09', 'B06', 'B13', 'C01', 'C02', 'C05', 'C06', 'C07', 'C09', 'D12', 'F02']
ZED = ['A05', 'C01', 'C02', 'C06', 'C07', 'C09']
PILLS = ['A06', 'E11', 'E12', 'F03', 'F04', 'H03', 'I02']
SITE = ['A08', 'D03', 'D15', 'E13', 'I01']
WORDS = ['B03', 'B16', 'C08', 'C10', 'C13']
EYES = ['B05', 'B12', 'G01']
VEIN = ['C03', 'C04']
RULEW = ['D04', 'G09', 'H02', 'H06', 'I03', 'X01']
MICRO = ['E01', 'E02']
SPACE = ['E04', 'E05']
LAB = ['F06', 'G02', 'G05']
REYES = ['F07', 'G04', 'G06', 'I05']
RADIO = ['H01']
TECH = ['H05', 'H07']
PALM = ['H09']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']


def beds():
    for a, b in shots(*GLOVE): bed('amb_facility', a, b, -18); bed('lamp_buzz', a, b, -30)
    for a, b in shots(*DESK): bed('amb_room', a, b, -18); bed('clock', a, b, -26)
    for a, b in shots(*DOOR): bed('amb_facility', a, b, -18); bed('amb_drone', a, b, -24)
    for a, b in shots(*FILE): bed('amb_room', a, b, -19); bed('amb_drone', a, b, -26)
    for a, b in shots(*CORR): bed('amb_facility', a, b, -16); bed('lamp_buzz', a, b, -28)
    for a, b in shots(*ZED): bed('breath', a, b, -24, skip=a % 5)
    for a, b in shots(*PILLS): bed('amb_drone', a, b, -20); bed('lamp_buzz', a, b, -32)
    for a, b in shots(*SITE): bed('wind', a, b, -16); bed('dark_wind', a, b, -24)
    for a, b in shots(*WORDS): bed('amb_drone', a, b, -22)
    for a, b in shots(*EYES): bed('amb_drone', a, b, -20)
    for a, b in shots(*VEIN): bed('heartbeat', a, b, -14, skip=a % 3); bed('amb_drone', a, b, -22)
    for a, b in shots(*RULEW): bed('amb_facility', a, b, -18)
    for a, b in shots(*MICRO): bed('amb_room', a, b, -20); bed('lamp_buzz', a, b, -32)
    for a, b in shots(*SPACE): bed('space', a, b, -16, skip=a % 60); bed('amb_drone', a, b, -24)
    for a, b in shots(*LAB): bed('amb_facility', a, b, -18); bed('lamp_buzz', a, b, -30)
    for a, b in shots(*REYES): bed('amb_room', a, b, -20)
    for a, b in shots(*TECH): bed('amb_room', a, b, -22); bed('amb_drone', a, b, -22)
    for a, b in shots(*PALM): bed('amb_drone', a, b, -18)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -24)
    bed('furnace', 20.3, 24.8, -10, fi=2.5, fo=0.3)                                              # A07 the fire behind the window
    bed('phone', 169.5, 175.4, -12, fi=0.05, fo=0.4)                                              # C11 a phone in an empty office
    bed('furnace', 266.6, 269.6, -8, fi=1.5, fo=0.2)                                              # D15 the site burns
    bed('radio', 462.6, T_DEAD, -18, fi=0.3, fo=0.05); bed('crt_noise', T_DEAD, 469.0, -18, fi=0.02, fo=0.4)   # H01 the link dies
    bed('steps2', 446.3, 452.4, -16, fi=0.6, fo=0.6)                                              # G08 back and forth behind the door
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.4, b, -20, fi=1.0, fo=0.5)
    a, b = shot_range('TAIL'); bed('amb_room', a, b, -22, fi=0.5, fo=3.0); bed('amb_drone', a, b, -26, fi=0.5, fo=3.0)


SILENCE = [(0.0, 0.1), (495.9, 496.2), (511.6, 512.2), (535.07, 535.5)]    # the breath before the knocks; the white; before the rule


# ---------------------------------------------------------------- the effects, on the picture's beats
def stamp(t0, g=0.0):                                                  # stamp_on lands at t0 + 0.2
    hit('stamp', t0 + 0.2, g); hit('boom', t0 + 0.25, g - 4)


def slam_(t0, g=0.0): hit('hit_whoosh', t0, g - 4); hit('boom', t0 + 0.05, g - 2)
def line(t, g=-14, d=1.0): fx('marker', t, g, dur=d, fo=0.3)
def beats(t, n, step=0.8, g=-14):
    for k in range(n): fx('heartbeat', t + step * k, g, dur=0.45, fo=0.1)
def tear(t, g=-6): hit('glove', t, g, dur=1.0, fo=0.3); fx('ring', t + 0.1, g - 20, dur=2.0, fo=1.0)
def seconds(a, b, g=-24):
    for k in range(int(b - a)): fx('beep', a + k + 1, g, dur=0.15, fo=0.05)


def effects():
    # cold open
    tear(T_SCR + 0.15, -4); beats(T_SCR + 0.6, 2, 0.7, -14)                                      # A01 one scratch
    fx('clock', 2.6, -12, dur=1.4, fo=0.3)                                                       # A02 three hours
    hit('knock2', T('beg', 4) + 0.2, -8, dur=0.4)                                                # A03 a palm on the glass
    stamp(T('infects', 7.7), 0); stamp(T('kills', 10), 0)                                        # A04 the two numbers
    t0 = T('stand', 12.8); fx('flesh', t0 - 0.2, -18, dur=1.6, fo=0.5); fx('breath', t0 + 0.6, -14, dur=2.0, fo=0.8)   # A05 it stands up
    hit('burn_flash', 24.3, -6)                                                                  # A07 the fire
    fx('hit_whoosh', 27.6, -6); stamp(T('this', 27.6) + 0.1, 0)                                  # A09 the title
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)
    # chapter 1
    tear(T('scratch', 41) + 0.1, -6)                                                             # B02 a scratch
    slam_(T('splash', 42), -4); slam_(T('drop', 43), -4)                                         # B03
    for w, a in (('blood', 48), ('spit', 49), ('sweat', 50), ('anything', 50.5)): slam_(T(w, a), -6)   # B04
    beats(54.2, 4, 0.9, -16)                                                                     # B05 the eyes
    fx('paper', 65.5, -14, dur=0.8)                                                              # B08
    stamp(74.3, 0); stamp(T('one', 76.4), 0)                                                     # B09 100% / 100%
    fx('clock', 81.4, -12, dur=2.0, fo=0.3)                                                      # B10 noon
    fx('beep', 89.6, -14, dur=0.4)                                                               # B11 the thermometer
    for w, a in (('names', 92.8), ('rooms', 94), ('which', 95)): slam_(T(w, a), -10)            # B13
    fx('whisper', 93.0, -24)
    fx('clock', 98.2, -14, dur=3.3, fo=0.5); beats(99.0, 4, 1.3, -16)                            # B14 the coma
    line(104.0, -14)                                                                             # B15
    slam_(T('death', 106), 0)                                                                    # B16 DEATH.
    t0 = T('gets', 110.5); fx('breath', t0 - 0.3, -10, dur=1.6, fo=0.6); hit('boom', t0, -10)    # B17 the body gets up
    # chapter 2
    fx('flesh', 120.0, -20, dur=2.0, fo=0.6)                                                     # C02 rot
    ts = [T('gunshots', 138) + 0.1, T('gunshots', 138) + 0.6, T('bleed', 140) - 0.2]
    for t0 in ts: hit('gunshot', t0, -2)                                                         # C05 the guard fires
    fx('steps2', 142.5, -16, dur=4.0, fi=0.3, fo=0.6)                                            # C06 it keeps walking
    slam_(T('more', 154), -4)                                                                    # C08 TEN YEARS. NO FOOD.
    fx('breath', 158.2, -14, dur=3.0, fo=1.0)                                                    # C09 its face
    for w, a in (('stand', 162), ('walk', 163), ('grab', 164), ('bite', 165), ('crawl', 166)): slam_(T(w, a), -6)   # C10
    fx('door_creak', 176.2, -12, dur=2.0, fo=0.6)                                                # C12 the handle
    slam_(179.9, -4); hit('boom', T('heavy', 183.5), 0); hit('door_slam', T('heavy', 183.5), -6) # C13
    # chapter 3
    hit('boom', T('euclid', 190), -14); line(T('euclid', 190) + 0.3, -14)                        # D01
    line(T('five', 194), -12)                                                                    # D02 CLASS V ringed
    for t_in, t_b in ((210.8, T('burned', 212.8)), (216.3, T('burned', 218.7)), (222.5, T('burned', 228.2)), (231.9, T('answer', 235))):
        fx('paper', t_in, -12, dur=0.8); stamp(t_b, 0); fx('burn_flash', t_b + 0.3, -16)          # D05-D08 the rule cards
    fx('paper', 243.4, -12, dur=0.8)                                                             # D10 EVACUATION PLAN
    stamp(T('no', 250.3), 0)                                                                     # D11 NONE
    fx('steps', 254.6, -16, dur=2.2, fo=0.5)                                                     # D12 staff waved back
    for n in range(3): fx('paper', 257.4 + (n + 1) * 0.7, -14, dur=0.5, fo=0.2)                  # D13 the calendar
    beats(261.0, 4, 1.1, -16)                                                                    # D14 nobody is coming
    hit('burn_flash', 268.4, -2); hit('boom', 269.2, 0)                                          # D15 it burns
    # chapter 4
    fx('whoosh', 273.3, -22)                                                                     # E01
    fx('whisper', 280.5, -22); fx('flesh', 281.0, -24, dur=3.0, fo=1.0)                          # E02 it teaches the others
    for i in range(8): line(287.4 + i * 0.35, -16, 0.4)                                          # E03 lines blacked out
    fx('ring', 293.0, -24, dur=3.0, fo=1.2)                                                      # E04 the speck
    fx('dark_wind', 299.5, -14, dur=6.0, fi=1.5, fo=1.5)                                         # E05 it takes over
    fx('paper', 307.0, -14, dur=0.8)                                                             # E06 the folder
    stamp(T('unknown', 324), 0)                                                                  # E07 STATUS UNKNOWN
    fx('paper', 333.0, -12, dur=0.8); line(342.0, -14, 3.0)                                      # E09, E10 the addendum
    fx('ring', 351.8, -26, dur=2.5, fo=1.0)                                                      # E11 the pills
    fx('whoosh', 369.4, -24)                                                                     # E14
    # chapter 5
    fx('paper', 374.0, -12, dur=0.8); stamp(T('not', 374) + 0.2, 0)                              # F01 NOT IN THE FILE
    hit('door_slam', T('behind', 386) + 0.4, -6)                                                 # F03 the cage closes
    beats(394.0, 3, 0.9, -16); fx('whisper', T('i', 396.9), -18)                                 # F05 I was touched
    tear(T('tore', 409) + 0.1, -4)                                                               # F08 he tore his glove
    # chapter 6
    beats(414.0, 2, 0.8, -12)                                                                    # G01 her eye
    fx('paper', 433.3, -18, dur=0.6)                                                             # G05 the clipboard lowers
    beats(435.4, 5, 0.6, -14)                                                                    # G06 burning up
    fx('paper', 439.0, -12, dur=0.9)                                                             # G07 the note slides under the door
    fx('ring', 454.6, -26, dur=3.0, fo=1.0)                                                      # G09 the rule
    # chapter 7
    hit('snip', 466.2, -14)                                                                      # H01 chewed through
    seconds(T_CLOCK, 477.6, -24)                                                                 # H02 the timer counts
    fx('lights_off', 478.0, -22, dur=1.5, fo=0.5)                                                # H03 the pills, dim
    beats(487.0, 4, 0.8, -14)                                                                    # H05 nobody left to ask
    seconds(490.2, 494.0, -18)                                                                   # H06 07:59
    for t0 in KNOCKS: hit('knock', t0, -2, dur=0.6, fo=0.2)                                      # H07 three slow knocks
    fx('eye_wet', 499.2, -20, dur=1.0, fo=0.4)                                                   # H08 fingers on the glass
    fx('ring', T('scratch', 506), -20, dur=3.0, fo=1.0); beats(504.0, 6, 0.7, -12)               # H09 the scratch
    seconds(509.6, 510.6, -14); hit('beep', 510.6, -4, dur=0.6); hit('boom', 510.6, 0); hit('burn_flash', 510.9, 0)   # X01 08:00:00
    fx('furnace', 510.8, -6, dur=1.4, fi=0.05, fo=0.6)
    # end
    fx('wind', 512.4, -14, dur=5.0, fi=1.5, fo=1.0)                                              # I01 morning
    for k in range(3): fx('beep', 521.5 + k * 0.5, -18, dur=0.2, fo=0.05)                        # I03 08:00:00 blinking
    stamp(T('break', 524) + 0.6, 0)                                                              # I04 CLOSED
    fx('hit_whoosh', RULE_T - 0.3, -4); hit('stamp', RULE_T, -2); hit('boom', RULE_T, -2)        # RULE 008
    hit('knock2', 548.0, -24, dur=0.6)                                                           # TAIL one distant knock


def voice():
    x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', os.path.join(HERE, 'voice', 'preview_en.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32).astype(np.float64)
    V[:min(N, len(x))] = x[:N]


def mix():
    voice(); beds(); effects()
    for a, b in SILENCE:                                              # near silence on the cuts to black and the held beats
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
    covered = set(GLOVE + DESK + DOOR + FILE + CORR + PILLS + SITE + WORDS + EYES + VEIN + RULEW + MICRO + SPACE + LAB + REYES + RADIO + TECH + PALM + CARDS + ['BLK', 'RULE', 'TAIL'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
