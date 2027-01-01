"""SCP-019 THE MONSTER POT (long-form): the sound mix and the final file.
    py post.py --mix            ->  mix_en.wav (about -16 LUFS) and a loudness report
    py post.py                  ->  mix, then scp019_en_1920x1080.mp4 from the rendered picture (scp019_full_narration.mp4)
Every effect is a real recording from Pixabay (sfx/picks.json), none made in code.
Loudness rules (LONGS_LESSONS.md): hits 1 to 6 dB OVER the voice in the gaps, at least 5 dB under it below words, beds about 18 dB under.
After "SCP-019" by Sophia Light, SCP Wiki, https://scpwiki.com/scp-019, CC BY-SA."""
import os, sys, json, subprocess
import numpy as np
from scipy.ndimage import uniform_filter1d, maximum_filter1d
import imageio_ffmpeg
HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE_, 'art'))
import anim
FF = imageio_ffmpeg.get_ffmpeg_exe(); SR = 48000; N = int(anim.TEST_END * SR); SHOTS = anim.SHOTS; EV = anim.EVENTS; T = anim.T; S_ = anim.S_; E_ = anim.E_
SFX = os.path.join(HERE_, 'sfx', 'raw'); MIX = os.path.join(HERE_, 'mix_en.wav'); PIC = os.path.join(HERE_, 'scp019_full_narration.mp4'); OUT = os.path.join(HERE_, 'scp019_en_1920x1080.mp4')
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
PLACE = dict(room='A02 A05 B02 B03 B06 B10 B11 B14 B15 B20 B21 C01 C05 C06 C07 C09 C13 C15 C23 C26 E04 E05 E12 E14 F15 F17 F18 G01 G02 G03 G07 G20 H04 H15 H16 H18 H21 I02 I03 I07 I08 I11', rim='A01 A09 H05 H06 H13', hole='A08 C11 C12 C14 C16 G14 G28 H08 H11 H14 H22',
             watch='B09 B12 B13 B16 D01 E10 E11 F02 F04 F07 F10 F11 F12 F22 F26 G06 G08 G15 G16 G30 H01 H02 H17 H24 H28 H30 I01', clock='A04 B01 B05 C10 F09 G05 G09 G10', face='A06 A10 A11 B08 B19 D02 D08 D20 E07 F13 F14 H23 H32 I04',
             pen='D03 D04 D05 D07 D12 D17', cam='E02 E03', tape='A12 D09 F24', vase='C19 C20 C24 C25 H12', agora='G24 G25 G26', shelf='F23')
