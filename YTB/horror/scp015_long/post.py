"""SCP-015 THE PIPE NIGHTMARE (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp015_en_1920x1080.mp4 from the rendered picture (scp015_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa"; leader: "James"; the voice in the pipe: "Ryan Kurk". Every effect is a real recording
from Pixabay (sfx/picks.json: reused and new), none made in code.
After "SCP-015", SCP Wiki, https://scpwiki.com/scp-015, CC BY-SA 3.0."""
import os, sys, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
from anim import SHOTS, TEST_END, RULE_T, TAIL_T, S_, E_, EVENTS, tw, B1, B2, STOP2, STUFF, FLOOD, KN, KB, BLK_T, CUT_T, SLK, OUT1, OUT2
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(TEST_END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp015_full_narration.mp4'); OUT = os.path.join(HERE, 'scp015_en_1920x1080.mp4')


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
STREET = ['A01', 'A02', 'B08', 'I01']
MAZE = ['A03', 'A04', 'A06', 'A07', 'A08', 'C01', 'C02', 'C03', 'C04', 'C05', 'C06', 'C08', 'C09', 'C10', 'D01', 'D02', 'D03', 'D04', 'D05', 'D06', 'D07', 'E09', 'I02']
DEEP = ['D08', 'F03', 'F05', 'F06', 'F07', 'F08', 'G07', 'H01', 'H10', 'H11']            # inside, a long way in
SKIN = ['C07', 'G03', 'G04', 'G05', 'G06', 'H02', 'H03', 'H05', 'H06', 'H07', 'H08', 'I03']
HOUSE = ['B01', 'B02']
CELLAR = ['B03', 'B04', 'B05', 'B06', 'H12']
FILE = ['A05', 'B07', 'E01', 'E03', 'E06', 'E08', 'E10', 'F01', 'H04', 'H09']
YARD = ['E02', 'E04', 'E05', 'E07', 'E11', 'F02', 'I04']
CONTROL = ['F04', 'G01', 'G02', 'G09']
WATER = ['G08']
CARDS = ['CH1', 'CH2', 'CH3', 'CH4', 'CH5', 'CH6', 'CH7']


def beds():
    for a, b in shots(*STREET): bed('city_night', a, b, -26); bed('wind', a, b, -30); bed('amb_drone', a, b, -26)
    for a, b in shots(*MAZE): bed('amb_facility', a, b, -23); bed('gen_hum', a, b, -36); bed('trickle', a, b, -38)
    for a, b in shots(*DEEP): bed('amb_facility', a, b, -25); bed('dark_wind', a, b, -28); bed('trickle', a, b, -40)
    for a, b in shots(*SKIN): bed('amb_drone', a, b, -23); bed('heartbeat', a, b, -29, fi=0.8)
    for a, b in shots(*HOUSE): bed('amb_room', a, b, -22); bed('clock', a, b, -32)
    for a, b in shots(*CELLAR): bed('amb_room', a, b, -23); bed('amb_drone', a, b, -28); bed('dark_wind', a, b, -32)
    for a, b in shots(*FILE): bed('amb_room', a, b, -19); bed('clock', a, b, -31)
    for a, b in shots(*YARD): bed('wind', a, b, -24); bed('amb_facility', a, b, -30)
    for a, b in shots(*CONTROL): bed('amb_room', a, b, -23); bed('gen_hum', a, b, -32); bed('lamp_buzz', a, b, -36)
    for a, b in shots(*WATER): bed('sea', a, b, -14, fi=0.05, fo=0.4)
    for a, b in shots(*CARDS): bed('amb_drone', a, b, -24)
    a = shot_range('B01')[0]; bed('faucet', a, BLK_T, -28, fi=0.3, fo=0.05); bed('trickle', BLK_T, shot_range('B02')[1], -22, fi=0.05)
    for n in ('G03', 'H03', 'H06'): a, b = shot_range(n); bed('breath', a, b, -31, fi=1.0, fo=0.8)         # it is breathing
    for n in ('H05', 'H07'): a, b = shot_range(n); bed('strings_dark', a, b, -26, fi=1.0, fo=1.0)
    a, b = shot_range('F06'); bed('strings_dark', a, shot_range('F08')[1], -30, fi=1.0, fo=1.0)
    a, b = shot_range('F05'); fx('flesh', a + 2.6, -28, dur=3.0, fo=1.2)                                  # something goes by in the glass
    a, b = shot_range('BLK'); bed('amb_drone', a, b, -32)
    a, b = shot_range('RULE'); bed('amb_drone', a + 0.3, b, -20, fi=1.0, fo=0.5)
    a, b = shot_range('TAIL'); bed('amb_facility', a, b, -24, fi=0.5, fo=3.0); bed('amb_drone', a, b, -28, fi=1.0, fo=4.0); bed('trickle', a, b, -36, fi=1.0, fo=3.0)


SILENCE = [(0.0, 0.1), (shot_range('BLK')[0], RULE_T - 0.35)]                              # the cut to black before the rule
QUIET = [(KN[-1] + 0.5, KB[0] - 0.02), (shot_range('H12')[0], shot_range('H12')[1])]        # hold the breath before something knocks back; the last cellar


# ---------------------------------------------------------------- the effects, on the picture's beats (EVENTS from art/anim.py)
def lowpass(x, k): return uniform_filter1d(x, k)
def knock(t, g=0.0, far=0):
    """one hit on a metal pipe; far > 0 muffles it (heard through walls or a radio)"""
    a = fade(load('pipe_c')[int(0.0 * SR):int(0.62 * SR)], 0.002, 0.3); b = fade(load('pipe_big')[:int(0.9 * SR)], 0.002, 0.5)
    x = np.zeros(max(len(a), len(b))); x[:len(a)] += a; x[:len(b)] += b * 0.6
    put(FX, lowpass(x, far) if far else x, t - 0.05, g)
def stamp(t0, g=0.0): hit('stamp', t0 + 0.12, g); hit('boom', t0 + 0.17, g - 4)
def pen(t, d, g=-16): fx('quill', t, g, dur=d, fo=0.25)
def line(t, g=-14, d=1.0): hit('marker', t + 0.12, g + 4, dur=d + 0.1, fo=0.2)


def burst(t, d, g=-8, wet=True):
    hit('pipe_big', t, g + 2); hit('steam', t + 0.05, g - 2); fx('pipeburst', t, g - 4, dur=max(1.2, d), fo=0.8, skip=1.5)
    if wet: hit('splash', t + 0.15, g - 6)


def effects():
    ev = lambda k: [x for n, x in EVENTS if n == k]
    # cold open: it scrapes over the stones, then the torch finds it
    fx('pipe_scrape', 0.0, -14, dur=2.75, fi=0.05, fo=0.05, skip=84.0); hit('boom', 0.35, -14); hit('switch_off', 2.7, -14); hit('hit_whoosh', 2.8, -14)
    fx('steps2', 5.0, -26, dur=3.0, fo=0.8); fx('strings_dark', 0.0, -26, dur=8.0, fi=0.2, fo=2.0)
    for t in ev('blackout'): hit('switch_off', t + 0.03, -6); fx('pipe_creak', t + 0.05, -12, dur=1.4, fo=0.5, skip=88.9); hit('boom', t + 0.35, -10)      # nobody is looking: it moves
    for t in ev('bang_far'): knock(t, -2, far=45)
    for t in ev('stamp'): stamp(t, -1)
    fx('hit_whoosh', ev('stamp')[0] - 0.35, -8)
    for n in CARDS: fx('boom', shot_range(n)[0] + 0.3, -10)
    # chapter 1
    fx('pipe_creak', BLK_T - 0.8, -16, dur=1.0, fo=0.2, skip=88.9); hit('flesh', BLK_T + 0.05, -6, dur=2.0, fo=1.0); hit('splash', BLK_T + 0.05, -14, dur=1.2, fo=0.8); hit('glass', ev('glass')[0] + 0.1, -8)
    fx('steps', shot_range('B03')[0] + 0.2, -20, dur=2.8, fo=0.6); fx('door_creak', shot_range('B03')[0] - 0.2, -26, dur=1.4, fo=0.5)
    hit('boom', shot_range('B05')[0] + 0.1, -16)
    fx('grind', ev('scrape')[0] - 0.1, -14, dur=1.4, fo=0.6); hit('rock_crack', ev('scrape')[0] + 0.2, -16, dur=1.8, fo=0.8)
    a = shot_range('B07')[0]; fx('wheel', a + 1.0, -22, dur=6.0, fi=0.5, fo=1.5); fx('pipe_scrape', a + 1.0, -24, dur=6.5, fi=0.4, fo=1.0, skip=84.0)       # the net spreads
    hit('boom', tw('Eleven', S_('c1p6')), -14)
    # chapter 2
    fx('door_creak', ev('door')[0] - 0.1, -14, dur=1.6, fo=0.5); fx('creak_metal', shot_range('C02')[0] + 0.5, -26, dur=4.0, fo=1.5)
    for t in ev('tap'): knock(t + 0.05, -14)
    for t in ev('flesh'): hit('squish', t + 0.1, -10); hit('boom', t + 0.1, -12)
    for t in ev('strike')[:3]: line(t - 0.1, -10, 0.6)
    # chapter 3
    hit('wheel', ev('groan')[0] + 0.1, -5, dur=3.2, fo=1.0)
    burst(B1, 2.2, -8); burst(B2, max(1.0, STOP2 - B2), -7); fx('steam', B2 + 0.4, -12); fx('steam', B2 + 0.7, -12)
    kinds = {'OIL': ('pour', -12), 'MERCURY': ('trickle', -10), 'RATS': ('rats2', -7), 'AN UNKNOWN INSECT': ('crawl2', -7), 'GROUND GLASS': ('glass', -9), 'SEA WATER': ('splash', -6), 'ENTRAILS': ('flesh', -6), 'MOLTEN IRON': ('sizzle', -6)}
    ts = [x[0] for x in STUFF] + [S_('c3p7')]
    for x, nx in zip(STUFF, ts[1:]):
        n, g = kinds[x[1]]; d = min(3.4, nx - x[0] + 0.25); hit('steam', x[0] + 0.03, -13); hit('pipe_big', x[0], -11); fx(n, x[0], g, dur=d, fo=0.25, skip=0.7 if n == 'sizzle' else 0.0)
    for t in [e for e in ev('burst') if e > S_('c3p7')]: burst(t, 1.4, -11)
    fx('run_concrete', shot_range('D06')[0] + 0.7, -18, dur=shot_range('D07')[1] - shot_range('D06')[0] - 0.9, fo=0.5)
    a = shot_range('D08')[0]; hit('pipe_c', a + 0.25, -20, dur=0.7); fx('drop', a + 1.4, -20)                                    # a wrench on the floor; a drop
    # chapter 4
    line(ev('stamp')[1] + 0.4, -14, 0.9)
    fx('grinder', CUT_T, -14, dur=tw('buildings', S_('c4p2')) - CUT_T, fi=0.1, fo=0.4, skip=4.0); hit('pipe_big', tw('buildings', S_('c4p2')) + 0.3, -14)
    line(tw('gap', S_('c4p3')), -14, 1.2); fx('steps2', shot_range('E04')[0] + 0.2, -24, dur=5.0, fo=1.0)
    fx('grind', shot_range('E05')[0], -22, dur=1.6, fo=0.4); hit('lever', ev('clamp')[0] + 0.05, -10); hit('pipe_big', ev('clamp')[0] + 0.05, -12)
    pen(shot_range('E06')[0] + 0.4, 2.6, -16)
    x = fade(load('scream')[:int(1.4 * SR)], 0.05, 0.5); put(FX, lowpass(x, 45), ev('scream_far')[0], 4); put(FX, lowpass(x, 60), ev('scream_far')[0] + 1.7, 0)      # a long way inside
    # chapter 5
    fx('hit_whoosh', ev('stamp')[5] - 0.3, -12) if len(ev('stamp')) > 5 else None
    fx('steps2', shot_range('F02')[0] + 1.0, -20, dur=5.5, fo=1.5); fx('steps2', shot_range('F03')[0], -26, dur=5.0, fo=1.0)
    for t in ev('beep'): hit('beep', t + 0.03, -8)
    hit('boom', tw('warehouse', S_('c5p3')) + 0.1, -12)
    fx('pipe_creak', SLK - 0.6, -12, dur=1.6, fo=0.6, skip=88.9); hit('boom', SLK + 0.2, -14)
    hit('blast_door', shot_range('F07')[0] + 0.3, -16, dur=2.5, fo=1.0); fx('static', shot_range('F08')[0] + 2.4, -24, dur=1.8, fo=0.8)
    # chapter 6
    fx('static', S_('c6p1') - 0.1, -10, dur=2.6, fi=0.02, fo=0.1)
    for t in ev('bang_radio'): knock(t, -9, far=14)
    bed('static', E_('c6p1') - 0.6, shot_range('G02')[1], -36, bus=FX)
    for t in PENS: line(t, -14, 0.25)
    fx('squish', S_('c6p3') + 1.5, -20, dur=1.2, fo=0.5)
    for t in KN: knock(t, -8)
    for t in ev('knock_back'): knock(t, -4, far=6); hit('boom', t, -13)
    burst(FLOOD, 3.0, -3); hit('splash', FLOOD + 0.5, -4); hit('explosion', FLOOD, -14, dur=2.0, fo=1.0); fx('underwater', FLOOD + 1.4, -14, dur=1.6, fi=0.6, fo=0.7)
    hit('beep', ev('dot_out')[0] + 0.03, -4); hit('glitch', ev('dot_out')[0] + 0.1, -22, dur=0.6)
    # chapter 7
    hit('eye_wet', ev('stretch')[0] + 0.1, -7, dur=2.0, fo=0.6); fx('flesh', ev('stretch')[0] + 0.6, -20, dur=3.0, fo=1.2)
    fx('whisper', shot_range('H07')[0], -20, dur=3.0, fo=1.0)
    for t in (OUT1, OUT2): hit('switch_off', t, -10); hit('boom', t + 0.05, -16)
    for t in ev('strike')[3:]: line(t - 0.1, -10, 0.4)
    kp = ev('knock_pipe')
    for t in kp[:5]: knock(t, -13)
    for t in kp[5:]: knock(t, -5)
    # end
    knock(ev('knock_far')[0], -5, far=20)
    fx('hit_whoosh', RULE_T - 0.3, -4)                                                              # RULE 015 (the stamp comes from EVENTS)


from anim import BW as PENS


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
    covered = set(STREET + MAZE + DEEP + SKIN + HOUSE + CELLAR + FILE + YARD + CONTROL + WATER + CARDS + ['BLK', 'RULE', 'TAIL'])
    missing = [n for _, n in SHOTS if n not in covered]
    if missing: print('no bed for', missing)
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '30', '-preset', 'veryfast', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
