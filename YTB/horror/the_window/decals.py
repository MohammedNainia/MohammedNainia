"""Decals for Haru #12 "The Window" (blocky style). Adds to the shared set in blender/library/textures/blocky.
  python decals.py
Nan's faces: eyes closed (the vigil), the left lid open a crack (the clue), both eyes open with her teeth clenched
(the morning). Her left is the image's right (she faces the viewer). Plus her photo on the mantel and a bruise mark."""
import os
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blender', 'library', 'textures', 'blocky')
INK = (18, 16, 18, 255)


def blank(w=512, h=512): return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def save(im, name): im.save(os.path.join(OUT, name + '.png')); print(name)


def nan(name, left='closed', right='closed', mouth='line'):
    im = blank(); d = ImageDraw.Draw(im); ey = 250
    for s, state in ((-1, right), (1, left)):                      # s = +1 is her left (image right)
        cx = 256 + s * 92
        if state == 'closed':
            d.arc((cx - 32, ey - 16, cx + 32, ey + 18), 20, 160, fill=INK, width=8)
        elif state == 'crack':                                     # a sliver of eye under the lid
            d.chord((cx - 30, ey - 8, cx + 30, ey + 14), 0, 180, fill=(245, 242, 232, 255), outline=INK, width=5)
            d.ellipse((cx - 7, ey - 2, cx + 7, ey + 12), fill=INK)
            d.line((cx - 32, ey - 2, cx + 32, ey - 2), fill=INK, width=8)
        elif state == 'open':                                      # wide and fixed
            d.ellipse((cx - 30, ey - 30, cx + 30, ey + 30), fill=(245, 242, 232, 255), outline=INK, width=6)
            d.ellipse((cx - 10, ey - 6, cx + 10, ey + 14), fill=INK)
        d.line((cx - 30, ey - 70, cx + 30, ey - 64 if s < 0 else ey - 76), fill=(120, 116, 112, 255), width=7)   # thin grey brows
    for k in range(3):                                             # age lines
        d.arc((150 + k * 6, 300 + k * 8, 210, 340 + k * 8), 200, 260, fill=(150, 110, 95, 160), width=4)
        d.arc((302, 300 + k * 8, 362 - k * 6, 340 + k * 8), 280, 340, fill=(150, 110, 95, 160), width=4)
    my = 372
    if mouth == 'line': d.line((222, my, 290, my), fill=(90, 50, 55, 255), width=8)
    elif mouth == 'teeth':                                         # clenched: a bar of teeth, a dark scrap caught in them
        d.rounded_rectangle((206, my - 22, 306, my + 22), 10, fill=INK)
        d.rectangle((214, my - 14, 298, my + 14), fill=(232, 226, 205, 255))
        for x in range(222, 298, 14): d.line((x, my - 14, x, my + 14), fill=(160, 150, 130, 255), width=2)
        d.line((214, my, 298, my), fill=(120, 110, 95, 255), width=3)
    save(im, name)


nan('nan_closed')
nan('nan_crack', left='crack')
nan('nan_open', left='open', right='open', mouth='teeth')

# her photo on the mantel: a younger Nan, smiling, in a wooden frame
im = Image.new('RGBA', (384, 480), (70, 46, 28, 255)); d = ImageDraw.Draw(im)
d.rectangle((26, 26, 358, 454), fill=(196, 178, 140, 255))
d.rectangle((120, 260, 264, 454), fill=(110, 70, 90, 255))           # her cardigan
d.rectangle((126, 110, 258, 250), fill=(232, 200, 170, 255))         # block head
d.rectangle((118, 92, 266, 126), fill=(160, 150, 145, 255)); d.rectangle((118, 92, 136, 200), fill=(160, 150, 145, 255))
d.rectangle((248, 92, 266, 200), fill=(160, 150, 145, 255))
for cx in (166, 218): d.ellipse((cx - 8, 160, cx + 8, 178), fill=INK)
d.arc((166, 186, 218, 226), 20, 160, fill=INK, width=6)
im = im.filter(ImageFilter.GaussianBlur(0.6)); d = ImageDraw.Draw(im)
for y in range(26, 454, 3): d.line((26, y, 358, y), fill=(0, 0, 0, 18))   # old print grain
save(im, 'nan_photo')

# the mark on her temple
im = blank(256, 256); d = ImageDraw.Draw(im)
d.rounded_rectangle((70, 100, 190, 150), 20, fill=(95, 50, 70, 230))
im = im.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(im)
d.rounded_rectangle((86, 114, 174, 136), 10, fill=(110, 40, 50, 220))
save(im, 'temple_mark')

# the thumbnail: her right eye shut, her left eye wide open and looking straight at you
nan('nan_stare', left='open', right='closed')
