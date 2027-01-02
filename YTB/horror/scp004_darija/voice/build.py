"""Full narration: py build.py -> narration.mp3, layout.json (start, end of every line in seconds)"""
import os, sys, json, subprocess
import numpy as np
import fetch as F
M = F.M; H = F.H; SR = M.SR
src = open(os.path.join(H, '..', '..', 'scp002_darija', 'voice', 'build.py'), encoding='utf8').read(); exec(src[src.index('def fx('):src.index('RAD =')])
ROOM = 'aecho=.9:.5:70|150:.14|.08'                                                             # people in a huge empty dark
def rw(n): return M.rd(os.path.join(H, 'raw', n + '.mp3'))
def hz(n, keep=.32, tempo=1.06, db=-17): return lev(fx(tight(M.trim(rw(n)), keep), f'atempo={tempo}'), db)
def tk(n, db, af=ROOM): return lev(fx(M.trim(M.rd(os.path.join(H, 'takes', n + '.wav'))), af), db)
def word(n, db):                                                                                # one counted word, cut close
    x = M.rd(os.path.join(H, 'takes', n + '.wav')); i = np.where(np.abs(x) > .05 * np.abs(x).max())[0]; return lev(fx(np.concatenate([x[max(0, i[0] - 800):i[-1] + 1600], np.zeros(6000)]), ROOM), db)
x11 = rw('x2')[int(2.62 * SR):int(3.5 * SR)]; x11[-2400:] *= np.linspace(1, 0, 2400); eleven = lev(x11, -17)       # his own voice, dry and close: no echo, he is right next to you
TEN = ['n1_7', 'n2_107', 'n3x_107', 'n4_107', 'n5_7', 'n6_7', 'n7x0_7', 'n8_107', 'n9_7', 'n10_7']; STEP = .66; AT = []; cnt = np.zeros(int(9 * SR)); q = 0.
for i, n in enumerate(TEN):                                                                       # quick and scared: every word starts as the last one dies
    w = word(n, -18 - (i % 3)); k = int(q * SR); cnt[k:k + len(w)] += w; AT.append(round(q, 3)); q += max(STEP - .012 * i, min(.80, len(w) / SR - .32))
cnt = cnt[:int((AT[-1] + .95) * SR)]
seq = [('hook', hz('p1', .45, 1.03), .55), ('door', hz('p2', .30, 1.08), .5), ('room', hz('p3', .30, 1.09), .6), ('rule', hz('p4', .34, 1.08), .7), ('dark', hz('p5', .3), .8), ('c1', tk('c1_107', -16), .35), ('count', cnt, 1.25),
       ('eleven', eleven, 1.6), ('c2', tk('c2_7', -18), .7), ('min53', hz('p7', .35), .9), ('light', hz('p8', .34), .8), ('body', hz('p9', .5, 1.03), 1.0), ('afraid', hz('p10', .45, 1.03), 1.5), ('last', hz('p11', .5, 1., -18), 1.3)]
o = []; p = 0.; lay = {}
for n, x, g in seq: lay[n] = [round(p, 3), round(p + len(x) / SR, 3)]; o += [x, np.zeros(int(g * SR))]; p += len(x) / SR + g
z = np.clip(np.concatenate(o), -.95, .95)
subprocess.run([M.FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'volume=4dB,alimiter=limit=0.84:level=false', '-b:a', '192k', os.path.join(H, 'narration.mp3')], input=z.tobytes(), check=True)
lay['words'] = [round(lay['count'][0] + a, 3) for a in AT]; json.dump(lay, open(os.path.join(H, 'layout.json'), 'w'), indent=1); print(round(p, 2)); [print(k, *v) for k, v in lay.items()]
