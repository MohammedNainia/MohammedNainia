"""EXR -> display picture (bloom, tone curve, clay grade, grain). Shared by sheet.py (tests) and post.py (finals)"""
import math, numpy as np, cv2, OpenEXR
EXPO = {'toys': 1.6}
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def grade(p, sh, g, W=1080, H=1920):
    F = OpenEXR.File(p, separate_channels=True); ch = {}
    for q in F.parts: ch.update({k.split('.', 1)[1]: v.pixels.astype(np.float32) for k, v in q.channels.items()})
    c = np.nan_to_num(np.minimum(np.dstack([ch['Combined.' + k] for k in 'RGB']), 14))
    if c.shape[0] != H: c = cv2.resize(c, (W, H))
    YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); s = W / 1080
    b = cv2.resize(np.maximum(c - .9, 0), (270, 480), interpolation=cv2.INTER_AREA); gl = sum(cv2.GaussianBlur(b, (0, 0), q) * w for q, w in ((3, .5), (10, .38), (34, .30))); c = c + cv2.resize(gl, (W, H)) * .5
    x = c * EXPO.get(sh, 1.0); i = np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2); l = i.mean(2, keepdims=True); i = np.clip(l + (i - l) * 1.10, 0, 1); i = i * (1 - .30 * smooth(.45, 1.15, np.hypot((XX / W - .5) * 1.25, (YY / H - .5) * 1.5))[..., None])
    return i + cv2.GaussianBlur(np.random.default_rng(g).normal(0, .018, (H, W)).astype(np.float32), (0, 0), .7 * max(s, .6))[..., None]
