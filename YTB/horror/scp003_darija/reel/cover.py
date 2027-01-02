"""Facebook cover: the woman of hair at his shoulder, with the rule"""
import cv2, numpy as np, post
from grade import grade
post.BIG += ('حيد يدك',); out = []
for k, (sh, f) in enumerate((('lean', 27), ('lean', 33), ('mother', 50), ('real', 50))):
    i = np.clip(grade(f'{post.H}/exr/{sh}_{f:03d}.exr', sh, 7), 0, 1); j = i.copy()
    for s, y, c in (('ما تحيدش', 300, (.99, .94, .84)), ('يدك', 470, (.55, .90, 1))): post.BIG += (s,); al, ed = post.caption(s, 1); R = j[y - 210:y + 210]; j[y - 210:y + 210] = R * (1 - ed[..., None] * .92) * (1 - al[..., None]) + np.float32(c) * al[..., None]
    for n, q in (('', i), ('_words', j)): cv2.imwrite(f'cover_{k + 1}{n}.jpg', (np.clip(q, 0, 1)[..., ::-1] * 255).astype(np.uint8), [1, 93])
    out += [i if k > 1 else j, j if k < 1 else None][:1]
cv2.imwrite('covers.jpg', cv2.hconcat([cv2.resize((np.clip(i, 0, 1)[..., ::-1] * 255).astype(np.uint8), (486, 864), interpolation=cv2.INTER_AREA) for i in out]))
