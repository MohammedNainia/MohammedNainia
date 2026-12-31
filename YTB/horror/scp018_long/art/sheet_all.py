import sys, os, json
from PIL import Image, ImageDraw
d='out/sprites'; ims=[]
def one(n, names):
    m=json.load(open(f'{d}/{n}/meta.json'))['pieces']; c=Image.open(f'{d}/{n}/plate.jpg').convert('RGBA')
    for k in names or m: c.alpha_composite(Image.open(f'{d}/{n}/{k}.png'), tuple(max(0,v) for v in m[k])) if min(m[k])>=0 else c.paste(Image.open(f'{d}/{n}/{k}.png'),tuple(m[k]),Image.open(f'{d}/{n}/{k}.png'))
    return c.convert('RGB').resize((640,360))
out=sys.argv[1]
for a in sys.argv[2:]:
    n,_,k=a.partition(':'); im=one(n,k.split('+') if k else []); ImageDraw.Draw(im).text((8,6),a,fill=(255,0,0)); ims.append(im)
S=Image.new('RGB',(3*640,-(-len(ims)//3)*360))
for i,im in enumerate(ims): S.paste(im,(i%3*640,i//3*360))
S.save(out,quality=85)
