"""Thumbnail for SCP-011 THE STONE SOLDIER (long-form, 1280x720) from Artlist images (Nano Banana 2), a homage to the
"Distracted Boyfriend" meme in our paper style (our frames as references): gen_0..3 in thumbs/art_gen/gen_<i>.png.
    py thumb.py   ->  thumbs/thumb_<k>.jpg and thumbs/compare_text.jpg"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'thumbs'); G = os.path.join(T, 'art_gen')
FI = 'C:/Windows/Fonts/impact.ttf'
RED, WHITE, BLK = (225, 28, 30), (255, 255, 255), (0, 0, 0)

# key: (image, layout, line 1, line 2)   gen_0..7 = first tries (his face big; three in a row); gen_8..11 = the meme's poses
VARIANTS = {                                                                   # gen_8..11 = the meme's exact poses
    'g': (10, 'top', "HE'S", 'JEALOUS'),
    'h': (11, 'top', "HE'S", 'JEALOUS'),
    'i': (10, 'top', 'WHO IS', 'HE?'),
    'j': (9, 'top', "DON'T LOOK", 'AT HIM'),
    'k': (8, 'top', "HE'S", 'JEALOUS'),
    'l': (10, 'bare', '', ''),
}


def base(i, layout):
    im = ImageOps.fit(Image.open(os.path.join(G, f'gen_{i}.png')).convert('RGB'), (1280, 720), Image.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.1); im = ImageEnhance.Color(im).enhance(1.06)
    sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh)
    if layout == 'top':
        for y in range(230): ds.line([(0, y), (1279, y)], fill=int(190 * (1 - y / 230) ** 1.2))
    elif layout == 'topleft':
        for y in range(300):
            for x in range(0, 700, 4): ds.line([(x, y), (x + 3, y)], fill=int(180 * (1 - y / 300) ** 1.1 * (1 - x / 700) ** 0.8))
    return Image.composite(Image.new('RGB', im.size, BLK), im, sh)


def fit(d, s, size, w):
    while d.textlength(s, font=ImageFont.truetype(FI, size)) > w: size -= 4
    return ImageFont.truetype(FI, size)


def tag(d, x, y, right=False):
    f = ImageFont.truetype(FI, 44); tw = d.textlength('SCP-011', font=f)
    if right: x = x - tw - 26
    d.rectangle((x, y, x + tw + 26, y + 58), fill=RED); d.text((x + 13, y + 29), 'SCP-011', font=f, fill=WHITE, anchor='lm')


done = []
for k, (i, layout, l1, l2) in VARIANTS.items():
    im = base(i, layout); d = ImageDraw.Draw(im)
    if layout == 'top':
        size = 132
        while True:
            f = ImageFont.truetype(FI, size); w1 = d.textlength(l1 + ' ', font=f); w2 = d.textlength(l2, font=f)
            if w1 + w2 <= 1180: break
            size -= 4
        x = (1280 - w1 - w2) / 2; y = 18
        d.text((x, y), l1 + ' ', font=f, fill=WHITE, stroke_width=9, stroke_fill=BLK)
        d.text((x + w1, y), l2, font=f, fill=RED, stroke_width=9, stroke_fill=BLK)
        tag(d, 1244, 650, right=True)
    elif layout == 'topleft':
        f = ImageFont.truetype(FI, 118); w1 = d.textlength(l1 + ' ', font=f); w2 = d.textlength(l2, font=f)
        if w1 + w2 > 640: f = fit(d, l1 + ' ' + l2, 118, 640); w1 = d.textlength(l1 + ' ', font=f)
        d.text((34, 20), l1 + ' ', font=f, fill=WHITE, stroke_width=9, stroke_fill=BLK)
        d.text((34 + w1, 20), l2, font=f, fill=RED, stroke_width=9, stroke_fill=BLK)
        tag(d, 40, 650)
    p = os.path.join(T, f'thumb_{k}.jpg'); im.save(p, quality=92); done.append((k, im))
S = Image.new('RGB', (2 * 644, 3 * 364), (255, 255, 255)); dd = ImageDraw.Draw(S)
for n, (k, im) in enumerate(done):
    x, y = (n % 2) * 644, (n // 2) * 364; S.paste(im.resize((640, 360)), (x, y)); dd.text((x + 10, y + 8), k, font=ImageFont.truetype(FI, 40), fill=(255, 230, 0), stroke_width=3, stroke_fill=BLK)
S.save(os.path.join(T, 'compare_text.jpg'), quality=88); print([k for k, _ in done])
