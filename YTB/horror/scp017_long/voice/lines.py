"""SCP-017 long: split script.txt into takes: one narrator take per paragraph (lines between two [picture] cues);
each INGRID / TOMAS / DOCTOR line is its own take.
    py lines.py  ->  lines.json  [{id, chapter, speaker, text, tts}]   ids: c0p1 ... ; ingrid: c6i1, c7i1 ...; tomas: c5t1; doctor: c7d1
Chapters: 0 cold open, 1-7, 8 END, 9 END SCREEN TAIL. tts = the words sent to the voice, with spellings fixed."""
import os, re, json

HERE = os.path.dirname(os.path.abspath(__file__))
SAY = [("\"", ""), ("SCP-017", "S-C-P zero one seven")]


def parse():
    out, ch, para, k, cnt = [], -1, [], 0, {}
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
            flush(); started = True; k = 0
            g = m.group(1)
            ch = 0 if g == 'COLD OPEN' else 9 if g == 'END SCREEN TAIL' else 8 if g == 'END' else int(m.group(2))
            continue
        if s.startswith('NOTES FOR THE USER'): break
        if not started or s.startswith('---'): continue
        if cue:
            cue = ']' not in s; continue
        if not s or s.startswith('['):
            flush(); cue = s.startswith('[') and ']' not in s; continue
        m = re.match(r'^(INGRID|TOMAS|DOCTOR)\b[^:]*:\s*(.+)', s)
        if m:
            flush(); sp = m.group(1).lower(); cnt[(ch, sp)] = cnt.get((ch, sp), 0) + 1
            out.append(dict(id=f'c{ch}{sp[0]}{cnt[(ch, sp)]}', chapter=ch, speaker=sp, text=m.group(2), tts=m.group(2))); continue
        para.append(s)
    flush()
    return out


if __name__ == '__main__':
    L = parse()
    json.dump(L, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for l in L: print(l['id'], l['speaker'], len(l['tts'].split()), len(l['tts']), '|', l['tts'])
    for sp in ('narr', 'ingrid', 'tomas', 'doctor'): print(sp, sum(len(l['tts']) for l in L if l['speaker'] == sp), 'chars')
    print(len(L), 'takes,', sum(len(l['text'].split()) for l in L), 'words')
