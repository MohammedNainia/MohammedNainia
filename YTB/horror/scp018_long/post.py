"""SCP-018 SUPER BALL (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (about -16 LUFS) and a loudness report
    py post.py                  ->  mix, then scp018_en_1920x1080.mp4 from the rendered picture (scp018_full_narration.mp4)
Every effect is a real recording from Pixabay (sfx/picks.json), none made in code.
Loudness rules (LONGS_LESSONS.md): hits 1 to 6 dB OVER the voice in the gaps, at least 5 dB under it below words, beds about 18 dB under.
After "SCP-018" by Epic Phail Spy, SCP Wiki, https://scpwiki.com/scp-018, CC BY-SA."""
import os, sys, json, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg
HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE_, 'art'))
import anim
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(anim.TEST_END * SR); SHOTS = anim.SHOTS; EV = anim.EVENTS; T = anim.T; S_ = anim.S_; E_ = anim.E_
SFX = os.path.join(HERE_, 'sfx', 'raw'); MIX = os.path.join(HERE_, 'mix_en.wav'); PIC = os.path.join(HERE_, 'scp018_full_narration.mp4'); OUT = os.path.join(HERE_, 'scp018_en_1920x1080.mp4')
db = lambda x: 10 ** (x / 20); VOICE = db(-17)
def rd(p): return np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
def rms(x): a = np.abs(x); s = x[a > a.max() * .05]; return np.sqrt(np.mean(s ** 2))
_c = {}
def clip(n):                                                            # every clip as loud as the voice before its gain
    if n not in _c: x = rd(os.path.join(SFX, n + '.mp3')); _c[n] = x * VOICE / rms(x)
    return _c[n]
V = np.zeros(N); A = np.zeros(N); FX = np.zeros(N)


def put(bus, x, t, g=0.0, fi=.003, fo=.08):
    x = x.copy() * db(g); a, b = min(len(x), int(fi * SR)), min(len(x), int(fo * SR)); x[:a] *= np.linspace(0, 1, a); x[len(x) - b:] *= np.linspace(1, 0, b); i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i); bus[i:i + n] += x[:n] if n > 0 else 0


def cut(n, skip=0.0, dur=None, rate=1.0, lp=0):
    x = clip(n)[int(skip * SR):]; x = x[:int(dur * rate * SR)] if dur else x
    if rate != 1: x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
    return uniform_filter1d(x, lp) * 1.6 if lp else x


def fx(n, t, g=0.0, dur=None, fo=.3, fi=.005, skip=0.0, rate=1.0, lp=0): put(FX, cut(n, skip, dur, rate, lp), t, g, fi, fo)
def hit(n, t, g=0.0, dur=None, fo=.3, within=3.0, rate=1.0, lp=0):       # the loudest moment of the clip lands on t
    x = clip(n); p = uniform_filter1d(np.abs(x[:int(within * SR)]), 480).argmax() / SR; s = max(0, p - .1); fx(n, t - (p - s) / rate, g, dur, fo, .003, s, rate, lp)
