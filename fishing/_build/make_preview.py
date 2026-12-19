"""Builds index-new.html (the "field" look preview) from index.html, so both pages share one app.js and data.
Run from the site folder: python3 ../build/make_preview.py"""
s = open('index.html').read()
rep = [
 ('<html lang="en">', '<html lang="en" class="fl">'),
 ('<meta name="theme-color" content="#12261f">', '<meta name="theme-color" content="#1f3629">'),
 ('<link rel="manifest" href="manifest.webmanifest">', '<link rel="manifest" href="manifest-new.webmanifest">'),
 ('<link rel="icon" href="icons/icon-192.png">', '<link rel="icon" href="icons/trout-192.png">'),
 ('<link rel="apple-touch-icon" href="icons/icon-192.png">', '<link rel="apple-touch-icon" href="icons/trout-180.png">\n<meta name="apple-mobile-web-app-title" content="CO Fishing">'),
 ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=Overpass:wght@400;600;800&display=swap" rel="stylesheet">',
  '<link rel="preload" href="fonts/public-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="preload" href="fonts/source-serif-4-latin-600-italic.woff2" as="font" type="font/woff2" crossorigin>\n<link rel="stylesheet" href="fonts/fonts.css">'),
 ('<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">',
  '<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">\n<link rel="stylesheet" href="look-field.css">'),
 ('<h3 style="margin-top:14px">Settings</h3>',
  '<h3 style="margin-top:14px">Look</h3>\n  <p class="note" style="margin-top:0">You\'re trying the new look. Your saved waters and settings are shared with the classic one. <a href="index.html">Switch back to the classic look</a></p>\n  <h3 style="margin-top:14px">Settings</h3>'),
]
for a, b in rep:
    assert a in s, a[:60]
    s = s.replace(a, b, 1)
open('index-new.html', 'w').write(s)
print('index-new.html written')
