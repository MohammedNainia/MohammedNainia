"""SCP-010 COLLARS OF CONTROL (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp010_en_1920x1080.mp4 from the rendered picture (scp010_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa"; Ruth: Artlist "Grounded". Every effect is a real recording from Pixabay
(sfx/picks.json: 43 reused from earlier episodes), none made in code.
After "SCP-010" by Le Blue Dude, SCP Wiki, https://scpwiki.com/scp-010, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, TEST_END, RULE_T, T, W_, ease, ramp, T_LOCK, T_CLICK
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp010_full_narration.mp4'); OUT = os.path.join(HERE, 'scp010_en_1920x1080.mp4')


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
NECK = ['A01']
DARKROOM = ['A02', 'A03', 'A04', 'A05', 'F07', 'F08', 'G03', 'G09']
BASE_DARK = ['A06', 'A07', 'B05', 'B06', 'B07', 'B11', 'B12', 'B13']
REMOTE = ['A08', 'C06', 'C07', 'C08', 'C09', 'C11', 'D03', 'D06', 'D13', 'F10', 'G08', 'H01', 'H03', 'H05', 'H09', 'H11']
TOWN = ['B01', 'B08', 'B09']
FARM = ['B03', 'B04']
FILE = ['A09', 'B02', 'B10', 'E01', 'E16', 'E17', 'F01', 'I05']
COLLARS = ['C01', 'C02', 'C03', 'C04', 'C05', 'C10', 'C15']
STAMP = ['C12', 'C13', 'C14']
TEST = ['D01', 'D02', 'D04', 'D05', 'D14', 'E04']
GRAPH = ['D07', 'D08', 'D09', 'D10', 'D11', 'D12', 'E14', 'E18', 'I04']
LOCKERS = ['E02', 'E03', 'I02', 'I03']
LAB = ['E05', 'E06', 'E07', 'E08', 'E09', 'E10', 'E11', 'E12', 'E13', 'E15']
LOGO = ['E19', 'I06']
BASE_DAY = ['F02', 'F03', 'F04', 'F05', 'F06', 'F09']
BASE_NIGHT = ['G01', 'G02', 'G04', 'G05', 'G06', 'G07', 'H02', 'H04', 'H06', 'H07', 'H08']
MORNING = ['H12', 'H13', 'I01']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']


def beds():
    for a, b in shots(*NECK): bed('amb_drone', a, b, -18); bed('breath', a, b, -26)
    for a, b in shots(*DARKROOM): bed('amb_drone', a, b, -20); bed('amb_room', a, b, -26)
    for a, b in shots(*BASE_DARK): bed('amb_room', a, b, -18); bed('dark_wind', a, b, -28)
    for a, b in shots(*REMOTE): bed('crt_noise', a, b, -24); bed('amb_room', a, b, -24)
    for a, b in shots(*TOWN): bed('wind', a, b, -18); bed('crickets', a, b, -24)
    for a, b in shots(*FARM): bed('crickets', a, b, -20); bed('car_idle', a, b, -22)
    for a, b in shots(*FILE): bed('amb_room', a, b, -19); bed('amb_drone', a, b, -26)
    for a, b in shots(*COLLARS): bed('amb_drone', a, b, -18)
    for a, b in shots(*STAMP): bed('amb_facility', a, b, -20); bed('amb_drone', a, b, -26)
    for a, b in shots(*TEST): bed('amb_facility', a, b, -18); bed('lamp_buzz', a, b, -30)
    for a, b in shots(*GRAPH): bed('amb_drone', a, b, -20)
    for a, b in shots(*LOCKERS): bed('amb_facility', a, b, -17)
    for a, b in shots(*LAB): bed('amb_room', a, b, -19); bed('lamp_buzz', a, b, -30)
    for a, b in shots(*LOGO): bed('amb_drone', a, b, -18)
    for a, b in shots(*BASE_DAY): bed('amb_room', a, b, -18); bed('lamp_buzz', a, b, -26)
    for a, b in shots(*BASE_NIGHT): bed('amb_room', a, b, -20); bed('lamp_buzz', a, b, -24); bed('amb_drone', a, b, -26)
    for a, b in shots(*MORNING): bed('amb_room', a, b, -20); bed('dark_wind', a, b, -28)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -24)
    a, b = shot_range('D08'); bed('heartbeat', a, b, -14)
    a, b = shot_range('H10'); bed('amb_drone', a, b, -36)
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.3, b, -20, fi=1.0, fo=0.5)
    a, b = shot_range('TAIL'); bed('amb_room', a, b, -22, fi=0.5, fo=3.0); bed('crt_noise', a, b, -30, fi=0.5, fo=3.0)


SILENCE = [(0.0, 0.1), (467.1, 468.6), (513.06, 513.4)]                 # the black second after the last button; before the rule


# ---------------------------------------------------------------- the effects, on the picture's beats
def stamp(t0, g=0.0): hit('stamp', t0 + 0.2, g); hit('boom', t0 + 0.25, g - 4)
def slam_(t0, g=0.0): hit('hit_whoosh', t0, g - 4); hit('boom', t0 + 0.05, g - 2)
def line(t, g=-14, d=1.0): fx('marker', t, g, dur=d, fo=0.3)
def click(t, g=-8): hit('tv_button', t, g, dur=0.4, fo=0.1)
def snap(t, g=-2): hit('padlock', t, g, dur=1.0); hit('boom', t + 0.02, g - 8)
def beats(t, n, step=0.8, g=-14):
    for k in range(n): fx('heartbeat', t + step * k, g, dur=0.45, fo=0.1)


def effects():
    # cold open
    fx('chains', 0.0, -18, dur=1.4, fo=0.4); snap(T_LOCK, 0)                                     # A01 the collar shuts
    fx('creak_metal', T('hands', 6.5) + 0.2, -16, dur=1.0)                                     # A02 her arm pulled up
    fx('steps', 7.9, -16, dur=0.6, fo=0.2)                                                       # A03 a step
    beats(8.8, 5, 0.8, -16); fx('breath', 10.0, -18, dur=3.0, fo=1.0)                          # A04-A05 awake, watching
    fx('steps', 13.7, -20, dur=3.0, fo=1.0)                                                      # A06 police on the floor
    hit('boom', 18.3, -14)                                                                       # A07 they fought
    fx('static', 21.9, -24, dur=4.5, fi=0.5, fo=1.0)                                             # A08 the remote
    fx('hit_whoosh', T('collars', 28.5) - 0.1, -6); stamp(T('collars', 28.5), 0)                 # A09 the title
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)
    # chapter 1
    fx('paper', 36.0, -20, dur=2.0, fo=0.8)                                                      # B01 the poster flaps
    line(T('date', 42) - 0.1, -14, 0.5); line(T('names', 43), -14, 0.5)                          # B02 barred
    fx('car_idle', 45.8, -16, dur=3.5, fi=0.8, fo=0.8)                                           # B03 the cars pull up
    fx('door_creak', 50.2, -14, dur=2.0)                                                         # B04 the raid
    fx('steps', 52.5, -14, dur=3.0, fo=0.8); fx('door_creak', 52.6, -18, dur=1.5)                # B05 down the stairs
    hit('boom', 58.4, -20)                                                                       # B07 the man himself
    fx('quill', 69.0, -14, dur=2.2, fo=0.3); fx('marker', 73.0, -12, dur=0.8)                    # B10 written, circled
    hit('boom', 75.2, -16); fx('creak_metal', 76.0, -24, dur=2.0)                                # B11 the struggle
    fx('chains', 88.0, -20, dur=1.5, fo=0.6)                                                     # B13 the collars on the bench
    # chapter 2
    fx('chains', 98.0, -20, dur=1.2, fo=0.5)                                                     # C01
    fx('hit_whoosh', 104.0, -14)                                                                 # C02 the pan
    fx('switch_off', 110.0, -14, dur=0.6)                                                        # C04 the cutaway opens
    for k in range(5): fx('beep', 120.0 + k * 0.36, -22, dur=0.15, fo=0.05)                    # C05 charging
    fx('static', 129.9, -18, dur=2.0, fo=0.6)                                                    # C07 the screen
    fx('radio', 140.0, -16, dur=2.8, fo=0.6)                                                     # C09 tuning
    for k in range(6): click(143.4 + k * 0.6, -14)                                               # C10 tags light
    click(T('pressing', 148)); click(T('watching', 149))                                         # C11 presses
    fx('hit_whoosh', 157.3, -14)                                                                 # C13 the logo
    stamp(T('words', 166) + 0.2, 0)                                                              # C14 NO MATCH
    # chapter 3
    fx('glove', 179.6, -12, dur=1.0); snap(T_CLICK, -2)                                          # D02 the collar locks
    click(T('controls', 183), -6)                                                                # D03
    fx('creak_metal', T('their', 189.6), -14, dur=1.0)                                           # D04 the arm goes up
    beats(191.6, 6, 1.0, -18)                                                                    # D05 still awake
    click(T('more', 200), -6)                                                                    # D06
    beats(201.8, 8, 0.45, -12); fx('breath', 202.0, -14, dur=4.0, fo=1.0)                       # D07 the adrenaline
    fx('pulse', 216.5, -18, dur=2.0, fo=0.6)                                                     # D09 the shape bends
    fx('typewriter', 220.5, -22, dur=4.5, fo=0.8)                                                # D10 the code
    slam_(T('nobody', 226), -10)                                                                 # D11 ?
    for w, a in (('over', 228.8), ('no', 231.2), ('no', 232.7)): slam_(T(w, a), -8)             # D12
    t0 = T('happens', 237.5); fx('creak_metal', t0, -8, dur=1.0); hit('boom', t0, -12)           # D14 his body jerks
    # chapter 4
    hit('boom', T('safe', 245), -14); line(T('safe', 245) + 0.3, -14)                            # E01 SAFE
    fx('locker', 248.0, -16, dur=1.5)                                                            # E02 the boxes
    hit('padlock', 253.0, -14, dur=1.0)                                                          # E03 locked
    fx('chains', 262.6, -16, dur=1.4, fo=0.5)                                                    # E05 taken apart
    for t0 in (268.2, 269.6, 270.9): hit('photo', t0, -10, dur=0.8)                              # E06 photographed
    fx('chains', T('put', 272), -18, dur=1.2); fx('beep', T('still', 276) + 0.2, -16, dur=0.3)   # back together; it still worked
    fx('hit_whoosh', 278.6, -16)                                                                 # E07 collar 8
    line(284.5, -16, 0.6)                                                                        # E08 CLOSEST MATCH
    fx('switch_off', 289.0, -12, dur=0.6)                                                        # E09 it did nothing
    fx('glove', 293.0, -18, dur=1.0)                                                             # E10 the tweezers
    fx('switch_off', T('died', 297.5) + 0.2, -10, dur=0.6); fx('beep', T('woke', 300) + 0.1, -12, dur=0.4)   # E11
    line(303.5, -14, 1.0)                                                                        # E12 the part ringed
    fx('glove', 310.5, -18, dur=1.0)                                                             # E13 the transistor
    fx('whoosh', 314.2, -16)                                                                     # E14 the bars
    fx('paper', 322.8, -12, dur=0.8); line(T('blacked', 324.5), -12, 0.5)                        # E16 the note, the name barred
    line(T('making', 336) - 0.4, -16, 1.0)                                                       # E17 highlight
    slam_(T('making', 336.5), -6)                                                                # E18 UNSKILLED LABOUR.
    # chapter 5
    fx('paper', 344.9, -12, dur=0.8); stamp(T('not', 344.9) + 0.2, 0)                            # F01 NOT IN THE FILE
    fx('steps', 349.4, -16, dur=7.0, fo=1.0)                                                     # F02 the workers in step
    fx('chains', 357.0, -20, dur=1.5)                                                            # F03 the remote
    for k in range(4): click(T('four', 362.5) + 0.25 * k, -16)                                   # F04 tags
    fx('switch_off', 369.6, -18, dur=0.6)                                                        # F06 the light down
    beats(372.2, 3, 1.0, -16)                                                                    # F07 awake
    a = T('which', 383.5); fx('radio', a, -18, dur=1.0); click(T('which', 384.9) + 0.0); click(T('which', 384.9) + 0.35); click(T('in', 386)); click(T('in', 386) + 0.3)   # F10
    # chapter 6
    click(T('sit', 394) + 0.1, -8)                                                               # G01 the button
    fx('lamp_buzz', 396.0, -22, dur=4.0, fo=1.0)                                                 # G02 he sleeps
    beats(400.6, 4, 0.9, -14)                                                                    # G03 the collars went quiet
    fx('chains', 405.0, -16, dur=1.0)                                                            # G04 she takes collar 7
    snap(T('neck', 408.2), 0)                                                                    # G05 locked round his neck
    hit('boom', 410.1, -6); click(410.0, -4)                                                     # G06 Sit down: he freezes
    fx('breath', 412.0, -18, dur=3.0, fo=1.0)                                                    # G07
    fx('static', 417.0, -22, dur=4.5, fo=1.0)                                                    # G08
    # chapter 7
    click(T('pressed', 428), -4)                                                                 # H01
    t0 = T('jerked', 430.5); fx('creak_metal', t0, -8, dur=1.0); hit('boom', t0, -14)            # H02 an arm jerks up
    click(T('another', 432.5), -4)                                                               # H03
    t0 = T('screamed', 434.4); fx('voice_rev', t0, -6, dur=1.6, fo=0.5); hit('boom', t0, -8)     # H04 a scream
    fx('radio', 436.5, -14, dur=6.0, fo=1.0)                                                     # H05 the dial spins
    for t0 in (444.6, 446.3): fx('creak_metal', t0, -14, dur=0.6)                                # H06 he moves
    for k, t0 in enumerate((448.4, 449.4, 450.3, 451.4, 452.6, 453.7, 455.0, 456.2, 457.4)): hit('hit_whoosh', t0, -10 - k % 2 * 3); hit('boom', t0 + 0.05, -16)   # H07
    hit('boom', 452.0, -6); fx('door_slam', 452.0, -16, dur=1.0)                                 # the chair falls
    fx('breath', 448.4, -14, dur=9.0, fo=1.0)
    t0 = T('every', 465.5); click(t0, -2); hit('boom', t0, -4); fx('flatline', t0 + 0.3, -16, dur=1.2, fo=0.4)   # H09 every collar at once
    fx('static', 469.4, -26, dur=3.5, fi=1.0, fo=1.0)                                            # H11 the screen in the dark
    fx('ring', 473.2, -28, dur=3.0, fo=1.5)                                                      # H12 the morning
    # end
    fx('locker', 493.2, -16, dur=1.5); hit('padlock', 497.3, -14, dur=1.0)                       # I02-I03
    slam_(T('repaired', 500.5), -8); slam_(T('twelve', 501), -8)                                 # I04
    fx('typewriter', 504.0, -18, dur=3.0, fo=0.6)                                                # I05 the log
    fx('whoosh', 509.3, -18); hit('boom', 512.4, -8)                                             # I06 the top of the pyramid
    fx('hit_whoosh', RULE_T - 0.3, -4); hit('stamp', RULE_T, -2); hit('boom', RULE_T, -2)        # RULE 010
    click(524.0, -26)                                                                            # TAIL one soft click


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
    covered = set(NECK + DARKROOM + BASE_DARK + REMOTE + TOWN + FARM + FILE + COLLARS + STAMP + TEST + GRAPH + LOCKERS + LAB + LOGO + BASE_DAY + BASE_NIGHT + MORNING + CARDS + ['H10', 'BLK', 'RULE', 'TAIL'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