def bed(n, a, b, g, fi=.25, fo=.25, bus=None, skip=0.0):
    if b - a < .1: return
    x = clip(n); k = min(int(1.0 * SR), len(x) // 4); L = int((b - a + fo) * SR); out = np.zeros(L + 2 * len(x)); r = np.linspace(0, 1, k); pos = -int((skip % (len(x) / SR)) * SR)
    y = x.copy(); y[:k] *= r; y[-k:] *= r[::-1]
    while pos < L:
        i = max(pos, 0); out[i:pos + len(y)] += y[i - pos:]; pos += len(y) - k
    put(A if bus is None else bus, out[:L], a, g, fi, fo)
def rng(n, m=None): i = [k for k, s in enumerate(SHOTS) if s[1] == n][0]; j = [k for k, s in enumerate(SHOTS) if s[1] == (m or n)][0]; return SHOTS[i][0], (SHOTS[j + 1][0] if j + 1 < len(SHOTS) else anim.TEST_END)
def at(n): return rng(n)[0]
ev = lambda k: [t for n, t in EV if n == k]


# ---------------------------------------------------------------- the places
PLACE = dict(shop='A01 A02 A03 A04 A05 A06 A07 G15 G17 G18 G19', holes='H28 H29 H30 H31', ware='B01 B02 B03 B04 B07 B08 B09 B10 B11 B12 B13 B14', street='C01 C04 C05 C06 C07 C08 C09 C11 C13 C14 C18 C19 C20',
             lake='C22 E13 E14 F05', under='C23 C24', steel='A09 A11 D02 D05 D07 D08 D09 D11 D12 E06 I01 I02 I03 I05 I07', jungle='E10 E11', sky='E07 E12', hangar='F02 F03 F04 F06 F07 F08 F09 F10 F11 F12 F13 F14 F15 F16 F17 F18 F19 F20 F21 F22 F23 F24 F25',
             office='G01 G02 G03 G04 G05 G06 G14 G16 G20 F27', corr='H01 H03 H04 H05 H06 H07 H08 H09 H12 H13 H14 H16 H17 H18 H19 H20 H21 H22', store='H02 H10 H11', night='H15 H23 H24 H25 H26 H27')
BED = dict(shop=[('amb_room', -15), ('crickets', -27)], holes=[('crickets', -20), ('wind', -17)], ware=[('amb_room', -14)], street=[('traffic', -15)], lake=[('sea', -16)], under=[('underwater', -9)], steel=[('amb_facility', -16)],
           jungle=[('jungle', -11)], sky=[('polar', -13)], hangar=[('amb_facility', -18)], office=[('amb_room', -15), ('clock', -21)], corr=[('amb_facility', -17), ('gen_hum', -26)], store=[('amb_facility', -17)], night=[('amb_facility', -20), ('wind', -21)], paper=[('amb_room', -14)])
WHERE = {s: p for p, l in PLACE.items() for s in l.split()}


def beds():
    runs = []
    for i, (t, n) in enumerate(SHOTS):
        if n in ('BLK', 'RULE', 'TAIL'): continue
        p = WHERE.get(n, 'paper'); e = SHOTS[i + 1][0]
        if runs and runs[-1][0] == p: runs[-1][2] = e
        else: runs.append([p, t, e])
    for p, a, b in runs: [bed(n, a, b, g, skip=a) for n, g in BED[p]]
    m = lambda n, a, b, g, fi=1.2, fo=.8, skip=0: bed(n, a, b, g, fi, fo, skip=skip)      # music: one thread under each stretch of story
    m('strings_dark', .2, 13.1, -12); m('heartbeat', 11.4, 13.1, -8, .3, .05); m('music_tense', 16.1, E_('c0p3'), -13, .6, .4)
    m('music_tense', at('B08') + 1.5, anim.ROOF, -15, 2, .05); m('music_tense', at('B17'), at('CH2'), -15)
    m('music_fast', at('C01') + 1.2, at('C14') + .05, -14, .5, .1); m('strings_dark', at('C14') + 1, at('C18'), -14); m('music_fast', at('C18'), anim.LK, -15, .5, .06)
    m('music_tense', at('D01') + .5, at('D09'), -16); m('strings_dark', at('D10') + 1, at('CH4'), -13)
    m('music_tense', at('E03'), at('E09') + .6, -17); m('perc', anim.BM + .02, anim.LK2, -13, .1, .1); m('strings_dark', at('E14'), at('CH5'), -14)
    m('music_tense', at('F06'), anim.CK5, -15, 1.5, .05); m('music_fast', anim.CK5 + .8, anim.POOL, -14, .4, .06); m('strings_dark', at('F24'), at('CH6'), -14)
    m('music_tense', at('G02'), anim.AIR, -16); m('music_tense', at('G07') + .5, anim.NL, -15); m('heartbeat', at('G15'), anim.SNAP, -10, 1.5, .02); m('strings_dark', at('G12'), anim.SNAP, -12, 2, .02)
    m('perc', at('H01'), at('H04') + .5, -12, .1, .8); m('music_fast', at('H05'), at('H13'), -14, 1, .6); m('strings_dark', at('H14'), anim.OPN, -12); m('heartbeat', at('H17'), anim.OPN, -9, 1.5, .03)
    m('strings_dark', at('H25'), at('H31') + 3, -15, 2, 2); m('music_tense', at('I00') + .5, at('I07') + 1, -15)
    for t, n in SHOTS:
        if n.startswith('CH'): a, b = rng(n); bed('amb_drone', a, b, -11, .1, .4); fx('hit_whoosh', a - .1, -1, 1.6, .7); hit('boom', a + .28, 2, 1.4, .7)
    a, b = rng('RULE'); bed('amb_drone', a + .5, b, -10); a, b = rng('TAIL'); bed('amb_room', a, b, -14, .5, 3); bed('amb_drone', a, b, -16, 1, 4); bed('wind', a, b, -22, 2, 4)


BALL = {'ball1': .09, 'ball2': .10, 'ball3': .10}
def tok(t, g, k=0, rate=1.0, low=-8, lp=0):
    n = list(BALL)[k % 3]; fx(n, t - .015 / rate, g, .34, .12, .001, BALL[n], rate, lp)
    if low is not None: fx('boom', t, g + low, .5, .35)


def effects():
    ts = sorted([(t, n) for n, t in EV if n in ('tok1', 'tok2', 'tok3')]); last = -9
    for i, (t, n) in enumerate(ts):                                     # every bounce: harder and higher the closer it follows the last one
        gap = t - last; last = t; tok(t, {'tok1': 1, 'tok2': 3, 'tok3': 3.5}[n] - (2 if gap < .12 else 0), i, 1 + max(0, .4 - gap) * .9, -6 if gap > .3 else None)
        if n == 'tok3' and gap > .25: fx('swoosh', t + .02 - .45, -5)
    for i, t in enumerate(ev('tok_far')): tok(t, 3, i, .85, None, 9); fx('boom', t, -5, .8, .6)
    for i, t in enumerate(ev('dent')): n = ('dent1', 'dent2', 'dent3')[i % 3]; hit(n, t, 3.5, .8, .4, rate=.9 + .1 * (i % 3)); fx('boom', t, -2, .5, .35)
    for i, t in enumerate(ev('tock')): tok(t, -1 - i * 2, 2, .9, None)
    for t in ev('tick'):
        if 403 < t < 407: tok(t, 2, int(t * 7), 1.2 + (t - 403) * .12, None)
        elif 100 < t < 104: hit('chess', t, -3, .12, .05)
        else: hit('marker', t + .05, -2, .5)
    for t in ev('step'): hit('run_grass' if t < 300 else 'run_concrete', t, -1, .22, .08)
    for t in ev('ring'): fx('phone', t - .1, 1 if t < 2 else 2, .85, .15, .01, .18)
    for t in ev('stamp'): hit('stamp', t + .08, 4.5); hit('boom', t + .12, 3, 1.2, .6)
    for t in ev('boom'): hit('boom', t + .05, 4, 1.4, .7); fx('hit_whoosh', t - .3, -5, 1.0, .4)
    for t in ev('thud'): hit('body_fall', t + .05, 1, .9, .4); hit('boom', t + .05, 0, 1, .5)
    for t in ev('slam'): hit('blast_door' if t > 100 else 'door_slam', t + .03, 1 if 100 < t < 300 else 5, 1.6, .8, rate=1 if t > 100 else .8); hit('boom', t + .05, 3, 1.6, .9); hit('metal_hit', t + .02, 0, .5)
    for t in ev('clamp') + ev('clang'): hit('dent3', t, 2, .9, .3, rate=.85); hit('lever', t + .03, 2, .7, .3)
    for t in ev('type'): hit('typewriter', t + .03, -1, .5, .1); ul_(t + .1)
    for t in ev('scratch'): ul_(t)
    for t in ev('beep'): hit('beep', t + .02, 1, .4, .1)
    for t in ev('zip'): fx('swoosh', t - .42, 3); hit('ricochet', t + .02, -1, .5, .3)
    for t in ev('sand'): fx('sandfall', t - .1, 2, 2.2, .8, .02, .55); hit('body_fall', t + .1, 1, .8, .4)
    for t in ev('paper'): hit('page', t + .02, 3); hit('paper', t, -3, .5, .2, 6)
    for t in ev('rustle'): fx('paper', t - .3, 0, 1.6, .4, .05, 2.9)
    for t in ev('tip'): fx('glove' if 'glove' in _c else 'creak_metal', t - .1, -9, .5, .2); hit('chess', t, 1, .15, .08)
    one = lambda k: ev(k)[0]
    # cold open
    fx('riser', 13.12 - 2.64, 2, 2.72, .05); hit('hit_whoosh', 13.15, 3, 1.2, .6); hit('hit_whoosh', T('This', 26.6) + .1, -6, 1, .5); ul_(anim.tw('exactly', 25))
    # 1
    fx('laugh', one('laugh') - .1, 1, 2.5, .3); fx('laugh', one('laugh') + 2.0, 0, 2.5, .3)
    r = anim.ROOF; fx('whoosh', r - .95, 3); hit('roof', r + .05, 5.5, 2.6, 1.0); fx('explosion', r, 1, 1.6, 1.0); hit('boom', r + .05, 6, 1.6, .9); fx('gasp', r + 1.1, -2)
    hit('hit_whoosh', ev('whoosh')[0] + .5, 1, 1.4, .7); ul_(at('B19') + 2.6); hit('chess', at('B07') + .1, -4, .15); ul_(at('B16') + .2, 2.2)
    # 2
    g = one('glass'); hit('glass', g, 6, 1.8, .7); hit('dent2', g, 3, .8); fx('car_alarm', g + .45, -2, 3.2, 1.0); fx('car_alarm', at('C06'), -14, 5.0, 1.5, .1, 3)
    for t in (anim.RD, anim.WL, anim.RA): fx('rock_crack', t, 2, .7, .4, .003, 2.6); hit('explosion', t, 0, .7, .4)
    hit('roof', anim.RF, 4, 1.0, .5); fx('rock_crack', anim.RF, 0, .6, .4, .003, 2.6); fx('gasp', anim.CT + .15, -1); hit('body_fall', anim.HR + .1, 3, .8); hit('body_fall', anim.Z3 + .1, 2, .8)
    fx('chalk', one('chalk') - .1, 5, 1.3, .3, .01, 0); hit('boom', one('chalk') + .1, 4, 1.4, .8); ul_(at('C02') + .8); ul_(anim.DP + .2, .6)
    for t in ev('splash'): hit('splash', t + .03, 6, 1.9, .6); hit('boom', t + .05, 3, 1, .6)
    fx('bubble', at('C23') + .1, 0, 3.0, .8, .1); hit('body_fall', one('thud_soft'), 1, 1.2, .7, lp=24); hit('boom', one('thud_soft'), -1, 1.2, .8)
    # 3
    bed('gen_hum', at('D05'), at('D06'), -16, bus=FX); fx('chains', one('crank') - .3, 0, 2.6, .5, .05, 1.0)
    for t in ev('goo'): fx('squish', t - .2, 2, 2.6, .8, .1, 25.8); fx('bubble', t, 0, 1.8, .5)
    fx('robot', anim.OUT - .5, -2, .9, .2); fx('breath', at('D08'), -9, 3.0, .8)
    # 4
    fx('swoosh', one('whoosh') if 0 else ev('whoosh')[1] - .4, 2); hit('polar', ev('whoosh')[1] + 1, -6, 2, .8); b = one('boom_big')
    [hit('beep', anim.MF + .02 + i * .27, 2, .2, .05, rate=1 + i * .06) for i in range(6)]; fx('riser2', b - 1.55, 0, 1.6, .03, .1, 5.5)
    fx('explosion', b, 7, 2.9, 1.2); hit('boom', b + .03, 7, 2.0, 1.2); hit('thunder_clap', b + .05, 2, 2.4, 1.2); fx('whoosh', b + .1, 3); tok(b, 5, 1)
    fx('riser2', anim.LK2 - 1.3, -1, 1.32, .04, .2, 5.7); hit('splash', one('splash_big') + .03, 7, 2, .8); hit('explosion', one('splash_big') + .02, 3, 1.4, .8); hit('boom', one('splash_big') + .04, 5, 1.6, 1)
    fx('ice_crack2', anim.SF, 5, .9, .4, .003, 4.4); hit('boom', anim.SF + .03, 3, 1, .6); hit('beep_ok', one('ding') + .02, 2); ul_(anim.T('ideas', 252.9), .6)
    fx('quill', at('E17') + 2.7, 0, 1.4, .3, .02, 1)
    # 5
    hit('splash', one('splash_far') + .05, 0, 1.8, .8); fx('riser', one('hum') - .9, 1, 2.7, .03, .1); bed('gen_hum', one('hum'), anim.CK5, -4, 1.2, .02, bus=FX)
    c = anim.CK5; fx('ice_crack2', c, 5, .8, .3, .003, 4.4); hit('dent1', c, 5); hit('boom', c + .03, 5, 1.2, .8); fx('swoosh', at('F09') + .9, 1); fx('gasp', at('F10') + .1, -1)
    fx('laugh_man', one('laugh_man') - .7, 1, 3.1, .5, .05, 1.0); fx('whistle', one('whistle'), -4, 5.0, 1.0, .05, .1); fx('whistle', one('whistle') + 5.0, -13, 4.0, 1.5, .4, 0, 1.0, 12); fx('quill', one('write') - .05, 4, 1.4, .3, .01, 1)
    fx('run_concrete', at('F23'), -9, 1.5, .4, .1, 4)
    # 6
    fx('page', at('G04') + .6, -2, rate=.7); fx('swoosh', at('G04') + 1.2, -9, rate=.6); fx('swoosh', at('G04') + 2.4, -9, rate=.6); fx('polar', one('wind') - .2, -1, 3.6, .8, .5, 2)
    fx('riser2', anim.NL - 4.6, -3, 4.62, .05, .8, 2.46); ul_(at('G12'), .7); hit('lever', one('click'), 1, .3, .1)
    s = anim.SNAP; fx('riser2', s - 3.6, 3, 3.6, .02, .5, 3.45); hit('whip', s, 2, .6, .3); hit('dent2', s, 1, 1.4, .8); hit('boom', s + .02, 2, 1.0, .6); hit('glass', s + .02, 2, .7, .3)
    bed('ring', one('linehum'), at('G24'), -5, .05, .1, bus=FX, skip=12)
    # 7
    bed('alarm', at('H01'), at('H02'), -3, .02, .15, bus=FX); bed('alarm', at('H03'), at('H05'), -17, .1, .8, bus=FX); p = anim.PCH
    fx('rock_crack', p, 4, 1.8, .8, .003, 2.6); hit('explosion', p + .02, 6, 1.6, .8); hit('boom', p + .03, 6, 1.4, .9)
    fx('breath', at('H06'), -8, 2.4, .6); fx('breath', at('H19'), -7, 2.4, .6); fx('wind', at('H15'), -3, 2.6, .8, .5)
    fx('riser2', anim.OPN - 5.6, 0, 5.62, .04, 1.2, 1.46); hit('creak_metal', one('creak') + .1, 4, .7, .3); o = E_('c7p5'); hit('blast_door', o + .03, 5, 1.2, .5); hit('boom', o + .05, 4, 1.0, .6); hit('body_fall', o + .33, 4, .6, .3)
    z = one('zip_big') + .64; fx('swoosh', z - .5, 7); hit('ricochet', z + .02, 5, 1.7, .8); hit('whip', z, 6, .6, .3); hit('boom', z + .03, 6, 1.6, 1.0); fx('breath', at('H23') + .2, -4, 3.6, 1.0)
    hit('creak_metal', ev('creak')[1] + .4, 0, 1.6, .5); fx('door_creak', at('H29') + 1.2, -8, 1.0, .5, rate=.7); hit('chess', at('H28') + 1.0, -2, .15)
    # the end
    hit('lever', at('I03') + .1, 0, .6, .2); hit('drop', one('drip') + .06, 6, .5, .3, 2.4); fx('hit_whoosh', anim.RULE_T - .35, 0, 1.4, .6)


def ul_(t, d=.45): fx('quill', t, 1, d, .1, .01, 1.0)


SILENCE = [(anim.SNAP + .55, 403.3, -14), (rng('BLK')[0], anim.RULE_T - .33, -26)]
QUIET = [(anim.ROOF + .9, anim.ROOF + 1.6), (anim.OPN + 1.0, ev('zip_big')[0] + .45), (at('H23'), at('H24'))]


BIG = sorted(t for n, t in EV if n in ('crash', 'boom_big', 'splash', 'splash_big', 'slam', 'glass', 'crack', 'stamp', 'boom', 'zip', 'clamp', 'clang', 'chalk'))      # the main hits: these may come as loud as the word they land on
WORDS = json.load(open(os.path.join(HERE_, 'voice', 'words_en.json'), encoding='utf-8'))
def under_words(F, clear=4.5, big=-1.0):
    """a gain for the effects: under each word they stay this far below that word; between words they are free"""
    h = SR // 200; k = N // h; e = np.sqrt(np.maximum(0, uniform_filter1d((F[:k * h].reshape(k, h) ** 2).mean(1), 9))) + 1e-9; g = np.ones(k)
    for w in WORDS:
        a, b = int(w[1] * SR), max(int(w[2] * SR), int(w[1] * SR) + 4800); seg = V[a:b]; act = seg[np.abs(seg) > np.abs(seg).max() * .05] if len(seg) else seg; lv = max(np.sqrt(np.mean(seg ** 2)) if len(seg) else 0, db(-27))
        c = big if any(t - .05 < w[2] and t + .5 > w[1] for t in BIG) else clear; c = 9.0 if 398.9 < w[1] < 402.2 or 470.9 < w[1] < 471.6 or 98.9 < w[1] < 99.2 else c; lv = max(lv, db(-20)) if c == big else lv; i, j = max(0, a // h - 4), min(k, b // h + 2); g[i:j] = np.minimum(g[i:j], np.minimum(1, lv * db(-c) / e[i:j]))
    g = uniform_filter1d(-maximum_filter1d(-g, 5), 7); return np.interp(np.arange(N), np.arange(k) * h + h / 2, g)


def mix():
    x = rd(os.path.join(HERE_, 'voice', 'preview_en.mp3'))[:N]; V[:len(x)] = x * VOICE / rms(x); beds(); effects()
    for a, b, g in SILENCE: i, j = int(a * SR), int(b * SR); A[i:j] *= db(g); FX[i:j] *= db(g)
    for a, b in QUIET: i, j = int(a * SR), int(b * SR); A[i:j] *= db(-10)
    e = uniform_filter1d(maximum_filter1d(np.abs(V), int(.05 * SR)), int(.2 * SR)); d = np.clip(e / (np.percentile(e, 90) * .4), 0, 1)
    for a, b in ((398.95, 399.7), (470.9, 471.7)): i, j = int(a * SR), int(b * SR); A[i:j] *= db(-7)
    f = np.tanh(FX * under_words(FX) / .95) * .95; b = A * (1 - .5 * d) * db(-1.5); m = V + f + b
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'alimiter=limit=0.89:level=disabled,loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', str(SR), MIX], input=m.tobytes(), check=True); print('mix', MIX); report(f, b)


