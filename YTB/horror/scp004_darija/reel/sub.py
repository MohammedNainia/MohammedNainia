def sub(fn,L):
    s=open(fn,encoding='utf8').read()
    for a,b in L: assert a in s,(fn,a[:80]); s=s.replace(a,b)
    open(fn,'w',encoding='utf8').write(s)
