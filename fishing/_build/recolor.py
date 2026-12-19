"""Recolor the Raver brown trout (public domain) into fall spawning colors:
dark olive back, bronze flanks, deep orange belly, red spots, orange fins, red-orange tail.
Works on the cutout (RGBA, fish facing left, source coordinates 856x336)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

def srgb_to_lab(rgb):
    c = rgb / 255.0
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    M = np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]])
    xyz = c @ M.T / np.array([.95047, 1.0, 1.08883])
    f = np.where(xyz > .008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)

def lab_to_srgb(lab):
    fy = (lab[..., 0] + 16) / 116; fx = fy + lab[..., 1] / 500; fz = fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1)
    xyz = np.where(f ** 3 > .008856, f ** 3, (f - 16 / 116) / 7.787) * np.array([.95047, 1.0, 1.08883])
    M = np.array([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.2040, 1.0570]])
    c = xyz @ M.T
    c = np.where(c <= .0031308, 12.92 * c, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
    return np.clip(c * 255, 0, 255)

def hexlab(h):
    return srgb_to_lab(np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)]], float))[0]

def ramp(v, stops):
    xs = np.array([s[0] for s in stops]); cs = np.array([hexlab(s[1]) for s in stops])
    return np.stack([np.interp(v, xs, cs[:, k]) for k in range(3)], -1)

def soft(mask, r):
    return np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(float) / 255

def poly_mask(shape, pts):
    m = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    return np.asarray(m).astype(float) / 255

def envelope(alpha, x0, x1, top=True):
    """robust smooth fit of the body's top or bottom edge, ignoring fins"""
    xs, ys = [], []
    for x in range(x0, x1):
        col = np.where(alpha[:, x] > .5)[0]
        if len(col): xs.append(x); ys.append(col[0] if top else col[-1])
    xs, ys = np.array(xs, float), np.array(ys, float)
    keep = np.ones(len(xs), bool)
    for _ in range(8):
        p = np.polyfit(xs[keep], ys[keep], 5)
        r = ys - np.polyval(p, xs)
        keep = (r > -4) if top else (r < 4)        # fins stick out above the top / below the bottom
    return p

PECT = [(181, 222), (190, 210), (212, 202), (240, 194), (265, 187), (283, 185), (280, 197), (262, 211),
        (240, 221), (218, 229), (198, 232), (185, 229)]

def recolor(fish):
    a = np.asarray(fish.getchannel('A')).astype(float) / 255
    rgb = np.asarray(fish.convert('RGB')).astype(float)
    H, W = a.shape
    lab = srgb_to_lab(rgb)
    L = lab[..., 0]
    X, Y = np.meshgrid(np.arange(W), np.arange(H))
    pt, pb = envelope(a, 40, 700, True), envelope(a, 40, 700, False)
    xc = np.clip(X, 40, 700)
    top, bot = np.polyval(pt, xc), np.polyval(pb, xc)
    v = np.clip((Y - top) / np.maximum(bot - top, 1), 0, 1)

    # texture: original lightness minus its local average, so spots, scales and fin rays carry over
    Lw = ndimage.gaussian_filter(L * a, 7) / np.maximum(ndimage.gaussian_filter(a, 7), 1e-3)
    det = L - Lw

    body = ramp(v, [(0, '#524a32'), (.14, '#6e6138'), (.28, '#93793c'), (.4, '#bd9140'),
                    (.52, '#d1822f'), (.66, '#d9662a'), (.86, '#da6b2d'), (1, '#e0853f')])
    out = body.copy()
    out[..., 0] = body[..., 0] + det * 1.15

    # dark spots go near-black; pale halos go cream
    spot = det < -10
    out[..., 1:] = np.where(spot[..., None], out[..., 1:] * .3, out[..., 1:])
    sw = np.clip((-det - 10) / 10, 0, 1)
    out[..., 0] = np.maximum(out[..., 0] - 12 * sw, np.minimum(out[..., 0], 9))
    halo = det > 10
    cream = hexlab('#f3dcb0')
    hw = np.clip((det - 10) / 14, 0, .7)[..., None] * halo[..., None]
    out = out * (1 - hw) + np.concatenate([np.clip(out[..., :1] + 18, 0, 92), cream[None, None, 1:] * np.ones_like(out[..., 1:])], -1) * hw

    # red spots: a share of the spots on the lower flank, the way a spawning male shows them
    lbl, n = ndimage.label(spot & (a > .9))
    rng = np.random.default_rng(7)
    red = np.zeros_like(a, bool)
    for i, sl in enumerate(ndimage.find_objects(lbl), 1):
        if sl is None: continue
        cy, cx = (sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2
        size = (lbl[sl] == i).sum()
        vv = v[int(cy), int(cx)]
        if 205 < cx < 690 and .4 < vv < .8 and 12 < size < 140 and rng.random() < .45:
            red |= ndimage.binary_dilation(lbl == i, iterations=1)
    ring = ndimage.binary_dilation(red, iterations=2) & ~red & ~spot
    ringlab = hexlab('#f0d2a4')
    out = np.where(ring[..., None], out * .45 + ringlab * .55, out)
    redlab = hexlab('#b8321c')
    out = np.where(red[..., None], np.stack([np.full_like(L, redlab[0]) + det * .25, np.full_like(L, redlab[1]), np.full_like(L, redlab[2])], -1), out)

    # fins
    def fin(col, gain=1.1, base_shift=0):
        c = hexlab(col); f = np.empty_like(out)
        f[..., 0] = c[0] + base_shift + det * gain; f[..., 1] = c[1]; f[..., 2] = c[2]
        pale = np.clip((L - 78) / 12, 0, 1)[..., None]           # keep the pale fin edges
        return f * (1 - pale * .7) + lab * (pale * .7)
    above = np.clip((top - Y) / 4, 0, 1) * (a > 0)
    below = np.clip((Y - bot) / 4, 0, 1) * (a > 0)
    dorsal = soft(above * (X > 330) * (X < 520), 1.5)
    adipose = soft(above * (X > 580) * (X < 690), 1.5)
    lower = soft(below * (X > 360) * (X < 682), 1.5)
    tail = soft((X > 700).astype(float), 7) * (a > 0)
    pect = soft(poly_mask(a.shape, PECT), 1.5)
    for m, f in ((dorsal, fin('#68664a', 1.2)), (adipose, fin('#cf5428')), (lower, fin('#ee861c', 1.25, 2)),
                 (pect, fin('#e98321', 1.25)), (tail, fin('#cf4527', 1.2, -2))):
        out = out * (1 - m[..., None]) + f * m[..., None]

    # keep the eye and the white mouth as painted
    keep = soft(((X - 87) ** 2 + (Y - 160) ** 2 < 15 ** 2).astype(float), 1.5)
    mouth = (X < 120) & (Y > 178) & (L > 72) & (np.hypot(lab[..., 1], lab[..., 2]) < 22)
    keep = np.maximum(keep, soft(mouth.astype(float), 1))
    out = out * (1 - keep[..., None]) + lab * keep[..., None]

    res = lab_to_srgb(out)
    return Image.fromarray(np.dstack([res, a * 255]).astype(np.uint8), 'RGBA')