def report(f, b):
    fr = SR // 10; k = N // fr; L = lambda x: 20 * np.log10(np.sqrt((x[:k * fr].reshape(k, fr) ** 2).mean(1)) + 1e-9); F, B, C = L(f), L(b), L(V); talk = C > -30
    print('beds against the voice (median): %.1f dB | loudest 1%% of effects %+.1f, loudest 5%% %+.1f | gaps with an effect near voice level: %.0f%%' % (np.median(B[talk]) - np.median(C[talk]), np.percentile(F, 99) + 17, np.percentile(F, 95) + 17, 100 * np.mean(F[~talk] > -26)))
    W = json.load(open(os.path.join(HERE_, 'voice', 'words_en.json'), encoding='utf-8')); low = []
    for w in W:
        i, j = int(w[1] * SR), max(int(w[2] * SR), int(w[1] * SR) + 2400); q = 20 * np.log10(np.sqrt(np.mean(V[i:j] ** 2) + 1e-12) / np.sqrt(np.mean((f + b)[i:j] ** 2) + 1e-12))
        if q < 3: low.append((w[0], round(w[1], 1), round(float(q), 1)))
    print(len(low), 'words of', len(W), 'under 3 dB clear:', low)
    hot = [(n, round(t, 1)) for n, t in EV if n in ('crash', 'boom_big', 'splash', 'splash_big', 'slam', 'glass', 'crack_big', 'door_open', 'zip_big', 'stamp', 'boom', 'crack')]; q = lambda t: 10 * np.log10(max((f[int(i * SR):int((i + .1) * SR)] ** 2).mean() for i in np.arange(t - .05, t + .7, .05)) + 1e-9) + 17; print('main hits over the voice (dB):', [(n, t, round(float(q(t + (.64 if n == 'zip_big' else 0))), 1)) for n, t in hot])
    print('time without any effect or word over 1.5 s:', [round(i / 10, 1) for i in range(k - 15) if np.all(F[i:i + 15] < -40) and np.all(C[i:i + 15] < -45) and (i == 0 or F[i - 1] >= -40 or C[i - 1] >= -45)])


if __name__ == '__main__':
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '20', '-preset', 'fast', '-maxrate', '16M', '-bufsize', '32M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', OUT], check=True); print('done', OUT)
