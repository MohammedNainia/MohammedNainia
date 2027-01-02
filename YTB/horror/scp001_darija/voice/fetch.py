"""Download the narrator takes (Artlist links in the session transcript) and check them: py fetch.py <transcript.jsonl>"""
import os, sys, re, subprocess, urllib.parse
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'darija_narrator'))
import make as M, numpy as np
M.R = os.path.join(H, 'raw')
K = {'p1': '437a0312', 'p2': 'c06ea622', 'p3': '772316b7', 'p4': 'ddc4d978', 'p5': '836ca573'}
def sil(x, thr=.02, mn=.18):
    w = int(.02 * M.SR); e = np.sqrt(np.add.reduceat(x ** 2, np.arange(0, len(x), w)) / w); q = e < thr * e.max() * 2; out = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if (j - i) * .02 >= mn: out.append((round(i * .02, 2), round(j * .02, 2)))
            i = j
        else: i += 1
    return out
if __name__ == '__main__':
    s = open(sys.argv[1], encoding='utf-8').read()
    for n, key in K.items():
        f = os.path.join(M.R, n + '.mp3')
        if not os.path.exists(f):
            u = re.search(r'https%3A%2F%2Fcms-toolkit[^)&"\\ ]*' + key + r'[^)&"\\ ]*', s).group(0); subprocess.run(['curl', '-sfL', '-o', f, urllib.parse.unquote(u)], check=True)
        x = M.rd(f); w = os.path.join(M.R, n + '.wav'); subprocess.run([M.FF, '-y', '-v', 'error', '-i', f, '-ar', '16000', w], check=True)
        print(n, round(len(x) / M.SR, 2), 's', M.asr(w)); print('   ', sil(x))
