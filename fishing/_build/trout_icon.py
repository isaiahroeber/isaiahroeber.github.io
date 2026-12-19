"""Brown trout app icon, fall spawning male (original artwork). Usage: trout2.py out.svg [scale]"""
import math, random, re, sys
random.seed(11)
ROT = -22

BODY = ("M 80,-17 C 130,-37 175,-61 235,-65 C 292,-68 335,-58 366,-43 C 390,-32 408,-20 422,-9 "
        "C 428,-6 432,-3 431,1 L 434,3 C 438,1 441,-1 443,-1 C 447,1 448,9 440,15 C 418,26 393,31 371,37 "
        "C 338,49 290,59 235,59 C 175,59 125,37 80,18 Z")
TAIL = "M 92,-17 C 68,-23 38,-47 6,-62 C 15,-35 19,-14 17,0 C 19,14 15,35 6,62 C 38,47 68,23 92,17 Z"
DORSAL = "M 200,-61 C 208,-90 225,-107 250,-111 C 269,-112 282,-101 287,-88 C 280,-78 276,-69 274,-63 Z"
ANAL = "M 164,45 C 160,70 143,82 121,80 C 124,67 128,53 135,39 Z"
PELVIC = "M 254,58 C 248,80 229,91 207,88 C 212,76 216,65 220,57 Z"
PECTORAL = "M 352,30 C 338,49 315,63 289,69 C 294,57 306,42 325,30 Z"

def bez(p0, p1, p2, p3, t):
    return tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t**2*c + t**3*d for a, b, c, d in zip(p0, p1, p2, p3))
_A = bez((80,-17), (130,-37), (175,-61), (235,-65), .16); _B = bez((80,-17), (130,-37), (175,-61), (235,-65), .31)
ADIPOSE = (f"M {_A[0]-1:.1f},{_A[1]+2:.1f} C {_A[0]+2:.1f},{_A[1]-15:.1f} {_B[0]-8:.1f},{_B[1]-20:.1f} {_B[0]+3:.1f},{_B[1]-11:.1f} "
           f"C {_B[0]+3:.1f},{_B[1]-6:.1f} {_B[0]+1:.1f},{_B[1]-1:.1f} {_B[0]:.1f},{_B[1]+2:.1f} Z")

def poly(d, n=24):
    """Sample an M/C/L/Z path into a polygon."""
    toks = re.findall(r'[MCLZ]|-?\d+\.?\d*', d); pts = []; i = 0; cur = None; cmd = None
    while i < len(toks):
        t = toks[i]
        if t in 'MCLZ': cmd = t; i += 1; continue
        if cmd == 'M': cur = (float(toks[i]), float(toks[i+1])); pts.append(cur); i += 2
        elif cmd == 'L': cur = (float(toks[i]), float(toks[i+1])); pts.append(cur); i += 2
        elif cmd == 'C':
            c = [(float(toks[i+k]), float(toks[i+k+1])) for k in (0, 2, 4)]
            pts += [bez(cur, c[0], c[1], c[2], j / n) for j in range(1, n + 1)]; cur = c[2]; i += 6
        else: i += 1
    return pts
BP = poly(BODY)
def inside(x, y, P=BP):
    c = False
    for i in range(len(P)):
        (x1, y1), (x2, y2) = P[i], P[i-1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
def margin(x, y, m):
    return all(inside(x + dx, y + dy) for dx, dy in ((m, 0), (-m, 0), (0, m), (0, -m)))

def blot(x, y, r, col='#140d05'):
    a = random.uniform(0, 180)
    s = f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{r*random.uniform(.72,.95):.1f}" transform="rotate({a:.0f} {x:.1f} {y:.1f})" fill="{col}"/>'
    if random.random() < .18:
        s += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r*1.2:.1f}" ry="{r*.45:.1f}" transform="rotate({a+65:.0f} {x:.1f} {y:.1f})" fill="{col}"/>'
    return s

def spots():
    blk, red, pale = [], [], []
    for _ in range(20000):
        if len(blk) >= 118: break
        x = random.uniform(95, 425); y = random.uniform(-66, 40)
        if not margin(x, y, 4): continue
        head = x > 340
        lim = 22 - (x - 95) / 330 * 14  # black spots reach lower toward the tail
        if y > lim: continue
        if head and (y > -4 or math.hypot(x - 394, y + 22) < 17 or x > 416): continue
        p = 0.35 + 0.65 * ((lim - y) / 80)
        if random.random() > p: continue
        r = (random.uniform(1.8, 3.0) if head else random.uniform(2.4, 4.4) + (1.4 if y < -30 and random.random() < .45 else 0))
        if all(math.hypot(x - a, y - b) > r + q + 2.2 for a, b, q in blk): blk.append((x, y, r))
    for _ in range(20000):
        if len(red) >= 20: break
        x = random.uniform(105, 345); y = random.uniform(-6, 42)
        if not margin(x, y, 7): continue
        r = random.uniform(3.0, 4.6)
        if all(math.hypot(x - a, y - b) > r + q + 4.5 for a, b, q in blk + red): red.append((x, y, r))
    for _ in range(20000):
        if len(pale) >= 14: break
        x = random.uniform(105, 345); y = random.uniform(10, 50)
        if not margin(x, y, 6): continue
        r = random.uniform(2.4, 3.6)
        if all(math.hypot(x - a, y - b) > r + q + 4 for a, b, q in blk + red + pale): pale.append((x, y, r))
    return blk, red, pale

