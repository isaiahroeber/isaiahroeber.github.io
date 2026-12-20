"""Kype artwork from the owner's own brown trout drawing (src.png): welcome fish, app icons, link preview."""
import base64, subprocess, sys
import cv2, numpy as np
sys.path.insert(0, '../v5'); import trace
SITE = '/home/claude/cofish/site'
fish = cv2.imread('pose_d.png', cv2.IMREAD_UNCHANGED)  # BGRA, cream body, navy ink
# welcome-screen fish
w = 1000; cv2.imwrite(f'{SITE}/kype-fish.png', cv2.resize(fish, (w, round(fish.shape[0] * w / fish.shape[1])), interpolation=cv2.INTER_AREA))
# icon background = traced icon minus the old fish
icon = trace.svg(.9, None, angle=15.8, depth=1.15)
bg = icon[:icon.index('<g fill="none" stroke="#f4ecd8"')] + '</svg>'
open('bg.svg', 'w').write(bg)
subprocess.run(['python3', '../render.py', 'bg.svg', 'bg1024.png', '1024'], check=True)
B = cv2.imread('bg1024.png', cv2.IMREAD_UNCHANGED)[..., :3].astype(np.float32)
def comp(frac):
    S = 1024; fw = int(S * frac); f = cv2.resize(fish, (fw, round(fish.shape[0] * fw / fish.shape[1])), interpolation=cv2.INTER_AREA).astype(np.float32)
    x = (S - fw) // 2; y = (S - f.shape[0]) // 2 + 10
    out = B.copy(); a = f[..., 3:] / 255
    out[y:y + f.shape[0], x:x + fw] = f[..., :3] * a + out[y:y + f.shape[0], x:x + fw] * (1 - a)
    return out.astype(np.uint8)
full, mask = comp(.92), comp(.74)
for n, s in [('180', 180), ('192', 192), ('512', 512)]:
    cv2.imwrite(f'{SITE}/icons/kype-{n}.png', cv2.resize(full, (s, s), interpolation=cv2.INTER_AREA))
cv2.imwrite(f'{SITE}/icons/kype-maskable-512.png', cv2.resize(mask, (512, 512), interpolation=cv2.INTER_AREA))
cv2.imwrite('icon_preview.png', cv2.resize(full, (512, 512), interpolation=cv2.INTER_AREA))
# link preview
s = open('../v5/share.svg').read()
a = s.index('<g transform="translate(560 18) scale(1.22)">'); b = s.index('<text', a)
_, png = cv2.imencode('.png', cv2.resize(fish, (640, round(fish.shape[0] * 640 / fish.shape[1])), interpolation=cv2.INTER_AREA))
s = s[:a] + f'<image href="data:image/png;base64,{base64.b64encode(png).decode()}" x="540" y="200" width="640"/>\n' + s[b:]
open('share.svg', 'w').write(s)
