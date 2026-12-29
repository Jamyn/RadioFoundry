# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Finds the fields of a window in its picture: combo boxes by their arrow, text boxes by their sunken white area, check boxes by their small square."""
import struct, sys, zlib
class Picture:
    def __init__(s, w, h, rgb): s.w, s.h, s.rgb = w, h, rgb
    def at(s, x, y): i = (y * s.w + x) * 3; return s.rgb[i:i + 3]
    def crop(s, x, y, w, h): return Picture(w, h, b''.join(s.rgb[((y + j) * s.w + x) * 3:((y + j) * s.w + x + w) * 3] for j in range(h)))
    def __eq__(s, o): return isinstance(o, Picture) and (s.w, s.h, s.rgb) == (o.w, o.h, o.rgb)
def read(path):
    d = open(path, 'rb').read(); i = 8; z = b''
    while i < len(d):
        n = struct.unpack('>I', d[i:i + 4])[0]; k = d[i + 4:i + 8]
        if k == b'IHDR': w, h = struct.unpack('>II', d[i + 8:i + 16])
        if k == b'IDAT': z += d[i + 8:i + 8 + n]
        i += n + 12
    r = zlib.decompress(z); q = w * 3 + 1
    if any(r[y * q] for y in range(h)): raise ValueError('only pictures made by these scripts')
    return Picture(w, h, b''.join(r[y * q + 1:(y + 1) * q] for y in range(h)))
WHITE = b'\xff\xff\xff'; BLACK = b'\0\0\0'
def dark(p): return p[0] == p[1] == p[2] and 0x60 <= p[0] <= 0xa0
def combos(p, ink=BLACK):
    """(x, y) of the arrow of every combo box drawn in this ink"""
    out = []
    for y in range(4, p.h - 8):
        row = p.rgb[y * p.w * 3:(y + 1) * p.w * 3]; i = -1
        while True:
            i = row.find(ink * 7, i + 1)
            if i < 0: break
            if i % 3: continue
            x = i // 3
            if x < 2 or x + 8 > p.w: continue
            if all(p.at(x + k + j, y + k) == ink for k in range(4) for j in range(7 - 2 * k)) and all(p.at(*q) != ink for q in ((x, y + 1), (x + 6, y + 1), (x + 3, y + 4), (x + 7, y), (x - 1, y))): out.append((x + 3, y + 1))
    return out
def boxes(p):
    """(x, y, w, h) of every sunken white area"""
    out = []; used = set()
    for y in range(2, p.h - 8):
        x = 1
        while x < p.w - 8:
            if p.at(x, y) == WHITE and p.at(x - 1, y) != WHITE and p.at(x, y - 1) != WHITE and p.at(x + 6, y) == WHITE and p.at(x + 6, y - 1) != WHITE:
                w = 1
                while x + w < p.w and p.at(x + w, y) == WHITE: w += 1
                h = 1
                while y + h < p.h and p.at(x, y + h) == WHITE: h += 1
                if h >= 8 and w >= 7 and all(p.at(x + w - 1, y + j) == WHITE for j in range(h)): out.append((x, y, w, h))
                x += w
            else: x += 1
    return out
def fields(p):
    """(kind, x, y, w, h, arrow) of every field, from top to bottom. Kinds: combo, off (a combo box that can't be used now), check, text, area"""
    out = []; arrows = [(a, 'combo') for a in combos(p)] + [(a, 'off') for g in (0xa0, 0x80, 0x6d) for a in combos(p, bytes((g,) * 3))]
    for x, y, w, h in boxes(p):
        a = next(((q, k) for q, k in arrows if y <= q[1] <= y + h and -2 <= q[0] - (x + w) <= 16), None)
        if a: out.append((a[1], x, y, w, h, a[0]))
        elif 8 <= w <= 13 and 8 <= h <= 13: out.append(('check', x, y, w, h, None))
        elif w >= 20 and h >= 12: out.append(('text' if h < 30 else 'area', x, y, w, h, None))
    left = [a for a, k in arrows if k == 'combo' and not any(f[5] == a for f in out)]
    return sorted(out + [('combo', a[0] - 60, a[1] - 9, 49, 19, a) for a in left], key=lambda f: ((f[2] + f[4] // 2) // 8, f[1]))
def alike(a, b):
    """the same picture, but for the text cursor, a thin upright line"""
    if a == b: return True
    if (a.w, a.h) != (b.w, b.h): return False
    cols = {}
    for y in range(a.h):
        i = y * a.w * 3; p, q = a.rgb[i:i + a.w * 3], b.rgb[i:i + a.w * 3]
        if p != q:
            for x in range(a.w):
                if p[x * 3:x * 3 + 3] != q[x * 3:x * 3 + 3]: cols[x] = cols.get(x, 0) + 1
    return len(cols) <= 2 and all(n >= min(10, a.h) for n in cols.values())
def lit(p):
    """whether the value is highlighted. A highlighted and a plain value are smoothed differently, so compare only like with like"""
    return p.rgb.count(b'\x00\x78\xd4') > 12
INKS = ((0, 58, 102, 144, 182, 219, 255), (160, 177, 193, 209, 225, 240, 255), (0, 54, 96, 135, 171, 206, 240))      # the seven steps from ink to paper: in a box, in a box that is greyed out, and on a button
def word(p):
    """the text of a box as a small picture without its margins, the same for all three kinds of ink, so that the same text gives the same. An empty box gives (0, 0, b''). None if it is highlighted or drawn otherwise"""
    if len(set(p.rgb)) == 1: return 0, 0, b''
    ink = next((k for k in INKS if set(p.rgb) <= set(k)), None)
    if ink is None: return None
    step = bytes(ink.index(v) if v in ink else 0 for v in range(256)); d = p.rgb.translate(step); w = p.w * 3; rows = [d[y * w:(y + 1) * w] for y in range(p.h)]; full = [r for r in range(p.h) if rows[r].strip(b'\x06')]
    if not full: return 0, 0, b''
    rows = rows[full[0]:full[-1] + 1]; xs = [x for x in range(p.w) if any(r[x * 3:x * 3 + 3] != b'\x06\x06\x06' for r in rows)]
    return xs[-1] - xs[0] + 1, len(rows), b''.join(r[xs[0] * 3:xs[-1] * 3 + 3] for r in rows)
def clipped(q):
    """the same text as a button draws it: without the first column, which is only a faint edge"""
    w, h, d = q; return w - 1, h, b''.join(d[r * w * 3 + 3:(r + 1) * w * 3] for r in range(h))
def grey(p):
    """whether the darkest thing in it is grey, as the text of what can't be used is"""
    return 100 <= min(max(p.at(i, j)) for i in range(p.w) for j in range(p.h)) <= 180
if __name__ == '__main__':
    for f in fields(read(sys.argv[1]).crop(*map(int, sys.argv[2].split(',')))): print(*f)