BED = dict(room=[('amb_facility', -15), ('polar', -21)], rim=[('amb_facility', -18), ('dark_wind', -15)], hole=[('dark_wind', -11)], watch=[('amb_room', -14), ('gen_hum', -25)], clock=[('amb_facility', -17), ('clock', -12)], face=[('amb_drone', -14)],
           pen=[('amb_room', -14), ('hen2', -21)], cam=[('tape', -19), ('amb_facility', -18)], tape=[('tape', -14)], vase=[('wind', -13)], agora=[('amb_village', -12)], shelf=[('amb_room', -13)], paper=[('amb_room', -14)])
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
    m('strings_dark', .2, 12.7, -13); m('heartbeat', 10.9, 14.4, -10, .5, .05); m('music_tense', 14.7, 25.8, -13, .6, .3)
    m('music_tense', 31.9, 37.3, -17); m('music_tense', 41, HT1, -14, 1, .03); m('music_fast', 60.7, 75.9, -15, .5, .3)
    m('music_tense', 78.9, 98.9, -14, 1, .5); m('strings_dark', 107.8, 118.9, -13, 1, .05); m('strings_dark', 121.5, 124.3, -12, .5, .05); m('music_tense', 127.7, 140.1, -15, 1.5, .05); m('choir', 148.4, 154.4, -15, .6, 1)
    m('music_tense', 158.3, 170.2, -15); m('strings_dark', 171.6, 182, -16); m('music_tense', 189.3, 206, -15); m('strings_dark', 207.3, 217.9, -14, 1, .3)
    m('music_tense', 223.4, 233.2, -14, 1, .05); m('music_fast', 234, 258.6, -15, .5, .5); m('strings_dark', 259, 265.2, -13)
    m('music_tense', 268.9, 289.0, -16, 1, .05); m('strings_dark', 290.4, 300.5, -14, 1, .05); m('music_fast', 308.5, 320.3, -15, .4, .5); m('music_tense', 320.7, 333.3, -15, 1, .05); m('strings_dark', 334.5, 338.8, -12, .5, .2)
    m('music_tense', 342.3, 351.2, -16); m('heartbeat', 353.0, 358.7, -9, .3, .3); m('music_tense', 372.9, 391.6, -15, 1.5, .1); m('strings_dark', 393.4, 404.8, -13, .5, .6); m('heartbeat', 405.2, 407.6, -10, .4, .05)
    m('music_fast', 409.8, 421.2, -14, .2, .3); m('heartbeat', 421.6, 431.3, -10, .5, .5); m('strings_dark', 423.6, 434.3, -14, 1, .1); m('choir', 434.4, 438.3, -14, .5, .1); m('strings_dark', 439.4, 446.2, -12, .8, .05)
    m('perc', 455.0, 463.6, -12, .1, .8); m('strings_dark', 463.5, 475, -14, 1, .05); m('strings_dark', 476, 484.1, -14, .5, .05); m('music_tense', 485.7, 504, -15); m('strings_dark', 503.6, 511.5, -13, 1, .05)
    for t, n in SHOTS:
        if n.startswith('CH'): a, b = rng(n); bed('amb_drone', a, b, -11, .1, .4); fx('hit_whoosh', a - .1, -1, 1.6, .7); hit('boom', a + .28, 2, 1.4, .7)
    a, b = rng('RULE'); bed('amb_drone', a + .5, b, -10); a, b = rng('TAIL'); bed('amb_room', a, b, -14, .5, 3); bed('amb_drone', a, b, -16, 1, 4); bed('dark_wind', a, b, -19, 2, 4)


MUM = [(.2, 1.15), (1.95, .6), (3.15, .75), (4.9, .75), (6.8, .45), (8.6, .4), (10.2, .95)]                          # the spoken bits of the mumbling clip
def mumble(a, b, g, rate=1.0, k=0, lp=0, gap=.1):
    t = a
    while t < b: s, d = MUM[k % len(MUM)]; d = min(d, (b - t) * rate); fx('gibber1', t, g, d / rate, .08, .03, s, rate, lp); t += d / rate + gap; k += 1
def clack(t, g=0.0): hit('tick1', t, 3 + g, 1.3, .6, rate=.55); hit('dent3', t, 2 + g, .9, .5, rate=.6); hit('lever', t, 0 + g, .5, .2); hit('boom', t + .05, 3 + g, 1.4, .9); fx('strike2', t + .05, -5 + g, 2.0, 1.4, .003, 6.5, .8)
def scrape(t, g=0.0, d=1.1, ghost=False): fx('stone2', t - .1, 1 + g, d, .3, .05, .1, .75); hit('claw1', t + .3, 2 + g, .6, .2, 16); hit('chess', t + d - .1, 1 + g, .2, .1); [fx('gbreath2', t + .2, -6, 1.8, .8, .4)] if ghost else None
def growl(t, g=0.0, k=0, d=1.3): n = ('growl3', 'growl1', 'screech2')[k % 3]; fx(n, t, 3 + g, d, .4, .02, .1 if k % 3 else .05)
def fire(t, g=0.0, d=3.0):
    g -= 5.5
    fx('ignite', t - .44, 2 + g, 1.0, .3); fx('flame2', t - .18, 5 + g, 2.2, 1.0); fx('flame1', t - .05, 1 + g, d, 1.0, .05, .9); hit('boom', t + .05, 4 + g, 1.5, 1.0)
def flood(t, g=0.0, d=4.0):
    g -= 6.5
    fx('roar1', t, 3 + g, min(d, 4.9), 1.2, .02); fx('horde2', t, 2 + g, min(d, 6), 1.2, .05); fx('rumble2', t - .05, 4 + g, d, 1.5, .01); hit('boom', t + .05, 6 + g, 2, 1.2); fx('screech1', t + .1, -3 + g, min(d, 3), 1, .05, .4)


