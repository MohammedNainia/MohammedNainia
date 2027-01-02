"""Full Darija narration: py build.py -> preview_A.mp3, preview_B.mp3 (Said A / B) and layout_A/B.json. The ending reuses Hamza's opening take through the radio."""
import os, sys, json, subprocess
import numpy as np
import fetch as F
M = F.M; H = F.H; SR = M.SR; C = json.load(open(os.path.join(H, 'said.json'))); TEMPO = 1.05
def fx(x, af): return np.frombuffer(subprocess.run([M.FF, '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=x.tobytes(), capture_output=True, check=True).stdout, np.float32).astype(float)
def sil(x, thr=.02, mn=.18):
    w = int(.02 * SR); e = np.sqrt(np.add.reduceat(x ** 2, np.arange(0, len(x), w)) / w); q = e < thr * e.max() * 2; out = []; i = 0
    while i < len(q):
        j = i
        while j < len(q) and q[j] == q[i]: j += 1
        if q[i] and (j - i) * .02 >= mn: out.append((i * .02, j * .02))
        i = j
    return out
def tight(x, keep):
    o = []; p = 0
    for a, b in sil(x, mn=keep + .06):
        a, b = int(a * SR), int(b * SR); h = int(keep * SR / 2); o += [x[p:a + h]]; p = max(a + h, b - h)
    return np.concatenate(o + [x[p:]])
def lev(x, db): a = np.abs(x); return x * 10 ** (db / 20) / np.sqrt(np.mean(x[a > a.max() * .05] ** 2))
RAD = 'highpass=f=380,highpass=f=380,lowpass=f=2900,lowpass=f=2900,acompressor=threshold=-22dB:ratio=5,volume=4dB'
def hz(n, keep=.36, tempo=TEMPO, db=-17): return lev(fx(tight(M.trim(M.rd(os.path.join(H, 'raw', n + '.mp3'))), keep), f'atempo={tempo}'), db)
def build(tag):
    sd = lambda k: M.trim(M.rd(os.path.join(H, 'takes', C[tag][k]))); rad = lambda k: lev(fx(sd(k), RAD), -18)
    seq = [('h1', hz('p1'), .7), ('room', hz('p2'), .55), ('seven', hz('p3'), .6), ('rule', hz('p4'), .9), ('inside', hz('p5', .5, 1.02), .8), ('whisper', hz('p6', .6, 1., -20), 1.3),
           ('s1', rad('s1'), .45), ('h13', hz('p7'), .8), ('s2', rad('s2'), .5), ('s3', rad('s3'), 2.2), ('h14', hz('p8', .7, 1.), 1.1), ('window', hz('p9b', .5), 2.0),
           ('s4', lev(sd('s4'), -17), .5), ('s5', lev(sd('s5'), -17), 1.6), ('h17', lev(fx(hz('p1'), RAD), -18), .5)]
    o = []; p = 0.; lay = {}
    for n, x, g in seq: lay[n] = [round(p, 3), round(p + len(x) / SR, 3)]; o += [x, np.zeros(int(g * SR))]; p += len(x) / SR + g
    z = np.clip(np.concatenate(o), -.95, .95); dst = os.path.join(H, f'preview_{tag}.mp3')
    subprocess.run([M.FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'volume=4dB,alimiter=limit=0.84:level=false', '-b:a', '192k', dst], input=z.tobytes(), check=True)
    json.dump(lay, open(os.path.join(H, f'layout_{tag}.json'), 'w'), indent=1); print(tag, round(p, 1), lay)
build('A'); build('B')
