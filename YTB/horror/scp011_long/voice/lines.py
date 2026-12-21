"""SCP-011 long: split script.txt into takes: one narrator take per paragraph (lines between two [picture] cues);
each SOLDIER: line is its own take (speaker soldier), a second Artlist voice.
    py lines.py  ->  lines.json  [{id, chapter, speaker, text, tts}]   ids: c0p1 ... ; Soldier: c4r1, c6r1, c7r1
Chapters: 0 cold open, 1-7, 8 END, 9 END SCREEN TAIL. tts = the words sent to the voice, with spellings fixed."""
import os, re, json

HERE = os.path.dirname(os.path.abspath(__file__))
SAY = [("\"", ""), ("SCP-011", "S-C-P zero one one"), ("D-class", "D class"), ("IQ of 133", "I.Q. of one hundred and thirty-three")]


def parse():
    out, ch, para, k, r = [], -1, [], 0, 0
    def flush():
        nonlocal para, k
        if para:
            k += 1; txt = ' '.join(para); tts = txt
            for a, b in SAY: tts = tts.replace(a, b)
            out.append(dict(id=f'c{ch}p{k}', chapter=ch, speaker='narr', text=txt, tts=tts)); para = []
    started = False; cue = False
    for line in open(os.path.join(HERE, '..', 'script.txt'), encoding='utf-8'):
        s = line.strip()
        m = re.match(r'^\d\d:\d\d\s+(COLD OPEN|CHAPTER (\d+)|END SCREEN TAIL|END)', s)
        if m:
            flush(); started = True; k = 0; r = 0
            g = m.group(1)
            ch = 0 if g == 'COLD OPEN' else 9 if g == 'END SCREEN TAIL' else 8 if g == 'END' else int(m.group(2))
            continue
        if s.startswith('NOTES FOR THE USER'): break
        if not started or s.startswith('---'): continue
        if cue:
            cue = ']' not in s; continue
        if not s or s.startswith('['):
            flush(); cue = s.startswith('[') and ']' not in s; continue
        if s.startswith('SOLDIER:'):
            flush(); r += 1; txt = s[8:].strip()
            out.append(dict(id=f'c{ch}r{r}', chapter=ch, speaker='soldier', text=txt, tts=txt)); continue
        para.append(s)
    flush()
    return out


if __name__ == '__main__':
    L = parse()
    json.dump(L, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for l in L: print(l['id'], l['speaker'], len(l['tts'].split()), len(l['tts']), '|', l['tts'][:80])
    print(len(L), 'takes,', sum(len(l['text'].split()) for l in L), 'words,', sum(len(l['tts']) for l in L if l['speaker'] == 'narr'), 'narr chars')
