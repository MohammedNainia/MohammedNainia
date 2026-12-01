"""Thumbnails for "Don't Stop for Her": her face on the windscreen, the crack, two words (English and Darija).
    py thumb.py   ->  thumb_en_1080x1920.jpg, thumb_ary_1080x1920.jpg (+ .png)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import P
import arabic_reshaper
from bidi.algorithm import get_display

cam = (540, 820, 1.2)
a = anim.compose('glass', cam, [P('hair'), P('face'), P('crack'), P('dash')])
anim.glow(a, 540, 1700, 500, (255, 236, 190), 0.25, cam)
a = anim.grade(a, 0.0, contrast=1.16, vig=0.9)
base = Image.fromarray(a.astype(np.uint8))
for lang, words in (('en', ("DON'T", 'STOP')), ('ary', ('ما', 'توقفش'))):
    im = base.copy(); d = ImageDraw.Draw(im)
    f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf' if lang == 'en' else 'C:/Windows/Fonts/arialbd.ttf', 240 if lang == 'en' else 220)
    for k, w in enumerate(words):
        if lang == 'ary': w = get_display(arabic_reshaper.reshape(w))
        d.text((540, 1500 + k * 240), w, font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0), anchor='mm')
    im.save(os.path.join(HERE, f'thumb_{lang}_1080x1920.png')); im.save(os.path.join(HERE, f'thumb_{lang}_1080x1920.jpg'), quality=88)
print('ok')
