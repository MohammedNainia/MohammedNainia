"""Download Hamza's takes (Artlist links in the session transcript) and check them: py fetch.py <transcript.jsonl>"""
import os, sys, re, subprocess, urllib.parse
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'darija_narrator'))
import make as M
K = dict(p1='9d573c8f', p2='409147c9', p3='a868f6fb', p4='ba7432bf', p5='9f9babef', p6='cec75293', p7='f42e9ce5', p8='9070fffa', p9='1fe96ef8', p10='46d01ce6', p11='c0562723')
if os.path.exists(os.path.join(H, 'more.txt')): K.update(l.split() for l in open(os.path.join(H, 'more.txt')) if l.strip())
if __name__ == '__main__':
    s = open(sys.argv[1], encoding='utf-8').read()
    for n, key in K.items():
        f = os.path.join(H, 'raw', n + '.mp3')
        if os.path.exists(f): continue
        u = re.search(r'https%3A%2F%2Fcms-toolkit[^)&"\\ ]*' + key + r'[^)&"\\ ]*', s).group(0); subprocess.run(['curl', '-sfL', '-o', f, urllib.parse.unquote(u)], check=True)
        w = f[:-3] + 'wav'; subprocess.run([M.FF, '-y', '-v', 'error', '-i', f, '-ar', '16000', w], check=True); x = M.trim(M.rd(f)); print(n, round(len(x) / M.SR, 2), M.asr(w), flush=True)
