"""SCP-013 BLUE LADY CIGARETTES (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp013_en_1920x1080.mp4 from the rendered picture (scp013_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa"; Ray: Artlist "Declan Sage". Every effect is a real recording from Pixabay
(sfx/picks.json: 26 reused from earlier episodes, 6 new), none made in code.
After "SCP-013" by Dexanote, SCP Wiki, https://scpwiki.com/scp-013, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, TEST_END, RULE_T, T, W_, ease, ramp
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp013_full_narration.mp4'); OUT = os.path.join(HERE, 'scp013_en_1920x1080.mp4')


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
MIRROR = ['A01', 'A02', 'D05', 'D09', 'I02']
ROOM = ['A03', 'A05', 'B04', 'B05', 'B07', 'B08', 'B09', 'B10', 'B11', 'D02', 'D10', 'G01', 'H02', 'H03', 'H05', 'H06', 'I01']
BLOCK = ['B01']
DOOR = ['B02', 'B03', 'G06']
LADY = ['A04', 'A06', 'C05', 'H01', 'H07', 'H12', 'D03']
LAB = ['C01', 'C02', 'C03', 'H04']
SHEET = ['C04', 'C06', 'E01', 'E05', 'E06', 'E07', 'E08', 'F01', 'F06', 'F07', 'G05']
CELL = ['D01', 'D04', 'D06', 'D07', 'D08', 'H08', 'I03']
VAULT = ['E02', 'E03', 'H11', 'I04']
INTER = ['E04', 'F02', 'F03', 'F04', 'F05', 'G09', 'H09', 'H10']
HOME = ['G02', 'G03', 'G04']
SKETCH = ['G07', 'G08']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']


def beds():
    for a, b in shots(*MIRROR): bed('lamp_buzz', a, b, -27); bed('amb_room', a, b, -22)
    for a, b in shots(*ROOM): bed('amb_room', a, b, -20); bed('clock', a, b, -32); bed('city_night', a, b, -36)
    for a, b in shots(*BLOCK): bed('city_night', a, b, -17); bed('wind', a, b, -28)
    for a, b in shots(*DOOR): bed('amb_room', a, b, -20); bed('lamp_buzz', a, b, -33)
    for a, b in shots(*LADY): bed('amb_drone', a, b, -22); bed('strings_dark', a, b, -31)
    for a, b in shots(*LAB): bed('amb_facility', a, b, -26); bed('lamp_buzz', a, b, -31)
    for a, b in shots(*SHEET): bed('amb_room', a, b, -19); bed('clock', a, b, -30)
    for a, b in shots(*CELL): bed('lamp_buzz', a, b, -23); bed('amb_room', a, b, -24)
    for a, b in shots(*VAULT): bed('gen_hum', a, b, -26); bed('amb_drone', a, b, -23)
    for a, b in shots(*INTER): bed('tape', a, b, -27); bed('lamp_buzz', a, b, -33); bed('amb_room', a, b, -24)
    for a, b in shots(*HOME): bed('amb_room', a, b, -22); bed('clock', a, b, -30)
    for a, b in shots(*SKETCH): bed('amb_drone', a, b, -25); bed('clock', a, b, -32)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -24)
    a, b = shot_range('A01'); bed('cig_burn', a, b, -26)
    a, b = shot_range('C03'); bed('cig_burn', a, b, -22)
    a, b = shot_range('H07'); bed('cig_burn', a, b, -26)
    a, b = shot_range('D04'); bed('heartbeat', a, b, -19)
    a, b = shot_range('H05'); bed('strings_dark', a, b, -27, fi=1.2, fo=1.0)
    a, b = shot_range('H10'); bed('strings_dark', a, b, -21, fi=1.0, fo=0.8); bed('hum_woman', a + 0.4, b, -30, fi=2.0, fo=0.3)
    a, b = shot_range('H11'); bed('hum_woman', a, b, -25, fi=0.3, fo=0.3, skip=6.0)                      # behind the vault door, someone humming
    a, b = shot_range('H12'); bed('hum_woman', a, b - 0.5, -22, fi=0.2, fo=0.4, skip=8.0); bed('strings_dark', a, b - 0.5, -20, fi=0.3, fo=0.4)
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.3, b, -20, fi=1.0, fo=0.5)
    a, b = shot_range('TAIL'); bed('amb_room', a, b, -22, fi=0.5, fo=3.0); bed('city_night', a, b, -34, fi=0.5, fo=3.0)


SILENCE = [(0.0, 0.1), (422.8, 423.4), (445.15, 445.5)]       # after her smile cuts to black; before the rule
QUIET = []


# ---------------------------------------------------------------- the effects, on the picture's beats
def stamp(t0, g=0.0): hit('stamp', t0 + 0.2, g); hit('boom', t0 + 0.25, g - 4)
def pen(t, d, g=-16): fx('quill', t, g, dur=d, fo=0.25)
def line(t, g=-14, d=1.0): fx('marker', t, g, dur=d, fo=0.3)
def slide(t, g=-14): fx('paper', t, g, dur=0.7, fo=0.2)


def effects():
    # cold open
    fx('strings_dark', 0.0, -20, dur=6.5, fi=0.05, fo=1.5); hit('boom', 0.35, -12); fx('inhale', 0.6, -16)       # A01 the woman in the mirror
    fx('whisper', 12.0, -27, dur=2.0, fo=0.8)                                                                       # A02 nothing can undo it
    hit('boom', 14.4, -18); slide(14.5, -20)                                                                        # A03 the crate
    t0 = W_('SCP-013', 24) - 0.05; fx('hit_whoosh', t0 - 0.3, -6); stamp(t0, 0)                                    # A06 the title
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)
    # chapter 1
    for k in range(3): fx('knock', 33.6 + k * 0.32, -18, dur=0.2, fo=0.05)                                         # B02 the taped door
    fx('door_creak', 36.2, -14, dur=2.5, fo=0.8)                                                                   # B03 it opens
    fx('switch_off', 39.2, -26)                                                                                    # B04 the lamp left on
    slide(55.6, -12); hit('boom', 55.8, -16)                                                                       # B07 the crate comes out
    fx('steps', 66.4, -24, dur=2.0, fo=0.6)                                                                        # B09 the agent in the doorway
    fx('keyboard', 75.4, -30, dur=1.0, fo=0.3)                                                                     # B10 dialling
    fx('hit_whoosh', W_('someone', 79) - 0.3, -10); fx('whisper', W_('not', 81), -22, dur=2.0, fo=0.8)             # B11 her face in the window
    # chapter 2
    hit('boom', W_('Two', 87), -10)                                                                                # C01 242
    hit('boom', W_('Blue', 97), -18)                                                                               # C02 Blue Lady
    fx('lighter', 99.6, -12, dur=3.5, fo=0.5); fx('inhale', W_('Breathe', 99) + 0.4, -12)                          # C03 the smoker lights one
    fx('whisper', W_('someone', 103), -20, dur=2.5, fo=1.0)
    for w in ('Between', 'About', 'Slim'): pen(W_(w, 110), 1.0)                                                    # C04 the card filled in
    hit('boom', W_('lipstick', 121) - 0.3, -12)                                                                    # C05 the blue lips
    stamp(W_('found', 124) - 0.05, -2)                                                                             # C06 IDENTITY UNKNOWN
    # chapter 3
    fx('steps', 129.7, -22, dur=6.0, fo=1.0)                                                                       # D01 he walks past the mirrors
    fx('whisper', 137.8, -26, dur=2.0, fo=0.8)                                                                     # D03 the phone
    hit('boom', W_('hands', 147), -16)                                                                             # D04 his hand becomes hers
    hit('boom', 154.1, -14)                                                                                        # D06 the split frame
    fx('hit_whoosh', 170.8, -14)                                                                                   # D09 the mirror flickers
    # chapter 4
    line(W_('Safe', 182), -14, 0.8)                                                                                # E01 Safe ringed
    fx('blast_door', 187.6, -8, dur=4.0, fo=1.0); hit('boom', 189.8, -12)                                          # E02 the vault door
    fx('steps', 192.4, -20, dur=2.6, fo=0.6)                                                                       # E03 the corridor
    for t0, d in ((212.2, 1.4), (214.6, 1.3), (216.7, 1.4), (218.2, 1.3), (219.9, 1.4)): pen(t0, d, -18)
    for w in ('Her', 'Where', 'miss'): pen(W_(w, 223) - 0.1, 1.0, -20)                                            # E07 the last lines
    slide(228.4, -18)                                                                                              # E08 the file stops
    # chapter 5
    slide(242.4, -12); stamp(W_('not', 243) - 0.05, 0)                                                             # F01 NOT IN THE FILE
    fx('whisper', W_('She', 255), -28, dur=2.5, fo=1.0)                                                            # F03 her face in the glass
    slide(270.4, -18)                                                                                              # F05 pages flipped
    for k in range(3): line(W_('same', 284) + k * 0.2, -16, 0.6)                                                   # F06 the circles
    # chapter 6
    hit('boom', W_('blue', 306) - 0.2, -14)                                                                        # G02 the lipstick
    fx('door_creak2', 308.8, -26, dur=1.5, fo=0.6)                                                                 # G03 the closet
    stamp(W_('Rivers', 317) - 0.1, -2)                                                                             # G05 ONE TENANT
    fx('hit_whoosh', W_('gone', 341) - 0.2, -16)                                                                   # G08 the last drawing fades
    # chapter 7
    fx('hit_whoosh', W_('face', 363) - 0.3, -16)                                                                   # H02 she goes from the photo
    slide(380.2, -24); slide(381.4, -26)                                                                           # H05 rolling by hand
    fx('lighter', 388.2, -18, dur=3.5, fo=0.5)                                                                     # H07 smoke
    hit('boom', 401.3, -18)                                                                                        # H09 DAY 400
    hit('boom', 410.1, -16)                                                                                        # H10 she smiles in the glass
    # end
    fx('blast_door', 441.8, -18, dur=3.0, fo=1.0)                                                                  # I04 locked away
    fx('hit_whoosh', RULE_T - 0.3, -4); hit('stamp', RULE_T, -2); hit('boom', RULE_T, -2)                          # RULE 013
    fx('lighter', 456.0, -26, dur=2.0, fo=0.6)                                                                     # TAIL a lighter, far off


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
    covered = set(MIRROR + ROOM + BLOCK + DOOR + LADY + LAB + SHEET + CELL + VAULT + INTER + HOME + SKETCH + CARDS + ['BLK', 'RULE', 'TAIL'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
