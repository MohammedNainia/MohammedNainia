"""Thumbnail for SCP-019 (long-form, 1280x720) from an Artlist image (Nano Banana 2) in our paper style (our frames as
references), built on the famous 1970s shark film poster: the swimmer is Boyd on the rim, the shark is the monster in the jar.
    py thumb.py [final]   ->  thumbs/thumb_<k>.jpg, thumbs/compare_text.jpg and (with a key) thumb_en_1280x720.jpg"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'thumbs'); G = os.path.join(T, 'art_gen')
FI = 'C:/Windows/Fonts/impact.ttf'
RED, WHITE, BLK = (235, 30, 32), (255, 255, 255), (0, 0, 0)
VARIANTS = {                                                             # key: (line 1, line 2)
    'a': ("DON'T", 'LOOK IN'),
    'b': ('ONE', 'EVERY HOUR'),
    'c': ('IT WENT', 'QUIET'),
    'd': ('NO', 'BOTTOM'),
    'e': ('20 MILLION', 'INSIDE'),
    'f': ("DON'T", 'LEAN IN'),
}
BOX_W, SIZE, X, Y = 500, 190, 34, 190


def base():
    im = Image.open(os.path.join(G, 'gen_0.png')).convert('RGB'); w, h = im.size; k = .97                     # almost the whole picture: swimmer, monster and jar wall
    im = im.crop((int(w * (1 - k)), int(h * (1 - k)), w, h)).resize((1280, 720), Image.LANCZOS)
    im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.06)).enhance(1.25); return ImageEnhance.Brightness(im).enhance(1.02)


done = []
for k, (l1, l2) in VARIANTS.items():
    im = base(); d = ImageDraw.Draw(im); y = Y
    for s, c in ((l1, WHITE), (l2, RED)):                                # each line as big as its space allows
        size = SIZE
        while d.textlength(s, font=ImageFont.truetype(FI, size)) > BOX_W: size -= 2
        f = ImageFont.truetype(FI, size); t = d.textbbox((X, 0), s, font=f); d.text((X, y - t[1]), s, font=f, fill=c, stroke_width=9, stroke_fill=BLK); y += t[3] - t[1] + 34
    ft = ImageFont.truetype(FI, 44); tw = d.textlength('SCP-019', font=ft); x = 34; y = 630
    d.rectangle((x, y, x + tw + 26, y + 58), fill=RED); d.text((x + 13, y + 29), 'SCP-019', font=ft, fill=WHITE, anchor='lm')
    im.save(os.path.join(T, f'thumb_{k}.jpg'), quality=92); done.append((k, im))
S = Image.new('RGB', (2 * 644, 3 * 364), WHITE); dd = ImageDraw.Draw(S)
for n, (k, im) in enumerate(done):
    x, y = (n % 2) * 644, (n // 2) * 364; S.paste(im.resize((640, 360), Image.LANCZOS), (x, y))
    dd.text((x + 600, y + 300), k, font=ImageFont.truetype(FI, 44), fill=(255, 230, 0), stroke_width=3, stroke_fill=BLK)
P = Image.new('RGB', (3 * 330, 2 * 190), WHITE); [P.paste(im.resize((320, 180), Image.LANCZOS), ((n % 3) * 330, (n // 3) * 190)) for n, (k, im) in enumerate(done)]; P.save(os.path.join(T, 'phone.jpg'), quality=90)
S.save(os.path.join(T, 'compare_text.jpg'), quality=90); print([k for k, _ in done])
if len(sys.argv) > 1: dict(done)[sys.argv[1]].save(os.path.join(HERE, 'thumb_en_1280x720.jpg'), quality=92); print('final', sys.argv[1])
