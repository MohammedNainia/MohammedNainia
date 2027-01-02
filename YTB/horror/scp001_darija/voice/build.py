"""Full Darija narration with characters. py build.py <transcript.jsonl> -> preview_A.mp3 (yA, rA), preview_B.mp3 (yB, rB), layout_A/B.json"""
import os, sys, re, json, subprocess, urllib.parse
import numpy as np
import fetch as F
M = F.M; H = F.H; SR = M.SR; RAW = os.path.join(H, 'raw'); TK = os.path.join(H, 'takes'); C = json.load(open(os.path.join(H, 'chars.json')))
P1, P3 = os.environ.get('P1', 'p1c'), os.environ.get('P3', 'p3d')     # picked takes: clear 3afya, kaynsa
def get(s):
    for n, key in {'p3b': '3bdbfe7a', 'p3c': '0607b832', 'p1b': '09cc1990', 'p1c': '3dbffe57', 'p3d': 'f516ed62', 'p3e': 'f6ac6d89'}.items():
        f = os.path.join(RAW, n + '.mp3')
        if not os.path.exists(f):
            u = re.search(r'https%3A%2F%2Fcms-toolkit[^)&"\\ ]*' + key + r'[^)&"\\ ]*', s).group(0); subprocess.run(['curl', '-sfL', '-o', f, urllib.parse.unquote(u)], check=True)
def fx(x, af): return np.frombuffer(subprocess.run([M.FF, '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=x.tobytes(), capture_output=True, check=True).stdout, np.float32).astype(float)
def tight(x, keep=.34):
    "shorten every pause longer than keep"
    o = []; p = 0
    for a, b in F.sil(x, mn=keep + .06):
        a, b = int(a * SR), int(b * SR); h = int(keep * SR / 2); o += [x[p:a + h]]; p = max(a + h, b - h)
    return np.concatenate(o + [x[p:]])
def lev(x, db): a = np.abs(x); return x * 10 ** (db / 20) / np.sqrt(np.mean(x[a > a.max() * .05] ** 2))
def narr(n): return lev(fx(tight(M.trim(M.rd(os.path.join(RAW, n + '.mp3')))), 'atempo=1.07'), -17)
def build(tag, y, r):
    t = lambda k, n: M.trim(M.rd(os.path.join(TK, C[k][n])))
    rad = lambda n: lev(fx(t(r, n), 'highpass=f=380,highpass=f=380,lowpass=f=2900,lowpass=f=2900,acompressor=threshold=-22dB:ratio=5,volume=4dB'), -18)
    vox = lambda n: lev(fx(np.concatenate([t('v', n), np.zeros(int(1.4 * SR))]), 'rubberband=pitch=0.80:tempo=0.72,aecho=0.8:0.7:90|210|380:0.45|0.32|0.2,bass=g=5'), -14)
    seq = [('p1', narr(P1), .6), ('p2', narr('p2'), .45), ('v1', vox('v1'), .0), ('p3', narr(P3), .45), ('r1', rad('r1'), .28), ('y1', lev(t(y, 'y1'), -17), .3), ('r2', rad('r2'), .6),
           ('p4', narr('p4'), .55), ('v2', vox('v2'), .1), ('p5', narr('p5'), .6)]
    o = []; p = 0.; lay = {}
    for n, x, g in seq: lay[n] = [round(p, 3), round(p + len(x) / SR, 3)]; o += [x, np.zeros(int(g * SR))]; p += len(x) / SR + g
    z = np.clip(np.concatenate(o), -.95, .95); dst = os.path.join(H, f'preview_{tag}.mp3')
    subprocess.run([M.FF, '-y', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'volume=4dB,alimiter=limit=0.84:level=false', '-b:a', '192k', dst], input=z.tobytes(), check=True)
    json.dump(lay, open(os.path.join(H, f'layout_{tag}.json'), 'w'), indent=1); print(tag, round(p, 1), lay)
get(open(sys.argv[1], encoding='utf-8').read())
build('A', 'yA', 'rA'); build('B', 'yB', 'rB')