def svg(scale=1.0):
    blk, red, pale = spots()
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">', '''<defs>
<radialGradient id="bg" cx="42%" cy="38%" r="75%"><stop offset="0" stop-color="#2f4d3b"/><stop offset=".65" stop-color="#1f3629"/><stop offset="1" stop-color="#15261d"/></radialGradient>
<linearGradient id="body" x1="0" y1="-68" x2="0" y2="60" gradientUnits="userSpaceOnUse">
 <stop offset="0" stop-color="#3a3a1a"/><stop offset=".16" stop-color="#55522a"/><stop offset=".33" stop-color="#8a7c38"/>
 <stop offset=".47" stop-color="#c49a3e"/><stop offset=".6" stop-color="#df8d36"/><stop offset=".76" stop-color="#e06d2b"/><stop offset="1" stop-color="#ec8f45"/></linearGradient>
<linearGradient id="len" x1="80" y1="0" x2="437" y2="0" gradientUnits="userSpaceOnUse">
 <stop offset="0" stop-color="#2b1a08" stop-opacity=".45"/><stop offset=".22" stop-color="#2b1a08" stop-opacity="0"/><stop offset="1" stop-color="#2b1a08" stop-opacity="0"/></linearGradient>
<radialGradient id="cheek" cx="366" cy="-2" r="50" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#b98a6a" stop-opacity=".55"/><stop offset=".6" stop-color="#7f8a5a" stop-opacity=".35"/><stop offset="1" stop-color="#7f8a5a" stop-opacity="0"/></radialGradient>
<linearGradient id="sheen" x1="0" y1="-50" x2="0" y2="10" gradientUnits="userSpaceOnUse">
 <stop offset="0" stop-color="#fff2c8" stop-opacity="0"/><stop offset=".6" stop-color="#fff2c8" stop-opacity=".22"/><stop offset="1" stop-color="#fff2c8" stop-opacity="0"/></linearGradient>
