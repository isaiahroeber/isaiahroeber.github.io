"""Link-preview image (1200x630) for Kype: wordmark plus the traced trout on the blue topo background."""
import base64, math, subprocess, sys
sys.path.insert(0, '.')
import trace

f800 = base64.b64encode(open('/tmp/fontdl/x/package/files/overpass-latin-800-normal.woff2', 'rb').read()).decode()
f600 = base64.b64encode(open('/tmp/fontdl/x/package/files/overpass-latin-600-normal.woff2', 'rb').read()).decode()
icon = trace.svg(.9, None, angle=15.8, depth=1.15)
fish = icon[icon.index('<g fill="none" stroke="#f4ecd8"'):icon.rindex('</svg>')]

def contours():
    o = []
    for i in range(12):
        r = 70 + i * 40; pts = []
        for k in range(97):
            t = k / 96 * 2 * math.pi
            rr = r * (1 + .10 * math.sin(3 * t + i * .7) + .06 * math.sin(5 * t + 1.3 + i * .4))
            pts.append((760 + rr * math.cos(t) * 1.25, 430 + rr * math.sin(t) * .8))
        o.append(f'<path d="M{" L".join(f"{x:.1f},{y:.1f}" for x, y in pts)}Z" fill="none" stroke="#bcd6f0" '
                 f'stroke-opacity="{.12 if i % 4 else .2}" stroke-width="{2 if i % 4 else 3}"/>')
    return ''.join(o)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630"><defs>
<style>@font-face{{font-family:O8;src:url(data:font/woff2;base64,{f800})}}@font-face{{font-family:O6;src:url(data:font/woff2;base64,{f600})}}</style>
<radialGradient id="bg" cx="62%" cy="45%" r="80%"><stop offset="0" stop-color="#2d5885"/><stop offset=".65" stop-color="#1c3d63"/><stop offset="1" stop-color="#122a47"/></radialGradient></defs>
<rect width="1200" height="630" fill="url(#bg)"/>{contours()}
<g transform="translate(560 18) scale(1.22)">{fish}</g>
<text x="84" y="300" font-family="O8" font-size="168" fill="#f4ecd8" letter-spacing="-2">Kype</text>
<text x="90" y="372" font-family="O6" font-size="40" fill="#cfe0f2">Colorado fishing map</text>
<text x="90" y="430" font-family="O6" font-size="27" fill="#9fbadb">Live flows, public access, flies</text>
<text x="90" y="468" font-family="O6" font-size="27" fill="#9fbadb">and shop reports</text>
</svg>'''
open('share.svg', 'w').write(svg)
E = '''
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 630})
        await pg.set_content('<html><body style="margin:0">' + open('share.svg').read() + '</body></html>')
        await pg.wait_for_timeout(500)
        await pg.screenshot(path='share.png'); await b.close()
asyncio.run(main())
'''
subprocess.run(['python3', '-c', E], check=True)
