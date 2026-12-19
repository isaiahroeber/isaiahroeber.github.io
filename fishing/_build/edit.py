"""Reshape the recolored trout into a spawning male: hooked lower jaw (kype), and big fins
swung down. Input: recolored RGBA in source coordinates (856x336, facing left)."""
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.interpolate import RBFInterpolator
from recolor import envelope, soft, poly_mask, PECT

PL, PT, PR, PB = 80, 20, 40, 120          # padding: left, top, right, bottom

def warp(arr, fx, fy):
    """sample arr (premultiplied RGBA float) at source coords (fx, fy) for every output pixel"""
    return np.stack([ndimage.map_coordinates(arr[..., k], [fy, fx], order=1, mode='constant') for k in range(4)], -1)

def premul(arr):
    out = arr.copy(); out[..., :3] *= arr[..., 3:4] / 255; return out

def unpremul(arr):
    out = arr.copy(); a = np.maximum(arr[..., 3:4], 1e-3) / 255
    out[..., :3] = np.where(arr[..., 3:4] > .5, arr[..., :3] / a, 0); return np.clip(out, 0, 255)

def sprite_paste(dst, src, mask, pivot, angle, scale):
    """cut src*mask, scale and rotate about pivot (x, y), alpha-composite onto dst (both premultiplied float)"""
    H, W = mask.shape
    Y, X = np.mgrid[0:H, 0:W].astype(float)
    t = np.radians(angle)
    dx, dy = X - pivot[0], Y - pivot[1]
    sx = pivot[0] + (np.cos(t) * dx + np.sin(t) * dy) / scale    # inverse rotation + scale
    sy = pivot[1] + (-np.sin(t) * dx + np.cos(t) * dy) / scale
    s = src.copy(); s *= mask[..., None]
    w = warp(s, sx, sy)
    a = w[..., 3:4] / 255
    return w + dst * (1 - a)

def reshape(fish):
    img = Image.new('RGBA', (fish.width + PL + PR, fish.height + PT + PB), (0, 0, 0, 0))
    img.paste(fish, (PL, PT))
    raw = np.asarray(img).astype(float)
    # the painted snout tip has a pale highlight that smears when the snout is lengthened: tone it to olive
    Yr, Xr = np.mgrid[0:raw.shape[0], 0:raw.shape[1]]
    tip = (Xr - PL < 44) & (Yr - PT > 160) & (Yr - PT < 184) & (raw[..., :3].mean(-1) > 150)
    raw[tip, :3] = raw[tip, :3] * .35 + np.array([104, 94, 52]) * .65
    arr = premul(raw)
    H, W = arr.shape[:2]
    a0 = np.asarray(fish.getchannel('A')).astype(float) / 255
    pt, pb = envelope(a0, 40, 700, True), envelope(a0, 40, 700, False)
    Y, X = np.mgrid[0:H, 0:W].astype(float)
    sxs, sys_ = X - PL, Y - PT                                  # source coordinates
    xc = np.clip(sxs, 40, 700)
    top, bot = np.polyval(pt, xc) + PT, np.polyval(pb, xc) + PT

    # 1) one warp field: kype on the head, taller dorsal, bigger tail
    fx, fy = X.copy(), Y.copy()
    movers = {  # source point -> where it ends up (source coords): long snout hooked down, long lower jaw hooked up
        (28, 177): (12, 179), (40, 168): (28, 167), (60, 168): (49, 165), (30, 185): (9, 191), (45, 187): (30, 193),
        (31, 192): (-15, 177), (30, 197): (-23, 189), (36, 204): (-15, 207), (55, 214): (18, 225),
        (80, 222): (56, 233), (105, 228): (97, 237), (50, 196): (14, 204), (75, 201): (54, 210),
    }
    fixed = [(87, 160), (100, 146), (75, 151), (118, 176), (140, 200), (150, 236), (128, 248), (120, 134),
             (160, 150), (172, 190), (0, 110), (70, 108), (140, 104), (190, 120), (196, 180), (190, 260),
             (140, 275), (70, 275), (-60, 285), (-90, 185), (-60, 100)]
    dst = np.array([v for v in movers.values()] + fixed, float)
    src = np.array([k for k in movers] + fixed, float)
    rbf = RBFInterpolator(dst, src - dst, kernel='thin_plate_spline', smoothing=0)
    reg = (sxs < 200) & (sxs > -78) & (sys_ > 96) & (sys_ < 284)
    pts = np.stack([sxs[reg], sys_[reg]], -1)
    d = rbf(pts)
    fall = np.clip((200 - pts[:, 0]) / 30, 0, 1)[:, None]      # fade the warp out toward the gills
    fx[reg] += d[:, 0] * fall[:, 0]; fy[reg] += d[:, 1] * fall[:, 0]
    # dorsal fin taller (only what sits above the back)
    dm = (sxs > 330) & (sxs < 520) & (Y < top)
    fy[dm] = top[dm] - (top[dm] - Y[dm]) / 1.2
    # tail: grows from the wrist back
    tcy = PT + 166
    ts = 1 + .2 * np.clip((sxs - 700) / 45, 0, 1)
    tm = sxs > 700
    fy[tm] = tcy + (Y[tm] - tcy) / ts[tm]
    fx[tm] = PL + 700 + (sxs[tm] - 700) / 1.1
    base = warp(arr, fx, fy)
    wisp = (sxs < 34) & (sys_ > 160) & (sys_ < 186) & (base[..., 3] < 170)    # stray translucent bits at the snout
    base[wisp] = 0

    # 2) lower fins: cut each fin out, take the old one off, paste it back bigger and hanging lower,
    #    with its base tucked a few pixels into the belly so it stays attached
    orig = arr
    a = orig[..., 3] / 255
    out = base.copy()
    for (x0, x1, px, c, s, k, q) in ((382, 500, 403, 1.3, 1.7, .4, .04), (545, 680, 560, 1.25, 1.55, .32, .11)):
        win = (sxs > x0) & (sxs < x1)
        fade = np.clip((Y - (bot - 1)) / 4, 0, 1)
        fin = orig * (win * fade)[..., None]
        out[win & (Y > bot + 1)] = 0                                   # old fin off
        P = np.array([PL + px, np.polyval(pb, px) + PT])
        u = X - P[0]
        v = Y - P[1] + 4 + q * np.maximum(u, 0)                        # tuck the base into the belly, more at the back
        sx2 = P[0] + u / c + k * v / c
        sy2 = P[1] + v / s
        w = warp(fin, sx2, sy2)
        out = w + out * (1 - w[..., 3:4] / 255)
    pect_poly = [(x + PL, y + PT) for x, y in PECT]
    pec = soft(poly_mask(a.shape, pect_poly), 1.2)
    cover = soft(poly_mask(a.shape, pect_poly), 3)
    clone = np.roll(out, -115, axis=1)
    cw = np.clip(cover * 1.6, 0, 1)[..., None] * (out[..., 3:4] > 200)
    out = out * (1 - cw) + clone * cw
    out = sprite_paste(out, orig, pec, (PL + 184, PT + 224), 50, 1.5)
    res = Image.fromarray(unpremul(out).astype(np.uint8), 'RGBA')
    return res.crop(res.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())

if __name__ == '__main__':
    import sys
    f = reshape(Image.open(sys.argv[1]))
    f.save(sys.argv[2])
    bg = Image.new('RGBA', f.size, (255, 255, 255, 255)); bg.alpha_composite(f)
    bg.convert('RGB').resize((f.width * 2, f.height * 2), Image.LANCZOS).save('/tmp/reshape_big.png')
    print(f.size)
