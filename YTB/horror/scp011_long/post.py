"""SCP-011 THE STONE SOLDIER (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp011_en_1920x1080.mp4 from the rendered picture (scp011_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa"; the soldier: Artlist "Mild". Every effect is a real recording from Pixabay
(sfx/picks.json: 29 reused from earlier episodes, 3 new), none made in code.
After "SCP-011" by Proxtown, SCP Wiki, https://scpwiki.com/scp-011, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, TEST_END, RULE_T, T, W_, ease, ramp, T_SHOT0, T_BANG
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp011_full_narration.mp4'); OUT = os.path.join(HERE, 'scp011_en_1920x1080.mp4')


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
GREEN = ['A01', 'A06', 'A07', 'B03', 'B04', 'B05', 'B08', 'B15', 'B16', 'C08', 'C09', 'C11', 'E02', 'E04', 'E09', 'I01', 'I03', 'H08']
GREEN_NIGHT = ['A03', 'A04', 'A08', 'B09', 'B11', 'B12', 'D02', 'D03', 'D04', 'D05', 'D06', 'D09', 'D10', 'E07', 'E11', 'E16', 'I02']
FACE = ['A02', 'A05', 'B06', 'B13', 'C10', 'D11', 'E05', 'E06', 'F07', 'G04', 'H09']
TOWN = ['B02']
FILE = ['B01', 'B07', 'B14', 'D01', 'D07', 'D08', 'E01', 'E03', 'E08', 'E10', 'E12', 'E13', 'E14', 'E15', 'F01', 'G08']
MUSEUM = ['B10', 'C01', 'C02', 'C03', 'C04', 'C05', 'C06', 'C07', 'F08']
HOUSE = ['F02', 'F10', 'G09', 'H01', 'H02', 'H03', 'H04', 'H05', 'H06', 'H07', 'H10', 'H11', 'I04']
INDOOR = ['F03', 'G02']
ROOM = ['F04', 'F05', 'F06', 'F09', 'G06', 'G07']
KITCHEN = ['F11', 'G01', 'G03', 'G05']
MORNING = ['H12', 'H13']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']


def beds():
    for a, b in shots(*GREEN): bed('wind', a, b, -20); bed('birds', a, b, -32)
    for a, b in shots(*GREEN_NIGHT): bed('crickets', a, b, -22); bed('wind', a, b, -27)
    for a, b in shots(*FACE): bed('amb_drone', a, b, -20); bed('wind', a, b, -30)
    for a, b in shots(*TOWN): bed('birds', a, b, -18); bed('wind', a, b, -24)
    for a, b in shots(*FILE): bed('amb_room', a, b, -19); bed('clock', a, b, -30)
    for a, b in shots(*MUSEUM): bed('amb_drone', a, b, -18)
    for a, b in shots(*HOUSE): bed('wind', a, b, -19); bed('amb_drone', a, b, -30)
    for a, b in shots(*INDOOR): bed('amb_room', a, b, -20); bed('fire', a, b, -30)
    for a, b in shots(*ROOM): bed('fire', a, b, -19); bed('clock', a, b, -28)
    for a, b in shots(*KITCHEN): bed('amb_room', a, b, -18); bed('clock', a, b, -30)
    for a, b in shots(*MORNING): bed('wind', a, b, -24); bed('birds', a, b, -30)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -24)
    a, b = shot_range('H07'); bed('heartbeat', a, b, -18)
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.3, b, -20, fi=1.0, fo=0.5)
    a, b = shot_range('TAIL'); bed('amb_room', a, b, -22, fi=0.5, fo=3.0); bed('wind', a, b, -30, fi=0.5, fo=3.0)


SILENCE = [(0.0, 0.1), (T_BANG + 0.35, 400.1), (458.92, 459.3)]        # the black second after the shot; before the rule


# ---------------------------------------------------------------- the effects, on the picture's beats
def stamp(t0, g=0.0): hit('stamp', t0 + 0.2, g); hit('boom', t0 + 0.25, g - 4)
def line(t, g=-14, d=1.0): fx('marker', t, g, dur=d, fo=0.3)
def grind(t, g=-14, d=1.0): fx('grind', t, g, dur=d, fo=0.25, fi=0.05)
def shot(t, g=-2): hit('gunshot', t, g, dur=1.8, fo=0.6); hit('boom', t + 0.02, g - 12)
def wings(t, g=-14): fx('wings_many', t, g, dur=1.6, fo=0.4)
def tear(t, g=-14): fx('paper', t, g, dur=0.7, fo=0.2)


def effects():
    # cold open
    grind(1.0, -18, 0.6); grind(T_SHOT0 - 0.3, -12, 0.4); shot(T_SHOT0, 0); wings(T_SHOT0 + 0.05, -18)      # A01
    grind(5.3, -20, 1.0)                                                                                     # A02 the narrow eyes
    fx('snow_steps', 8.2, -30, dur=3.0, fo=1.0)                                                              # A03 the cleaners (grass)
    fx('pour', 13.0, -28, dur=2.0, fo=0.8)                                         # A04 the bucket
    grind(T('stopped', 19) - 0.2, -20, 0.8)                                                                  # A06
    grind(23.0, -12, 1.4)                                                                                    # A07 the musket turns
    fx('hit_whoosh', T('Stone', 30) - 0.1, -6); stamp(T('Stone', 30), 0)                                     # A08 the title
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)
    # chapter 1
    tear(36.3, -16)                                                                                          # B01
    fx('steps', T('walked', 41), -22, dur=3.0, fo=1.0)                                                       # B03 the resident walks past
    grind(55.2, -14, 1.0)                                                                                    # B06 his eyes move
    tear(57.95); t0 = T('first', 60) - 0.3; grind(t0 - 0.4, -14, 0.4); shot(t0, 0)                          # B07-B08 the first shot
    fx('door_creak', 64.2, -24, dur=1.5); fx('door_creak', 66.0, -26, dur=1.5)                               # B09 doors open around the green
    shot(T('real', 65) - 0.1, -2)                                                                            # B10 a real gun
    fx('steps', 68.0, -22, dur=2.0, fo=0.6)                                                                  # B11 out on the porches
    tear(76.09); land = T('found', 77) - 0.6; wings(land - 0.8, -16); grind(land + 0.8, -14, 0.8)           # B14-B15
    grind(81.6, -14, 0.3); shot(81.9, 0); shot(83.0, -2); wings(81.95, -18); wings(83.05, -18)              # B16
    # chapter 2
    grind(101.4, -10, 2.2)                                                                                   # C03 the arm lifts
    fx('knock', T('Granite', 118), -14, dur=0.4); fx('knock', T('powder', 120) - 0.3, -20, dur=0.3)         # C05 the ball, the powder
    shot(T('real', 124) - 0.1, 0)                                                                            # C06
    t0 = T('kill', 132) - 0.15; shot(t0 - 0.3, -6); hit('metal_hit', t0, -2)                                 # C07 through the weathervane
    wings(134.3, -14); wings(T('mess', 137) - 1.1, -16)                                                      # C08 pigeons land
    grind(T('distressed', 145) - 0.2, -12, 1.2)                                                              # C10
    grind(150.6, -8, 1.6)                                                                                    # C11 the musket turns to the street
    # chapter 3
    t0 = T('January', 157) - 0.1; stamp(t0, -2); line(T('Safe', 162), -14, 0.8)                             # D01
    fx('pour', 170.5, -26, dur=2.5, fo=0.8)                                                                  # D03 washing
    fx('snow_steps', 184.8, -30, dur=3.0, fo=1.0)                                                            # D06
    fx('quill', 191.5, -14, dur=2.5, fo=0.3)                                                                 # D07 the log
    line(197.4, -12, 0.4); line(198.4, -12, 0.4)                                                             # D08 two days crossed
    fx('phone', 199.5, -30, dur=2.0, fo=0.8)                                                                 # D09 the town is told
    grind(210.2, -16, 0.8)                                                                                   # D11
    # chapter 4
    line(T('waking', 220) - 0.3, -18, 0.8)                                                                   # E01 highlight
    for t0 in (224.6, 225.8, 227.2): grind(t0, -16, 0.6)                                                     # E02 looking around
    tear(229.2, -16); t0 = T('shot', 231) - 0.2; shot(t0, -2); wings(t0 + 0.05, -18)                        # E03-E04
    grind(240.2, -24, 0.5)                                                                                   # E06
    grind(246.0, -18, 1.0)                                                                                   # E07 he leans to listen
    line(T('blacked', 252.5) - 0.1, -12, 0.5)                                                                # E08 the name barred
    wings(255.0, -22)                                                                                        # E09 birds sit on him
    tear(258.21); td = T('did', 264) - 0.3; grind(td - 0.3, -8, 1.2); hit('boom', td, -16)                  # E10-E11 he steps down
    stamp(T('rules', 271) - 0.1, -2); stamp(T('custody', 273) - 0.2, -4)                                    # E12
    fx('quill', T('133', 287), -14, dur=0.8); line(T('133', 287) + 0.5, -14, 0.5)                           # E14
    # chapter 5
    fx('paper', 303.1, -12, dur=0.8); stamp(T('not', 304) - 0.1, 0)                                         # F01 NOT IN THE FILE
    fx('pour', 314.3, -22, dur=2.4, fo=0.8)                                                                  # F04 the tea
    fx('paper', T('He', 316.7) + 0.4, -22, dur=0.6)                                                          # F05 a page turns
    grind(343.2, -14, 0.8)                                                                                   # F11 his head turns
    # chapter 6
    ta = T('phone', 349) + 0.6; fx('phone', 348.3, -10, dur=ta - 348.3 + 0.15, fo=0.1); fx('tv_button', ta, -14, dur=0.3)   # G01
    grind(358.6, -12, 0.6)                                                                                   # G04 Who is he?
    grind(362.3, -16, 0.6)                                                                                   # G05 the fingers tighten
    fx('steps', T('He', 363.9), -22, dur=2.0, fo=0.6); grind(365.0, -18, 0.6)                                # G06 back to the chair
    fx('quill', 373.2, -14, dur=2.4, fo=0.3)                                                                 # G08 the log
    fx('door_creak', 378.4, -14, dur=1.2); wings(379.3, -12)                                                 # G09 the door, the bird
    # chapter 7
    fx('snow_steps', 384.9, -16, dur=10.5, fi=0.5, fo=1.5)                                                   # H01 up the path
    shot(T_BANG, 4); hit('glass', T_BANG + 0.02, -8, dur=1.2)                                               # H04 the shot through the window
    fx('door_creak', 400.95, -12, dur=1.5)                                                                   # H06 the door
    shot(409.8, -10); wings(409.85, -22)                                                                     # H08 a bird (memory)
    grind(412.9, -14, 0.8)                                                                                   # H09
    fx('pour', 422.8, -24, dur=2.5, fo=0.8)                                                                  # H12 scrubbing
    fx('car_idle', 426.8, -16, dur=4.2, fi=0.8, fo=1.0)                                                      # H13 the car
    # end
    wings(434.8, -14)                                                                                        # I01 the pigeon lands, safe
    grind(440.0, -20, 0.8)                                                                                   # I02
    shot(447.6, -6); wings(447.65, -20)                                                                      # I03
    fx('hit_whoosh', RULE_T - 0.3, -4); hit('stamp', RULE_T, -2); hit('boom', RULE_T, -2)                    # RULE 011
    grind(470.0, -28, 1.0)                                                                                   # TAIL one faint grind of stone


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
    covered = set(GREEN + GREEN_NIGHT + FACE + TOWN + FILE + MUSEUM + HOUSE + INDOOR + ROOM + KITCHEN + MORNING + CARDS + ['BLK', 'RULE', 'TAIL'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
