"""Download Artlist takes listed in gens.json -> en/<take>.mp3. The download links are read from the session transcript
(the get_generation_status results), matched to generation ids by order.   py fetch.py <transcript.jsonl>"""
import json, sys, os, re, subprocess, urllib.parse
H = os.path.dirname(os.path.abspath(__file__)); G = {v: k for k, v in json.load(open(os.path.join(H, 'gens.json'))).items()}
found = {}
def walk(o):
    if isinstance(o, dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
    elif isinstance(o, str) and '"markdownLinks"' in o and o.lstrip().startswith('{'):
        yield o
for line in open(sys.argv[1], encoding='utf-8'):
    if 'markdownLinks' not in line: continue
    try: rec = json.loads(line)
    except Exception: continue
    for txt in walk(rec):
        try: d = json.loads(txt)
        except Exception: continue
        ids = d.get('generationIds') or []
        urls = [re.search(r'\((https://[^)]+)\)', x).group(1) for x in d.get('markdownLinks', [])]
        if d.get('status') == 'completed' and len(ids) == len(urls):
            for g, u in zip(ids, urls): found[g] = u
for g, n in G.items():
    o = os.path.join(H, 'en', n + '.mp3')
    if os.path.exists(o) or g not in found: continue
    subprocess.run(['curl', '-s', '-f', '-L', '-o', o, found[g]], check=True); print(n, os.path.getsize(o))
print('missing:', [n for g, n in G.items() if not os.path.exists(os.path.join(H, 'en', n + '.mp3'))])
