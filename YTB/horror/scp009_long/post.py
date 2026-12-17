"""SCP-009 RED ICE (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp009_en_1920x1080.mp4 from the rendered picture (scp009_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa"; Lane: Artlist "Shadow". Every effect is a real recording from Pixabay
(sfx/picks.json: 43 reused from earlier episodes, 7 new: ice crackling x2, fan, heater, kettle, drop, pour), none made in code.
After "SCP-009" by Chameleon X, SCP Wiki, https://scpwiki.com/scp-009, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, TEST_END, RULE_T, T, W_, ease, ramp, T_LAND, REVEAL
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp009_full_narration.mp4'); OUT = os.path.join(HERE, 'scp009_en_1920x1080.mp4')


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


# ---------------------------------------------------------------- the beds, set by set
ICEHAND = ['A01', 'B09']
ICEFACE = ['A02', 'A07', 'B05', 'B11', 'D11']
TANK = ['A03', 'E02', 'E03', 'E04', 'E05', 'E06', 'E07', 'E08', 'E16', 'E17', 'F02', 'F04']
DESIC = ['A04', 'A05', 'E09', 'E10', 'F03', 'G03', 'G07', 'I02']
BREAK = ['A06', 'G08', 'G09', 'G10', 'G11', 'G12', 'H04', 'I03', 'I04']
VILLAGE = ['B01']
SHORE = ['B03', 'B04', 'B12', 'B13']
SNOW = ['B08']
FILE = ['B02', 'B06', 'B07', 'B14', 'C11', 'C13', 'D02', 'D12', 'D13', 'E01', 'E11', 'E12', 'E13', 'E14', 'E15', 'F01']
CLOCK = ['B10', 'C14']
BENCH = ['C01', 'C04', 'C09', 'C10']
GRAPH = ['C02', 'C03', 'C05', 'C06', 'C07', 'C08', 'C15']
WORDS = ['C12', 'D05']
ARM = ['D01', 'D03', 'D04', 'D06', 'D07', 'D08', 'D10']
VEIN = ['D09']
LANE_C = ['F05', 'G02', 'G04', 'G05']
LANE_W = ['H01', 'H03']
GLOVE = ['F06', 'F07']
EYE = ['G01', 'G06']
MUG = ['H02']
HANDS = ['H05', 'H06']
CORR = ['I01', 'I05']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']


def beds():
    for a, b in shots(*ICEHAND): bed('dark_wind', a, b, -22); bed('amb_drone', a, b, -22)
    for a, b in shots(*ICEFACE): bed('amb_drone', a, b, -18); bed('dark_wind', a, b, -28)
    for a, b in shots(*TANK): bed('amb_facility', a, b, -17); bed('lamp_buzz', a, b, -30)
    for a, b in shots(*DESIC): bed('fan', a, b, -18); bed('amb_facility', a, b, -22)
    for a, b in shots(*BREAK): bed('heater', a, b, -19); bed('amb_room', a, b, -22)
    for a, b in shots('G09', 'G10', 'G11'): bed('kettle', a, b, -24)
    for a, b in shots(*VILLAGE): bed('wind', a, b, -15); bed('dark_wind', a, b, -24)
    for a, b in shots(*SHORE): bed('sea', a, b, -15); bed('wind', a, b, -20)
    for a, b in shots(*SNOW): bed('wind', a, b, -14); bed('dark_wind', a, b, -22)
    for a, b in shots(*FILE): bed('amb_room', a, b, -19); bed('amb_drone', a, b, -26)
    for a, b in shots(*CLOCK): bed('clock', a, b, -14); bed('amb_drone', a, b, -24)
    for a, b in shots(*BENCH): bed('amb_room', a, b, -19); bed('lamp_buzz', a, b, -30)
    for a, b in shots(*GRAPH): bed('amb_drone', a, b, -20)
    a, b = shot_range('C15'); bed('space', a, b, -16, skip=30)
    for a, b in shots(*WORDS): bed('amb_drone', a, b, -22)
    for a, b in shots(*ARM): bed('amb_room', a, b, -20); bed('lamp_buzz', a, b, -30)
    for a, b in shots(*VEIN): bed('heartbeat', a, b, -14); bed('amb_drone', a, b, -22)
    for a, b in shots(*LANE_C): bed('amb_facility', a, b, -20)
    for a, b in shots(*LANE_W): bed('heater', a, b, -20); bed('amb_drone', a, b, -26)
    for a, b in shots(*GLOVE): bed('amb_facility', a, b, -18); bed('lamp_buzz', a, b, -30)
    for a, b in shots(*EYE): bed('amb_drone', a, b, -20)
    for a, b in shots(*MUG): bed('heater', a, b, -20); bed('amb_room', a, b, -24)
    for a, b in shots(*HANDS): bed('heater', a, b, -22); bed('amb_drone', a, b, -22)
    for a, b in shots(*CORR): bed('amb_facility', a, b, -18); bed('amb_drone', a, b, -22)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -24)
    bed('alarm', 330.8, 335.6, -16, fi=0.05, fo=0.6)                                              # E07 past minus five
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.4, b, -20, fi=1.0, fo=0.5)
    a, b = shot_range('TAIL'); bed('amb_room', a, b, -22, fi=0.5, fo=3.0); bed('amb_drone', a, b, -26, fi=0.5, fo=3.0)


SILENCE = [(0.0, 0.1), (510.7, 511.7), (556.71, 557.2)]                # the second after "it took"; before the rule


# ---------------------------------------------------------------- the effects, on the picture's beats
def stamp(t0, g=0.0):                                                  # stamp_on lands at t0 + 0.2
    hit('stamp', t0 + 0.2, g); hit('boom', t0 + 0.25, g - 4)


def slam_(t0, g=0.0): hit('hit_whoosh', t0, g - 4); hit('boom', t0 + 0.05, g - 2)
def line(t, g=-14, d=1.0): fx('marker', t, g, dur=d, fo=0.3)
def beats(t, n, step=0.8, g=-14):
    for k in range(n): fx('heartbeat', t + step * k, g, dur=0.45, fo=0.1)
def crack(t, g=-10, d=1.6, which='ice_crack'): fx(which, t, g, dur=d, fo=0.4)


def effects():
    # cold open
    crack(0.2, -12, 2.5); crack(T('frost', 3) - 0.1, -8, 1.8, 'ice_crack2'); crack(T('freeze', 5.5), -6, 2.5)   # A01 frost climbs
    beats(6.2, 6, 0.9, -16); hit('boom', 8.6, -22)                                               # A02 awake under the ice
    fx('beep', 11.9, -20, dur=0.3)                                                               # A03 the readout
    stamp(T('dried', 14.8), 0)                                                                   # A04 DESICCATION
    fx('hit_whoosh', 24.5, -6); stamp(T('this', 24.6) + 0.1, 0)                                  # A07 the title
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)
    # chapter 1
    fx('steps', 33.2, -20, dur=6.0, fi=0.5, fo=1.0)                                              # B01 the hunter runs
    for w, a in (('year', 43), ('village', 44), ('tribe', 45)): line(T(w, a), -14, 0.5)          # B02 blacked out
    fx('ship_creak', 53.5, -18, dur=3.5, fo=1.0)                                                 # B04 the wreck
    crack(58.3, -8, 2.0, 'ice_crack2')                                                           # B05 encased in red ice
    line(63.5, -14, 1.4)                                                                         # B06 highlight
    line(T('redacted', 70), -12, 0.6)                                                            # B07 redacted
    crack(76.8, -14, 2.0)                                                                        # B08 the cold did something cruel
    beats(85.4, 4, 1.1, -16)                                                                     # B11 awake inside the ice
    hit('boom', 90.0, -16); fx('steps', 91.0, -20, dur=4.0, fo=1.0)                              # B12 the Foundation came
    stamp(T('open', 102.5), 0)                                                                   # B14 INVESTIGATION OPEN
    # chapter 2
    fx('drop', 108.6, -14, dur=1.0)                                                              # C01 the flask
    line(T('detail', 117), -16, 1.4)                                                             # C02 one detail
    for k in range(3): fx('hit_whoosh', 121.6 + k * 0.6, -10)                                    # C03 three forms
    fx('drop', 129.0, -12, dur=1.0)                                                              # C04 the stain
    for t0 in (144.4, 149.8, 154.4): fx('whoosh', t0, -18)                                       # C06-C08 the bands
    hit('igniter', 160.7, -8, dur=1.5)                                                           # C09 the lighter
    t0 = T('freezes', 162.8); hit('ice_crack', t0, -2, dur=1.5); hit('boom', t0, -8)             # heat freezes it
    hit('drop', 166.4, -8, dur=1.0); crack(169.0, -10, 2.4, 'ice_crack2')                        # C10 the tea turns, then frosts
    for w, a in (('ice', 177), ('steam', 177.8), ('tea', 178.8), ('fruit', 180), ('seawater', 181.5), ('blood', 182.3)): slam_(T(w, a), -8)   # C12
    line(T('one', 185), -14, 0.5); stamp(T('expunged', 186.5), 0)                                # C13 EXPUNGED
    fx('whoosh', 200.0, -20)                                                                     # C15 the universes touch
    # chapter 3
    hit('drop', T_LAND, -6, dur=1.0)                                                             # D03 the drop lands
    beats(226.0, 4, 1.0, -16)                                                                    # D04 a slight warming
    slam_(T('a', 231.8), -6)                                                                     # D05 A SLIGHT WARMING.
    crack(T('freezes', 243.5) - 0.2, -6, 2.0)                                                    # D06 above zero it freezes
    crack(247.0, -12, 3.0, 'ice_crack2')                                                         # D07 frost on the skin
    crack(252.0, -6, 2.5); slam_(T('redacted', 256.5), -8)                                       # D08 crystals; REDACTED
    crack(261.0, -12, 3.0); crack(265.0, -8, 3.0, 'ice_crack2'); beats(260.0, 10, 0.55, -14)     # D09 the chain reaction
    beats(276.0, 3, 1.3, -18)                                                                    # D11 awake for hours
    line(T('expunged', 281.3), -12, 0.5)                                                         # D12 STAGE 4
    stamp(T('stopped', 288.5), 0)                                                                # D13 DISCONTINUED
    # chapter 4
    hit('boom', T('euclid', 296.5), -14); line(T('euclid', 296.5) + 0.3, -14)                     # E01
    line(301.0, -18, 1.2)                                                                        # E02 2 M
    fx('lights_off', T('breaks', 319), -14, dur=1.5, fo=0.5)                                     # E05 one unit dies
    for k in range(3): fx('beep', 323.5 + k * 1.2, -22, dur=0.15, fo=0.05)                       # E06 the sensors
    for k in range(4): fx('beep', 328.6 + k * 0.6, -18, dur=0.15, fo=0.05)                       # E07 the readout climbs
    fx('dark_wind', 331.2, -8, dur=5.0, fi=0.1, fo=1.5); fx('whoosh', 331.2, -8)                 # coolant floods the chamber
    fx('steps', 339.0, -20, dur=4.0, fo=1.0)                                                     # E08 the cooler wheeled away
    fx('whoosh', 377.5, -16); fx('dark_wind', 378.0, -12, dur=5.0, fi=1.0, fo=1.0); stamp(T('extinction', 380) + 0.3, 0)   # E12
    line(386.2, -14, 0.8)                                                                        # E13 KETER ringed
    fx('paper', 388.4, -12, dur=0.8); stamp(T('stays', 391.2) + 0.3, 0)                          # E14 EUCLID
    line(393.6, -16, 2.8)                                                                        # E15 the memo line
    fx('steps', 405.2, -16, dur=5.0, fo=1.0)                                                     # E17 the worker passes
    # chapter 5
    fx('paper', 414.5, -12, dur=0.8); stamp(T('not', 414.5) + 0.2, 0)                            # F01 NOT IN THE FILE
    hit('glove', T('split', 441.5), -4, dur=1.0); fx('ring', T('split', 441.5) + 0.1, -24, dur=2.0, fo=1.0)   # F06 the seam splits
    hit('drop', 444.7, -6, dur=0.8)                                                              # F07 one drop
    # chapter 6
    beats(449.0, 2, 0.8, -12)                                                                    # G01 her eye
    crack(451.5, -18, 1.5)                                                                       # G02 frost on his knuckles
    crack(465.0, -16, 1.5, 'ice_crack2')                                                         # G05 he shakes
    beats(467.2, 4, 0.8, -14)                                                                    # G06 she could not do it
    fx('lights_off', 471.6, -18, dur=1.5, fo=0.5)                                                # G07 the door goes dark
    fx('paper', 475.2, -16, dur=0.8)                                                             # G08 the coat over the poster
    hit('pour', 482.6, -10, dur=2.0)                                                             # G10 hot tea
    # chapter 7
    crack(498.6, -10, 1.5, 'ice_crack2')                                                         # H02 the tea stops steaming
    for k, (t0, _) in enumerate(REVEAL): crack(t0, -4 - k, 1.4, 'ice_crack' if k % 2 == 0 else 'ice_crack2')   # H03 the freeze, step by step
    beats(499.6, 6, 0.9, -12); fx('heartbeat', 505.4, -14, dur=0.45, fo=0.1)                     # his heart slows, then stops
    fx('ring', 510.6, -26, dur=2.5, fo=1.0)
    beats(526.9, 3, 0.9, -14); crack(529.2, -14, 2.5)                                            # H06 her hand feels warm
    # end
    crack(533.0, -16, 4.0, 'ice_crack2')                                                         # I01 frost under the door
    crack(550.0, -10, 3.0); crack(553.0, -8, 3.0, 'ice_crack2'); hit('boom', 555.6, -6)          # I05 the end of the world
    fx('hit_whoosh', RULE_T - 0.3, -4); hit('stamp', RULE_T, -2); hit('boom', RULE_T, -2)        # RULE 009
    crack(568.0, -26, 2.0)                                                                       # TAIL a faint crackle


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
    covered = set(ICEHAND + ICEFACE + TANK + DESIC + BREAK + VILLAGE + SHORE + SNOW + FILE + CLOCK + BENCH + GRAPH + WORDS + ARM + VEIN + LANE_C + LANE_W + GLOVE + EYE + MUG + HANDS + CORR + CARDS + ['BLK', 'RULE', 'TAIL'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
