"""SCP-001 THE GATE GUARDIAN (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (narration + beds + effects, -18 LUFS, peaks under -3 dBTP)
    py post.py                  ->  mix, then scp001_en_1920x1080.mp4 from the rendered picture (scp001_full_narration.mp4)
Narrator: Artlist "Spuds Oxley - Grandpa". Every effect is a real recording from Pixabay (sfx/SOURCES.md), none made in code.
After "Dr Clef's Proposal" (The Gate Guardian) by DrClef, SCP Wiki, CC BY-SA 3.0."""
import os, sys, json, subprocess
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import st, en, W_, SHOTS, END
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(END * SR)
SFX = os.path.join(HERE, 'sfx', 'raw'); MIX = os.path.join(HERE, 'mix_en.wav')
PIC = os.path.join(HERE, 'scp001_full_narration.mp4'); OUT = os.path.join(HERE, 'scp001_en_1920x1080.mp4')


def db(x): return 10 ** (x / 20)
def lowp(x, f): return sosfilt(butter(2, f, 'lowpass', fs=SR, output='sos'), x)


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


def fx(name, t, g=0.0, dur=None, fo=0.3, fi=0.005):
    x = load(name); x = x[:int(dur * SR)] if dur else x
    put(FX, fade(x, fi, fo), t, g)


def bed(name, a, b, g, fi=0.6, fo=0.6):
    put(A, fade(looped(name, b - a + fo), fi, fo), a, g)


# ---------------------------------------------------------------- the beds, shot by shot
def shot_range(name):
    i = [k for k, (_, n) in enumerate(SHOTS) if n == name][0]
    return SHOTS[i][0], (SHOTS[i + 1][0] if i + 1 < len(SHOTS) else END)


GIANT = ['S02', 'S03', 'S04', 'S05', 'S07', 'S18', 'S20', 'S21', 'S22', 'S23', 'S25', 'S26', 'S27', 'S29', 'S30', 'S37', 'S47', 'S48', 'S50', 'S54', 'S55']
DESK = ['S01', 'S09', 'S13', 'S14', 'S15', 'S16', 'S34', 'S08', 'S24', 'S38', 'S39', 'S40', 'S41', 'S17', 'S12', 'S11']
PEOPLE = ['S06', 'S31', 'S32', 'S33']
ROOM0 = ['S42', 'S43', 'S49', 'S51', 'S53', 'S19']


def beds():
    for n in GIANT:
        a, b = shot_range(n); bed('amb_desert3', a, b, -10); bed('amb_drone2', a, b, -12)
        if n in ('S03', 'S04', 'S20', 'S21', 'S22', 'S23', 'S30', 'S37', 'S54', 'S55'): bed('fire_sword', a, b, -16 if n not in ('S03', 'S22') else -10)
    for n in DESK:
        a, b = shot_range(n); bed('amb_room', a, b, -14); bed('amb_drone3', a, b, -20)
    for n in PEOPLE:
        a, b = shot_range(n); bed('amb_desert2', a, b, -12); bed('amb_drone2', a, b, -18)
    for n in ROOM0:
        a, b = shot_range(n); bed('amb_room', a, b, -12); bed('clock', a, b, -24); bed('amb_desert2', a, b, -24)
    for n in ('S10', 'S36'):
        a, b = shot_range(n); bed('amb_facility', a, b, -12)
    for n in ('S35',):
        a, b = shot_range(n); bed('amb_desert2', a, b, -14); bed('choir', a, b, -18)
    for n in ('S44', 'S45', 'S46'):
        a, b = shot_range(n); bed('amb_drone3', a, b, -14)
    a, b = shot_range('S52'); bed('alarm', a, b, -14); bed('amb_drone2', a, b, -14)


