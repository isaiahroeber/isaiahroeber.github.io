"""Draws the Cutbank logo: the name in Anton (an open-licensed font) with a river cut through it.
Usage: python3 logo.py <anton.woff> <outdir>   -> cutbank-logo.svg and square icon svgs"""
import sys, numpy as np
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon
from shapely.ops import unary_union
font = TTFont(sys.argv[1]); out = sys.argv[2]; gs = font.getGlyphSet(); cmap = font.getBestCmap(); U = font['head'].unitsPerEm

def glyph(ch):
    pen = DecomposingRecordingPen(gs); gs[cmap[ord(ch)]].draw(pen); rings = []; cur = []
    for op, a in pen.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'qCurveTo':
            pts = list(a); p0 = cur[-1]
            for i, c in enumerate(pts[:-1]):
                e = pts[-1] if i == len(pts) - 2 else ((c[0] + pts[i+1][0]) / 2, (c[1] + pts[i+1][1]) / 2)
                for t in np.linspace(0, 1, 13)[1:]:
                    cur.append(tuple((1-t)**2*p0[k] + 2*t*(1-t)*c[k] + t*t*e[k] for k in (0, 1)))
                p0 = e
        elif op == 'curveTo':
            p0 = cur[-1]; b, c, e = a
            for t in np.linspace(0, 1, 17)[1:]:
                cur.append(tuple((1-t)**3*p0[k] + 3*t*(1-t)**2*b[k] + 3*t*t*(1-t)*c[k] + t**3*e[k] for k in (0, 1)))
        elif op in ('closePath', 'endPath'): rings.append(cur)
    g = Polygon()
    for r in sorted((Polygon(r).buffer(0) for r in rings if len(r) > 2), key=lambda p: -p.area): g = g.symmetric_difference(r)
    return g

def text(s, size, gap):  # baseline at y=0, y down
    from shapely import affinity as A
    x = 0; parts = []; k = size / U
    for ch in s:
        g = A.scale(glyph(ch), k, -k, origin=(0, 0)); parts.append(A.translate(g, x, 0)); x += gs[cmap[ord(ch)]].width * k + gap
    return unary_union(parts)

def river(P, n=40):  # points are (x, y, width)
    P = [P[0]] + P + [P[-1]]; o = []
    for i in range(1, len(P) - 2):
        a, q, c, d = map(np.array, P[i-1:i+3])
        o += [.5*(2*q + (c-a)*t + (2*a-5*q+4*c-d)*t*t + (3*q-a-3*c+d)*t**3) for t in np.arange(n) / n]
    o = np.array(o + [np.array(P[-2])], float); g = np.gradient(o[:, :2], axis=0); g /= np.hypot(*g.T)[:, None] + 1e-9
    m = np.c_[-g[:, 1], g[:, 0]] * o[:, 2:] / 2
    return Polygon(np.r_[o[:, :2] + m, (o[:, :2] - m)[::-1]]).buffer(0)

def path(g):
    g = g.simplify(.04); d = ''
    for p in getattr(g, 'geoms', [g]):
        for r in [p.exterior, *p.interiors]: d += 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in r.coords[:-1]) + 'Z'
    return d

word = text('CUTBANK', 214, 5.5); x0, y0, x1, y1 = word.bounds; w, h = x1 - x0, y1 - y0
fx = lambda f: x0 + w * f; fy = lambda f: y0 + h * f
word = word.difference(river([(fx(-.08), fy(.56), 9), (fx(.08), fy(.47), 9), (fx(.27), fy(.52), 10), (fx(.5), fy(.655), 10.5), (fx(.7), fy(.53), 11), (fx(.88), fy(.43), 12), (fx(1.08), fy(.53), 12)]))
open(f'{out}/cutbank-logo.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}"><path fill="#f4ecd8" fill-rule="evenodd" d="{path(word)}"/></svg>')
c = text('C', 400, 0); x0, y0, x1, y1 = c.bounds; w, h = x1 - x0, y1 - y0
c = c.difference(river([(fx(-.4), fy(.43), 19), (fx(.05), fy(.455), 20), (fx(.5), fy(.52), 22), (fx(.95), fy(.585), 24), (fx(1.4), fy(.61), 25)]))
for name, frac in (('icon', .70), ('maskable', .58)):
    s = 512 * frac / h
    open(f'{out}/{name}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" fill="#16324f"/><path transform="translate(256 256) scale({s:.4f}) translate({-(x0+x1)/2:.2f} {-(y0+y1)/2:.2f})" fill="#f4ecd8" fill-rule="evenodd" d="{path(c)}"/></svg>')
