"""Draws the brown trout app icon as SVG (original artwork)."""
import math, random, sys
random.seed(7)
ROT = -24

BODY = ("M 70,-15 C 118,-30 168,-49 230,-53 C 292,-56 342,-45 382,-28 C 402,-20 415,-10 421,0 "
        "C 417,9 405,17 389,23 C 360,35 300,47 240,47 C 180,47 120,31 70,16 Z")
TAIL = "M 80,-15 C 60,-20 32,-42 4,-54 C 13,-30 17,-12 15,0 C 17,12 13,30 4,54 C 32,42 60,20 80,15 Z"
DORSAL = "M 192,-49 C 198,-74 213,-92 234,-96 C 251,-97 263,-88 268,-77 C 263,-67 261,-58 261,-52 Z"
def bez(p0, p1, p2, p3, t):
    return tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t**2*c + t**3*d for a, b, c, d in zip(p0, p1, p2, p3))
_A = bez((70,-15), (118,-30), (168,-49), (230,-53), .15); _B = bez((70,-15), (118,-30), (168,-49), (230,-53), .31)
ADIPOSE = f"M {_A[0]-1:.1f},{_A[1]+2:.1f} C {_A[0]+2:.1f},{_A[1]-14:.1f} {_B[0]-7:.1f},{_B[1]-18:.1f} {_B[0]+2:.1f},{_B[1]-10:.1f} C {_B[0]+2:.1f},{_B[1]-5:.1f} {_B[0]+1:.1f},{_B[1]-1:.1f} {_B[0]:.1f},{_B[1]+2:.1f} Z"
ANAL = "M 152,37 C 147,58 132,68 116,66 C 118,55 121,43 126,31 Z"
PELVIC = "M 240,47 C 234,65 219,74 203,72 C 207,62 211,53 214,46 Z"
PECTORAL = "M 338,22 C 326,36 308,50 288,56 C 292,46 302,34 318,22 Z"

def inside(x, y):
    # rough body envelope for spot placement (top/bottom as functions of x)
    if x < 80 or x > 375: return False
    t = (x - 70) / (421 - 70)
    top = -15 - 40 * math.sin(math.pi * min(1, t / 0.62) * 0.5) if t < .62 else -55 + (t - .62) / .38 * 45
    bot = 16 + 31 * math.sin(math.pi * min(1, t / 0.55) * 0.5) if t < .55 else 47 - (t - .55) / .45 * 30
    return top + 4 < y < bot - 4

def spots():
    blk, red = [], []
    tries = 0
    while len(blk) < 52 and tries < 8000:
        tries += 1
        x = random.uniform(92, 376); y = random.uniform(-54, 12)
        if not inside(x, y) or random.random() > (0.18 + 0.82 * ((12 - y) / 66) ** 1.3) * (0.4 + 0.6 * (x - 90) / 286): continue
        if 336 < x < 380 and y > -10: continue  # keep the cheek clean
        r = random.uniform(2.2, 3.6) + (1.3 if y < -28 and random.random() < .4 else 0)
        if all(math.hypot(x - a, y - b) > r + q + 2.6 for a, b, q in blk): blk.append((x, y, r))
    tries = 0
    while len(red) < 12 and tries < 8000:
        tries += 1
        x = random.uniform(118, 334); y = random.uniform(-16, 16)
        if not inside(x, y): continue
        r = random.uniform(2.9, 3.9)
        if all(math.hypot(x - a, y - b) > r + q + 4.5 for a, b, q in blk + red): red.append((x, y, r))
    return blk, red

def spot(x, y, r):
    # an irregular dark spot: a blob plus an offset lobe, sometimes a cross
    a = random.uniform(0, 180)
    out = f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{r*random.uniform(.7,.95):.1f}" transform="rotate({a:.0f} {x:.1f} {y:.1f})" fill="#1c1408"/>'
    if random.random() < .25:
        out += f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r*1.25:.1f}" ry="{r*.42:.1f}" transform="rotate({a+70:.0f} {x:.1f} {y:.1f})" fill="#1c1408"/>'
    return out

