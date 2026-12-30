#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Read the values of a form from pictures of the AnyTone AT-D578UV CPS.

    anytone-rdt-d578uv-read.py FORM PICTURES OUT

FORM is the form without values, PICTURES the folder with the pictures, OUT the filled form.
Beside OUT a file OUT.notes.tsv is written: one line for every value that is (unreadable), and why.

No letter is ever chosen because it is near: a text is accepted only if the letters, drawn again
at their places, give every single pixel of the box, and if only one text does so.
How it works is written in anytone-rdt-d578uv-read.md.
"""
import hashlib
import json
import os
import struct
import sys
import zlib

DATA = 'anytone-rdt-d578uv-read-letters.json'
MARKS = ('[x]', '[ ]', '(empty)', '(greyed)', '(not shown)', '(unreadable)')


class Unsure(Exception):
    """The program doesn't know; the value is (unreadable) and this is the note."""


class Elsewhere(Exception):
    """The place isn't in the picture: (not shown)."""


# ------------------------------------------------------------------ pictures

def load_png(data):
    """(width, height, rows of RGB bytes)"""
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise Unsure('not a PNG file')
    p, idat, head = 8, [], None
    while p + 8 <= len(data):
        n, = struct.unpack('>I', data[p:p + 4])
        kind, body = data[p + 4:p + 8], data[p + 8:p + 8 + n]
        p += 12 + n
        if kind == b'IHDR':
            head = struct.unpack('>IIBBBBB', body)
        elif kind == b'IDAT':
            idat.append(body)
        elif kind == b'IEND':
            break
    if not head:
        raise Unsure('PNG without a header')
    w, h, depth, colour, _, _, interlace = head
    if depth != 8 or colour not in (2, 6) or interlace:
        raise Unsure('kind of PNG not known (depth %d, colour %d, interlace %d)' % (depth, colour, interlace))
    bpp = 3 if colour == 2 else 4
    stride = w * bpp
    raw = zlib.decompress(b''.join(idat))
    if len(raw) < h * (stride + 1):
        raise Unsure('PNG is cut off')
    rows, prev = [], bytearray(stride)
    for y in range(h):
        at = y * (stride + 1)
        f, r = raw[at], bytearray(raw[at + 1:at + 1 + stride])
        if f == 1:
            for i in range(bpp, stride):
                r[i] = (r[i] + r[i - bpp]) & 255
        elif f == 2:
            for i in range(stride):
                r[i] = (r[i] + prev[i]) & 255
        elif f == 3:
            for i in range(stride):
                r[i] = (r[i] + (((r[i - bpp] if i >= bpp else 0) + prev[i]) >> 1)) & 255
        elif f == 4:
            for i in range(stride):
                a = r[i - bpp] if i >= bpp else 0
                b, c = prev[i], (prev[i - bpp] if i >= bpp else 0)
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                r[i] = (r[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        elif f:
            raise Unsure('PNG filter not known')
        rows.append(r)
        prev = r
    if bpp == 4:
        for y, r in enumerate(rows):
            if r[3::4].strip(b'\xff'):
                raise Unsure('PNG is partly transparent')
            q = bytearray(w * 3)
            q[0::3], q[1::3], q[2::3] = r[0::4], r[1::4], r[2::4]
            rows[y] = q
    return w, h, rows


class Picture:
    def __init__(s, data):
        s.w, s.h, s.rows = load_png(data)
        s.known = {}

    def once(s, key, work):
        """does the work once for a picture and remembers how it ended"""
        if key not in s.known:
            try:
                s.known[key] = work()
            except (Unsure, Elsewhere) as e:
                s.known[key] = e
        r = s.known[key]
        if isinstance(r, Exception):
            raise r
        return r

    def px(s, x, y):
        return bytes(s.rows[y][3 * x:3 * x + 3])

    def cut(s, x0, y0, x1, y1):
        return b''.join(bytes(s.rows[y][3 * x0:3 * x1]) for y in range(y0, y1))

    def digest(s, rect):
        return hashlib.sha256(s.cut(*rect)).hexdigest()[:16]

    def same(s, q):
        """is this piece of the picture as it is known, or is it so without the dotted frame of the focus?"""
        if s.digest(q['rect']) in q['is']:
            return True
        x0, y0, x1, y1 = q['rect']
        return any(hashlib.sha256(b''.join(bytes(w[y][3 * x0:3 * x1]) for y in range(y0, y1))).hexdigest()[:16] in q['is']
                   for w in s.unfocused(x0, y0, x1, y1))

    def unfocused(s, x0, y0, x1, y1):
        """The caption of a tab, a button or a tick that has the focus has a dotted frame: black at every pixel where
        x + y is even, on the plain ground between. Yields the rows without it, for every such frame whose lower side
        is in this piece. The two upright sides have to be there as well; the upper one can be hidden by the tab."""
        def dotted(x, y):
            return 0 <= x < s.w and 0 <= y < s.h and s.px(x, y) == (FACE if (x + y) % 2 else BLACK)

        def height(x, y):
            n = 0
            while n < 30 and dotted(x, y - n):
                n += 1
            return n
        for y in range(max(0, y0), min(s.h, y1 + 4)):
            row = bytes(s.rows[y][3 * x0:3 * x1])
            if (BLACK + FACE) * 6 not in row:
                continue
            x = x0
            while x < x1:
                a = x
                while x < x1 and dotted(x, y):
                    x += 1
                if x - a < 12:
                    x = max(x, a + 1)
                    continue
                left = [(q, height(q, y)) for q in (a, a + 1) if height(q, y) >= 8]
                right = [(q, height(q, y)) for q in (x - 1, x - 2) if height(q, y) >= 8]
                for (l, m), (r, n) in ((l, r) for l in left for r in right):
                    if abs(m - n) > 1:
                        continue
                    new = {}
                    sides = [(q, y) for q in range(l, r + 1)] + [(l, y - i) for i in range(m)] + [(r, y - i) for i in range(n)]
                    for top in {y - m + 1, y - n + 1}:
                        if all(dotted(q, top) for q in range(l, r + 1)):
                            sides += [(q, top) for q in range(l, r + 1)]
                    for q, j in sides:
                        new.setdefault(j, bytearray(s.rows[j]))[3 * q:3 * q + 3] = FACE
                    yield {j: new.get(j, s.rows[j]) for j in range(y0, y1)}

    def plain(s, x0, y0, x1, y1, colour):
        return s.cut(x0, y0, x1, y1) == colour * ((x1 - x0) * (y1 - y0))


# ------------------------------------------------------------------ letters
# A column of a text line is one number: 4 bits for every subpixel (red, green, blue of each row), with
# the darkness 0 to 6. Row BASE is the row in which a digit ends below.

NR = 22
BASE = 15
ONES = int('1' * (NR * 3), 16)
EIGHTS = ONES * 8
SEVENS = ONES * 7


def le(a, b):
    """every subpixel of a is at most as dark as that of b"""
    return ((b | EIGHTS) - a) & EIGHTS == EIGHTS


def both(a, b):
    """two letters over each other: (the darker one, the sum up to 6) of every subpixel"""
    if not a or not b or not ((a + SEVENS) >> 3) & ((b + SEVENS) >> 3) & ONES:
        return a | b, a | b
    g = ((((a | EIGHTS) - b) & EIGHTS) >> 3) * 15
    t = a + b
    m = ((t + ONES) >> 3) & ONES
    return (a & g) | (b & ~g), (t & ~(m * 15)) | m * 6


class Font:
    def __init__(s, letters, space, top=0, bottom=NR):
        """only the rows top to bottom - 1 are seen"""
        s.space, s.items = space, []
        mask = 0
        for j in range(max(0, top), min(NR, bottom)):
            mask |= 0xfff << (12 * j)
        for ch in sorted(letters):
            q = letters[ch]
            rows = [r.split() for r in q['rows']]
            cols = []
            for x in range(len(rows[0])):
                n = 0
                for j, r in enumerate(rows):
                    for i, v in enumerate(r[x]):
                        if v != '.':
                            n |= int(v) << (4 * (3 * (BASE + q['top'] + j) + i))
                cols.append(n & mask)
            if any(cols):
                s.items.append((ch, q['adv'], q['left'], cols))
        s.lmin = min([0] + [q[2] for q in s.items])


LIMIT = 40000


def decode(font, seen, m, n, cut):
    """All texts that, drawn again, give exactly the columns seen[m:n].

    returns a list of (text, more at the left, more at the right, start, end); start and end are the places
    of the pen, None where the text goes on. cut: the first letter may begin outside, at the left."""
    first = next((x for x in range(m, n) if seen[x]), None)
    if first is None:
        return []
    last = max(x for x in range(m, n) if seen[x])
    lm = font.lmin
    for loose in (False, True):
        out, done, count = [], set(), [0]

        def fits(s, a, b):
            for x in range(max(m, a), min(n, b)):
                lo, hi = s.get(x, (0, 0))
                if not (le(lo, seen[x]) and le(seen[x], hi)):
                    return False
            return True

        def finish(pen, s, text):
            """text: list of (letter, pen, width, visible, whole)"""
            t = list(text)
            left = right = False
            start, end = t[0][1], pen
            if not t[0][4] and t[0][1] < m:
                left, start = True, None
                t.pop(0)
            if t and not t[-1][4]:
                right, end = True, None
                t.pop()
            elif not t and pen > n:
                right, end = True, None
            q = (''.join(c[0] for c in t).strip(' '), left, right, start, end)
            if q not in out:
                out.append(q)

        def walk(pen, s, text, drop):
            count[0] += 1
            if count[0] > LIMIT:
                raise Unsure('too many ways to read it')
            if len(out) > 8:
                return
            s = {x: v for x, v in s.items() if x >= pen + lm}
            key = (pen, tuple(sorted(s.items())), tuple(c[0] for c in text), drop)
            if key in done:
                return
            done.add(key)
            if text and text[-1][0] != ' ':
                # nothing more to explain? the last letter may lack what it reaches out to the right
                if fits(s, pen + lm, pen) and all(
                        fits(s, x, x + 1) or (x > last and not seen[x]) for x in range(max(m, pen), n)):
                    finish(pen, s, text)
                    return
            if pen >= n or pen + lm > last:
                return
            for ch, adv, left, cols in font.items:
                s2 = dict(s)
                shown, whole, ok = False, True, True
                for i, c in enumerate(cols):
                    x = pen + left + i
                    if not c or (drop and x < pen):
                        continue
                    if x < m or x >= n:
                        if pen <= x < pen + adv:
                            whole = False
                        continue
                    shown = True
                    lo, hi = s2.get(x, (0, 0))
                    a, b = both(lo, c)[0], both(hi, c)[1]
                    if not loose and hi:
                        a = b
                    if not le(a, seen[x]) and not (x >= pen + adv and x > last):
                        ok = False
                        break
                    s2[x] = (a, b)
                if ok and shown and fits(s2, pen + lm, pen + adv + lm):
                    walk(pen + adv, s2, text + ((ch, pen, adv, shown, whole),), False)
            if text and fits(s, pen + lm, pen + font.space + lm):
                walk(pen + font.space, s, text + ((' ', pen, font.space, False, True),), False)

        if cut:
            for p in range(m - 14, m):
                walk(p, {}, (), False)
        else:
            for p in sorted({first - q[2] for q in font.items}):
                walk(p, {}, (), False)
            walk(first, {}, (), True)       # the first letter without what it reaches out to the left
        if out:
            return out
    return []


# side by side these may be one sign that isn't among the letters: a double quote, a dash as wide as three, three points in one
TWINS = ("''", '...', '---')


class Letters:
    def __init__(s, data):
        s.data, s.space, s.fonts, s.known = data['letters'], data['space'], {}, {}
        s.tables = {}
        for name, q in data['colours'].items():
            t = []
            for v in q:
                b = bytearray(b'\xff' * 256)
                for i, c in enumerate(v):
                    b[c] = i
                t.append(bytes(b))
            s.tables[name] = t

    def font(s, top, bottom):
        if (top, bottom) not in s.fonts:
            s.fonts[top, bottom] = Font(s.data, s.space, top, bottom)
        return s.fonts[top, bottom]

    def levels(s, rows, scheme):
        """rows: list of RGB bytes -> list of (red, green, blue) darkness, or None"""
        t, out = s.tables[scheme], []
        for r in rows:
            q = [bytes(r[i::3]).translate(t[i]) for i in range(3)]
            if any(b'\xff' in c for c in q):
                return None
            out.append(q)
        return out

    def line(s, rows, base, clip, schemes, align=None, cell=False):
        """One line of text. rows: RGB of the rows of the box; base: row in which digits end;
        clip: (left, top, right, bottom) of what is seen of a text, within rows; everything else has to be plain,
        or, in a cell of a table, may be the edge of the cell.
        align: what is known about where a whole text stands. Returns the text, '' if there is none."""
        key = (b''.join(rows), len(rows), base, clip, tuple(schemes), json.dumps(align, sort_keys=True), cell)
        if key not in s.known:          # the same line has been read before
            try:
                s.known[key] = s.pixels(rows, base, clip, schemes, align or {}, cell)
            except Unsure as e:
                s.known[key] = e
        r = s.known[key]
        if isinstance(r, Unsure):
            raise r
        return r

    def pixels(s, rows, base, clip, schemes, align, cell):
        w = len(rows[0]) // 3
        if cell:
            rows = unchosen(rows, w, len(rows))
            rows = plain_edge(rows, w, len(rows), clip)
        rows = uncaret([bytearray(r) for r in rows], clip)
        lv = None
        for scheme in schemes:
            lv = s.levels(rows, scheme)
            if lv:
                break
        if not lv:
            raise Unsure('colours not known')
        if scheme == 'marked':
            lv = unmark(lv, w)
        x0, y0, x1, y1 = clip
        seen = [0] * w
        for j, q in enumerate(lv):
            row = j + BASE - base
            for i in range(3):
                c = q[i]
                if not c.strip(b'\0'):
                    continue
                if not y0 <= j < y1 or not 0 <= row < NR:
                    raise Unsure('something stands above or below the text')
                k = 4 * (3 * row + i)
                for x, v in enumerate(c):
                    if v:
                        seen[x] |= v << k
        if any(seen[:x0]) or any(seen[x1:]):
            raise Unsure('something stands beside the text')
        if not any(seen):
            return ''
        if y1 - base < 3:
            align = dict(align, low=1)
        return s.text(s.font(BASE - base + y0, BASE - base + y1), seen, x0, x1, align)

    def text(s, font, seen, m, n, align):
        got = decode(font, seen, m, n, False)
        if not got and any(seen[m:m + 2]):
            got = decode(font, seen, m, n, True)
        if not got:
            raise Unsure('a letter that is not known')
        if len({q[:3] for q in got}) > 1:
            raise Unsure('can be read in more than one way: ' + ' '.join(sorted({repr(q[0]) for q in got})[:4]))
        text, left, right, start, end = got[0]
        # with less room than this, a letter could follow that isn't seen, even after two spaces; a time has no spaces
        number = align.get('number') and text.replace('.', '').isdigit()
        gap = (1 if number else 2) * s.space + 1
        for t in TWINS:
            if t in text:
                raise Unsure('%s can be one sign or several' % t)
        if align.get('low'):        # an underline would be below what is seen: it would look like room
            if '  ' in text:
                raise Unsure('something below the edge may stand between the letters')
            if align.get('centre') and not (left or right) and not align['centre'][0] <= start + end <= align['centre'][1]:
                raise Unsure('not in the middle; something below the edge may stand beside the letters')
        if align.get('free'):
            return text if not (left or right) else ''
        if not left and start is not None and start - m < gap and start != align.get('start'):
            if not (align.get('centre') and s.whole(align, got, m, n)):
                raise Unsure('begins at the left edge; it can not be seen whether it goes on there: ' + repr(text))
        if not right and n - end < gap and not align.get('wraps'):
            if not (align.get('centre') and s.whole(align, got, m, n)):
                raise Unsure('ends at the right edge; it can not be seen whether it goes on there: ' + repr(text))
        if not text:
            raise Unsure('no whole letter to be seen')
        if (left or right) and align.get('wraps'):
            raise Unsure('a line is cut')
        return ('(cut)' if left else '') + text + ('(cut)' if right else '')

    def whole(s, align, got, m, n):
        """a text in the middle of its box that leaves room on both sides, or whose room is only what is left over"""
        lo, hi = align['centre']
        return all(q[3] is not None and q[4] is not None and lo <= q[3] + q[4] <= hi and
                   (q[3] - m) + (n - q[4]) >= align['room'] for q in got)


def uncaret(rows, clip):
    """The caret turns the colours round: upright one pixel wide over the whole height, or lying in the top row."""
    x0, y0, x1, y1 = clip
    black = b'\0\0\0'
    r = rows[y0 + 2]
    for x in range(x0, x1):
        a = 3 * x
        if r[a] or r[a + 1] or r[a + 2]:
            continue
        run = [y for y in range(len(rows)) if rows[y][a:a + 3] == black]
        if len(run) > (y1 - y0) // 2 and run[0] <= y0 + 2 and run[-1] >= y1 - 4:
            for y in range(run[0], run[-1] + 1):
                for i in range(a, a + 3):
                    rows[y][i] = 255 - rows[y][i]
            break
    top, turned = rows[y0], (black, b'\xff\x87\x2b')
    x = x0 if black in top else x1
    while x < x1:
        e = x
        while e < x1 and bytes(top[3 * e:3 * e + 3]) in turned:
            e += 1
        if e - x >= 5:
            for i in range(3 * x, 3 * e):
                top[i] = 255 - top[i]
            break
        x = e + 1
    return rows


def unmark(lv, w):
    """White letters on a blue ground: outside of the blue rectangle white is the ground."""
    blue = [[x for x in range(w) if not (q[0][x] or q[1][x] or q[2][x])] for q in lv]
    ys = [j for j, b in enumerate(blue) if b]
    if not ys:
        raise Unsure('marked text without a blue ground')
    y0, y1 = ys[0], ys[-1]              # no letter reaches up into the first row, but tails can reach the last one
    x0, x1 = blue[y0][0], blue[y0][-1]
    if len(blue[y0]) != x1 - x0 + 1 or any(b and (b[0] < x0 or b[-1] > x1) for b in blue):
        raise Unsure('the blue ground is no rectangle')
    out = []
    for j, q in enumerate(lv):
        r = []
        for c in q:
            inside = y0 <= j <= y1
            for part in (c[:x0], c[x1 + 1:], b'' if inside else c[x0:x1 + 1]):
                if part.strip(b'\6'):
                    raise Unsure('something stands beside the blue ground')
            r.append(bytes(x0) + c[x0:x1 + 1] + bytes(w - 1 - x1) if inside else bytes(w))
        out.append(r)
    return out


# ------------------------------------------------------------------ windows

GREY, DARK, LIGHT, FACE, WHITE, BLACK = (bytes([v] * 3) for v in (160, 105, 227, 240, 255, 0))
BOX = ('black', 'grey', 'marked')
BLUE, DOT = b'\x00\x78\xd4', b'\xff\x87\x2b'


class Reader:
    def __init__(s, data):
        s.data = data
        s.letters = Letters(data)
        s.windows = data['windows']

    def window(s, pic, wanted):
        """checks that the picture shows the wanted window"""
        return pic.once(('window', wanted), lambda: s.look(pic, wanted))

    def look(s, pic, wanted):
        w = s.windows.get(wanted)
        if not w:
            raise Unsure('window not known: ' + wanted)
        for v in w:
            if s.shows(pic, v):
                return v
        for name, q in s.windows.items():
            if name != wanted and any(s.shows(pic, v) for v in q):
                raise Elsewhere(name)
        raise Unsure('the picture does not show the window as it is known')

    def shows(s, pic, v):
        return [pic.w, pic.h] == v['size'] and all(pic.same(q) for q in v['marks'])

    def value(s, pic, window, field):
        v = s.window(pic, window)
        if window == 'Hot Key' or window == '2Tone decode' or window == 'Friend List':
            return s.table(pic, v, field)
        if field in v.get('letters', {}):
            return s.single(pic, v['letters'][field])
        f = v['fields'].get(field)
        if not f:
            raise Unsure('field not known')
        if field.endswith(('[ms]', '[s]')):
            f = dict(f, align=dict(f.get('align') or {}, number=1))
        return s.box(pic, f)

    def frame(s, pic, x0, y0, x1, y1):
        """the lines around a box, as one number"""
        ring = (pic.cut(x0 - 1, y0 - 1, x1 + 1, y0) + pic.cut(x0 - 1, y1, x1 + 1, y1 + 1) +
                pic.cut(x0 - 1, y0, x0, y1) + pic.cut(x1, y0, x1 + 1, y1))
        return hashlib.sha256(ring).hexdigest()[:16]

    def box(s, pic, f):
        x0, y0, x1, y1 = f['box']
        if s.frame(pic, x0, y0, x1, y1) not in f['frame']:
            if pic.plain(x0 - 1, y0 - 1, x1 + 1, y1 + 1, FACE):
                return '(not shown)'
            raise Unsure('the box is not where it is known to be')
        if f.get('label') and not pic.same(f['label']):
            raise Unsure('the label of the box is not as it is known')
        if f['kind'] == 'tick':
            r = s.data['ticks'].get(pic.digest(f['box']))
            if r is None:
                raise Unsure('tick not known')
            return r
        grey = None
        if f['kind'] == 'combo':
            k = pic.digest([x1 - 17, y0, x1, y1])
            if k not in s.data['arrows']:
                raise Unsure('the arrow at the right end is not known')
            grey = s.data['arrows'][k] == 'grey'
            x1 -= 17
        rows = [pic.rows[y][3 * x0:3 * x1] for y in range(y0, y1)]
        w, h = x1 - x0, y1 - y0
        if f['kind'] == 'lines':
            return s.lines(rows, w, h, f)
        e = f['edge']
        t = s.letters.line(rows, f['base'], (e, e, w - e, h - e), BOX, f.get('align'))
        return escape(t) if t else '(greyed)' if grey else '(empty)'

    def lines(s, rows, w, h, f):
        """a box with several lines"""
        rows = uncaret_tall(rows, w, h)
        out, step, base = [], f['step'], f['base']
        y = base - 12
        if any(bytes(r).strip(b'\xff') for r in rows[:y]):
            raise Unsure('something stands above the first line')
        while y + step <= h:
            out.append(s.letters.line(rows[y:y + step], 12, (2, 0, w - 2, step), BOX, f.get('align')))
            y += step
        if any(bytes(r).strip(b'\xff') for r in rows[y:]):
            raise Unsure('something stands below the last line')
        while out and not out[-1]:
            out.pop()
        return escape('(new line)'.join(out)) if out else '(empty)'

    def single(s, pic, f):
        """a row of small boxes with one letter each"""
        out = ''
        for x0, y0, x1, y1 in f['boxes']:
            if not (pic.plain(x0 - 1, y0 - 1, x1, y0, DARK) and pic.plain(x0 - 1, y0, x0, y1, DARK) and
                    pic.plain(x0, y1, x1, y1 + 1, LIGHT) and pic.plain(x1, y0, x1 + 1, y1, LIGHT)):
                raise Unsure('the small boxes are not where they are known to be')
            t = s.letters.line([pic.rows[y][3 * x0:3 * x1] for y in range(y0, y1)], f['base'],
                               (2, 2, x1 - x0 - 2, y1 - y0 - 2), BOX, f.get('align'))
            if len(t) > 1:
                raise Unsure('more than one letter in a small box: ' + repr(t))
            out += t or ' '
        out = out.rstrip(' ')
        return escape(out) if out else '(empty)'

    def table(s, pic, v, field):
        if not field.startswith('line '):
            raise Unsure('field not known')
        k, _, name = field[5:].partition(', ')
        t = next((t for t in v['tables'] if name in t['columns']), None)
        if not t:
            # the tab with this column isn't the one in front
            if any(name in q['columns'] for w in s.windows.values() for x in w for q in x.get('tables', [])):
                raise Elsewhere('another tab')
            raise Unsure('field not known')
        if not k.isdigit():
            raise Unsure('field not known')
        k = int(k)
        row = s.row(pic, t, k)
        x0, x1 = t['columns'][name]
        y0, h = t['top'] + (row - 1) * t['step'], t['height']
        if y0 + h > pic.h:
            raise Elsewhere('below the picture')
        rows = [pic.rows[y][3 * x0:3 * x1] for y in range(y0, y0 + h)]
        cl = t['clip']
        clip = (cl[0], cl[1], x1 - x0 - cl[2], h - cl[3])
        r = s.letters.line(rows, t['base'], clip, t['colours'], t['align'].get(name), True)
        return escape(r) if r else '(empty)'

    def row(s, pic, t, k):
        """which row from the top is line k?"""
        n = t['rows']
        for q in range(1, n + 1):       # the lines of the grid have to be there
            y = t['top'] + (q - 1) * t['step'] + t['height']
            a, b, c = t['rule']
            if y < pic.h and not pic.plain(a, y, b, y + 1, bytes.fromhex(c)):
                raise Unsure('the lines of the table are not where they are known to be')
        if not t.get('number'):
            if not 1 <= k <= n:
                raise Elsewhere('no such line')
            return k
        found, unsure = pic.once(('numbers', t['number'][0], t['top']), lambda: s.numbers(pic, t))
        want = t['names'][k - 1] if 'names' in t and 1 <= k <= len(t['names']) else str(k)
        found = [q + 1 for q, r in enumerate(found) if r == want]
        if 'names' in t:                # a line is meant by its place, and its name has to be the known one
            if found != [k]:
                raise Unsure('the line has another name than it is known to have')
            return k
        if len(found) == 1:
            return found[0]
        if found or unsure:
            raise Unsure('the numbers of the lines can not be read')
        raise Elsewhere('the line is not in view')

    def numbers(s, pic, t):
        """what stands in front of each line; and whether one can't be read"""
        x0, x1 = t['number']
        cl, out, unsure = t['clip'], [], False
        for q in range(t['rows']):
            y0 = t['top'] + q * t['step']
            try:
                clip = (0, cl[1], x1 - x0, t['height'] - cl[3])
                rows = [pic.rows[y][3 * x0:3 * x1] for y in range(y0, y0 + t['height'])]
                out.append(s.letters.line(rows, t['base'], clip, t['number colours'], {'free': 1}, True))
            except Unsure:
                out.append(None)
                unsure = True
        return out, unsure


def plain_edge(rows, w, h, clip):
    """The dotted frame of the chosen cell isn't part of the text: fill what lies outside of the clip."""
    x0, y0, x1, y1 = clip
    dots = (BLACK, WHITE, FACE)
    ground = bytes(rows[y0 + 1][3 * x0:3 * x0 + 3])
    out = []
    for y, r in enumerate(rows):
        r = bytearray(r)
        for x in range(w):
            if not (x0 <= x < x1 and y0 <= y < y1):
                if bytes(r[3 * x:3 * x + 3]) not in dots and bytes(r[3 * x:3 * x + 3]) != ground:
                    raise Unsure('something stands at the edge of the cell')
                r[3 * x:3 * x + 3] = ground
        out.append(r)
    return out


def unchosen(rows, w, h):
    """The chosen line of a list with the focus: a blue ground, with dots in every second pixel of the lowest row, and
    of the outermost column at the left end of the line and at its right end."""
    low = bytes(rows[h - 1])
    first = low[:3] == DOT
    if low != ((DOT + BLUE if first else BLUE + DOT) * w)[:3 * w]:
        return rows
    rows = [bytearray(r) for r in rows]
    for x in (0, w - 1):
        # which pixels of this column have a dot, going up from the lowest row
        want = [((x + h - 1 - y) % 2 == 0) == first for y in range(h)]
        if all(rows[y][3 * x:3 * x + 3] == (DOT if q else BLUE) for y, q in enumerate(want)):
            for y in range(h):
                rows[y][3 * x:3 * x + 3] = BLUE
    rows[h - 1][:] = BLUE * w
    return rows


def uncaret_tall(rows, w, h):
    """the caret in a box with several lines"""
    rows = [bytearray(r) for r in rows]
    for x in range(2, w - 2):
        run = [y for y in range(h) if rows[y][3 * x:3 * x + 3] == BLACK]
        if len(run) >= 14:
            for a in range(len(run) - 13):
                if run[a + 13] - run[a] == 13:
                    y0 = run[a]
                    y1 = y0
                    while y1 < h and rows[y1][3 * x:3 * x + 3] == BLACK:
                        y1 += 1
                    for y in range(y0, y1):
                        rows[y][3 * x:3 * x + 3] = WHITE
                    return rows
    return rows


def escape(t):
    if t in MARKS or t in ('(cut)', '(new line)'):
        return '\\' + t
    return t


# ------------------------------------------------------------------ forms

def split(field):
    """'line 3, Hot Key: Mode' -> ('Hot Key', 'line 3, Mode'); 'Zone: A Channel' -> ('Zone', 'A Channel')"""
    line = ''
    if field.startswith('line '):
        line, _, field = field.partition(', ')
        line += ', '
    window, _, name = field.partition(': ')
    return window, line + name


def read_form(reader, form, folder, note):
    """yields the lines of the filled form"""
    data = open(form, encoding='utf-8', newline='').read()
    lines = data.split('\n')
    name = pic = why = None
    first = True
    for number, line in enumerate(lines):
        if number == len(lines) - 1 and line == '':
            yield ''
            break
        end = '\r' if line.endswith('\r') else ''
        parts = line[:len(line) - len(end)].split('\t')
        if line.startswith('#') or line.strip() == '':
            yield line
            continue
        if first:
            first = False
            if parts[0] == 'picture':
                yield line
                continue
        if len(parts) < 4:
            note(parts[0], '', 'this line of the form does not have four parts')
            yield line
            continue
        if parts[0] + parts[3] != name:
            name, pic, why = parts[0] + parts[3], None, None
            try:
                if os.path.basename(parts[0]) != parts[0]:
                    raise Unsure('name of the picture not allowed')
                with open(os.path.join(folder, parts[0] + '.png'), 'rb') as f:
                    raw = f.read()
                if hashlib.sha256(raw).hexdigest() != parts[3].strip().lower():
                    raise Unsure('the picture has another SHA-256 than the form says')
                pic = Picture(raw)
            except Unsure as e:
                why = str(e)
            except Exception as e:
                why = 'the picture can not be read: %s: %s' % (type(e).__name__, e)
        text = '(unreadable)'
        if pic is None:
            note(parts[0], parts[1], why)
        else:
            try:
                text = reader.value(pic, *split(parts[1]))
                if any(ord(c) < 32 for c in text):
                    raise Unsure('control sign in a text')
            except Elsewhere:
                text = '(not shown)'
            except Unsure as e:
                text = '(unreadable)'
                note(parts[0], parts[1], str(e))
            except Exception as e:
                text = '(unreadable)'
                note(parts[0], parts[1], 'error in the program: %s: %s' % (type(e).__name__, e))
        parts[2] = text
        yield '\t'.join(parts) + end


def main(argv):
    if len(argv) != 4:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    form, folder, out = argv[1:]
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, DATA), encoding='utf-8') as f:
        reader = Reader(json.load(f))
    notes = []
    done = []
    for line in read_form(reader, form, folder, lambda *a: notes.append(a)):
        done.append(line)
    with open(out + '.part', 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(done))
    os.replace(out + '.part', out)
    with open(out + '.notes.tsv', 'w', encoding='utf-8', newline='') as f:
        f.write('picture\tfield\twhy it is unreadable\n')
        for q in notes:
            f.write('\t'.join(str(c).replace('\t', ' ').replace('\n', ' ') for c in q) + '\n')
    print('%d lines, %d values unreadable, see %s.notes.tsv' % (
        sum(1 for q in done if q and q[0] != '#') - 1, len(notes), os.path.basename(out)), file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