# ---------------------------------------------------------------- the effects, on the picture's beats
def effects():
    fx('stamp', 0.25, -2); fx('boom', 0.25, -6)                                             # s01 LEVEL 5
    fx('burn_flash', 20.6, -4); fx('zap', 20.65, -10)                                       # s05 tumbleweed burns
    fx('ring', W_('FORGET') - 0.05, -14, dur=2.5, fo=1.0); fx('whisper', W_('FORGET') - 0.1, -8)
    fx('footsteps_sand', W_('FORGET') + 1.4, -14, dur=1.6, fo=0.8)
    tp = W_('PREPARE'); fx('eye_wet', tp - 0.3, -12, dur=0.8); fx('hit_whoosh', tp - 0.6, -4); fx('choir', tp, -8)   # s07 the eye opens
    fx('quill', shot_range('S08')[0] + 0.2, -10, dur=3.4, fo=0.5)
    fx('paper', shot_range('S09')[0] + 0.1, -8, dur=1.2); fx('stamp', W_('locked') - 0.05, -2); fx('boom', W_('locked'), -10)
    fx('hit_whoosh', anim.T_TITLE - 0.4, -4)
    for nm in ('S_ch2', 'S_ch3', 'S_ch4', 'S_ch5', 'S_ch6', 'S_ch7'): fx('boom', shot_range(nm)[0] + 0.3, -10)   # chapter cards
    fx('boom', st('c1p1') - 0.4, -12)
    for k in range(3): fx('paper', W_('Each', st('c1p1')) + 0.2 + k * 2.2, -10, dur=0.8)    # s11 cards flip in
    fx('chains', W_('Safe', st('c1p1')), -14, dur=1.4)                                        # s12 the cube rattles
    fx('whisper', W_('Euclid', st('c1p1')), -12); fx('zap', W_('Keter', st('c1p1')) + 0.3, -10); fx('boom', W_('Keter', st('c1p1')) + 0.3, -12)
    fx('paper', W_('different', st('c1p2')), -8, dur=1.0); fx('typewriter', W_('different', st('c1p2')) + 0.6, -12, dur=7.0, fo=0.6)
    fx('stamp', W_('Level', st('c1p2')) - 0.05, -2)
    th = W_('heart', st('c1p2'))
    for k in range(4): fx('heartbeat', th - 3.2 + k * 0.83, -8, dur=0.6, fo=0.1)
    fx('flatline', th + 0.3, -12, dur=4.0, fo=1.0)
    for k in range(10): fx('paper', W_('Some', st('c1p2')) + 0.1 + k * 0.35, -14, dur=0.4)
    for k in range(8): fx('stamp', W_('Some', st('c1p2')) + 1.5 + k * 0.45, -10)
    fx('paper', shot_range('S16')[0] + 0.1, -8, dur=1.0); fx('paper', W_('Clef') - 0.3, -12, dur=0.6); fx('stamp', W_('Gate', W_('Clef')) - 0.05, -2)
    # chapter 2
    fx('clock', st('c2p1'), -14, dur=4, fo=1)
    tn = W_('Nothing', st('c2p1')); fx('burn_flash', tn, -6); fx('boom', tn, -10)
    fx('static', shot_range('S19')[0], -22, dur=4, fo=1.5)
    fx('boom', st('c2p2') + 0.2, -8); fx('choir', W_('That', st('c2p2')), -12)
    t2, t100 = W_('Some', st('c2p2')), W_('Once', st('c2p2'))
    fx('wings', W_('Light', st('c2p1')) - 0.2, -8, dur=2.0, fo=0.6); fx('wings', t2, -10, dur=1.5, fo=0.5)
    fx('wings', t100 + 0.2, -4, dur=2.5, fo=1.0); fx('wings_many', t100 + 0.3, -6); fx('hit_whoosh', t100 + 0.1, -8)
    fx('eye_wet', en('c2p2') - 0.6, -10, dur=0.6)
    # chapter 3
    fx('marker', st('c3p1') + 0.5, -10, dur=2.5)
    fx('robot', W_('robot') - 0.5, -10, dur=1.75, fo=0.2); fx('robot', W_('robot') + 1.2, -10, dur=1.75, fo=0.2)
    td = W_('destroyed', st('c3p1')); fx('zap', td, -4); fx('boom', td, -6)
    fx('drones', W_('flew') - 0.3, -10, dur=4.5, fo=0.5); ta = W_('All', st('c3p1')) + 0.3; fx('zap', ta, -4); fx('burn_flash', ta, -6)
    fx('missile', W_('missile', st('c3p2')), -4); tn = W_('never', st('c3p2')); fx('hit_whoosh', tn, -10)
    ts = W_('launch', tn); fx('explosion', ts, -2); fx('boom', ts, -6)
    # chapter 4
    fx('ring', st('c4p1'), -18, dur=6, fo=2); fx('whisper', W_('voice', st('c4p1')), -8)
    tf = W_('FORGET', st('c4p1')); fx('whisper', tf - 0.1, -8); fx('footsteps_sand', tf + 1.4, -14, dur=5, fo=1.5)
    fx('footsteps_sand', W_('prisoner'), -12, dur=4, fo=0.8); fx('whisper', W_('LEAVE') - 0.1, -6)
    fx('gunshot_far', W_('terminated') + 0.3, -6, dur=1.5)
    tr = W_('researchers')
    for i in range(6): fx('lights_off', tr + 1.0 + i * 0.5, -10)
    fx('marker', shot_range('S34')[0] + 0.2, -10, dur=0.8)
    fx('choir', W_('PREPARE', st('c4p2')), -6); fx('hit_whoosh', W_('PREPARE', st('c4p2')) - 0.5, -6)
    fx('stamp', W_('But', st('c4p2') + 15) - 0.3, -6); fx('boom', W_('But', st('c4p2') + 15) - 0.3, -8)
    # chapter 5
    fx('choir', st('c5p1') + 0.5, -16)
    fx('photo', W_('A', st('c5p1') + 6), -6); fx('marker', W_('One', st('c5p1')) + 0.5, -8, dur=1.2)
    fx('marker', W_('blacked', st('c5p1')), -8, dur=0.6); fx('choir', W_('garden', st('c5p1') + 25), -12)
    fx('fire_sword', W_('burning', st('c5p1') + 20), -10, dur=3, fo=1)
    fx('static', W_('One', st('c5p2')), -22, dur=3, fo=1)
    tw = W_('warn', st('c5p2')); fx('phone', tw, -10, dur=5, fo=1)
    # chapter 6
    fx('chains', st('c6p1') + 0.5, -10); fx('chains', W_('He', st('c6p1') + 10), -12, dur=2)
    fx('footsteps_sand', W_('The', st('c6p2') + 12), -12, dur=7, fo=1)
    td = W_('distressed'); fx('heartbeat', td - 1, -6, dur=3); fx('eye_wet', td - 0.4, -6, dur=1.2); fx('whisper', td, -8)
    tb = W_('blacked', td); fx('marker', tb - 0.1, -6, dur=0.5)
    fx('stamp', W_('banned') - 0.05, -2); fx('boom', W_('banned'), -8)
    fx('footsteps_sand', W_('walking', W_('banned')), -14, dur=4, fo=1); fx('marker', en('c6p3') - 1.6, -10, dur=1.4)
    # chapter 7
    fx('printer', st('c7p1') + 0.5, -8, dur=12, fo=1.5); fx('static', W_('open', st('c7p1')) - 0.6, -16, dur=3, fo=1)
    fx('clock', W_('Until', st('c7p2')), -10, dur=5, fo=0.2); fx('boom', W_('dated', st('c7p2')), -8)
    fx('alarm', st('c7p3'), -10, dur=3.3)
    fx('printer', W_('The', st('c7p3') + 5) + 0.2, -10, dur=2, fo=0.05); fx('marker', W_('blacked', st('c7p3')), -6, dur=0.5)
    # the ending
    fx('choir', st('c8p1') + 0.5, -14); fx('eye_wet', shot_range('S55')[0] + 4.2, -10, dur=0.7)
    t56 = shot_range('S56')[0]; fx('stamp', t56 + 0.6, 0); fx('boom', t56 + 0.6, -4)


