"""Lay the "Humans Can Lick Too" lines on the timeline; write layout.json and words.json ([word, start, end, other_speaker]).
Lines are the trimmed .wav files in this folder: Haru (Samara X, Eleven v3, stability 0.5, British) at 1.5x, the TV
newsreader (Artlist "Anchor", British) at 1.1x. Word timings come from raw_words.json (faster-whisper, tools/trw.py);
the script's own words replace Whisper's spelling when the word counts match. The scene's shot map follows these starts.
The .wav files are made from the Artlist .mp3s (silence trimmed, then sped up):
  ffmpeg -i n1.mp3 -af "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,
         silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,atempo=1.5" -ar 48000 -ac 1 n1.wav
  (atempo 1.5 for n1-n9, 1.1 for tv1)."""
import json, wave
TXT = dict(
    n1="Something licked my hand last night. It wasn't my dog.",
    n2="My parents were away for the night. Just me and Mochi.",
    tv1="A man has escaped earlier this evening. Residents are asked to lock their doors.",
    n3="So I locked every door. Every window. Then I went to bed.",
    n4="At midnight I heard dripping. I reached down. A warm tongue. Mochi was there.",
    n5="At two, a scratching sound. I reached down again. Lick.",
    n6="At four, something breathed on my fingers. Then it licked. Slowly.",
    n7="In the morning, Mochi didn't come for breakfast.",
    n8="She'd been locked in the bathroom all night. Scratching to get out.",
    n9="I locked every door. I never checked under the bed.",
)
# seconds into the reel; the gaps are the picture's beats (the lick after n4, the slow lick after n6, the mirror
# reveal in silence 43.2-46.5, the eyes under the bed after n9)
START = dict(n1=0.3, n2=4.5, tv1=7.6, n3=12.6, n4=17.2, n5=24.3, n6=29.6, n7=36.2, n8=39.4, n9=46.8)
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
    for w, a, b in ws: out.append([w, round(a + t, 2), round(b + t, 2), n.startswith('tv')])
lay.append(dict(name='END', start=END, end=END, offset=END))
for a, b in zip(lay, lay[1:]):
    if a['end'] > b['start']: print('OVERLAP', a['name'], b['name'])
json.dump(lay, open('layout.json', 'w'), indent=1); json.dump(out, open('words.json', 'w'))
print(' '.join(f"{l['name']}:{l['start']}-{l['end']}" for l in lay))
