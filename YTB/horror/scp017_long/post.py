"""SCP-017 SHADOW PERSON (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp017_en_1920x1080.mp4 from the rendered picture (scp017_full_narration.mp4)
Every effect is a real recording from Pixabay (sfx/picks.json: reused and new), none made in code.
After "SCP-017" by Sam Swicegood (CityToast), SCP Wiki, https://scpwiki.com/scp-017, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import *
HERE = os.path.dirname(os.path.abspath(__file__))                            # anim has its own HERE
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp017_full_narration.mp4'); OUT = os.path.join(HERE, 'scp017_en_1920x1080.mp4')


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


def song(name, a, b, g, fi=0.4, fo=0.6):
    """music that keeps playing across cuts: each piece starts where the song is at time a"""
    L = len(load(name)) / SR - 2.0
    bed(name, a, b, g, fi, fo, skip=a % L)


def shot_range(name):
    i = [k for k, (_, n) in enumerate(SHOTS) if n == name][0]
    return SHOTS[i][0], (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TEST_END)


def shots(*names):
    for n in names: yield shot_range(n)


# ---------------------------------------------------------------- the beds, set by set
WHITE_ = ['A01', 'A02', 'A03', 'A04', 'A05', 'A06', 'A07', 'A08', 'B08', 'B09', 'B10', 'B11', 'B12', 'E05', 'H15', 'I01', 'I02', 'I03']   # the room of lamps
LIGHT = ['D01', 'D02', 'D03', 'D04', 'D05', 'D06', 'D07', 'D08', 'D09', 'D10']                    # the same light, closer
CUBE = ['A09', 'E11', 'H17']                                                                    # the concrete cube, outside
CTRL = ['B01', 'B02', 'B03', 'B04', 'E09', 'H16']                                               # the control room
HALL = ['B05', 'B06', 'B07']
GENS = ['E08']
FILE = ['A10', 'C01', 'C02', 'C03', 'C04', 'C05', 'C06', 'C07', 'E10', 'E12', 'E13', 'F01', 'F02']
PLAN = ['E01', 'E02', 'E03', 'E04', 'E06', 'E07']
HUT_ = ['F05', 'F06']                                                                           # inside, the wind behind the wall
ICE = ['F03', 'F04', 'F07', 'F08', 'F09', 'F10', 'F11', 'F12', 'F13', 'F14', 'G01', 'G02', 'G03', 'G04', 'G05', 'G06', 'G07', 'G08', 'G09', 'G10', 'G11', 'G12', 'G13', 'G14', 'H13']
RING_ = ['G15', 'G16']                                                                          # the ice, with lamps on it
TENT_ = ['H01', 'H02', 'H03', 'H04', 'H05', 'H06', 'H07', 'H08', 'H09']
SPACE_ = ['H10', 'H11', 'H12', 'H14', 'H18']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']


def beds():
    for a, b in shots(*WHITE_): bed('lamp_buzz', a, b, -27, fi=0.05, fo=0.15); bed('gen_hum', a, b, -31, fi=0.05, fo=0.15); bed('amb_drone', a, b, -27, fi=0.05)
    for a, b in shots(*LIGHT): bed('lamp_buzz', a, b, -32); bed('amb_facility', a, b, -26); bed('amb_drone', a, b, -28)
    for a, b in shots(*CUBE): bed('dark_wind', a, b, -21); bed('amb_drone', a, b, -24)
    for a, b in shots(*CTRL): bed('amb_facility', a, b, -23); bed('gen_hum', a, b, -36)
    for a, b in shots(*HALL): bed('amb_facility', a, b, -23); bed('lamp_buzz', a, b, -36)
    for a, b in shots(*GENS): bed('gen_start', a, b, -19, fi=0.1, skip=8.0); bed('amb_facility', a, b, -26)
    for a, b in shots(*FILE): bed('amb_room', a, b, -19); bed('clock', a, b, -31)
    for a, b in shots(*PLAN): bed('amb_room', a, b, -20); bed('amb_drone', a, b, -29)
    for a, b in shots(*HUT_): bed('amb_room', a, b, -20); bed('polar', a, b, -33); bed('clock', a, b, -28)
    i0, i1 = shot_range('F03')[0], shot_range('G16')[1]                               # one wind over all of the ice, not a new one at each cut
    for a, b in ((i0, shot_range('F05')[0]), (shot_range('F07')[0], shot_range('F14')[1]), (shot_range('G01')[0], i1), shot_range('H13')): bed('polar', a, b, -19, 0.4, 0.4); bed('polar2', a, b, -27, 0.4, 0.4)
    for a, b in shots(*RING_): bed('lamp_buzz', a, b, -30); bed('gen_start', a, b, -32, skip=30.0)
    a, b = shot_range('H01')[0], shot_range('H09')[1]; bed('tent', a, b, -25, 0.5, 0.2); bed('amb_room', a, b, -22, 0.5, 0.2); bed('polar', a, b, -35, 0.5, 0.2)
    for a, b in shots(*SPACE_): bed('space2', a, b, -18, 0.3, 0.3); bed('amb_drone', a, b, -26, 0.3, 0.3)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -20)
    r = lambda x, y: (shot_range(x)[0], shot_range(y)[1])                              # long threads of music under the scenes
    a, b = r('A05', 'A09'); song('strings_dark', a, b, -28, 1.0, 1.0)
    a, b = r('B09', 'B11'); song('strings_dark', a, b, -29, 1.5, 1.0)
    a, b = r('C03', 'C07'); song('strings_dark', a, b, -30, 2.0, 1.0)
    a, b = r('D01', 'D02'); song('strings_dark', a + 1, LP2, -28, 2.0, 0.05)
    a, b = r('D05', 'D06'); song('strings_dark', a, SHK, -26, 0.8, 0.6)
    a, b = r('E11', 'E13'); song('strings_dark', a, PCT, -28, 2.0, 0.05)
    a, b = r('F07', 'F10'); song('strings_dark', a, LP3, -26, 1.0, 0.05)
    a, b = r('F13', 'F14'); song('strings_dark', a + 2, b, -30, 2.0, 1.0)
    a, b = r('G02', 'G04'); song('strings_dark', a + 1, LP4, -26, 3.0, 0.05)
    a, b = r('G07', 'G12'); song('strings_dark', a, LP5, -26, 2.0, 0.05)
    a, b = r('H05', 'H09'); song('strings_dark', a, b, -29, 2.0, 0.4)
    a, b = r('H12', 'H14'); song('strings_dark', a, b, -25, 1.5, 1.2)
    a, b = r('H16', 'H18'); song('strings_dark', a + 1, b, -28, 2.0, 1.5)
    bed('heartbeat', STEP - 1.2, LEAP, -21, 0.4, 0.03); bed('heartbeat', TCH - 1.5, TAK, -23, 0.5, 0.05)
    bed('heartbeat', LP2 - 3.0, LP2, -23, 0.8, 0.03); bed('heartbeat', TIP - 3.0, LP3, -21, 0.8, 0.03); bed('heartbeat', TCM - 4.5, LP4, -21, 1.0, 0.03)
    a, b = shot_range('G11'); bed('heartbeat', a - 3.0, LP5, -24, 1.0, 0.03); a, b = shot_range('H13'); bed('heartbeat', a, FOL, -22, 1.0, 0.05)
    a, b = shot_range('H15'); bed('heartbeat', a, b, -27, 1.0, 0.5)
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.3, b, -20, fi=1.0, fo=0.5)
    a, b = shot_range('TAIL'); bed('amb_room', a, b, -22, fi=0.5, fo=3.0); bed('amb_drone', a, b, -27, fi=1.0, fo=4.0); bed('polar', a + 1, b, -36, fi=3.0, fo=4.0)


SILENCE = [(shot_range('BLK')[0], RULE_T - 0.35)]
QUIET = [(LEAP + .5, LEAP + 1.7), (LP2 + .5, LP2 + 1.5), (TIP, LP3), (LP3 + .5, LP3 + 2.0), (STP, STP + 1.6), (TCM, LP4), (LP4 + .5, LP4 + 1.8), (LP5 + 1.6, LP5 + 2.3), (PCT + .3, shot_range('E13')[1]),
         (HSH + .2, HSH + 2.6), (shot_range('H15')[0] + 1.0, shot_range('H15')[1])]    # after it has taken something, the world stops


# ---------------------------------------------------------------- the effects, on the picture's beats (EVENTS from art/anim.py)
def lowpass(x, k): return uniform_filter1d(x, k)
def muffled(name, t, g, k, dur=None, skip=0.0, fo=0.3): x = load(name)[int(skip * SR):]; x = x[:int(dur * SR)] if dur else x; put(FX, lowpass(fade(x, 0.01, fo), k), t, g)
def stamp(t0, g=0.0): hit('stamp', t0 + 0.12, g); hit('boom', t0 + 0.17, g - 4)
def pen(t, d, g=-16): hit('quill', t + 0.08, g + 3, dur=d, fo=0.25)
def lamp(t, g=-8): hit('spot_on', t + 0.02, g, dur=0.9, fo=0.5); hit('switch_off', t + 0.02, g - 4, dur=0.3)
def leap(t, g=0.0):                                                                 # its own sound: one snap of heavy cloth, and a hole after it
    hit('cape', t + 0.10, g - 3, dur=0.7, fo=0.25); hit('cloth_fold', t + 0.04, g - 3); hit('cloth_fold', t + 0.27, g - 5); hit('boom', t + 0.12, g - 4)
def fold(t, g=-8, d=0.6): hit('cloth_fold', t + 0.05, g); hit('cape2', t + 0.12, g - 6, dur=d)
def powercut(t, g=-4): hit('breaker', t + 0.02, g); fx('lights_off', t, g - 2, dur=1.7, fo=0.7)


def effects():
    ev = lambda k: [x for n, x in EVENTS if n == k]; at = lambda n: shot_range(n)[0]
    # ---- cold open: one step to the left
    lamp(0.05, -11); fx('glove', 0.7, -17, dur=0.9); fx('creak_metal', 1.6, -24, dur=1.8, fo=0.5)
    hit('steps', STEP + 0.05, -5, dur=0.4); fx('cloth_pass', STEP + 0.3, -16, dur=1.6, fo=0.3, skip=5.9)
    leap(LEAP, 2); hit('clatter', ev('clatter')[0] + 0.1, -9, dur=1.6, fo=0.6); hit('metal_hit', ev('clatter')[0] + 0.03, -15, dur=0.6)
    fx('whisper', at('A05') + 0.3, -21, dur=3.0, fo=0.8); hit('boom', TCH + 0.05, -14); leap(TAK, -7)
    for t in ev('flicker')[:2]: hit('zap', t + 0.03, -17, dur=0.5, fo=0.3); hit('spot_on2', t + 0.3, -15, dur=0.8, fo=0.5)
    fx('hit_whoosh', TT - 0.35, -8)
    for t in ev('stamp'): stamp(t, -7 if abs(t - OUR) < .1 else -1 if t > 300 or t < 40 else -4)
    for n in CARDS: fx('boom', at(n) + 0.3, -10)
    # ---- 1 one lamp
    hit('beep', RED1 + 0.04, -5); hit('beep', RED1 + 0.5, -8); hit('beep', RED1 + 0.96, -10); fx('chair', RED1 + 0.1, -14, dur=1.2, skip=1.2)
    hit('zap', BRN + 0.03, -11, dur=0.6); hit('glass', BRN + 0.08, -16, dur=0.5); hit('switch_off', BRN + 0.02, -9)
    hit('lever', at('B03') + 0.5, -16, dur=0.6); hit('switch_off', at('B03') + 1.7, -12)
    fx('phone', CAL - 0.1, -10, dur=2.0, fo=0.25)
    for t in GLT: fx('cape2', t - 0.1, -17, dur=0.7); fx('glove', t + 0.2, -17, dur=0.9)
    fx('steps', at('B07') + 0.1, -18, dur=1.9, fo=0.4)
    hit('hit_whoosh', WRN + 0.05, -10); fx('alarm', WRN, -21, dur=1.0, fo=0.4); hit('boom', tw('still', 63.2) + 0.1, -8)
    hit('blast_door', DOP + 0.1, -5, dur=3.4, fo=1.0); bed('lamp_buzz', DOP + 0.2, at('B10'), -15, 0.5, 0.3, bus=FX)
    fx('steps2', at('B10') + 0.1, -17, dur=8.5, fo=1.0); fx('breath', at('B11') + 1.0, -22, dur=4.0, fo=0.8)
    lamp(CLK, -11); fx('cloth_pass', CLK + 0.6, -17, dur=1.0, skip=6.0, fo=0.4)
    # ---- 2 the child
    fx('quill', at('C01') + 0.3, -15, dur=1.8, fo=0.4)
    for t in ev('fill'): fx('cape2', t - 0.15, -13, dur=0.9, fo=0.4)
    fx('whisper', at('C03') + 0.4, -18, dur=3.0, fo=0.8); hit('boom', tw('mouth', 98.4) + 0.05, -12); hit('glass', at('C04') + 0.8, -24, dur=0.3); fx('cloth_line', at('C04') + 0.5, -25, dur=4.0, fi=0.6, fo=0.8)
    hit('boom', at('C05') + 2.6, -13); fx('breath', at('C05') + 2.6, -20, dur=2.4, fo=0.6)
    for i, t in enumerate(ev('paper')): hit('page', t + 0.05, -7); hit('cloth_fold', t + 0.1, -17)
    fx('typewriter', ev('type')[0] - 0.05, -11, dur=4.2, fo=0.15, skip=1.1); hit('boom', tw('ruled', 122.3) + 0.1, -12)
    # ---- 3 what it does
    fx('creak_metal', at('D02') + 0.1, -21, dur=2.4, fo=0.4); hit('boom', SHF + 0.05, -14); leap(LP2, 0)
    for t in ev('mark'): hit('marker', t + 0.12, -9, dur=1.0, fo=0.2)
    f_ = ev('fold')
    for t in f_[:4]: fold(t, -5, 0.8)
    fx('cloth_big', at('D05') + 0.2, -19, dur=BIG - at('D05'), fi=0.3, fo=1.0); fx('creak_metal', CLS + 0.4, -20, dur=1.8, fo=0.5); hit('boom', BIG + 0.1, -7)
    for i, t in enumerate(f_[4:8]): hit('cloth_fold', t + 0.05, -6 - i * 2)
    hit('boom', at('D08') + 0.8, -14); [hit('stamp', at('D09') + 0.9 + i * 0.7, -15) for i in range(4)]; hit('boom', QM + 0.1, -8); hit('hit_whoosh', at('D10') + 0.25, -10)
    # ---- 4 the box of light
    pen(at('E01') + 0.2, 2.6, -14); pen(at('E03') + 0.3, 1.6, -15); pen(WD, 1.2, -16); fx('creak_metal', WI, -18, dur=1.4, fo=0.5)
    for i, x in enumerate(LTS): hit('spot_on', x + 0.02, -9 - (i % 3), dur=0.8, fo=0.4)
    bed('lamp_buzz', PNT, at('E05') + 2.5, -17, 0.3, 1.5, bus=FX); hit('boom', PNT + 0.05, -11)
    for t in HL: lamp(t, -7)
    fx('cloth_pass', tw('disappears', 212.3), -15, dur=1.0, skip=6.0, fo=0.5)
    hit('breaker', GEN + 0.02, -9); bed('gen_start', GEN, at('E09') + 1.6, -11, 0.15, 1.2, bus=FX, skip=0.5); hit('beep', at('E09') + 2.2, -14)
    hit('door_slam', at('E11') + 0.2, -20); powercut(PCT + 0.22, -7); hit('boom', PCT + 0.3, -11)
    # ---- 5 the long shadow
    hit('page', at('F01') + 0.1, -9); fx('hit_whoosh', at('F03') - 0.3, -12); fx('whoosh', at('F04') + 3.0, -22, dur=2.0, fo=0.8)
    hit('glass', at('F05') + 1.2, -24, dur=0.25); hit('boom', at('F07') + 0.4, -11)
    hit('door_slam', at('F08') + 0.1, -16); fx('cloth_pass', at('F08'), -16, dur=1.0, skip=5.9, fo=0.4)
    fx('snow_steps', at('F08') + 0.4, -8, dur=LP3 - at('F08') - 0.4, fi=0.3, fo=0.04, skip=4.0); fx('breath', at('F09'), -18, dur=2.6, fo=0.4)
    fx('whoosh', TIP - 0.8, -16, dur=0.9, fo=0.1); hit('boom', TIP + 0.03, -8); leap(LP3, 2)
    fx('snow_steps', at('F11') + 0.2, -21, dur=3.4, fo=0.5, skip=3.5); hit('boom', STP + 0.1, -11); fx('gasp', at('F13') + 0.3, -20)
    fx('creak_metal', at('F14') + 1.2, -21, dur=2.8, fo=0.8); hit('boom', at('F14') + 4.4, -13)
    # ---- 6 the clock hand
    for i, t in enumerate(ev('tick')): hit('clock', t + 0.03, (-9 + i * 0.7) if t < 330 else -6, dur=0.6, fo=0.3)
    fx('creak_metal', at('G03'), -15, dur=2.8, fo=0.1); hit('boom', TCM + 0.03, -7); leap(LP4, 3); hit('metal_hit', LP4 + 0.25, -9, dur=0.8, fo=0.5)
    for i in range(4): hit('ice_crack', at('G05') + 0.5 + i * 0.45, -14, dur=0.4)
    hit('boom', at('G06') + 1.5, -11); hit('boom', LNG + 0.1, -10); fx('creak_metal', at('G10') + 0.2, -16, dur=2.6, fo=0.4); hit('boom', at('G10') + 1.6, -9)
    fx('static', at('G11') + 0.02, -17, dur=0.5, fo=0.2); bed('static', at('G11') + 0.3, LP5 - 0.35, -34, 0.1, 0.05, bus=FX); fx('static', LP5 - 0.45, -18, dur=0.35, fo=0.05)
    leap(LP5, 4); fx('cloth_big', LP5, -8, dur=1.7, fi=0.03, fo=0.4); hit('cape', LP5 + 0.5, -2, dur=0.9)
    for t in f_[8:11]: fold(t, -3, 0.9)
    bed('heli_hover', 358.6, at('G15') + 0.6, -20, 1.8, 2.5, bus=FX); fx('heli', 357.9, -9, dur=4.6, fi=0.6, fo=0.8)
    fx('snow_steps', at('G14') + 0.3, -20, dur=4.0, fo=0.6, skip=3.0)
    for i, t in enumerate(SET_): lamp(t, -8); fx('ice_crack', t - 0.2, -20, dur=0.4)
    # ---- 7 the biggest shadow
    for t in ev('pen'): pen(t, 0.8, -11)
    fx('inhale', at('H03') + 0.1, -26, dur=1.0) ; hit('boom', at('H05') + 0.1, -13)
    fx('cloth_pass', HSH - 0.4, -13, dur=1.1, skip=5.9, fo=0.4); hit('boom', HSH + 0.05, -9)
    hit('boom', at('H09') + 2.3, -14); fx('hit_whoosh', at('H10') - 0.3, -8)
    for t, g in ((WAY, -5), (CON, -2)): hit('boom', t + 0.05, g); hit('hit_whoosh', t + 0.03, g - 9)
    fx('choir', CON + 0.4, -22, dur=3.8, fi=0.8, fo=1.2)
    fx('ice_crack', at('H13') + 1.0, -21, dur=2.0, fo=0.6); fx('dark_wind', at('H13'), -14, dur=5.9, fi=2.0, fo=0.4)
    leap(FOL, -3); fx('cloth_big', FOL + 0.1, -14, dur=2.6, fi=0.05, fo=0.9); fx('cape2', FOL + 1.6, -5, dur=1.2, fo=0.5)
    hit('beep', RD2 + 0.04, -5); hit('beep', RD2 + 0.5, -8); hit('beep', RD2 + 0.96, -10); fx('phone', RD2 + 1.6, -13, dur=1.9, fo=0.25)
    hit('boom', at('H17') + 0.2, -11); hit('boom', at('H18') + 0.4, -8)
    # ---- the end
    hit('blast_door', at('I01') + 0.2, -19, dur=2.6, fo=1.0); fx('spot_on', tw('every', 469.5), -15, dur=1.2, fo=0.6)
    hit('zap', FL3 + 0.03, -13, dur=0.5, fo=0.3); hit('spot_on2', FL3 + 0.5, -13, dur=1.0, fo=0.6); powercut(ev('powercut')[-1], 0)
    fx('hit_whoosh', RULE_T - 0.3, -4)                                                  # RULE 017 (the stamp comes from EVENTS)
    fx('lamp_buzz', ev('buzz_far')[0], -26, dur=ev('click_far')[0] - ev('buzz_far')[0], fi=0.8, fo=0.02); hit('switch_off', ev('click_far')[0] + 0.03, -15)   # far away, a lamp goes out


def voice():
    x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', os.path.join(HERE, 'voice', 'preview_en.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32).astype(np.float64)
    V[:min(N, len(x))] = x[:N]


def mix():
    voice(); beds(); effects()
    for a, b in SILENCE:                                              # near silence on the cut to black
        i, j = int(a * SR), int(b * SR); A[i:j] *= db(-24); FX[i:j] *= db(-24)
    for a, b in QUIET:
        i, j = int(a * SR), int(b * SR); A[i:j] *= db(-10)
    env = uniform_filter1d(maximum_filter1d(np.abs(V), int(0.05 * SR)), int(0.3 * SR))    # duck the beds under the voice
    duck = 1 - 0.55 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
    m = V * db(0) + A * duck + FX * (1 - 0.3 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1))
    m = m / max(np.abs(m).max(), 1e-9) * 0.7
    raw = os.path.join(HERE, 'mix_raw.wav')
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', raw], input=m.astype(np.float64).tobytes(), check=True)
    subprocess.run([FF, '-y', '-v', 'error', '-i', raw, '-af', 'loudnorm=I=-18:TP=-3.5:LRA=11', '-ar', str(SR), MIX], check=True)
    os.remove(raw); print('mix', MIX)


if __name__ == '__main__':
    covered = set(WHITE_ + LIGHT + CUBE + CTRL + HALL + GENS + FILE + PLAN + HUT_ + ICE + RING_ + TENT_ + SPACE_ + CARDS + ['BLK', 'RULE', 'TAIL'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