def effects():
    for i, t in enumerate(ev('clack')): clack(t, -2.5 if i in (0, 1) else -1)
    for t in ev('scrape'): scrape(t, 0 if t < 260 or t > 490 else -3, ghost=t > 250)
    for i, t in enumerate(ev('growl')): growl(t, 1, i)
    for i, t in enumerate(ev('pop')): hit('ceramic1', t + .01, (0 if t < 20 else -i % 7 * -.0 - (i - 10) % 7 * 1.6), .25, .1, 1.0, 1 + ((i - 10) % 7) * .07 if t > 20 else 1 + i * .05)
    for t in ev('stamp'): z = -2 if t > 511 else 0; hit('stamp', t + .08, 4.5 + z); hit('boom', t + .12, 3 + z, 1.2, .6)
    for t in ev('boom'): t += .85 if 393 < t < 394 else 0; hit('boom', t + .05, 4, 1.4, .7); fx('hit_whoosh', t - .3, -5, 1.0, .4)
    for t in ev('tick'): hit('tick1', t + .02, 1, .5, .2)
    for t in ev('thud'): hit('body_fall', t + .05, 2, .9, .4)
    for t in ev('button'): hit('button1', t + .01, 3, .5, .15); hit('lever', t + .02, 1, .5, .2)
    for i, t in enumerate(ev('pen')): fx('quill', t - .05, 1, .55 if 282 < t < 284 else .8, .12, .01, (1.0, 3.2, 5.6)[i % 3])
    for i, t in enumerate(ev('claw')): hit('claw2', t + .05, 3, .5, .15, .5, 1 + .07 * (i % 3)); hit('claw1', t + .05, 0, .4, .1, 16)
    for t in ev('clang'): hit('dent3', t, 5, 1.0, .5, rate=.85); hit('pipe_big', t, 2, 1.1, .5); hit('boom', t + .04, 2, 1, .6)
    for t in ev('dial'): hit('chess', t, 2, .2, .1); hit('switch_off', t + .03, 2, .3, .1)
    for t in ev('cluck'): fx('hen1', t - .2, 1, 1.0, .1, .01, .05)
    for t in ev('tapeclick'): hit('tapebtn', t + .03, 4, .4, .1); fx('tape', t + .1, -9, 2.5, 1)
    for i, t in enumerate(ev('breath')): fx('gbreath', t - .1, 1, 2.2, 1.2, .2, .2)
    for t in ev('ticks'): [hit('tick1', t + i * .11, -1, .1, .04) for i in range(9)]
    for t in ev('type'): hit('typewriter', t + .03, 1, .5, .1)
    for t in ev('tick_far'): hit('tick1', t, -9, .6, .3, rate=.7)
    one = lambda k: ev(k)[0]; u = ul_
    # cold open
    fx('door_creak2', .05, -1, 1.5, .5); fx('breath', 1.6, -8, 2.4, .5, .1, 1.0); mumble(14.6, 18.2, -3, .9); mumble(16.4, 18.3, -8, 1.15, 3); fx('whisper', 21.0, -4, 2.4, .8); fx('riser', 20.9, -2, 2.64, .1); fx('tapebtn', 17.7, 3, .9, .1, .01, .45)
    hit('tapebtn', 18.35, 3, .4, .1); fx('rewind', 18.5, -5, 1.7, .3, .05, 4)
    # 1
    hit('hit_whoosh', HT1 - .15, 0, 1, .4); hit('glasshit', HT1, 2, 1.2, .5); hit('glasscrack', HT1 + .03, 1, 1.2, .5); hit('bang1', HT1, 2, .7, .3); hit('boom', HT1 + .03, 2, 1.3, .8); fx('screech2', HT1 + .1, 2, 1.0, .4, .01, .2); fx('swoosh', 48.6, 0)
    hit('ceramic1', 51.7, -2, .3, .1); w = one('fire'); fire(w, 3, 3.0); fx('screech2', w + .15, 0, 1.2, .5); fx('steam', 55.2, -9, 1.6, .8, .3)
    hit('beep', 57.8, 0, .25, .1); hit('beep', 58.32, -2, .25, .1); hit('beep', 59.32, -4, .25, .1); hit('beep', 60.3, -4, .25, .1); hit('glasshit', 64.3, -4, .5, .2); fx('flame1', 63.15, -6, 1.3, .5, .1, 1)
    s = one('shot'); hit('gunshot', s, 3.5, 1.6, .8); hit('body_fall', s + .15, 1, .7, .3); hit('chess', 70.9, 1, .15); growl(74.3, 1, 0, 1.4)
    # 2
    fx('swoosh', 78.4, -1); fx('swoosh', 83.5, -3); hit('ceramic2', 78.95, 0, .8, .4, 5); u(85.0); u(89.9); fx('grind', 93.5, 0, .9, .2, .05, 2.5); fx('furnace', 95.6, -3, 1.5, .4, .2); fx('polar', 97.0, -2, 1.8, .6, .2, 3); [hit('ceramic1', x, -1, .2, .1) for x in (92.7, 94.8, 97.2, 98.4)]
    fx('steam', 99.2, -10, 1.4, .5, .1); fx('grind', one('grind'), 3, 1.5, .3, .05, 3); hit('creak_metal', one('grind') + .1, 1, 1, .4); growl(115.5, 0, 0, 1.2); fx('horde2', 115.4, -2, 3.4, .2, .4); flood(one('flood'), 3, 1.9)
    c = one('coin'); fx('coin2', 119.9, 1, 1.5, .2, .01, .15); hit('coin1', c + .5, -1, .9, .5, rate=.8); fx('dark_wind', 121.3, 2, 2.9, .1, .5, 3); fx('riser', 121.66, 0, 2.66, .03, .1); hit('rumble1', one('boom'), 3, 3, 1.8)
    hit('ceramic1', one('lid'), 3, .6, .3, rate=.8); fx('stone2', 131.9, 0, .6, .1, .05, .1); fx('bats', one('swarm'), 3, 4.8, 1.5, .1, 10.6); fx('wings_many', 132.6, 3, 2.2, .6); fx('whisper', 134, -3, 3, 1); fx('bats', 148.35, 1, 2.1, .6, .1, 14)
    hit('swoosh', 137.65, -1, .5); u(145.9, .3); fx('chime2', HOP - 1.9, 2, 4.4, 1.8); hit('chime1', HOP + .35, 2, 2.4, 1.2)
    # 3
    fx('cloth_fold', 157.0, 0, .6, .1); g = one('cage'); fx('chains', g - .4, 2, 1.0, .2, .02, 4.6); hit('blast_door', g + .02, 5, 1.2, .6, 1); hit('clatter', g + .05, 3, 1.2, .5); hit('boom', g + .04, 3, 1, .6); growl(161.6, -2, 0, .9); fx('drop', 163.6, -2, 1.2, .3)
    mumble(170.3, 177.0, -2, .95, 2); mumble(178, 181.9, -9, 1, 5, 6); hit('tapebtn', 178.0, 1, .4); u(183.3, .3); fx('parrot1', one('parrot') - .1, 3, 1.5, .2, .01, 2.0); hit('parrot2', 185.0 + 1.6, 1, .5)
    mumble(186.9, 188.1, -4, .9, 1); fx('bones1', one('bones') - .2, 2, 1.7, .2, .01, 0); fx('breath', 195.0, -2, 2.0, .6, .1, 1.0); fx('acid', 197.2, -2, 1.4, .4); hit('switch_off', 197.95, 2, .3); hit('hit_whoosh', 205.1, -3, .8, .4); u(211.4); u(212.4); fx('riser', 215.4, -2, 2.6, .05, .1); fx('whisper', 216.4, -1, 1.6, .2)
    # 4
    [hit('beep', x, -3, .2, .1) for x in (223.5, 224.5, 225.6)]; fx('gbreath', 225.5, -1, 1.7, .6, .2, .1); growl(231.2, -1, 0, 1.2); f = ev('fire'); fire(f[1], 4, 2.4); growl(235.0, 0, 1, 1.6); hit('run_concrete', 235.6, -2, 1.4, .4); u(238.5); u(239.2)
    fx('fire', 240.35, -4, 1.7, .5, .1, 1); mumble(240.5, 241.9, -2, .85, 4); fx('acid', one('bubbles') - .1, 4, 2.2, .5); fx('bubble', 244.5, 2, 1.6, .5); u(247.7, .3); fx('flame1', 251.9, -5, 2.3, .6, .2, 1)
    for t in ev('button'): fx('flame2', t + .05, 0, .5, .2) if t > 200 else None
    fx('furnace', 256.4, 0, 2.2, .5, .1); scrape(256.9, 0, .9); u(259.2); mumble(262.9, 265.3, 0, .9, 0)
    # 5
    hit('door_creak', 269.9, -4, .9); fx('steps2', 270.0, 0, 1.6, .4, .05, 5.6); hit('tapebtn', 279.0, 1, .4); hit('ceramic1', 281.9, -1, .3); hit('mic1', 295.9, -7, .7, .4); mumble(297.3, 300.6, -1, .85, 2); fx('gibber2', 300.45, 1, .7, .2, .02, .15, .8)
    hit('boom', PEN + .05, 4, 1.4, .8); u(305.0, 1.1); hit('hit_whoosh', 307.3, 0, 1, .5); [fx('gbreath2', x, -4, 1.6, .6, .3) for x in (308.9, 311.0)]; u(312.9, .4)
    [hit('ceramic1', 315.1 + i * .085, -3, .15, .05, rate=1 + i * .01) for i in range(19)]; hit('boom', 315.9, 2, 1.2, .7); fx('steps2', 320.6, -3, 1, .3, .05, 5.6); fx('grind', 321.2, -3, .6, .1, .05, 2); hit('body_fall', one('box') + .15, 1, .6, .3); fx('rewind', 323.4, 1, .75, .05, .02, 4.5)
    hit('boom', T('Ninety', 324.1) + .05, 2, 1.2, .7); hit('beep_ok', one('ding') + .05, 2, .8); hit('hit_whoosh', one('ding'), -2, .8, .4); hit('cloth_fold', 331.9, 1, .4); fx('whisper', 333.3, -2, 3, .8); mumble(333.4, 335.2, -4, .9, 1); hit('boom', 337.0, 5, 1.6, .9); fx('riser', 334.2, -2, 2.66, .05, .1)
    # 6
    fx('gbreath2', 341, -3, 1.4, .6, .3); mumble(343.6, 345, -5, .9, 1, 8); fx('whisper', 348.6, 0, 1.3, .5, .05, .3); hit('boom', T('One', 350.7) + .05, 2, 1.0, .6)
    fx('swoosh', 355.1, -6, rate=.6); fx('laugh_man', 362.7, -1, 1.7, .3, .05, 1.2); fx('gasp', 364.7, -6); hit('bang1', 371.95, 0, .8, .3); hit('tapebtn', 373.2, 2, .4); fx('tape', 373.3, -9, 2, .6)
    [hit('tapebtn', 375.35 + i * .32, -1, .25, .05) for i in range(8)]; fx('bones1', 383.7, -2, 1.5, .3); fx('gbreath', 385.3, -1, 2.4, 1, .3, .2); fx('horde2', 391.6, -4, 1.7, .05, .4); hit('hit_whoosh', 394.25, 1, 1.0, .5)
    fx('footsteps_sand', one('steps'), 2, 1.5, .3, .02, .4); hit('creak_metal', 397.2, -6, .8, .4); fx('whisper', 397, -2, 2.0, .3); w = ev('whoosh'); fx('whoosh', w[0] - 1.0, 3); hit('boom', w[0] + .1, 1, 1.2, .7); hit('ceramic1', w[0] + .5, 1, .3)
    hit('boom', one('hit') + .08, 5, 1.4, .8); fx('hit_whoosh', one('hit') - .3, -2, 1.1, .5)
    # 7
    fx('door_creak2', 410.1, -3, 1.4, .4); fx('mic1', one('feedback') - .3, 6, 2.3, .8, .02); hit('bang1', one('feedback'), 4, .5); fx('breath', 420, -5, 1.6, .4, .1, 1); fx('dark_wind', 423.5, -1, 2.3, .6, .3, 4); hit('switch_off', 419.95, 1, .3); hit('hit_whoosh', 423.9, -3, 1, .5); hit('page', 425.75, 2)
    c = ev('chime')[1]; fx('chime2', c - .5, 3, 4.2, 1.5, .5, 1.4); hit('chime1', c + .3, 1, 2.6, 1.4); fx('chime2', 439.3, -3, 4.8, 1.5, .6); fx('riser2', 446.25 - 7.05, -3, 7.08, .04, 2)
    hit('door_creak', 445.2, 3, .9, .2); hit('creak_metal', 445.0, 3, 1.3, .3); fx('ladder1', 445.1, 1, 1.5, .3, .01, .3); fx('whoosh', w[1] - .9, 4); hit('boom', w[1] + .05, 5, 1.6, 1); r = one('torch'); hit('dent1', r, 2, .6, .3); hit('clatter', r + .25, 2, 1.0, .5)
    q = one('rumble'); fx('rumble2', q, 3, 4.6, .3, 1.0, .1); hit('rumble1', q + .05, 1, 4, 1.5); fx('ceramic2', q + .3, -3, 3.2, .4, .2, 3); hit('rumble1', FL2 + .05, 3, 1.5, .5); flood(454.98, 5, 7.0); fx('ladder1', 455.6, 3, 2.6, .6, .01, .4)
    fx('horde1', 455.6, 0, 6.2, 1.5, .3, 50); [hit('bang1', 461.3 + i * .37, 2 - i * .5, .5, .2) for i in range(6)]; growl(459.2, 1, 1, 1.8)
    fx('horde1', 468.5, 0, 6.5, .04, 1.2, 30, 1, 40); z = one('switch'); hit('lever', z + .02, 5, .5, .2); hit('switch_off', z, 5, .3); fx('mic1', z + .05, -5, .6, .3, .01, .2); fx('horde1', z + .1, -11, 9.0, .1, .05, 40); hit('boom', T('Twenty', 475.6) + .1, 5, 1.6, .9)
    hit('boom', 481.15, 3, 1.4, .8); fx('riser', 481.45, 0, 2.66, .03, .2)
    # the end
    fire(ev('fire')[3], -1, .9); mumble(489.75, 491, -1, .9, 0); hit('claw1', 493.5, -3, .4, .1, 16); hit('boom', 500.6, 2, 1.2, .7); fx('swoosh', 503.0, -3); hit('boom', 505.6, 1, 1.2, .8); fx('breath', 506.9, -8, 2.0, .6, .1, 1)
    l = one('ladder'); fx('ladder1', l - .65, 2, 1.6, .6); hit('creak_metal', l + .2, -2, .6, .3); fx('hit_whoosh', anim.RULE_T - .35, 0, 1.4, .6)


