"""Home-screen icon: Duane Raver's brown trout painting (U.S. Fish and Wildlife Service, public domain)
cut out and set on the app's dark green contour background.
Usage: python3 make.py raver_src.png outdir"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from scipy import ndimage

src, out = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
d = 255 - im.min(axis=2)                          # how far from white
lab, n = ndimage.label(d < 24)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(edge))
bg = ndimage.binary_opening(bg, iterations=1) | bg
near = ndimage.binary_dilation(bg, iterations=3) & ~bg
a = np.where(bg, 0.0, 1.0)
a[near] = np.clip((d[near] - 26) / 45, 0, 1)
a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6))).astype(np.float32) / 255
a[ndimage.binary_erosion(~bg, iterations=4)] = 1
rgb = (im - (1 - a[..., None]) * 255) / np.maximum(a[..., None], .05)   # take the white fringe out
rgb = np.clip(rgb, 0, 255)
fish = Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), 'RGBA')
sys.path.insert(0, __file__.rsplit('/', 1)[0] or '.')
from recolor import recolor
fish = recolor(fish)
fish.save(f'{out}/fish_spawn.png')
from edit import reshape
fish = reshape(fish)
fish = fish.crop(fish.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox())
f_rgb = ImageEnhance.Contrast(ImageEnhance.Color(fish.convert('RGB')).enhance(1.0)).enhance(1.03)
fish = Image.merge('RGBA', (*f_rgb.split(), fish.getchannel('A')))
print('fish', fish.size)

S = 1024
def background():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 512 512"><defs>'
         '<radialGradient id="bg" cx="42%" cy="38%" r="75%"><stop offset="0" stop-color="#2f4d3b"/>'
         '<stop offset=".65" stop-color="#1f3629"/><stop offset="1" stop-color="#15261d"/></radialGradient></defs>'
         '<rect width="512" height="512" fill="url(#bg)"/>']
    for i in range(9):
        r = 70 + i * 34; pts = []
        for k in range(73):
            t = k / 72 * 2 * math.pi
            rr = r * (1 + .10 * math.sin(3 * t + i * .7) + .06 * math.sin(5 * t + 1.3 + i * .4))
            pts.append((330 + rr * math.cos(t) * 1.15, 380 + rr * math.sin(t) * .82))
        o.append(f'<path d="M{" L".join(f"{x:.1f},{y:.1f}" for x, y in pts)}Z" fill="none" stroke="#d9c79a" '
                 f'stroke-opacity="{.10 if i % 4 else .17}" stroke-width="{1.5 if i % 4 else 2.4}"/>')
    open(f'{out}/bg.svg', 'w').write(''.join(o) + '</svg>')
    subprocess.run(['python3', '/home/claude/cofish/art/render.py', f'{out}/bg.svg', f'{out}/bg.png', str(S)], check=True)
    return Image.open(f'{out}/bg.png').convert('RGBA')

def compose(base, length, angle=0, cy=.5):
    k = length / fish.width
    f = fish.resize((round(fish.width * k), round(fish.height * k)), Image.LANCZOS)
    if angle: f = f.rotate(angle, resample=Image.BICUBIC, expand=True)
    canvas = base.copy()
    x, y = (S - f.width) // 2, round(S * cy - f.height / 2)
    sh = Image.new('RGBA', f.size, (6, 14, 9, 0)); sh.putalpha(f.getchannel('A').point(lambda v: v * .55))
    sh = sh.filter(ImageFilter.GaussianBlur(S * .014))
    canvas.alpha_composite(sh, (x, y + round(S * .018)))
    canvas.alpha_composite(f, (x, y))
    return canvas.convert('RGB')

base = background()
full = compose(base, S * .9)
mask = compose(base, S * .74)
full.save(f'{out}/master.png')
for s in (180, 192, 512):
    full.resize((s, s), Image.LANCZOS).save(f'{out}/trout-{s}.png')
mask.resize((512, 512), Image.LANCZOS).save(f'{out}/trout-maskable-512.png')
