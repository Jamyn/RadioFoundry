# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Finds the fields of a window in its picture: combo boxes by their arrow, text boxes by their sunken white area, check boxes by their small square."""
import struct, sys, zlib
class Picture:
    def __init__(s, w, h, rgb): s.w, s.h, s.rgb = w, h, rgb
    def at(s, x, y): i = (y * s.w + x) * 3; return s.rgb[i:i + 3]
    def crop(s, x, y, w, h): return Picture(w, h, b''.join(s.rgb[((y + j) * s.w + x) * 3:((y + j) * s.w + x + w) * 3] for j in range(h)))
    def __eq__(s, o): return (s.w, s.h, s.rgb) == (o.w, o.h, o.rgb)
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
def combos(p):
    """(x, y, on) of the arrow of every combo box"""
    out = []
    for y in range(4, p.h - 8):
        row = p.rgb[y * p.w * 3:(y + 1) * p.w * 3]; x = -1
        while True:
            i = row.find(BLACK * 7, (x + 1) * 3 if x >= 0 else 0)
            if i < 0: break
            x = (i + 2) // 3
            if i % 3: continue
            if all(p.at(x + k + j, y + k) == BLACK for k in range(4) for j in range(7 - 2 * k)) and p.at(x, y + 1) != BLACK and p.at(x + 6, y + 1) != BLACK and p.at(x + 3, y + 4) != BLACK and x + 7 < p.w and p.at(x + 7, y) != BLACK and p.at(x - 1, y) != BLACK: out.append((x + 3, y + 1))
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
    c = combos(p); out = [('combo', x, y, 0, 0) for x, y in c]
    for x, y, w, h in boxes(p):
        if 8 <= w <= 13 and 8 <= h <= 13: out.append(('check', x + w // 2, y + h // 2, w, h))
        elif w >= 20 and 12 <= h and not any(x <= a + 12 and a - 14 <= x + w and y <= b <= y + h for a, b in c): out.append(('text' if h < 30 else 'area', x, y, w, h))
    return sorted(out, key=lambda f: (f[2] // 6, f[1]))
if __name__ == '__main__':
    for f in fields(read(sys.argv[1]).crop(*map(int, sys.argv[2].split(',')))): print(*f)
