"""Full narration: py build.py -> narration.mp3, layout.json (start, end of every line in seconds)"""
import os, sys, json, subprocess
import numpy as np
import fetch as F
M = F.M; H = F.H; SR = M.SR
src = open(os.path.join(H, '..', '..', 'scp002_darija', 'voice', 'build.py'), encoding='utf8').read(); exec(src[src.index('def fx('):src.index('RAD =')])
RAD = 'highpass=f=380,highpass=f=380,lowpass=f=2900,lowpass=f=2900,acompressor=threshold=-22dB:ratio=5,volume=4dB'
MOM = 'atempo=.92,asetrate=45600,aresample=48000,aecho=.85:.55:90|190|310:.40|.28|.18'          # inside his head: slower, a little lower, echo
def hz(n, keep=.34, tempo=1.06, db=-17): return lev(fx(tight(M.trim(M.rd(os.path.join(H, 'raw', n + '.mp3'))), keep), f'atempo={tempo}'), db)
def tk(n, af, db): return lev(fx(M.trim(M.rd(os.path.join(H, 'takes', n + '.wav'))), af), db)
seq = [('hook', hz('p1', .40, 1.04), .45), ('what', hz('p2'), .5), ('rule', hz('p3'), .7), ('night', hz('p4', .55), .55), ('touch', hz('p5'), 1.0), ('hair', hz('p6', 1.0, 1., -18), 1.1),
       ('m1', tk('m1b_107', MOM, -19), .5), ('mother', hz('p7', .45), .6), ('m2', tk('m2_307', MOM, -19), .7), ('hand', hz('p8', .45), 3.0),
       ('r1', tk('r1b_207', RAD, -18), .6), ('home', hz('p9', .45), 1.0), ('real', hz('p10', .6), 2.0), ('live', hz('p11'), .5), ('k1', tk('k1b_307', 'anull', -18), 1.1), ('last', hz('p12', .5, 1.), .5)]
o = []; p = 0.; lay = {}
for n, x, g in seq: lay[n] = [round(p, 3), round(p + len(x) / SR, 3)]; o += [x, np.zeros(int(g * SR))]; p += len(x) / SR + g
z = np.clip(np.concatenate(o), -.95, .95)
subprocess.run([M.FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'volume=4dB,alimiter=limit=0.84:level=false', '-b:a', '192k', os.path.join(H, 'narration.mp3')], input=z.tobytes(), check=True)
json.dump(lay, open(os.path.join(H, 'layout.json'), 'w'), indent=1); print(round(p, 2), lay)
