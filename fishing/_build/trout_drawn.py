"""Original spawning male brown trout, drawn from anatomy: hooked lower jaw (kype), big pectoral
and pelvic fins, heavy black spotting with red haloed spots on the lower sides.
Usage: python3 trout3.py out.svg [fish_length_fraction]"""
import math, random, sys

def cubic(p0, p1, p2, p3, n=24):
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
                  for a, b, c, d in zip(p0, p1, p2, p3)) for t in (i / n for i in range(1, n + 1))]

class Shape:
    """a closed path built from cubic segments; gives SVG d and a sampled polygon"""
    def __init__(self, start, segs):
        self.start, self.segs = start, segs           # segs: [(c1, c2, end)] or [(end,)] for a line
    def d(self):
        f = lambda p: f'{p[0]:.1f},{p[1]:.1f}'
        out = [f'M{f(self.start)}']
        for s in self.segs:
            out.append(f'C{f(s[0])} {f(s[1])} {f(s[2])}' if len(s) == 3 else f'L{f(s[0])}')
        return ' '.join(out) + 'Z'
    def poly(self):
        pts, cur = [self.start], self.start
        for s in self.segs:
            pts += cubic(cur, *s) if len(s) == 3 else [s[0]]
            cur = s[-1]
        return pts

def inside(pt, poly):
    x, y = pt; c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c

# ---- anatomy (fish faces left, x toward the tail, y down; length about 0..970) ----
BODY = Shape((36, -14), [
    ((66, -56), (146, -92), (244, -104)),         # big head, steep forehead
    ((330, -118), (392, -131), (452, -132)),      # hump in front of the dorsal fin
    ((572, -131), (666, -102), (734, -74)),
    ((784, -56), (812, -50), (840, -49)),         # top of the wrist
    ((840, 49),),
    ((812, 50), (784, 56), (734, 76)),
    ((660, 108), (566, 136), (476, 138)),         # belly
    ((380, 140), (292, 130), (232, 112)),
    ((206, 104), (190, 98), (176, 92)),           # throat
    ((136, 82), (76, 72), (30, 64)),              # under the lower jaw
    ((6, 58), (-8, 44), (-8, 26)),                # front of the kype
    ((-8, 8), (-4, -6), (6, -8)),                 # hook, curling up in front of the snout
    ((14, -9), (16, 0), (13, 10)),
    ((11, 20), (16, 28), (30, 31)),               # top of the lower jaw
    ((80, 35), (130, 38), (164, 40)),             # to the corner of the mouth
    ((124, 32), (76, 18), (38, 10)),              # upper lip (mouth open)
    ((30, 8), (28, 0), (31, -6)),                 # upper jaw tip, hooked down
    ((33, -10), (34, -12), (36, -14)),
])
MOUTHIN = Shape((8, 2), [((20, 0), (34, 2), (42, 6)), ((90, 18), (140, 30), (172, 40)), ((120, 42), (60, 40), (28, 38)), ((14, 30), (6, 16), (8, 2))])
MAXILLA = Shape((40, 4), [((86, 12), (134, 22), (182, 30)), ((186, 38), (178, 42), (168, 40)), ((126, 30), (80, 18), (38, 10)), ((36, 8), (37, 5), (40, 4))])
DORSAL = Shape((428, -130), [((436, -172), (452, -206), (470, -222)), ((510, -216), (546, -206), (574, -198)),
                             ((562, -172), (560, -144), (568, -121))])
ADIPOSE = Shape((706, -84), [((710, -108), (736, -120), (760, -112)), ((752, -100), (744, -88), (748, -76))])
TAIL = Shape((836, -50), [((880, -80), (934, -128), (986, -152)), ((972, -80), (962, -30), (968, 0)),
                          ((962, 30), (972, 80), (986, 152)), ((934, 128), (880, 80), (836, 50))])
ANAL = Shape((740, 80), [((700, 98), (672, 108), (646, 114)), ((650, 158), (672, 200), (708, 224)),
                         ((744, 240), (786, 220), (800, 196)), ((770, 168), (746, 128), (740, 80))])
PELVIC = Shape((516, 137), [((498, 138), (478, 138), (460, 137)), ((462, 182), (484, 228), (520, 254)),
                            ((558, 270), (598, 246), (606, 222)), ((572, 198), (538, 168), (516, 137))])
PECT = Shape((278, 92), [((266, 86), (254, 82), (242, 80)), ((248, 132), (280, 194), (332, 224)),
                         ((364, 232), (404, 216), (426, 192)), ((400, 172), (344, 132), (278, 92))])

