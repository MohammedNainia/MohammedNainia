"""SCP-007 THE ABDOMINAL PLANET (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp007_en_1920x1080.mp4 from the rendered picture (scp007_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa". Every effect is a real recording from Pixabay (sfx/picks.json), none made in code.
After "SCP-007" (unknown author), SCP Wiki, https://scpwiki.com/scp-007, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, TEST_END, RULE_T, T, W_, T_LIGHT, T_DARK, ease, ramp, MON
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp007_full_narration.mp4'); OUT = os.path.join(HERE, 'scp007_en_1920x1080.mp4')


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
SPACE = ['A01', 'A07', 'C15', 'D01', 'D02', 'D04', 'D05', 'D14', 'E10', 'F07', 'G05', 'G08', 'G09', 'H02', 'H04', 'I05']
PORT = ['A02', 'B15', 'B16', 'B17', 'C01', 'C02', 'C03', 'C05', 'C06', 'C07', 'C09', 'C10', 'C13', 'C14', 'D06', 'F06', 'H01']
ROOM = ['A03', 'A04', 'B02', 'B03', 'B04', 'B11', 'B14', 'C08', 'C12', 'E12', 'E13', 'E14', 'E19', 'F03', 'F04', 'G12', 'G13', 'H03']
FILE = ['A05', 'A06', 'B05', 'B06', 'B07', 'B10', 'C11', 'D11', 'D12', 'D13', 'D15', 'E01', 'E02', 'E03', 'E04', 'E07', 'E08', 'E09', 'E11', 'E16',
        'E17', 'E18', 'F01', 'F02', 'F05', 'G06', 'G14', 'H05', 'I03']
HALL = ['B01', 'B08', 'B09', 'B12', 'E15']
WORDS = ['B13', 'C04', 'D03', 'G07']
VIEW = ['D07', 'D08', 'D09', 'G04', 'G10', 'G11']                     # through the eyepiece
SCOPE = ['D10', 'G01', 'G03', 'I04']
FACE = ['G02', 'H07']
OFFICE = ['E05', 'E06', 'I01', 'I02']
CONTROL = ['H06', 'H08']
CCTV = ['H09']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']


def beds():
    for a, b in shots(*SPACE): bed('space', a, b, -16, skip=a % 60); bed('amb_drone', a, b, -24)
    for a, b in shots(*PORT): bed('amb_room', a, b, -20); bed('space2', a, b, -22, skip=a % 100)    # the planet hums inside him
    for a, b in shots(*ROOM): bed('amb_room', a, b, -18); bed('lamp_buzz', a, b, -32)
    for a, b in shots(*FILE): bed('amb_room', a, b, -19); bed('amb_drone', a, b, -24)
    for a, b in shots(*HALL): bed('amb_facility', a, b, -16); bed('lamp_buzz', a, b, -28)
    for a, b in shots(*WORDS): bed('amb_drone', a, b, -22)
    for a, b in shots(*VIEW): bed('space2', a, b, -18, skip=a % 100); bed('wind', a, b, -30)
    for a, b in shots(*SCOPE): bed('amb_room', a, b, -18); bed('lamp_buzz', a, b, -28)
    for a, b in shots(*FACE): bed('amb_drone', a, b, -18)
    for a, b in shots(*OFFICE): bed('amb_room', a, b, -20); bed('crt_noise', a, b, -32)
    for a, b in shots(*CONTROL): bed('amb_facility', a, b, -18)
    for a, b in shots(*CCTV): bed('crt_noise', a, b, -21); bed('amb_room', a, b, -22)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -24)
    bed('murmur', 204.6, 209.9, -28, fi=1.2, fo=0.8)                                                 # D08 the sea town and the domes: tiny voices
    bed('dark_wind', T_DARK - 0.3, 372.5, -14, fi=0.2, fo=0.6)                                      # G08 half the planet dark
    bed('crt_noise', 411.4, 416.7, -16, fi=3.5, fo=0.1)                                             # H06 the screens come up
    bed('crt_noise', 413.7, 416.7, -18, fi=0.1, fo=0.1)                                             # H07 her face in their light
    bed('crt_noise', 416.75, 419.4, -12, fi=0.05, fo=0.4)                                           # H08 WE SEE YOU
    for a, b in shots('BLK'): bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.4, b, -18, fi=1.0, fo=4.0)                   # the end screen, fading out


SILENCE = [(0.0, 0.2), (372.6, 375.6), (416.2, 416.75), (441.6, 442.5)]    # one species gone; the breath before WE SEE YOU; before the rule


# ---------------------------------------------------------------- the effects, on the picture's beats
def stamp(t0, g=0.0):                                                  # stamp_on/xstamp land at t0 + 0.2
    hit('stamp', t0 + 0.2, g); hit('boom', t0 + 0.25, g - 4)


def slam_(t0, g=0.0): hit('hit_whoosh', t0, g - 4); hit('boom', t0 + 0.05, g - 2)     # big words slam in
def tick(t, g=-14): fx('marker', t, g, dur=0.45, fo=0.15)                              # a red tick or line on paper
def line(t, g=-14, d=1.0): fx('marker', t, g, dur=d, fo=0.3)
def typed(t, s, g=-12): fx('keyboard', t, g, skip=0.43, dur=len(s) / 30 + 0.1, fo=0.1)   # a terminal line, 30 characters a second
def chess(t, g=-10): hit('chess', t, g, dur=0.8, fo=0.3)
def beats(t, n, step=0.8, g=-14):
    for k in range(n): fx('heartbeat', t + step * k, g, dur=0.45, fo=0.1)


def mon_times():
    """when each of the 18 monitors wakes in H06 (anim.controlv: on = ease(ramp(411.4, 415.2)) ** 1.6, monitor j at on * 18 = j)"""
    ts = np.arange(411.4, 415.3, 0.002); on = np.array([ease(ramp(t, 411.4, 415.2)) ** 1.6 * len(MON) for t in ts])
    return [ts[np.argmax(on >= j + 0.05)] for j in range(len(MON))]


def effects():
    # cold open
    fx('whoosh', 0.3, -22); fx('ring', 3.5, -28, dur=3.0, fo=1.2)                                  # A01 the globe out of the dark
    fx('whisper', 10.4, -24)                                                                         # A02 it has people: the lights
    fx('paper', 22.9, -12, dur=0.8)                                                                  # A05 the request form
    stamp(T('give', 26), 0)                                                                          # A06 DENIED
    fx('hit_whoosh', 32.6, -6); stamp(33.0 - 0.2, 0)                                                 # A07 the title
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)                                          # chapter cards
    # chapter 1: the comfortable room
    line(T('ten', 43), -14)                                                                          # B01 10 m
    for t0 in (57.0, 57.8, 58.5): chess(t0, -14)                                                     # B03 things on the shelf
    fx('beep_key', 61.6, -24)                                                                        # B04 the camera
    hit('boom', T('euclid', 63), -14); line(T('euclid', 63) + 0.3, -14)                              # B05 EUCLID lit and ringed
    fx('whoosh', 66.4, -22); fx('whoosh', 68.0, -22)                                                 # B06 SAFE / KETER
    line(72.0, -14)                                                                                  # B07 the last line
    fx('steps', T('force', 78) - 0.6, -14, skip=3.0, dur=1.0, fo=0.3); hit('boom', T('force', 78), -8)   # B09 the guards close in
    hit('door_slam', 87.6, -2)                                                                       # B12 the door
    slam_(89.8, 0)                                                                                   # B13 MOST ARE KEPT IN CELLS.
    fx('heartbeat', 99.6, -10, dur=0.45, fo=0.1)                                                     # B16 him
    fx('breath', 100.3, -22, dur=2.0, fo=0.8)                                                        # B17 or what he carries
    # chapter 2: the man
    line(108.4, -14, 1.2)                                                                            # C01 176 cm
    tick(111.0, -16); tick(T('twenty', 113.5), -14)                                                  # C02 25? / 28
    fx('whoosh', 116.6, -18)                                                                         # C03 the shirt drops
    for t0 in (120.05, 121.25, 122.65): slam_(t0, -4)                                                # C04 NO MUSCLE. NO SKIN. NO ORGANS.
    fx('ring', 128.5, -24, dur=3.0, fo=1.2)                                                          # C06 the sphere
    fx('ring', 133.0, -20, dur=2.5, fo=1.0)                                                          # C07 the glowing gap
    hit('boom', T('unknown', 144), -14)                                                              # C10 "?"
    tick(W_('hundred', 150) + 0.6, -12); tick(T('kind', 153), -12)                                   # C11 the psych ticks
    fx('whoosh', 170.6, -24)                                                                         # C15 into the dark
    # chapter 3: the world
    line(175.4, -16)                                                                                 # D01 60 cm
    slam_(183.75, 0)                                                                                 # D03 ALMOST.
    fx('whoosh', 185.0, -20); stamp(T('history', 189) + 0.4, 0)                                      # D04 it spins, NO MATCH
    fx('wind', 194.4, -18, dur=2.3, fi=0.4, fo=0.8)                                                  # D05 its own weather
    fx('whisper', 200.4, -26)                                                                        # D07 microscopic life
    fx('whoosh', 210.2, -24)                                                                         # D10 the microscope
    fx('paper', 213.4, -14, dur=0.8)                                                                 # D11 the log
    line(T('once', 219), -12)                                                                        # D12 once a week, circled
    line(T('fifteenth', 225), -14)                                                                   # D13 fifteenth century
    beats(229.2, 2, 0.9, -16)                                                                        # D14 think about that order
    # chapter 4: numbers that don't exist yet
    fx('paper', 239.3, -12, dur=0.8)                                                                 # E01 the records
    stamp(T('found', 243), 0)                                                                        # E02 NO MATCH
    tick(248.4, -16); tick(T('licence', 249) - 0.3, -16)                                             # E04 the two numbers
    typed(252.4, '> SEARCH SSN ***-**-****'); typed(253.3, '> SEARCH LICENCE ********')               # E05 the terminal
    hit('beep_ok', 255.1, -10); hit('beep_ok', 256.4, -10)                                           # E06 FORMAT VALID, CHECK DIGITS VALID
    t0 = T('allocated', 259); stamp(t0, 0); stamp(t0 + 0.4, -2)                                      # E07 NOT YET ALLOCATED x2
    line(T('yet', 263.6), -12)                                                                       # E08 yet, underlined
    fx('ring', 269.0, -26, dur=2.5, fo=1.0)                                                          # E10 maps that fit no Earth
    chess(278.6, -14)                                                                                # E12 chess
    chess(282.0, -8)                                                                                 # E13 the queen moves
    slam_(285.55, -6); slam_(286.6, -6)                                                              # E14 NO ANGER. NO ILLNESS.
    for t0 in (T('again', 292.5), T('again', 293.8), T('internet', 295)): stamp(t0, -1)              # E16 DENIED x3
    fx('paper', 297.5, -14, dur=0.8)                                                                 # E17 the last line
    line(302.0, -14); line(T('compromise', 304) - 0.5, -14)                                          # E18 the two highlights
    fx('whoosh', 310.4, -24)                                                                         # E19 into the dark
    # chapter 5: what the file doesn't say
    fx('paper', 315.0, -12, dur=0.8); stamp(T('not', 316) + 0.2, 0)                                  # F01 NOT IN THE FILE
    line(319.6, -12)                                                                                 # F02 the circle on the blank page
    fx('paper', 331.7, -14, dur=0.8)                                                                 # F05 the forms
    fx('whisper', 336.4, -22); fx('whisper', 338.6, -18)                                             # F06-F07 maybe it is not him
    # chapter 6: week by week
    fx('whoosh', 344.3, -24)                                                                         # G01 the microscope
    line(352.4, -16, 1.4)                                                                            # G03 she writes it down
    fx('hit_whoosh', T('swords', 356) - 0.2, -14)                                                    # G04 swords
    fx('ring', T_LIGHT, -22, dur=2.5, fo=1.0)                                                        # G05 electric light
    for t0 in (363.4, 363.9, 364.4): tick(t0, -12)                                                   # G06 three checks
    slam_(365.7, -2); slam_(T('one', 367), 0)                                                        # G07 FIVE HUNDRED YEARS. IN ONE YEAR.
    hit('boom', T_DARK, 0); hit('door_slam', T_DARK + 0.05, -10); beats(371.0, 2, 0.8, -14)          # G08 half the planet goes dark
    fx('wind', 376.2, -22, dur=4.0, fi=1.0, fo=1.0)                                                  # G10 the hill of telescopes
    fx('creak_metal', 381.0, -14, dur=1.3, fo=0.4)                                                   # G11 they all tilt up
    chess(385.6, -6)                                                                                 # G12 his queen
    beats(389.6, 3, 0.75, -12)                                                                       # G13 now they want to meet you
    stamp(393.0, 0)                                                                                  # G14 DENIED
    # chapter 7: we see you
    fx('ring', 401.4, -24, dur=2.0, fo=0.8); fx('ring', 406.2, -24, dur=2.0, fo=0.8)                 # H02, H04 the lit half signals
    for t0 in (409.4, 409.6, 409.8): stamp(t0, -2)                                                   # H05 DENIED x3
    rng = np.random.default_rng(7)
    for j, t0 in enumerate(mon_times()):                                                             # H06 the screens wake one by one
        hit('tv_on', t0, -18 + 6 * j / 17 + rng.uniform(-2, 2), dur=0.6, fo=0.2)
    beats(414.2, 3, 0.75, -12)                                                                       # H07 her face
    hit('glitch', 416.8, -2); hit('boom', 416.8, -4); hit('hit_whoosh', 416.75, -8)                  # H08 WE SEE YOU
    hit('glitch', 419.9, -16)                                                                        # H09 he waves
    # ending
    typed(423.6, '> SEARCH SSN ***-**-****'); typed(424.8, '> SEARCH LICENCE ********')              # I01 the numbers again
    hit('beep_ok', 428.3, -8); stamp(T('came', 428) + 0.4, 0)                                        # I02 RESULT: 1 ENTRY, RECORD FOUND
    fx('paper', 430.3, -14, dur=0.8)                                                                 # I03 the folder
    fx('whoosh', 433.6, -24)                                                                         # I04 the microscope
    fx('whisper', 437.6, -20); fx('ring', 438.5, -24, dur=2.5, fo=1.0)                               # I05 the lit half, signalling
    fx('hit_whoosh', RULE_T - 0.3, -4); hit('stamp', RULE_T, -2); hit('boom', RULE_T, -2)            # RULE 007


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
    covered = set(SPACE + PORT + ROOM + FILE + HALL + WORDS + VIEW + SCOPE + FACE + OFFICE + CONTROL + CCTV + CARDS + ['BLK', 'RULE'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
