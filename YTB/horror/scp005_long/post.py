"""SCP-005 THE SKELETON KEY (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp005_en_1920x1080.mp4 from the rendered picture (scp005_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa". Every effect is a real recording from Pixabay (sfx/picks.json), none made in code.
After "SCP-005" (author unknown), SCP Wiki, https://scpwiki.com/scp-005, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, END, TEST_END, RULE_T, T
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp005_full_narration.mp4'); OUT = os.path.join(HERE, 'scp005_en_1920x1080.mp4')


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
KEYPAD = ['A01', 'A05', 'C11']
LOCKS = ['A02', 'A03', 'A04', 'A06', 'C06', 'C07', 'C09', 'C10']
CASE = ['A07', 'A08', 'C14', 'C15', 'C18', 'C19', 'F10', 'F12', 'F13', 'H05', 'H08', 'H10', 'I03']
FILE = ['A09', 'A10', 'A11', 'C08', 'C12', 'C13', 'C16', 'C17', 'D01', 'D02', 'D03', 'D04', 'D08', 'D09', 'D13', 'D14', 'D18',
        'E02', 'E06', 'E14', 'F01', 'F02', 'H06', 'H07']
NIGHT = ['B01', 'B02', 'F08']                                         # the facility at night: wind, crickets, floodlights
CCTV = ['B03', 'B04', 'B05', 'B06', 'B09', 'B10', 'F05', 'F07', 'F09']
FACES = ['B07', 'E11', 'F06', 'G04', 'G05', 'G09']
CORRIDOR = ['B08', 'F04', 'F11', 'G12', 'G13', 'H04', 'H09']
TRAY = ['B11', 'C01', 'C02', 'C03', 'C04', 'D19', 'E13', 'F03']
BREAK = ['C05', 'D05', 'D06', 'D10', 'D11']                           # the drawer and the break room
HOME = ['D07', 'D12']
TEST = ['E01', 'E03', 'E04', 'E05', 'E07', 'E08', 'E09', 'E10', 'E12', 'E15', 'E16', 'I01', 'I02']
CELL = ['G01', 'G02', 'G03', 'G10', 'G11', 'G14', 'G15']
GATE = ['G16', 'G17', 'G18', 'G19', 'G20', 'G21']
GRASS = ['H01', 'H02', 'H03']
WORDS = ['D15', 'D16', 'D17', 'G06', 'G07', 'G08']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']
SIREN = 407.0; SHOT = 412.75                                          # the siren at the line; the one shot


def beds():
    for a, b in shots(*KEYPAD): bed('amb_room', a, b, -20); bed('amb_drone', a, b, -18)
    for a, b in shots(*LOCKS): bed('amb_room', a, b, -20); bed('amb_drone', a, b, -20)
    for a, b in shots(*CASE): bed('amb_facility', a, b, -18); bed('lamp_buzz', a, b, -28); bed('amb_drone', a, b, -20)
    for a, b in shots(*FILE): bed('amb_room', a, b, -18); bed('amb_drone', a, b, -22)
    for a, b in shots(*NIGHT): bed('wind', a, b, -18); bed('crickets', a, b, -26); bed('lamp_buzz', a, b, -30); bed('amb_drone', a, b, -22)
    for a, b in shots(*CCTV): bed('static', a, b, -34); bed('amb_facility', a, b, -18); bed('amb_drone', a, b, -20)
    for a, b in shots(*FACES): bed('amb_drone', a, b, -16)
    for a, b in shots(*CORRIDOR): bed('amb_facility', a, b, -16); bed('lamp_buzz', a, b, -26)
    for a, b in shots(*TRAY): bed('amb_room', a, b, -18); bed('amb_drone', a, b, -20)
    for a, b in shots(*BREAK): bed('amb_room', a, b, -16); bed('lamp_buzz', a, b, -28)
    for a, b in shots(*HOME): bed('crickets', a, b, -22); bed('wind', a, b, -24)
    for a, b in shots(*TEST): bed('lamp_buzz', a, b, -24); bed('amb_room', a, b, -20); bed('amb_drone', a, b, -24)
    for a, b in shots(*CELL): bed('lamp_buzz', a, b, -24); bed('amb_drone', a, b, -18)
    for a, b in shots(*GATE): bed('wind', a, b, -16); bed('crickets', a, b, -28); bed('amb_drone', a, b, -16)
    for a, b in shots(*GRASS): bed('birds', a, b, -18); bed('wind', a, b, -26)
    for a, b in shots(*WORDS): bed('amb_drone', a, b, -26)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -24)
    bed('alarm', SIREN, SHOT, -19, fi=0.2, fo=0.05)                                              # the siren, cut by the shot
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.6, b, -18, fi=1.0, fo=4.0)                 # the end screen, fading out


SILENCE = [(0.0, 0.3), (374.5, 375.4), (413.05, 413.6), (466.6, 467.4)]                        # near silence before the click, after the shot


# ---------------------------------------------------------------- the effects, on the picture's beats
def stamp(t0, g=0.0):                                                  # stamp_on/xstamp land at t0 + 0.2; the clip's thump is 0.55 s in
    fx('stamp', t0 - 0.35, g); fx('boom', t0 + 0.15, g - 4)


def key_in(t, g=-8):                                                   # the key slides in (t) and turns (t + 0.35)
    fx('key_insert', t, g); fx('key_turn', t + 0.35, g, skip=1.5, dur=0.6, fo=0.2)


def green(t, g=-10): fx('beep_ok', t, g, dur=0.6, fo=0.2)             # an LED goes green
def tick(t, g=-16): fx('beep_key', t - 0.22, g, dur=0.35, fo=0.1)     # one small beep (the clip's beep is 0.25 s in)
def padlock(t, g=-6): fx('padlock', t - 0.2, g, skip=0.5, dur=0.8, fo=0.25)   # the shackle springs at t
def beats(t, n, step=0.8, g=-14):
    for k in range(n): fx('heartbeat', t + step * k, g, dur=0.45, fo=0.1)


def lights(t0, step, g=-16, red=False):                               # the corridor's 7 pairs of door lights, far to near
    for k in range(7): tick(t0 + 2 * k * step, g - (6 if red else 0))


def effects():
    # cold open
    fx('key_insert', 0.6, -2); fx('key_turn', 1.5, -2, skip=1.5, dur=0.6, fo=0.2); green(1.75, -4); fx('boom', 1.75, -16)   # A01
    padlock(6.85, -4)                                                                # A02 old locks
    tick(8.1); green(8.3, -8)                                                        # A03 new locks
    fx('padlock', 9.8, -6, dur=0.6, fo=0.2); fx('door_slam', 10.2, -12)              # A04 steel doors
    for t0 in (10.75, 10.9, 11.0): tick(t0, -14)                                     # A05 digital keypads
    green(11.1, -8)
    fx('safe', 13.2, -6); green(13.4, -12)                                           # A06 all of them
    fx('whoosh', 14.5, -16)                                                          # A07 the case
    fx('ring', 21.0, -24, dur=2.5, fo=1.0)                                           # A08 down to the case's lock
    fx('marker', T('direct', 24), -10, dur=1.2, fo=0.3)                              # A09 the red underline
    fx('ring', 30.0, -22, dur=3.5, fo=1.5)                                           # A10 the other kind of risk
    fx('hit_whoosh', 34.3, -4); stamp(34.6, 0)                                       # A11 the title
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)                          # chapter cards
    # chapter 1: the man who walked in
    fx('whoosh', 43.6, -16)                                                          # B01 the facility
    fx('steps', 46.2, -18, skip=3.0, dur=3.6, fo=0.6)                                # B02 he walks to the gate
    fx('door_slide', 48.4, -10, skip=1.2, dur=2.0, fo=0.5)                           #     the gate slides open
    fx('steps', 49.9, -20, skip=12.0, dur=4.3, fo=0.6)                               # B03 the CCTV corridor
    for t0 in (T('name', 54), T('date', 54), T('place', 54)):                        # B04 ? ? ?
        fx('stamp', t0 - 0.5, -6); fx('boom', t0 + 0.05, -14)
    fx('creak_metal', 60.0, -24, dur=1.5, fo=0.5)                                    # B05 every door open behind him
    beats(65.0, 4)                                                                   # B06 his fist
    fx('whisper', 70.0, -20)                                                         # B07 all we know
    lights(72.4, 0.3)                                                                # B08 the door lights go green toward us
    fx('steps', 77.3, -20, skip=35.0, dur=1.2, fo=0.3); fx('keys_jingle', 78.2, -16, skip=10.0, dur=0.8, fo=0.3)   # B09 the guard
    fx('voice_rev', 80.4, -18, dur=2.0, fo=1.0)                                      # B10 he fades out of the file
    fx('key_insert', 82.8, -16)                                                      # B11 the key on the tray
    # chapter 2: the key
    fx('whoosh', 87.7, -18)                                                          # C01
    fx('ring', 90.5, -24, dur=3.0, fo=1.2)                                           # C02 an ornate key
    fx('door_creak', 97.8, -18, dur=1.2, fo=0.4); fx('clock', 98.5, -26, dur=2.5, fo=0.8)   # C05 grandmother's drawer
    fx('whoosh', 101.4, -14)                                                         # C06 along the row
    padlock(104.2, -6); green(105.2, -10)                                            # C07 mechanical or digital
    fx('marker', T('relative', 105), -10, dur=1.0, fo=0.3)                           # C08 with relative ease
    padlock(111.2, -6)                                                               # C09 a padlock
    fx('safe', 113.3, -6); green(113.6, -12)                                         # C10 a safe
    key_in(114.6, -8); green(115.8, -8)                                              # C11 a keypad with no keyhole
    stamp(117.9, -2)                                                                 # C12 ORIGIN UNKNOWN
    fx('typewriter', 121.5, -14, dur=3.0, fo=0.4)                                    # C13 typed
    fx('whoosh', 126.0, -16); fx('door_slam', 129.1, -12); fx('key_turn', 129.4, -10, skip=1.5, dur=0.6, fo=0.2)   # C14-C15 into the case
    tick(129.7, -12); fx('beep_ok', 129.75, -30, dur=0.1)
    stamp(136.0, -2)                                                                 # C16 LEVEL 4
    stamp(T('safe', 139), -2)                                                        # C17 SAFE
    fx('ring', 148.5, -20, dur=2.5, fo=1.0)                                          # C19 not harmless
    # chapter 3: the rules
    fx('paper', 154.7, -12, dur=0.8)                                                 # D01 the memo
    fx('marker', 161.4, -12, dur=0.8, fo=0.3)                                        # D03 a lost pass
    stamp(175.6, -2)                                                                 # D05 not vending machines
    stamp(179.6, -2)                                                                 # D06 not lockers
    stamp(T('spare', 181) + 0.6, -2)                                                 # D07 not a spare home key
    fx('whisper', 193.5, -20)                                                        # D09 somebody did it first
    key_in(198.2, -10); green(199.2, -8)                                             # D10 the stuck machine
    fx('vending', 200.6, -6, skip=3.6, dur=1.6, fo=0.4)                              #     the snack drops
    for i in range(5): fx('locker', 203.8 + 0.35 * i, -10 - i, skip=0.7, dur=0.6, fo=0.2)   # D11 lockers swing open
    fx('key_turn', 207.0, -10, skip=1.5, dur=0.6, fo=0.2); fx('door_creak', 207.6, -10)   # D12 a front door at night
    fx('marker', 210.5, -12, dur=0.8, fo=0.3)                                        # D13 the last rule
    fx('hit_whoosh', T('termination', 214) - 0.3, -6); stamp(T('termination', 214), 0)   # D14 REMOVAL = TERMINATION
    fx('boom', 223.0, -8); fx('boom', 224.5, -8)                                     # D15-D16
    fx('hit_whoosh', 226.3, -4); fx('boom', 226.6, -2)                               # D17 TERMINATION.
    stamp(228.4, -2)                                                                 # D18 Safe
    # chapter 4: the locks you can't see
    fx('paper', 241.8, -12, dur=0.8)                                                 # E02 Appendix A
    fx('clock', 248.0, -20, dur=4.5, fo=1.2)                                         # E04 the clock's hidden keyhole
    fx('hit_whoosh', T('half', 256), -8)                                             # E06 about half
    fx('key_insert', 263.0, -18, dur=0.4); fx('ring', 263.6, -24, dur=2.0, fo=0.8)   # E07 the painting: nothing
    fx('key_insert', 270.2, -14, dur=0.4)                                            # E09 it touches
    beats(272.8, 3, 0.8, -16)                                                        # E10 the metal is right there
    key_in(281.5, -10); green(282.0, -6)                                             # E12 the keypad goes green
    fx('ring', 283.0, -20, dur=3.0, fo=1.2)                                          # E13 it's reading you
    stamp(T('sentient', 286), -2); stamp(T('tentatively', 286), -6)                  # E14
    # chapter 5: what the file doesn't say
    fx('paper', 302.8, -12, dur=0.8); fx('whoosh', 303.0, -16); stamp(304.6, 0)      # F01 NOT IN THE FILE
    fx('breath', 311.0, -22, dur=3.0, fo=1.0)                                        # F03 knows what you think
    lights(315.0, 0.18)                                                              # F04 the lights go green toward us
    beats(326.2, 3, 0.8, -16)                                                        # F07 why was he there
    fx('steps', 328.6, -20, skip=43.0, dur=2.2, fo=0.5)                              # F08 at the gate
    fx('creak_metal', 332.0, -18, dur=2.0, fo=0.6)                                   # F09 the doors open behind him
    for t0 in (353.45, 353.7, 354.0): tick(t0, -14)                                  # F13 the case keypad flickers
    fx('static', 353.4, -24, dur=1.0, fo=0.3)
    # chapter 6: don't think of a lock
    fx('keys_jingle', 364.3, -16, skip=10.0, dur=0.7, fo=0.3)                        # G03 the key in her palm
    beats(367.4, 3, 0.9, -16)                                                        # G05 don't think of a lock
    fx('hit_whoosh', 370.0, -8); fx('boom', 370.3, -6)                               # G06 TRY IT NOW.
    fx('boom', 372.0, -6)                                                            # G07 DON'T THINK OF A LOCK.
    padlock(375.5, -2); fx('boom', 375.55, -14)                                      # G08 you just did
    beats(378.4, 2, 0.6, -12)                                                        # G09 so did she
    green(379.6, -6); fx('door_slide', 380.0, -8, skip=1.2, dur=2.0, fo=0.6)        # G10 the door behind her
    lights(384.0, 0.22, -14)                                                         # G12 the next door, and the next
    fx('door_slide', 384.2, -18, skip=1.2, dur=3.0, fo=1.0)
    fx('steps', 387.5, -18, skip=44.0, dur=3.6, fo=0.8)                              # G13 every door between her and outside
    beats(391.3, 6, 0.5, -12)                                                        # G14-G15 her hand won't open
    fx('steps', 395.6, -20, skip=45.0, dur=2.4, fo=0.6)                              # G16 toward the gate
    fx('ring', 401.8, -22, dur=2.5, fo=1.0)                                          # G18 the tower's red light
    fx('boom', SIREN, -8)                                                            # G19 her foot crosses the line
    beats(408.4, 6, 0.4, -10); fx('ring', 408.6, -18, dur=3.0, fo=0.3)              # G20 three red dots
    fx('gunshot', SHOT, 8, fo=0.8)                                                   # G21 one shot
    # chapter 7: still safe
    fx('keys_jingle', 422.6, -16, skip=10.0, dur=0.8, fo=0.3)                        # H02 a gloved hand
    fx('steps', 423.6, -22, skip=51.0, dur=3.5, fo=0.8)                              # H03 the guards
    for k in range(7): tick(428.0 + 2 * (6 - k) * 0.15 + 0.15, -22)                  # H04 the lights go red
    fx('door_slam', 430.0, -14)
    fx('whoosh', 430.6, -18); fx('door_slam', 432.7, -12); fx('key_turn', 433.0, -10, skip=1.5, dur=0.6, fo=0.2)   # H05 back in the case
    fx('paper', 434.0, -14, dur=0.8)                                                 # H06 the file
    stamp(T('still', 436) + 0.4, -2)                                                 # H07 still Safe
    for t0 in (446.65, 446.85, 447.1, 447.4): tick(t0, -14)                          # H10 red, a click, a flicker of green
    fx('key_turn', 446.3, -10, skip=1.5, dur=0.6, fo=0.2); fx('static', 446.6, -24, dur=1.6, fo=0.5)
    # ending
    fx('ring', 457.0, -20, dur=3.0, fo=1.2)                                          # I02 the hidden keyhole
    fx('breath', 462.5, -16, dur=3.0, fo=1.0)                                        # I03 keep your mind empty
    fx('hit_whoosh', RULE_T - 0.3, -4); fx('stamp', RULE_T - 0.4, -2); fx('boom', RULE_T, -2)   # RULE 005


def voice():
    x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', os.path.join(HERE, 'voice', 'preview_en.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32).astype(np.float64)
    V[:min(N, len(x))] = x[:N]


def mix():
    voice(); beds(); effects()
    for a, b in SILENCE:                                              # near silence on the cuts to black (the gunshot's tail rings on)
        i, j = int(a * SR), int(b * SR); A[i:j] *= db(-24)
        if a != 413.05: FX[i:j] *= db(-24)
    env = uniform_filter1d(maximum_filter1d(np.abs(V), int(0.05 * SR)), int(0.3 * SR))    # duck the beds under the voice
    duck = 1 - 0.55 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
    m = V * db(0) + A * duck + FX * (1 - 0.3 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1))
    m = m / max(np.abs(m).max(), 1e-9) * 0.7
    raw = os.path.join(HERE, 'mix_raw.wav')
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', raw], input=m.astype(np.float64).tobytes(), check=True)
    subprocess.run([FF, '-y', '-v', 'error', '-i', raw, '-af', 'loudnorm=I=-18:TP=-3.5:LRA=11', '-ar', str(SR), MIX], check=True)
    os.remove(raw); print('mix', MIX)


if __name__ == '__main__':
    covered = set(KEYPAD + LOCKS + CASE + FILE + NIGHT + CCTV + FACES + CORRIDOR + TRAY + BREAK + HOME + TEST + CELL + GATE + GRASS + WORDS + CARDS + ['BLK', 'RULE'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=1280:720', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
