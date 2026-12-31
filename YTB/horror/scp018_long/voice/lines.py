"""SCP-018 long: split script.txt into parts (one per paragraph) and group the narrator's parts into long takes.
    py lines.py  ->  lines.json [{id, chapter, speaker, text}]  parts: c0p1 ...; hale c5h1; nadia c5n1; owen c7o1
                     takes.json [{id, parts, tts}]              what is sent to the voice: whole stretches, so it flows
build.py cuts the takes back into parts in the silences. Chapters: 0 cold open, 1-7, 8 END, 9 END SCREEN TAIL."""
import os, re, json
HERE = os.path.dirname(os.path.abspath(__file__))
SAY = [('"', ''), ('SCP-018', 'S-C-P zero one eight')]
MAX = 620   # characters in one take


def parse():
    out, ch, para, k, cnt, started, cue = [], -1, [], 0, {}, False, False
    def flush():
        nonlocal para, k
        if para: k += 1; out.append(dict(id=f'c{ch}p{k}', chapter=ch, speaker='narr', text=' '.join(para))); para = []
    for line in open(os.path.join(HERE, '..', 'script.txt'), encoding='utf-8'):
        s = line.strip()
        m = re.match(r'^(COLD OPEN|CHAPTER (\d+)|END SCREEN TAIL|END)\b', s)
        if m and not s.startswith('COLD OPEN about'):
            flush(); started = True; k = 0; g = m.group(1)
            ch = 0 if g == 'COLD OPEN' else 9 if g == 'END SCREEN TAIL' else 8 if g == 'END' else int(m.group(2)); continue
        if s.startswith('NOTES FOR THE USER'): break
        if not started or s.startswith('---'): continue
        if cue: cue = ']' not in s; continue
        if not s or s.startswith('['): flush(); cue = s.startswith('[') and ']' not in s; continue
        m = re.match(r'^(HALE|NADIA|OWEN):\s*(.+)', s)
        if m:
            flush(); sp = m.group(1).lower(); cnt[ch, sp] = cnt.get((ch, sp), 0) + 1
            out.append(dict(id=f'c{ch}{sp[0]}{cnt[ch, sp]}', chapter=ch, speaker=sp, text=m.group(2))); continue
        para.append(s)
    flush(); return out


def takes(L):
    T, cur = [], None
    for l in L:
        if l['speaker'] != 'narr': cur = None; continue
        t = l['text']
        for a, b in SAY: t = t.replace(a, b)
        if l['id'] != 'c4p4' and cur and (cur['ch'] == l['chapter'] or l['chapter'] == 9) and len(cur['tts']) + len(t) < MAX: cur['parts'].append(l['id']); cur['tts'] += '\n\n' + t
        else: cur = dict(id='t_' + l['id'], ch=l['chapter'], parts=[l['id']], tts=t); T.append(cur)
    return T


if __name__ == '__main__':
    L = parse(); T = takes(L)
    json.dump(L, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump(T, open(os.path.join(HERE, 'takes.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for t in T: print(t['id'], t['parts'], len(t['tts'])); print(t['tts']); print()
    for l in L:
        if l['speaker'] != 'narr': print(l['id'], l['speaker'], l['text'])
    print(sum(len(l['text'].split()) for l in L), 'words')
