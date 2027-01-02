"""Facebook cover: Youssef in front of the thing behind him.  blender -b -P reel.py -- --shot cover --frames 2 --spp 96 --out covr ; py cover.py"""
import cv2, numpy as np, post
from grade import grade
i = np.clip(grade(f'{post.H}/covr/cover_002.exr', 'cover', 7), 0, 1); j = i.copy()
yy = np.mgrid[0:1920, 0:1080][0][..., None]; j *= 1 - .45 * np.clip((yy - 1180) / 200, 0, 1)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper; from bidi.algorithm import get_display
for s, y, c in (('ولادي دفنوني', 1330, (.99, .94, .84)), ('وأنا باقي حي', 1505, (.55, 1, .50))):
    w = get_display(arabic_reshaper.reshape(s)); ft = ImageFont.truetype(post.FB, 142); im = [Image.new('L', (1080, 1920)) for _ in range(2)]
    for m, k in zip(im, (0, 14)): ImageDraw.Draw(m).text((540, y), w, font=ft, fill=255, anchor='mm', stroke_width=k, stroke_fill=255)
    al = np.asarray(im[0], np.float32)[..., None] / 255; ed = np.maximum(np.asarray(im[1], np.float32), np.asarray(im[1].filter(ImageFilter.GaussianBlur(18)), np.float32) * .8)[..., None] / 255; j = j * (1 - ed * .94) * (1 - al) + np.float32(c) * al
cv2.imwrite('cover.jpg', (np.clip(j, 0, 1)[..., ::-1] * 255).astype(np.uint8), [1, 94])
p = cv2.imread('cover.jpg'); cv2.imwrite('cover_check.jpg', cv2.hconcat([cv2.resize(p, (720, 1280), interpolation=cv2.INTER_AREA), cv2.copyMakeBorder(cv2.resize(p[240:1680], (225, 300), interpolation=cv2.INTER_AREA), 0, 980, 20, 20, 0)]))
