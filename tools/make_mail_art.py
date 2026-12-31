"""Draws the pictures for the Moonlight Mail saver: savers/MoonlightMail-art.ns

    python3 tools/make_mail_art.py [preview.png]

All drawn here, from circles, polygons and lines.  0 is white and 15 black.
"""
import math, os, random, sys
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = 6                                                   # drawn this much larger, then reduced

class Pic:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.im = Image.new('F', (w * K, h * K), 15); s.a = Image.new('F', (w * K, h * K), 0)
    def _do(s, fn, v):
        fn(ImageDraw.Draw(s.im), v); fn(ImageDraw.Draw(s.a), 1)
    def oval(s, x, y, rx, ry, v): s._do(lambda d, f: d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=f), v)
    def poly(s, p, v): s._do(lambda d, f: d.polygon([(a * K, b * K) for a, b in p], fill=f), v)
    def line(s, p, t, v): s._do(lambda d, f: d.line([(a * K, b * K) for a, b in p], fill=f, width=int(t * K), joint='curve'), v)
    def done(s):
        im = s.im.resize((s.w, s.h), Image.BOX); a = s.a.resize((s.w, s.h), Image.BOX)
        mask = [[a.getpixel((x, y)) > .45 for x in range(s.w)] for y in range(s.h)]
        return [[max(0, min(15, round(im.getpixel((x, y))))) if mask[y][x] else 0 for x in range(s.w)] for y in range(s.h)], mask

def owl(wing):
    """A round barn owl flying right with a mail satchel.  wing: 0 up, 1 level, 2 down"""
    p = Pic(64, 52)
    tip = [(18, 3), (6, 21), (13, 43)][wing]
    far = [(38, 5), (44, 17), (40, 38)][wing]
    p.poly([(32, 20), far, (42, 24)], 8)                                          # far wing
    p.poly([(16, 27), (3, 25), (5, 30), (2, 33), (16, 33)], 6)                     # tail
    p.oval(29, 28, 17, 9.5, 3); p.oval(31, 31, 13, 6, 1)                           # body and pale belly
    for x, y in ((24, 31), (29, 33), (34, 32), (28, 29)): p.oval(x, y, 1, 1, 7)
    p.line([(26, 36), (22, 40)], 1.4, 5); p.line([(30, 37), (26, 41)], 1.4, 5)     # feet
    p.line([(36, 21), (28, 38)], 1.6, 11)                                         # strap and satchel
    p.poly([(29, 36), (43, 36), (42, 47), (30, 47)], 7); p.poly([(29, 36), (43, 36), (36, 42)], 4); p.oval(36, 41.5, 1.3, 1.3, 12)
    p.oval(46, 21, 10.5, 10, 4); p.oval(48, 21, 8.2, 8.4, 0)                       # head and face
    p.oval(46, 20, 2.4, 2.6, 14); p.oval(53, 20, 2, 2.4, 14); p.oval(46.8, 19.2, .8, .8, 0); p.oval(53.6, 19.2, .7, .7, 0)
    p.poly([(49, 22), (52, 22), (51, 26.5)], 8)
    root = [(22, 24), (36, 24)]                                                    # near wing, feathered
    x, y = tip
    p.poly([root[0], (x, y), (x + 7, y + (5 if wing == 0 else -3 if wing == 2 else 7)), root[1]], 5)
    p.poly([root[1], (x + 7, y + (5 if wing == 0 else -3 if wing == 2 else 7)), (x + 13, y + (11 if wing == 0 else -9 if wing == 2 else 8)), (34, 27)], 7)
    return p.done()

def letter(lean):
    """An envelope under a striped parachute, leaning left (-1) or right (1)"""
    p = Pic(24, 36); s = lean * 2.5; cx = 12 + s
    p.oval(cx, 9, 9, 8, 2)
    p.poly([(cx - 3, 1.5), (cx + 3, 1.5), (cx + 4, 10), (cx - 4, 10)], 8)
    inv = Pic(24, 36); inv.poly([(0, 10), (24, 10), (24, 36), (0, 36)], 0)           # cut the canopy flat
    p.im.paste(15, (0, 10 * K, 24 * K, 36 * K)); p.a.paste(0, (0, 10 * K, 24 * K, 36 * K))
    ex = 12 - s * .6
    for a, b in ((cx - 8.5, ex - 6), (cx - 3, ex - 2), (cx + 3, ex + 2), (cx + 8.5, ex + 6)): p.line([(a, 10), (b, 23)], .7, 5)
    q = [(ex - 8, 23 - lean), (ex + 8, 23 + lean), (ex + 8 - lean * .5, 33 + lean), (ex - 8 - lean * .5, 33 - lean)]
    p.poly(q, 0); p.line(q + [q[0]], .8, 7); p.line([q[0], (ex, 28.5), q[1]], .9, 7)
    p.oval(ex, 28.7, 1.7, 1.7, 10)
    return p.done()

def moon():
    p = Pic(56, 56); p.oval(28, 28, 26, 26, 1)
    for x, y, r, v in ((20, 18, 6, 3), (36, 26, 8, 2.6), (22, 38, 5, 3.4), (38, 42, 4, 3), (12, 28, 3, 3), (32, 11, 3, 2.6)): p.oval(x, y, r, r, v)
    g = p.im.resize((56, 56), Image.BOX)
    return [[round(g.getpixel((x, y))) for x in range(56)] for y in range(56)]

