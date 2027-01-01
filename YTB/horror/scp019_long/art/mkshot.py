"""shotlist.txt from the cut list and the words spoken over each shot"""
import json, anim
W=json.load(open('../voice/words_en.json',encoding='utf-8')); out=['SCP-019 THE MONSTER POT: shot list (start, shot, length in seconds, the words over it)','']
for a,n in anim.SHOTS:
    d=anim.DUR[n]; s=' '.join(w[0] for w in W if a<=w[1]<a+d); out.append(f'{a:7.2f}  {n:<5}{d:7.2f}  {s or ("chapter card" if n.startswith("CH") else "")}'.rstrip())
open('../shotlist.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
