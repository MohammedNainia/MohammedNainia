"""Lay "The Snow Woman" lines on the timeline; write layout.json and words.json ([word, start, end, other_speaker]).
Haru: Samara X (Eleven v3, British) at 1.25x; n4, n5, n10 are true whispers ([whispers] per sentence, stability 0).
The snow woman / Mio (w1, m1): Artlist "Gloom" (British) at 1.0x, one voice for both: that is the twist.
.wav files come from prep.py. Script words replace Whisper's when the counts match, else they are spread evenly."""
import json, wave
TXT = dict(
    n1="She let me live, on one condition. Last night, I broke it.",
    n2="I was twelve. Lost on the mountain with my dad, in a blizzard.",
    n3="We found a hut. Dad fell asleep. I couldn't.",
    n4="A woman in white leaned over him and breathed. His face turned to ice.",
    n5="Then she looked at me.",
    w1="You're so young. I'll let you go. But if you ever tell, I'll know.",
    n6="I didn't tell anyone. For ten years.",
    n7="Then I moved in with Mio. She kept the window open all winter.",
    n8="Last night, after too much wine, I told her my ghost story.",
    n9="She didn't laugh. She closed the window.",
    m1="You promised.",
    n10="She's sitting at the end of my bed now. It's snowing in my room. And she's waiting for me to fall asleep.",
)
ORDER = list(TXT)
FIRST = 0.6
# the pause BEFORE each line: the breath on Dad's face, her stare, ten years passing, the latch, the silence before "You promised"
GAP = dict(n4=0.6, n5=0.6, w1=0.6, n6=0.8, n7=0.5, n9=0.5, m1=0.8, n10=0.8)
TAIL = 1.3
W = json.load(open('raw_words.json'))


def dur(n):
    w = wave.open(n + '.wav'); return w.getnframes() / w.getframerate()


lay, out, t = [], [], FIRST
for n in ORDER:
    t = round(t + GAP.get(n, 0.4 if n != 'n1' else 0.0), 2)
    ws = W[n]; sw = TXT[n].split()
    if len(sw) == len(ws):
        ws = [[sw[i], a, b] for i, (_, a, b) in enumerate(ws)]
    else:
        print('WORDS differ, spreading', n, len(sw), len(ws))
        a0, b0 = ws[0][1], ws[-1][2]; stp = (b0 - a0) / len(sw)
        ws = [[w, a0 + i * stp, a0 + (i + 1) * stp] for i, w in enumerate(sw)]
    e = round(t + dur(n), 2)
    lay.append(dict(name=n, start=t, end=e, offset=t, audio=n))
    for w, a, b in ws: out.append([w, round(a + t, 2), round(b + t, 2), n[0] in 'wm'])
    t = e
END = round(t + TAIL, 1)
lay.append(dict(name='END', start=END, end=END, offset=END))
json.dump(lay, open('layout.json', 'w'), indent=1); json.dump(out, open('words.json', 'w'))
print(' '.join(f"{l['name']}:{l['start']}-{l['end']}" for l in lay))
