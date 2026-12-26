"""Look at the pieces of a set one by one over its plate.   py peek.py <set> [piece ...]  ->  out/check/peek_<set>.jpg"""
import os, sys, json
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); n = sys.argv[1]; d = os.path.join(HERE, 'out', 'sprites', n)
meta = json.load(open(os.path.join(d, 'meta.json')))['pieces']; names = sys.argv[2:] or list(meta)
pl = Image.open(os.path.join(d, 'plate.jpg')).convert('RGBA'); ims = []
for k in names:
    c = pl.copy(); im = Image.open(os.path.join(d, k + '.png')); c.alpha_composite(im, tuple(meta[k])); ims.append(c.convert('RGB').resize((640, 360)))
cols = 3; S = Image.new('RGB', (cols * 644, ((len(ims) + cols - 1) // cols) * 364), (255, 255, 255))
for i, im in enumerate(ims): S.paste(im, ((i % cols) * 644, (i // cols) * 364))
os.makedirs(os.path.join(HERE, 'out', 'check'), exist_ok=True); S.save(os.path.join(HERE, 'out', 'check', 'peek_' + n + '.jpg'), quality=85); print(names)
