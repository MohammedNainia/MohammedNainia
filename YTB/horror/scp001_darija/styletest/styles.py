"""Four looks from one acted render (exr/): py styles.py clay|oil|engrave|comic [frames]   -> out_<style>/0001.png..."""
import os, sys, numpy as np, cv2, OpenEXR
from multiprocessing import Pool
cv2.setNumThreads(1); H = os.path.dirname(os.path.abspath(__file__)); W_, H_ = 1080, 1920
YY, XX = np.mgrid[0:H_, 0:W_].astype(np.float32)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def load(f):
    F = OpenEXR.File(f'{H}/exr/{f:04d}.exr', separate_channels=True); ch = {}
    for p in F.parts: ch.update({k.split('.', 1)[1]: v.pixels.astype(np.float32) for k, v in p.channels.items()})
    c = np.dstack([ch['Combined.' + k] for k in 'RGB']); n = np.dstack([ch['Normal.' + k] for k in 'XYZ']); e = np.dstack([ch['Emission.' + k] for k in 'RGB']); return c, ch['Depth.Z'], n, e
def tone(c, ex): x = c * ex; return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2)
def base(f, ex=1.0):
    "graded picture 0..1 RGB, with desert haze and fire glow"
    c, z, n, e = load(f); c = np.minimum(c, 12)
    if f >= 28:
        d = np.where(z > 1e4, 260, z); k = (1 - np.exp(-np.maximum(d - 12, 0) / 420))[..., None]; c = c * (1 - .55 * k) + k * .55 * np.array([.020, .040, .062], np.float32)
    b = cv2.resize(np.maximum(c - .8, 0), (270, 480), interpolation=cv2.INTER_AREA); g = sum(cv2.GaussianBlur(b, (0, 0), s) * w for s, w in ((3, .5), (10, .4), (34, .35))); c = c + cv2.resize(g, (W_, H_)) * .55
    img = tone(c, ex); l = img.mean(2, keepdims=True); return np.clip(l + (img - l) * 1.12, 0, 1), z, n, e
def lum(i): return i @ np.array([.3, .55, .15], np.float32)
def vig(a=.35): return 1 - a * smooth(.45, 1.15, np.hypot((XX / W_ - .5) * 1.25, (YY / H_ - .5) * 1.5))[..., None]
def grain(f, a): r = np.random.default_rng(f); return cv2.GaussianBlur(r.normal(0, a, (H_, W_)).astype(np.float32), (0, 0), .7)[..., None]
EXP = lambda f: .95 if f < 28 else .62

def clay(f): i, *_ = base(f, EXP(f)); return np.clip(i * vig() + grain(f, .018), 0, 1)

