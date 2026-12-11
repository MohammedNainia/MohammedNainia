"""Download Artlist takes: py fetch.py urls.txt  (lines: generationId url) -> en/<take>.mp3 using gens.json."""
import json, sys, os, subprocess
H = os.path.dirname(os.path.abspath(__file__)); G = {v: k for k, v in json.load(open(os.path.join(H, 'gens.json'))).items()}
for line in open(sys.argv[1]):
    if not line.strip(): continue
    g, u = line.split(); o = os.path.join(H, 'en', G[g] + '.mp3')
    subprocess.run(['curl', '-s', '-f', '-o', o, u], check=True); print(G[g], os.path.getsize(o))
