"""Line-art icon traced from the user's own photo of a big male brown trout.
Points are in the photo's pixel coordinates; the fish is leveled and drawn as cream lines.
Usage: python3 trace.py out.svg [fish_width_fraction] [--overlay photo.png]"""
import math, sys

# body outline as smooth runs joined at corners (photo coords, fish faces left)
RUNS = [
    [(74, 561), (134, 505), (196, 461), (259, 424), (302, 399), (364, 355), (450, 307), (545, 273), (650, 248),
     (760, 229), (900, 213), (1000, 204), (1100, 190), (1200, 162), (1300, 130), (1400, 110)],       # snout over the back
    [(1400, 110), (1450, 72), (1500, 34), (1546, 8)],                                                    # tail, upper edge
    [(1546, 8), (1592, 52), (1620, 118), (1632, 175), (1624, 226)],                                      # tail, trailing edge
    [(1624, 226), (1560, 242), (1480, 252), (1400, 260)],                                                # tail, lower edge
    [(1400, 260), (1300, 340), (1200, 420), (1150, 434), (1100, 450), (1000, 478), (900, 500), (800, 512),
     (700, 522), (610, 518), (548, 556), (500, 582), (450, 610), (390, 636), (327, 655), (277, 668),
     (227, 686), (177, 704), (130, 706), (108, 694), (102, 684), (108, 676)],                            # belly, throat, lower jaw to the kype tip
    [(108, 676), (121, 677), (165, 658), (215, 636), (265, 621), (315, 611)],                            # top of the lower jaw to the mouth corner
    [(315, 611), (309, 604), (259, 595), (196, 586), (134, 579), (80, 568), (74, 561)],                  # upper lip back to the snout
]
DORSAL = [(770, 226), (802, 196), (858, 176), (958, 170), (1012, 178), (1024, 204)]
ADIPOSE = [(1210, 154), (1226, 120), (1252, 101), (1280, 98), (1300, 112), (1302, 130)]
PECT = [(500, 556), (512, 600), (525, 634), (546, 682), (575, 726), (604, 758), (622, 768), (636, 748), (649, 702), (657, 660), (660, 620), (655, 592), (638, 572), (600, 561), (560, 557), (526, 555)]
PELVIC = [(888, 504), (904, 548), (930, 606), (978, 656), (1014, 652), (1022, 592), (1026, 528)]
ANAL = [(1196, 416), (1262, 429), (1340, 433), (1416, 430), (1406, 390), (1386, 340), (1370, 302)]
GILL = [(445, 427), (478, 470), (492, 520), (480, 575)]
EYE = (249, 530, 15)
RAYS = [((508, 562), (568, 714)), ((514, 562), (612, 752)), ((520, 561), (644, 712)), ((526, 560), (652, 630)),
        ((905, 512), (936, 612)), ((940, 516), (975, 644)), ((975, 520), (1008, 640)),
        ((1232, 402), (1290, 426)), ((1282, 362), (1350, 428)), ((1332, 322), (1400, 414)),
        ((1408, 140), (1552, 22)), ((1408, 172), (1600, 84)), ((1408, 204), (1626, 166)), ((1408, 234), (1614, 226)),
        ((800, 216), (826, 186)), ((850, 212), (878, 178)), ((902, 209), (930, 174)), ((954, 206), (982, 176))]

_RUNS, _DORSAL, _ADIPOSE, _PECT, _PELVIC, _ANAL, _GILL, _EYE, _RAYS = RUNS, DORSAL, ADIPOSE, PECT, PELVIC, ANAL, GILL, EYE, RAYS

def cr_open(pts):
    """smooth open curve through pts (Catmull-Rom as cubic Beziers), without the initial M"""
    p = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append(f'C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}')
    return ' '.join(out)

def cr_closed(pts):
    n = len(pts); out = [f'M{pts[0][0]:.1f},{pts[0][1]:.1f}']
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append(f'C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}')
    return ' '.join(out) + 'Z'

def body_d():
    d = f'M{RUNS[0][0][0]:.1f},{RUNS[0][0][1]:.1f} '
    return d + ' '.join(cr_open(r) for r in RUNS) + 'Z'

def open_d(pts):
    return f'M{pts[0][0]:.1f},{pts[0][1]:.1f} ' + cr_open(pts)

def all_pts():
    return [p for r in _RUNS for p in r] + _DORSAL + _ADIPOSE + _PECT + _PELVIC + _ANAL

