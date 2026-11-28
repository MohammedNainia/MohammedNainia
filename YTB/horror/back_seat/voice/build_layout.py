"""Lay "The Back Seat" lines on the timeline; write layout.json and words.json ([word, start, end, other_speaker]).
Lines are the trimmed .wav files in this folder: Haru (Samara X, Eleven v3, stability 0.5, British) at 1.5x, the trucker
(Artlist "Gravity", British, shouting) at 1.1x. Word timings come from raw_words.json (faster-whisper, tools/trw.py);
the script's own words replace Whisper's spelling when the word counts match. The scene's shot map follows these starts.
The .wav files are made from the Artlist .mp3s (silence trimmed, then sped up):
  ffmpeg -i n1.mp3 -af "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,
         silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,atempo=1.5" -ar 48000 -ac 1 n1.wav
  (atempo 1.5 for n1-n8, 1.1 for tr1)."""
import json, wave
TXT = dict(
    n1="A truck followed me home last night, flashing its high beams the whole way.",
    n2="I'd just got my licence. Mum's car. I stopped for petrol on the way home.",
    n3="The road was empty. Then a truck came up behind me.",
    n4="Every few seconds. Flash. Flash. Like he wanted me to pull over.",
    n5="I didn't stop. I drove faster. So did he.",
    n6="I got home, and he pulled in right behind me.",
    tr1="Get out! There's someone in your back seat!",
    n7="Every time he flashed his lights, the man behind me ducked back down.",
    n8="He'd been in my car since the petrol station.",
)
# seconds into the reel; the gaps are picture beats (the petrol station, the flashes, the skid, the replay's flashes,
# the empty back seat at the end)
START = dict(n1=0.3, n2=5.2, n3=12.3, n4=17.2, n5=23.4, n6=28.3, tr1=32.0, n7=36.0, n8=45.5)
END = 52.0
W = json.load(open('raw_words.json'))


def dur(n):
    w = wave.open(n + '.wav'); return w.getnframes() / w.getframerate()


lay, out = [], []
for n, t in sorted(START.items(), key=lambda kv: kv[1]):
    ws = W[n]; sw = TXT[n].split()
    if len(sw) == len(ws): ws = [[sw[i], a, b] for i, (_, a, b) in enumerate(ws)]
    else: print('WORDS differ', n, len(sw), len(ws))
    lay.append(dict(name=n, start=t, end=round(t + dur(n), 2), offset=t, audio=n))
    for w, a, b in ws: out.append([w, round(a + t, 2), round(b + t, 2), n.startswith('tr')])
lay.append(dict(name='END', start=END, end=END, offset=END))
for a, b in zip(lay, lay[1:]):
    if a['end'] > b['start']: print('OVERLAP', a['name'], b['name'])
json.dump(lay, open('layout.json', 'w'), indent=1); json.dump(out, open('words.json', 'w'))
print(' '.join(f"{l['name']}:{l['start']}-{l['end']}" for l in lay))
