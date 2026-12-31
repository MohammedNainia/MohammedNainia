"""Thumbnail for SCP-017 (long-form, 1280x720) from an Artlist image (Nano Banana 2) in our paper style (our frames as
references), built on the staircase shadow of Nosferatu (1922): the shadow's claws reach for the small black child.
    py thumb.py   ->  thumbs/thumb_<k>.jpg and thumbs/compare_text.jpg"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'thumbs'); G = os.path.join(T, 'art_gen')
FI = 'C:/Windows/Fonts/impact.ttf'
RED, WHITE, BLK = (235, 30, 32), (255, 255, 255), (0, 0, 0)
VARIANTS = {                                                             # key: (line 1, line 2)
    'a': ('WRONG', 'MONSTER'),
    'b': ('WATCH YOUR', 'SHADOW'),
    'c': ('STAY IN', 'THE LIGHT'),
    'd': ('BIG', 'MISTAKE'),
    'e': ('ONE SHADOW', "YOU'RE GONE"),
    'f': ('KEEP THE', 'LIGHTS ON'),
}
BOX_W, SIZE, X, Y = 470, 150, 34, 40


def base():
    im = ImageOps.fit(Image.open(os.path.join(G, 'gen_0.png')).convert('RGB'), (1280, 720), Image.LANCZOS)
    im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.1)).enhance(1.35)
    a = np.asarray(im).astype(float); x = np.linspace(0, 1, 1280)[None, :, None]
    a *= 1 - 0.45 * np.clip(1 - x / 0.42, 0, 1); a *= np.array([1.0, .96, .86])          # darker wall behind the title, warmer light
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))


done = []
for k, (l1, l2) in VARIANTS.items():
    im = base(); d = ImageDraw.Draw(im); size = SIZE
    while max(d.textlength(s, font=ImageFont.truetype(FI, size)) for s in (l1, l2)) > BOX_W: size -= 2
    f = ImageFont.truetype(FI, size)
    d.text((X, Y), l1, font=f, fill=WHITE, stroke_width=9, stroke_fill=BLK)
    d.text((X, Y + int(size * 1.03)), l2, font=f, fill=RED, stroke_width=9, stroke_fill=BLK)
    ft = ImageFont.truetype(FI, 44); tw = d.textlength('SCP-017', font=ft); x = 34; y = 630
    d.rectangle((x, y, x + tw + 26, y + 58), fill=RED); d.text((x + 13, y + 29), 'SCP-017', font=ft, fill=WHITE, anchor='lm')
    im.save(os.path.join(T, f'thumb_{k}.jpg'), quality=92); done.append((k, im))
S = Image.new('RGB', (2 * 644, 3 * 364), WHITE); dd = ImageDraw.Draw(S)
for n, (k, im) in enumerate(done):
    x, y = (n % 2) * 644, (n // 2) * 364; S.paste(im.resize((640, 360), Image.LANCZOS), (x, y))
    dd.text((x + 600, y + 300), k, font=ImageFont.truetype(FI, 44), fill=(255, 230, 0), stroke_width=3, stroke_fill=BLK)
S.save(os.path.join(T, 'compare_text.jpg'), quality=90); print([k for k, _ in done])
FINAL = 'a'                                                             # chosen: "WRONG MONSTER"
dict(done)[FINAL].save(os.path.join(HERE, 'thumb_en_1280x720.jpg'), quality=92); print('final', FINAL)
