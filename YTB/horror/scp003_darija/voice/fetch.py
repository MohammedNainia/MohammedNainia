"""Download Hamza's takes (Artlist links in the session transcript) and check them: py fetch.py <transcript.jsonl>"""
import os, sys, re, subprocess, urllib.parse
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '..', '..', 'darija_narrator'))
import make as M
K = dict(p1='53142558', p2='81009615', p3='d6e4e914', p4='77fe11d4', p5='544fefdf', p6='4d0938d1', p7='f95533dd', p8='bb383e35', p9='e7776887', p10='76525085', p11='50be55ee', p12='2bcc732e')
if os.path.exists(os.path.join(H, 'more.txt')): K.update(l.split() for l in open(os.path.join(H, 'more.txt')) if l.strip())
if __name__ == '__main__':
    s = open(sys.argv[1], encoding='utf-8').read()
    for n, key in K.items():
        f = os.path.join(H, 'raw', n + '.mp3')
        if os.path.exists(f): continue
        u = re.search(r'https%3A%2F%2Fcms-toolkit[^)&"\\ ]*' + key + r'[^)&"\\ ]*', s).group(0); subprocess.run(['curl', '-sfL', '-o', f, urllib.parse.unquote(u)], check=True)
        w = f[:-3] + 'wav'; subprocess.run([M.FF, '-y', '-v', 'error', '-i', f, '-ar', '16000', w], check=True); x = M.trim(M.rd(f)); print(n, round(len(x) / M.SR, 2), M.asr(w), flush=True)