def seg_pts(shape, i0, i1, n):
    """n points spread along segments i0..i1 of a shape (for fin ray tips)"""
    pts, cur = [], shape.start
    for k, sg in enumerate(shape.segs):
        if i0 <= k <= i1: pts += cubic(cur, *sg, n=40) if len(sg) == 3 else [sg[0]]
        cur = sg[-1]
    return [pts[round(t * (len(pts) - 1))] for t in [(i + .5) / n for i in range(n)]]

def rays(base, tips, color, width, opacity):
    """slightly curved fin rays from points along the base line to the given edge points"""
    (b0, b1), n, out = base, len(tips), []
    for i, (tx, ty) in enumerate(tips):
        t = (i + .5) / n
        bx, by = b0[0] + (b1[0] - b0[0]) * t, b0[1] + (b1[1] - b0[1]) * t
        mx, my = (bx + tx) / 2 + (ty - by) * .06, (by + ty) / 2 - (tx - bx) * .06
        out.append(f'<path d="M{bx:.1f},{by:.1f} Q{mx:.1f},{my:.1f} {tx:.1f},{ty:.1f}" fill="none" stroke="{color}" stroke-width="{width}" stroke-opacity="{opacity}" stroke-linecap="round"/>')
    return ''.join(out)

def spots(seed=11):
    rng = random.Random(seed)
    body = BODY.poly()
    gill_x = 236
    blk, red = [], []
    tries = 0
    while len(blk) < 210 and tries < 40000:
        tries += 1
        x, y = rng.uniform(60, 836), rng.uniform(-130, 120)
        if not inside((x, y), body): continue
        topy = -120 + 0 * x
        # density: heavy on the back and upper sides, thinning toward the belly; none on the snout or jaw
        if x < 160 and y > -14: continue
        if x < 70: continue
        depth = (y + 130) / 268
        if rng.random() > (1.05 - depth * 1.25): continue
        if math.hypot(x - 104, y + 42) < 28: continue
        r = rng.uniform(3.2, 6.6) if x > gill_x else rng.uniform(2.8, 4.6)
        if x > 760: r *= .8
        if all(math.hypot(x - a, y - b) > r + q + 3.2 for a, b, q in blk): blk.append((x, y, r))
    tries = 0
    while len(red) < 26 and tries < 20000:
        tries += 1
        x, y = rng.uniform(260, 740), rng.uniform(-8, 80)
        if not inside((x, y), body): continue
        r = rng.uniform(4.2, 6.2)
        if all(math.hypot(x - a, y - b) > r + q + 9 for a, b, q in blk + red): red.append((x, y, r))
    fin_spots = []
    dpoly = DORSAL.poly()
    while len(fin_spots) < 16:
        x, y = rng.uniform(430, 572), rng.uniform(-220, -134)
        if inside((x, y), dpoly) and all(math.hypot(x - a, y - b) > 9 for a, b, _ in fin_spots): fin_spots.append((x, y, rng.uniform(2.6, 3.8)))
    return blk, red, fin_spots

INK = '#1c1309'

