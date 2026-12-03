"""before / after: the old Haru (Don't Let Go) next to the new jointed puppet"""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import puppet as p
SP = os.path.join(HERE, '..', 'livingroom', 'art', 'out', 'sprites')
F = ImageFont.truetype('C:/Windows/Fonts/impact.ttf', 120); f2 = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 44)
# before: the bust and the seated Haru from the last reel
b = p.stage(); M = json.load(open(os.path.join(SP, 'haru', 'meta.json')))
for k in ('body', 'f_wide'): b.alpha_composite(Image.open(os.path.join(SP, 'haru', k + '.png')), tuple(M[k]))
before = b.convert('RGB').resize((1080, 1920), Image.LANCZOS)
# after: the puppet, her bare right hand reaching out (the SCP-003 moment), the left gloved
a = p.stage()
p.Haru(600, 500, 0.9, sh_r=-18, el_r=-22, hand_r='reach', glove_r=False, view_r='palm', sh_l=10, el_l=24, hand_l='relaxed', face='wide', hip_r=-5, hip_l=6, kn_l=-4).render(a)
after = a.convert('RGB').resize((1080, 1920), Image.LANCZOS)
close = a.crop((300, 180, 300 + 1500, 180 + 2667)).convert('RGB').resize((1080, 1920), Image.LANCZOS)
S = Image.new('RGB', (3240, 1920)); S.paste(before, (0, 0)); S.paste(after, (1080, 0)); S.paste(close, (2160, 0))
d = ImageDraw.Draw(S)
for x, t in ((540, 'BEFORE'), (1620, 'AFTER'), (2700, 'AFTER, CLOSER')): d.text((x, 110), t, font=F, fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0), anchor='mm')
d.line((1080, 0, 1080, 1920), fill=(255, 255, 255), width=6); d.line((2160, 0, 2160, 1920), fill=(255, 255, 255), width=6)
S.save(os.path.join(HERE, 'out', 'before_after.jpg'), quality=90)
# a close-up of the new hands at the size they would fill a shot
c = p.stage(13)
for i, (nm, g, v, sd) in enumerate((('reach', False, 'back', 1), ('reach', False, 'palm', -1), ('relaxed', True, 'back', 1), ('grip', False, 'back', 1))):
    L = p.Layer(70 + i); p.hand(L, (270 + (i % 2) * 540, 260 + (i // 2) * 860), 0, nm, 4.0, p.GLOVE if g else p.SKIN, side=sd, glove=g, view=v)
    im, off = p.card(L); c.alpha_composite(im, off)
c.convert('RGB').resize((1080, 1920), Image.LANCZOS).save(os.path.join(HERE, 'out', 'hands_close.jpg'), quality=90)
print('ok')
