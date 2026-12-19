"""Line-art icon: a big male brown trout outline (deep body, big head, long hooked jaw),
drawn from trout anatomy. Cream lines on the app's dark green.
Usage: python3 trout4.py out.svg [fish_length_fraction]"""
import sys

# anatomy in a 0..1000 frame, fish facing left, y down (mirrored to face right when drawn)
BODY = ('M28,26 C14,16 10,2 20,-8 C56,-60 160,-130 330,-162 C420,-178 500,-182 560,-178 '
        'C690,-166 782,-124 848,-90 C870,-80 884,-74 900,-72 L900,72 '
        'C884,74 870,80 848,90 C782,124 690,172 560,182 C460,188 390,180 340,166 '
        'C290,152 250,140 200,138 C130,136 60,136 24,126 C0,118 -14,98 -12,76 '
        'C-10,52 0,32 16,28 C30,26 34,40 30,56 C28,76 44,96 80,104 C150,110 220,96 276,76 '
        'C200,52 100,34 40,28 C34,28 30,27 28,26 Z')
TAIL = 'M892,-74 C934,-106 974,-152 1006,-188 C1016,-194 1022,-186 1018,-176 C998,-120 978,-56 980,0 C978,56 998,120 1018,176 C1022,186 1016,194 1006,188 C974,152 934,106 892,74 Z'
DORSAL = 'M470,-174 C476,-218 496,-254 526,-276 C566,-280 606,-266 634,-250 C622,-224 620,-196 630,-166 Z'
ADIPOSE = 'M806,-104 C812,-128 834,-138 854,-128 C846,-116 842,-104 846,-90 Z'
ANAL = 'M766,130 C768,170 782,204 808,226 C842,236 872,216 880,190 C854,168 838,136 834,104 Z'
PELVIC = 'M598,184 C602,228 620,260 650,280 C686,290 716,270 724,240 C692,222 662,202 638,182 Z'
PECT = 'M380,142 C384,198 400,242 430,268 C470,282 512,262 530,224 C494,202 448,178 406,152 Z'
GILL = 'M322,-142 C376,-86 384,52 336,160'
PREOP = 'M282,-104 C320,-56 326,40 300,112'
MAXILLA = 'M58,14 C140,22 228,44 300,66'
TEETH = [((60, 31), 1), ((100, 37), 1), ((140, 45), 1), ((60, 99), -1), ((100, 105), -1), ((140, 106), -1), ((180, 103), -1)]
def fan(base0, base1, edge, n):
    """n rays from evenly spaced points on the base to points on a cubic outer edge"""
    (p0, p1, p2, p3) = edge
    out = []
    for k in range(n):
        t = (k + 1) / (n + 1)
        bx, by = base0[0] + (base1[0] - base0[0]) * t, base0[1] + (base1[1] - base0[1]) * t
        ex = (1-t)**3*p0[0] + 3*(1-t)**2*t*p1[0] + 3*(1-t)*t*t*p2[0] + t**3*p3[0]
        ey = (1-t)**3*p0[1] + 3*(1-t)**2*t*p1[1] + 3*(1-t)*t*t*p2[1] + t**3*p3[1]
        out.append(((round(bx), round(by)), (round(bx + (ex - bx) * .9), round(by + (ey - by) * .9))))
    return out

RAYS = {
    'dorsal': fan((474, -172), (628, -166), ((526, -276), (566, -280), (606, -266), (634, -250)), 5),
    'tail': fan((900, -58), (900, 58), ((1006, -188), (988, -90), (978, 90), (1006, 188)), 6),
    'pect': fan((382, 146), (404, 152), ((430, 268), (470, 282), (512, 262), (530, 224)), 4),
    'pelvic': fan((600, 184), (636, 182), ((650, 280), (686, 290), (716, 270), (724, 240)), 4),
    'anal': fan((770, 128), (832, 106), ((808, 226), (842, 236), (872, 216), (880, 190)), 4),
}

def svg(frac=.86, contours=True):
    length, top, bot = 1034, -280, 290
    scale = 512 * frac / length
    cx = 256 + 4 * scale                                # mirrored: snout on the right
    tx = 256 + (length / 2 - 8) * scale                     # x after mirroring: x' = tx - x*scale
    ty = 256 - (top + bot) / 2 * scale
    W1, W2, W3 = 6.0 / scale, 3.6 / scale, 2.0 / scale   # outline, detail and ray widths in px at 512
    ink, fill = '#f2e6c8', '#203b2d'
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><defs>'
         '<radialGradient id="bg" cx="45%" cy="38%" r="78%"><stop offset="0" stop-color="#2a4636"/>'
         '<stop offset=".7" stop-color="#1a3024"/><stop offset="1" stop-color="#12231a"/></radialGradient></defs>'
         '<rect width="512" height="512" fill="url(#bg)"/>']
    o.append(f'<g transform="translate({tx:.2f} {ty:.2f}) scale({-scale:.5f} {scale:.5f})" fill="{fill}" stroke="{ink}" '
             f'stroke-linejoin="round" stroke-linecap="round">')
    for d in (DORSAL, ADIPOSE, TAIL, ANAL, PELVIC):
        o.append(f'<path d="{d}" stroke-width="{W1:.2f}"/>')
    for k in ('dorsal', 'tail', 'anal', 'pelvic'):
        for (a, b), (c, e) in RAYS[k]:
            o.append(f'<path d="M{a},{b} L{c},{e}" fill="none" stroke-width="{W3:.2f}" stroke-opacity=".5"/>')
    o.append(f'<path d="{BODY}" stroke="none"/>')                       # body fill hides the fin bases
    o.append(f'<path d="{BODY}" fill="none" stroke-width="{W1:.2f}"/>')
    o.append(f'<path d="{GILL}" fill="none" stroke-width="{W2:.2f}"/>')
    o.append(f'<path d="{PREOP}" fill="none" stroke-width="{W3:.2f}" stroke-opacity=".6"/>')
    o.append(f'<path d="{MAXILLA}" fill="none" stroke-width="{W3:.2f}" stroke-opacity=".7"/>')
    o.append(f'<circle cx="166" cy="-44" r="18" fill="none" stroke-width="{W2:.2f}"/>')
    o.append(f'<circle cx="164" cy="-44" r="8.5" fill="{ink}" stroke="none"/>')
    for (x, y), up in TEETH:                       # a few teeth in the open mouth
        o.append(f'<path d="M{x - 7},{y} L{x},{y + 13 * up} L{x + 7},{y} Z" fill="{ink}" stroke="none"/>')
    o.append(f'<path d="{PECT}" stroke-width="{W1:.2f}"/>')
    for (a, b), (c, e) in RAYS['pect']:
        o.append(f'<path d="M{a},{b} L{c},{e}" fill="none" stroke-width="{W3:.2f}" stroke-opacity=".55"/>')
    o.append('</g></svg>')
    return ''.join(o)

if __name__ == '__main__':
    open(sys.argv[1], 'w').write(svg(float(sys.argv[2]) if len(sys.argv) > 2 else .86))
