"""SCP-014 THE CONCRETE MAN (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp014_en_1920x1080.mp4 from the rendered picture (scp014_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa"; Robert: Artlist "Ryan Kurk - Pleasant and Smooth". Every effect is a real recording
from Pixabay (sfx/picks.json: 32 reused from earlier episodes, 7 new), none made in code.
After "SCP-014" by Whitewings, SCP Wiki, https://scpwiki.com/scp-014, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, TEST_END, RULE_T, TAIL_T, W_, S_, E_
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp014_full_narration.mp4'); OUT = os.path.join(HERE, 'scp014_en_1920x1080.mp4')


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
CELL = ['A03', 'A04', 'D01', 'D03', 'D04', 'E02', 'E03', 'E04', 'E06', 'E08', 'H01', 'H04', 'H07', 'H08']    # the Site: the old music always on
CELL_MOD = ['H02']                                                                      # the modern song
FACE = ['A02', 'A06', 'A07', 'B02', 'C02', 'C05', 'D05', 'D06', 'E07', 'G03', 'H03', 'H05', 'H06', 'H10']
HANDS = ['A01', 'C04', 'H09']
FILE = ['A05', 'B03', 'C07', 'D02', 'E01', 'E05', 'E09', 'F01', 'F02', 'F05', 'G08']
RAIN = ['B01', 'C06', 'C08']                                                            # the asylum outside
EMPTY_OUT = ['G01', 'G05']
WARD = ['B04', 'B05', 'B06', 'C01', 'C03', 'F03', 'F04', 'F06']                         # the ward while it was open
DARK = ['F07', 'G02', 'G06', 'G07', 'G09', 'I01']                                       # the locked ward
WINDOW = ['G04', 'I02']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']
MUSIC_ON = CELL                                                                         # where the old record plays, quietly


def beds():
    for a, b in shots(*CELL): bed('amb_room', a, b, -22); bed('lamp_buzz', a, b, -34); bed('gen_hum', a, b, -36); song('old_song', a, b, -31); bed('crackle', a, b, -38)
    for a, b in shots(*CELL_MOD): bed('amb_room', a, b, -22); song('pop_beat', a, b, -26, fi=0.3, fo=0.05)
    for a, b in shots(*FACE): bed('amb_drone', a, b, -23); bed('strings_dark', a, b, -34)
    for a, b in shots(*HANDS): bed('amb_drone', a, b, -22); bed('grind', a, b, -32)
    for a, b in shots(*FILE): bed('amb_room', a, b, -19); bed('clock', a, b, -31)
    for a, b in shots(*RAIN): bed('rain', a, b, -19); bed('wind', a, b, -30)
    for a, b in shots(*EMPTY_OUT): bed('wind', a, b, -24); bed('crickets', a, b, -30)
    for a, b in shots(*WARD): bed('amb_room', a, b, -21); bed('clock', a, b, -30); bed('rain', a, b, -36)
    for a, b in shots(*DARK): bed('dark_wind', a, b, -24); bed('amb_drone', a, b, -28)
    for a, b in shots(*WINDOW): bed('wind', a, b, -24)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -24)
    a, b = shot_range('A04'); song('old_song', a, b, -24)                                 # the gramophone close up: louder
    a, b = shot_range('E04'); song('old_song', a, b, -24)                                 # "and music"
    a, b = shot_range('E07'); song('old_song', a, b, -30)                                 # "that's a good one"
    a, b = shot_range('H03'); song('pop_beat', a, b, -30, fi=0.05, fo=0.05)                # it plays on under his question, then stops dead
    a, b = shot_range('D06'); bed('heartbeat', a, b, -24, fi=1.0, fo=1.0)                 # inside, he is awake
    a, b = shot_range('C05'); bed('heartbeat', a, b, -26, fi=1.0)
    a, b = shot_range('G04'); bed('birds', a, W_('Winter', 289) - 0.3, -28, fo=0.8); bed('birds', W_('Spring', 291) - 0.2, b, -28, fi=0.6)
    a, b = shot_range('I02'); bed('birds', a, b, -30, fi=1.0, fo=1.0)
    a, b = shot_range('G05'); fx('kids', W_('kids', 295) + 0.2, -26, fo=1.5)              # kids daring each other
    a, b = shot_range('G06'); fx('steps', a + 0.2, -28, dur=3.0, fo=1.0)
    a, b = shot_range('H05'); bed('grind', a, b, -22, fi=0.3, fo=0.6); bed('strings_dark', a, b, -26)
    a, b = shot_range('H06'); bed('grind', a, b, -28, fo=1.0)
    a, b = shot_range('H10'); bed('strings_dark', a, b, -22, fi=0.8, fo=0.8); bed('grind', a, b, -30)
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.3, b, -20, fi=1.0, fo=0.5)
    a, b = shot_range('TAIL'); bed('amb_room', a, b, -22, fi=0.5, fo=3.0); song('old_song', a + 1.0, b, -32, fi=2.0, fo=4.0); bed('crackle', a + 1.0, b, -36, fi=2.0, fo=4.0)


SILENCE = [(0.0, 0.1), (shot_range('BLK')[0], RULE_T - 0.35)]                              # the cut to black before the rule
QUIET = []


# ---------------------------------------------------------------- the effects, on the picture's beats
def stamp(t0, g=0.0): hit('stamp', t0 + 0.2, g); hit('boom', t0 + 0.25, g - 4)
def pen(t, d, g=-16): fx('quill', t, g, dur=d, fo=0.25)
def line(t, g=-14, d=1.0): fx('marker', t, g, dur=d, fo=0.3)
def slide(t, g=-14): fx('paper', t, g, dur=0.7, fo=0.2)
def crack(t, g=-16, d=1.6): fx('rock_crack', t, g, dur=d, fo=0.6)


def effects():
    # cold open
    fx('strings_dark', 0.0, -20, dur=5.5, fi=0.05, fo=1.5); hit('boom', 0.35, -12); fx('grind', 1.4, -20, dur=3.4, fo=0.8)     # A01 grey over his fingers
    hit('boom', W_('right', 8) - 0.05, -12)                                                                          # A02 "He was right."
    for w, g in (('move', -24), ('eat', -22), ('die', -16)): hit('boom', W_(w, 9.5), g)                             # A03 cannot move, eat, die
    fx('gramo', shot_range('A04')[0], -24, dur=2.0, fo=0.8)                                                          # A04 the needle goes down
    line(W_('1937', 18), -14, 0.8)                                                                                   # A05 underlined
    fx('whisper', 23.0, -28, dur=2.0, fo=0.8)                                                                        # A06 you will know why
    t0 = W_('SCP', 24); fx('hit_whoosh', t0 - 0.3, -6); stamp(t0, 0)                                                 # A07 the title
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)
    # chapter 1
    fx('steps', W_('carried', 34) - 0.2, -18, dur=3.5, fo=0.8); fx('thunder', 33.0, -24, dur=5.0, fo=2.0)              # B01 up the asylum steps
    fx('hit_whoosh', shot_range('B02')[0] - 0.25, -12); crack(W_('hands', 47), -18, 1.2)                             # B02 "it's in my hands"
    pen(W_('Delusional', 50), 1.8, -14); line(W_('insanity', 51) + 0.4, -18, 0.6)                                     # B03 the ledger
    fx('grind', W_('turning', 60) - 0.1, -22, dur=1.8, fo=0.6)                                                       # B04 dust on his fingertips
    hit('boom', W_('still', 69) - 0.1, -18)                                                                          # B06 a little more still
    # chapter 2
    fx('steps', shot_range('C01')[0] + 0.4, -28, dur=2.5, fo=0.8)                                                    # C01 the nurses walk by
    hit('boom', W_('not', 79), -16)                                                                                  # C02 Robert did not
    crack(W_('legs', 84), -20, 1.0); crack(W_('arms', 86), -18, 1.0)                                                 # C04 legs, then arms
    fx('door_creak', W_('closed', 94) - 0.6, -16, dur=1.8, fo=0.4); hit('padlock', W_('doors', 94) + 0.1, -14)      # C06 the asylum closes
    fx('whisper', W_('rumour', 100) - 0.2, -24, dur=2.5, fo=1.0)                                                     # C07 a rumour
    stamp(W_('blacked', 111) - 0.05, -2)                                                                             # C08 REDACTED
    # chapter 3
    for w in ('eat', 'drink', 'sweat', 'energy'): fx('typewriter', W_(w, 122.7) - 0.1, -18, dur=0.7, fo=0.15)        # D02 NONE, NONE, NONE
    hit('boom', W_('statue', 145), -16)                                                                              # D04 like a statue
    hit('boom', W_('awake', 155) - 0.05, -14)                                                                        # D06 he is awake
    # chapter 4
    line(W_('Safe', 169) + 0.3, -14, 0.8)                                                                            # E01 Safe ringed
    line(W_('1937', 191), -16, 0.8)                                                                                  # E05 underlined
    pen(W_('wrote', 214.5), 2.6, -18)                                                                                # E09 the doctor's note
    # chapter 5
    t0 = W_('our', 228.5); fx('hit_whoosh', t0 - 0.3, -10); stamp(t0, -1)                                            # F01 NOT IN THE FILE
    for k, w in enumerate(('Four', 'six')): fx('grind', W_(w, 244) + 0.3, -20 + 2 * k, dur=1.2, fo=0.4)             # F03 they strain; nothing moves
    fx('door_creak2', W_('floorboards', 249), -26, dur=1.2, fo=0.5)
    pen(W_('transferred', 255) - 0.3, 1.2, -16)                                                                      # F05 TRANSFERRED
    fx('door_creak', W_('locked', 258) - 0.8, -16, dur=1.2, fo=0.3); hit('key_turn', W_('door', 259), -12)           # F06 they lock the door
    hit('boom', W_('door', 259) + 0.25, -16)
    # chapter 6
    fx('gramo', W_('gramophone', 272) - 0.6, -24, dur=3.0, fo=1.0)                                                   # G02 the gramophone
    bed('old_song', W_('gramophone', 272), W_('stopped', 280) - 0.1, -24, fi=0.8, fo=0.08, bus=FX, skip=40.0)
    bed('crackle', W_('gramophone', 272), W_('stopped', 280) - 0.1, -32, fi=0.8, fo=0.08, bus=FX)
    fx('record_end', W_('stopped', 280) - 0.1, -24, dur=3.4, fo=1.2)                                                 # G03 the music stops; the needle clicks in the groove
    fx('door_creak2', shot_range('G06')[0] + 2.0, -26, dur=1.5, fo=0.6)                                              # G06 the door at the end of the hall
    hit('boom', W_('year', 307) - 0.05, -18)                                                                         # G07 what year it was
    hit('boom', W_('dark', 319), -18)                                                                                # G09 alone in the dark
    # chapter 7
    hit('boom', W_('year', 340.5), -12); fx('hit_whoosh', W_('year', 340.5) - 0.3, -14)                              # H04 the researcher tells him the year
    crack(W_('grey', 344) + 0.2, -14, 2.0); crack(W_('neck', 346), -14, 1.2); crack(W_('jaw', 347.5), -12, 1.4)      # H05 the grey moves up
    hit('boom', W_('stone', 358.5), -14)                                                                             # H06 turns him to stone
    fx('gramo', shot_range('H08')[0], -28, dur=1.6, fo=0.6)                                                          # H08 the old music again
    crack(W_('takes', 378.5), -18, 1.4)                                                                              # H09 a little more of him
    hit('boom', W_('awake', 387.8), -12)                                                                             # H10 a statue that is still awake
    # end
    fx('hit_whoosh', RULE_T - 0.3, -4); hit('stamp', RULE_T, -2); hit('boom', RULE_T, -2)                            # RULE 014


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
    covered = set(CELL + CELL_MOD + FACE + HANDS + FILE + RAIN + EMPTY_OUT + WARD + DARK + WINDOW + CARDS + ['BLK', 'RULE', 'TAIL'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
