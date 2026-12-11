"""SCP-004 long: split script.txt into narration takes: one take per paragraph (narration lines between two [picture] cues).
    py lines.py  ->  lines.json  [{id, chapter, text, tts}]   ids: c0p1, c0p2, c1p1 ...
tts is the text sent to the voice: the same words, with a few spellings fixed so the voice reads them right."""
import os, re, json

HERE = os.path.dirname(os.path.abspath(__file__))
SAY = [('key 7', 'key seven'), ('key 12', 'key twelve'), ('The 12 Rusty', 'The Twelve Rusty'), ('SCPs', 'S-C-Ps'), ('"', ''), ('SCP-004', 'S-C-P zero zero four'), ('Site-62', 'Site Sixty-Two'), ('Class D', 'Class D'), ('1949', 'nineteen forty-nine'), ('1950', 'nineteen fifty'), ('1999', 'nineteen ninety-nine'), ('2001', 'two thousand and one'), ('2003', 'two thousand and three')]


def parse():
    out, ch, para, k = [], -1, [], 0
    def flush():
        nonlocal para, k
        if para:
            k += 1; txt = ' '.join(para); tts = txt
            for a, b in SAY: tts = tts.replace(a, b)
            out.append(dict(id=f'c{ch}p{k}', chapter=ch, text=txt, tts=tts)); para = []
    started = False
    for line in open(os.path.join(HERE, '..', 'script.txt'), encoding='utf-8'):
        s = line.strip()
        m = re.match(r'^\d\d:\d\d\s+(COLD OPEN|CHAPTER (\d+)|END)', s)
        if m:
            flush(); started = True; k = 0
            ch = 0 if m.group(1) == 'COLD OPEN' else (int(m.group(2)) if m.group(2) else 8)
            continue
        if not started or s.startswith('---'): continue
        if not s or s.startswith('['): flush(); continue
        para.append(s)
    flush()
    return out


if __name__ == '__main__':
    L = parse()
    json.dump(L, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    for l in L: print(l['id'], len(l['tts'].split()), '|', l['tts'][:90])
    print(len(L), 'takes,', sum(len(l['text'].split()) for l in L), 'words')
