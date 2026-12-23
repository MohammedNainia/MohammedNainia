"""SCP-012 A BAD COMPOSITION (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp012_en_1920x1080.mp4 from the rendered picture (scp012_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa"; Sandoval: Artlist "Violetta". Every effect is a real recording from Pixabay
(sfx/picks.json: 30 reused from earlier episodes, 9 new), none made in code.
After "SCP-012" by ITIFAMCO, SCP Wiki, https://scpwiki.com/scp-012, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, TEST_END, RULE_T, T, W_, ease, ramp
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp012_full_narration.mp4'); OUT = os.path.join(HERE, 'scp012_en_1920x1080.mp4')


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
STORM = ['B01', 'B02', 'B03']
DIG = ['B04', 'F02']
TOMB = ['B05', 'B06', 'B08', 'F03', 'F04', 'F05', 'F06', 'F07', 'F08', 'H04']
CAMP = ['B09', 'B11']
SCORE = ['A01', 'A02', 'A06', 'B07', 'B10', 'C06', 'I02']
LAB = ['C01', 'C02', 'C03', 'C04']
SHEET = ['A04', 'C05', 'D05', 'D07', 'E01', 'E07', 'F01', 'G04', 'G05']
CELL = ['D01', 'D02', 'D03', 'D04', 'D06']
HALL = ['A03', 'D08', 'D09', 'G06', 'I03']
VAULT = ['A05', 'E02', 'E03', 'E04', 'E05', 'E06', 'E08', 'H06', 'H07', 'H10', 'I04']
MONITOR = ['G01', 'G02', 'G03', 'G05b', 'G07', 'H01', 'H02', 'H03', 'H05', 'H08', 'H09']
AFTER = ['I01']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']


def beds():
    for a, b in shots(*STORM): bed('rain_heavy', a, b, -16); bed('rain', a, b, -20); bed('wind', a, b, -24)
    for a, b in shots(*DIG): bed('rain', a, b, -20); bed('wind', a, b, -28)
    for a, b in shots(*TOMB): bed('dark_wind', a, b, -24); bed('amb_drone', a, b, -24); bed('rain', a, b, -34)
    for a, b in shots(*CAMP): bed('rain', a, b, -18); bed('wind', a, b, -28)
    for a, b in shots(*SCORE): bed('amb_drone', a, b, -22); bed('strings_dark', a, b, -30)
    for a, b in shots(*LAB): bed('amb_room', a, b, -20); bed('lamp_buzz', a, b, -30)
    for a, b in shots(*SHEET): bed('amb_room', a, b, -19); bed('clock', a, b, -30)
    for a, b in shots(*CELL): bed('lamp_buzz', a, b, -22); bed('amb_room', a, b, -24)
    for a, b in shots('A03', 'G06', 'I03'): bed('amb_drone', a, b, -22); bed('strings_dark', a, b, -26)
    for a, b in shots(*VAULT): bed('gen_hum', a, b, -26); bed('amb_drone', a, b, -22)
    for a, b in shots(*MONITOR): bed('heater', a, b, -26); bed('crt_noise', a, b, -36)
    for a, b in shots(*AFTER): bed('wind', a, b, -22); bed('rain', a, b, -34)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -24)
    a, b = shot_range('D08'); bed('orchestra', a, b, -22, fi=1.0, fo=0.3)                     # the orchestra tunes
    a, b = shot_range('D09')                                                                   # the cacophony, rising, then gone
    bed('orch_warm', a, b - 0.6, -6, fi=0.4, fo=1.5, skip=8.0); bed('orchestra', a + 0.8, b - 0.6, -8, fi=2.0, fo=1.5, skip=20.0)
    bed('piano_in', a + 2.0, b - 0.6, -14, fi=2.5, fo=1.5, skip=30.0); bed('strings_dark', a + 1.0, b - 0.6, -12, fi=3.0, fo=1.5)
    a, b = shot_range('D04'); bed('heartbeat', a, b, -18)
    a, b = shot_range('H05'); bed('choir', a, b, -24, fi=1.2, fo=1.0)                          # a choir still taking members
    a, b = shot_range('H10'); bed('strings_dark', a, b, -20, fi=1.0, fo=0.8)
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.3, b, -20, fi=1.0, fo=0.5)
    a, b = shot_range('TAIL'); bed('amb_room', a, b, -22, fi=0.5, fo=3.0); bed('rain', a, b, -32, fi=0.5, fo=3.0)


SILENCE = [(0.0, 0.1), (373.6, 374.0), (457.9, 458.3)]        # the black beat in H02; before the rule
QUIET = [(415.3, 427.5)]                                       # H09: the hum, almost nothing under it


# ---------------------------------------------------------------- the effects, on the picture's beats
def stamp(t0, g=0.0): hit('stamp', t0 + 0.2, g); hit('boom', t0 + 0.25, g - 4)
def thunder(t, g=-8, big=False):
    if big: hit('thunder_clap', t, g, dur=4.0, fo=1.5); hit('boom', t + 0.02, g - 8)
    else: fx('thunder2' if int(t * 10) % 2 else 'thunder', t - 0.05, g, dur=5.0, fo=2.0)
def quill(t, d, g=-14): fx('quill', t, g, dur=d, fo=0.25)
def line(t, g=-14, d=1.0): fx('marker', t, g, dur=d, fo=0.3)
def slide(t, g=-14): fx('paper', t, g, dur=0.7, fo=0.2)
def creak(t, g=-22, d=2.5): fx('creak_metal', t, g, dur=d, fo=0.8, fi=0.3)


def effects():
    # cold open
    fx('strings_dark', 0.0, -20, dur=6.5, fi=0.05, fo=1.5); hit('boom', 0.3, -14)                          # A01 the hand reaches
    quill(8.85, 0.6, -12); hit('boom', 9.0, -18)                                                             # A02 a new red note
    for i in range(5): hit('metal_hit', 11.0 + i * 0.45, -12 - i); hit('knock', 11.02 + i * 0.45, -18)       # A03 the stands tip over
    quill(16.7, 1.9, -12)                                                                                    # A04 impossible to complete
    creak(19.2, -18, 3.0); fx('chains', 19.6, -28, dur=2.0, fo=0.8)                                          # A05 the box sways
    fx('hit_whoosh', 25.6, -6); stamp(25.9, 0)                                                               # A06 the title
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)
    # chapter 1
    for t0 in (31.7, 35.7): thunder(t0, -10)
    thunder(34.9, -4, big=True)                                                                              # B01 the bolt
    thunder(39.3, -2, big=True); fx('rock_crack', 39.35, -8, dur=3.0, fo=1.0)                                # B02 the hillside splits
    thunder(42.4, -12)                                                                                       # B03
    fx('shovel', 45.4, -16, dur=4.5, fo=1.0)                                                                 # B04 the dig
    fx('footsteps_sand', 50.4, -20, dur=3.5, fo=1.0)                                                         # B05 the team goes down
    fx('whoosh', 54.5, -22, dur=1.5)                                                                         # B06 the beam finds the page
    hit('boom', 63.6, -18)                                                                                   # B07 the title
    quill(72.6, 6.5, -20)                                                                                    # B09 a shadow writing in the tent
    quill(79.6, 2.5, -14)                                                                                    # B10 red notes, close
    hit('switch_off', 84.7, -12); thunder(85.6, -16)                                                         # B11 the light goes out
    # chapter 2
    slide(92.6, -16)                                                                                         # C01 under glass
    fx('hit_whoosh', 122.6, -8); hit('boom', 122.9, -6)                                                      # C04 HUMAN BLOOD
    fx('typewriter', 127.9, -16, dur=1.7, fo=0.3)                                                            # C05 subjects A to F
    # chapter 3
    fx('door_creak', 144.7, -16, dur=1.5); fx('steps', 145.0, -22, dur=1.5, fo=0.5)                          # D01 a subject walks in
    hit('boom', 148.7, -20)                                                                                  # D02 he leans in
    hit('boom', 156.8, -14)                                                                                  # D04 the room goes red
    stamp(163.4, -2)                                                                                         # D05 SECTION COMPLETE
    quill(176.3, 1.8, -12)                                                                                   # D07 impossible to complete
    for k in range(3): fx('knock', 180.0 + k * 0.18, -16, dur=0.15, fo=0.05)                                 # D08 the baton taps the stand
    hit('boom', 184.3, -12)                                                                                  # D09 it all clashes
    # chapter 4
    line(200.6, -14, 0.8)                                                                                    # E01 Euclid ringed
    stamp(208.9, -2)                                                                                         # E02 INFRARED ONLY
    fx('steps', 211.2, -22, dur=2.0, fo=0.5); fx('alarm', 213.5, -14, dur=5.5, fo=1.5); fx('door_creak', 214.3, -18, dur=1.5)   # E03
    creak(221.0, -22)                                                                                        # E04
    line(226.6, -18, 0.6); line(229.9, -20, 0.4); line(230.0, -20, 0.4)                                      # E05 2.5 M
    creak(234.5, -20, 3.0); fx('chains', 236.0, -28, dur=2.0, fo=0.8)                                        # E06
    slide(238.6, -18)                                                                                        # E07 the file stops
    creak(251.0, -22)                                                                                        # E08
    # chapter 5
    slide(258.3, -12); stamp(258.8, 0)                                                                       # F01 NOT IN THE FILE
    fx('shovel', 261.4, -22, dur=3.5, fo=1.0)                                                                # F02 Sandoval at the dig
    fx('footsteps_sand', 266.0, -22, dur=3.5, fo=1.0)                                                        # F03 her lantern in the tomb
    hit('switch_off', 276.4, -10); thunder(280.1, -6, big=True)                                              # F04 the lamp goes out
    for t0 in (282.3, 285.0, 287.4): thunder(t0, -10)                                                        # F05 the page in flashes
    hit('boom', 283.9, -10)                                                                                  # F05 11
    for t0 in (289.4, 291.9, 294.5, 296.8): thunder(t0, -12)                                                 # F06 the graves
    thunder(299.0, -6, big=True); hit('boom', 300.0, -10)                                                    # F07 MAESTRO
    fx('footsteps_sand', 301.6, -18, dur=5.0, fo=1.0); thunder(303.0, -12); thunder(307.4, -14)             # F08 she backs away
    # chapter 6
    fx('hit_whoosh', 331.0, -8); hit('boom', 331.3, -6)                                                      # G03 eleven becomes thirteen
    slide(334.0, -14); slide(335.4, -14)                                                                     # G04 the two men's photos
    for i in range(4): slide(341.2 + i * 0.5, -16 - i)                                                       # G05 the subjects' photos
    for i in range(4): hit('boom', 343.3 + i * 0.6, -18 - i)                                                 # G05b the new lines
    hit('boom', 359.6, -12)                                                                                  # G07 it's growing
    # chapter 7
    quill(372.4, 1.2, -14); hit('boom', 374.05, -14)                                                         # H02 filled; NEXT MORNING
    thunder(388.8, -12); thunder(390.4, -14)                                                                 # H04 the graves
    creak(398.5, -20, 3.0)                                                                                   # H06 the box hangs high
    fx('steps', 406.5, -24, dur=3.0, fo=1.0)                                                                 # H07 she walks under it
    fx('strings_dark', 421.0, -22, dur=6.0, fi=1.5, fo=1.5)                                                  # H09 her hand rises
    # end
    creak(454.5, -22, 3.0)                                                                                   # I04 the box
    fx('hit_whoosh', RULE_T - 0.3, -4); hit('stamp', RULE_T, -2); hit('boom', RULE_T, -2)                    # RULE 012
    fx('thunder2', 468.0, -30, dur=5.0, fo=2.5)                                                              # TAIL far thunder


def voice():
    x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', os.path.join(HERE, 'voice', 'preview_en.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32).astype(np.float64)
    V[:min(N, len(x))] = x[:N]


def mix():
    voice(); beds(); effects()
    for a, b in SILENCE:                                              # near silence on the cuts to black and the held beats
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
    covered = set(STORM + DIG + TOMB + CAMP + SCORE + LAB + SHEET + CELL + HALL + VAULT + MONITOR + AFTER + CARDS + ['BLK', 'RULE', 'TAIL'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
