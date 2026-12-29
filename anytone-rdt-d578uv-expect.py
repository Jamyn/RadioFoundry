#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Makes the table of expected values from a folder of samples.

  anytone-rdt-d578uv-expect.py untouched MAIN UNTOUCHED.json
  anytone-rdt-d578uv-expect.py table FOLDER OUT --untouched UNTOUCHED.json [--count N] [--only NAME ...]
                 [--records FOLDER2 --prefix P] [--reading A.tsv --reading B.tsv [--third C.tsv]] [--open] [--jobs N]

untouched: what the windows of the two baselines show where no sample set
anything, from the open samples of the main build (folders exports, records,
pictures). It is made once, before the check.
table: FOLDER has exports, records and pictures. OUT gets expected.jsonl, its
SHA-256, and lists. There is no expected.jsonl as long as something is in one
of these: unread.tsv (pictures that people have to read; to-read.tsv is the same
as a form to fill in), one-reading-only.tsv, readings-differ.tsv,
script-and-reading-differ.tsv, samples-not-done.tsv. To look at, they stop
nothing: picture-and-rule-differ.tsv, troubles.tsv (a missing or strange file,
and what was done then), readings-not-used.tsv, compared-with-pictures.tsv.
The two baselines in the folder are no samples and aren't counted.
--records: files opened by another build; their records and pictures are those
of FOLDER2, under the name without P. --count: how many samples there have to
be. --open: for open samples; what nobody has read is left out of the check.
--jobs: how many processes, 3 if it isn't given.

A reading is a line with picture, field and text, tab between them, and the
SHA-256 of the picture behind it, if the form is used; [x] and [ ] for a tick,
(empty) for an empty box, (not shown) if the picture doesn't have this place.
Every folder needs its own readings: the builds have pictures of the same name.

Exit code: 0 the table is there, 1 something has to be read, 2 or another one:
it can't be made. It reads exports, records and pictures, and nothing else: no
.rdt file, no layout, no decoder. anytone-rdt-d578uv-expect-letters.json has
the pictures of the letters, taken from open samples, the places of the fields
and the choices of the lists. The rules are in
anytone-rdt-d578uv-check-rules.md.
"""
import bisect
import collections
import hashlib
import json
import multiprocessing
import os
import re
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
LETTERS = os.path.join(HERE, 'anytone-rdt-d578uv-expect-letters.json')
VERSION = 3


# ---------------------------------------------------------------- pictures

def picture(path):
    """width, height, rows of bytes (three for each dot) of a PNG"""
    d = open(path, 'rb').read()
    if d[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError('no PNG: ' + os.path.basename(path))
    p, idat, head = 8, [], None
    while p + 8 <= len(d):
        n, t = struct.unpack('>I4s', d[p:p + 8])
        if t == b'IHDR':
            head = struct.unpack('>IIBBBBB', d[p + 8:p + 21])
        elif t == b'IDAT':
            idat.append(d[p + 8:p + 8 + n])
        p += 12 + n
    w, h, depth, kind, _, _, lace = head
    if (depth, lace) != (8, 0) or kind not in (2, 6):
        raise ValueError('another kind of PNG: ' + os.path.basename(path))
    b = 3 if kind == 2 else 4
    raw, s = zlib.decompress(b''.join(idat)), w * b
    rows, prev = [], bytes(s)
    for y in range(h):
        o = y * (s + 1)
        f, r = raw[o], bytearray(raw[o + 1:o + 1 + s])
        if f:
            for i in range(s):
                a = r[i - b] if i >= b else 0
                u, c = prev[i], prev[i - b] if i >= b else 0
                if f == 1:
                    v = a
                elif f == 2:
                    v = u
                elif f == 3:
                    v = (a + u) >> 1
                else:
                    q = a + u - c
                    pa, pb, pc = abs(q - a), abs(q - u), abs(q - c)
                    v = a if pa <= pb and pa <= pc else u if pb <= pc else c
                r[i] = (r[i] + v) & 255
        prev = bytes(r)
        rows.append(prev if b == 3 else b''.join(prev[i:i + 3] for i in range(0, s, 4)))
    return w, h, rows


# The CPS draws letters with ClearType: every dot has three levels of ink, one
# for each colour, and every colour takes one of seven values. So a field is
# turned into numbers from 0 (paper) to 6 (ink), whatever its colours are.
def _table(*hexes):
    out = []
    for h in hexes:
        t = bytearray([99]) * 256
        for i, v in enumerate(bytes.fromhex(h)):
            t[v] = i
        out.append(bytes(t))
    return out


BLACK, = _table('ffdbb690663a00')            # black on white
GREY, = _table('fff0e1d1c1b1a0')             # greyed out, white paper

FAINT, = _table('f0')                      # a list that can't be used: grey and empty
CHOSEN = _table('003a6690b6dbff', '7890a8bed4eaff', 'd4dbe2eaf1f7ff')   # white on blue
BLUE = b'\x00\x78\xd4'


def levels(R, box):
    """The numbers of a box and how it looks: n normal, g grey, s chosen (white on blue)."""
    x0, y0, x1, y1 = box
    rows = [R[y][x0 * 3:x1 * 3] for y in range(y0, y1)]
    if any(BLUE in r for r in rows):
        ys = [y for y, r in enumerate(rows) if BLUE in r]
        a, b = ys[0], ys[-1]
        if a + 1 >= len(rows):
            return None, '?'
        top = rows[a + 1]                    # the first line can hold the flag of the caret
        i = top.find(BLUE)
        while i > 0 and i % 3:
            i = top.find(BLUE, i + 1)
        if i < 0:
            return None, '?'
        j = i
        while top[j:j + 3] == BLUE:
            j += 3
        w, flag = len(top), rows[a]
        if flag != top and flag[i:j - 6] == top[i:j - 6] and flag[:i] == top[:i] \
                and flag[j:j + 18] == bytes(max(0, min(18, w - j))) and flag[j + 18:] == top[j + 18:]:
            rows[a] = top
        out = []
        for y, r in enumerate(rows):
            if a <= y <= b:
                mid = bytes(CHOSEN[k % 3][v] for k, v in enumerate(r[i:j]))
                out.append(r[:i].translate(BLACK) + mid + r[j:].translate(BLACK))
            else:
                out.append(r.translate(BLACK))
        return (None, '?') if any(99 in q for q in out) else (out, 's')
    for t, s in ((BLACK, 'n'), (FAINT, 'g'), (GREY, 'g')):
        out = [r.translate(t) for r in rows]
        if not any(99 in q for q in out):
            return out, s
    return None, '?'


# ---------------------------------------------------------------- letters

DEEP = 17                    # rows of a letter, from the top of the box


class Letters:
    """Drawings of single letters. A text is read only if its letters, put next
    to each other, give the picture dot by dot, and no other text does."""

    def __init__(self, path=LETTERS):
        d = json.load(open(path, encoding='utf-8'))
        self.windows, self.choices, self.new = d['windows'], d['choices'], d['new']
        self.glyph = {}
        self.space = d['letters'][' ']['advance']
        for c, g in d['letters'].items():
            if not g['rows']:
                continue
            rows = [bytes(map(int, r)) for r in g['rows']]
            n = len(rows[0]) // 3
            self.glyph[c] = (g['left'], g['advance'], [b''.join(r[3 * x:3 * x + 3] for r in rows) for x in range(n)])
        self.known = {}

    @staticmethod
    def fits(want, parts, n):
        """One column of the picture against the letters that reach into it. Where
        two letters meet in a dot their ink adds up to at most 6, and the CPS
        shows that sum or one level less."""
        if not parts:
            return not any(want[:n])
        if len(parts) == 1:
            return want[:n] == parts[0][:n]
        for i in range(n):
            v = [p[i] for p in parts if p[i]]
            s = min(6, sum(v))
            if want[i] != s and not (len(v) > 1 and want[i] == s - 1):
                return False
        return True

    def read(self, cols, rows=DEEP, chosen=False):
        """All texts (without spaces at the ends) that are drawn as these columns.
        chosen: white on blue; what the last letter has beyond its place isn't drawn."""
        key = (rows, chosen, b''.join(cols))
        if key in self.known:
            return self.known[key]
        out, N, n, G = set(), len(cols), 3 * rows, self.glyph
        cols = [c[:n] for c in cols]

        def go(pen, pend, done, text, spaces):
            if len(out) > 20:
                return
            if text[-1] != ' ' and (max(pend, default=-1) < N or chosen and pen == N) \
                    and all(self.fits(cols[x], pend.get(x, ()), n) for x in range(done, N)):
                out.add(text)
            if pen - 1 >= N:
                return
            for c, (left, step, m) in G.items():
                s = pen + left
                if s + len(m) > N and not (chosen and pen + step == N):
                    continue
                q = dict(pend)
                for i, k in enumerate(m):
                    if 0 <= s + i and (s + i < N or not chosen):
                        q[s + i] = q.get(s + i, ()) + (k,)
                nd = max(done, min(N, pen + step - 1))
                if all(self.fits(cols[x], q.get(x, ()), n) for x in range(done, nd)):
                    go(pen + step, {x: v for x, v in q.items() if x >= nd}, nd, text + c, 0)
            if spaces < 6 and pen + self.space - 1 < N:
                nd = max(done, min(N, pen + self.space - 1))
                if all(self.fits(cols[x], pend.get(x, ()), n) for x in range(done, nd)):
                    go(pen + self.space, pend, nd, text + ' ', spaces + 1)

        for cut in (0, 1):           # a first letter that reaches left of its place loses that column in some boxes
            for c, (left, step, m) in G.items():
                if cut and left >= 0 or len(m) <= cut or len(m) - cut > N and not (chosen and step - left - cut == N):
                    continue
                pen = -left - cut
                pend = {i - cut: (k,) for i, k in enumerate(m) if cut <= i < N + cut}
                nd = max(0, min(N, pen + step - 1))
                if all(self.fits(cols[x], pend.get(x, ()), n) for x in range(nd)):
                    go(pen + step, {x: v for x, v in pend.items() if x >= nd}, nd, c, 0)
        self.known[key] = frozenset(out)
        return self.known[key]

    def width(self, text):
        return sum(self.space if c == ' ' else self.glyph[c][1] for c in text)

    def draws(self, cols, text, rows=DEEP):
        """Whether the text begins like these columns; for a box that is too narrow for its text."""
        text = text.strip(' ')
        if not text or any(c != ' ' and c not in self.glyph for c in text):
            return False
        n, N = 3 * rows, len(cols)
        for cut in (0, 1):
            left = self.glyph[text[0]][0]
            if cut and left >= 0:
                continue
            pen, parts = -left - cut, {}
            for c in text:
                if c == ' ':
                    pen += self.space
                    continue
                a, step, m = self.glyph[c]
                for i, k in enumerate(m):
                    parts[pen + a + i] = parts.get(pen + a + i, ()) + (k,)
                pen += step
            if max(parts) >= N - 1 and all(self.fits(cols[x][:n], parts.get(x, ()), n) for x in range(N)):
                return True
        return False


def columns(L, down=0):
    """First column with ink, and the columns from there to the last one with ink."""
    n = len(L[0]) // 3
    R = [L[y + down] if 0 <= y + down < len(L) else bytes(3 * n) for y in range(DEEP)]
    if any(any(r) for y, r in enumerate(L) if not 0 <= y - down < DEEP):
        return 0, None                       # ink outside the line of text
    cols = [b''.join(r[3 * x:3 * x + 3] for r in R) for x in range(n)]
    xs = [x for x, c in enumerate(cols) if any(c)]
    return (xs[0], cols[xs[0]:xs[-1] + 1]) if xs else (0, [])


class Unread(Exception):
    pass


def without_caret(L):
    """The caret is one column of plain black, higher than any letter, with paper on both sides."""
    n = len(L[0]) // 3
    for x in range(n):
        ys = [y for y, r in enumerate(L) if r[3 * x:3 * x + 3] == b'\6\6\6']
        if len(ys) >= 14 and ys[0] <= 3 and ys[-1] - ys[0] == len(ys) - 1 \
                and not any(any(r[3 * x - 3:3 * x]) or any(r[3 * x + 3:3 * x + 6]) for r in L):
            return [r[:3 * x] + b'\0\0\0' + r[3 * x + 3:] if ys[0] <= y <= ys[-1] else r for y, r in enumerate(L)]
    return L


def line(font, L, state, edit=False, down=0, texts=None, names=(), middle=None, likely=None):
    """The text of a box of one line. texts: what the record says the box held;
    it is only used for spaces at the ends, which no picture shows. names: all
    texts that the list can hold; only used if the box is too narrow for its text.
    likely: what the export has; it counts if the box shows it like another name."""
    if L is None:
        raise Unread('colours')
    if state == 'n':
        L = without_caret(L)
    first, cols = columns(L, down)
    if cols is None:
        raise Unread('ink outside the line')
    n = len(L[0]) // 3
    if not cols:
        if texts and not texts.strip(' '):
            return texts, first
        if texts and not texts.strip(' _') and texts in names:
            return texts, first                # record and export have the same, and the picture doesn't show anything else
        if texts and not texts.strip(' _'):
            raise Unread('nothing to see')     # a line under the letters can be hidden by the box
        return '', 0                           # the picture counts: the record can have the text of another box
    # a box to type in that is 18 dots high hides the last row of letters such as g and y
    rows = 16 if edit and len(L) <= 18 else DEEP
    found = font.read(cols, rows, state == 's')
    if first + len(cols) >= n or not found and first + len(cols) >= n - 4:
        # the box is too narrow for its text: only a text that the list is known to hold will do
        found = {t for t in names if font.draws(cols, t, rows)}
        if likely in found:
            return likely, first
        if len(found) != 1:
            raise Unread('wider than the box')
        return next(iter(found)), first
    if len(found) != 1:
        raise Unread('%d texts' % len(found) if found else 'no text')
    t = next(iter(found))
    if names and n - first - len(cols) < 14:
        # the last letters of a name can lie behind the edge of the box, with nothing of them to be seen
        blank = bytes(len(cols[0]))
        left = n - first - len(cols)                # a list to choose from ends up to four dots before its frame
        longer = {x for x in names if x.strip(' ') != t and x.strip(' ').startswith(t)
                  and any(font.draws(cols + [blank] * h, x, rows) for h in range(max(0, left - 4), left + 1))}
        if longer:
            found = longer | ({x for x in names if x.strip(' ') == t})
            if likely in found:
                return likely, first
            if len(found) != 1:
                raise Unread('several names look like this')
            return next(iter(found)), first
    if texts is not None and texts.strip(' ') == t:
        return texts, first
    if middle is not None:
        # typed texts stand in the middle; a space at one end only moves them by one and a half dots
        off = 2 * (first - font.glyph[t[0]][0]) - (n - font.width(t))
        if off not in (middle, middle + 1):
            raise Unread('not in the middle: spaces at an end?')
    return t, first