TW, TH = 480, 112
def town():
    """A row of houses.  Gives the picture, the height of the roof for every
    eight dots, and the places of the windows, all of them dark"""
    r = random.Random(1997); p = Pic(TW, TH); wins = []; x = -6; k = 0
    p.poly([(0, 104), (TW, 104), (TW, TH), (0, TH)], 12)
    while x < TW:
        w = r.choice([34, 40, 46, 54]); h = r.choice([38, 46, 56, 66]); top = 104 - h; v = [10, 12, 11, 9][k % 4]; kind = r.choice('gfgt')
        p.poly([(x, top), (x + w, top), (x + w, 104), (x, 104)], v)
        if kind == 'g': p.poly([(x - 2, top), (x + w / 2, top - 16), (x + w + 2, top)], v - 3)
        elif kind == 'f': p.poly([(x - 1, top - 4), (x + w + 1, top - 4), (x + w + 1, top + 1), (x - 1, top + 1)], v - 3)
        else: p.poly([(x - 2, top), (x + 7, top - 12), (x + w - 7, top - 12), (x + w + 2, top)], v - 2)
        if kind != 'f' and r.random() < .6: p.poly([(x + w - 13, top - 16), (x + w - 8, top - 16), (x + w - 8, top - 2), (x + w - 13, top - 2)], v - 1)
        n = max(2, w // 15); gap = (w - n * 6) / (n + 1)
        for row in range(int((h - 20) // 15) + 1):
            for c in range(n):
                wx, wy = round(x + gap + c * (6 + gap)), top + 7 + row * 15
                if 1 <= wx <= TW - 8 and wy < 86:
                    wins.append((wx, wy)); p.poly([(wx, wy), (wx + 6, wy), (wx + 6, wy + 8), (wx, wy + 8)], 14)
        d = x + w / 2; p.poly([(d - 4, 91), (d + 4, 91), (d + 4, 104), (d - 4, 104)], 14)
        x += w + r.choice([0, 0, 3, 8]); k += 1
    a = p.a.resize((TW, TH), Image.BOX); g = p.im.resize((TW, TH), Image.BOX)
    px = [[round(g.getpixel((i, j))) for i in range(TW)] for j in range(TH)]
    roof = [min(next(j for j in range(TH) if a.getpixel((i, j)) > .5) for i in range(c * 8, c * 8 + 8)) for c in range(TW // 8)]
    return px, roof, wins

def lit():
    return [[(9 if x in (3,) or y == 4 else 1) if x < 6 else 0 for x in range(8)] for y in range(8)]

def head(row, h, w): return row.to_bytes(6, 'big') + bytes(2) + b''.join(v.to_bytes(2, 'big') for v in (0, 0, h, w))
def hexs(b): h = b.hex().upper(); return '\n'.join('        "%s"' % h[i:i + 96] for i in range(0, len(h), 96))
def gray(l, wide):
    w = len(l[0]); assert w % 8 == 0
    return head(w // 2, len(l), wide) + b''.join(bytes(r[x] << 4 | r[x + 1] for x in range(0, w, 2)) for r in l)
def mono(m):
    w = len(m[0]); W = (w + 31) // 32 * 32
    return head(W // 8, len(m), w) + b''.join(sum(1 << (W - 1 - x) for x in range(w) if r[x]).to_bytes(W // 8, 'big') for r in m)
def flip(l): return [r[::-1] for r in l]
out = ['// Pictures for Moonlight Mail, made by tools/make_mail_art.py\n']
def put(name, l, mask=None, wide=0):                     # rows are stored in whole 32 bits; wide is what shows
    wide = wide or len(l[0]); b = 'bounds: {left: 0, top: 0, right: %d, bottom: %d}' % (wide, len(l))
    out.append("DefConst('%s, {\n    %s,\n    colorData: {bitdepth: 4, cbits: MakeBinaryFromHex(\n%s, 'cbits)}});\n" % (name, b, hexs(gray(l, wide))))
    if mask: out.append("DefConst('%sMask, {\n    %s,\n    bits: MakeBinaryFromHex(\n%s, 'bits)});\n" % (name, b, hexs(mono(mask))))
owls = [owl(i) for i in range(3)]; letters = [letter(-1), letter(0), letter(1)]
for i, (l, m) in enumerate(owls): put('kMmOwlR%d' % i, l, m); put('kMmOwlL%d' % i, flip(l), flip(m))
for i, (l, m) in enumerate(letters): put('kMmLetter%d' % i, l, m)
put('kMmMoon', moon()); T, roof, wins = town(); put('kMmTown', T); put('kMmLit', lit(), wide=6)
out.append("// for every 8 dots of the town, how far down its roof is\nDefConst('kMmRoof, '[%s]);\n" % ', '.join(map(str, roof)))
out.append("// where the windows are: left, top, left, top...\nDefConst('kMmWindows, '[%s]);\n" % ',\n    '.join(', '.join('%d, %d' % q for q in wins[i:i + 8]) for i in range(0, len(wins), 8)))
open(ROOT + '/savers/MoonlightMail-art.ns', 'w').write('\n'.join(out))
if len(sys.argv) > 1:
    im = Image.new('L', (480, 260), 0)
    def show(l, m, x, y):
        for j, r in enumerate(l):
            for i, v in enumerate(r):
                if m is None or m[j][i]: im.putpixel((x + i, y + j), 255 - v * 17)
    show(T, None, 0, 148); show(moon(), None, 400, 10)
    for i, (l, m) in enumerate(owls): show(l, m, 10 + i * 70, 10)
    for i, (l, m) in enumerate(letters): show(l, m, 230 + i * 40, 20)
    im.resize((1440, 780), Image.NEAREST).save(sys.argv[1])
