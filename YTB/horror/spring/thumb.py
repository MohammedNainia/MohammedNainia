"""Thumbnail for "One Bubble" (no Haru): the spring glowing in the dark, a dead leaf in it half brought back to life,
fire creeping in from the edges. The question it plants: what water does that, and why burn it?
    py thumb.py   ->  thumb_en_1080x1920.jpg (+ .png)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import P

TH = (540, 1080); cam = (540, 1080, 1.15)
a = anim.compose('thumb2', cam, [P('ground'), P('leaf_dead'), P('leaf_green'), P('bub0'), P('bub1'), P('bub2'), P('fire', alpha=0.9)])
anim.glow(a, TH[0], TH[1] + 160, 420, (90, 255, 220), 0.3, cam)                               # the water, glowing from below
anim.glow(a, TH[0], TH[1] + 20, 40, (200, 255, 170), 0.8, cam); anim.glow(a, TH[0] + 120, TH[1] + 20, 140, (120, 255, 120), 0.25, cam)                           # life, along the leaf's edge
for x in (0, 1080): anim.glow(a, x, 1900, 420, (255, 90, 20), 0.6, cam)                      # the fire
a = anim.grade(a, 0.0, contrast=1.3, vig=1.1, tint=(0.95, 1.02, 1.02))
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 190)
for k, w in enumerate(("DON'T", 'TOUCH IT')):
    d.text((540, 200 + k * 190), w, font=f, fill=(255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
d.text((540, 1780), 'SCP-006', font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 190), fill=(225, 28, 30), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_en_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_en_1080x1920.jpg'), quality=88)
print('ok')
