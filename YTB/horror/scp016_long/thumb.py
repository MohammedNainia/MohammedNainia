"""Thumbnail for SCP-016 (long-form, 1280x720) from an Artlist image (Nano Banana 2) in our paper style (our frames as
references), built on the Mona Lisa: Nora in the pose, calm smile, red threads in her eyes. gen_0: the chosen image.
    py thumb.py   ->  thumbs/thumb_<k>.jpg and thumbs/compare_text.jpg"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'thumbs'); G = os.path.join(T, 'art_gen')
FI = 'C:/Windows/Fonts/impact.ttf'
RED, WHITE, BLK = (235, 30, 32), (255, 255, 255), (0, 0, 0)
VARIANTS = {                                                             # key: (line 1, line 2)
    'a': ("SHE'S NOT", 'SICK'),
    'b': ('SHE FEELS', 'FINE'),
    'c': ('LOOK AT', 'HER EYES'),
    'd': ("DON'T BE", 'AFRAID'),
    'e': ('IT CAN', 'HEAR FEAR'),
    'f': ('JUST', 'A COLD'),
}
CROP = (0.10, 0.045, 1.0, 0.945)
EYES = ((593, 144), (652, 144)); EW, EH = 25, 18; ZOOM = 1.32            # eye centres and half size on an 896 px wide copy
BOX_W, SIZE, X, Y = 560, 150, 34, 40


def base():
    src = Image.open(os.path.join(G, 'gen_0.png')).convert('RGB'); W, H = src.size; s = W / 896
    out = src.copy()
    for cx, cy in EYES:                                                  # bigger eyes: they must read on a phone
        w, h = int(EW * s), int(EH * s); x, y = int(cx * s), int(cy * s)
        e = src.crop((x - w, y - h, x + w, y + h)).resize((int(2 * w * ZOOM), int(2 * h * ZOOM)), Image.LANCZOS)
        e = ImageEnhance.Brightness(ImageEnhance.Color(e).enhance(1.25)).enhance(1.12)
        m = Image.new('L', e.size, 0); p = int(5 * s)
        ImageDraw.Draw(m).ellipse((p, p, e.size[0] - p, e.size[1] - p), fill=255)
        out.paste(e, (x - e.size[0] // 2, y - e.size[1] // 2), m.filter(ImageFilter.GaussianBlur(1.6 * s)))
    im = ImageOps.fit(out.crop((int(CROP[0] * W), int(CROP[1] * H), int(CROP[2] * W), int(CROP[3] * H))), (1280, 720), Image.LANCZOS)
    return ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.0)).enhance(1.08)).enhance(1.12)


done = []
for k, (l1, l2) in VARIANTS.items():
    im = base(); d = ImageDraw.Draw(im); size = SIZE
    while max(d.textlength(s, font=ImageFont.truetype(FI, size)) for s in (l1, l2)) > BOX_W: size -= 2
    f = ImageFont.truetype(FI, size)
    d.text((X, Y), l1, font=f, fill=WHITE, stroke_width=9, stroke_fill=BLK)
    d.text((X, Y + int(size * 1.03)), l2, font=f, fill=RED, stroke_width=9, stroke_fill=BLK)
    ft = ImageFont.truetype(FI, 44); tw = d.textlength('SCP-016', font=ft); x = 34; y = 630
    d.rectangle((x, y, x + tw + 26, y + 58), fill=RED); d.text((x + 13, y + 29), 'SCP-016', font=ft, fill=WHITE, anchor='lm')
    im.save(os.path.join(T, f'thumb_{k}.jpg'), quality=92); done.append((k, im))
S = Image.new('RGB', (2 * 644, 3 * 364), WHITE); dd = ImageDraw.Draw(S)
for n, (k, im) in enumerate(done):
    x, y = (n % 2) * 644, (n // 2) * 364; S.paste(im.resize((640, 360), Image.LANCZOS), (x, y))
    dd.text((x + 600, y + 300), k, font=ImageFont.truetype(FI, 44), fill=(255, 230, 0), stroke_width=3, stroke_fill=BLK)
S.save(os.path.join(T, 'compare_text.jpg'), quality=90); print([k for k, _ in done])
FINAL = 'b'                                                             # chosen: "SHE FEELS FINE"
dict(done)[FINAL].save(os.path.join(HERE, 'thumb_en_1280x720.jpg'), quality=92); print('final', FINAL)