BOX_TOP = b'\xa0' * 36 + b'\xff' * 3
BOX_SECOND = b'\xa0' * 3 + b'\x69' * 30 + b'\xe3' * 3 + b'\xff' * 3


def tick(R, x, y):
    """Whether a tick box at x, y (its inside, 9 by 9) is ticked."""
    if R[y - 2][(x - 2) * 3:(x + 11) * 3] != BOX_TOP or R[y - 1][(x - 2) * 3:(x + 11) * 3] != BOX_SECOND:
        raise Unread('no tick box')
    inside = [R[k][x * 3:x * 3 + 27] for k in range(y, y + 9)]
    dots = [tuple(r[i:i + 3]) for r in inside for i in range(0, 27, 3)]
    paper = dots[0]
    ink = [i for i, d in enumerate(dots) if d != paper]
    if paper not in ((255, 255, 255), (240, 240, 240)):
        raise Unread('colours')
    if not ink:
        return False
    if tuple(ink) == TICK and len({dots[i] for i in ink}) == 1:
        return True
    raise Unread('another tick')



TICK = (16, 24, 25, 28, 32, 33, 34, 37, 38, 40, 41, 42, 46, 47, 48, 49, 50, 56, 57, 58, 66)

DIM, = _table('f0ceab87603600')              # black on a grey line of a list
PALE, = _table('f0dbc7b19b846d')             # greyed out on a grey cell of a table

SEVERAL = {'Prefabricated SMS: Content'}     # a box with several lines of text
# fields without an export that hold any text: where a text without spaces at its ends stands (twice the dots off the middle)
MIDDLE = {'AM Air: Name': 6, 'GPS/Ranging: GPS Template Text': 6, '5Tone Setting: Information Function Name': -2}
HIGHER = {'APRS: Aprs Alt Data', 'GPS Roaming: Radius', 'GPS Roaming, tab ddd.ddddd: Radius'}      # one row higher in the box
KEYS = {'Encryption Code: Encryption Key', 'AES Encryption Code: Encryption Key'}   # shown empty; as typed


def unread(e):
    """Any error in reading one place is a value for people."""
    return e if isinstance(e, Unread) else Unread('%s: %s' % (type(e).__name__, e))


def fields_of(font, key):
    """Every field that a picture of this window is asked for."""
    g = font.windows[key]
    return [g['name'] + ': ' + f for f in list(g['boxes']) + list(g['ticks']) if g['name'] + ': ' + f not in KEYS] + (
        ['Power-on: Power-on Display, line 1', 'Power-on: Power-on Display, line 2'] if key == 'optional/Power-on' else [])


def window(font, R, size, key, texts, names=lambda f: (), likely=lambda f: None):
    """Every field of a window: name -> text, True/False, or Unread."""
    g, out = font.windows[key], {}
    if list(size) != g['size']:
        raise Unread('another size of window')
    for f, box in g['boxes'].items():
        full = g['name'] + ': ' + f
        if full in KEYS:
            continue
        try:
            L, s = levels(R, box) if box[3] <= len(R) else (None, '?')
            if full in SEVERAL:
                out[full] = several(font, L, s, (texts or {}).get(f))
                continue
            out[full] = line(font, L, s, f not in g['lists'], -1 if full in HIGHER else 0,
                             (texts or {}).get(f), names(full), MIDDLE.get(full), likely(full))[0]
        except Exception as e:                                # whatever it is: people have to read this one
            out[full] = unread(e)
    for f, beside in (('Decode Tone', 'CTCSS/DCS Decode'), ('Encode Tone', 'CTCSS/DCS Encode')) if key == 'channel/' else ():
        x, y = g['boxes'][f][0], (g['boxes'][f][1] + g['boxes'][f][3]) // 2
        if R[y][3 * x - 6:3 * x] == b'\xf0' * 6:              # no frame: there is no box, and the one beside it says why
            v = out[g['name'] + ': ' + beside]
            out[g['name'] + ': ' + f] = v if v == 'Off' else Unread('no box')
    for f, (x, y) in g['ticks'].items():
        try:
            out[g['name'] + ': ' + f] = tick(R, x, y)
        except Exception as e:
            out[g['name'] + ': ' + f] = unread(e)
    if key == 'optional/Power-on':
        for n, y in ((1, 152), (2, 176)):
            out['Power-on: Power-on Display, line %d' % n] = letter_boxes(font, R, y)
    return out


def several(font, L, state, text):
    """The text of a box with several lines, 16 dots each. The picture doesn't show whether
    a line ends at a space or in a word: that comes from the text in the record, which
    has to have the letters of the picture, line by line, and nothing else but spaces."""
    if L is None or state != 'n':
        raise Unread('colours')
    L, lines = without_caret(L), []
    for y in range(0, len(L) - 16, 16):
        part = [bytes(len(L[0]))] * 4 + L[y + 4:y + DEEP]     # its first rows are paper, or tails of the line above
        if any(any(r) for r in part):
            if len(lines) != y // 16:
                raise Unread('an empty line')
            lines.append(line(font, part, state)[0])
    if any(any(r) for r in L[:4]):
        raise Unread('ink outside the line')
    if text is not None and re.fullmatch(' *' + ' *'.join(map(re.escape, lines)) + ' *', text):
        return text
    if len(lines) > 1:
        raise Unread('several lines, and the record has another text')
    return lines[0] if lines else ''


def letter_boxes(font, R, y):
    """The text of 14 boxes of one letter each. An empty box in front of a
    filled one is a space; empty ones behind the last letter are nothing."""
    t = ''
    try:
        for i in range(14):
            L, s = levels(R, (325 + 16 * i, y, 338 + 16 * i, y + 21))
            t += one_letter(font, L)
    except Exception as e:
        return unread(e)
    return t.rstrip(' ')


def one_letter(font, L):
    """One letter in a box where nine columns, 2 to 10, can be drawn on. A wider letter is cut on both sides."""
    if L is None:
        raise Unread('colours')
    first, cols = columns(L)
    if not cols:
        if cols is None:
            raise Unread('ink outside the line')
        return ' '
    last, hit = first + len(cols) - 1, []
    for c, (_, _, m) in font.glyph.items():
        for a in range(3):
            for b in range(3):
                if (a and first > 2) or (b and last < 10) or len(m) - a - b != len(cols):
                    continue
                if m[a:len(m) - b] == cols:
                    hit.append(c)
    if len(set(hit)) != 1:
        raise Unread('%d letters' % len(set(hit)))
    return hit[0]


def cell(font, R, x0, x1, top, paper=BLACK):
    """A cell of a table; top is the row where the frame of the line of text begins."""
    L = [R[y][3 * x0:3 * x1].translate(paper) for y in range(top + 2, top + 17)]
    if any(99 in r for r in L):
        raise Unread('colours')
    return line(font, L, 'n', down=-2)[0]


def blue_number(font, R, x0, x1, top, most):
    """The number in the first column of a table, blue on grey: red and green show the ink."""
    rows = [R[y][3 * x0:3 * x1].translate(DIM) for y in range(top + 2, top + 17)]
    if any(r[0::3].count(99) or r[1::3].count(99) for r in rows):
        raise Unread('colours')
    red = [(r[0::3], r[1::3]) for r in rows]
    n = x1 - x0
    hit = []
    for k in range(1, most + 1):
        p, dots = 0, {}
        for c in str(k):
            left, step, m = font.glyph[c]
            for i, col in enumerate(m):
                for y in range(2, DEEP):
                    for q in (0, 1):
                        v = col[3 * y + q]
                        if v:
                            dots[p + left + i, y - 2, q] = dots.get((p + left + i, y - 2, q), 0) + v
            p += step
        a = min(x for x, _, _ in dots)
        ink = sorted(x for x in range(n) for rr in red if rr[0][x] or rr[1][x])
        if ink and all(red[y][q][x] == dots.get((x - ink[0] + a, y, q), 0) for y in range(len(red)) for q in (0, 1) for x in range(n)):
            hit.append(k)
    if len(hit) != 1:
        raise Unread('number of the line')
    return hit[0]


DECODE = (('1st Tone Frequency[Hz]', 58, 136), ('2nd Tone Frequency[Hz]', 140, 219),
          ('Response', 223, 366), ('Name', 370, 605))


def kind_of(R):
    """Which table a picture shows, by its size and the lines between its columns; the name of the file isn't asked."""
    size = len(R[0]) // 3, len(R)
    black = lambda y, xs: all(R[y][3 * x:3 * x + 3] == b'\0\0\0' for x in xs)
    if size == (648, 420) and black(130, (55, 138, 221, 368, 607)):
        return 'decode'
    if size == (810, 628) and black(96, LINES_HOTKEY) and not black(96, (770,)):
        return 'keys'
    if size == (810, 628) and black(96, (60, 393)):
        return 'state'
    return None


def numbers(font, R, tops, x0, x1, most):
    """The numbers in the first column. They follow each other, so one that can't be read is told by those that can."""
    got = []
    for top in tops:
        try:
            got.append(blue_number(font, R, x0, x1, top, most))
        except Exception:
            got.append(None)
    first = {n - i for i, n in enumerate(got) if n is not None}
    if len(first) != 1 or not 1 <= min(first) <= most - len(got) + 1:
        raise Unread('numbers of the lines')
    return [min(first) + i for i in range(len(got))]


def decode_table(font, R):
    """The lines of the table 2Tone, Decode that a picture shows whole."""
    out = {}
    if any(R[130][3 * x:3 * x + 3] != b'\0\0\0' for x in (55, 138, 221, 368, 607)):
        raise Unread('another table')
    tops = [94 + 19 * k for k in range(12)]
    for top, n in zip(tops, numbers(font, R, tops, 26, 54, 16)):
        row = {}
        for f, a, b in DECODE:
            try:
                row['2Tone decode: ' + f] = cell(font, R, a, b, top)
            except Exception as e:
                row['2Tone decode: ' + f] = unread(e)
        out[n] = row
    return out


HOTKEYS = (('Mode', 82, 155), ('Menu', 158, 232), ('Call Type', 234, 308), ('Call Object', 310, 384), ('Digi Call Type', 386, 460),
           ('Content', 462, 793))                 # the frame of the table hides the last eight columns
LINES_HOTKEY = (80, 156, 232, 308, 384, 460)


def shade(R, x0, x1, top, rows=14):
    """Part of a cell, black on white or greyed out on grey."""
    raw = [R[y][3 * x0:3 * x1] for y in range(top, top + rows)]
    for t in (BLACK, PALE):
        L = [r.translate(t) for r in raw]
        if not any(99 in r for r in L):
            return L
    raise Unread('colours')


def first_line(font, name, width):
    """What a cell of this width shows of a name that is wider: it is broken at spaces, and only the first line is seen."""
    if any(c != ' ' and c not in font.glyph for c in name):
        return None
    while font.width(name) > width and ' ' in name.strip(' '):
        name = name[:name.rindex(' ')].rstrip(' ')
    return name


def named_cell(font, R, x0, x1, top, names, likely=None):
    """A cell with one of these names, in the middle and cut on both sides if it is too wide.
    If several names look the same there, the one that the export has counts."""
    W, seen = x1 - x0 - 4, min(x1 - x0 - 4, 783 - x0 - 2)
    L = shade(R, x0 + 2, x0 + 2 + seen, top, DEEP - 1)      # the line of the table hides the highest row of a letter
    cols = [b''.join(r[3 * x:3 * x + 3] for r in L) for x in range(seen)]
    if not any(map(any, cols)):
        return ''
    hit = set()
    for n in names:
        t = first_line(font, n, W)
        if not t or not t.strip(' '):
            continue
        for full in {t, t.strip(' ')}:
            pen, parts = (W - font.width(full)) // 2, {}
            for c in full:
                if c == ' ':
                    pen += font.space
                    continue
                a, step, m = font.glyph[c]
                for i, k in enumerate(m):
                    parts[pen + a + i] = parts.get(pen + a + i, ()) + (k,)
                pen += step
            if all(font.fits(cols[x], [p[3:] for p in parts.get(x, ())], 3 * DEEP - 3) for x in range(seen)):
                hit.add(n)
    if likely in hit:
        return likely
    if len(hit) != 1:
        raise Unread('%d names' % len(hit))
    return next(iter(hit))


def hotkey_table(font, R, names, rows):
    """The 24 lines of the tab Hot Key. rows: the lines of the export."""
    if any(R[96][3 * x:3 * x + 3] != b'\0\0\0' for x in LINES_HOTKEY) or R[96][3 * 770:3 * 771] == b'\0\0\0':
        raise Unread('another table')
    out = {}
    for k in range(24):
        top, row, has = 93 + 19 * k, {}, rows.get(k + 1)
        for f, a, b in HOTKEYS:
            try:
                if f in ('Call Object', 'Content'):
                    v = named_cell(font, R, a, b, top, names, has and has.get(f))
                else:
                    v = line(font, shade(R, a + 2, b - 2, top + 2), 'n', down=-3)[0]
            except Exception as e:
                v = unread(e)
            row['Hot Key: ' + f] = v
        out[k + 1] = row
    return out


def state_table(font, R, texts):
    """The lines of the tab State Information that a picture shows whole."""
    if any(R[96][3 * x:3 * x + 3] != b'\0\0\0' for x in (60, 393)):
        raise Unread('another table')
    out = {}
    tops = [93 + 19 * k for k in range(24)]
    for top, n in zip(tops, numbers(font, R, [t - 1 for t in tops], 23, 59, 32)):
        try:
            v = line(font, shade(R, 64, 391, top + 2), 'n', down=-3, texts=texts.get(n))[0]
        except Exception as e:
            v = unread(e)
        out[n] = {'Hot Key: State Information': v}
    return out


def friend_table(font, R):
    """The lines of the friend list: line in the list of contacts, name, ID, call sign."""
    out = []
    for k in range(22):
        top = 17 * k
        grey = R[top + 4][3 * 50:3 * 51] == b'\xf0\xf0\xf0'
        row = []
        for a, b in ((4, 55), (57, 255), (257, 335), (337, 430)):
            try:
                row.append(cell(font, R, a, b, top, DIM if grey else BLACK))
            except Exception as e:
                row.append(unread(e))
        if row == ['', '', '', '']:
            break
        out.append(row)
    else:
        raise Unread('the list goes on')
    return out


# ---------------------------------------------------------------- exports

class BadExport(Exception):
    pass


def export(path):
    """Header and rows of a CSV file of the CPS: code page 1252, every cell between quotes."""
    b = open(path, 'rb').read()
    if not b:
        raise BadExport(path)                          # even a list without a line has its headings
    head, _, body = b.partition(b'\r\n')
    if body and body[-3:] == b',\r\n' and body.count(b'"\r\n') == 0:
        body = body.replace(b'",\r\n', b'"\r\n')         # DTMFEncode: a comma more on every line
    names = [c.strip('"') for c in head.decode('cp1252').split(',')]
    if not body:
        return names, []
    if body[:1] != b'"' or body[-3:] != b'"\r\n':
        raise BadExport(path)
    return names, [[c.decode('cp1252', 'surrogateescape').translate(ODD) for c in r.split(b'","')]
                   for r in body[1:-3].split(b'"\r\n"')]