def svg(size=512, scale=1.0, bg=True, contours=True):
    blk, red = spots()
    s = []
    s.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 512 512">')
    s.append('''<defs>
<radialGradient id="bg" cx="42%" cy="38%" r="75%"><stop offset="0" stop-color="#2f4d3b"/><stop offset=".65" stop-color="#1f3629"/><stop offset="1" stop-color="#16271e"/></radialGradient>
<linearGradient id="body" x1="0" y1="-56" x2="0" y2="48" gradientUnits="userSpaceOnUse">
 <stop offset="0" stop-color="#3b2e14"/><stop offset=".22" stop-color="#5e4a22"/><stop offset=".45" stop-color="#9a7834"/>
 <stop offset=".62" stop-color="#c9a24c"/><stop offset=".8" stop-color="#e7cd8c"/><stop offset="1" stop-color="#f4e7c3"/></linearGradient>
<linearGradient id="len" x1="70" y1="0" x2="421" y2="0" gradientUnits="userSpaceOnUse">
 <stop offset="0" stop-color="#2a200c" stop-opacity=".55"/><stop offset=".25" stop-color="#2a200c" stop-opacity="0"/>
 <stop offset=".8" stop-color="#2a200c" stop-opacity="0"/><stop offset="1" stop-color="#3a2a0e" stop-opacity=".25"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="-40" x2="0" y2="10" gradientUnits="userSpaceOnUse">
 <stop offset="0" stop-color="#fff6d8" stop-opacity="0"/><stop offset=".55" stop-color="#fff6d8" stop-opacity=".28"/><stop offset="1" stop-color="#fff6d8" stop-opacity="0"/></linearGradient>
<linearGradient id="fin" x1="0" y1="-100" x2="0" y2="-45" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#7d6431"/><stop offset="1" stop-color="#4f3d1b"/></linearGradient>
<linearGradient id="tailg" x1="4" y1="0" x2="82" y2="0" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#46371a"/><stop offset="1" stop-color="#6c5528"/></linearGradient>
<linearGradient id="low" x1="0" y1="25" x2="0" y2="75" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#b48a3a"/><stop offset=".6" stop-color="#d6b064"/><stop offset="1" stop-color="#e8cc8c"/></linearGradient>
<clipPath id="dorsalclip"><path d="''' + DORSAL + '''"/></clipPath><clipPath id="bodyclip"><path d="''' + BODY + '''"/></clipPath>
<filter id="shadow" x="-20%" y="-30%" width="140%" height="160%"><feGaussianBlur in="SourceAlpha" stdDeviation="7"/><feOffset dy="8"/><feComponentTransfer><feFuncA type="linear" slope=".45"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
</defs>''')
    if bg:
        s.append('<rect width="512" height="512" fill="url(#bg)"/>')
        if contours:
            # faint topographic contours
            for i in range(9):
                r = 70 + i * 34
                pts = []
                for k in range(73):
                    a = k / 72 * 2 * math.pi
                    rr = r * (1 + .10 * math.sin(3 * a + i * .7) + .06 * math.sin(5 * a + 1.3 + i * .4))
                    pts.append((330 + rr * math.cos(a) * 1.15, 380 + rr * math.sin(a) * .82))
                d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z'
                s.append(f'<path d="{d}" fill="none" stroke="#d9c79a" stroke-opacity="{.11 if i % 4 else .2}" stroke-width="{1.6 if i % 4 else 2.6}"/>')
    tx = 256 - 212 * scale; ty = 262
    s.append(f'<g transform="translate(262 254) rotate({ROT}) scale({scale}) translate(-212 0)" filter="url(#shadow)">')
    ol = 'stroke="#22180a" stroke-width="1.6" stroke-linejoin="round"'
    s.append(f'<path d="{TAIL}" fill="url(#tailg)" {ol}/>')
    # tail rays
    for k in range(-6, 7):
        y2 = k * 8.2
        s.append(f'<path d="M78,{k*2.2:.1f} Q42,{y2*0.75:.1f} 12,{y2:.1f}" stroke="#2a1f0b" stroke-opacity=".35" stroke-width=".9" fill="none"/>')
    s.append(f'<path d="{DORSAL}" fill="url(#fin)" {ol}/>')
    s.append('<g clip-path="url(#dorsalclip)">')
    for k in range(8):
        x0 = 196 + k * 9; s.append(f'<path d="M{x0},-48 L{x0 + 14 + k*2},-{100 - k*3}" stroke="#2a1f0b" stroke-opacity=".35" stroke-width=".9"/>')
    s.append('</g>')
    for (x, y, r) in [(214, -70, 2.6), (229, -82, 2.4), (244, -74, 2.8), (255, -84, 2.2), (233, -62, 2.2), (250, -60, 2.0)]:
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#1a1207"/>')
    s.append(f'<path d="{ADIPOSE}" fill="#5c4720" stroke="#22180a" stroke-width="1.4" stroke-linejoin="round"/>')
    s.append(f'<path d="M {_A[0]+1:.1f},{_A[1]-6:.1f} C {_A[0]+4:.1f},{_A[1]-11:.1f} {_B[0]-5:.1f},{_B[1]-13:.1f} {_B[0]+1:.1f},{_B[1]-8:.1f}" stroke="#d0632f" stroke-width="2" fill="none" stroke-linecap="round"/>')
    for p, rays in ((ANAL, [(126,33,118,64),(132,34,126,66),(139,35,134,66),(146,36,142,62)]), (PELVIC, [(214,48,205,70),(221,48,214,72),(228,48,223,71),(235,47,232,66)])):
        s.append(f'<path d="{p}" fill="url(#low)" {ol}/>')
        for x1, y1, x2, y2 in rays: s.append(f'<path d="M{x1},{y1} L{x2},{y2}" stroke="#6b5120" stroke-opacity=".4" stroke-width=".9"/>')
    # body
    s.append(f'<path d="{BODY}" fill="url(#body)"/>')
    s.append('<g clip-path="url(#bodyclip)">')
    s.append(f'<path d="{BODY}" fill="url(#len)"/>')
    s.append('<path d="M 90,-12 C 170,-34 300,-38 380,-18 L 380,6 C 300,-8 170,-4 90,4 Z" fill="url(#sheen)"/>')
    for x, y, r in red:
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 1.9:.1f}" fill="#d6e3e4" fill-opacity=".42"/>')
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#bf3d1e"/>')
        s.append(f'<circle cx="{x - r*.3:.1f}" cy="{y - r*.3:.1f}" r="{r*.35:.1f}" fill="#e2623c" fill-opacity=".7"/>')
    for x, y, r in blk:
        if y > -16: s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 1.3:.1f}" fill="#e9dcb4" fill-opacity=".3"/>')
        s.append(spot(x, y, r))
    # gill cover spots
    for x, y, r in [(362, -22, 2.6), (372, -30, 2.2), (352, -12, 2.4)]:
        s.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#1c1408"/>')
    for x, y, r in [(388,-30,1.8),(398,-24,1.5),(376,-38,2.0),(366,-40,1.8)]: s.append(spot(x, y, r))
    s.append('<path d="M 344,-4 C 270,-7 170,-3 76,1" stroke="#f6ecc8" stroke-opacity=".35" stroke-width="1.3" fill="none"/>')
    s.append('</g>')
    s.append(f'<path d="{BODY[:-2]}" fill="none" {ol}/>')
    # gill plate, mouth, eye
    s.append('<path d="M 356,-38 C 338,-16 336,10 354,34" stroke="#2a1f0b" stroke-opacity=".55" stroke-width="2" fill="none"/>')
    s.append('<path d="M 361,-30 C 350,-12 350,8 362,26" stroke="#f3e2b0" stroke-opacity=".35" stroke-width="1.2" fill="none"/>')
    s.append('<path d="M 420,3 L 400,6 L 372,10" stroke="#22180a" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append('<path d="M 372,10 C 376,14 384,15 392,14" stroke="#22180a" stroke-opacity=".5" stroke-width="1.3" fill="none"/>')
    s.append(f'<path d="{PECTORAL}" fill="url(#low)" {ol} fill-opacity=".92"/>')
    for k in range(4): s.append(f'<path d="M{334-k*5},{24+k*1.5} L{298+k*3},{52-k*3}" stroke="#5a4316" stroke-opacity=".45" stroke-width=".9"/>')
    s.append('<circle cx="390" cy="-11" r="8.6" fill="#d7a537" stroke="#22180a" stroke-width="1.4"/>')
    s.append('<circle cx="391" cy="-11" r="4.8" fill="#0e0a04"/>')
    s.append('<circle cx="388.6" cy="-13.4" r="1.7" fill="#fff" fill-opacity=".9"/>')
    s.append('</g></svg>')
    return '\n'.join(s)

if __name__ == '__main__':
    open(sys.argv[1], 'w').write(svg(scale=float(sys.argv[2]) if len(sys.argv) > 2 else 1.0))
