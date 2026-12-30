"""SCP-016 THE SENTIENT MICRO-ORGANISM (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp016_en_1920x1080.mp4 from the rendered picture (scp016_full_narration.mp4)
Every effect is a real recording from Pixabay (sfx/picks.json: reused and new), none made in code.
After "SCP-016" by DrClef, SCP Wiki, https://scpwiki.com/scp-016, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import *
HERE = os.path.dirname(os.path.abspath(__file__))                            # anim has its own HERE
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp016_full_narration.mp4'); OUT = os.path.join(HERE, 'scp016_en_1920x1080.mp4')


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
UNDER_ = ['A02', 'A03', 'E04', 'E05', 'H14']                                                    # under the water
TANK = ['A01', 'E03', 'E06', 'E07', 'E11', 'E13']                                             # the room that fills
DISH = ['A04', 'A05', 'D02', 'D03', 'I01', 'I02', 'I04']                                      # the frozen room
BODY = ['A06', 'D04', 'D05', 'D06', 'D08', 'G18', 'H11', 'F06', 'B03']                        # inside the body
SITE = ['A07', 'A08', 'A09', 'I03']
ROOM = ['A10', 'A11', 'B10', 'C06', 'C08', 'C09', 'D12', 'H12', 'H15', 'C03', 'C04', 'D01', 'D07']
FILE = ['A12', 'C01', 'C02', 'C05', 'C07', 'C10', 'C11', 'C12', 'D10', 'D11', 'E10', 'E12', 'E14', 'G01', 'G02', 'H06']
MINE = ['B01', 'B02']
CAMP = ['B04', 'B05', 'B06', 'B07', 'B08', 'B09', 'B11']
HALL = ['E01', 'E02', 'E08', 'E09', 'E15', 'F01', 'F02', 'H09']
SHAFT = ['F03', 'F04', 'F05', 'F07', 'F08', 'F09']
LOCK_ = ['G03', 'G04', 'G05', 'G06', 'G07', 'G08', 'G09', 'G10', 'G11', 'G12', 'G13', 'H13', 'D09']   # the sealed lab
AFTER = ['G14', 'G15', 'G16', 'G17', 'H05']                                                   # quiet now
WARD = ['H01', 'H02', 'H03', 'H04', 'H07']
HOME = ['H08', 'H10']
TABLE = ['H16', 'H17', 'H18', 'H19']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']


def beds():
    for a, b in shots(*UNDER_): bed('underwater', a, b, -15, fi=0.1, fo=0.2); bed('amb_drone', a, b, -26)
    for a, b in shots(*TANK): bed('amb_facility', a, b, -25); bed('gen_hum', a, b, -36)
    for a, b in shots(*DISH): bed('amb_facility', a, b, -24); bed('dark_wind', a, b, -29); bed('lamp_buzz', a, b, -38)
    for a, b in shots(*BODY): bed('amb_drone', a, b, -22); bed('heartbeat', a, b, -26, fi=0.2)
    for a, b in shots(*SITE): bed('amb_facility', a, b, -23); bed('amb_drone', a, b, -24)
    for a, b in shots(*ROOM): bed('amb_room', a, b, -21); bed('amb_drone', a, b, -29)
    for a, b in shots(*FILE): bed('amb_room', a, b, -19); bed('clock', a, b, -31)
    for a, b in shots(*MINE): bed('dark_wind', a, b, -22); bed('amb_drone', a, b, -28); bed('trickle', a, b, -40)
    for a, b in shots(*CAMP): bed('wind', a, b, -23); bed('crickets', a, b, -37); bed('amb_drone', a, b, -29)
    for a, b in shots(*HALL): bed('amb_facility', a, b, -23); bed('lamp_buzz', a, b, -36)
    for a, b in shots(*SHAFT): bed('dark_wind', a, b, -20); bed('amb_drone', a, b, -26); bed('creak_metal', a, b, -36)
    for a, b in shots(*LOCK_): bed('amb_facility', a, b, -22); bed('gen_hum', a, b, -34)
    for a, b in shots(*AFTER): bed('amb_room', a, b, -22); bed('gen_hum', a, b, -36)
    for a, b in shots(*WARD): bed('amb_room', a, b, -19); bed('birds', a, b, -36)
    for a, b in shots(*HOME): bed('birds', a, b, -20); bed('wind', a, b, -34)
    for a, b in shots(*TABLE): bed('amb_room', a, b, -20); bed('clock', a, b, -28); bed('birds', a, b, -40)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -20)
    r = lambda x, y: (shot_range(x)[0], shot_range(y)[1])                          # long threads of music under the scenes
    a, b = r('A04', 'A09'); song('strings_dark', a, b, -29, 1.0, 1.0)
    a, b = r('D02', 'D05'); song('strings_dark', STP + 1.0, b, -28, 1.5, 1.0)
    a, b = r('E12', 'E13'); song('strings_dark', a + 2, SHOT_, -27, 3.0, 0.05)
    a, b = r('F06', 'F08'); song('strings_dark', a, b, -27, 1.0, 0.8)
    a, b = r('G09', 'G12'); song('strings_dark', a, FL[0], -25, 1.0, 0.1)
    a, b = r('H10', 'H12'); song('strings_dark', a + 2.5, b, -27, 2.5, 1.5)
    a, b = r('H18', 'H19'); song('strings_dark', S_('c7n1') + 1.0, b, -25, 1.5, 0.3)
    a, b = r('I01', 'I03'); song('strings_dark', a, b, -30, 2.0, 0.5)
    a, b = shot_range('G05'); bed('heartbeat', a, r('G06', 'G07')[1], -31, 1.0, 0.5)
    a, b = r('G15', 'G17'); bed('heartbeat', a, b, -28, 1.0, 0.2)
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.3, b, -20, fi=1.0, fo=0.5)
    a, b = shot_range('TAIL'); bed('amb_room', a, b, -22, fi=0.5, fo=3.0); bed('amb_drone', a, b, -27, fi=1.0, fo=4.0); bed('heartbeat', a + 2, b, -34, fi=2.0, fo=4.0)


SILENCE = [(0.0, 0.05), (shot_range('BLK')[0], RULE_T - 0.35)]
QUIET = [(STP, STP + 1.6), (LST, LST + 1.2), (SHOT_ + 0.9, shot_range('E13')[1]), (shot_range('H19')[0], E_('c7n1') + 0.8)]    # it stops, and listens


# ---------------------------------------------------------------- the effects, on the picture's beats (EVENTS from art/anim.py)
def lowpass(x, k): return uniform_filter1d(x, k)
def muffled(name, t, g, k, dur=None, skip=0.0, fo=0.3): x = load(name)[int(skip * SR):]; x = x[:int(dur * SR)] if dur else x; put(FX, lowpass(fade(x, 0.01, fo), k), t, g)
def stamp(t0, g=0.0): hit('stamp', t0 + 0.12, g); hit('boom', t0 + 0.17, g - 4)
def pen(t, d, g=-16): hit('quill', t + 0.08, g + 3, dur=d, fo=0.25)
def line(t, g=-14, d=1.0): hit('marker', t + 0.12, g + 4, dur=d + 0.1, fo=0.2)
def slam(t, g=-8): hit('door_slam', t + 0.02, g); hit('boom', t + 0.04, g - 7)
def gun(t, g=-3): hit('gunshot', t + 0.02, g); hit('boom', t + 0.04, g - 8)
def crack(t, g=-10): hit('ice_crack', t + 0.02, g + 6, dur=0.7); hit('squish', t + 0.06, g, dur=0.8)


def effects():
    ev = lambda k: [x for n, x in EVENTS if n == k]; at = lambda n: shot_range(n)[0]
    # ---- cold open: a flooded room
    bed('fill', 0.0, UNDER + 0.3, -13, fi=0.02, fo=0.3, bus=FX); fx('gasp', 0.75, -8); fx('gasp', UNDER - 0.45, -6); hit('splash', UNDER + 0.05, -5); fx('bubble', UNDER + 0.3, -12, dur=2.4, fo=0.8, skip=0.4)
    hit('eye_wet', SLIT + 0.05, -8, dur=1.2); hit('boom', SLIT + 0.05, -10); fx('bubble', at('A03'), -13, dur=2.1, skip=5.6)
    hit('blast_door', at('A04') + 0.2, -20, dur=2.4, fo=1.0); fx('flesh', at('A05') + 0.2, -22, dur=1.6, fo=0.4)
    for t in ev('crack'): crack(t, -9)
    for i, t in enumerate(GT): slam(t, -10 + i * 0.6)
    fx('alarm', at('A08'), -20, dur=3.2, fo=0.8); fx('alarm', at('A09') + 0.6, -20, dur=3.2, fo=0.8); hit('boom', at('A08') + 0.1, -8); fx('panic', at('A09') - 0.1, -22, dur=2.7, fi=0.2, fo=0.4, skip=4.0)
    fx('hit_whoosh', TT - 0.35, -8)
    for t in ev('stamp'): stamp(t, -7 if abs(t - CLN) < .1 else -1 if t > 300 or t < 40 else -5)
    for n in CARDS: fx('boom', at(n) + 0.3, -10)
    # ---- 1 the mine
    for t in PK: hit('pickaxe', t, -6); hit('rock_crack', t + 0.05, -20, dur=0.9)
    hit('squish', HURT, -12, dur=0.6); fx('gasp', HURT + 0.08, -8); fx('drop', HURT + 1.0, -18, dur=1.2)
    fx('flesh', at('B03') + 0.5, -20, dur=2.6, fo=0.6); fx('whisper', at('B03') + 0.6, -24, dur=2.5, fo=0.8)
    CM = ['cough_m', 'cough_f', 'cough_m3', 'cough_m2', 'cough_many']
    for i, t in enumerate(CG1): muffled(CM[i], t - (2.2 if CM[i] == 'cough_m2' else 0.2), -6 + i * 0.4, 14, dur=4.0 if CM[i] == 'cough_m2' else 1.6 if i < 4 else 3.0)
    muffled('cough_many', CG1[-1] - 0.4, -10, 18, dur=2.0, skip=4.0)
    fx('truck', at('B05') - 0.2, -18, dur=2.6, fi=0.4, fo=0.8, skip=8.0); fx('steps', at('B05') + 1.8, -24, dur=2.6, fo=0.6)
    for n, t in zip(('cough_m', 'cough_f', 'cough_m3'), CG2): hit(n, t + 0.05, -8, dur=0.9)
    fx('truck', at('B07') - 0.5, -11, dur=2.6, fi=0.3, fo=0.9, skip=9.0); hit('boom', at('B07') + 0.1, -10); hit('door_slam', at('B07') + 1.0, -18); fx('steps2', at('B07') + 1.3, -20, dur=3.0, fo=0.6)
    for t in OFF: hit('switch_off', t, -9); hit('boom', t + 0.04, -20)
    hit('explosion', BOOM + 0.05, -1, dur=3.2, fo=1.4); hit('boom', BOOM, -4); hit('rock_crack', BOOM + 0.5, -14, dur=2.4, fo=1.2)
    # ---- 2 just a cold
    for t in PG: hit('page', t + 0.03, -7)
    bed('heartbeat', at('C03') + 0.6, shot_range('C03')[1], -20, 1.0, 0.1, bus=FX); fx('murmur', at('C03') + 0.8, -26, dur=3.4, fi=1.0, fo=0.1); bed('heartbeat', at('C04'), shot_range('C04')[1], -28, 0.4, 0.3)
    fx('paper', at('C05') - 0.05, -14, dur=0.8)
    muffled('sneeze', at('C06') + 1.1, -14, 5); hit('cough_m', CG3[0] + 0.05, -5)
    fx('flesh', at('C07') + 0.8, -26, dur=1.8, fo=0.6)
    hit('cough_m3', CG4[0] + 0.05, -4, dur=0.8); fx('gasp', CG4[0] + 1.1, -12)
    fx('lever', at('C09') + 0.35, -18, dur=1.0); bed('clock', at('C09') + 1.4, shot_range('C09')[1], -16, 0.1, 0.1, bus=FX)
    bed('heartbeat', at('C10'), THROW, -19, 1.0, 0.05, bus=FX); hit('splash', THROW + 0.05, -8, dur=1.4, fo=0.7); hit('eye_wet', THROW + 0.02, -9, dur=1.2); hit('boom', THROW + 0.03, -7)
    bed('heartbeat', LIV + 2.0, shot_range('C12')[1], -23, 1.0, 1.5)
    # ---- 3 when you are afraid
    fx('door_creak', OPN - 0.1, -8, dur=1.9, fo=0.5); fx('flesh', at('D02'), -21, dur=STP - at('D02'), fo=0.02); hit('boom', STP + 0.05, -12); fx('whisper', at('D03') + 0.2, -17, dur=2.5, fo=0.6)
    fx('crawl2', at('D04') + 0.1, -26, dur=2.2, fo=0.4) if os.path.exists(os.path.join(SFX, 'crawl2.mp3')) else fx('squish', at('D04') + 0.3, -18)
    hit('boom', NAR + 0.05, -9); fx('breath', at('D09'), -15, dur=3.6, fo=0.8); hit('boom', at('D09') + 0.05, -10)
    hit('boom', REM + 0.05, -4); hit('hit_whoosh', REM + 0.02, -12)
    fx('sizzle', DR, -26, dur=2.5, fo=0.8)
    for n, t in zip(('cough_f', 'cough_m', 'cough_many'), CG5): hit(n, t + 0.05, -8, dur=1.6)
    # ---- 4 five people
    for t in FV + TR: hit('door_slam' if t in TR else 'steps', t + 0.02, -12 if t in TR else -11, dur=0.5)
    slam(LOCK, -5); hit('lever', LOCK + 0.5, -14)
    bed('fill', at('E03'), shot_range('E03')[1], -15, 0.2, 0.2, bus=FX); fx('gasp', at('E03') + 1.9, -10); fx('bubble', at('E04') + 0.1, -13, dur=3.6, fo=0.4, skip=1.0)
    for i, t in enumerate(SON): hit('sonar', t + 0.02, -6 - i, dur=1.4, fo=0.8)
    fx('drain', DRN, -9, dur=1.8, fi=0.03, fo=0.3, skip=4.2); hit('switch_off', OUTL, -6); hit('boom', OUTL + 0.05, -12)
    bed('fill', tw('But', 220.5), at('E08'), -16, 0.4, 0.2, bus=FX)
    for t in PNC: hit('pipe_big', t, -7, dur=1.2, fo=0.6); hit('metal_hit', t, -13, dur=0.6); hit('boom', t, -9)
    fx('bubble', at('E09') + 0.1, -14, dur=1.8, fo=0.6, skip=8.0)
    pen(N1, 1.0); pen(N2, 1.3); pen(N3, 0.8, -14)
    fx('squish', tw('swelling', 253) - 0.8, -14, dur=1.2); fx('flesh', at('E12') + 2.5, -28, dur=4.0, fo=1.0); fx('gasp', tw('understood', 256) + 0.1, -12); hit('chains', tw('understood', 256) + 0.5, -20, dur=0.8)
    gun(SHOT_, 0); fx('hit_whoosh', tw('bomb', 266) - 0.2, -8)
    # ---- 5 the box
    fx('whisper', at('F01') + 1.6, -24, dur=4.0, fi=0.5, fo=1.0); hit('boom', tw('died', 288) + 0.05, -10)
    fx('chains', at('F03') + 0.1, -18, dur=2.4, fo=0.8); fx('creak_metal', at('F04'), -21, dur=5.0, fo=1.0); hit('boom', DEP + 0.1, -13)
    [hit('switch_off', t, -9, dur=0.3) for t in ev('tick')]; [hit('beep', t + 0.03, -13) for t in ev('tick')]
    hit('eye_wet', GRW + 0.05, -5, dur=1.6, fo=0.4); fx('flesh', GRW + 0.4, -15, dur=1.9, fo=0.4)
    fx('sizzle', SP0, -17, dur=4.0, fo=0.6, skip=0.8); hit('chains', SP1 + 0.2, -12, dur=1.4, fo=0.5); fx('wheel', SP1 + 0.3, -18, dur=1.6, fo=0.7)
    for i, t in enumerate(sorted(ev('beep'))): hit('beep', t + 0.03, -7 + i)
    hit('explosion', ZER + 0.03, 0, dur=3.0, fo=1.8); hit('boom', ZER, -2)
    # ---- 6 forty-eight hours
    for i in range(5): fx('keyboard', 338.5 + i * .5, -20, dur=0.5, fo=0.1) if os.path.exists(os.path.join(SFX, 'keyboard.mp3')) else pen(338.5 + i * .5, 0.5, -18)
    hit('glass', SMA + 0.05, -2); fx('gasp', SMA + 0.35, -10)
    slam(SL2[0], -3); bed('alarm', SL2[1], S_('c6p3') + 0.4, -11, 0.05, 1.2, bus=FX); muffled('alarm', S_('c6p3'), -20, 40, dur=3.0, fo=1.5)
    fx('panic', SL2[1] + 0.2, -21, dur=3.4, fi=0.3, fo=1.0, skip=5.0); hit('beep', CK + 0.05, -6); hit('boom', CK + 0.05, -8)
    fx('static', at('G08') - 0.05, -12, dur=0.6, fo=0.2); bed('static', at('G08') + 0.3, shot_range('G08')[1], -34, bus=FX); fx('static', E_('c6s1') + 0.02, -13, dur=0.4, fo=0.2)
    fx('panic', at('G09'), -23, dur=4.7, fi=0.4, fo=0.4, skip=12.0); hit('boom', at('G09') + 0.05, -14)
    muffled('scream', SCR_, -7, 8); crack(SCR_ + 0.15, -7); fx('breath', at('G10') + 0.2, -15, dur=2.6, fo=0.4)
    for t in SCT: hit('metal_hit', t, -9, dur=0.7); fx('creak_metal', t, -11, dur=0.7, fo=0.3); hit('door_slam', t, -13)
    fx('crawl', at('G12') + 0.4, -15, dur=3.6, fo=0.5) if os.path.exists(os.path.join(SFX, 'crawl.mp3')) else fx('squish', at('G12') + 0.5, -12)
    fx('wheel', at('G12') + 1.6, -19, dur=2.2, fo=0.6)
    for t in FL: gun(t, -5)
    hit('lights_off', at('G14') + 1.9, -14, dur=1.6, fo=0.8)
    muffled('cough_f2', MUF - 0.2, -2, 16); fx('paper', at('G16') + 0.05, -18, dur=0.7); hit('boom', LST + 0.05, -9); fx('flesh', at('G18') + 0.1, -21, dur=LST - at('G18') - 0.1, fo=0.02); fx('whisper', LST + 0.4, -14, dur=1.7, fo=0.4)
    # ---- 7 the healthy one
    fx('gasp', WK + 0.1, -20); fx('steps', at('H02') - 0.1, -20, dur=2.0, fo=0.6); hit('switch_off', at('H02') + 0.5, -14)
    for t in VB: hit('glass', t + 0.03, -14, dur=0.3, fo=0.25)
    hit('beep', CST + 0.03, -7); hit('lights_off', CST + 0.1, -12, dur=1.8, fo=0.9); bed('clock', at('H05'), CST, -12, 0.1, 0.02, bus=FX)
    for i in range(7): line(427.25 + i * 4 / 19, -15, 0.18)
    fx('kids', RUN - 0.1, -16, dur=1.9, fo=0.7); fx('run_concrete', RUN, -20, dur=1.0, fo=0.3); fx('door_creak', RUN - 0.4, -20, dur=0.9, fo=0.3)
    for i, t in enumerate((at('H09') + 2.4, at('H09') + 4.6, at('H09') + 6.6)): hit('boom', t, -20)
    hit('boom', at('H11') + 0.5, -10); fx('whisper', at('H11') + 1.0, -15, dur=2.2, fo=0.5)
    gun(ev('shot')[-1], -3); fx('drain', ev('drain')[-1] - 0.6, -10, dur=1.9, fi=0.05, fo=0.3, skip=4.0); hit('boom', tw('normal', 464) + 0.1, -11)
    hit('sneeze2', SNZ + 0.05, -4)
    # ---- the end
    hit('blast_door', at('I01') + 0.9, -13, dur=2.6, fo=1.0); hit('boom', L1 + 0.1, -13); hit('boom', L2 + 0.1, -13)
    for t in SG2: slam(t, -9)
    fx('whisper', at('I04') + 0.1, -15, dur=2.6, fo=0.8); hit('boom', at('I04') + 0.6, -10)
    fx('hit_whoosh', RULE_T - 0.3, -4)                                                              # RULE 016 (the stamp comes from EVENTS)
    muffled('sneeze2', E_('c9p1') + 5.8, -2, 10); muffled('cough_f2', E_('c9p1') + 9.5, -4, 14)          # somewhere, somebody has a cold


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
    covered = set(UNDER_ + TANK + DISH + BODY + SITE + ROOM + FILE + MINE + CAMP + HALL + SHAFT + LOCK_ + AFTER + WARD + HOME + TABLE + CARDS + ['BLK', 'RULE', 'TAIL'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
