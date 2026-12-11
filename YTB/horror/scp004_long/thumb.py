"""Thumbnail for SCP-004 THE 12 RUSTY KEYS AND THE DOOR (long-form, 1280x720) from the Artlist images
(Nano Banana 2, frames of our own render as references; the Squid Game line-up, user pick B). Images in thumbs/art_gen/gen_<i>.png.
    py thumb.py   ->  thumbs/thumb_<k>.jpg and thumbs/compare_text.jpg"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'thumbs'); G = os.path.join(T, 'art_gen')
FI = 'C:/Windows/Fonts/impact.ttf'
RED, WHITE, BLK = (225, 28, 30), (255, 255, 255), (0, 0, 0)

# key: (image, side for the words, line 1, line 2, width of the text block)
VARIANTS = {
    'a': (3, 'left', 'ONLY 2', 'CAME BACK', 470),
    'b': (0, 'left', 'ONLY 2', 'CAME BACK', 450),
    'c': (0, 'right', 'ONLY 2', 'CAME BACK', 440),
    'd': (3, 'left', '12 KEYS', '1 DOOR', 470),
}


def base(i, side):
    im = ImageOps.fit(Image.open(os.path.join(G, f'gen_{i}.png')).convert('RGB'), (1280, 720), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.15); im = ImageEnhance.Color(im).enhance(1.1)
    sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh)                  # darken the corner behind the words
    for x in range(560):
        X = x if side == 'left' else 1279 - x
        ds.line([(X, 0), (X, 420)], fill=int(200 * (1 - x / 560) ** 1.3))
    for y in range(420, 520):                                                  # fade the darkening out downward
        row = sh.crop((0, 419, 1280, 420)).point(lambda v, k=(520 - y) / 100: int(v * k)); sh.paste(row, (0, y))
    return Image.composite(Image.new('RGB', im.size, BLK), im, sh)


def fit(d, s, size, w):
    while d.textlength(s, font=ImageFont.truetype(FI, size)) > w: size -= 4
    return ImageFont.truetype(FI, size)


done = []
for k, (i, side, l1, l2, w) in VARIANTS.items():
    im = base(i, side); d = ImageDraw.Draw(im)
    x0 = 36 if side == 'left' else 1280 - 36 - w
    f = ImageFont.truetype(FI, 50); tw = d.textlength('SCP-004', font=f)               # the tag, a red box
    tx = x0 if side == 'left' else 1244 - tw - 30
    d.rectangle((tx, 34, tx + tw + 30, 100), fill=RED); d.text((tx + 15, 67), 'SCP-004', font=f, fill=WHITE, anchor='lm')
    f1, f2 = fit(d, l1, 128, w), fit(d, l2, 104, w)
    an = 'la' if side == 'left' else 'ra'; xx = x0 - 4 if side == 'left' else 1244
    d.text((xx, 106), l1, font=f1, fill=WHITE, stroke_width=9, stroke_fill=BLK, anchor=an)
    d.text((xx, 106 + f1.size + 2), l2, font=f2, fill=RED, stroke_width=9, stroke_fill=BLK, anchor=an)
    im.save(os.path.join(T, f'thumb_{k}.jpg'), quality=92); done.append(k)

ims = [Image.open(os.path.join(T, f'thumb_{k}.jpg')).resize((640, 360)) for k in done]
S = Image.new('RGB', (2 * 644, ((len(ims) + 1) // 2) * 364))
for n, im in enumerate(ims): S.paste(im, ((n % 2) * 644, (n // 2) * 364))
S.save(os.path.join(T, 'compare_text.jpg'), quality=85); print('thumbs', done)
