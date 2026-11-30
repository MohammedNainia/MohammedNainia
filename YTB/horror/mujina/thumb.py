"""Thumbnail for "Mujina": the bride's blank face full frame, moonlit, her hand just gone; two words.
    python thumb.py   ->  thumb_1080x1920.png / .jpg"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, 'art'))
import anim
from anim import P

cam = (540, 860, 1.55)
pcs = [P('wisps'), P('kimono'), P('neck'), P('hair_back'), P('face'), P('hair_front'), P('band'), P('pins'), P('hand', 0, 300)]
a = anim.compose('bride', cam, pcs)
anim.glow(a, 380, 760, 260, (190, 200, 240), 0.35, cam)                     # the moon on the face
a = anim.grade(a, 0.0, sepia=0.08, contrast=1.12, vig=0.9)
im = Image.fromarray(a.astype(np.uint8))
W, H = im.size                                                             # darker edges: only the face in the light
v = Image.new('L', (W, H), 0); ImageDraw.Draw(v).ellipse((-W * 0.15, H * 0.05, W * 1.15, H * 0.9), fill=255)
v = v.filter(ImageFilter.GaussianBlur(W // 5)); im = Image.composite(im, Image.new('RGB', (W, H), (0, 0, 0)), v)
d = ImageDraw.Draw(im); f = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 250)
d.text((540, 1500), 'NO', font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0), anchor='mm')
d.text((540, 1740), 'FACE', font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(0, 0, 0), anchor='mm')
im.save(os.path.join(HERE, 'thumb_1080x1920.png')); im.save(os.path.join(HERE, 'thumb_1080x1920.jpg'), quality=88)
print('thumb_1080x1920.png')