def find_spots(photo='photo.png', min_area=55, max_area=360):
    import numpy as np
    from PIL import Image, ImageDraw
    from scipy import ndimage
    im = np.asarray(Image.open(photo).convert('RGB')).astype(float)
    L = im @ [.299, .587, .114]
    poly = [p for r in _RUNS[:1] + _RUNS[4:5] for p in r]
    m = Image.new('L', (im.shape[1], im.shape[0]), 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    body = ndimage.binary_erosion(np.asarray(m) > 0, iterations=10)
    head = np.zeros_like(body); hm = Image.new('L', m.size, 0)
    ImageDraw.Draw(hm).polygon([(60, 560), (330, 610), (480, 580), (470, 420), (300, 400)], fill=255)
    body &= ~((np.asarray(hm) > 0) & (np.arange(im.shape[1])[None, :] < 240))   # nothing on the snout and jaw
    local = L - ndimage.gaussian_filter(L, 9)
    dark = (local < -18) & (L < 115) & body
    dark = ndimage.binary_opening(dark, iterations=1)
    lbl, n = ndimage.label(dark)
    out = []
    for i, sl in enumerate(ndimage.find_objects(lbl), 1):
        area = (lbl[sl] == i).sum()
        if min_area <= area <= max_area:
            cy, cx = ndimage.center_of_mass(lbl[sl] == i)
            x, y = sl[1].start + cx, sl[0].start + cy
            if x < 345 and y > 572: continue                     # inside the open mouth / on the jaw
            out.append((x, y, (area / 3.1416) ** .5))
    return out

def contours():
    o = []
    for i in range(9):
        r = 70 + i * 34; pts = []
        for k in range(73):
            t = k / 72 * 2 * math.pi
            rr = r * (1 + .10 * math.sin(3 * t + i * .7) + .06 * math.sin(5 * t + 1.3 + i * .4))
            pts.append((330 + rr * math.cos(t) * 1.15, 380 + rr * math.sin(t) * .82))
        o.append(f'<path d="M{" L".join(f"{x:.1f},{y:.1f}" for x, y in pts)}Z" fill="none" stroke="#bcd6f0" '
                 f'stroke-opacity="{.13 if i % 4 else .22}" stroke-width="{1.5 if i % 4 else 2.4}"/>')
    return ''.join(o)

def svg(frac=.88, overlay=None, angle=15.8, depth=1.0, spots=False):
    ink, fill = '#f4ecd8', '#1d3a5c'
    a = math.radians(angle)
    rot = lambda p: (p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a))
    P = [rot(p) for p in all_pts()]
    x0, x1 = min(p[0] for p in P), max(p[0] for p in P); y0, y1 = min(p[1] for p in P), max(p[1] for p in P)
    s = 512 * frac / (x1 - x0)
    cy = (y0 + y1) / 2
    def T(p):
        if overlay: return p
        q = rot(p)
        return (256 + (q[0] - (x0 + x1) / 2) * s, 256 + (q[1] - cy) * s * depth)
    W1, W2, W3 = (5.6, 3.4, 2.0)
    g = globals()
    for k in ('DORSAL', 'ADIPOSE', 'PECT', 'PELVIC', 'ANAL', 'GILL'):
        g[k] = [T(p) for p in g['_' + k]]
    g['RUNS'] = [[T(p) for p in r] for r in g['_RUNS']]
    g['RAYS'] = [(T(p), T(q)) for p, q in g['_RAYS']]
    e = T(_EYE[:2]); ex, ey, er = round(e[0], 1), round(e[1], 1), _EYE[2] * (1 if overlay else s)
    if overlay:                                         # draw the tracing on the photo itself to check it
        hdr = f'<svg xmlns="http://www.w3.org/2000/svg" width="1806" height="777" viewBox="0 0 1806 777"><image href="{overlay}" width="1806" height="777"/><g fill="none" stroke="#ff2a6d" stroke-linejoin="round" stroke-linecap="round">'
        W1, W2, W3, fill2 = 3, 2.5, 1.5, 'none'
        tail = '</g></svg>'
    else:
        hdr = ('<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><defs>'
               '<radialGradient id="bg" cx="42%" cy="38%" r="78%"><stop offset="0" stop-color="#2d5885"/>'
               '<stop offset=".65" stop-color="#1c3d63"/><stop offset="1" stop-color="#122a47"/></radialGradient></defs>'
               '<rect width="512" height="512" fill="url(#bg)"/>' + contours() +
               f'<g fill="none" stroke="{ink}" stroke-linejoin="round" stroke-linecap="round">')
        fill2 = fill
        tail = '</g></svg>'
    o = [hdr]
    for pts in (DORSAL, ADIPOSE, ANAL, PELVIC):
        o.append(f'<path d="{cr_closed(pts)}" fill="{fill2}" stroke-width="{W1:.2f}"/>')
    for (p, q) in RAYS[4:]:
        o.append(f'<path d="M{p[0]:.1f},{p[1]:.1f} L{q[0]:.1f},{q[1]:.1f}" stroke-width="{W3:.2f}" stroke-opacity=".5"/>')
    o.append(f'<path d="{body_d()}" fill="{fill2}" stroke-width="{W1:.2f}"/>')
    for (p, q) in RAYS[10:14]:
        o.append(f'<path d="M{p[0]:.1f},{p[1]:.1f} L{q[0]:.1f},{q[1]:.1f}" stroke-width="{W3:.2f}" stroke-opacity=".5"/>')
    if spots:
        for x, y, r in find_spots():
            q = T((x, y)); rr = max(r * (1 if overlay else s) * .95, 1.0)
            o.append(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{rr:.2f}" fill="{"#ff2a6d" if overlay else ink}" fill-opacity=".9" stroke="none"/>')
    o.append(f'<path d="{open_d(GILL)}" stroke-width="{W2:.2f}"/>')
    o.append(f'<circle cx="{ex}" cy="{ey}" r="{er}" stroke-width="{W2:.2f}"/>')
    o.append(f'<circle cx="{ex - 1}" cy="{ey}" r="{er * .5:.1f}" fill="{"#ff2a6d" if overlay else ink}" stroke="none"/>')
    o.append(f'<path d="{cr_closed(PECT)}" fill="{fill2}" stroke-width="{W1:.2f}"/>')
    for (p, q) in RAYS[:4]:
        o.append(f'<path d="M{p[0]:.1f},{p[1]:.1f} L{q[0]:.1f},{q[1]:.1f}" stroke-width="{W3:.2f}" stroke-opacity=".5"/>')
    o.append(tail)
    return ''.join(o)

if __name__ == '__main__':
    args = sys.argv[1:]
    ov = args[args.index('--overlay') + 1] if '--overlay' in args else None
    frac = float(args[1]) if len(args) > 1 and not args[1].startswith('--') else .88
    dep = float(args[args.index('--depth') + 1]) if '--depth' in args else 1.0
    open(args[0], 'w').write(svg(frac, ov, depth=dep))
