"""Draw the Exam Kit launcher icon (legacy PNGs + adaptive foreground).
Run: python make_icon.py  (needs Pillow). Writes res/mipmap-*/."""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
S = 1024
INDIGO, DEEP, WHITE, LINE, GREEN = (79, 70, 229), (49, 46, 129), (255, 255, 255), (199, 210, 254), (34, 197, 94)


def background(size):
    img = Image.new('RGB', (size, size))
    d = ImageDraw.Draw(img)
    for y in range(size):                       # diagonal-ish vertical gradient
        t = y / size
        d.line([(0, y), (size, y)], fill=tuple(int(INDIGO[i] * (1 - t) + DEEP[i] * t) for i in range(3)))
    return img


def glyph(size, scale=1.0):
    """The white sheet + tick + Wi-Fi arcs on a transparent canvas (centred)."""
    g = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(g)
    u = size / 1024 * scale
    cx, cy = size / 2, size / 2
    def b(x0, y0, x1, y1):
        return [cx + x0 * u, cy + y0 * u, cx + x1 * u, cy + y1 * u]
    # sheet
    d.rounded_rectangle(b(-250, -300, 210, 330), radius=55 * u, fill=WHITE)
    # answer lines
    for i, y in enumerate((-170, -70, 30)):
        d.rounded_rectangle(b(-180, y, -150 + 0, y + 40), radius=20 * u, fill=LINE)       # bubble
        d.rounded_rectangle(b(-110, y, 120 if i != 1 else 60, y + 40), radius=20 * u, fill=LINE)
    # tick
    w = int(58 * u)
    d.line([(cx - 150 * u, cy + 190 * u), (cx - 75 * u, cy + 262 * u), (cx + 70 * u, cy + 120 * u)],
           fill=GREEN, width=w, joint='curve')
    # Wi-Fi arcs, top-right
    ox, oy = cx + 255 * u, cy - 205 * u
    for r in (95, 165, 235):
        d.arc([ox - r * u, oy - r * u, ox + r * u, oy + r * u], start=-140, end=-40, fill=WHITE, width=int(44 * u))
    d.ellipse([ox - 30 * u, oy - 30 * u, ox + 30 * u, oy + 30 * u], fill=WHITE)
    return g


def legacy(px, round_=False):
    big = background(S).convert('RGBA')
    big.alpha_composite(glyph(S, 0.78))
    mask = Image.new('L', (S, S), 0)
    md = ImageDraw.Draw(mask)
    if round_:
        md.ellipse([0, 0, S - 1, S - 1], fill=255)
    else:
        md.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * 0.22), fill=255)
    out = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    out.paste(big, (0, 0), mask)
    return out.resize((px, px), Image.LANCZOS)


DENS = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}
for name, k in DENS.items():
    d = os.path.join(HERE, 'res', 'mipmap-' + name)
    os.makedirs(d, exist_ok=True)
    legacy(int(48 * k)).save(os.path.join(d, 'ic_launcher.png'), optimize=True)
    legacy(int(48 * k), round_=True).save(os.path.join(d, 'ic_launcher_round.png'), optimize=True)
    # adaptive foreground: 108dp canvas, artwork inside the 66dp safe circle
    fg = glyph(S, 0.62).resize((int(108 * k), int(108 * k)), Image.LANCZOS)
    fg.save(os.path.join(d, 'ic_launcher_foreground.png'), optimize=True)
    bg = background(S).resize((int(108 * k), int(108 * k)), Image.LANCZOS)
    bg.save(os.path.join(d, 'ic_launcher_background.png'), optimize=True)
os.makedirs(os.path.join(HERE, 'res', 'mipmap-anydpi-v26'), exist_ok=True)
for n in ('ic_launcher', 'ic_launcher_round'):
    with open(os.path.join(HERE, 'res', 'mipmap-anydpi-v26', n + '.xml'), 'w') as f:
        f.write('<?xml version="1.0" encoding="utf-8"?>\n'
                '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
                '    <background android:drawable="@mipmap/ic_launcher_background" />\n'
                '    <foreground android:drawable="@mipmap/ic_launcher_foreground" />\n'
                '</adaptive-icon>\n')
legacy(512).save(os.path.join(HERE, 'icon-512.png'))
print('icons written')