<linearGradient id="dorsal" x1="0" y1="-112" x2="0" y2="-60" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#7c7650"/><stop offset="1" stop-color="#4a4626"/></linearGradient>
<linearGradient id="tail" x1="6" y1="0" x2="92" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#e2632c"/><stop offset=".7" stop-color="#c24d22"/><stop offset="1" stop-color="#8a4a22"/></linearGradient>
<linearGradient id="fin" x1="0" y1="35" x2="0" y2="90" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#c95a1f"/><stop offset=".55" stop-color="#e8862d"/><stop offset="1" stop-color="#f4a63e"/></linearGradient>
<linearGradient id="pect" x1="350" y1="30" x2="290" y2="69" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#c95a1f"/><stop offset="1" stop-color="#f2a23c"/></linearGradient>
<clipPath id="bc"><path d="''' + BODY + '''"/></clipPath>
<clipPath id="dc"><path d="''' + DORSAL + '''"/></clipPath><clipPath id="tc"><path d="''' + TAIL + '''"/></clipPath>
<filter id="sh" x="-20%" y="-30%" width="140%" height="160%"><feGaussianBlur in="SourceAlpha" stdDeviation="7"/><feOffset dy="8"/><feComponentTransfer><feFuncA type="linear" slope=".45"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>''', '<rect width="512" height="512" fill="url(#bg)"/>']
    for i in range(9):
        r = 70 + i * 34; pts = []
        for k in range(73):
            a = k / 72 * 2 * math.pi
            rr = r * (1 + .10 * math.sin(3 * a + i * .7) + .06 * math.sin(5 * a + 1.3 + i * .4))
            pts.append((330 + rr * math.cos(a) * 1.15, 380 + rr * math.sin(a) * .82))
        o.append(f'<path d="M{" L".join(f"{x:.1f},{y:.1f}" for x, y in pts)}Z" fill="none" stroke="#d9c79a" stroke-opacity="{.11 if i % 4 else .2}" stroke-width="{1.6 if i % 4 else 2.6}"/>')
    o.append(f'<g transform="translate(262 254) rotate({ROT}) scale({scale}) translate(-226 0)" filter="url(#sh)">')
    OL = 'stroke="#150e05" stroke-width="2.6" stroke-linejoin="round"'
    ray = lambda d, op=.45, w=1.1: f'<path d="{d}" stroke="#3a1a08" stroke-opacity="{op}" stroke-width="{w}" fill="none"/>'
    # tail with rays
    o.append(f'<path d="{TAIL}" fill="url(#tail)" {OL}/>')
    o.append('<g clip-path="url(#tc)">' + ''.join(ray(f"M90,{k*2.4:.1f} Q48,{k*6.8:.1f} 8,{k*9.6:.1f}", .5) for k in range(-6, 7)) + '</g>')
    # dorsal with rays and spots
    o.append(f'<path d="{DORSAL}" fill="url(#dorsal)" {OL}/>')
    o.append('<g clip-path="url(#dc)">' + ''.join(ray(f"M{201+k*9},-60 L{218+k*10},-{114-k*3}", .4) for k in range(9)))
    for x, y, r in [(222, -84, 3.0), (238, -96, 2.6), (252, -80, 3.2), (266, -94, 2.4), (243, -70, 2.4), (262, -70, 2.6), (276, -82, 2.2), (230, -72, 2.0)]:
        o.append(blot(x, y, r))
    o.append('</g>')
    o.append(f'<path d="{ADIPOSE}" fill="#d9662b" {OL}/>')
    o.append(f'<circle cx="{(_A[0]+_B[0])/2+2:.1f}" cy="{(_A[1]+_B[1])/2-7:.1f}" r="2.2" fill="#140d05"/>')
    # lower fins: orange with rays and a pale leading edge
    for p, rays, edge in ((ANAL, [(130,44,120,78),(138,45,130,80),(146,46,140,80),(154,46,151,74)], "M135,39 C128,53 124,67 121,80"),
                          (PELVIC, [(222,58,210,86),(230,58,221,89),(238,58,232,88),(246,58,244,80)], "M220,57 C216,65 212,76 207,88")):
        o.append(f'<path d="{p}" fill="url(#fin)" {OL}/>')
        o += [ray(f"M{a},{b} L{c},{d}") for a, b, c, d in rays]
        o.append(f'<path d="{edge}" stroke="#fde7b8" stroke-width="2" stroke-opacity=".8" fill="none"/>')
    # body
    o.append(f'<path d="{BODY}" fill="url(#body)"/>')
    o.append('<g clip-path="url(#bc)">')
    o.append(f'<path d="{BODY}" fill="url(#len)"/>')
    o.append('<path d="M 95,-14 C 180,-40 310,-46 400,-24 L 400,0 C 310,-14 180,-8 95,4 Z" fill="url(#sheen)"/>')
    o.append('<path d="M 330,-60 C 360,-40 370,10 360,60 L 450,60 L 450,-60 Z" fill="url(#cheek)"/>')
    for x, y, r in pale:
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#f6d9a8" fill-opacity=".55"/>')
    for x, y, r in red:
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 2.4:.1f}" fill="#f4dfb6" fill-opacity=".68"/>')
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#b8301a"/>')
    for x, y, r in blk:
        if y > -12: o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 1.6:.1f}" fill="#f3dcae" fill-opacity=".45"/>')
        o.append(blot(x, y, r))
    o.append('<path d="M 352,-6 C 270,-9 170,-4 86,1" stroke="#fbe9c0" stroke-opacity=".3" stroke-width="1.4" fill="none"/>')
    o.append('</g>')
    o.append(f'<path d="{BODY[:-2]}" fill="none" {OL}/>')
    # gill plates, jaw, eye
    o.append('<g clip-path="url(#bc)"><path d="M 352,-60 C 330,-26 328,14 352,52" stroke="#150e05" stroke-width="2.4" fill="none"/>')
    o.append('<path d="M 366,-50 C 352,-20 352,12 366,40" stroke="#150e05" stroke-opacity=".5" stroke-width="1.5" fill="none"/></g>')
    o.append('<path d="M 433,3 C 416,7 398,10 378,13 C 372,14 369,19 371,26" stroke="#150e05" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    o.append('<path d="M 378,13 C 392,17 410,17 428,12" stroke="#150e05" stroke-opacity=".45" stroke-width="1.3" fill="none"/>')
    o.append(f'<path d="{PECTORAL}" fill="url(#pect)" {OL}/>')
    o += [ray(f"M{348-k*6},{32+k*1.5} L{298+k*5},{66-k*4}") for k in range(4)]
    o.append('<circle cx="394" cy="-22" r="10.5" fill="#e0a032" stroke="#150e05" stroke-width="2"/>')
    o.append('<circle cx="395" cy="-22" r="6" fill="#0c0803"/>')
    o.append('<circle cx="392" cy="-25" r="2.1" fill="#fff" fill-opacity=".9"/>')
    o.append('</g></svg>')
    return '\n'.join(o)

if __name__ == '__main__':
    open(sys.argv[1], 'w').write(svg(float(sys.argv[2]) if len(sys.argv) > 2 else 1.0))