# ---------------------------------------------------------------- oil: real strokes, laid coarse to fine, same seeds every frame so nothing flickers
BR = {}
def brush(L, w, a):
    k = (L, w, a)
    if k not in BR:
        r = np.random.default_rng(L * 7 + w); s = int(L * 1.15) // 2 * 2 + 1; y, x = np.mgrid[0:s, 0:s] - s // 2; t = a * np.pi / 24; u = x * np.cos(t) + y * np.sin(t); v = -x * np.sin(t) + y * np.cos(t)
        bris = np.interp(v, np.linspace(-w / 2, w / 2, max(5, w // 2)), r.uniform(.25, 1, max(5, w // 2))); end = smooth(L / 2, L / 2 - w * .55, np.abs(u) + bris * w * .35); al = end * smooth(w / 2, w / 2 - max(1.2, w * .12), np.abs(v)); BR[k] = (al.astype(np.float32), (al * (.35 + .65 * bris)).astype(np.float32))
    return BR[k]
def flow(i, f):
    g = cv2.GaussianBlur(lum(i), (0, 0), 2.5); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1); s = 11; a, b, c = (cv2.GaussianBlur(q, (0, 0), s) for q in (gx * gx, gy * gy, gx * gy)); th = .5 * np.arctan2(2 * c, a - b) + np.pi / 2; st = np.sqrt((a - b) ** 2 + 4 * c * c)
    sw = np.zeros_like(g)                                                                                                     # night sky: swirling currents
    for cx, cy, sg in ((260, 210, 1), (820, 330, -1), (560, 720, 1), (120, 900, -1), (980, 1000, 1)): sw += sg * np.exp(-((XX - cx) ** 2 + (YY - cy) ** 2) / 300 ** 2) * (np.arctan2(YY - cy, XX - cx) * 0 + 2.2)
    sky = .35 * np.sin(XX / 170 + f * .03) + sw + .5 * np.sin(YY / 230); w = smooth(1e-4, 9e-4, st); return np.arctan2(np.sin(2 * th) * w + np.sin(2 * sky) * (1 - w), np.cos(2 * th) * w + np.cos(2 * sky) * (1 - w)) / 2
def oil(f):
    i, z, n, e = base(f, EXP(f) * 1.15); far = z > 1e4; th = flow(i, f); l = lum(i); i = np.clip(l[..., None] + (i - l[..., None]) * 1.3, 0, 1); i[far] = np.clip(i[far] * np.array([.9, 1.25, 1.2], np.float32) + np.array([.012, .030, .045], np.float32), 0, 1)
    can = np.float32([.16, .10, .07]) * np.ones((H_, W_, 3), np.float32); hgt = np.zeros((H_, W_), np.float32); det = cv2.GaussianBlur(np.abs(l - cv2.GaussianBlur(l, (0, 0), 6)), (0, 0), 4)
    for li, (sp, L, w, thr, blur) in enumerate(((26, 110, 34, -1, 9), (13, 62, 17, -1, 4), (7, 32, 8, .010, 1.6), (4, 17, 4, .032, .7))):
        r = np.random.default_rng(50 + li); gy, gx = np.mgrid[0:H_ + sp:sp, 0:W_ + sp:sp]; n_ = gx.size; px = np.clip(gx.ravel() + r.uniform(-sp, sp, n_) * .6, 0, W_ - 1).astype(int); py = np.clip(gy.ravel() + r.uniform(-sp, sp, n_) * .6, 0, H_ - 1).astype(int); ja = r.normal(0, .16, n_); jc = r.normal(0, .035 if li < 2 else .022, (n_, 3)) + r.normal(0, .05 if li < 2 else .03, (n_, 1)); o = r.permutation(n_); src = cv2.GaussianBlur(i, (0, 0), blur)
        for q in o:
            x, y = px[q], py[q]
            if det[y, x] < thr: continue
            a = int(round((th[y, x] + ja[q]) * 24 / np.pi)) % 24; A, B = brush(L, w, a); s = A.shape[0] // 2; y0, y1, x0, x1 = max(0, y - s), min(H_, y + s + 1), max(0, x - s), min(W_, x + s + 1); ay, ax = y0 - y + s, x0 - x + s; m = A[ay:ay + y1 - y0, ax:ax + x1 - x0]; h = B[ay:ay + y1 - y0, ax:ax + x1 - x0]
            col = src[y, x] * (1 + jc[q]) + jc[q] * .25; m3 = (m * .93)[..., None]; can[y0:y1, x0:x1] = can[y0:y1, x0:x1] * (1 - m3) + col.astype(np.float32) * m3; hgt[y0:y1, x0:x1] = hgt[y0:y1, x0:x1] * (1 - m) + h * m
    gx, gy = cv2.Sobel(hgt, cv2.CV_32F, 1, 0), cv2.Sobel(hgt, cv2.CV_32F, 0, 1); sh = np.clip((-gx - gy) * .055, -.16, .20)[..., None]; out = can * (1 + sh * 1.1) + np.maximum(sh, 0) * .22; return np.clip(out * vig(.25), 0, 1)

# ---------------------------------------------------------------- engraving: white scratches on black that bend round the forms; only fire has colour
NZ = [cv2.GaussianBlur(np.random.default_rng(s).normal(0, 1, (H_, W_)).astype(np.float32), (0, 0), 26) * 46 for s in (1, 2, 3)]; NZF = cv2.GaussianBlur(np.random.default_rng(9).normal(0, 1, (H_, W_)).astype(np.float32), (0, 0), 1.6) * 3
def edges(z, n, i, kz=.035, kn=.45):
    d = np.log(np.minimum(z, 900) + .2); d = cv2.GaussianBlur(d, (0, 0), 1.0); ez = np.abs(cv2.Laplacian(d, cv2.CV_32F, ksize=3)); nn = cv2.GaussianBlur(n, (0, 0), 1.2); en = np.sqrt(sum(cv2.Sobel(nn[..., k], cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(nn[..., k], cv2.CV_32F, 0, 1) ** 2 for k in range(3))); return np.maximum(smooth(kz, kz * 3.2, ez), smooth(kn * 2, kn * 5, en) * .85)
def engrave(f):
    i, z, n, e = base(f, EXP(f) * 1.5); l = lum(i); cl = cv2.createCLAHE(2.2, (6, 4)); t = .55 * cl.apply((l * 255).astype(np.uint8)).astype(np.float32) / 255 + .45 * l; t = cv2.GaussianBlur(t, (0, 0), 1.4); t = np.clip(t + 1.5 * (cv2.GaussianBlur(l, (0, 0), 1.2) - cv2.GaussianBlur(l, (0, 0), 14)), 0, 1); t = np.clip((t - .05) * .92, 0, 1); far = z > 1e4; b = NZ[(f // 3) % 3] * .35
    nn = cv2.GaussianBlur(n, (0, 0), 3); u = YY + nn[..., 2] * 62 + nn[..., 0] * 30 + b + NZ[0] * .5; v = XX * .82 + YY * .57 + nn[..., 0] * 75 - nn[..., 1] * 20 + b; w = XX * -.5 + YY * .86 + nn[..., 1] * 55 + b
    def ln(ph, pitch, k): x = np.abs(((ph / pitch) % 1) - .5) * 2; return smooth(1 - k - .16, 1 - k + .16, 1 - x + NZF * .05) if False else smooth(x * 0 + .0, .22, k - x + NZF * .05)
    a = ln(u, 8.6, np.clip((t - .07) * 1.25, 0, .98)); q = ln(v, 9.4, np.clip((t - .36) * 1.25, 0, .9)); r = ln(w, 10.5, np.clip((t - .60) * 1.3, 0, .9)); k = np.maximum(np.maximum(a, q), r)
    sl = ln(YY + 20 * np.sin(XX / 210) + 10 * np.sin(XX / 77 + 1), 13, np.full_like(t, .10) * smooth(1500, 250, YY)); st = smooth(.10, .3, l - cv2.GaussianBlur(l, (0, 0), 8)) * far; k = np.where(far, np.maximum(sl * .55, st), k)
    ed = edges(z, n, i); k = np.maximum(k * (1 - .9 * cv2.dilate(ed, np.ones((3, 3)))), ed * smooth(.05, .22, cv2.GaussianBlur(t, (0, 0), 7)))
    fire = np.clip(cv2.GaussianBlur(e.max(2), (0, 0), 1.0) * .6, 0, 1) * (e.max(2) > .05); em = np.clip(fire, 0, 1); em = np.where((e[..., 0] > e[..., 2] * 2.2), em, 0); gl = cv2.resize(cv2.GaussianBlur(cv2.resize(em, (270, 480)), (0, 0), 26), (W_, H_)) * 1.5; bone, ink = np.float32([.93, .89, .80]), np.float32([.035, .032, .040])
    hot = np.float32([1, .36, .07]); col = bone * (1 - np.clip(gl, 0, .85))[..., None] + hot * np.clip(gl, 0, .85)[..., None]; o = ink * (1 - k[..., None]) + col * k[..., None]; fk = smooth(.05, .5, em)[..., None]; fc = np.float32([1, .30, .04]) + np.float32([0, .5, .35]) * smooth(.75, 1.0, lum(i))[..., None]; o = o * (1 - fk) + fc * fk * (.72 + .28 * ln(XX + 14 * np.sin(YY / 40 + f), 11, np.full_like(t, .62)))[..., None]; ey = smooth(.2, .5, cv2.dilate(cv2.GaussianBlur((e[..., 0] > 15).astype(np.float32), (0, 0), 1.2), np.ones((3, 3))))[..., None]; o = o * (1 - ey) + np.float32([1, .62, .18]) * ey; return np.clip(o + grain(f // 2, .02), 0, 1)

# ---------------------------------------------------------------- comic: five flat inks, dots, brush outline, print slightly off register
INK = np.float32([[13, 13, 34], [24, 62, 84], [190, 58, 32], [245, 150, 44], [252, 232, 190]]) / 255
def comic(f):
    i, z, n, e = base(f, EXP(f) * 1.45); i = np.clip(i + .9 * (lum(i) - cv2.GaussianBlur(lum(i), (0, 0), 12))[..., None], 0, 1); s = cv2.bilateralFilter(i.astype(np.float32), 9, .12, 7); s = cv2.bilateralFilter(s, 9, .10, 7); l = lum(s); wm = cv2.GaussianBlur(s[..., 0] - s[..., 2] * 1.02, (0, 0), 1.2); far = z > 1e4
    def dots(p, a, k): u, v = XX * np.cos(a) + YY * np.sin(a), -XX * np.sin(a) + YY * np.cos(a); d = np.hypot((u / p) % 1 - .5, (v / p) % 1 - .5); R = np.sqrt(np.clip(k, 0, 1)) * .72; return smooth(R + .07, R - .07, d) * (k > .02)
    cool = wm < .045; o = np.ones((H_, W_, 3), np.float32) * INK[0]; put = lambda o, c, m: o * (1 - m[..., None]) + INK[c] * m[..., None]; Mx = lambda m, dx, dy: cv2.warpAffine(m.astype(np.float32), np.float32([[1, 0, dx], [0, 1, dy]]), (W_, H_))
    sky = smooth(1250, 100, YY) * .0 + smooth(300, 1500, YY) * .8; o = put(o, 1, np.where(far, dots(15, .45, sky), 0)); o = put(o, 4, np.where(far & (l - cv2.GaussianBlur(l, (0, 0), 8) > .10), 1, 0).astype(np.float32))
    c1 = np.where(~far & cool, np.maximum(smooth(.30, .33, l), dots(11, .45, np.clip((l - .10) * 3.4, 0, .9))), 0); o = put(o, 1, Mx(c1, -2, 1)); c1b = np.where(~far & cool, smooth(.47, .50, l), 0); o = put(o, 4, c1b * .72)
    r1 = np.where(~far & ~cool, np.maximum(smooth(.235, .255, l), dots(11, .45, np.clip((l - .085) * 4.2, 0, .9))), 0); o = put(o, 2, Mx(r1, 3, 2)); r2 = np.where(~far & ~cool, np.maximum(smooth(.47, .49, l), dots(10, 1.1, np.clip((l - .33) * 4.5, 0, .9))), 0); o = put(o, 3, Mx(r2, -2, 1)); r3 = np.where(~far, smooth(.69, .71, l) * (wm > .0), 0); o = put(o, 4, r3)
    b = NZ[(f // 2) % 3]; ed = np.maximum(edges(z, n, i, .03, .38), 0); ed = cv2.warpAffine(ed, np.float32([[1, 0, .8 * np.sin(f // 2 * 2.1)], [0, 1, .8 * np.cos(f // 2 * 1.7)]]), (W_, H_)); wd = cv2.GaussianBlur(cv2.dilate(ed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))), (0, 0), 1.3); m = smooth(.30 + b * .01, .52 + b * .01, wd) * (1 - smooth(.2, .8, e.max(2))); o = put(o, 0, m); fe = e.max(2) * (e[..., 0] > e[..., 2] * 1.5); fm = cv2.GaussianBlur((fe > .12).astype(np.float32), (0, 0), 1.0); rim = cv2.dilate(fm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))); o = put(o, 2, smooth(.3, .6, rim)); o = put(o, 3, smooth(.35, .6, fm)); o = put(o, 4, smooth(.35, .6, cv2.GaussianBlur((fe > 3.2).astype(np.float32), (0, 0), 1.5))); ey = cv2.GaussianBlur((e[..., 0] > 15).astype(np.float32), (0, 0), 1.2); o = put(o, 0, smooth(.3, .6, cv2.dilate(ey, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17))))); o = put(o, 4, smooth(.3, .6, cv2.dilate(ey, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))))
    o = o * (1 + NZF[..., None] * .016) * np.float32([1.0, .985, .955]); return np.clip(o, 0, 1)
def job(a): s, f = a; os.makedirs(f'{H}/out_{s}', exist_ok=True); cv2.imwrite(f'{H}/out_{s}/{f:04d}.png', (globals()[s](f)[..., ::-1] * 255).astype(np.uint8)); return f
if __name__ == '__main__':
    s = sys.argv[1].split(','); fr = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(1, 61)
    with Pool(10) as p: list(p.imap_unordered(job, [(a, f) for a in s for f in fr]))