HT1, HOP, PEN, FL2 = anim.HT1, anim.HOP, anim.PEN, anim.FL2
def ul_(t, d=.45): fx('quill', t, 1, d, .1, .01, 1.0)
def chorus():
    """the twenty million: the same voice many times over, each copy a little higher or lower and a little late"""
    a, b = 475.6, 484.6; g = np.random.default_rng(4); src = V[int(a * SR):int(b * SR)]; out = np.zeros(N)
    for i, r in enumerate((.84, .89, .93, .96, 1.04, 1.08, 1.13, 1.2, .8, 1.01)):
        y = np.frombuffer(subprocess.run([FF, '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'asetrate={int(SR * r)},aresample={SR},atempo={1 / r:.5f}', '-f', 'f64le', '-'], input=src.tobytes(), capture_output=True, check=True).stdout); put(out, y, a + g.uniform(.01, .11) + (.18 if i > 6 else 0), -9 - 1.5 * (i > 6))
    return out


SILENCE = [(448.95, 450.4, -16), (351.3, 352.28, -8), (rng('BLK')[0], anim.RULE_T - .33, -26)]
QUIET = [(353.3, 358.7), (461.9, 463.5), (465.5, 468.4)]
BIG = sorted(t for n, t in EV if n in ('clack', 'glass_hit', 'fire', 'shot', 'flood', 'stamp', 'boom', 'clang', 'cage', 'feedback', 'hit', 'rumble', 'switch'))      # the main hits: these may come as loud as the word they land on
WORDS = json.load(open(os.path.join(HERE_, 'voice', 'words_en.json'), encoding='utf-8'))
def under_words(F, clear=4.5, big=1.5):
    """a gain for the effects: under each word they stay this far below that word; between words they are free"""
    h = SR // 200; k = N // h; e = np.sqrt(np.maximum(0, uniform_filter1d((F[:k * h].reshape(k, h) ** 2).mean(1), 9))) + 1e-9; g = np.ones(k)
    for w in WORDS:
        a, b = int(w[1] * SR), max(int(w[2] * SR), int(w[1] * SR) + 4800); seg = V[a:b]; act = seg[np.abs(seg) > np.abs(seg).max() * .05] if len(seg) else seg; lv = max(np.sqrt(np.mean(seg ** 2)) if len(seg) else 0, db(-27))
        c = big if any(t - .05 < w[2] and t + .3 > w[1] for t in BIG) else clear; c = 6.0 if w[0].strip('.,!?').lower() in ('flood', 'hope', 'empty', 'pente', 'hen', 'over', "o'clock") or 393.1 < w[1] < 394 or 333.4 < w[1] < 335.2 or 181 < w[1] < 182 or 18.8 < w[1] < 19.3 or 161.4 < w[1] < 161.6 or 78.6 < w[1] < 79 or 87.7 < w[1] < 88 or 86.2 < w[1] < 86.5 else c; lv = max(lv, db(-20)) if c == big else lv; i, j = max(0, a // h - 4), min(k, b // h + 2); g[i:j] = np.minimum(g[i:j], np.minimum(1, lv * db(-c) / e[i:j]))
    g = uniform_filter1d(-maximum_filter1d(-g, 5), 7); return np.interp(np.arange(N), np.arange(k) * h + h / 2, g)


def mix():
    x = rd(os.path.join(HERE_, 'voice', 'preview_en.mp3'))[:N]; V[:len(x)] = x * VOICE / rms(x); beds(); effects()
    for a, b, g in SILENCE: i, j = int(a * SR), int(b * SR); A[i:j] *= db(g); FX[i:j] *= db(g)
    for a, b in QUIET: i, j = int(a * SR), int(b * SR); A[i:j] *= db(-10)
    e = uniform_filter1d(maximum_filter1d(np.abs(V), int(.05 * SR)), int(.2 * SR)); d = np.clip(e / (np.percentile(e, 90) * .4), 0, 1)
    f = np.tanh(FX * under_words(FX) / .95) * .95; b = A * (1 - .5 * d) * db(-1.5); m = V + chorus() + f + b
    subprocess.run([FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'alimiter=limit=0.89:level=disabled,loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', str(SR), MIX], input=m.tobytes(), check=True); print('mix', MIX); report(f, b)


def report(f, b):
    fr = SR // 10; k = N // fr; L = lambda x: 20 * np.log10(np.sqrt((x[:k * fr].reshape(k, fr) ** 2).mean(1)) + 1e-9); F, B, C = L(f), L(b), L(V); talk = C > -30
    print('beds against the voice (median): %.1f dB | loudest 1%% of effects %+.1f, loudest 5%% %+.1f | gaps with an effect near voice level: %.0f%%' % (np.median(B[talk]) - np.median(C[talk]), np.percentile(F, 99) + 17, np.percentile(F, 95) + 17, 100 * np.mean(F[~talk] > -26)))
    W = json.load(open(os.path.join(HERE_, 'voice', 'words_en.json'), encoding='utf-8')); low = []
    for w in W:
        i, j = int(w[1] * SR), max(int(w[2] * SR), int(w[1] * SR) + 2400); q = 20 * np.log10(np.sqrt(np.mean(V[i:j] ** 2) + 1e-12) / np.sqrt(np.mean((f + b)[i:j] ** 2) + 1e-12))
        if q < 3: low.append((w[0], round(w[1], 1), round(float(q), 1)))
    print(len(low), 'words of', len(W), 'under 3 dB clear:', low)
    hot = [(n, round(t, 1)) for n, t in EV if t in BIG]; q = lambda t: 10 * np.log10(max((f[int(i * SR):int((i + .1) * SR)] ** 2).mean() for i in np.arange(t - .05, t + .7, .05)) + 1e-9) + 17; print('main hits over the voice (dB):', [(n, t, round(float(q(t)), 1)) for n, t in hot])
    print('time without any effect or word over 1.5 s:', [round(i / 10, 1) for i in range(k - 15) if np.all(F[i:i + 15] < -40) and np.all(C[i:i + 15] < -45) and (i == 0 or F[i - 1] >= -40 or C[i - 1] >= -45)])


if __name__ == '__main__':
    mix()
    if '--mix' not in sys.argv:
        subprocess.run([FF, '-y', '-v', 'error', '-i', PIC, '-i', MIX, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '20', '-preset', 'fast', '-maxrate', '16M', '-bufsize', '32M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', OUT], check=True); print('done', OUT)
