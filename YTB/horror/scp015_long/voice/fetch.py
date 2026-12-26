"""Download Artlist takes listed in gens.json -> en/<take>.mp3. The download links are read from the session transcript
(the get_generation_status results), matched to generation ids by order.   py fetch.py <transcript.jsonl>"""
import json, sys, os, re, subprocess, urllib.parse, time
H = os.path.dirname(os.path.abspath(__file__)); G = {v: k for k, v in json.load(open(os.path.join(H, 'gens.json'))).items()}
found = {}
def walk(o):
    if isinstance(o, dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
    elif isinstance(o, str) and ('"markdownLinks"' in o or '"downloadUrl"' in o) and o.lstrip().startswith('{'):
        yield o
for line in open(sys.argv[1], encoding='utf-8'):
    if 'markdownLinks' not in line and 'downloadUrl' not in line: continue
    try: rec = json.loads(line)
    except Exception: continue
    for txt in walk(rec):
        try: d = json.loads(txt)
        except Exception: continue
        ids = d.get('generationIds') or []
        urls = [re.search(r'\((https://[^)]+)\)', x).group(1) for x in d.get('markdownLinks') or []]
        if d.get('status') == 'completed' and d.get('generationId') and d.get('downloadUrl'): found[d['generationId']] = d['downloadUrl']
        if d.get('status') == 'completed' and len(ids) == len(urls):
            for g, u in zip(ids, urls): found[g] = u
for g, n in G.items():
    o = os.path.join(H, 'en', n + '.mp3')
    if os.path.exists(o) or g not in found: continue
    for k in range(6):   # the download link sometimes answers 4xx/5xx for a moment: wait and retry
        if subprocess.run(['curl', '-s', '-f', '-L', '-o', o, found[g]]).returncode == 0: print(n, os.path.getsize(o)); break
        if os.path.exists(o): os.remove(o)
        time.sleep(3 * (k + 1))
print('missing:', [n for g, n in G.items() if not os.path.exists(os.path.join(H, 'en', n + '.mp3'))])