ODD = {0xdc00 + v: v for v in (0x81, 0x8d, 0x8f, 0x90, 0x9d)}     # five bytes without a letter in code page 1252


# ---------------------------------------------------------------- which field is where

SINGLE = {'alarm/', 'alias/', 'dtmf/', '2tone/', '5tone/', 'aprs/'}          # windows that are there once, and optional/*

LISTS = {                                        # key of a window with one page for each line: list
    'channel/': 'Channel', 'zone/': 'Zone', 'scan/': 'ScanList', 'roamch/': 'RoamingChannel', 'roamzone/': 'RoamingZone',
    'group/': 'ReceiveGroupCallList', 'am/': 'AMAir', 'fm/': 'FM', 'radioid/': 'RadioIDList', 'contact/': 'ContactTalkGroups',
    'sms/': 'PrefabricatedSMS', 'digital/': 'DigitalContactList', 'book/': 'AnalogAddressBook', 'offset/': 'AutoRepeaterOffsetFrequencys',
    'hotkey/keys': 'HotKey_HotKey', 'hotkey/state': 'HotKey_State', 'gpsroam/': 'GPSRoaming', 'gpsdeg/': 'GPSRoaming', 'code/': 'Encryption Code', 'aes/': 'AES Encryption Code', 'arc4/': 'ARC4 Encryption Code'}

LIST_OF = {                                      # name of a list in the steps "edit" and "menu": list
    'Channel': 'Channel', 'Zone': 'Zone', 'Scan List': 'ScanList', 'Roaming Channel': 'RoamingChannel', 'Roaming Zone': 'RoamingZone',
    'Receive Group Call List': 'ReceiveGroupCallList', 'AM Air': 'AMAir', 'FM': 'FM', 'Radio ID List': 'RadioIDList',
    'Contact/Talk Groups': 'ContactTalkGroups', 'Prefabricated SMS': 'PrefabricatedSMS', 'Digital Contact List 1': 'DigitalContactList',
    'Analog Address Book': 'AnalogAddressBook', 'Auto Repeater Offset Frequencys': 'AutoRepeaterOffsetFrequencys', 'GPS Roaming': 'GPSRoaming',
    'Encryption Code': 'Encryption Code', 'AES Encryption Code': 'AES Encryption Code', 'ARC4 Encryption Code': 'ARC4 Encryption Code'}

TICKED = {'On': True, '1': True, 'Off': False, '0': False}


def same(c):
    return c


def ticked(c):
    return TICKED[c]


def tone_kind(c):
    return 'Off' if c == 'Off' else 'DCS' if c[:1] == 'D' else 'CTCSS'


def five(c):
    return dec(c, 5)


def dec(c, n):
    a, _, b = c.partition('.')
    if len(b) > n and b[n:].strip('0'):
        raise ValueError(c)
    return a + '.' + (b + '0' * n)[:n]