def fish_group(scale, tx, ty):
    blk, red, fin_spots = spots()
    o = [f'<g transform="translate({tx:.1f} {ty:.1f}) scale({scale:.4f})" stroke-linejoin="round">']
    sw = 2.4 / scale * .5 * 2                      # outline about 2.4px at 512
    # fins behind the body
    o.append(f'<path d="{DORSAL.d()}" fill="url(#gDorsal)" stroke="{INK}" stroke-width="{sw:.2f}"/>')
    o.append('<g clip-path="url(#cDorsal)">' + rays(((432, -129), (566, -121)), seg_pts(DORSAL, 0, 1, 12), INK, 1.4, .35)
             + ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{INK}" fill-opacity=".8"/>' for x, y, r in fin_spots) + '</g>')
    o.append(f'<path d="{ADIPOSE.d()}" fill="url(#gAdipose)" stroke="{INK}" stroke-width="{sw:.2f}"/>')
    o.append(f'<circle cx="736" cy="-104" r="4" fill="{INK}" fill-opacity=".7"/>')
    o.append(f'<path d="{TAIL.d()}" fill="url(#gTail)" stroke="{INK}" stroke-width="{sw:.2f}"/>')
    o.append('<g clip-path="url(#cTail)">' + rays(((838, -44), (838, 44)), seg_pts(TAIL, 0, 3, 20)[2:18] if False else seg_pts(TAIL, 1, 2, 18), '#7a2e10', 1.6, .45) + '</g>')
    for shp, name, base in ((ANAL, 'Anal', ((738, 82), (650, 113))), (PELVIC, 'Pelvic', ((512, 137), (464, 137)))):
        o.append(f'<path d="{shp.d()}" fill="url(#gFin)" stroke="{INK}" stroke-width="{sw:.2f}"/>')
        o.append(f'<g clip-path="url(#c{name})">' + rays(base, list(reversed(seg_pts(shp, 1, 3, 11))), '#8a3a0e', 1.8, .5)
                 + f'<path d="{shp.d()}" fill="none" stroke="#fff0c8" stroke-opacity=".0" stroke-width="1"/></g>')
    o.append(f'<path d="{MOUTHIN.d()}" fill="#4a160d"/>')
    # body
    o.append(f'<path d="{BODY.d()}" fill="url(#gBody)"/>')
    o.append('<g clip-path="url(#cBody)">')
    o.append(f'<path d="{BODY.d()}" fill="url(#gShade)"/>')
    o.append('<rect x="0" y="-130" width="840" height="260" fill="url(#gLen)"/>')
    o.append('<ellipse cx="440" cy="22" rx="340" ry="32" fill="#fff4c8" fill-opacity=".12"/>')
    o.append('<path d="M214,-78 C254,-34 262,44 226,104" fill="none" stroke="#6a4a1c" stroke-opacity=".35" stroke-width="10"/>')
    o.append('<path d="M248,-10 C430,-16 650,-6 838,0" fill="none" stroke="#fff3d0" stroke-opacity=".35" stroke-width="2"/>')
    for x, y, r in red:
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 1.9:.1f}" fill="#f6e2c0" fill-opacity=".85"/>')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#c3361d"/>')
    for x, y, r in blk:
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 1.55:.1f}" fill="#f2d9a6" fill-opacity=".32"/>')
    for x, y, r in blk:
        rx, ry = r * random.Random(int(x * 7 + y)).uniform(.85, 1.15), r
        o.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{INK}"/>')
    # pale lower jaw and throat
    o.append('<path d="M176,92 C136,82 76,72 30,64 C6,58 -8,44 -8,26 C-8,8 -4,-6 6,-8 C14,-9 16,0 13,10 C11,20 16,28 30,31 C80,35 130,38 164,40 C196,50 204,74 176,92Z" fill="#efd39c" fill-opacity=".93"/>')
    o.append('<path d="M2,34 C24,52 90,64 172,78" fill="none" stroke="#b08048" stroke-opacity=".45" stroke-width="3"/>')
    o.append('</g>')
    o.append(f'<path d="{BODY.d()}" fill="none" stroke="{INK}" stroke-width="{sw:.2f}"/>')
    # gill cover edge, upper jaw bone, eye
    o.append(f'<path d="M214,-78 C254,-34 262,44 226,104" fill="none" stroke="{INK}" stroke-width="{sw * .9:.2f}" stroke-linecap="round"/>')
    o.append(f'<path d="M190,-54 C218,-20 222,30 200,78" fill="none" stroke="{INK}" stroke-opacity=".45" stroke-width="{sw * .6:.2f}" stroke-linecap="round"/>')
    o.append(f'<path d="{MAXILLA.d()}" fill="#a68443" stroke="{INK}" stroke-width="{sw * .75:.2f}"/>')
    o.append(f'<circle cx="104" cy="-42" r="15" fill="#d9a432" stroke="{INK}" stroke-width="{sw * .8:.2f}"/>')
    o.append('<circle cx="105" cy="-42" r="8.8" fill="#0d0803"/><circle cx="101" cy="-46" r="3.1" fill="#fff" fill-opacity=".9"/>')
    # big pectoral fin in front of the body
    o.append(f'<path d="{PECT.d()}" fill="url(#gPect)" stroke="{INK}" stroke-width="{sw:.2f}"/>')
    o.append('<g clip-path="url(#cPect)">' + rays(((276, 91), (244, 81)), list(reversed(seg_pts(PECT, 1, 3, 12))), '#8a3a0e', 1.8, .5)
             + '<path d="M244,82 C250,132 282,194 334,224" fill="none" stroke="#fff0c8" stroke-opacity=".55" stroke-width="5"/></g>')
    o.append('</g>')
    return ''.join(o)

