"""Lay "Mujina" lines on the timeline; write layout.json and words.json ([word, start, end, other_speaker]).
Haru: Samara X (Eleven v3, stability 0.5, British) at 1.25x. n7, n14 use the [whispers] tag ([whispering] was ignored);
n6, n8 needed stability 0 to really whisper. The spoken takes are kept in spoken/. The seller (s1, s2): Artlist "Professor" (British) at 1.08x.
.wav = Artlist .mp3 with silence trimmed from both ends, then atempo, 48 kHz mono. Word timings from raw_words.json
(faster-whisper small.en); the script's words replace Whisper's when the counts match, else they are spread evenly."""
import json, wave
TXT = dict(
    n1="There's a slope in Tokyo called Kii-no-kuni-zaka. The old moat on one side. High walls on the other. No lamps.",
    n2="My nan told me never to walk it after dark. The last train had gone, and it was quicker.",
    n3="Halfway up, there was a girl by the water. Crouched down. Crying into her sleeve.",
    n4="She was dressed for a wedding. Her hair was done. She couldn't have been older than me.",
    n5="I asked if she was hurt. She didn't answer. I asked if she was lost. She cried harder.",
    n6="I put my hand on her shoulder, and she stopped.",
    n7="She lowered her sleeve. She turned to me. And she wiped her hand slowly down her face.",
    n8="No eyes. No nose. No mouth. Just skin, smooth as an egg.",
    n9="I ran. I don't remember the top of the slope. Only the dark, and my own breathing.",
    n10="Then a light. A noodle stall by the road. One paper lantern. An old man with his back to me.",
    n11="I fell against his counter. I couldn't get the words out.",
    s1="Slow down, child. Did someone hurt you?",
    n12="A girl. By the moat. She didn't... she didn't have a...",
    n13="He put down his ladle.",
    s2="Was it like this?",
    n14="And he wiped his hand down his face, and it was smooth.",
    n15="They found me at sunrise, at the bottom of the slope. By the water. Crying into my sleeve.",
    n16="A boy stopped and asked if I was hurt. I lowered my sleeve.",
)
ORDER = list(TXT)
FIRST = 0.8
# the pause BEFORE each line: the hand on her shoulder (water only), the turn, the run, the lantern dying
GAP = dict(n6=0.5, n7=2.0, n8=0.8, n9=1.0, n10=0.8, s1=0.4, n12=0.4, n13=0.5, s2=0.6, n14=0.6, n15=0.9, n16=0.8)
TAIL = 1.5
W = json.load(open('raw_words.json'))


def dur(n):
    w = wave.open(n + '.wav'); return w.getnframes() / w.getframerate()


lay, out, t = [], [], FIRST
for n in ORDER:
    t = round(t + GAP.get(n, 0.5 if n != 'n1' else 0.0), 2)
    ws = W[n]; sw = TXT[n].split()
    if len(sw) == len(ws):
        ws = [[sw[i], a, b] for i, (_, a, b) in enumerate(ws)]
    else:
        print('WORDS differ, spreading', n, len(sw), len(ws))
        a0, b0 = ws[0][1], ws[-1][2]; stp = (b0 - a0) / len(sw)
        ws = [[w, a0 + i * stp, a0 + (i + 1) * stp] for i, w in enumerate(sw)]
    e = round(t + dur(n), 2)
    lay.append(dict(name=n, start=t, end=e, offset=t, audio=n))
    for w, a, b in ws: out.append([w, round(a + t, 2), round(b + t, 2), n.startswith('s')])
    t = e
END = round(t + TAIL, 1)
lay.append(dict(name='END', start=END, end=END, offset=END))
json.dump(lay, open('layout.json', 'w'), indent=1); json.dump(out, open('words.json', 'w'))
print(' '.join(f"{l['name']}:{l['start']}-{l['end']}" for l in lay))
