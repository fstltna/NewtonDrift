"""Draws the digits for the Night Clock saver: savers/NightClock-art.ns

    python3 tools/make_clock_art.py [preview.png]

Made of round-ended strokes, for this clock.  0 is white and 15 black.
"""
import math, os, sys
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = 8; W, H, T = 40, 60, 6.5
def arc(cx, cy, rx, ry, a, b, n=40): return [(cx + rx * math.cos(math.radians(a + (b - a) * i / n)), cy + ry * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
L, R, U, D, M = 8, 32, 7, 53, 28          # the left, right, upper and lower edges, and the waist
DIGITS = {
    0: [arc(20, 20, 12, 13, 180, 360) + arc(20, 40, 12, 13, 0, 180) + [(L, 20)]],
    1: [[(12, 15), (22, U), (22, D)]],
    2: [arc(20, 19, 12, 12, 190, 380) + [(L, D), (R, D)]],
    3: [arc(19, 18, 11, 11, 200, 450) , arc(19, 41, 13, 12, -90, 160)],
    4: [[(26, D), (26, U), (7, 40), (34, 40)]],
    5: [[(30, U), (12, U), (10, 27)] + arc(19, 39, 13, 14, 235, 510)],
    6: [[(27, U)] + arc(22, 40, 14, 30, 250, 190, 20), arc(20, 40, 12, 13, 0, 360)],
    7: [[(L, U), (R, U), (17, D)]],
    8: [arc(20, 17.5, 10, 10.5, 0, 360), arc(20, 40.5, 12.5, 12.5, 0, 360)],
    9: [arc(20, 20, 12, 13, 0, 360), arc(18, 20, 14, 30, 10, 70, 20) + [(13, D)]]}
def draw(strokes, w):
    im = Image.new('L', (w * K, H * K), 0); d = ImageDraw.Draw(im); r = T * K / 2
    for s in strokes:
        p = [(x * K, y * K) for x, y in s]
        d.line(p, fill=255, width=int(T * K))
        for x, y in p: d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    im = im.resize((w, H), Image.LANCZOS)
    return [[15 - round(im.getpixel((x, y)) / 17) for x in range(w)] for y in range(H)]
def pack(l):
    w = len(l[0]); assert w % 8 == 0
    return (w // 2).to_bytes(6, 'big') + bytes(2) + b''.join(v.to_bytes(2, 'big') for v in (0, 0, len(l), w)) + b''.join(bytes(r[x] << 4 | r[x + 1] for x in range(0, w, 2)) for r in l)
def hexs(b): h = b.hex().upper(); return '\n'.join('        "%s"' % h[i:i + 96] for i in range(0, len(h), 96))
pics = [draw(DIGITS[i], W) for i in range(10)] + [draw([[(8, 21), (8, 21)], [(8, 42), (8, 42)]], 16)]
out = ['// Digits for Night Clock, made by tools/make_clock_art.py; the last is the colon\n']
for i, l in enumerate(pics):
    out.append("DefConst('kNcDigit%d, {\n    bounds: {left: 0, top: 0, right: %d, bottom: %d},\n    colorData: {bitdepth: 4, cbits: MakeBinaryFromHex(\n%s, 'cbits)}});\n" % (i, len(l[0]), H, hexs(pack(l))))
open(ROOT + '/savers/NightClock-art.ns', 'w').write('\n'.join(out))
if len(sys.argv) > 1:
    im = Image.new('L', (W * 11, H), 0)
    for i, l in enumerate(pics):
        for y, r in enumerate(l):
            for x, v in enumerate(r): im.putpixel((i * W + x, y), 255 - v * 17)
    im.resize((W * 33, H * 3), 0).save(sys.argv[1])
