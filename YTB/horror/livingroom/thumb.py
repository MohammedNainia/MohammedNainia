"""Thumbnail for "Don't Let Go": the hand of braided hair closing round her orange glove, red light; two words.
    py thumb.py   ->  thumb_en_1080x1920.jpg (+ .png)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import P

cam = (540, 1260, 1.35)
a = anim.compose('dark', cam, [P('glove'), P('hair', dy=360, sx=0.86, pivot=(540, 1300))])
anim.glow(a, 540, 1250, 520, (255, 60, 40), 0.18, cam)
anim.glow(a, 540, 1050, 200, (255, 170, 130), 0.22, cam)
a = anim.grade(a, 0.0, contrast=1.25, vig=1.05, tint=(1.2, 0.62, 0.55))
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 230)
for k, w in enumerate(("DON'T", 'LET GO')):
    d.text((540, 200 + k * 230), w, font=f, fill=(255, 255, 255), stroke_width=12, stroke_fill=(0, 0, 0), anchor='mm')
d.text((540, 1760), 'SCP-002', font=ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 150), fill=(220, 30, 34), stroke_width=10, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_en_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_en_1080x1920.jpg'), quality=88)
print('ok')
