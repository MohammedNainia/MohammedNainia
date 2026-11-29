"""Lay "The Window" lines on the timeline; write layout.json and words.json ([word, start, end, other_speaker]).
Haru only (Samara X, Eleven v3, stability 0.5, British) at 1.25x: slower than The Paw, quiet and tired.
Word timings from raw_words.json (faster-whisper, scratchpad trw_cpu.py); the script's words replace Whisper's when
the counts match, otherwise they are spread evenly over the spoken span.
The .wav files are the Artlist .mp3s with the silence trimmed from both ends (pauses inside a line are kept), then
atempo=1.25, 48 kHz mono. Each line starts after the previous one ends plus GAP (the picture beats between lines)."""
import json, wave
TXT = dict(
    n1="My nan died on a Tuesday, in the cottage she'd lived in for sixty years.",
    n2="The road was flooded. The doctor couldn't come till morning, so I sat up with her.",
    n3="You don't leave them alone the first night. That's what she always said.",
    n4="I washed her face. I folded her hands. I closed her eyes. Twice. The left one kept opening.",
    n5="I lit one candle, sat by the window, and at some point I fell asleep.",
    n6="I woke in the dark. The candle was out. Something was on the table with her.",
    n7="Not her. Something heavier. It breathed like a dog that's been running.",
    n8="I could hear the table creak. I could hear something wet.",
    n9="I found the poker by the fire, and I swung it into the dark until I couldn't lift my arms.",
    n10="The window banged open. Something went through it. Then just the rain.",
    n11="When it got light, Nan wasn't on the table.",
    n12="She was on the floor under the window. Her hands weren't folded any more. There was fur under her nails.",
    n13="And in her teeth, she was holding a piece of its ear.",
    n14="There was a mark on her temple. The shape of the poker.",
    n15="The doctor wrote that she died on Tuesday. I let him.",
)
ORDER = ['n%d' % i for i in range(1, 16)]
FIRST = 0.3
# the pause BEFORE each line: the candle burning down, waking in the dark, the storm, the grey dawn, the floor
GAP = dict(n2=1.0, n3=1.0, n4=1.2, n5=1.4, n6=2.6, n7=1.4, n8=1.2, n9=1.4, n10=1.6, n11=3.0, n12=1.4, n13=1.6, n14=1.8, n15=1.8)
TAIL = 3.0                                                              # after the last line, then the loop
W = json.load(open('raw_words.json'))


def dur(n):
    w = wave.open(n + '.wav'); return w.getnframes() / w.getframerate()


lay, out, t = [], [], FIRST
for n in ORDER:
    t = round(t + GAP.get(n, 0.0), 2)
    ws = W[n]; sw = TXT[n].split()
    if len(sw) == len(ws):
        ws = [[sw[i], a, b] for i, (_, a, b) in enumerate(ws)]
    else:
        print('WORDS differ, spreading', n, len(sw), len(ws))
        a0, b0 = ws[0][1], ws[-1][2]; st = (b0 - a0) / len(sw)
        ws = [[w, a0 + i * st, a0 + (i + 1) * st] for i, w in enumerate(sw)]
    e = round(t + dur(n), 2)
    lay.append(dict(name=n, start=t, end=e, offset=t, audio=n))
    for w, a, b in ws: out.append([w, round(a + t, 2), round(b + t, 2), False])
    t = e
END = round(t + TAIL, 1)
lay.append(dict(name='END', start=END, end=END, offset=END))
json.dump(lay, open('layout.json', 'w'), indent=1); json.dump(out, open('words.json', 'w'))
print(' '.join(f"{l['name']}:{l['start']}-{l['end']}" for l in lay))
