old=open('../../scp003_darija/reel/set.py',encoding='utf8').read().split('\n')
m=[l for l in old if l.startswith('def metal')]
out=[l for l in old[1:35] if not l.startswith('# ---')]+m+open('set_body.py',encoding='utf8').read().split('\n')+old[258:290]
open('set.py','w',encoding='utf8').write('\n'.join(out).replace('KS=1.0, PIG=None)','KS=1.0, PIG=None, FEM=False, LONG=False, SCARF=None, BALD=False)'))