def defs():
    clips = ''.join(f'<clipPath id="c{n}"><path d="{s.d()}"/></clipPath>' for n, s in
                    (('Body', BODY), ('Dorsal', DORSAL), ('Tail', TAIL), ('Anal', ANAL), ('Pelvic', PELVIC), ('Pect', PECT)))
    return f'''<defs>{clips}
<radialGradient id="bg" cx="42%" cy="38%" r="75%"><stop offset="0" stop-color="#2f4d3b"/><stop offset=".65" stop-color="#1f3629"/><stop offset="1" stop-color="#15261d"/></radialGradient>
<linearGradient id="gBody" x1="0" y1="-132" x2="0" y2="140" gradientUnits="userSpaceOnUse">
 <stop offset="0" stop-color="#4a4628"/><stop offset=".2" stop-color="#6c6232"/><stop offset=".38" stop-color="#a08439"/>
 <stop offset=".52" stop-color="#cf9d3c"/><stop offset=".66" stop-color="#e2973a"/><stop offset=".82" stop-color="#e98a34"/><stop offset="1" stop-color="#f3b25a"/></linearGradient>
<linearGradient id="gShade" x1="0" y1="-132" x2="0" y2="140" gradientUnits="userSpaceOnUse">
 <stop offset="0" stop-color="#1a1408" stop-opacity=".35"/><stop offset=".25" stop-color="#1a1408" stop-opacity="0"/>
 <stop offset=".85" stop-color="#5a2a08" stop-opacity="0"/><stop offset="1" stop-color="#5a2a08" stop-opacity=".25"/></linearGradient>
<linearGradient id="gLen" x1="0" y1="0" x2="840" y2="0" gradientUnits="userSpaceOnUse">
 <stop offset="0" stop-color="#3a2a10" stop-opacity=".18"/><stop offset=".2" stop-color="#3a2a10" stop-opacity="0"/>
 <stop offset=".85" stop-color="#3a2a10" stop-opacity="0"/><stop offset="1" stop-color="#3a2a10" stop-opacity=".2"/></linearGradient>
<linearGradient id="gDorsal" x1="0" y1="-222" x2="0" y2="-122" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#8a7a4a"/><stop offset="1" stop-color="#58502c"/></linearGradient>
<linearGradient id="gAdipose" x1="0" y1="-120" x2="0" y2="-76" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#d4542a"/><stop offset="1" stop-color="#a86a2c"/></linearGradient>
<linearGradient id="gTail" x1="838" y1="0" x2="986" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#b9762e"/><stop offset=".35" stop-color="#d8662a"/><stop offset="1" stop-color="#c24a24"/></linearGradient>
<linearGradient id="gFin" x1="0" y1="112" x2="0" y2="250" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#d8702a"/><stop offset=".6" stop-color="#ee9632"/><stop offset="1" stop-color="#f6b84e"/></linearGradient>
<linearGradient id="gPect" x1="250" y1="86" x2="360" y2="226" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#d06a28"/><stop offset=".6" stop-color="#ec9232"/><stop offset="1" stop-color="#f6b84e"/></linearGradient>
<filter id="sh" x="-10%" y="-20%" width="120%" height="140%"><feGaussianBlur in="SourceAlpha" stdDeviation="6"/><feOffset dy="8"/><feComponentTransfer><feFuncA type="linear" slope=".5"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>'''

def contours():
    o = []
    for i in range(9):
        r = 70 + i * 34; pts = []
        for k in range(73):
            t = k / 72 * 2 * math.pi
            rr = r * (1 + .10 * math.sin(3 * t + i * .7) + .06 * math.sin(5 * t + 1.3 + i * .4))
            pts.append((330 + rr * math.cos(t) * 1.15, 380 + rr * math.sin(t) * .82))
        o.append(f'<path d="M{" L".join(f"{x:.1f},{y:.1f}" for x, y in pts)}Z" fill="none" stroke="#d9c79a" stroke-opacity="{.10 if i % 4 else .17}" stroke-width="{1.5 if i % 4 else 2.4}"/>')
    return ''.join(o)

def svg(frac=.9):
    scale = 512 * frac / 986
    tx = (512 - 986 * scale) / 2
    ty = 256 - 12 * scale                          # body sits a little above center, fins hang below
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">{defs()}'
            f'<rect width="512" height="512" fill="url(#bg)"/>{contours()}<g filter="url(#sh)">{fish_group(scale, tx, ty)}</g></svg>')

if __name__ == '__main__':
    open(sys.argv[1], 'w').write(svg(float(sys.argv[2]) if len(sys.argv) > 2 else .9))
