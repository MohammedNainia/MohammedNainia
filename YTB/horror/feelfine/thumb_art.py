"""Thumbnail for "I Feel Fine" (SCP-008) from the Artlist images (Nano Banana 2, our reel frames as references).
Artlist folder "SCP-008 reel"; images saved in thumbs/art_gen/gen_<i>.png.
    py thumb_art.py   ->  thumbs/art_<i>.jpg, thumbs/art_compare.jpg"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'thumbs'); G = os.path.join(T, 'art_gen')
FI = 'C:/Windows/Fonts/impact.ttf'; RED, WHITE, BLK = (225, 28, 30), (255, 255, 255), (0, 0, 0)
L1, L2 = 'I FEEL', 'FINE'


def fit(d, s, size, w):
    while d.textlength(s, font=ImageFont.truetype(FI, size)) > w: size -= 6
    return ImageFont.truetype(FI, size)


done = []
for i in range(4):
    p = os.path.join(G, f'gen_{i}.png')
    if not os.path.exists(p): continue
    im = ImageOps.fit(Image.open(p).convert('RGB'), (1080, 1920), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FI, 80); tw = d.textlength('SCP-008', font=f)
    d.rectangle((60, 90, 60 + tw + 40, 200), fill=RED); d.text((80, 145), 'SCP-008', font=f, fill=WHITE, anchor='lm')
    f1, f2 = fit(d, L1, 230, 960), fit(d, L2, 330, 960)
    y = 1330
    d.text((540, y), L1, font=f1, fill=WHITE, stroke_width=12, stroke_fill=BLK, anchor='mm')
    d.text((540, y + f1.size * 0.55 + f2.size * 0.55), L2, font=f2, fill=RED, stroke_width=14, stroke_fill=BLK, anchor='mm')
    im.save(os.path.join(T, f'art_{i}.jpg'), quality=92); done.append(i)

ims = [Image.open(os.path.join(T, f'art_{i}.jpg')).resize((360, 640)) for i in done]
S = Image.new('RGB', (len(ims) * 364, 640))
for k, im in enumerate(ims): S.paste(im, (k * 364, 0))
S.save(os.path.join(T, 'art_compare.jpg'), quality=85); print('thumbs', done)
