"""Facebook cover options: clean pictures, and the chair with the first line of the reel"""
import cv2, numpy as np, post
from grade import grade
out = []
for k, (d, sh, f) in enumerate((('cov1', 'chair', 2), ('cov2', 'squeeze', 34), ('cov3', 'dial', 38))):
    i = np.clip(grade(f'{post.H}/{d}/{sh}_{f:03d}.exr', sh, 7), 0, 1); cv2.imwrite(f'cover_{k + 1}.jpg', (i[..., ::-1] * 255).astype(np.uint8), [1, 93]); out.append(i)
    if k == 0:
        post.BIG += ('هاد الكرسي', 'كان بنادم'); j = i.copy()
        for s, y, c in (('هاد الكرسي', 335, (.99, .94, .84)), ('كان بنادم', 505, (1, .42, .12))): al, ed = post.caption(s, 1); a, b = max(0, y - 210), y + 210; o = a - (y - 210); R = j[a:b]; j[a:b] = R * (1 - ed[o:, :, None] * .92) * (1 - al[o:, :, None]) + np.float32(c) * al[o:, :, None]
        cv2.imwrite('cover_1_words.jpg', (np.clip(j, 0, 1)[..., ::-1] * 255).astype(np.uint8), [1, 93]); out.append(j)
cv2.imwrite('covers.jpg', cv2.hconcat([cv2.resize((np.clip(i, 0, 1)[..., ::-1] * 255).astype(np.uint8), (486, 864), interpolation=cv2.INTER_AREA) for i in out]))