def degrees(d, m, h):
    """degrees, minutes and hundredths as degrees with five decimals, half up"""
    v = int(d) * 6000 + int(m) * 100 + int(h)                # in 1/6000 degree
    q = (v * 200000 + 6000) // 12000
    return '%d.%05d' % (q // 100000, q % 100000)


def cut(c):
    """08.00 -> 08"""
    a, _, b = c.partition('.')
    if b != '00':
        raise ValueError(c)
    return a


# list: (first part of the name of its fields, {field: (columns of the export, how the window says it)});
# a text stands for the list of choices of that name: the export has the number, counted from 0
FIELDS = {
    'Channel': ('Channel', dict(
        [(n, (c, same)) for n, c in (
            ('Channel Name', 1), ('Receive Frequency', 2), ('Transmit Frequency', 3), ('Channel Type', 4), ('Transmit Power', 5),
            ('Band Width', 6), ('Decode Tone', 7), ('Encode Tone', 8), ('Radio ID', 12), ('Busy Lock/TX Permit', 13), ('Squelch Mode', 14),
            ('Optional Signal', 15), ('DTMF ID', 16), ('2Tone ID', 17), ('5Tone ID', 18), ('PTT ID', 19), ('Color Code', 20),
            ('Scan List', 22), ('Receive Group List', 23), ('Custom CTCSS', 33), ('2TONE Decode', 34), ('Analog APRS PTT Mode', 38),
            ('Digital APRS PTT Mode', 39), ('APRS Report Type', 40), ('Digital APRS Report Channel', 41), ('Correct Frequency[Hz]', 42),
            ('R5toneBot', 47), ('R5ToneEot', 48))]
        + [(n, (c, ticked)) for n, c in (
            ('PTT Prohibit', 24), ('Reverse', 25), ('TDMA Adaptive', 27), ('Call Confirmation', 30), ('Talk Around(Simplex)', 31),
            ('Work Alone', 32), ('Ranging', 35), ('APRS RX', 37), ('SMS Confirmation', 43), ('DataACK Disable', 46), ('Auto Scan', 49),
            ('Send Talker Alias', 50))]
        + [('CTCSS/DCS Decode', (7, tone_kind)), ('CTCSS/DCS Encode', (8, tone_kind)), ('Slot', (21, lambda c: 'Slot' + c)),
           ('Exclude Channel From Roaming', (44, 'Exclude Channel From Roaming')),
           # the window has two texts for 0: which one tells the column Simplex
           ('DMR MODE', ((45, 36), lambda c, s: {('0', 'On'): 'DMO/simplex', ('0', 'Off'): 'Repeater'}.get((c, s))
                         or {'1': 'Repeater', '2': 'DCDM/Double Slot', '3': 'DCDM TS split'}[c]))])),
    'RadioIDList': ('Radio ID List', {'Radio ID': (1, same), 'Radio ID Name': (2, same)}),
    'Zone': ('Zone', {'Zone Name': (1, same), 'A Channel': (5, same), 'B Channel': (8, same), 'Zone Hide': (11, ticked)}),
    'ScanList': ('Scan List', {n: (c, same) for n, c in (
        ('Scan List Name', 1), ('Priority Channel Select', 6), ('Priority Channel 1', 7), ('Priority Channel 2', 10), ('Revert Channel', 13),
        ('Look Back Time A[s]', 14), ('Look Back Time B[s]', 15), ('Dropout Delay Time[s]', 16), ('Dwell Time[s]', 17))}),
    'AnalogAddressBook': ('Analog Address Book', {'Number': (1, same), 'Name': (2, same)}),
    'ContactTalkGroups': ('Contact/Talk Groups', {'TG/DMR ID': (1, same), 'Name': (2, same), 'Call Type': (3, same), 'Call Alert': (4, same)}),
    'DigitalContactList': ('Digital Contact List 1', {n: (c, same) for n, c in (
        ('TG/DMR ID', 1), ('Repeater Number', 2), ('Name', 3), ('City', 4), ('State/Prov', 5), ('Country', 6), ('Remarks', 7),
        ('Call Type', 8), ('Call Alert', 9))}),
    'PrefabricatedSMS': ('Prefabricated SMS', {'Content': (1, same)}),
    'FM': ('FM', {'Frequency[MHz]': (1, lambda c: dec(c, 2)), 'Scan': (2, same)}),
    'ReceiveGroupCallList': ('Receive Group Call List', {'Receive Group Name': (1, same)}),
    'AutoRepeaterOffsetFrequencys': ('Auto Repeater Offset Frequencys', {'Offset Frequency[MHz]': (1, lambda c: offset(c))}),
    'RoamingChannel': ('Roaming Channel', {'Receive Frequency': (1, same), 'Transmit Frequency': (2, same), 'Color Code': (3, same),
                                           'Slot': (4, same), 'Name': (5, same)}),
    'RoamingZone': ('Roaming Zone', {'Roaming Zone Name': (1, same)}),
    'AMAir': ('AM Air', {'Frequency[MHz]': (1, five), 'Scan': (2, 'Scan')}),
    'HotKey_State': ('Hot Key', {'State Information': (1, same)}),
    'HotKey_HotKey': ('Hot Key', {'Mode': (1, same), 'Menu': (2, same), 'Call Type': (3, same), 'Call Object': (4, same),
                                  'Digi Call Type': (8, same), 'Content': (9, same)}),
    'GPSRoaming': ('GPS Roaming', {
        'OnOff': (0, 'OnOff'), 'Zone': (1, same), 'Latitude Degree': (2, same), 'North or South': (3, 'North or South'),
        'Longtitude Degree': (4, same), 'East or West': (5, 'East or West'),
        'Latitude Minute': ((6, 7), lambda a, b: cut(a) + '.' + cut(b)), 'Longtitude Minute': ((8, 9), lambda a, b: cut(a) + '.' + cut(b))}),
}
DEGREES = {'Latitude Degree': ((2, 6, 7), lambda d, a, b: degrees(d, cut(a), cut(b))),
           'Longtitude Degree': ((4, 8, 9), lambda d, a, b: degrees(d, cut(a), cut(b))),
           'North or South': (3, 'North or South'), 'East or West': (5, 'East or West')}

APRS = dict(
    [(n, (c, n)) for n, c in (
        ('APRS Auto TX Interval[s]', 1), ('Support For Roaming', 2), ('Fixed Location Beacon', 3), ('North or South', 7),
        ('East or West Hemisphere', 11), ('Repeater Activation Delay[ms]', 46), ('APRS TX Tone', 47), ('TOCALL SSID', 49), ('Your SSID', 51),
        ('Send Sub Tone', 58), ('CTCSS', 59), ('DCS', 60), ('Transmit Power', 62))]
    + [(n, (c, same)) for n, c in (
        ('Manual TX Interval[s]', 0), ('TOCALL', 48), ('Your Call Sign', 50), ('APRS Symbol Table', 52), ('APRS Map Icon', 53),
        ('Digipeater Path', 54), ('Enter Your Sending Text', 55), ('Transmit Delay[ms]', 57), ('Prewave Time[ms]', 61))]
    + [('Report Slot %d' % k, (9 + 4 * k, 'Report Slot %d' % k)) for k in range(1, 9)]
    + [('APRS TG %d' % k, (10 + 4 * k, same)) for k in range(1, 9)]
    + [('Call Type %d' % k, (11 + 4 * k, 'Call Type %d' % k)) for k in range(1, 9)]
    + [('Transmission Frequency%d[MHz]' % k, (168 + k, five)) for k in range(1, 9)]
    + [(n, (160 + i, ticked)) for i, n in enumerate((
        'POSITION', 'MIC-E', 'OBJECT', 'ITEM', 'MESSAGE', 'WX REPORT', 'NMEA REPORT', 'STATUS REPORT', 'OTHER'))]
    + [('Latitude', ((4, 5, 6), degrees)), ('Longitude', ((8, 9, 10), degrees))])


def offset(c):
    """600.00 KHz -> 0.60000, 5.00000 MHz -> 5.00000"""
    n, unit = c.split(' ')
    if unit == 'MHz':
        return five(n)
    if unit != 'KHz':
        raise ValueError(c)
    a, _, b = n.partition('.')
    v = int(a) * 100 + int((b + '00')[:2])                    # in 10 Hz
    if b[2:].strip('0'):
        raise ValueError(c)
    return '%d.%05d' % (v // 100000, v % 100000)


# fields that show a line of a list: field -> (list, what is shown, texts that are no line)
ZONE_NAME, CHANNEL_NAME = ('Zone', 1), ('Channel', 1)
SHOWS = {'Work Mode: MEM Zone(A)': ZONE_NAME, 'Work Mode: MEM Zone(B)': ZONE_NAME, 'Other: Priority Zone A': ZONE_NAME,
         'Other: Priority Zone B': ZONE_NAME, 'Power-on: Startup Zone A': ZONE_NAME, 'Power-on: Startup Zone B': ZONE_NAME,
         'Power-on: Startup Channel A': CHANNEL_NAME, 'Power-on: Startup Channel B': CHANNEL_NAME,
         'Auto repeater: Roaming Zone': ('RoamingZone', 1), 'Auto repeater: Auto Repeater(UHF)': ('AutoRepeaterOffsetFrequencys', 1),
         'Auto repeater: Auto Repeater(VHF)': ('AutoRepeaterOffsetFrequencys', 1), 'AM/FM: FM Work Channel': ('FM', 0),
         'AM/FM: AM Work Channel': ('AMAir', 0), 'Alarm Setting: Analog Emergency Channel': CHANNEL_NAME,
         'Alarm Setting: Digital Emergency Channel': CHANNEL_NAME}
SHOWS.update({'APRS: Report Channel %d' % k: CHANNEL_NAME for k in range(1, 9)})
NO_LINE = {'Off', 'Current Channel', 'VFO', 'None', ''}
NEEDS = {f: {s[0]} for f, s in SHOWS.items()}          # lists that must be those of the baseline for an untouched field
NEEDS['Power-on: Startup Channel A'] = NEEDS['Power-on: Startup Channel B'] = {'Zone', 'Channel'}
NEEDS['Alarm Setting: Analog Emergency ID'] = {'5ToneEncode'}

ZFILL = {'Encryption Code: Encryption Key': 4, 'ARC4 Encryption Code: Encryption ID': 10}

NUMBERED = {'Channel: AES Digital Encryption': ('AES Encryption Code', 'AES Encryption Code: Encryption Id'),
            'Channel: ARC4 Encryption Code': ('ARC4 Encryption Code', 'ARC4 Encryption Code: No.')}    # shown as the number on a line

TYPED = {'code/': 'Encryption Key', 'aes/': 'Encryption Key', 'arc4/': 'Encryption ID'}

INFORMATION = ['5Tone Setting: Information ' + x for x in ('Function Option', 'Decoding Response', 'ID', 'Function Name')]

# fields of lists with a rule of their own: they can show something else than the cell of the export
OWN = {'Channel': {'DTMF ID', '2Tone ID', '5Tone ID', 'R5toneBot', 'R5ToneEot', '2TONE Decode', 'Squelch Mode',
                   'Talk Around(Simplex)', 'DMR MODE'},
       'ContactTalkGroups': {'Call Alert'}, 'DigitalContactList': {'Call Alert'}, 'Zone': {'B Channel'}, 'GPSRoaming': {'Zone', 'Radius'},
       'HotKey_HotKey': {'Digi Call Type', 'Content'}}

# fields that change when another field of the same window is set: field -> the fields that do it
CHANGED_BY = {
    '5Tone Setting: BOT Time Of Tone[ms]': {'BOT Standard'}, '5Tone Setting: EOT Time Of Tone[ms]': {'EOT Standard'},
    '5Tone Setting: Time Of Decode Tone[ms]': {'Decode Standard'},
    '5Tone Setting: Information Decoding Response': {'Information Function Option'},
    'Alarm Setting: Analog Emergency ID': {'Analog ENI Type Select'}, 'DTMF Setting: PTT ID Pause Time[s]': {'Auto Reset Time[s]'}}

# the closed list of reasons for a value that isn't compared; the text is in anytone-rdt-d578uv-check-rules.md
# every list that the CPS exports, by the name of its file
EXPORTS = ('2ToneEncode', '5ToneEncode', 'AESEncryptionCode', 'AMAir', 'APRS', 'ARC4EncryptionCode', 'AnalogAddressBook',
           'AutoRepeaterOffsetFrequencys', 'Channel', 'ContactTalkGroups', 'DTMFEncode', 'DigitalContactList', 'FM', 'GPSRoaming',
           'HotKey_HotKey', 'HotKey_QuickCall', 'HotKey_State', 'PrefabricatedSMS', 'RadioIDList', 'ReceiveGroupCallList',
           'RoamingChannel', 'RoamingZone', 'ScanList', 'Zone')

REASONS = {
    'N1': 'no export has the field, and the window of this line was not opened again',
    'N2': 'no export has the field, its tab or window was not opened again, and the sample changed the list that it shows a line of',
    'N3': 'several records of the list have the name that is shown, so the line is only compared with all of them',
    'N4': 'AM Air behind a missing line: the export is not the judge of the name, and the window was not opened again',
    'N5': 'the record of the 5Tone window was used but not shown again',
    'N6': 'friends were chosen or their contacts changed, but no picture shows the whole list of friends afterwards',
    'N7': 'the Frequency Mode or an option of the CPS was changed and the window was not opened again',
    'N8': 'open samples only: the picture is one that the script does not read for certain and nobody has read',
    'N10': 'the window with the key box was confirmed again and no key typed: nothing shows what became of the key',
    'N11': 'the text is compared, but nothing the CPS gave back tells the line, or the exact spelling of this name',
    'N12': 'untouched, and no picture or export of an open sample shows it untouched; only the survey names it',
    'N14': 'the export has a cell for which no picture of an open sample shows what the window makes of it, and the window was not opened again',
    'N13': 'the export has a text here that no rule turns into the words of the window, and the window was not opened again',
    'N15': 'the CPS exported no such list, or its file cannot be read',
    'N16': 'two pictures of the same place show different things, also to those who read them',
    'N17': 'the table was changed, and the record has no picture of it afterwards',
    'N18': 'metres shown as feet: 0.3048 m to a foot and the figure 3.28084 give different numbers, and no picture shows this one',
    'N19': 'the sample set the field, or one that changes it, and no picture shows the window afterwards',
    'N20': 'a digital contact with All Call behind a missing line: the one picture of such a line contradicts the export, and this line was not opened again',
    'N9': 'the place of a friend in the list: the window sorts by name',
}


# ---------------------------------------------------------------- one sample

def load(path):
    return json.load(open(path, encoding='utf-8'))


def steps(rec):
    """The steps of a record in one form; the records of the baselines have another one."""
    out = []
    for s in rec.get('steps', []):
        if s == []:
            continue
        if isinstance(s, list):
            s = dict(s[1], step=s[0]) if len(s) > 1 and isinstance(s[1], dict) else {'step': s[0]}
        out.append(s)
    return out


def settle_record(rec):
    """The records of the baselines have what was read again as the last of the steps."""
    s = rec.get('steps') or []
    if 'read_again' not in rec and s and isinstance(s[-1], list) and s[-1] and isinstance(s[-1][0], dict):
        rec['read_again'] = s.pop()


NOT_SHOWN = object()                             # people: this isn't in the picture
# tabs with a table: by their place in the window, or by name -> which table; "other": all of it is in an export
TABS = {('hotkey', 661): 'keys', ('hotkey', 401): 'state', ('hotkey', 140): 'other', ('2tone', 320): 'decode',
        ('hotkey', 'keys'): 'keys', ('hotkey', 'state'): 'state', ('hotkey', 'quick'): 'other', ('2tone', '2tone-decode'): 'decode',
        ('2tone', '2tone'): 'other', ('5tone', '5tone'): 'other'}
LINES = {'decode': (['2Tone decode: ' + f for f, _, _ in DECODE], 16), 'keys': (['Hot Key: ' + f for f, _, _ in HOTKEYS], 24),
         'state': (['Hot Key: State Information'], 32)}
FOLDERS = {}


def in_folder(folder, begin):
    """Names of files with this beginning; a folder is only listed once."""
    if folder not in FOLDERS:
        FOLDERS[folder] = sorted(os.listdir(folder)) if os.path.isdir(folder) else []
    L = FOLDERS[folder]
    i = bisect.bisect_left(L, begin)
    out = []
    while i < len(L) and L[i].startswith(begin):
        out.append(L[i])
        i += 1
    return out


class Sample:
    """What the records, exports and pictures of one sample say."""

    def __init__(self, font, folder, name, records=None, prefix='', readings=None, third=None):
        self.font, self.folder, self.name = font, folder, name
        self.source = records or folder                       # where record and pictures are
        self.own = name[len(prefix):] if prefix and name.startswith(prefix) else name
        self.rec = load(os.path.join(self.source, 'records', self.own + '.json'))
        settle_record(self.rec)
        self.steps = steps(self.rec)
        if self.own in ('baseline-new', 'baseline-filled'):   # opened by another build: nothing is done to them there
            self.rec['base'], self.steps = self.own[9:], []
        self.begin(readings, third)
        self.exports, self.headers = {}, {}
        d = os.path.join(folder, 'exports', name)
        for f in sorted(os.listdir(d)):
            if f.endswith('.CSV'):
                try:
                    self.headers[f[:-4]], self.exports[f[:-4]] = export(os.path.join(d, f))
                except Exception as e:                # as if it wasn't exported; that is on the list
                    self.trouble(name, 'the export %s cannot be read (%s)' % (f[:-4], type(e).__name__))
        self.strange_exports()

    def strange_exports(self):
        """Lists whose lines can't be told apart count as not exported."""
        for n, rows in list(self.exports.items()):
            numbers = [r[0] for r in rows] if n not in ('APRS', 'GPSRoaming') else []
            if not all(c.isascii() and c.isdigit() and int(c) < 10 ** 6 for c in numbers) or len(set(numbers)) != len(numbers) or len({len(r) for r in rows}) > 1:
                self.trouble(self.name, 'the export %s has lines without a number, with the same one, or of different length' % n)
                del self.exports[n]

    def begin(self, readings=None, third=None):
        self.readings, self.third = readings or {}, third or {}
        self.unread, self.differs, self.troubles, self.used, self.shown_in = [], [], [], set(), {}
        self.aside = []

    # ---- pictures

    def png(self, pic):
        """The picture, or None. What is wrong with its file is noted; it doesn't stop anything."""
        p = os.path.join(self.source, 'pictures', pic + '.png')
        if not os.path.exists(p):
            return None
        try:
            return picture(p)
        except Exception as e:
            self.trouble(pic, 'the file of the picture cannot be read (%s)' % type(e).__name__)
            return 1, 1, [bytes(3)]                   # so people have to read all of it

    def trouble(self, where, what):
        if (where, what) not in self.troubles:
            self.troubles.append((where, what))

    def put(self, out, where, pic, field, v, text=None, seen_of=None):
        """A value that was read, or that people have read; otherwise it goes to the list of the unread.
        seen_of: names -> those that look in this place as people have written it."""
        if (pic, field) in self.readings:
            r = self.readings[pic, field]
            if r is NOT_SHOWN:
                if isinstance(v, Unread):
                    self.used.add((pic, field))
                    return
                r = v                                         # the script has read what people say isn't there
            # nobody sees a space at an end: the script measured where the text stands, or the record has the text of the box
            for t in (v, text):
                if isinstance(t, str) and isinstance(r, str) and r and t.strip(' ') == r.strip(' '):
                    r = t
                    break
            if field in SEVERAL and isinstance(r, str) and text and r.replace(' ', '') == text.replace(' ', ''):
                r = text                                      # nor one at the end of a line in the box
            if isinstance(v, Unread):
                if isinstance(r, str) and r and seen_of:
                    r = seen_of(r)                            # a name that is wider than its place
            elif v != r:
                third = self.third.get((pic, field))
                if third is not None and third == v:
                    r = v
                elif third is None or third != r:
                    self.differs.append((pic, field, 'reading', repr(v), repr(r)))
            self.used.add((pic, field))
            v = r
        if isinstance(v, Unread):
            if (pic, field) not in self.unread:
                self.unread.append((pic, field))
            v = ('?', pic)
        out[where] = v

    def merge(self, old, new, pic, name):
        """Two pictures of the same place. If both can be read and differ, people look at both; if that doesn't
        settle it, the value isn't compared."""
        for f, (v, p, field) in new.items():
            if f not in old or isinstance(old[f][0], tuple):
                old[f] = (v, p, field)
            elif not isinstance(v, tuple) and v != old[f][0] and not isinstance(old[f][0], list):
                self.trouble(pic, '%s, %s: another picture (%s) shows something else' % (name, f, old[f][1]))
                pair = [(old[f][1], old[f][2]), (p, field)]
                if all(q in self.readings for q in pair):
                    old[f] = (['-', 'N16'], p, field)
                else:
                    self.unread += [q for q in pair if q not in self.unread and q not in self.readings]
                    old[f] = (('?', p), p, field)

    def windows(self):
        """(key, line, fields, name of the picture) of every window that was opened after the file was saved and opened again."""
        out = []
        again = self.rec.get('read_again', [])
        for i, x in enumerate(again):
            if x['row'] != 'table':
                out.append((x['window'] + '/' + str(x['tab'] or ''), x['row'], x.get('texts') or {}, '%s-%d' % (self.own, i)))
        for i, x in enumerate(self.rec.get('shown', [])):
            out.append((x['window'] + '/' + str(x['tab'] or ''), x['row'], {}, x['picture'][:-4]))
        return out

    def names_of(self, *lists):
        """Texts that a drop-down with lines of these lists can show."""
        out = set(NO_LINE) | {'Channel VFO A', 'Channel VFO B'}
        for n in lists:
            c = 5 if n == 'RoamingChannel' else 2 if n in ('RadioIDList', 'ContactTalkGroups') else 1
            out |= {r[c] for r in self.exports.get(n, []) if len(r) > c}
        return out

    def read(self):
        """All pictures of windows and tables: {(key, line): {field: value}}"""
        self.seen, self.tables, self.friends, self.pictures = {}, None, None, {}
        for key, row, texts, pic in self.windows():
            if key not in self.font.windows:
                self.trouble(pic, 'a window that no open sample has: %s' % key)
                continue
            p = self.png(pic)
            if p is None:
                self.trouble(pic, 'the record names a picture that is not there: as if the window was not opened again')
                continue
            w, h, R = p
            g = self.font.windows[key]
            try:
                v = window(self.font, R, (w, h), key, texts, names=self.box_names, likely=lambda f: self.cell_of(key, row, f))
            except Exception as e:                       # the whole window: people have to read it
                v = {f: unread(e) for f in fields_of(self.font, key)}
            if key == '5tone/':
                row = self.put_number(pic, v)
            got = {}
            for f, x in v.items():
                box = g['boxes'].get(f[len(g['name']) + 2:])
                self.put(got, f, pic, f, x, texts.get(f[len(g['name']) + 2:]), lambda t: self.whole(t, self.box_names(f), box and box[2] - box[0]))
            self.set_aside(key, pic, got)
            if row is None:                              # nobody knows yet which of the records it is
                continue
            old = {f: (v, self.shown_in[key, row, f], f) for f, v in self.seen.get((key, row), {}).items()}
            self.merge(old, {f: (v, pic, f) for f, v in got.items()}, pic, 'line %s' % row)
            self.seen[key, row] = {f: v for f, (v, _, _) in old.items()}
            self.shown_in.update({(key, row, f): p for f, (_, p, _) in old.items()})
            self.pictures[key, row] = pic
        self.read_tables()

    def cell_of(self, key, row, full):
        """The cell of the export behind a box that shows it as it is."""
        n, f = LISTS.get(key), full.split(': ', 1)[1]
        rule = FIELDS[n][1].get(f) if n in FIELDS else None
        if rule and rule[1] is same and isinstance(rule[0], int):
            for r in self.exports.get(n, []):
                if r and r[0] == str(row) and n != 'GPSRoaming' and len(r) > rule[0]:
                    return r[rule[0]]
        return None

    def before_ok(self, entry):
        """{field: picture before OK} for every field that a step set in this window, tab, line and record: the last of these
        steps counts, and None if it names the field under "changed". The pictures are numbered by the windows that the
        steps opened; if there are more or fewer of them, nobody can tell which is which."""
        if self.own in ('baseline-new', 'baseline-filled'):       # opened by another build: its steps were not made here
            return {}
        opened = [s for s in self.steps if s['step'][0] in ('window', 'look')]
        there = self.numbered(self.own + '-entered-')
        if len(opened) != len(there):
            if there:
                self.trouble(self.own, 'the pictures before OK are not as many as the windows that were opened: none of them is used')
            return {}
        out = {}
        for s, p in zip(opened, there):
            k = s['step']
            if k[0] != 'window' or [k[1], k[2] or '', k[3]] != [entry['window'], entry['tab'] or '', entry['row']]:
                continue
            if k[1] == '5tone' and record_of(s) != entry.get('no'):
                continue
            changed = {f if isinstance(f, str) else f[0] for f in s.get('changed', [])}
            out.update({e[0]: None if e[0] in changed else p for e in s.get('entered', [])})
        return out

    def set_aside(self, key, pic, got):
        """Departure 18, and nothing else: the record says that the field looked as before OK, it has no text in the record, the
        step that set it doesn't name it as changed, and the picture before OK shows another value. Then that value counts."""
        entry = next((x for i, x in enumerate(self.rec.get('read_again', [])) if x['row'] != 'table' and '%s-%d' % (self.own, i) == pic), {})
        same = [f for f in entry.get('same') or () if f not in (entry.get('texts') or {})]
        if not same:
            return
        name, before, was = self.font.windows[key]['name'] + ': ', self.before_ok(entry), {}
        for f in same:
            p, full = before.get(f), name + f
            if not p or full not in got:
                continue
            if p not in was:
                png = self.png(p)
                if png is None:
                    self.trouble(p, 'there is no such picture before OK')
                    was[p] = {}
                else:
                    try:
                        was[p] = window(self.font, png[2], png[:2], key, entry.get('texts'), names=self.box_names,
                                        likely=lambda x: self.cell_of(key, entry['row'], x))
                    except Exception as e:
                        was[p] = {x: unread(e) for x in fields_of(self.font, key)}
            if full not in was[p]:
                continue
            old = {}
            self.put(old, full, p, full, was[p][full])
            a, b = got[full], old.get(full)
            if isinstance(a, (str, bool)) and isinstance(b, (str, bool)) and a != b and not (
                    isinstance(a, str) and isinstance(b, str) and a.strip(' ') == b.strip(' ')):
                self.aside.append((pic, full, a, b, p))
                got[full] = b

    def whole(self, t, names, width, middle=False):
        """The name of which people see only a part, because its place is too narrow; if there is one only."""
        if t in names or not width:
            return t
        wide = lambda n: any(c != ' ' and c not in self.font.glyph for c in n) or self.font.width(n) > width - 12
        hit = {n for n in names if n != t and wide(n) and (t in n if middle else n.lstrip(' ').startswith(t))}
        return next(iter(hit)) if len(hit) == 1 else t

    def table_pictures(self):
        """(picture, what the record says is in it) for every table that was looked at after the file was opened again.
        A tab that the record gives by its place has pictures "table", numbered through all such tabs of all windows."""
        out, k = [], 0
        for x in self.rec.get('read_again', []):
            if x['row'] != 'table':
                continue
            if isinstance(x['tab'], list):
                out.append(('%s-table-%d' % (self.own, k), TABS.get((x['window'], x['tab'][0]))))
                k += 1
            elif x['window'] == 'friend':
                out.append((self.own + '-friends', 'friends'))
            elif (x['window'], x['tab']) in TABS:
                there = self.numbered('%s-%s-' % (self.own, x['tab']))
                out += [(p, TABS[x['window'], x['tab']]) for p in there]
                if not there:
                    self.trouble('%s-%s' % (self.own, x['tab']), 'the record names a table that has no picture')
        # pictures that the record doesn't name in "read_again"
        for name, kind in (('2tone-decode', 'decode'), ('keys', 'keys'), ('state', 'state')):
            out += [(p, kind) for p in self.numbered('%s-%s-' % (self.own, name)) if (p, kind) not in out]
        if self.exists(self.own + '-friends') and (self.own + '-friends', 'friends') not in out:
            out.append((self.own + '-friends', 'friends'))
        for p in self.numbered(self.own + '-table-')[k:]:
            self.trouble(p, 'a picture of a table that the record does not name')
            out.append((p, None))
        return out

    def numbered(self, begin):
        """The pictures with this beginning and a number behind it, in the order of the numbers."""
        found = []
        for p in in_folder(os.path.join(self.source, 'pictures'), begin):
            n = p[len(begin):-4]
            if p.endswith('.png') and n.isdigit():
                found.append((int(n), p[:-4]))
        return [p for _, p in sorted(found)]

    def read_tables(self):
        X = self.exports
        number = lambda n: [r for r in X.get(n, []) if r and r[0].isdigit()]
        state = {int(r[0]): r[1] for r in number('HotKey_State')}
        rows = {int(r[0]): {'Call Object': r[4]} for r in number('HotKey_HotKey') if len(r) > 4}
        names = self.names_of('ContactTalkGroups', 'PrefabricatedSMS') | set(state.values()) | {'QuickCall %d' % i for i in range(1, 5)}
        got = {'decode': {}, 'keys': {}, 'state': {}}
        for pic, kind in self.table_pictures():
            p = self.png(pic)
            if p is None:
                if kind != 'other':
                    self.trouble(pic, 'the record names a picture that is not there')
                continue
            if kind == 'friends':
                self.read_friends(pic, p[2])
                continue
            is_kind = kind_of(p[2])
            if is_kind and is_kind != kind:
                self.trouble(pic, 'shows the table %s, not %s as the record says' % (is_kind, kind))
                kind = is_kind
            if kind not in got:
                continue                                # a table whose lines are all in an export
            try:
                if is_kind != kind:
                    raise Unread('another table')
                t = decode_table(self.font, p[2]) if kind == 'decode' else state_table(self.font, p[2], state) if kind == 'state' \
                    else hotkey_table(self.font, p[2], names - {''}, rows)
            except Exception as e:                      # people have to read it; what isn't in the picture they mark so
                fields, last = LINES[kind]
                t = {n: {f: unread(e) for f in fields} for n in range(1, last + 1)}
            for n, row in t.items():
                now = {}
                for f, x in row.items():
                    name = 'line %d, %s' % (n, f)
                    see = None
                    if f in ('Hot Key: Call Object', 'Hot Key: Content'):
                        width = next(b - a for g, a, b in HOTKEYS if 'Hot Key: ' + g == f)
                        see = lambda t: self.whole(t, names, width, True)
                    self.put(now, f, pic, name, x, seen_of=see)
                self.merge(got[kind].setdefault(n, {}), {f: (v, pic, 'line %d, %s' % (n, f)) for f, v in now.items()}, pic, 'line %d' % n)
        plain = {k: {n: {f: v for f, (v, _, _) in row.items()} for n, row in t.items() if row} for k, t in got.items()}
        if plain['decode']:
            self.tables = plain['decode']
        for tab in ('keys', 'state'):
            for n, row in plain[tab].items():
                self.seen['hotkey/' + tab, n] = row
                self.pictures['hotkey/' + tab, n] = next(iter(got[tab][n].values()))[1]
                self.shown_in.update({('hotkey/' + tab, n, f): p for f, (_, p, _) in got[tab][n].items()})

    def read_friends(self, pic, R):
        try:
            rows = friend_table(self.font, R)
        except Unread:                                  # longer than the picture
            self.friends = ['-', 'N6']
            return
        except Exception as e:
            rows = [[None, None, unread(e)] for _ in range(22)]
        self.friends = []
        for k, row in enumerate(rows):
            got = {}
            self.put(got, 'id', pic, 'line %d, Friend List: TG/DMR ID' % (k + 1), row[2])
            self.friends += got.values()

    def exists(self, pic):
        return os.path.exists(os.path.join(self.source, 'pictures', pic + '.png'))

    def box_names(self, full):
        """The texts that a box can show, for one that is too narrow for its text."""
        if full in self.font.choices:
            return self.font.choices[full]
        if full in SHOWS:
            return self.names_of(SHOWS[full][0])
        if full in ('APRS: Enter Your Sending Text', 'APRS: APRS Map Icon') and self.exports.get('APRS'):
            return set(self.exports['APRS'][0][APRS[full[6:]][0]:][:1])      # longer than its box, or a line under the letters
        return {'Channel: Scan List': self.names_of('ScanList'), 'Channel: Receive Group List': self.names_of('ReceiveGroupCallList'),
                'Channel: Radio ID': self.names_of('RadioIDList'), 'Zone: A Channel': self.names_of('Channel'),
                'Zone: B Channel': self.names_of('Channel'), 'Scan List: Priority Channel 1': self.names_of('Channel'),
                'Scan List: Priority Channel 2': self.names_of('Channel'), 'GPS Roaming: Zone': self.names_of('Zone'), 'GPS Roaming, tab ddd.ddddd: Zone': self.names_of('Zone')}.get(full, ())

    def put_number(self, pic, v):
        """Which of the 16 records the 5Tone window shows."""
        f = '5Tone Setting: Information ID NO.'
        n = {}
        self.put(n, f, pic, f, v.pop(f, Unread('no number')))
        t = n.get(f)
        if isinstance(t, str) and t.isdigit() and 1 <= int(t) <= 16:
            return int(t)
        if not isinstance(t, tuple):
            self.trouble(pic, 'no number of the 5Tone record: the picture is not used')
        return None


def record_of(step):
    """Which of the 16 records of the 5Tone window a step chose, counted from 0 as in "read_again"; None if it chose none."""
    for e in step.get('entered', []):
        if e[0] == 'Information ID NO.':
            return int(e[1]) - 1 if isinstance(e[1], str) and e[1].isdigit() else e[1][0] if isinstance(e[1], list) else None
    return None


def table(rows):
    """Exports as a text, to store equal ones once."""
    t = json.dumps(rows, ensure_ascii=False, separators=(',', ':'))
    return hashlib.sha256(t.encode('utf-8', 'surrogatepass')).hexdigest(), t


def base_name(rec):
    """The codeplug that the last steps start from: new or filled."""
    b = rec.get('base') or ''
    for s in steps(rec) if not str(rec.get('id')).startswith('baseline-') else ():
        if s['step'][0] == 'new':
            b = 'new'
        elif s['step'][0] == 'open' and len(s['step']) > 1 and s['step'][1] in ('new', 'filled'):
            b = s['step'][1]
    return b


def touched(sam):
    """What the steps of a sample could change: windows with their lines, lists, and other steps."""
    win, lists, other = {}, set(), set()
    for s in sam.steps:
        k = s['step']
        if k[0] == 'window':
            fields = {e[0] for e in s.get('entered', [])} | set(s.get('changed', [])) | set(s.get('passed_over', []))
            win.setdefault((k[1] + '/' + str(k[2] or ''), k[3]), set()).update(f if isinstance(f, str) else f[0] for f in fields)
        elif k[0] == 'import':
            lists.update(k[1])
        elif k[0] in ('edit', 'menu', 'far'):
            lists.add(LIST_OF.get(k[1], k[1]))
        elif k[0] in ('look', 'after', 'reopen', 'restart', 'last', 'open'):
            pass
        elif k[0] == 'contact':
            win.setdefault(('channel/', k[1]), set())
        elif k[0] == 'members':
            lists.add('Zone')
        elif k[0] == 'exchange':
            lists.add(k[1])
        elif k[0] in ('cells', 'table'):
            t = k[1] if k[0] == 'table' else k[1] + str(k[2])
            other.add('2tone-decode' if t in ('2tone-decode', '2tone[320, 44]') else 'cells ' + t)
        elif k[0] == 'friend':
            other.add('friend')
        elif k[0] == 'press':
            win.setdefault((k[1] + '/' + str(k[2] or ''), k[3]), set()).update(
                ('Power-on Display, line 1', 'Power-on Display, line 2') if k[2] == 'Power-on' else ())
        else:
            other.add('program')                    # band, options, mode, extended, operation, default-channel, new
    return win, lists, other

WINDOW_ONLY = {
    'Channel': ['Channel: ' + f for f in (
        'AES Digital Encryption', 'ARC4 Encryption Code', 'Analog APRS Report Freq', 'BT Hands Free', 'Compander', 'Custom Scrambler',
        'Digital Encryption', 'Extend Encryption Type', 'Multiple key', 'Random key', 'SMS Forbid', 'Scrambler Set', 'TX Interrupt')],
    'ScanList': ['Scan List: Digi Group Hold Times', 'Scan List: Digi Pri Hold Times'],
    'AMAir': ['AM Air: Name']}
WINDOW_OF = {'Channel': 'channel/', 'ScanList': 'scan/', 'AMAir': 'am/'}
NO_EXPORT = {'code/': 'Encryption Code', 'aes/': 'AES Encryption Code', 'arc4/': 'ARC4 Encryption Code'}
EMPTY_EXPORT = {'AESEncryptionCode', 'ARC4EncryptionCode'}      # exported without a line, whatever they hold
MEMBERS = {'Zone': 'Channel', 'ScanList': 'Channel', 'ReceiveGroupCallList': 'ContactTalkGroups', 'RoamingZone': 'RoamingChannel'}
MODE = 'Commercial Europe Mode:00000'
MODES = ('Commercial Europe Mode:00000', 'Commercial US Mode:000001', 'Mode:000002', 'Amateur Europe Mode:000003', 'Band4 Mode:000004',
         'Band5 Mode:000005', 'Amateur US Mode:000007', 'Commercial Mode:000008', 'Amateur Australia / Canada Mode:000010',
         'Band11 Mode:000011', 'Commercial Mode 000013', 'Amateur Thailand Mode:000016', 'Commercial Thailand Mode:000017',
         'Band19 Mode:000018')


def convert(rule, row, field, choices):
    cols, how = rule
    cells = [row[c] for c in (cols if isinstance(cols, tuple) else (cols,))]
    if isinstance(how, str):
        return choices[field][int(cells[0])]
    return how(*cells)


def safe(rule, row, field, choices):
    """convert, or N13 for a text that no open sample has: the cell itself is compared all the same"""
    try:
        return convert(rule, row, field, choices)
    except (ValueError, KeyError, IndexError):
        return ['-', 'N13']


def number_of(name, row, k):
    return k + 1 if name in ('GPSRoaming', 'APRS') else int(row[0])


# what a box shows if the line that it names isn't there, by the pictures; see the rules
def numbered(n, lines):
    """A box with the numbers of the lines that are there: the number, or the first one if it isn't there."""
    if lines is None:
        return ['-', 'N15']
    if not lines:
        return ''
    n = n if n in lines else min(lines)
    return {'text': str(n), 'lines': [n]}


class Named:
    """The lines that boxes of other windows name."""

    def __init__(self, sam, decode):
        X = sam.exports
        at = lambda n: [int(r[0]) for r in X[n]] if n in X else None              # None: no such export
        texts = lambda n: {int(r[0]): r[1] for r in X[n]} if n in X else None
        X = {n: [r for r in rows if r and r[0].isdigit()] for n, rows in X.items() if n != 'GPSRoaming'}
        self.dtmf, self.two, self.five = at('DTMFEncode'), at('2ToneEncode'), at('5ToneEncode')
        self.decode = decode                       # lines of the table 2Tone decode, or None
        self.zones, self.sms, self.state = texts('Zone'), texts('PrefabricatedSMS'), texts('HotKey_State')
        self.channels = {(r[1], r[2]) for r in X.get('Channel', [])}

    def lines(self, f, text):
        """Which line a text of a picture names."""
        if text and f in ('Channel: DTMF ID', 'Channel: 2Tone ID', 'Channel: 5Tone ID', 'Channel: R5toneBot', 'Channel: R5ToneEot',
                          'Channel: 2TONE Decode') and text.isdigit():
            return {'text': text, 'lines': [int(text)]}
        if text and f in ('GPS Roaming: Zone', 'GPS Roaming, tab ddd.ddddd: Zone'):
            return {'text': text, 'lines': [k for k, v in self.zones.items() if v == text] if self.zones is not None else None}
        return text


def alert(kind, c, digital):
    """Only a person has the other choices; a group shows None for them."""
    if kind == 'Private Call' or c == 'None':
        return c
    return 'None' if c == 'Online Alert' and (kind == 'Group Call' or digital and kind == 'All Call') else ['-', 'N14']


def by_window(name, r, d, N):
    """Fields that show something else than the cell, each as the pictures of the open samples show it."""
    if name == 'Channel':
        d['Channel: DTMF ID'] = numbered(int(r[16]), N.dtmf)
        d['Channel: 2Tone ID'] = numbered(int(r[17]), N.two)
        d['Channel: 5Tone ID'] = numbered(int(r[18]), N.five)
        for f, c in (('Channel: R5toneBot', 47), ('Channel: R5ToneEot', 48)):
            n = int(r[c])                          # counted from 0; 100: customize
            d[f] = 'customize' if n == 100 or N.five == [] else numbered(n + 1, N.five)
        d['Channel: 2TONE Decode'] = ['-', 'N7'] if N.decode is None else numbered(int(r[34]), N.decode)
        if r[15] == 'Off' and 'Optional Signal' in r[14]:
            d['Channel: Squelch Mode'] = 'Carrier'                    # not offered without an Optional Signal
        elif r[7] == 'Off' and r[14] != 'Carrier':
            d['Channel: Squelch Mode'] = ['-', 'N14']
        if (r[45], r[36]) in (('1', 'On'), ('2', 'Off'), ('3', 'Off')):
            d['Channel: DMR MODE'] = ['-', 'N14']
    elif name == 'ContactTalkGroups':
        d['Contact/Talk Groups: Call Alert'] = alert(r[3], r[4], False)
    elif name == 'DigitalContactList':
        d['Digital Contact List 1: Call Alert'] = alert(r[8], r[9], True)
    elif name == 'Zone' and r[8] == '' and r[2]:
        first = {n for n, f in N.channels if (r[2] == n or r[2].startswith(n + '|')) and f == r[3].split('|')[0]}
        d['Zone: B Channel'] = next(iter(first)) if len(first) == 1 else ['-', 'N11']
    elif name == 'GPSRoaming':
        k = int(r[1]) + 1                          # the export counts the lines from 0
        d['GPS Roaming: Zone'] = ['-', 'N15'] if N.zones is None else {'text': N.zones[k], 'lines': [k]} if k in N.zones else ''
    elif name == 'HotKey_HotKey':
        if r[8] in ('Group Call', 'Person Call', 'All Call') and r[4] == 'Off':
            d['Hot Key: Digi Call Type'] = 'Off'
        texts = {'Hot Text': N.sms, 'State Information': N.state}.get(r[8], {})
        d['Hot Key: Content'] = 'Off' if r[9] == '0' else ['-', 'N15'] if texts is None else texts.get(int(r[9]), ['-', 'N14'])


def derived(name, rows, choices, inches, named):
    """What the window shows for every line of an exported list, as far as the export tells it."""
    first, fields = FIELDS[name]
    out = {}
    for k, r in enumerate(rows):
        d = {first + ': ' + f: safe(rule, r, first + ': ' + f, choices) for f, rule in fields.items()}
        if name == 'GPSRoaming':
            d.update({'GPS Roaming, tab ddd.ddddd: ' + f: safe(rule, r, 'GPS Roaming, tab ddd.ddddd: ' + f, choices)
                      for f, rule in DEGREES.items()})
            if inches is not None:
                d['GPS Roaming: Radius'] = feet(r[10]) if inches else r[10]
        try:
            by_window(name, r, d, named)
        except (ValueError, IndexError):           # a cell that no open sample has: its own rules can't be used
            d.update({first + ': ' + f: ['-', 'N13'] for f in OWN.get(name, ()) if first + ': ' + f in d})
        if name == 'DigitalContactList' and r[8] == 'All Call' and behind_a_gap(r[0], rows):
            d['Digital Contact List 1: Call Type'] = d['Digital Contact List 1: TG/DMR ID'] = ['-', 'N20']
        out[str(number_of(name, r, k))] = d
    return out


def behind_a_gap(number, rows):
    """Whether the export lacks a line with a smaller number."""
    return sum(int(r[0]) < int(number) for r in rows) < int(number) - 1


def feet(m):
    """Metres as the window shows them with Inch System: 1000 is 3281. The pictures allow a foot of 0.3048 m and the usual
    figure 3.28084 (and none shorter). Where the two give different numbers nothing shows which one the CPS has."""
    if not (m.isascii() and m.isdigit()):
        return ['-', 'N13']
    exact, usual = (int(m) * 20000 + 3048) // 6096, (int(m) * 656168 + 100000) // 200000
    return str(exact) if exact == usual else ['-', 'N18']


def member_lines(sam, name):
    """For every record the lines that each member can be, in their order; the export has names, and frequencies or IDs."""
    ch, out = sam.exports, {}
    where = {}
    target = MEMBERS[name]
    if target not in ch:                            # no such export: only how many there are
        return {r[0]: {'number': None if name == 'RoamingZone' else len(r[3].split('|')) if r[2] else 0} for r in ch.get(name, [])}
    for r in ch.get(target, []):
        key = {'Channel': (r[1], r[2], r[3]) if target == 'Channel' else None,
               'ContactTalkGroups': (r[2], r[1]) if target == 'ContactTalkGroups' else None,
               'RoamingChannel': (r[5],) if target == 'RoamingChannel' else None}[target]
        where.setdefault(key, []).append(int(r[0]))
    if name == 'RoamingZone':                       # names only: every way to cut the cell into names that are there
        texts = {k[0] for k in where}
        for r in ch.get(name, []):
            ways = cuts(r[2], texts)
            if len(ways) == 1:
                lines = [where[k,] if (k,) in where else None for k in ways[0]]
                out[r[0]] = {'number': len(lines), 'lines': lines}
                if None in lines:
                    out[r[0]]['there'] = sorted(n for v in where.values() for n in v)
            else:
                out[r[0]] = {'number': None}
        return out
    for r in ch.get(name, []):
        cols = {'Zone': (2, 3, 4), 'ScanList': (2, 3, 4), 'ReceiveGroupCallList': (2, 3), 'RoamingZone': (2,)}[name]
        parts = [r[c].split('|') if r[c] else [] for c in cols]
        if len({len(p) for p in parts}) != 1:             # a name with | in it: the numbers tell how many there are
            out[r[0]] = {'number': len(parts[1])}
            continue
        lines = [where[k] if k in where else [] if k[0] else None for k in zip(*parts)]       # None: a member that isn't there any more
        out[r[0]] = {'number': len(lines), 'lines': lines}
        if None in lines:
            out[r[0]]['there'] = sorted(n for v in where.values() for n in v)
    return out


def cuts(cell, names):
    """The ways to read a cell as names with | between them, two at most. An empty name can stand for a record that isn't there."""
    ways, todo = [], [(0, ())]
    while todo and len(ways) < 2:
        at, got = todo.pop()
        for n in names | {''}:
            end = at + len(n)
            if cell.startswith(n, at) and (end == len(cell) or cell[end] == '|'):
                if end == len(cell):
                    ways.append(got + (n,))
                else:
                    todo.append((end + 1, got + (n,)))
    return ways


def typed(sam, base_typed):
    """Keys can't be read again: what was typed last counts. {(window, line): text}"""
    out = dict(base_typed)
    for s in sam.steps:
        k = s['step']
        if k[0] in ('new', 'band'):
            out = {}
        if k[0] == 'window':
            key = k[1] + '/' + str(k[2] or '')
            if key in TYPED:
                now = [e[1] for e in s.get('entered', []) if e[0] == TYPED[key]]
                full = sam.font.windows[key]['name'] + ': ' + TYPED[key]
                out[key, k[3]] = now[-1].zfill(ZFILL.get(full, 0)) if now else ['-', 'N10']
    return out


def expected(sam, base):
    """Everything that is expected of one sample. base: what untouched() found out about the baselines."""
    font, ch = sam.font, sam.font.choices
    b = base_name(sam.rec)
    ground = base[b]
    win, lists, other = touched(sam)
    X = sam.exports
    out = {'sample': sam.name, 'base': b, 'exports': {}, 'fields': {}, 'lines': {}, 'members': {}, 'not_cells': {}, 'gone': [], 'texts': {}}
    if sam.name == sam.own:
        out['sha256'], out['bytes'] = sam.rec['sha256'], sam.rec['size']
    rows = {n: table(r) for n, r in X.items()}
    changed = {n for n in X if ground['exports'].get(n) != rows[n][0]} | {n for n in EXPORTS if n not in X}
    out['no_export'] = [n for n in EXPORTS if n not in X]
    for n in out['no_export']:
        sam.trouble(sam.name, 'no export of the list ' + n)
    seen = sam.seen
    out['window_export'], out['compared'] = [], {}

    # the frequency mode
    band = [s['step'][2] for s in sam.steps if s['step'][0] == 'band']
    out['mode'] = MODES[band[-1]] if band else MODE
    title = sam.rec.get('title')
    title = title[-1] if isinstance(title, list) and title else title
    out['code'] = int(''.join(c for c in out['mode'] if c.isdigit())[-6:])
    if isinstance(title, str) and ':' in title:
        out['range'] = title[title.index(':') + 1:].rstrip(']')
    elif sam.own.startswith('baseline'):
        out['range'] = None
    else:
        sam.trouble(sam.name, 'the record has no title of the main window: the range of the frequency mode is not compared')
        out['range'] = ['-', 'N11']

    # fields that are there once
    def set_by_steps(f, key):
        hit = {g for (k, _), v in win.items() if k == key for g in v}
        return f[len(font.windows[key]['name']) + 2:] in hit or bool(CHANGED_BY.get(f, set()) & hit)

    def reason(f, key):
        if other & {'program'}:
            return ['-', 'N7']
        if f in ground['survey']:
            return ['-', 'N12']
        if set_by_steps(f, key):
            return ['-', 'N19']
        if NEEDS.get(f, set()) & changed:
            return ['-', 'N2']
        v = ground['fields'].get(f)
        return ['-', 'N2'] if v is None else v

    F = {}
    for key, g in font.windows.items():
        if key in LISTS:
            continue
        got = {}
        for (k, row), v in seen.items():
            if k == key:
                got.update(v)
        names = [g['name'] + ': ' + f for f in list(g['boxes']) + list(g['ticks'])]
        if key == 'optional/Power-on':
            names += ['Power-on: Power-on Display, line 1', 'Power-on: Power-on Display, line 2']
        for f in names:
            if f.startswith('5Tone Setting: Information'):
                continue
            F[f] = got[f] if f in got else reason(f, key)
    if X.get('APRS'):
        r = X['APRS'][0]
        for f, rule in APRS.items():
            v = safe(rule, r, 'APRS: ' + f, ch)
            w = F.get('APRS: ' + f)
            if ('aprs/', 1) in seen:
                v = judge(sam, out, where_shown(sam, 'aprs/', 1, 'APRS: ' + f), 'APRS: ' + f, w, v, 'export')
            F['APRS: ' + f] = v
    against_untouched(sam, ground, win, lists, other, changed, reason, out)
    for f, (l, c) in SHOWS.items():
        v = F.get(f)
        if isinstance(v, str) and v not in NO_LINE:
            at = [int(r[0]) for r in X[l] if shown_as(l, c, r) == v] if l in X else None
            F[f] = {'text': v, 'lines': at}
    out['fields'] = F

    out['lines']['2Tone decode'] = decode_lines(sam, ground, other, band)
    dec = out['lines']['2Tone decode']
    named = Named(sam, [int(k) for k in dec] if isinstance(dec, dict) else None)

    # lists that are exported
    unit = F.get('GPS/Ranging: Distance Unit')
    inches = {'Inch System': True, 'Metric': False}.get(unit) if isinstance(unit, str) else None
    for n, r in X.items():
        if n in EMPTY_EXPORT:
            if r:
                sam.trouble(sam.name, 'the export %s has lines, which it never had; they are not compared' % n)
            continue
        out['exports'][n] = rows[n][0]
        out['texts'][rows[n][0]] = rows[n][1]
        if n in FIELDS:
            d = derived(n, r, ch, inches, named)
            compare_windows(sam, n, d, out, named)
            t = table(d)
            out['texts'][t[0]] = t[1]
            out['derived_' + n] = t[0]
        if n in MEMBERS:
            t = table(member_lines(sam, n))
            out['texts'][t[0]] = t[1]
            out['members'][n] = t[0]
    # their fields that only the window has
    for n, names in WINDOW_ONLY.items():
        L = out['lines'][n] = {}
        key = WINDOW_OF[n]
        before = {int(r[0]): r for r in ground['rows'].get(n, [])}
        gap = None
        have = {int(r[0]) for r in X.get(n, [])}
        edited_am = any(s['step'][0] in ('edit', 'menu') and s['step'][1] == 'AM Air' for s in sam.steps)
        for r in X.get(n, []):
            k = int(r[0])
            got = seen.get((key, k), {})
            row = {}
            for f in names:
                if n == 'AMAir':
                    row[f] = r[3].split('\0')[0] if not edited_am and all(i in have for i in range(1, k)) else ['-', 'N4']
                    if isinstance(got.get(f), tuple):
                        row[f] = got[f]
                    elif f in got:
                        row[f] = judge(sam, out, where_shown(sam, key, k, f), f, got[f], row[f], 'export')
                elif f in got:
                    row[f] = got[f]
                elif n not in lists and 'program' not in other and before.get(k) == r and (key, k) not in win \
                        and ground['lines'].get('%s%d' % (key, k), {}).get(f) is not None and not (
                            f in ('Channel: ARC4 Encryption Code', 'Channel: AES Digital Encryption') and any(w[0] in ('aes/', 'arc4/') for w in win)):
                    row[f] = ground['lines']['%s%d' % (key, k)][f]
            if row:
                L[str(k)] = row
        if n == 'AMAir':
            out['not_cells']['AMAir'] = [k for k in have if edited_am or not all(i in have for i in range(1, k))]

    # lists without an export
    keys = typed(sam, ground['typed'] if ground.get('typed') else {})
    for key, n in NO_EXPORT.items():
        L = out['lines'][n] = {}
        g = font.windows[key]
        for (k, row), text in sorted((x for x in keys.items() if x[0][0] == key), key=lambda x: x[0][1]):
            got = seen.get((k, row)) or ground['lines'].get('%s%d' % (k, row), {})
            d = {g['name'] + ': ' + TYPED[key]: text}
            for f in g['boxes']:
                full = g['name'] + ': ' + f
                if f != TYPED[key]:
                    d[full] = got.get(full, ['-', 'N1'])
            L[str(row)] = d
        if band and ground['typed'] and b == 'filled':          # a new mode clears a codeplug; no picture shows these lists then
            out['lines'][n] = ['-', 'N7']

    # fields that show the number on a line of such a list
    for f, (n, number) in NUMBERED.items():
        at = {} if isinstance(out['lines'][n], dict) else None
        for k, d in (out['lines'][n].items() if at is not None else ()):
            if not isinstance(d[number], str):
                at = None
                break
            at.setdefault(d[number], []).append(int(k))
        for row in out['lines']['Channel'].values():
            v = row.get(f)
            if isinstance(v, str):
                if at is None:
                    row[f] = {'text': v, 'lines': None}
                else:
                    row[f] = {'text': v, 'lines': ([None] if v == 'Off' and v in at else []) + at.get(v, []), 'gone': v != 'Off' and v not in at}
    v = out['fields'].get('Alarm Setting: Analog Emergency ID')
    if isinstance(v, str) and v.isdigit():
        out['fields']['Alarm Setting: Analog Emergency ID'] = {'text': v, 'lines': [int(v)]}

    # 5Tone: 16 records, one at a time in the window
    L = out['lines']['5Tone information'] = {}
    used = set()
    for s in sam.steps:
        k = s['step']
        if k[0] == 'window' and k[1] == '5tone':
            n = [e[1] for e in s.get('entered', []) if e[0] == 'Information ID NO.']
            used.add(int(n[0]) if n and isinstance(n[0], str) and n[0].isdigit() else n[0][0] + 1 if n and isinstance(n[0], list) else 0)
    for k in range(1, 17):
        got = {f: v for f, v in seen.get(('5tone/', k), {}).items() if f in INFORMATION}
        if got:
            L[str(k)] = got
        elif k in used:
            L[str(k)] = {f: ['-', 'N5'] for f in INFORMATION}
        else:
            L[str(k)] = {f: ground['information'][f] for f in INFORMATION}

    # friends
    if sam.friends is not None:
        out['friends'] = sam.friends
    elif 'friend' in other or 'DigitalContactList' in changed and ground['friends']:
        out['friends'] = ['-', 'N6']
    else:
        out['friends'] = ground['friends']
    evidence(sam, ground, out)
    return out


def shown_as(l, c, r):
    if l == 'AutoRepeaterOffsetFrequencys':
        return r[c]
    return r[c]


def decode_lines(sam, ground, other, band):
    """2Tone decode: the filled ones of its 16 lines"""
    full = dict(ground['decode'])
    if sam.tables is not None:
        full.update({str(k): v for k, v in sam.tables.items()})
    elif '2tone-decode' in other:
        sam.trouble(sam.name, 'the table 2Tone decode was changed, and there is no picture of it')
        return ['-', 'N17']
    if band and ground['decode'] and sam.tables is None:
        return ['-', 'N7']
    return {k: v for k, v in full.items() if any(x != '' for x in v.values())}


def where_shown(sam, key, row, f):
    return sam.shown_in.get((key, row, f)) or sam.pictures[key, row]


def judge(sam, out, pic, f, v, e, source):
    """The value of a field that a picture shows as v and that the rules expect as e. The picture counts.
    Both are compared, and a difference is listed."""
    if v is None or isinstance(v, tuple):                  # not in the picture, or not read yet: that is on the list
        return e
    if isinstance(v, list):
        return v
    if e is None or isinstance(e, list):
        return v
    t = e['text'] if isinstance(e, dict) else e
    n = out['compared'].setdefault(source, {}).setdefault(f, [0, 0])
    n[0] += 1
    if v == t or isinstance(t, str) and isinstance(v, str) and t.strip(' ') and v.strip(' ') == t.strip(' '):
        return e                                           # nobody sees a space at an end
    n[1] += 1
    out['window_export'].append((pic, f, v, t, 'picture'))
    return v


def against_untouched(sam, ground, win, lists, other, changed, reason, out):
    """What is expected of a field that nobody touches against every picture of a window in which only other fields were set."""
    if 'program' in other:
        return
    for (key, row), got in sam.seen.items():
        if key[:7] == 'hotkey/':
            continue
        first = sam.font.windows[key]['name'] + ': '
        hit = set(win.get((key, row), ()))
        if key == '5tone/':
            hit = set().union(*[v for (k, _), v in win.items() if k == key])
        for f, v in got.items():
            if isinstance(v, tuple) or f[len(first):] in hit or key == 'aprs/' and f[len(first):] in APRS:
                continue
            if f in INFORMATION:
                e = ground['information'].get(f)
            elif key in LISTS:
                n = LISTS[key]
                if n in lists or f not in WINDOW_ONLY.get(n, ()) or n == 'AMAir':
                    continue
                e = ground['lines'].get('%s%d' % (key, row), {}).get(f)
            else:
                e = reason(f, key)
            if e is None or isinstance(e, list):
                continue
            if hit & CHANGED_BY.get(f, set()):
                out['moved'] = out.get('moved', 0) + 1
                continue
            judge(sam, out, where_shown(sam, key, row, f), f, v, e, 'untouched')


def compare_windows(sam, n, d, out, named):
    """The fields of a list against every picture of its lines."""
    own = OWN.get(n, ())
    for (key, row), got in sam.seen.items():
        if LISTS.get(key) != n:
            continue
        D = d.get(str(row))
        for f, v in got.items():
            if D is None:                                  # a line that the export doesn't have is empty
                if n == 'HotKey_State':
                    judge(sam, out, where_shown(sam, key, row, f), f, v, '', 'export')
                continue
            if f in D:
                w = judge(sam, out, where_shown(sam, key, row, f), 'line %d, %s' % (row, f) if key[:7] == 'hotkey/' else f, v, D[f],
                          'rule' if f.split(': ', 1)[1] in own else 'export')
                D[f] = named.lines(f, w) if isinstance(w, str) else w


def evidence(sam, ground, out):
    """Fields that named a record which isn't there any more: shown by what the box had when it was set, or by the
    baseline, and by the exports. Only this makes an "unknown" under that condition acceptable."""
    was = {}
    for f in SHOWS:
        v = ground['fields'].get(f)
        if v is not None:
            was[f] = v['text'] if isinstance(v, dict) else v
    k, there = 0, sam.numbered(sam.own + '-entered-')
    opened = sum(s['step'][0] in ('window', 'look') for s in sam.steps)
    for s in sam.steps:
        k += s['step'][0] in ('window', 'look')
        if s['step'][0] != 'window':
            continue
        key = s['step'][1] + '/' + str(s['step'][2] or '')
        g = sam.font.windows.get(key)
        wanted = [e[0] for e in s.get('entered', []) if g and g['name'] + ': ' + e[0] in SHOWS]
        p = sam.png(there[k - 1]) if wanted and len(there) == opened else None
        if p:
            for f in wanted:
                full = g['name'] + ': ' + f
                try:
                    L, st = levels(p[2], g['boxes'][f])
                    was[full] = line(sam.font, L, st, names=sam.box_names(full))[0]
                except Exception:
                    was[full] = None
    old = channels_before(sam, ground)
    now = {int(r[0]): r for r in sam.exports.get('Channel', [])}
    for f, v in was.items():
        l, c = SHOWS[f]
        if not v or v in NO_LINE or v.startswith('Channel VFO') or not sam.exports.get(l):
            continue
        if v not in {r[c] for r in sam.exports[l]}:
            out['gone'].append(f)
        elif f == 'Alarm Setting: Digital Emergency Channel':      # the line that was chosen isn't offered any more
            at = [k for k, r in old.items() if r[1] == v]
            if at and all(k not in now or now[k][4] == 'A-Analog' for k in at):
                out['gone'].append(f)
    f = 'Alarm Setting: Analog Emergency ID'
    v = [e[-1] for s in sam.steps for e in s.get('entered', []) if e[0] == 'Analog Emergency ID'] or [ground['fields'].get(f)]
    if isinstance(v[-1], str) and v[-1].isdigit() and v[-1] not in {r[0] for r in sam.exports.get('5ToneEncode', [])}:
        out['gone'].append(f)
    out['named'] = named_records(sam)
    out['feet'] = feet_typed(sam, ground)
    out['am_first'] = am_first(sam)
    out['gone_cells'] = gone_cells(sam, ground)
    ids = {r[1] for r in sam.exports.get('DigitalContactList', [])}
    chosen = [i for s in sam.steps if s['step'][0] == 'friend' for i in s['step'][1]] + [i for i in ground['friends'] if isinstance(i, str)]
    out['friends_gone'] = len({i for i in chosen if i not in ids})


def rows_before(sam, name, ground):
    """The list as it was before its lines were edited: as it was imported last, or as in the baseline."""
    got = None
    for s in sam.steps:
        if s['step'][0] == 'import' and name in s['step'][1]:
            got = s['step'][1][name]
    if got is None:
        return ground['rows'].get(name, [])
    return [r for r in got if isinstance(r, list)]


def channels_before(sam, ground):
    out = {}
    for r in rows_before(sam, 'Channel', ground):
        if len(r) > 4 and str(r[0]).isdigit():
            out[int(r[0])] = r
    return out


def feet_typed(sam, ground):
    """APRS altitude: the number that the box had last while its unit was Feet, if nothing else was typed into it since.
    A number that was typed in metres is None: only the file has its feet."""
    f, u = 'Aprs Alt Data', 'Aprs Alt Data unit'
    start = lambda g: (g['fields'].get('APRS: ' + f) if g['fields'].get('APRS: ' + u) == 'Feet' else None, g['fields'].get('APRS: ' + u))
    feet, unit = start(ground)
    for s in sam.steps:
        k = s['step']
        if k[0] == 'band' or k[0] == 'import' and 'APRS' in k[1]:
            feet = None
        if k[0] != 'window' or k[1] != 'aprs':
            continue
        for e in s.get('entered', []):
            if e[0] == u:
                now = sam.font.choices['APRS: ' + u][e[1][0]] if isinstance(e[1], list) else e[1]
                if unit != 'Feet' and now == 'Feet':
                    feet = None                                # converted from metres
                unit = now
            elif e[0] == f:
                feet = e[-1] if unit == 'Feet' else None
    return int(feet) if isinstance(feet, str) and feet.isdigit() else None


def am_first(sam):
    """AM Air: line 1 was deleted, nothing wrote it again, and the export lists it all the same, but no other deleted line."""
    gone = set()
    for s in sam.steps:
        k = s['step']
        if k[0] in ('new', 'open') or k[0] == 'import' and 'AMAir' in k[1]:
            gone = set()
        elif k[0] in ('edit', 'menu') and k[1] == 'AM Air':
            gone = gone | {k[2]} if k[3] == 'delete' else set()
        elif k[0] == 'window' and k[1] == 'am':
            gone.discard(k[3])
    return 1 in gone and gone & {int(r[0]) for r in sam.exports.get('AMAir', [])} == {1}


def named_records(sam):
    """5Tone: records of the window into which a function name was typed."""
    out = set()
    for s in sam.steps:
        k = s['step']
        if k[0] == 'window' and k[1] == '5tone':
            at, name = 1, False
            for e in s.get('entered', []):
                if e[0] == 'Information ID NO.':
                    at = int(e[1]) if isinstance(e[1], str) else e[1][0] + 1
                if e[0] == 'Information Function Name' and e[1]:
                    out.add(at)
    return sorted(out)


# cells of exports that name a record of another list, for which the layout has a condition: (list, column, the other list, its column)
REFERS = (('Channel', 23, 'ReceiveGroupCallList', 1), ('Zone', 5, 'Channel', 1), ('Zone', 6, 'Channel', 1), ('Zone', 7, 'Channel', 1),
          ('Zone', 8, 'Channel', 1),
          ('ScanList', 10, 'Channel', 1), ('ScanList', 11, 'Channel', 1), ('ScanList', 12, 'Channel', 1))
NAME_COLUMN = {('Zone', 6): 5, ('Zone', 7): 5, ('ScanList', 11): 10, ('ScanList', 12): 10}


def gone_cells(sam, ground):
    """[list, line, column] where the cell named a record that isn't there any more: shown by what was imported or chosen, and by the exports."""
    out = []
    for n, c, other, oc in REFERS:
        there = {r[oc] for r in sam.exports.get(other, [])}
        box = {'Channel': ('channel', 'Receive Group List'), 'Zone': ('zone', 'B Channel' if c == 8 else 'A Channel'),
               'ScanList': ('scan', 'Priority Channel 2')}[n]
        nc = NAME_COLUMN.get((n, c), c)
        before = {str(r[0]): r[nc] for r in rows_before(sam, n, ground) if len(r) > nc}
        for s in sam.steps:
            k = s['step']
            if k[0] == 'window' and k[1] == box[0]:
                for e in s.get('entered', []):
                    if e[0] == box[1] and len(e) > 2:
                        before[str(k[3])] = e[2]
        for r in sam.exports.get(n, []):
            v = before.get(r[0])
            if isinstance(v, str) and v not in NO_LINE and v not in there and r[nc] != v:
                out.append([n, int(r[0]), c])
    return out


# ---------------------------------------------------------------- values that nobody touched

def one_for_untouched(job):
    folder, name = job
    font = FONT[0]
    sam = Sample(font, folder, name)
    win, lists, other = touched(sam)
    b = base_name(sam.rec)
    out = {'base': b, 'like': bool(sam.rec.get('like_base')), 'name': name, 'votes': []}
    if out['like']:
        out['exports'] = {n: table(r)[0] for n, r in sam.exports.items()}
        out['rows'] = {n: sam.exports[n] for n in WINDOW_ONLY}
    if lists or other or not sam.steps or any(s['step'][0] in ('new', 'open', 'press', 'contact') for s in sam.steps):
        return out
    sam.read()
    for (key, row), got in sam.seen.items():
        if key == '5tone/':
            hit = set().union(*[v for (k, _), v in win.items() if k == key] or [set()])
            hit = {f for f in hit if not f.startswith('Information')} if row != 1 else hit
        else:
            hit = win.get((key, row), set())
        if key not in font.windows:
            continue
        first = font.windows[key]['name'] + ': '
        for f, v in got.items():
            if isinstance(v, list):
                continue
            if f[len(first):] not in hit and not isinstance(v, tuple) and not (f in INFORMATION and row != 1):
                out['votes'].append((key, row, f, v))
    return out


def untouched(folder, target):
    """What every window shows as long as nobody sets anything in it, for both baselines; from the samples that
    set something else in the same window, and only if all of them show the same."""
    names = sample_names(folder)
    font = FONT[0]
    ground = {}
    votes = {b: {} for b in ('new', 'filled')}
    for b in votes:
        ground[b] = {'exports': None, 'rows': {}, 'fields': {}, 'lines': {}, 'information': {}, 'decode': {}, 'friends': [], 'typed': []}
    for r in pool(one_for_untouched, [(folder, n) for n in names]):
        g = ground.get(r['base'])
        if g is None:
            continue
        if r['like']:
            if g['exports'] not in (None, r['exports']):
                raise SystemExit('two samples like %s have different exports: %s' % (r['base'], r['name']))
            g['exports'], g['rows'] = r['exports'], r['rows']
        for key, row, f, v in r['votes']:
            t = votes[r['base']].setdefault((key, row, f), {}).setdefault(json.dumps(v), [[], []])
            t[r['like']].append(r['name'])
    unsure = []
    for b, V in votes.items():
        g = ground[b]
        for (key, row, f), found in sorted(V.items()):
            if len(found) > 1:
                like = [v for v, (_, y) in found.items() if y]
                unsure.append((b, key, row, f, {v: (len(x) + len(y), (y + x)[:2]) for v, (x, y) in found.items()}))
                most = max(found, key=lambda v: sum(map(len, found[v])))
                if len(like) == 1:
                    v = json.loads(like[0])
                elif json.dumps(font.new.get(f)) in found:
                    v = font.new[f]                    # the survey's value of a new codeplug
                elif sum(map(len, found[most])) >= 0.9 * sum(len(x) + len(y) for x, y in found.values()):
                    v = json.loads(most)
                else:
                    continue
            else:
                v = json.loads(next(iter(found)))
            if f in INFORMATION:
                g['information'][f] = v
            elif key in LISTS:
                g['lines'].setdefault('%s%d' % (key, row), {})[f] = v
            else:
                g['fields'][f] = v
        g['survey'] = []                               # set by every sample that opens the tab: only the survey has it
        for f, v in font.new.items():
            if f in {x for key, w in font.windows.items() if key not in LISTS for x in all_fields(key, w)} and f not in INFORMATION:
                if f not in g['fields']:
                    g['fields'][f] = v
                    g['survey'].append(f)
    # the baseline "filled" has its own record and pictures
    sam = Sample.__new__(Sample)
    sam.font, sam.folder, sam.source, sam.name, sam.own = font, folder, folder, 'baseline-filled', 'baseline-filled'
    sam.rec = load(os.path.join(folder, 'records', 'baseline-filled.json'))
    settle_record(sam.rec)
    sam.steps, sam.exports = steps(sam.rec), {}
    sam.begin()
    sam.read()
    g = ground['filled']
    for (key, row), got in sam.seen.items():
        if key in LISTS:
            for f, v in got.items():
                if not isinstance(v, tuple):
                    g['lines'].setdefault('%s%d' % (key, row), {}).setdefault(f, v)
    g['decode'] = {str(k): v for k, v in sam.tables.items() if any(x != '' for x in v.values())}
    g['typed'] = [[list(k), v] for k, v in typed(sam, {}).items()]
    json.dump(ground, open(target, 'w', encoding='utf-8'), ensure_ascii=False, sort_keys=True)
    for u in unsure:
        print('not the same everywhere:', *u)
    for b, g in ground.items():
        missing = [f for key, w in font.windows.items() if key not in LISTS for f in all_fields(key, w)
                   if f not in g['fields'] and f not in g['information'] and not f.endswith('Information ID NO.')]
        print('%s: %d fields, %d lines of lists; missing: %s' % (b, len(g['fields']), len(g['lines']), ', '.join(missing) or 'none'))


def all_fields(key, w):
    more = ['Power-on: Power-on Display, line 1', 'Power-on: Power-on Display, line 2'] if key == 'optional/Power-on' else []
    return [w['name'] + ': ' + f for f in list(w['boxes']) + list(w['ticks'])] + more


# ---------------------------------------------------------------- command line

FONT = []


def start(letters):
    FONT[:] = [Letters(letters)]


JOBS = [3]


def pool(job, work):
    n = max(1, min(JOBS[0], os.cpu_count() or 1))
    if n == 1 or len(work) < 4:
        start(LETTERS)
        yield from map(job, work)
        return
    with multiprocessing.Pool(n, start, (LETTERS,)) as p:
        yield from p.imap(job, work, chunksize=max(1, min(16, len(work) // 40)))


class Stop(Exception):
    """The table can't be made with these arguments or files."""


BASELINES = ('baseline-new', 'baseline-filled')       # they lie in the same folders and are no samples


def sample_names(folder):
    d = os.path.join(folder, 'exports')
    if not os.path.isdir(d):
        raise Stop('no folder ' + d)
    return sorted(n for n in os.listdir(d) if os.path.isdir(os.path.join(d, n)) and n not in BASELINES and not n.startswith(('.', '__')))


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def spelled(v):
    """A value as people write it into a table of readings."""
    return '[x]' if v is True else '[ ]' if v is False else '(empty)' if v == '' else '(not shown)' if v is NOT_SHOWN else v


MARKS = {'[x]': True, '[X]': True, '[ ]': False, '[]': False, '(empty)': '', '(not shown)': NOT_SHOWN}


def readings(path, folder):
    """Tab separated: picture, field, text, and perhaps the SHA-256 of the picture. [x] and [ ] for ticks, (empty) for an
    empty box, (not shown) for something that the picture doesn't have; lines with # are remarks, a line without a text isn't
    read yet. Returns the readings and those that aren't used: they are of another picture, or can't be of this field."""
    font, out, wrong = FONT[0], {}, []
    ticks = {g['name'] + ': ' + f for g in font.windows.values() for f in g['ticks']}
    for i, l in enumerate(open(path, encoding='utf-8-sig')):
        l = l.rstrip('\r\n')
        if not l.strip() or l.startswith(('#', '<!--')):
            continue
        p = l.split('\t')
        if len(p) not in (3, 4):
            raise Stop('%s, line %d: not picture, field and text with a tab between them' % (path, i + 1))
        if p[2] == '' or p[:2] == ['picture', 'field']:
            continue
        k, v = (p[0].strip().removesuffix('.png'), p[1].strip()), MARKS.get(p[2], p[2])
        file = os.path.join(folder, 'pictures', k[0] + '.png')
        if len(p) == 4 and p[3].strip() and (not os.path.exists(file) or sha(file) != p[3].strip()):
            wrong.append((os.path.basename(path),) + k + ('read from another picture of this name',))
        elif v is not NOT_SHOWN and isinstance(v, bool) != (k[1] in ticks):
            wrong.append((os.path.basename(path),) + k + ('a tick is [x] or [ ], another field a text',))
        elif k in out and out[k] != v:
            raise Stop('%s, line %d: a second reading of %s, %s' % (path, i + 1, *k))
        else:
            out[k] = v
    return out, wrong


def one_expected(job):
    """One sample. An error in it doesn't touch the others."""
    folder, name, records, prefix, base, read, third = job
    sam = None
    try:
        sam = Sample(FONT[0], folder, name, records, prefix, read, third)
        sam.read()
        ground = {b: dict(g, typed={(k[0], k[1]): v for k, v in g['typed']}) for b, g in base.items()}
        x = expected(sam, ground)
    except Exception as e:
        at = e.__traceback__
        while at.tb_next:
            at = at.tb_next
        x = {'sample': name, 'failed': '%s: %s (%s, line %d)' % (type(e).__name__, str(e)[:200], at.tb_frame.f_code.co_name, at.tb_lineno)}
    x['differs'], x['unread'], x['troubles'], x['used'], x['aside'] = (
        sam.differs, sam.unread, sam.troubles, sorted(sam.used), sam.aside) if sam else ([], [], [], [], [])
    return x


def settle(x):
    """Open samples: what nobody has read becomes "not compared"."""
    no = lambda v: ['-', 'N8'] if isinstance(v, tuple) else v
    x['fields'] = {f: no(v) for f, v in x['fields'].items()}
    x['lines'] = {n: L if isinstance(L, list) else {k: {f: no(v) for f, v in row.items()} for k, row in L.items()} for n, L in x['lines'].items()}
    x['friends'] = [no(v) for v in x['friends']]


def make(args):
    folder, target = args['folder'], args['out']
    start(LETTERS)
    os.makedirs(target, exist_ok=True)
    done = os.path.join(target, 'expected.jsonl')
    for f in ('expected.jsonl', 'expected.sha256', 'expected.jsonl.part'):
        if os.path.exists(os.path.join(target, f)):
            os.remove(os.path.join(target, f))
    where = args['records'] or folder
    sets, not_used = [], []
    for p in args['reading']:
        good, wrong = readings(p, where)
        sets.append(good)
        not_used += wrong
    third, wrong = readings(args['third'], where) if args['third'] else ({}, [])
    not_used += wrong
    every = sample_names(folder)
    names = [n for n in every if not args['only'] or n in args['only']]
    if args['count'] is not None and len(names) != args['count'] or not names:
        raise Stop('%d samples%s' % (len(names), ', not %d' % args['count'] if args['count'] is not None else ''))
    base = load(args['untouched'])
    prefix = args['prefix']
    agreed, apart, once = {}, set(), set()
    for k in set().union(*sets) if sets else ():
        v = [s[k] for s in sets if k in s]
        if len(v) == 2 and v[0] == v[1]:
            agreed[k] = v[0]
        elif len(v) == 2 and k in third and third[k] in v:
            agreed[k] = third[k]
        elif len(v) == 2:
            apart.add(k)
        elif args['open']:
            agreed[k] = v[0]
        else:
            once.add(k)
    own = lambda n: n[len(prefix):] if prefix and n.startswith(prefix) else n
    # a picture belongs to the sample with the longest name that it begins with
    known = {own(n) for n in every}
    mine = {}
    for k in set(agreed) | set(third):
        parts = k[0].split('-')
        n = next(('-'.join(parts[:i]) for i in range(len(parts) - 1, 0, -1) if '-'.join(parts[:i]) in known), None)
        m = mine.setdefault(n, ({}, {}))
        if k in agreed:
            m[0][k] = agreed[k]
        if k in third:
            m[1][k] = third[k]
    work = [(folder, n, args['records'], prefix, base) + mine.get(own(n), ({}, {})) for n in names]
    unread, differs, wx, texts, total, moved, compared, troubles, failed, used, aside = [], [], [], set(), 0, 0, {}, [], [], set(), []
    tmp = done + '.part'
    with open(tmp, 'w', encoding='utf-8', errors='surrogatepass') as f:
        say = lambda o: f.write(json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n')
        say({'kind': 'expected values', 'version': VERSION, 'open': args['open'], 'samples': names, 'letters': sha(LETTERS),
             'script': sha(os.path.abspath(__file__)), 'untouched': sha(args['untouched']), 'reasons': REASONS})
        for x in pool(one_expected, work):
            total += 1
            unread += [(x['sample'],) + tuple(k) for k in x.pop('unread')]
            troubles += [(x['sample'],) + tuple(k) for k in x.pop('troubles')]
            differs += [(x['sample'],) + tuple(d) for d in x.pop('differs')]
            aside += [(x['sample'],) + tuple(d) for d in x.pop('aside')]
            used |= {tuple(k) for k in x.pop('used')}
            if 'failed' in x:
                failed.append((x['sample'], x['failed']))
                continue
            moved += x.pop('moved', 0)
            for source, L in x.pop('compared').items():
                for field, (a, b) in L.items():
                    n = compared.setdefault((source, field), [0, 0])
                    n[0], n[1] = n[0] + a, n[1] + b
            wx += [(x['sample'],) + tuple(d) for d in x.pop('window_export')]
            settle(x)
            for k, t in x.pop('texts').items():
                if k not in texts:
                    texts.add(k)
                    say({'kind': 'rows', 'sha256': k, 'rows': json.loads(t)})
            say(dict(x, kind='sample'))
    waiting = {u[1:] for u in unread}
    not_used += [('',) + k + ('nobody has to read it',) for k in sorted((set(agreed) - used) | ((apart | once) - waiting))
                 if not args['only'] and not args['open']]
    font = FONT[0]
    troubles += [('', k[0], '%s: people read something that is not in the list of this box' % k[1]) for k in sorted(used)
                 if k in agreed and k[1] in font.choices and agreed[k] not in font.choices[k[1]] and agreed[k] not in ('', NOT_SHOWN)]
    hashes = {p: sha(q) if os.path.exists(q) else '' for p in {u[1] for u in unread} for q in [os.path.join(where, 'pictures', p + '.png')]}
    once, apart = sorted(once & waiting), sorted(apart & waiting)
    listing(target, 'unread.tsv', ('sample', 'picture', 'field'), unread)
    listing(target, 'to-read.tsv', ('picture', 'field', 'text', 'SHA-256 of the picture'), [(p, f, '', hashes[p]) for _, p, f in unread])
    listing(target, 'one-reading-only.tsv', ('picture', 'field'), once)
    listing(target, 'readings-differ.tsv', ('picture', 'field', 'first', 'second'),
            [k + tuple(spelled(s[k]) for s in sets) for k in apart])
    listing(target, 'readings-not-used.tsv', ('table', 'picture', 'field', 'why'), not_used)
    listing(target, 'script-and-reading-differ.tsv', ('sample', 'picture', 'field', 'what', 'one', 'other'), differs)
    listing(target, 'picture-and-rule-differ.tsv', ('sample', 'picture', 'field', 'picture', 'rule', 'expected'), wx)
    listing(target, 'pictures-set-aside.tsv', ('sample', 'picture', 'field', 'picture', 'before OK', 'picture before OK'), aside)
    listing(target, 'compared-with-pictures.tsv', ('source', 'field', 'compared', 'differ'),
            [k + (str(a), str(b)) for k, (a, b) in sorted(compared.items())])
    listing(target, 'troubles.tsv', ('sample', 'where', 'what'), troubles)
    listing(target, 'samples-not-done.tsv', ('sample', 'error'), failed)
    print('%d samples; %d values not read; %d read once only; %d read differently; %d where script and reading differ; '
          '%d where picture and rule differ' % (total, len(unread), len(once), len(apart), len(differs), len(wx)))
    print('%d values of a rule compared with a picture: %s; %d not compared, because a field that changes them was set' % (
          sum(a for a, _ in compared.values()),
          ', '.join('%d %s' % (sum(a for (s, _), (a, _) in compared.items() if s == q), q) for q in ('export', 'rule', 'untouched')), moved))
    print('%d fields for which a picture was set aside (departure 18; pictures-set-aside.tsv)' % len(aside))
    print('%d troubles that did not stop anything (troubles.tsv); %d readings not used; %d samples not done' % (
          len(troubles), len(not_used), len(failed)))
    if failed or (unread or differs) and not args['open']:
        os.remove(tmp)
        print('The table is not finished.')
        return 2 if failed else 1
    os.replace(tmp, done)
    print('expected.jsonl', sha(done))
    open(os.path.join(target, 'expected.sha256'), 'w').write(sha(done) + '  expected.jsonl\n')
    return 0


def listing(target, name, head, rows):
    with open(os.path.join(target, name), 'w', encoding='utf-8', errors='backslashreplace') as f:
        f.write('\t'.join(head) + '\n')
        for r in rows:
            f.write('\t'.join(str(spelled(c) if name != 'to-read.tsv' else c) for c in r) + '\n')


def main(argv):
    if len(argv) >= 4 and argv[1] == 'untouched':
        start(LETTERS)
        untouched(argv[2], argv[3])
        return 0
    if len(argv) >= 4 and argv[1] == 'table':
        a = {'folder': argv[2], 'out': argv[3], 'untouched': None, 'records': None, 'prefix': '', 'reading': [], 'third': None,
             'only': [], 'open': False, 'count': None, 'jobs': None}
        i = 4
        while i < len(argv):
            k = argv[i][2:]
            if argv[i] == '--open':
                a['open'], i = True, i + 1
                continue
            if not argv[i].startswith('--') or k not in a or i + 1 >= len(argv):
                break
            if isinstance(a[k], list):
                a[k].append(argv[i + 1])
            else:
                a[k] = int(argv[i + 1]) if k in ('count', 'jobs') else argv[i + 1]
            i += 2
        if i == len(argv) and a['untouched'] and (a['open'] or len(a['reading']) in (0, 2)):
            JOBS[0] = a['jobs'] or JOBS[0]
            try:
                return make(a)
            except (Stop, OSError, ValueError) as e:
                print('the table cannot be made: %s' % e, file=sys.stderr)
                return 2
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
