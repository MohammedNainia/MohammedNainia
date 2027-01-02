"""Download Hamza's takes (Artlist links in the session transcript) and check them: py fetch.py <transcript.jsonl>"""
import os, sys, re, subprocess, urllib.parse
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'darija_narrator'))
import make as M
K = dict(p1='324e6716', p2='4ac771fe', p3='b7f32f20', p4='441874eb', p5='e8046cc0', p6='9b379947', p7='e72185ff', p8='caca9b52', p9='d60568ef')
if os.path.exists(os.path.join(H, 'more.txt')): K.update(l.split() for l in open(os.path.join(H, 'more.txt')) if l.strip())
if __name__ == '__main__':
    s = open(sys.argv[1], encoding='utf-8').read()
    for n, key in K.items():
        f = os.path.join(H, 'raw', n + '.mp3')
        if os.path.exists(f): continue
        u = re.search(r'https%3A%2F%2Fcms-toolkit[^)&"\\ ]*' + key + r'[^)&"\\ ]*', s).group(0); subprocess.run(['curl', '-sfL', '-o', f, urllib.parse.unquote(u)], check=True)
        w = f[:-3] + 'wav'; subprocess.run([M.FF, '-y', '-v', 'error', '-i', f, '-ar', '16000', w], check=True); x = M.trim(M.rd(f)); print(n, round(len(x) / M.SR, 2), M.asr(w), flush=True)