def voice():
    x = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', os.path.join(HERE, 'voice', 'preview_en.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32).astype(np.float64)
    V[:min(N, len(x))] = x[:N]


def mix():
    voice(); beds(); effects()
    env = uniform_filter1d(maximum_filter1d(np.abs(V), int(0.05 * SR)), int(0.3 * SR))    # duck the beds under the voice
    duck = 1 - 0.55 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1)
    m = V * db(0) + A * duck + FX * (1 - 0.3 * np.clip(env / (env.max() * 0.25 + 1e-9), 0, 1))
    m = m / max(np.abs(m).max(), 1e-9) * 0.7
    raw = os.path.join(HERE, 'mix_raw.wav')
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', raw], input=m.astype(np.float64).tobytes(), check=True)
    subprocess.run([FF, '-y', '-v', 'error', '-i', raw, '-af', 'loudnorm=I=-18:TP=-3:LRA=11', '-ar', str(SR), MIX], check=True)
    os.remove(raw); print('mix', MIX)


if __name__ == '__main__':
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
        subprocess.run([FF, '-y', '-v', 'error', '-i', OUT, '-vf', 'scale=960:540', '-c:v', 'libx264', '-crf', '30', '-preset', 'slow', '-c:a', 'aac', '-b:a', '96k',
                        OUT.replace('.mp4', '_small.mp4')], check=True)
        print('done', OUT)
