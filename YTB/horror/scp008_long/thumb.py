"""Thumbnail for SCP-008 THE ZOMBIE PLAGUE (long-form, 1280x720) from Artlist images (Nano Banana 2, frames of our
own render as references): 0 the infected worker in the red corridor, 1 the torn glove and the 008 vial, 2 the grey hand
on the porthole. Images in thumbs/art_gen/gen_<i>.png.
    py thumb.py   ->  thumbs/thumb_<k>.jpg and thumbs/compare_text.jpg"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'thumbs'); G = os.path.join(T, 'art_gen')
FI = 'C:/Windows/Fonts/impact.ttf'
RED, WHITE, BLK = (225, 28, 30), (255, 255, 255), (0, 0, 0)

# key: (image, layout, line 1, line 2)
#   'top'   = one line across the dark band at the top
#   'right' = two lines stacked over the CCTV frame
#   'left'  = two lines stacked in the dark left side, the tag above
VARIANTS = {
    'a': (0, 'left', 'ONE', 'SCRATCH'),
    'b': (0, 'left', 'IT GETS', 'BACK UP'),
    'c': (2, 'left', "DON'T", 'OPEN IT'),
    'd': (1, 'left', 'ONE', 'SCRATCH'),
    # round 2: homage to the chained "DON'T OPEN DEAD INSIDE" doors (gen_3 already carries SCP-008 + the door words)
    'e': (3, 'bare', '', ''),
    'f': (3, 'notag', 'ONE', 'SCRATCH'),
    'g': (3, 'notag', '3 HOURS', 'TO TURN'),
}
ONLY = 'efg'


def base(i, layout):
    im = ImageOps.fit(Image.open(os.path.join(G, f'gen_{i}.png')).convert('RGB'), (1280, 720), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.12); im = ImageEnhance.Color(im).enhance(1.08)
    sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh)
    if layout == 'top':                                                        # darken the top band behind the words
        for y in range(240): ds.line([(0, y), (1279, y)], fill=int(190 * (1 - y / 240) ** 1.2))
    elif layout in ('left', 'notag'):                                          # darken the left side
        for x in range(620): ds.line([(x, 0), (x, 719)], fill=int(170 * (1 - x / 620) ** 1.3))
    elif layout == 'bare':
        pass
    else:                                                                      # darken the top right corner
        for x in range(640):
            ds.line([(1279 - x, 0), (1279 - x, 380)], fill=int(200 * (1 - x / 640) ** 1.2))
        for y in range(380, 470):
            row = sh.crop((0, 379, 1280, 380)).point(lambda v, k=(470 - y) / 90: int(v * k)); sh.paste(row, (0, y))
    return Image.composite(Image.new('RGB', im.size, BLK), im, sh)


def fit(d, s, size, w):
    while d.textlength(s, font=ImageFont.truetype(FI, size)) > w: size -= 4
    return ImageFont.truetype(FI, size)


def tag(d, x, y, right=False):
    f = ImageFont.truetype(FI, 44); tw = d.textlength('SCP-008', font=f)
    if right: x = x - tw - 26
    d.rectangle((x, y, x + tw + 26, y + 58), fill=RED); d.text((x + 13, y + 29), 'SCP-008', font=f, fill=WHITE, anchor='lm')


done = []
for k, (i, layout, l1, l2) in VARIANTS.items():
    if k not in ONLY: continue
    im = base(i, layout); d = ImageDraw.Draw(im)
    if layout == 'top':
        size = 132
        while True:
            f = ImageFont.truetype(FI, size); w1 = d.textlength(l1 + ' ', font=f); w2 = d.textlength(l2, font=f)
            if w1 + w2 <= 1180: break
            size -= 4
        x = (1280 - w1 - w2) / 2; y = 22
        d.text((x, y), l1 + ' ', font=f, fill=WHITE, stroke_width=9, stroke_fill=BLK)
        d.text((x + w1, y), l2, font=f, fill=RED, stroke_width=9, stroke_fill=BLK)
        tag(d, 1244, 650, right=True)
    elif layout == 'bare':
        pass
    elif layout == 'notag':
        w = 330; xx = 40
        f1, f2 = fit(d, l1, 150, w), fit(d, l2, 150, w)
        y0 = 360 - (f1.size + f2.size) // 2
        d.text((xx - 4, y0), l1, font=f1, fill=WHITE, stroke_width=9, stroke_fill=BLK)
        d.text((xx - 4, y0 + f1.size + 4), l2, font=f2, fill=RED, stroke_width=9, stroke_fill=BLK)
    elif layout == 'left':
        w = 500; xx = 40
        tag(d, xx, 150)
        f1, f2 = fit(d, l1, 150, w), fit(d, l2, 150, w)
        d.text((xx - 4, 216), l1, font=f1, fill=WHITE, stroke_width=9, stroke_fill=BLK)
        d.text((xx - 4, 216 + f1.size + 4), l2, font=f2, fill=RED, stroke_width=9, stroke_fill=BLK)
    else:
        w = 520; xx = 1244
        tag(d, xx, 34, right=True)
        f1, f2 = fit(d, l1, 132, w), fit(d, l2, 132, w)
        d.text((xx, 100), l1, font=f1, fill=WHITE, stroke_width=9, stroke_fill=BLK, anchor='ra')
        d.text((xx, 100 + f1.size + 2), l2, font=f2, fill=RED, stroke_width=9, stroke_fill=BLK, anchor='ra')
    im.save(os.path.join(T, f'thumb_{k}.jpg'), quality=92); done.append(k)

ims = [Image.open(os.path.join(T, f'thumb_{k}.jpg')).resize((640, 360)) for k in done]
S = Image.new('RGB', (2 * 644, ((len(ims) + 1) // 2) * 364))
for n, im in enumerate(ims): S.paste(im, ((n % 2) * 644, (n // 2) * 364))
S.save(os.path.join(T, 'compare_text.jpg'), quality=85); print('thumbs', done)
