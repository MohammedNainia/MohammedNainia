"""Lay "The Paw" lines on the timeline; write layout.json and words.json ([word, start, end, other_speaker]).
Lines are the trimmed .wav files in this folder: Haru (Samara X, Eleven v3, stability 0.5, British) at 1.35x (slower
than our usual 1.5x: this one is told quietly, like she has told it many times), Mum (Artlist "Assistance", British)
at 1.05x. Word timings come from raw_words.json (faster-whisper, scratchpad trw_cpu.py); the script's own words replace
Whisper's spelling when the word counts match, otherwise the script's words are spread evenly over the spoken span.
The .wav files are made from the Artlist .mp3s (silence trimmed, then sped up):
  ffmpeg -i n1.mp3 -af "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,
         silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,atempo=1.35" -ar 48000 -ac 1 n1.wav
  (atempo 1.35 for n1-n15, 1.05 for mum1)."""
import json, wave
TXT = dict(
    n1="This paw gave me three wishes. Now I can never leave this shop.",
    n2="It was a pound. The tag said three wishes. Choose carefully.",
    n3="I was always late. Always rushing. So I said it as a joke.",
    n4="I wish I had more time.",
    n5="Everything stopped. The clocks, the cars. My mum, mid-sentence.",
    n6="Everything except their eyes. They all turned to watch me.",
    n7="I wish everyone would stop staring at me.",
    n8="And just like that, it all started again.",
    mum1="What's wrong, love?",
    n9="Nobody could stare at me again. Nobody had eyes.",
    n10="So I made the last wish.",
    n11="I wish I'd never found it.",
    n12="I was back in the shop. Everyone had eyes. It was over.",
    n13="Then I saw the scratches. My handwriting. Hundreds of them.",
    n14="I'd wished for more time. And the paw gave me all of it.",
    n15="This is the four hundredth time.",
)
# seconds into the reel (the script's beat map); the gaps are picture beats: the shop, the frozen kitchen in total
# silence, the turning heads, the eyeless street, the run, the reset flash, the camera drifting over the scratches
START = dict(n1=0.3, n2=5.4, n3=11.2, n4=16.4, n5=20.0, n6=27.0, n7=33.4, n8=38.0, mum1=43.6, n9=48.0,
             n10=55.6, n11=60.4, n12=64.0, n13=71.0, n14=79.0, n15=87.0)
END = 95.0
W = json.load(open('raw_words.json'))


def dur(n):
    w = wave.open(n + '.wav'); return w.getnframes() / w.getframerate()


lay, out = [], []
for n, t in sorted(START.items(), key=lambda kv: kv[1]):
    ws = W[n]; sw = TXT[n].split()
    if len(sw) == len(ws):
        ws = [[sw[i], a, b] for i, (_, a, b) in enumerate(ws)]
    else:
        print('WORDS differ, spreading', n, len(sw), len(ws))
        a0, b0 = ws[0][1], ws[-1][2]; st = (b0 - a0) / len(sw)
        ws = [[w, a0 + i * st, a0 + (i + 1) * st] for i, w in enumerate(sw)]
    lay.append(dict(name=n, start=t, end=round(t + dur(n), 2), offset=t, audio=n))
    for w, a, b in ws: out.append([w, round(a + t, 2), round(b + t, 2), n.startswith('mum')])
lay.append(dict(name='END', start=END, end=END, offset=END))
for a, b in zip(lay, lay[1:]):
    if a['end'] > b['start']: print('OVERLAP', a['name'], b['name'])
json.dump(lay, open('layout.json', 'w'), indent=1); json.dump(out, open('words.json', 'w'))
print(' '.join(f"{l['name']}:{l['start']}-{l['end']}" for l in lay))
