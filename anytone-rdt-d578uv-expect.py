#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Makes the table of expected values from a folder of samples.

  anytone-rdt-d578uv-expect.py untouched MAIN UNTOUCHED.json
  anytone-rdt-d578uv-expect.py table FOLDER OUT --untouched UNTOUCHED.json --build NAME --count N
                 [--reading SECOND.tsv [--reading ANOTHER.tsv]] [--third THIRD.tsv] [--jobs N]
                 [--only NAME ...] [--records FOLDER2 --prefix P] [--older] [--open] [--learn]
                 [--proposal WORD ...]
  anytone-rdt-d578uv-expect.py rules RULES.json OUT ...
  anytone-rdt-d578uv-expect.py vfo RULES.json OUT ...

It reads exports, records and pictures, and nothing else: no .rdt file, no
layout, no decoder. The rules are in anytone-rdt-d578uv-check-rules.md.

untouched: what the windows of the two baselines show where no sample set
anything, from the open samples of the main build (folders exports, records,
pictures). It is made once, before the check.

table: FOLDER has exports, records and pictures of one build. OUT gets
expected.jsonl, its SHA-256, and lists. The table is always written; the exit
code and its last line say whether it is finished. Only then can a check pass.
  0  finished
  1  a third look has to decide: two readings differ, or a value can't be read.
     to-read.tsv is the form for it
  2  no table can be made with these files or arguments
  3  samples have errors or couldn't be done: errors.tsv, samples-not-done.tsv
  4  values of pictures have no second reading: read-by-the-script-only.tsv is
     the form for the second reader
If more than one is true: 2, 3, 4, 1.
To look at, they stop nothing: picture-and-rule-differ.tsv (the picture
counts), compared-with-pictures.tsv, told-by-a-rule.tsv, troubles.tsv,
readings-not-used.tsv. script-and-reading-differ.tsv has the values that
differ, with both readings; whoever takes the third look must not see it.

--reading: a second reading of every value, made without this script. How it is
written down is in anytone-rdt-d578uv-reading.md. A second table of that kind is
for places that neither the script nor the first reader can read. --third: the
third look; it has to agree with one of the others.
--build: goes into the table and the report. --count: how many samples there
have to be; the two baselines in the folder are no samples and aren't counted.
--only: these samples only. --jobs: how many processes, 3 if it isn't given, and
not more; samples with long lists are done one at a time.

For open samples from before the third plan: --older: their records have no list
first_pictures, and the script's reading alone is enough; to-read.tsv then has
the values that it can't read, which count if two readings agree. --open: one
such reading is enough, and what nobody has read stays open. --records: files
opened by another build; their records and pictures are those of FOLDER2, under
the name without P. The check refuses such tables unless it is told.
--learn: uses every rule, also those that no picture shows, so that they can be
compared with the pictures. "rules" makes anytone-rdt-d578uv-expect-rules.json
from such tables: which case of which rule pictures of open samples show. "vfo"
makes only its part for the lines 4001 and 4002 anew (Channel VFO A and B), from
vfo-windows.tsv of any tables: a field of them gets its value by the rule for
other channels only if their own pictures show that, with two different values.
--proposal: a rule that no plan has yet, off if it isn't given; edge,
missing-member or underscore, see anytone-rdt-d578uv-proposals-4.md. The table
and the report name it, and the check refuses the table unless it is told.

A reading is a line with picture, field, text and the SHA-256 of the picture, a
tab between them. Every folder needs its own readings: the builds have pictures
of the same name. anytone-rdt-d578uv-expect-letters.json has the pictures of the
letters, taken from open samples, the places of the fields and the choices of
the lists.
"""
import bisect
import collections
import hashlib
import json
import multiprocessing
import multiprocessing.connection
import os
import pickle
import re
import struct
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
LETTERS = os.path.join(HERE, 'anytone-rdt-d578uv-expect-letters.json')
VERSION = 6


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
        if a and j - i <= 6 and rows[a - 1][i:j] == b'\xff\x87\x2b' * ((j - i) // 3):
            a -= 1                           # one narrow letter: the flag covers all of the blue of the first line
            rows[a] = rows[a].replace(b'\xff\x87\x2b' * ((j - i) // 3), BLUE * ((j - i) // 3))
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
        self.title = d['title']
        self.glyph = {}
        self.space = d['letters'][' ']['advance']
        for c, g in d['letters'].items():
            if not g['rows']:
                continue
            rows = [bytes(map(int, r)) for r in g['rows']]
            n = len(rows[0]) // 3
            self.glyph[c] = (g['left'], g['advance'], [b''.join(r[3 * x:3 * x + 3] for r in rows) for x in range(n)])
        self.known = {}
        self.box_of = {g['name'] + ': ' + f: (k, b) for k, g in self.windows.items() for f, b in g['boxes'].items()}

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


class Blank(str):
    """An empty text in a list to choose from that is greyed out: the field shows nothing."""


class NoBox(str):
    """The window has no box at this place; what is expected there follows from the field beside it."""


def greyed(R, box):
    """Whether the arrow beside a list to choose from is grey. A box to type in has no such sign, so nobody can tell there."""
    x, y = box[2] + 5, box[1] + 8
    return y < len(R) and R[y][3 * x:3 * x + 21] == b'\xa0' * 21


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
            if out[full] == '' and f in g['lists'] and greyed(R, box):
                out[full] = Blank()
        except Exception as e:                                # whatever it is: people have to read this one
            out[full] = unread(e)
    for f, beside in (('Decode Tone', 'CTCSS/DCS Decode'), ('Encode Tone', 'CTCSS/DCS Encode')) if key == 'channel/' else ():
        x, y = g['boxes'][f][0], (g['boxes'][f][1] + g['boxes'][f][3]) // 2
        if R[y][3 * x - 6:3 * x] == b'\xf0' * 6:              # no frame: there is no box, and the one beside it says why
            v = out[g['name'] + ': ' + beside]
            out[g['name'] + ': ' + f] = NoBox(v) if v == 'Off' else Unread('no box')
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


OPTIONAL = (('Work Mode', 'BT', 'STE', 'AM/FM', 'Power Save', 'Key Function', 'Other', 'Digital Func'),
            ('Power-on', 'Alert Tone', 'Display', 'GPS/Ranging', 'VFO Scan', 'Auto repeater', 'Record', 'Volume/Audio'),
            ('Alert Tone 1',))                   # the rows of tabs of Optional Setting; the row with the tab in front is the lowest one


def front_tab(font, R, size):
    """The name of the tab of Optional Setting that is in front. The line below the lowest row is open under it, and its own name
    is the only one in thick letters. So the names of the 16 others are read; each has to be at its place in one of the rows."""
    if list(size) != font.windows['optional/BT']['size']:
        raise Unread('another size of window')

    def names(top, left):
        out = []
        for k in range(8):
            try:
                out.append(cell(font, R, left + 87 * k, left + 76 + 87 * k, top, DIM))
            except Unread:
                out.append(None)
        return out
    below = [{R[102][3 * x:3 * x + 3] for x in range(32 + 87 * k, 109 + 87 * k)} for k in range(8)]
    at = [k for k, c in enumerate(below) if c == {b'\xf0' * 3}]
    if len(at) != 1 or any(c != {b'\x64' * 3} for k, c in enumerate(below) if k != at[0]):
        raise Unread('no tab is in front, or more than one')
    at, found = at[0], []
    for i, there in enumerate((names(82, 32), names(62, 41), names(42, 51))):
        hit = [row for row in OPTIONAL if (i or at < len(row)) and all(
            (there[k] is None if not i and k == at else there[k] == row[k]) if k < len(row) else not there[k] for k in range(8))]
        if len(hit) != 1:
            raise Unread('the names of the tabs')
        found.append(hit[0])
    if len(set(found)) != 3:
        raise Unread('a row of tabs twice')
    return found[0][at]


VFO_LINES = {4001: 'VFO A', 4002: 'VFO B'}            # the lines of Channel whose window has a name in its title, not a number
TITLE_LEFT, TITLE_TOP, GROUND = 24, 6, 0xf3


def title_letter(rest, at, drawings, span):
    """The best place for a letter of the title near a column: how much of its ink differs there, the place, its columns, the first one"""
    best, none = None, (0.0,) * 15
    for g in drawings:
        total, g = sum(map(sum, g)), [none] + g + [none]
        for q in range(max(0, int((at - span) * 8)), int((at + span) * 8) + 1):
            i, d = divmod(q, 8)
            moved = [tuple(a * d / 8 + b * (8 - d) / 8 for a, b in zip(g[x], g[x + 1])) for x in range(len(g) - 1)]
            # in the first and the last column the letter beside it may stand too: there only ink that is missing counts
            e = sum(max(0, a - b) if x in (0, len(moved) - 1) else abs(a - b)
                    for x, column in enumerate(moved) for a, b in zip(column, rest[i + x] if i + x < len(rest) else none)) / total
            if best is None or e < best[0]:
                best = e, q / 8, moved, i
    return best


def title_name(font, R):
    """The name behind "Channel Information Edit---" in the title of a window: VFO A, VFO B, or None if what stands there is as short as a
    number. The letters of titles are drawn at fractions of a dot, so they never are the same dot by dot. Each letter is put to the place
    where it fits best. Compared with drawings from other places only, the right one leaves up to a third of its ink (V, which has only
    slanting lines, up to a half); a wrong one of these five leaves more than four fifths in place of V or A, and more than two fifths elsewhere."""
    dots = [bytes(R[y][3 * x] for y in range(TITLE_TOP, TITLE_TOP + 15)) for x in range(TITLE_LEFT, len(R[0]) // 3 - 60)]
    begin = [bytes.fromhex(c) for c in font.title['beginning']]
    rest = dots[len(begin):]
    ink = lambda L: [tuple((GROUND - min(v, GROUND)) / GROUND for v in c) for c in L]
    rest = ink(rest)
    used = [i for i, c in enumerate(rest) if any(c)]
    if dots[:len(begin)] != begin:
        raise Unread('another title')
    if not used or used[-1] < 28:                       # the longest numbers end at column 25
        return None
    letters = {c: [ink([bytes.fromhex(x) for x in g]) for g in L] for c, L in font.title['letters'].items()}
    at, drawn = 0.5, [[0.0] * 15 for _ in range(len(rest) + 80)]
    for c, further in (('V', 8.5), ('F', 5.5), ('O', 12)):
        e, at, moved, i = title_letter(rest, at, letters[c], 2.5)
        if e > (0.55 if c == 'V' else 0.4):
            raise Unread('the title: no %s' % c)
        for x, column in enumerate(moved):
            for y, v in enumerate(column):
                drawn[i + x][y] = min(1, drawn[i + x][y] + v)
        at += further
    fits = {c: title_letter(rest, at, letters[c], 2.5) for c in 'AB'}
    c = min(fits, key=lambda q: fits[q][0])
    if fits[c][0] > 0.4 or max(f[0] for f in fits.values()) < 0.7:
        raise Unread('the title: the last letter')
    for x, column in enumerate(fits[c][2]):
        for y, v in enumerate(column):
            drawn[fits[c][3] + x][y] = min(1, drawn[fits[c][3] + x][y] + v)
    if sum(abs(a - b) for x, column in enumerate(drawn) for a, b in zip(column, rest[x] if x < len(rest) else (0.0,) * 15)) > 0.35 * sum(map(sum, drawn)):
        raise Unread('the title: something more stands there')
    return 'VFO ' + c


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


FRIENDS = (786, 528), (340, 52), (430, 380)       # the window Friend List Edit, and where its list is


def friend_table(font, R):
    """The lines of the friend list: line in the list of contacts, name, ID, call sign."""
    out = []
    if (len(R[0]) // 3, len(R)) == FRIENDS[0]:           # the whole window
        (x, y), (w, h) = FRIENDS[1:]
        R = [r[3 * x:3 * (x + w)] for r in R[y:y + h]]
    if (len(R[0]) // 3, len(R)) != FRIENDS[2]:
        raise ValueError('another window')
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
# the numbers of the window DTMF are the lines of this list; its export has the first number on every line, so it can't tell them
NEEDS.update({'DTMF Setting: M%d' % k: {'DTMFEncode'} for k in range(1, 17)})

ZFILL = {'Encryption Code: Encryption Key': 4, 'ARC4 Encryption Code: Encryption ID': 10}

NUMBERED = {'Channel: AES Digital Encryption': ('AES Encryption Code', 'AES Encryption Code: Encryption Id'),
            'Channel: ARC4 Encryption Code': ('ARC4 Encryption Code', 'ARC4 Encryption Code: No.')}    # shown as the number on a line

TYPED = {'code/': 'Encryption Key', 'aes/': 'Encryption Key', 'arc4/': 'Encryption ID'}

INFORMATION = ['5Tone Setting: Information ' + x for x in ('Function Option', 'Decoding Response', 'ID', 'Function Name')]

# fields of lists with a rule of their own: they can show something else than the cell of the export
OWN = {'Channel': {'DTMF ID', '2Tone ID', '5Tone ID', 'R5toneBot', 'R5ToneEot', '2TONE Decode', 'Squelch Mode',
                   'Talk Around(Simplex)', 'DMR MODE', 'Band Width', 'Optional Signal', 'Color Code'},
       'ContactTalkGroups': {'Call Alert', 'Call Type', 'TG/DMR ID'}, 'DigitalContactList': {'Call Alert', 'Call Type', 'TG/DMR ID'}, 'Zone': {'B Channel'},
       'GPSRoaming': {'Zone', 'Radius'}, 'HotKey_HotKey': {'Digi Call Type', 'Content'}}
CELL = 'as the cell of the export'               # the case of every other field; how the window says it is in FIELDS
UNTOUCHED = 'nobody set it: as in the baseline'
AM_CASE = 'the name of the export, up to its first byte 0: no line in front is missing, and no line was edited'
MODE_CASE = 'the frequency mode that the record chose last'
NONE_CASE = 'the cell of the export is empty: the window shows something else'
NAMES_NONE = {'Zone': {'A Channel': 5}, 'ScanList': {'Priority Channel 1': 7, 'Priority Channel 2': 10}}
# Lines 4001 and 4002: the rule of the other channels holds for a field of them only if pictures of these two windows show it, see shown_rules()
VFO_CASE = 'Channel VFO A or B (line 4001 or 4002): its pictures in open samples do not show that the rule for other channels holds'
VFO_RULE = 'Channel VFO A or B (line 4001 or 4002): as in any other channel'

# fields that change when another field of the same window is set: field -> the fields that do it
CHANGED_BY = {
    '5Tone Setting: BOT Time Of Tone[ms]': {'BOT Standard'}, '5Tone Setting: EOT Time Of Tone[ms]': {'EOT Standard'},
    '5Tone Setting: Time Of Decode Tone[ms]': {'Decode Standard'},
    '5Tone Setting: Information Decoding Response': {'Information Function Option'},
    'Alarm Setting: Analog Emergency ID': {'Analog ENI Type Select'}, 'DTMF Setting: PTT ID Pause Time[s]': {'Auto Reset Time[s]'}}

# every list that the CPS exports, by the name of its file
EXPORTS = ('2ToneEncode', '5ToneEncode', 'AESEncryptionCode', 'AMAir', 'APRS', 'ARC4EncryptionCode', 'AnalogAddressBook',
           'AutoRepeaterOffsetFrequencys', 'Channel', 'ContactTalkGroups', 'DTMFEncode', 'DigitalContactList', 'FM', 'GPSRoaming',
           'HotKey_HotKey', 'HotKey_QuickCall', 'HotKey_State', 'PrefabricatedSMS', 'RadioIDList', 'ReceiveGroupCallList',
           'RoamingChannel', 'RoamingZone', 'ScanList', 'Zone')

# the only reasons for a value that isn't compared (third plan, "Values with nothing to compare them with")
REASONS = {
    '1': "the record's window wasn't opened again, and the export has no column for the field",
    '2': "the field isn't in the window with the settings of this sample, and the export has no column for it",
    '3': 'the field is greyed out and shows nothing, and the export has no column for it',
    '4': 'the CPS has no window and no export for it',
}
AM_NAME = 'P'            # the one column of an export that the plan itself takes out: AM Air, name ("Known exceptions" and "The table of expected values")


# ---------------------------------------------------------------- one sample

def load(path):
    return json.load(open(path, encoding='utf-8'))


# other words for the same steps, in the records of the samples "asked4-*"
SAME_STEP = {'set': 'window', 'item': 'menu', 'keys': 'edit', 'rows': 'table'}


def picked(s):
    """{box: name} of a step "set" of "asked4-*": what the step says stands at the place that was chosen, if that place was chosen"""
    wanted = {f: v for f, v in s['step'][4] if isinstance(v, dict) and 'is' in v} if len(s['step']) > 4 and isinstance(s['step'][4], list) else {}
    return {e[0]: wanted[e[0]]['is'] for e in s.get('entered', []) if e[0] in wanted and isinstance(e[1], list) and e[1][:1] == [wanted[e[0]].get('at')]}


def steps(rec):
    """The steps of a record in one form; the records of the baselines have another one, and so have the samples "asked4-*": there "then"
    only looks at a window, "refused" says that the CPS didn't take it, "back" is an import of a list that was there before, without some of
    its lines, and the picture of step n is named after n. In those of "asked5-*" there are two more: "lines" is an import of the list as it was
    exported, with some records on other lines or left out; "once-more" only starts the CPS anew and looks at the same windows again."""
    out = []
    for i, s in enumerate(rec.get('steps', [])):
        if s == []:
            continue
        if isinstance(s, dict) and s['step'][0] in ('then', 'once-more', 'back', *SAME_STEP):
            k = s['step']
            if k[0] in ('then', 'once-more'):
                continue
            s = dict(s, passed_over=[f if isinstance(f, str) else f[0] for f in s.get('passed_over', [])], step=['look', *k[1:4]] if s.get('refused') else ['edit', k[1], 0, 'back'] if k[0] == 'back' else [SAME_STEP[k[0]], *k[1:]],
                     picture='-entered-%02d-' % (i + 1), names=picked(s) if k[0] == 'set' and not s.get('refused') else {})
        if isinstance(s, list):
            s = dict(s[1], step=s[0]) if len(s) > 1 and isinstance(s[1], dict) else {'step': s[0]}
        out.append(s)
    return out


def settle_record(rec):
    """The records of the baselines have what was read again as the last of the steps."""
    s = rec.get('steps') or []
    if 'read_again' not in rec and s and isinstance(s[-1], list) and s[-1] and isinstance(s[-1][0], dict):
        rec['read_again'] = s.pop()


NOT_SHOWN = object()                             # a reading: this isn't in the picture
CANT = object()                                  # a reading: it is there, and can't be read
CUT, NEW_LINE = '(cut)', '(new line)'            # in a reading: the text goes on beyond its place; the next line of a box
EDGE = '(edge)'                 # whole up to the edge, and nobody can see whether it goes on; only with the proposal of this name
PROPOSALS = set()               # words of --proposal: rules that no plan has yet. Without them the rules are those of the third plan
HIDES_LOW = ('APRS: APRS Map Icon', 'APRS: APRS Symbol Table')      # boxes in which pictures show that "_" isn't to be seen; in others it is
PROPOSED = ('edge', 'missing-member', 'underscore')
# tabs with a table: by their place in the window, or by name -> which table; "other": all of it is in an export
TABS = {('hotkey', 661): 'keys', ('hotkey', 401): 'state', ('hotkey', 140): 'other', ('2tone', 320): 'decode',
        ('hotkey', 'keys'): 'keys', ('hotkey', 'state'): 'state', ('hotkey', 'quick'): 'other', ('2tone', '2tone-decode'): 'decode',
        ('2tone', '2tone'): 'other', ('5tone', '5tone'): 'other'}
FRIEND_CELLS = ('No.', 'Name', 'TG/DMR ID', 'Call Sign')
LINES = {'decode': (['2Tone decode: ' + f for f, _, _ in DECODE], 16), 'keys': (['Hot Key: ' + f for f, _, _ in HOTKEYS], 24),
         'state': (['Hot Key: State Information'], 32)}
WIDTHS = {'2Tone decode: ' + f: b - a for f, a, b in DECODE}
WIDTHS.update({'Hot Key: ' + f: b - a for f, a, b in HOTKEYS})
WIDTHS['Hot Key: State Information'] = 391 - 64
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


def record_of_file(folder, name):
    """The record of a sample. A file that a sample saved besides, after OK in a window, is named in the record of that
    sample under "more"; it has the same steps and then that OK."""
    p = os.path.join(folder, 'records', name + '.json')
    if os.path.exists(p):
        return load(p)
    for q in in_folder(os.path.join(folder, 'records'), ''):
        if q.endswith('.json') and name.startswith(q[:-5] + '-'):
            rec = load(os.path.join(folder, 'records', q))
            for m in rec.get('more') or ():
                if m.get('id') == name:
                    return dict(rec, id=name, sha256=m['sha256'], size=m['size'], read_again=[], shown=[],
                                steps=rec['steps'] + [{'step': ['ok', 'channel']}])
    return load(p)


class Sample:
    """What the records, exports and pictures of one sample say."""

    def __init__(self, font, folder, name, records=None, prefix='', readings=None, third=None, older=False):
        self.font, self.folder, self.name, self.older = font, folder, name, older
        self.source = records or folder                       # where record and pictures are
        self.own = name[len(prefix):] if prefix and name.startswith(prefix) else name
        self.rec = record_of_file(self.source, self.own)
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
                except Exception as e:                # as if it wasn't exported; that is an error of this sample
                    self.error(name, 'the export %s cannot be read (%s)' % (f[:-4], type(e).__name__))
        self.strange_exports()

    def strange_exports(self):
        """Lists whose lines can't be told apart count as not exported."""
        for n, rows in list(self.exports.items()):
            numbers = [r[0] for r in rows] if n not in ('APRS', 'GPSRoaming') else []
            if not all(c.isascii() and c.isdigit() and int(c) < 10 ** 6 for c in numbers) or len(set(numbers)) != len(numbers) or len({len(r) for r in rows}) > 1:
                self.error(self.name, 'the export %s has lines without a number, with the same one, or of different length' % n)
                del self.exports[n]

    def begin(self, readings=None, third=None):
        """errors: the sample can't pass any more, whatever the decoder says. troubles: to look at."""
        self.readings, self.third = readings or {}, third or {}
        self.unread, self.differs, self.troubles, self.errors, self.used, self.shown_in = [], [], [], [], set(), {}
        self.values, self.line_of, self.buttons, self.proposed = {}, {}, [], []

    # ---- pictures

    def png(self, pic):
        """The picture, or None. What is wrong with its file is noted; it doesn't stop anything."""
        p = os.path.join(self.source, 'pictures', pic + '.png')
        if not os.path.exists(p):
            return None
        try:
            return picture(p)
        except Exception as e:
            self.error(pic, 'the file of the picture cannot be read (%s)' % type(e).__name__)
            return 1, 1, [bytes(3)]                   # so people have to read all of it

    def trouble(self, where, what):
        if (where, what) not in self.troubles:
            self.troubles.append((where, what))

    def propose(self, word, where, what):
        """A value that rests on a proposal: the report counts them."""
        if (word, where, what) not in self.proposed:
            self.proposed.append((word, where, what))

    def error(self, where, what):
        if (where, what) not in self.errors:
            self.errors.append((where, what))

    def fits(self, v, r, width, middle):
        """Whether a reading of a place that is too narrow for its text is one of the text v."""
        front, back = r.startswith(CUT), r.endswith(CUT)
        core = r[len(CUT) * front:len(r) - len(CUT) * back].strip(' ')
        if not core or CUT in core or not width:
            return False
        known = lambda t: all(c == ' ' or c in self.font.glyph for c in t)
        i = v.find(core)
        while i >= 0:
            j = i + len(core)
            if bool(v[:i].strip(' ')) == front and bool(v[j:].strip(' ')) == back:
                more = v[max(0, i - front):j + back]         # with the next letter it has to fill the place
                if not known(more) or self.font.width(more) > width - 16:
                    return True
            i = v.find(core, i + 1)
        return False

    def at_edge(self, v, field, width, middle, pic):
        """The ways to write down a text of which the picture shows a part, or whose end is so near the edge that it can go on unseen.
        Only with --proposal edge. No letter of which a part is missing looks like another one that is whole, so whoever compares
        them dot by dot sees which it is, also if the letter touches the edge."""
        g = self.font.glyph
        if field in SEVERAL or not width or not v.strip(' ') or any(c != ' ' and c not in g for c in v):
            return set()
        if middle:                                            # a cell of Hot Key; the frame of the table hides the last dots of the last one
            v, room = v.strip(' '), min(width - 4, 786 - 464 if field.endswith('Content') else width - 4)
            pen = (width - 4 - self.font.width(v)) // 2
        else:
            v, room = v.strip(' '), width - 2
            pen = self.pen(pic, field, v, room)
            if pen is None:
                return set()
        at = []            # (place in the text, first column, the one behind the last, darkest dot that is seen, darkest one that isn't)
        for i, c in enumerate(v):
            if c == ' ':
                pen += self.font.space
                continue
            left, step, m = g[c]
            ink = [(pen + left + x, max(k)) for x, k in enumerate(m) if any(k)]
            at.append((i, ink[0][0], ink[-1][0] + 1, max([d for x, d in ink if 0 <= x < room], default=0), max([d for x, d in ink if not 0 <= x < room], default=0)))
            pen += step
        whole = [k for k, (_, a, b, _, _) in enumerate(at) if (a >= 0 or not middle) and b <= room]
        if not whole:
            return set()

        def side(k, step, end, gap):
            """[(number of the last letter that is written, mark behind it)]. A dot counts as pale up to level 2 of 6. A letter that touches
            the edge is written if none of its dots is missing, also if the next one has a dot in the same column: that one is cut."""
            others = at[k + 1:] if step > 0 else at[:k][::-1]
            if not any(x[3] for x in others):                 # nothing of another letter is seen
                return [(k, EDGE)] * (gap <= 6) + [(k, '')] * (k == end)
            out = [(k, CUT)]
            if max(x[3] for x in others) < 3:
                out.append((k, EDGE))                         # nothing of it but pale dots, which are easily missed
            if others[0][4] < 3 and not any(x[3] for x in others[1:]):
                out.append((k + step, EDGE))                  # only pale dots of it are missing
            return out
        right = side(whole[-1], 1, len(at) - 1, room - at[whole[-1]][2])
        left = side(whole[0], -1, 0, at[whole[0]][1]) if middle else [(0, '')]
        return {a + v[at[i][0]:at[j][0] + 1] + b for i, a in left for j, b in right if i <= j}

    def pen(self, pic, field, v, room):
        """Where the text begins in this box: the place for which its letters have dots in the same columns as the picture."""
        key, box = self.font.box_of[field]
        try:
            L, _ = levels(self.png(pic)[2], box)
            some = [any(any(q[3 * x:3 * x + 3]) for q in L) for x in range(room)]
            begin = some.index(True)
        except (TypeError, ValueError, IndexError):
            return None
        for pen in (begin - self.font.glyph[v[0]][0] + d for d in (0, -1, 1)):
            has, at = set(), pen
            for c in v:
                if c != ' ':
                    left, step, m = self.font.glyph[c]
                    has |= {at + left + x for x, k in enumerate(m) if any(k)}
                at += self.font.space if c == ' ' else step
            if [x in has for x in range(begin, room)] == some[begin:]:
                return pen
        return None

    def says(self, v, r, field, width, middle, pic=None):
        """Whether a second or third reading says the same as what the script has read."""
        if isinstance(v, bool) or isinstance(r, bool):
            return v is r
        if r is NOT_SHOWN or isinstance(v, NoBox):
            return r is NOT_SHOWN and isinstance(v, NoBox)
        if isinstance(v, Blank) or isinstance(r, Blank):
            return isinstance(v, Blank) and isinstance(r, Blank)
        if field in SEVERAL:                                 # where a line of the box ends, nobody sees whether there is a space
            return re.fullmatch(' *' + ' *'.join(re.escape(l.strip(' ')) for l in r.split(NEW_LINE)) + ' *', v) is not None
        look = v if not middle else first_line(self.font, v, width - 4) or v       # a cell of Hot Key shows the first line of its text
        if 'edge' in PROPOSALS:
            return look.strip(' ') == r.strip(' ') or r in self.at_edge(look, field.split(', ', 1)[-1] if field.startswith('line ') else field, width, middle, pic)
        return look.strip(' ') == r.strip(' ') or (r.startswith(CUT) or r.endswith(CUT)) and self.fits(look, r, width, middle)

    def put_twice(self, out, where, pic, field, v, names, width, middle, likely):
        """A value counts if two readings that don't know each other say the same: the script's, and one or two others. Where they
        differ, or where one can't read it, the third look decides between them."""
        L, third = self.readings.get((pic, field)), self.third.get((pic, field))
        can = not isinstance(v, Unread)

        def value(r):
            if r is CANT:
                return None
            if can and self.says(v, r, field, width, middle, pic):
                return v
            if isinstance(r, str) and (CUT in r or NEW_LINE in r or 'edge' in PROPOSALS and EDGE in r):
                hit = {n for n in names if (self.says(n, r, field, width, middle, pic) if 'edge' in PROPOSALS else self.fits(n, r, width, middle))}
                return likely if likely in hit else next(iter(hit)) if len(hit) == 1 else None
            return r.strip(' ') if type(r) is str else r
        alike = lambda a, b: type(a) is type(b) and a == b
        votes = [v] * can + [w for w in map(value, L or ()) if w is not None]
        self.values[pic, field] = bool(L)
        if L:
            self.used.add((pic, field))
            w = votes[0] if votes else None
            right = len(votes) > 1 and all(alike(w, x) for x in votes)
            if third is not None:
                t = value(third)
                right, w = (right and alike(t, w)) if right else (t is not None and any(alike(t, x) for x in votes)), t
            if right:
                if 'underscore' in PROPOSALS and w == '' and type(w) is str and isinstance(likely, str) and set(likely.strip(' ')) == {'_'} and field in HIDES_LOW:
                    w = likely                               # its line stands below the last row that the box shows: no picture has a dot of it
                    self.propose('underscore', pic, field)
                if any(isinstance(x, str) and EDGE in x for x in (*L, third)):
                    self.propose('edge', pic, field)
                if w is not NOT_SHOWN:
                    out[where] = w
                return
            if can:
                self.differs.append((pic, field, 'reading', repr(v), ', '.join(repr(spelled(r)) for r in L)))
            v = Unread('read differently')
            if can:
                out[where] = ('?', pic)
                return
        if isinstance(v, Unread):
            if (pic, field) not in self.unread:
                self.unread.append((pic, field))
            v = ('?', pic)
        out[where] = v

    def put(self, out, where, pic, field, v, text=None, names=(), width=None, middle=False, likely=None):
        """A value that was read, or that people have read; otherwise it goes to the list of the unread.
        names: what can stand there; width: of the place, in dots; middle: the text stands in the middle and is cut on both sides."""
        if not self.older:
            return self.put_twice(out, where, pic, field, v, names, width, middle, likely)
        r, whole = self.readings.get((pic, field), (None, False))    # whole: two agree, or a third one has decided
        if r is not None and not whole and isinstance(v, Unread):
            r = None                                          # one reading alone is not enough where the script reads nothing
        if r is not None:
            if r is NOT_SHOWN:
                if isinstance(v, Unread):
                    self.used.add((pic, field))
                    return
                r = v if whole else 'not shown'               # the script has read what people say isn't there
            # nobody sees a space at an end: the script measured where the text stands, or the record has the text of the box
            for t in (v, text):
                if isinstance(t, str) and isinstance(r, str) and r and t.strip(' ') == r.strip(' '):
                    r = t
                    break
            if field in SEVERAL and isinstance(r, str) and text and r.replace(' ', '') == text.replace(' ', ''):
                r = text                                      # nor one at the end of a line in the box
            if isinstance(v, Unread):
                if isinstance(r, str) and r:
                    r = self.whole(r, names, width, middle)      # a name that is wider than its place
            elif v != r:
                third = self.third.get((pic, field))
                if third is not None and third == v:
                    r = v
                elif third is None or third != r:
                    self.differs.append((pic, field, 'reading', repr(v), repr(r)))
                    r = ('?', pic)                           # a third look has to decide
            else:
                r = v                                         # it keeps that the field is greyed out
            self.used.add((pic, field))
            v = r
        self.values[pic, field] = r is not None
        if isinstance(v, Unread):
            if (pic, field) not in self.unread:
                self.unread.append((pic, field))
            v = ('?', pic)
        out[where] = v

    def merge(self, old, new, pic, name, again=True):
        """Two pictures of the same place. again: the window was opened once more, so both count, and if they differ no value can
        agree with both: an error. Otherwise the later one is of the same opened window, and only what it shows new counts."""
        for f, (v, p, field) in new.items():
            if f not in old or isinstance(old[f][0], tuple) and again:
                old[f] = (v, p, field)
            elif not isinstance(v, tuple) and v != old[f][0] and not isinstance(old[f][0], (list, tuple)):
                if again:
                    self.error(pic, '%s, %s: another picture (%s) shows something else' % (name, f, old[f][1]))
                    old[f] = (['!', 'two pictures that count show different things'], p, field)
                else:
                    self.trouble(pic, '%s, %s: not as in %s, which was taken first and counts' % (name, f, old[f][1]))

    def windows(self):
        """Every window that was opened after the file was saved and opened again, in the order of the pictures: a dictionary with
        key, row, no, texts, pic, opening (the number of the opened window), table (what the record says)."""
        self.first = 'first_pictures' in self.rec
        again = self.rec.get('read_again') or []
        if self.first:
            return self.first_pictures(again)
        if not self.older:
            self.error(self.own, 'the record has no list first_pictures')
            return []
        out, k = [], 0
        add = lambda x, texts, pic, table=None, no=None: out.append(
            {'key': x[0] + '/' + str(x[1] or ''), 'row': x[2], 'no': no, 'texts': texts or {}, 'pic': pic, 'opening': len(out), 'table': table})
        looks = {}                                    # tick-*: the first picture of each look at a channel, before any key
        for x in self.rec.get('looks') or ():
            if x['sample'] == self.own and x['look'] == 'look':
                looks.setdefault(x['channel'], []).append('%s-look-%03d-0' % (self.own, x['number']))
        for i, x in enumerate(again):
            if x['row'] != 'table' and not (x['window'] == 'channel' and x['row'] in looks):
                add((x['window'], x['tab'], x['row']), x.get('texts'), '%s-%d' % (self.own, i), None, x.get('no'))
        for i, x in enumerate(self.rec.get('shown') or []):
            add((x['window'], x['tab'], x['row']), {}, x['picture'][:-4])
        for n, pics in looks.items():
            for p in pics:
                add(('channel', '', n), {}, p)
        for p in self.numbered(self.own + '-after-line-'):          # long-*
            add(('digital', '', int(p.rsplit('-', 1)[1])), {}, p)
        for p, kind in self.table_pictures():
            add(('table', kind, 'table'), {}, p, kind)
        return out

    def starts(self):
        """The numbers of the opened windows before which the CPS was started anew: "once-more" of "asked5-*", by the list of what was opened."""
        out, n = set(), 0
        for x in (self.rec.get('windows') or {}).get('opened_again') or ():
            if x[2] == 'the file opened once more':
                out.add(n)
            else:
                n += 1
        if len(out) != sum(isinstance(s, dict) and s['step'][0] == 'once-more' for s in self.rec.get('steps', [])):
            self.error(self.own, 'the record does not tell where the CPS was started once more')
        return out

    def first_pictures(self, again):
        """The pictures of the third plan: <sample>-first-<number>.png, taken at once. The list and the folder have to be the same."""
        out, entries, begin = [], self.rec.get('first_pictures'), self.own + '-first-'
        there = {p[:-4] for p in in_folder(os.path.join(self.source, 'pictures'), begin) if p.endswith('.png')}
        named, opened, opening = [], set(), -1
        starts, tabs = self.starts(), False                     # tabs: whether Optional Setting was opened since the start of the CPS
        if not isinstance(entries, list) or not entries:
            self.error(self.own, 'the list first_pictures is empty, or no list')
            entries = []
        for i, x in enumerate(entries):
            at = 'first_pictures, number %d' % (i + 1)
            if not isinstance(x, dict) or not all(isinstance(x.get(k), str) for k in ('picture', 'title', 'window', 'after')) or not (
                    type(x.get('row')) is int or x.get('row') == 'table'):
                self.error(self.own, at + ': has not what it should')
                continue
            pic = x['picture'].removesuffix('.png')
            if x['after'] == 'opened' or opening < 0:
                opening += 1
                tabs = tabs and opening not in starts
            tabs = tabs or x['window'] == 'optional'
            if not re.fullmatch(re.escape(begin) + r'\d+', pic) or not x['picture'].endswith('.png'):
                self.error(self.own, at + ': another kind of name')
                continue
            if pic in named:
                self.error(pic, 'named twice in first_pictures')
                continue
            named.append(pic)
            n = re.search(r'---(\d+)$', x['title'])
            if n and type(x['row']) is int and int(n[1]) != x['row']:
                self.error(pic, 'the title is that of another line than first_pictures says')
            name = re.search(r'---(VFO .*)$', x['title'])
            if x['window'] == 'channel' and (name and name[1]) != VFO_LINES.get(x['row']):
                self.error(pic, 'first_pictures has line %s of Channel, and its title does not have the name of that line' % x['row'])
            tab = x.get('tab') or ''
            place = x['window'], tab if isinstance(tab, str) else str(tab), x['row'], x.get('no')
            opened.add(place[:2] + (x['row'],))
            old = next((y for y in again if (y['window'], y['tab'] or '', y['row'], y.get('no')) == (x['window'], tab, x['row'], x.get('no'))), {})
            if pic not in there:
                self.error(pic, 'in first_pictures, but there is no such picture')
                continue
            out.append({'key': place[0] + '/' + place[1], 'row': x['row'], 'no': x.get('no'), 'texts': old.get('texts') or {}, 'pic': pic,
                        'opening': opening, 'metres': not tabs, 'table': TABS.get((x['window'], tab[0] if isinstance(tab, list) and tab else tab))})
        for p in sorted(there - set(named)):
            self.error(p, 'there is this picture, but first_pictures does not name it')
        numbers = [int(p[len(begin):]) for p in named]
        if numbers and sorted(set(numbers) | set(range(1, max(numbers) + 1))) != sorted(numbers):
            self.error(self.own, 'the numbers of the first pictures have a gap')
        if numbers != sorted(numbers):
            self.error(self.own, 'first_pictures is not in the order of the numbers')
        for y in list(again) + list(self.rec.get('shown') or ()):
            tab = y['tab'] or ''
            if y['row'] == 'table':                    # a table can be a tab of a window that was opened with another one
                if not any(o[0] == y['window'] for o in opened):
                    self.error(self.own, 'the window %s was opened again and has no first picture' % y['window'])
            elif (y['window'], str(tab), y['row']) not in opened:
                self.error(self.own, 'the window %s, line %s, was opened again and has no first picture' % ((y['window'] + ' ' + str(tab)).strip(), y['row']))
        for n in [int(r[0]) for r in self.exports.get('AMAir', [])] if not self.older else ():
            if ('am', '', n) not in opened:
                self.error(self.own, 'line %d of AM Air is in the export and has no first picture' % n)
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
        self.seen, self.tables, self.friends, self.pictures, self.fronts = {}, None, None, {}, {}
        self.metres = {}                                 # (window, line, field) -> [(radius, picture)] before Optional Setting was opened
        self.rows_of = {'decode': {}, 'keys': {}, 'state': {}}
        openings, known = {}, {}
        for w in self.windows():
            pic, key, row = w['pic'], w['key'], w['row']
            p = self.png(pic)
            if p is None:
                if w['table'] != 'other':
                    self.error(pic, 'the record names a picture that is not there: as if the window was not opened again')
                continue
            kind = kind_of(p[2])
            if key.startswith('friend/') or w['table'] == 'friends':
                self.read_friends(pic, p[2])
                continue
            if kind or w['table'] or row == 'table':
                self.read_table(pic, p[2], kind, w['table'], w['opening'])
                continue
            if key.startswith('optional/'):
                front = self.front(p)
                if key == 'optional/':                   # just opened, and no tab clicked: the picture says which one it shows
                    if isinstance(front, Unread):
                        self.error(pic, 'Optional Setting as it was opened: which tab is in front is not clear (%s)' % front)
                        continue
                    key = 'optional/' + front
                elif isinstance(front, Unread):
                    self.trouble(pic, 'which tab is in front is not clear (%s); the record says %s' % (front, key[9:]))
                elif 'optional/' + front != key:
                    self.error(pic, 'the tab %s is in front, and the record says %s' % (front, key[9:]))
                    continue
            if key == 'channel/' and (self.first or row in VFO_LINES):
                try:
                    name = title_name(self.font, p[2])
                except Unread as e:
                    name = e
                if row in VFO_LINES and isinstance(name, Unread):
                    self.error(pic, 'line %d of Channel: the name in the title is not clear (%s)' % (row, name))
                    continue
                if isinstance(name, Unread):
                    self.trouble(pic, 'the title is not clear (%s)' % name)
                elif name != VFO_LINES.get(row):
                    self.error(pic, 'the title has %s, and the record says line %s' % (name or 'a number', row))
                    continue
            if key not in self.font.windows:
                if self.first and w['key'].startswith('hotkey/'):
                    self.trouble(pic, 'a tab of the window Hot Key whose lines are all in an export: not read')
                else:
                    self.error(pic, 'a window that no open sample has: %s' % key)
                continue
            g = self.font.windows[key]
            texts, again = w['texts'], (hashlib.sha256(b''.join(p[2])).digest(), key, row if key in LISTS else None)
            if again in known and not self.readings and not texts:         # the same picture dot by dot
                v = dict(known[again])
            else:
                try:
                    v = window(self.font, p[2], p[:2], key, texts, names=self.box_names, likely=lambda f: self.cell_of(key, row, f))
                except Exception as e:                       # the whole window: people have to read it
                    v = {f: unread(e) for f in fields_of(self.font, key)}
                known[again] = dict(v)
            if key == '5tone/':
                row = self.put_number(pic, v)
            got = {}
            for f, x in v.items():
                box = g['boxes'].get(f[len(g['name']) + 2:])
                self.put(got, f, pic, f, x, texts.get(f[len(g['name']) + 2:]), self.box_names(f), box and box[2] - box[0], False, self.cell_of(key, row, f))
            if key == '5tone/':                         # the fields that are not of one of the 16 records
                once = {f: got.pop(f) for f in list(got) if f not in INFORMATION}
                self.place(openings, key, 0, once, pic, w['opening'])
            if row is None:                              # nobody knows yet which of the records it is
                continue
            if w.get('metres') and LISTS.get(key) == 'GPSRoaming':      # with Inch System the same box shows feet later
                for f in [f for f in got if f.endswith(': Radius')]:
                    self.metres.setdefault((key, row, f), []).append((got.pop(f), pic))
            if key == 'channel/':
                self.contact_button(pic, p[2], row)
            self.place(openings, key, row, got, pic, w['opening'])
        self.end_tables()

    def front(self, p):
        """The tab of Optional Setting that this picture shows in front, or Unread. Many of them are the same dot by dot."""
        h = hashlib.sha256(b''.join(p[2])).digest()
        if h not in self.fronts:
            try:
                self.fronts[h] = front_tab(self.font, p[2], p[:2])
            except Exception as e:
                self.fronts[h] = unread(e)
        return self.fronts[h]

    def place(self, openings, key, row, got, pic, opening):
        """The fields of one picture go to the others of the same window and line."""
        old = {f: (v, self.shown_in[key, row, f], f) for f, v in self.seen.get((key, row), {}).items()}
        self.merge(old, {f: (v, pic, f) for f, v in got.items()}, pic, '%s, line %s' % (key, row), openings.get((key, row)) != opening)
        openings[key, row] = opening
        self.seen[key, row] = {f: v for f, (v, _, _) in old.items()}
        self.shown_in.update({(key, row, f): p for f, (_, p, _) in old.items()})
        self.pictures.setdefault((key, row), pic)

    def contact_button(self, pic, R, row):
        """The button beside "Contact" has the name of the contact, or nothing. No field of the decoder has it, but it has to
        be what the export has: a channel can lose its contact by an edit of the other list."""
        r = self.line('Channel', row)
        if r is None or len(r) < 10:
            return
        if len(R) < 148 or len(R[0]) < 3 * 641:              # a damaged file: that is noted already
            return
        L = [R[y][3 * 456:3 * 641] for y in range(132, 148)]
        if any(b'\xa0' * 3 in q for q in L):                # greyed out, in letters that the reader doesn't know: only that there are some
            self.buttons.append((pic, r[9] or 'something', r[9]))
            return
        L = [q.translate(DIM) for q in L]
        try:
            if any(99 in q for q in L):
                raise Unread('colours')
            names = {x[2] for x in self.exports.get('ContactTalkGroups', []) if len(x) > 2}
            try:
                v = line(self.font, L, 'n', down=-1, names=names, likely=r[9])[0]
            except Unread:                          # the button cuts its text where the last letter ends, as chosen text is cut
                v = line(self.font, L, 's', down=-1, names=names, likely=r[9])[0]
        except Exception as e:
            v = unread(e)
        self.buttons.append((pic, None if isinstance(v, Unread) else v, r[9]))

    def line(self, name, row):
        """The line of an export with this number."""
        if name not in self.line_of:
            self.line_of[name] = {int(r[0]): r for r in self.exports.get(name, []) if r and r[0].isdigit()} if name != 'GPSRoaming' else {}
        return self.line_of[name].get(row)

    def cell_of(self, key, row, full):
        """The cell of the export behind a box that shows it as it is."""
        n, f = LISTS.get(key), full.split(': ', 1)[1]
        if 'underscore' in PROPOSALS and key == 'aprs/' and f in APRS and self.exports.get('APRS'):      # one line, which isn't in a list
            return self.exports['APRS'][0][APRS[f][0]] if APRS[f][1] is same else None
        rule = FIELDS[n][1].get(f) if n in FIELDS else None
        if rule and rule[1] is same and isinstance(rule[0], int):
            r = self.line(n, row)
            if r is not None and len(r) > rule[0]:
                return r[rule[0]]
        return None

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
                    self.error('%s-%s' % (self.own, x['tab']), 'the record names a table that has no picture')
        # pictures that the record doesn't name in "read_again"
        for name, kind in (('2tone-decode', 'decode'), ('keys', 'keys'), ('state', 'state')):
            out += [(p, kind) for p in self.numbered('%s-%s-' % (self.own, name)) if (p, kind) not in out]
        if self.exists(self.own + '-friends') and (self.own + '-friends', 'friends') not in out:
            out.append((self.own + '-friends', 'friends'))
        for p in self.numbered(self.own + '-table-')[k:]:
            self.error(p, 'a picture of a table that the record does not name')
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

    def read_table(self, pic, R, is_kind, kind, opening):
        """A picture of a table inside a window. Its content says which one it is."""
        X = self.exports
        number = lambda n: [r for r in X.get(n, []) if r and r[0].isdigit()]
        state = {int(r[0]): r[1] for r in number('HotKey_State')}
        rows = {int(r[0]): {'Call Object': r[4]} for r in number('HotKey_HotKey') if len(r) > 4}
        names = self.names_of('ContactTalkGroups', 'PrefabricatedSMS') | set(state.values()) | {'QuickCall %d' % i for i in range(1, 5)}
        if is_kind and is_kind != kind:
            if kind and kind != 'other':
                self.trouble(pic, 'shows the table %s, not %s as the record says' % (is_kind, kind))
            kind = is_kind
        if kind not in self.rows_of:
            if kind != 'other':
                self.error(pic, 'a table that no open sample has')
            return                                      # "other": a table whose lines are all in an export
        try:
            if is_kind != kind:
                raise Unread('another table')
            t = decode_table(self.font, R) if kind == 'decode' else state_table(self.font, R, state) if kind == 'state' \
                else hotkey_table(self.font, R, names - {''}, rows)
        except Exception as e:                      # people have to read it; what isn't in the picture they mark so
            fields, last = LINES[kind]
            t = {n: {f: unread(e) for f in fields} for n in range(1, last + 1)}
        for n, row in t.items():
            now = {}
            for f, x in row.items():
                name = 'line %d, %s' % (n, f)
                width = WIDTHS.get(f)
                if f in ('Hot Key: Call Object', 'Hot Key: Content'):
                    self.put(now, f, pic, name, x, None, names, width, True, rows.get(n, {}).get(f[9:]))
                else:
                    self.put(now, f, pic, name, x, None, (), width)
            had = self.rows_of[kind].setdefault(n, [{}, opening])
            self.merge(had[0], {f: (v, pic, 'line %d, %s' % (n, f)) for f, v in now.items()}, pic, 'line %d' % n, had[1] != opening)
            had[1] = opening

    def end_tables(self):
        plain = {k: {n: {f: v for f, (v, _, _) in row.items()} for n, (row, _) in t.items() if row} for k, t in self.rows_of.items()}
        if plain['decode']:
            self.tables = plain['decode']
            self.shown_in.update({('2tone/decode', n, f): p for n, (row, _) in self.rows_of['decode'].items() for f, (_, p, _) in row.items()})
        for tab in ('keys', 'state'):
            for n, row in plain[tab].items():
                self.seen['hotkey/' + tab, n] = row
                got = self.rows_of[tab][n][0]
                self.pictures['hotkey/' + tab, n] = next(iter(got.values()))[1]
                self.shown_in.update({('hotkey/' + tab, n, f): p for f, (_, p, _) in got.items()})

    def read_friends(self, pic, R):
        """[line in the list of contacts, name, DMR ID, call sign] of every friend."""
        if self.friends is not None:
            self.trouble(pic, 'the window of the friends was shown before; the first picture counts')
            return
        try:
            rows = friend_table(self.font, R)
        except Exception as e:
            rows = [[unread(e)] * 4 for _ in range(22)]
        self.friends = []
        for k, row in enumerate(rows):
            got = {}
            for i, f in enumerate(FRIEND_CELLS):
                self.put(got, i, pic, 'line %d, Friend List: %s' % (k + 1, f), row[i])
            if any(v != '' for v in got.values()):           # a line that is empty in all four places is no friend
                self.friends.append([got.get(i, ('?', pic)) for i in range(4)])
        for k in range(len(rows), 22):                # the rest of the list is empty: that has to be seen too
            for f in FRIEND_CELLS:
                self.put({}, 0, pic, 'line %d, Friend List: %s' % (k + 1, f), '')
        contacts = self.exports.get('DigitalContactList')
        for f in self.friends if contacts is not None else ():
            r = self.line('DigitalContactList', int(f[0])) if isinstance(f[0], str) and f[0].isdigit() else None
            if not any(isinstance(v, tuple) for v in f) and (r is None or [r[3], r[1], r[2]] != f[1:] and [r[3].strip(' '), r[1], r[2].strip(' ')] != f[1:]):
                self.trouble(pic, 'a friend is not the contact that the export has on this line')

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
            self.error(pic, 'no number of the 5Tone record: the picture is not used')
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
        elif k[0] == 'lines':
            lists.add(k[1])
        elif k[0] in ('look', 'after', 'reopen', 'restart', 'last', 'open', 'again'):
            pass
        elif k[0] in ('long', 'long-line'):
            lists.add('DigitalContactList')
        elif k[0] == 'long-friend':
            other.add('friend')
        elif k[0] in ('tick', 'ok'):
            lists.add('Channel')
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
            other.add('program')                    # it can change anything
            if k[0] not in PROGRAM:
                other.add('unknown step ' + str(k[0]))
    return win, lists, other


PROGRAM = ('band', 'options', 'mode', 'extended', 'operation', 'default-channel', 'new', 'model')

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


def number_of(name, row, k):
    return k + 1 if name in ('GPSRoaming', 'APRS') else int(row[0])


# A rule says what a window shows that wasn't opened again. Every rule is told in cases, and every value has its case. A case is
# only used if two pictures of open samples show it at least, and none shows something else: that is counted, and kept in anytone-rdt-d578uv-expect-rules.json.
# Where nothing shows it, the value is ['!', case]: the plan has no source for it and no reason to leave it out.
RULES_FILE = os.path.join(HERE, 'anytone-rdt-d578uv-expect-rules.json')
LEARN = [False]                                        # --learn: every case is used, to count the pictures that show it
SHOWN = {}                                             # (field, case) -> number of pictures
VFO_SHOWN = {}                                         # field -> pictures of lines 4001 and 4002 that show what the rule for other channels says


def shown_rules(path=None):
    SHOWN.clear()
    VFO_SHOWN.clear()
    path = path or RULES_FILE
    if os.path.exists(path):
        # lines 4001 and 4002: two different values at least for the field itself, and no picture against it
        VFO_SHOWN.update({f: x['pictures'] for f, x in load(path).get('lines 4001 and 4002', {}).items() if x['values'] > 1 and not x['against']})
        SHOWN.update({(f, c): n for f, L in load(path)['cases'].items() for c, (n, against, _) in L.items() if n > 1 and not against})


def by_rule(f, v, case):
    """(value, case) if open pictures show this case"""
    if isinstance(v, list):
        return v, case
    return (v, case) if LEARN[0] or SHOWN.get((f, case)) else (['!', case], case)


def numbered(n, lines, empty='a line that is not there: the first line'):
    """A box with the numbers of the lines that are there: the number, or the first one if it isn't there."""
    if lines is None:
        return ['!', 'the list that the box shows a line of is not known'], 'the list that the box shows a line of is not known'
    if not lines:
        return '', 'the list is empty: nothing'
    case = 'a line that is there'
    if n not in lines:
        case = '0: the first line' if n == 0 else empty
        n = min(lines)
    return {'text': str(n), 'lines': [n]}, case


class Named:
    """The lines that boxes of other windows name."""

    def __init__(self, sam, decode, hidden=frozenset()):
        X = sam.exports
        at = lambda n: [int(r[0]) for r in X[n]] if n in X else None              # None: no such export
        texts = lambda n: {int(r[0]): r[1] for r in X[n]} if n in X else None
        self.dtmf, self.two, self.five = at('DTMFEncode'), at('2ToneEncode'), at('5ToneEncode')
        self.decode, self.hidden = decode, hidden  # lines of the table 2Tone decode, or None; those of which nothing is known
        self.zones, self.sms, self.state = texts('Zone'), texts('PrefabricatedSMS'), texts('HotKey_State')
        self.radio, self.types = at('RadioIDList'), None if 'ContactTalkGroups' not in X else {}
        for r in X.get('ContactTalkGroups', []):                # name -> the call types of the contacts that have it
            self.types.setdefault(r[2], set()).add({'Private Call': 'Person Call'}.get(r[3], r[3]))      # in the words of Hot Key
        # the lines of both lists of contacts with the number 16777215, and the type of each; None: no such export
        big = lambda n, c: {r[0]: r[c] for r in X[n] if r[1] == ALL_CALL} if n in X else None
        self.big, self.big_digital = big('ContactTalkGroups', 3), big('DigitalContactList', 8) or {}
        self.as_group = set()                                   # names of contacts that are an All Call of this kind
        for r in X.get('ContactTalkGroups', []):
            if r[3] == 'All Call' and all_call_case('ContactTalkGroups', r, self):
                self.as_group.add(r[2])
        self.channels = {(r[1], r[2]) for r in X.get('Channel', [])}
        # whether the first member of a zone has the lowest number of all; left out where a member can be more than one line
        self.first_lowest = {}
        for k, m in member_lines(sam, 'Zone').items() if any(r[8] == '' and r[2] for r in X.get('Zone', [])) else ():
            m = [q for q in m.get('lines', ()) if q]
            if m and all(len(q) == 1 for q in m):
                self.first_lowest[k] = m[0][0] == min(q[0] for q in m)

    def lines(self, f, text):
        """Which line a text of a picture names."""
        if text and f in ('Channel: DTMF ID', 'Channel: 2Tone ID', 'Channel: 5Tone ID', 'Channel: R5toneBot', 'Channel: R5ToneEot',
                          'Channel: 2TONE Decode') and text.isdigit():
            return {'text': text, 'lines': [int(text)]}
        if text and f in ('GPS Roaming: Zone', 'GPS Roaming, tab ddd.ddddd: Zone'):
            return {'text': text, 'lines': [k for k, v in self.zones.items() if v == text] if self.zones is not None else None}
        return text


ANALOG, DIGITAL = 'A-Analog', 'D-Digital'


def squelch(r, signal):
    """Squelch Mode: as in the export if the window has what it needs, otherwise Carrier (third plan). The tone is that of
    CTCSS/DCS Decode, but with Reverse On that of CTCSS/DCS Encode."""
    mode, reverse = r[14], r[25] in ('On', '1')
    tone, sign = r[8 if reverse else 7] != 'Off', signal != 'Off'
    needs = {'Carrier': True, 'CTCSS/DCS': tone, 'Optional Signal': sign, 'CTC/DCS&Optional Signal': tone and sign,
             'CTC/DCS|Optional Signal': tone and sign}[mode]
    word = lambda v: 'with' if v else 'without'
    return mode if needs else 'Carrier', '%s, %s, %s a tone in %s, %s a signal' % (
        r[4], mode, word(tone), 'Encode (Reverse On)' if reverse else 'Decode (Reverse Off)', word(sign))


def by_window(name, r, N, rows, inches):
    """{field: (value, case)} of the fields that can show something else than the cell."""
    d = {}
    if name == 'Channel':
        kind = r[4]
        around, reverse = 'On' if r[31] in ('On', '1') else 'Off', 'On' if r[25] in ('On', '1') else 'Off'
        d['Talk Around(Simplex)'] = (around, reverse) == ('On', 'Off'), 'Talk Around(Simplex) %s, Reverse %s' % (around, reverse)
        d['Band Width'] = (r[6], kind) if kind == ANALOG else ('12.5K', kind + ', ' + r[6])
        signal = r[15] if kind in (ANALOG, DIGITAL) else 'Off'
        d['Optional Signal'] = signal, kind + (', ' + r[15] if kind not in (ANALOG, DIGITAL) else '')
        d['Squelch Mode'] = squelch(r, signal)
        d['Color Code'] = ('0', '15 with DMR MODE ' + r[45]) if r[20] == '15' and r[45] in ('2', '3') else (r[20], CELL)
        for f, c, lines in (('DTMF ID', 16, N.dtmf), ('2Tone ID', 17, N.two), ('5Tone ID', 18, N.five)):
            d[f] = numbered(int(r[c]), lines)
        for f, c in (('R5toneBot', 47), ('R5ToneEot', 48)):
            n = int(r[c])                          # counted from 0; 100: customize
            d[f] = ('customize', '100') if n == 100 else ('customize', 'the list is empty: customize' if n == 0 else 'the list is empty, and another number than 0') if N.five == [] else numbered(n + 1, N.five, 'an empty line: the first line that has a code')
        n, known = int(r[34]), N.decode
        if known is not None and n not in known and N.hidden and (n in N.hidden or not known or min(N.hidden) < min(known)):
            known = None                           # it depends on a line of which nothing is known
        d['2TONE Decode'] = numbered(n, known)
        d['DMR MODE'] = ({('0', 'On'): 'DMO/simplex', ('0', 'Off'): 'Repeater'}.get((r[45], r[36])) or {
            '1': 'Repeater', '2': 'DCDM/Double Slot', '3': 'DCDM TS split'}[r[45]], '%s with Simplex %s' % (r[45], r[36]))
        if r[12] == '' and N.radio:
            d['Radio ID'] = ['!', NO_RADIO], NO_RADIO
    elif name == 'ContactTalkGroups':
        if r[3] == 'All Call' and r[1] != ALL_CALL:
            d['TG/DMR ID'] = ['!', OTHER_NUMBER], OTHER_NUMBER
        case = all_call_case(name, r, N) if r[3] == 'All Call' else None
        if case:
            d['Call Type'] = d['TG/DMR ID'] = ['!', case], case
        d['Call Alert'] = (r[4], CELL) if r[3] == 'Private Call' or r[4] == 'None' else ('None', '%s, %s' % (r[3], r[4]))
    elif name == 'DigitalContactList':
        if r[8] != 'Private Call' and r[9] != 'None':
            d['Call Alert'] = 'None', '%s, %s' % (r[8], r[9])
        if r[8] == 'All Call' and r[1] != ALL_CALL:
            d['TG/DMR ID'] = ['!', OTHER_NUMBER], OTHER_NUMBER
        if r[8] == 'All Call' and behind_a_gap(r[0], rows):
            # for the two older plans one sample, edited-02, shows such a contact, as another one than the export. The missing line isn't the reason,
            # see all_call_case(), and with it the pictures of the later samples agree; but neither plan has a rule for it
            d['Call Type'] = d['TG/DMR ID'] = ['!', GAP_CASE], GAP_CASE
        case = all_call_case(name, r, N) if r[8] == 'All Call' else None
        if case:
            d['Call Type'] = d['TG/DMR ID'] = ['!', case], case
    elif name == 'Zone' and r[8] == '' and r[2]:
        first = {n for n, f in N.channels if (r[2] == n or r[2].startswith(n + '|')) and f == r[3].split('|')[0]}
        case = 'an empty cell: the first member'
        d['B Channel'] = (next(iter(first)) if len(first) == 1 else ['!', case]), case
        if N.first_lowest.get(r[0]) is False:
            case += ', which has not the lowest number'
            d['B Channel'] = d['B Channel'][0], case
    elif name == 'GPSRoaming':
        k = int(r[1]) + 1                          # the export counts the lines from 0
        d['Zone'] = (['!', 'the zones are not known'], 'the zones are not known') if N.zones is None else (
            {'text': N.zones[k], 'lines': [k]}, 'a zone that is there') if k in N.zones else ('', 'a zone that is not there: nothing')
        d['Radius'] = (['!', 'the Distance Unit is not known'], 'the Distance Unit is not known') if inches is None else (
            feet(r[10]) if inches else (r[10], 'metres'))
    elif name == 'HotKey_HotKey':
        call = r[8] in ('Group Call', 'Person Call', 'All Call')
        d['Digi Call Type'] = ('Off', r[8] + ' without a Call Object') if call and r[4] == 'Off' else (r[8], CELL)
        if call and r[4] != 'Off' and N.types is not None and N.types.get(r[4]) != {r[8]}:
            d['Digi Call Type'] = ['!', OTHER_TYPE], OTHER_TYPE
        elif call and r[4] in N.as_group:                       # no picture shows a key with such a contact
            d['Digi Call Type'] = ['!', AS_GROUP], AS_GROUP
        texts = {'Hot Text': N.sms, 'State Information': N.state}.get(r[8], {})
        d['Content'] = ('Off', '0') if r[9] == '0' else (
            (texts or {}).get(int(r[9]), ['!', 'a line that is not there']), r[8] if int(r[9]) in (texts or {}) else 'a line that is not there')
    return d


GAP_CASE = 'All Call, and a line in front is missing'
# Here the cell of the export isn't what the window shows: pictures of "asked4-*" and "asked5-*" show something else. Neither older plan has a rule for it.
ALL_CALL = '16777215'
OTHER_NUMBER = 'All Call, and the cell has another number than 16777215'
# Pictures of "late-*" and "allcall-*": the window has Group Call then, and the number of the export, or nothing for 16777215. No plan that holds has a rule for it.
AS_GROUP = 'All Call, and Contact/Talk Groups has one with 16777215 on a line with another number'
NUMBER_ELSEWHERE = 'All Call, and the number 16777215 is on another line in a way that no picture shows'
# "_" can't be seen in these two boxes, and neither can a tab: pictures of them are empty. What is to be compared then is for plan 4 to say (question 24).
# So a window that nobody opened has no source. Of one that was opened the older plans name the copied text in the record as the source, which has "_",
# and where the third plan holds, what two readings say counts, as it stands.
NOT_TO_BE_SEEN = 'the cell has a letter that this box does not show'
NO_RADIO = 'an empty cell, though the list has radio IDs'
OTHER_TYPE = 'Call Object is empty, or a contact of another type than the cell'
NO_MEMBER = 'the cell names a channel that is none of the members'
IN_METRES = 'metres, with Inch System: no tab of Optional Setting was opened since the start of the CPS'


def all_call_case(name, r, N):
    """Why the cells don't tell what the window shows for this All Call, or None. An All Call shows as Group Call if Contact/Talk Groups has an All
    Call with 16777215 on a line with another number. No picture shows one if it is a contact of another type that has this number there, if more
    than one line has it, if only another line of the Digital Contact List has it, or if nothing is known about Contact/Talk Groups."""
    if N.big is None:
        return NUMBER_ELSEWHERE
    other = {k: t for k, t in N.big.items() if k != r[0]}
    if other:
        return AS_GROUP if list(other.values()) == ['All Call'] and len(N.big) == 1 else NUMBER_ELSEWHERE
    return NUMBER_ELSEWHERE if name == 'DigitalContactList' and not N.big and any(k != r[0] for k in N.big_digital) else None


def behind_a_gap(number, rows):
    """Whether the export lacks a line with a smaller number."""
    return sum(int(r[0]) < int(number) for r in rows) < int(number) - 1


def feet(m):
    """Metres as the window shows them with Inch System: 1000 is 3281. The pictures allow a foot of 0.3048 m and the usual
    figures 3.28084 and 3.2808398 (and none shorter). Where they give different numbers nothing shows which one the CPS has."""
    if not (m.isascii() and m.isdigit()):
        raise ValueError(m)
    exact, usual, cut_off = (int(m) * 20000 + 3048) // 6096, (int(m) * 656168 + 100000) // 200000, (int(m) * 65616796 + 10000000) // 20000000
    same_number = exact == usual == cut_off
    case = 'feet' if same_number else 'feet, and 0.3048 m to a foot and the figures 3.28084 and 3.2808398 give different numbers'
    return (str(exact) if same_number else ['!', case]), case


class Derived:
    """What the windows show for the lines of an exported list, as far as the rules tell it from the export.
    A field is either the text of a column, or has a value for each line; lines with a case of their own are in "other"."""

    def __init__(self, name, rows, choices, inches, named):
        first, fields = FIELDS[name]
        self.name, self.inches = name, inches
        self.fields = {first + ': ' + f: rule for f, rule in fields.items()}
        if name == 'GPSRoaming':
            self.fields.update({'GPS Roaming, tab ddd.ddddd: ' + f: rule for f, rule in DEGREES.items()})
            self.fields['GPS Roaming: Radius'] = 10, same
        self.at = {number_of(name, r, k): k for k, r in enumerate(rows)}
        self.spec, self.other, own = {}, {}, set()
        self.vfo = {}                                  # lines 4001 and 4002 of Channel: what the rule for other channels says
        for f, (cols, how) in self.fields.items():
            seen = LEARN[0] or SHOWN.get((f, CELL))
            if how is same:
                self.spec[f] = {'cell': cols}
            else:
                self.spec[f] = {'values': [self.safe(cols, how, r, f, choices) for r in rows]}
            for k, r in enumerate(rows) if not seen and f.split(': ', 1)[1] not in OWN.get(name, ()) else ():
                self.set(r, k, f, (['!', CELL], CELL))
        if name in OWN:
            for k, r in enumerate(rows):
                if name == 'DigitalContactList' and r[8] == 'Private Call':
                    continue
                try:
                    d = by_window(name, r, named, rows, inches)
                except (ValueError, IndexError, KeyError):          # a cell that no open sample has: its own rules can't be used
                    d = {f: (['!', 'a text that no open sample has'], 'a text that no open sample has') for f in OWN[name]}
                for f, (v, case) in d.items():
                    f = first + ': ' + f
                    self.set(r, k, f, by_rule(f, v, case))
        for k, r in enumerate(rows) if name == 'Zone' else ():       # pictures show the first member there, and not the channel of the cell
            if r[8] != '' and tuple(r[8:11]) not in set(zip(*(r[c].split('|') for c in (2, 3, 4)))):
                self.set(r, k, first + ': B Channel', (['!', NO_MEMBER], NO_MEMBER))
        for f, c in NAMES_NONE.get(name, {}).items():           # no open picture shows an empty box there: some show another channel, or Off
            for k, r in enumerate(rows):
                if r[c] == '':
                    self.set(r, k, first + ': ' + f, (['!', NONE_CASE], NONE_CASE))
        for k in range(max(0, len(rows) - 2), len(rows)) if name == 'Channel' else ():        # the last two lines, if they are the VFO
            if rows[k][0] in ('4001', '4002'):
                n = int(rows[k][0])
                self.vfo[n] = {f: self.get(n, f, rows) for f in self.fields}
                self.other[str(n)] = {f: [v, VFO_RULE] if f in VFO_SHOWN and not isinstance(v, list) else [['!', VFO_CASE], VFO_CASE] for f, (v, _) in self.vfo[n].items()}

    @staticmethod
    def safe(cols, how, r, f, choices):
        try:
            return convert((cols, how), r, f, choices)
        except (ValueError, KeyError, IndexError):
            return ['!', 'a text that no open sample has']

    def set(self, r, k, f, vc):
        n = str(number_of(self.name, r, k))
        s = self.spec[f]
        if vc[1] == CELL and vc[0] == (r[s['cell']] if 'cell' in s else s['values'][k]):
            return
        self.other.setdefault(n, {})[f] = list(vc)

    def get(self, n, f, rows):
        """(value, case) of a line, or None"""
        k = self.at.get(n)
        if k is None:
            return None
        o = self.other.get(str(n), {}).get(f)
        if o:
            return tuple(o)
        s = self.spec[f]
        v = rows[k][s['cell']] if 'cell' in s else s['values'][k]
        return v, CELL if not isinstance(v, list) else v[1]

    def form(self):
        return {'fields': self.spec, 'other': self.other}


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
        if 'missing-member' in PROPOSALS and name == 'ReceiveGroupCallList' and r[2] == '' and r[3] == '-1':
            parts = [[''], ['-1']]                        # one member, which isn't there any more: every such member is an empty name and -1
            sam.propose('missing-member', '', '%s, line %s: members' % (name, r[0]))
        elif 'missing-member' in PROPOSALS and not any(parts):        # no member, or one that isn't there any more: the cells are the same
            out[r[0]] = {'number': None}
            sam.propose('missing-member', '', '%s, line %s: members' % (name, r[0]))
            continue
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
                out[key, k[3]] = now[-1].zfill(ZFILL.get(full, 0)) if now else ['-', '4', 'key']     # confirmed with an empty box: the CPS shows no key
    return out


def expected(sam, base):
    """Everything that is expected of one sample. base: what untouched() found out about the baselines."""
    font, ch = sam.font, sam.font.choices
    b = base_name(sam.rec)
    ground = base[b]
    win, lists, other = touched(sam)
    X = sam.exports
    out = {'sample': sam.name, 'base': b, 'exports': {}, 'fields': {}, 'told': {}, 'pictured': {}, 'untouched': {}, 'lines': {}, 'told_lines': {},
           'hidden': {}, 'members': {}, 'gone': [], 'texts': {}, 'window_export': [], 'compared': {}, 'first': sam.first, 'by_rule': [], 'vfo': [], 'metres': [], 'inch_by_record': False}
    if sam.name == sam.own:
        out['sha256'], out['bytes'] = sam.rec['sha256'], sam.rec['size']
    rows = {n: table(r) for n, r in X.items()}
    changed = {n for n in X if ground['exports'].get(n) != rows[n][0]} | {n for n in EXPORTS if n not in X}
    out['no_export'] = [n for n in EXPORTS if n not in X]
    for n in out['no_export']:
        sam.error(sam.name, 'no export of the list ' + n)
    for t in sorted(other):
        if t.startswith('unknown step '):
            sam.error(sam.name, 'the record has a step that the rules do not know: ' + t[13:])
    seen = sam.seen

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
        sam.error(sam.name, 'the record has no title of the main window')
        out['range'] = ['!', 'no title of the main window']

    # fields that are there once
    def set_by_steps(f, key):
        hit = {g for (k, _), v in win.items() if k == key for g in v}
        return f[len(font.windows[key]['name']) + 2:] in hit or bool(CHANGED_BY.get(f, set()) & hit)

    def reason(f, key):
        """What is expected without a picture of this window: the value of the baseline, or reason 1"""
        v = ground['fields'].get(f)
        if 'program' in other or f in ground['survey'] or set_by_steps(f, key) or NEEDS.get(f, set()) & changed or v is None:
            return ['-', '1']
        return v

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
            if f in got:
                F[f] = ['-', '3'] if isinstance(got[f], Blank) and not (key == 'aprs/' and f[6:] in APRS) else got[f]
            else:
                F[f] = reason(f, key)
                if not isinstance(F[f], list):
                    out['told'][f] = UNTOUCHED
    if X.get('APRS'):
        r = X['APRS'][0]
        for f, rule in APRS.items():
            f = 'APRS: ' + f
            try:
                v, case = by_rule(f, convert(rule, r, f, ch), CELL)
            except (ValueError, KeyError, IndexError):
                v = ['!', 'a text that no open sample has']
            w = got_once(seen, 'aprs/', f)
            if w is None and f in HIDES_LOW and isinstance(v, str) and any(c == '_' or c < ' ' for c in v) and 'underscore' not in PROPOSALS:
                out['told'].pop(f, None)
                v = ['!', NOT_TO_BE_SEEN]                       # a window that nobody opened; of one that was opened the record has the text of the box
            elif w is not None and not isinstance(w, tuple):
                v = judge(sam, out, where_shown(sam, 'aprs/', 1, f), f, w, v, CELL)
                out['told'].pop(f, None)
            else:
                out['told'][f] = CELL
                v = w if isinstance(w, tuple) else v
            F[f] = v
    against_untouched(sam, ground, win, lists, other, changed, reason, out)
    for f, (l, c) in SHOWS.items():
        v = F.get(f)
        if isinstance(v, str) and v not in NO_LINE:
            at = [int(r[0]) for r in X[l] if shown_as(l, c, r) == v] if l in X else None
            F[f] = {'text': v, 'lines': at}
    out['fields'] = F

    out['lines']['2Tone decode'] = decode_lines(sam, ground, other, band, out)
    dec = out['lines']['2Tone decode']
    named = Named(sam, [int(k) for k in dec] if isinstance(dec, dict) else None, {int(k) for k in out['hidden'].get('2Tone decode', ())})

    # lists that are exported: what the windows show by the rules, and what the pictures show
    unit = F.get('GPS/Ranging: Distance Unit')
    inches = {'Inch System': True, 'Metric': False}.get(unit) if isinstance(unit, str) else None
    for n, r in X.items():
        if n in EMPTY_EXPORT:
            if r:
                sam.error(sam.name, 'the export %s has lines, which it never had; they are not compared' % n)
            continue
        out['exports'][n] = rows[n][0]
        out['texts'][rows[n][0]] = rows[n][1]
        if n in FIELDS:
            d = Derived(n, r, ch, inches, named)
            compare_windows(sam, n, d, out, named)
            if n == 'GPSRoaming':
                in_metres(sam, d, out)
                out['inch_by_record'] = d.inches is None and inch_system(sam, None)     # no picture of the unit: a step confirmed it
            count_told(out, n, d, r)
            t = table(d.form())
            out['texts'][t[0]] = t[1]
            out['derived_' + n] = t[0]
        if n in MEMBERS:
            t = table(member_lines(sam, n))
            out['texts'][t[0]] = t[1]
            out['members'][n] = t[0]
    # their fields that only the window has
    for n, names in WINDOW_ONLY.items():
        L, P = {}, out['pictured'].setdefault(n, {})
        key = WINDOW_OF[n]
        before = {int(r[0]): r for r in ground['rows'].get(n, [])}
        have = {int(r[0]) for r in X.get(n, [])}
        edited_am = any(s['step'][0] in ('edit', 'menu', 'far') and s['step'][1] == 'AM Air' or s['step'][:2] == ['lines', 'AMAir'] for s in sam.steps)
        for r in X.get(n, []):
            k = int(r[0])
            got = seen.get((key, k), {})
            row = {}
            for f in names:
                if n == 'AMAir':
                    # the export has the name of another line behind a missing one, and a byte that is no text: the window is the judge
                    v = by_rule(f, r[3].split('\0')[0], AM_CASE)[0] if not edited_am and all(i in have for i in range(1, k)) else ['-', '1']
                    if isinstance(got.get(f), tuple):
                        P.setdefault(str(k), {})[f] = got[f]
                    elif f in got:
                        P.setdefault(str(k), {})[f] = judge(sam, out, where_shown(sam, key, k, f), f, got[f], v, AM_CASE)
                    else:
                        row[f] = [v, AM_CASE]
                elif f in got:
                    P.setdefault(str(k), {})[f] = ['-', '3'] if isinstance(got[f], Blank) else got[f]
                elif n not in lists and 'program' not in other and before.get(k) == r and (key, k) not in win \
                        and ground['lines'].get('%s%d' % (key, k), {}).get(f) is not None and not (
                            f in ('Channel: ARC4 Encryption Code', 'Channel: AES Digital Encryption') and any(w[0] in ('aes/', 'arc4/') for w in win)):
                    row[f] = [ground['lines']['%s%d' % (key, k)][f], UNTOUCHED]
            if row:
                L[str(k)] = row
        out['untouched'][n] = L

    # lists without an export
    keys = typed(sam, ground['typed'] if ground.get('typed') else {})
    for key, n in NO_EXPORT.items():
        L = out['lines'][n] = {}
        g = font.windows[key]
        for (k, row), text in sorted((x for x in keys.items() if x[0][0] == key), key=lambda x: x[0][1]):
            got = seen.get((k, row)) or ground['lines'].get('%s%d' % (k, row), {})
            d = {g['name'] + ': ' + TYPED[key]: text}
            told = {}
            for f in g['boxes']:
                full = g['name'] + ': ' + f
                if f != TYPED[key]:
                    d[full] = got.get(full, ['-', '1'])
                    if not seen.get((k, row)) and not isinstance(d[full], list):
                        told[full] = UNTOUCHED
            L[str(row)] = d
            if told:
                out['told_lines'].setdefault(n, {})[str(row)] = told
        if band and ground['typed'] and b == 'filled':          # a new mode clears a codeplug; no picture shows these lists then
            out['lines'][n] = ['-', '1']

    # fields that show the number on a line of such a list
    for f, (n, number) in NUMBERED.items():
        at = {} if isinstance(out['lines'][n], dict) else None
        for k, d in (out['lines'][n].items() if at is not None else ()):
            if not isinstance(d[number], str):
                at = None
                break
            at.setdefault(d[number], []).append(int(k))
        for line_of, told in [(q, False) for q in out['pictured']['Channel'].values()] + [(q, True) for q in out['untouched']['Channel'].values()]:
            v = line_of.get(f)
            v = v[0] if told and v is not None else v
            if isinstance(v, str):
                if at is None:
                    v = {'text': v, 'lines': None}
                else:
                    v = {'text': v, 'lines': ([None] if v == 'Off' and v in at else []) + at.get(v, []), 'gone': v != 'Off' and v not in at}
                line_of[f] = [v, UNTOUCHED] if told else v
    v = out['fields'].get('Alarm Setting: Analog Emergency ID')
    if isinstance(v, str) and v.isdigit():
        out['fields']['Alarm Setting: Analog Emergency ID'] = {'text': v, 'lines': [int(v)]}

    # 5Tone: 16 records, one at a time in the window
    L = out['lines']['5Tone information'] = {}
    used = set()
    for s in sam.steps:
        k = s['step']
        if k[0] == 'window' and k[1] == '5tone':
            at = 1                                          # the window opens with the first record; the box chooses another one
            for e in s.get('entered', []):
                if e[0] == 'Information ID NO.':
                    at = int(e[1]) if isinstance(e[1], str) and e[1].isdigit() else e[1][0] + 1 if isinstance(e[1], list) else 0
                used.add(at)
    for k in range(1, 17):
        got = {f: v for f, v in seen.get(('5tone/', k), {}).items() if f in INFORMATION}
        if got:
            L[str(k)] = got
        elif k in used:
            L[str(k)] = {f: ['-', '1'] for f in INFORMATION}
        else:
            L[str(k)] = {f: ground['information'][f] for f in INFORMATION}
            out['told_lines'].setdefault('5Tone information', {})[str(k)] = {f: UNTOUCHED for f in INFORMATION}

    # friends
    if sam.friends is not None:
        out['friends'] = sam.friends
    elif 'friend' in other or 'program' in other or 'DigitalContactList' in changed and ground['friends']:
        out['friends'] = ['-', '1']
    else:
        out['friends'], out['told']['Friend List'] = ground['friends'], UNTOUCHED
    for pic, v, cell in sam.buttons:                     # the button with the contact of a channel: only the export's cell is compared with a decoder
        n = out['compared'].setdefault('Channel: Contact', {}).setdefault(CELL, [0, 0, pic])
        n[0] += v == cell
        if v is None:
            sam.trouble(pic, 'the name on the button beside Contact cannot be read')
        elif v != cell:
            n[1] += 1
            out['window_export'].append((pic, 'Channel: Contact', v, cell, 'picture'))
    evidence(sam, ground, out)
    single = collections.Counter((f, case) for f, case in out['told'].items() if not isinstance(out['fields'].get(f), list))
    for n, L in out['untouched'].items():
        single.update((f, case) for row in L.values() for f, (v, case) in row.items() if not isinstance(v, list))
    for L in out['told_lines'].values():
        single.update((f, case) for row in L.values() for f, case in row.items())
    out['by_rule'] += [(f, case, n) for (f, case), n in single.items()]
    return out


def got_once(seen, key, f):
    for (k, _), v in seen.items():
        if k == key and f in v:
            return v[f]
    return None


def shown_as(l, c, r):
    return r[c]


HIDDEN = 'a line that was set, and that no picture that counts shows'


def decode_steps(sam):
    """The lines of 2Tone, Decode that a sample set, by its record; None if the record has no numbers of lines."""
    out = set()
    for s in sam.steps:
        k, now = s['step'], set()
        if k[0] == 'table' and k[1] == '2tone-decode':
            out |= {c[0] for c in list(k[2]) + list(s.get('cells') or ())}
        elif k[0] == 'cells' and k[1] == '2tone' and k[2] == [320, 44]:        # clicks, by their place in the window
            for _, y, *_ in k[3]:
                n, rest = divmod(y - 103, 19)
                if rest or not 0 <= n < 12 or out:                             # another place, or the table can have moved
                    return None
                now.add(n + 1)
            out |= now
    return out


def decode_lines(sam, ground, other, band, out):
    """2Tone decode: the filled ones of its 16 lines"""
    full = dict(ground['decode'])
    if sam.tables is not None:
        by_steps, last = decode_steps(sam), LINES['decode'][1]
        cleared = band and ground['decode']                  # another frequency mode clears the filled codeplug
        for k in range(1, last + 1):
            if k in sam.tables:                              # what the picture shows; a line that nobody set is as in the baseline
                if by_steps is not None and k not in by_steps and not cleared:
                    was = full.get(str(k), {})
                    for f, v in sam.tables[k].items():
                        judge(sam, out, where_shown(sam, '2tone/decode', k, f), f, v, was.get(f, ''), UNTOUCHED)
                full[str(k)] = sam.tables[k]
            elif by_steps is None or k in by_steps or cleared:
                out['hidden'].setdefault('2Tone decode', {})[str(k)] = HIDDEN
                full.pop(str(k), None)
    elif '2tone-decode' in other:
        return ['-', '1']
    if band and ground['decode'] and sam.tables is None:
        return ['-', '1']
    if sam.tables is None:
        out['told_lines']['2Tone decode'] = {k: {f: UNTOUCHED for f in v} for k, v in full.items()}
    return {k: v for k, v in full.items() if any(x != '' for x in v.values())}


def where_shown(sam, key, row, f):
    return sam.shown_in.get((key, row, f)) or sam.pictures[key, row]


def judge(sam, out, pic, f, v, e, case):
    """The value of a field that a picture shows as v and that the rules expect as e. The picture counts, whatever the rules
    say. Both are compared, and a difference is listed."""
    if v is None or isinstance(v, (tuple, list)):          # not read yet: that is on the list; or an error
        return v
    if e is None or isinstance(e, list):
        return v
    n = out['compared'].setdefault(f, {}).setdefault(case, [0, 0, pic])
    t = e['text'] if isinstance(e, dict) else e
    if v == t or isinstance(t, str) and isinstance(v, str) and t.strip(' ') and v.strip(' ') == t.strip(' '):
        n[0] += 1
        return e                                           # nobody sees a space at an end
    n[1] += 1
    out['window_export'].append((pic, f, v, t, case))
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
            hit = set().union(*[v for (k, _), v in win.items() if k == key] or [set()])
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
            judge(sam, out, where_shown(sam, key, row, f), f, v, e, UNTOUCHED)


def compare_windows(sam, n, d, out, named):
    """The fields of a list against every picture of its lines. What the picture shows is expected."""
    P, rows = out['pictured'].setdefault(n, {}), sam.exports[n]
    for (key, row), got in sam.seen.items():
        if LISTS.get(key) != n:
            continue
        for f, v in got.items():
            at = 'line %d, %s' % (row, f) if key[:7] == 'hotkey/' else f
            if row not in d.at:                            # a line that the export doesn't have is empty
                if n == 'HotKey_State':
                    judge(sam, out, where_shown(sam, key, row, f), at, v, '', 'a line that the export does not have: nothing')
                continue
            if f in d.fields:
                e, case = d.get(row, f, rows)
                w = judge(sam, out, where_shown(sam, key, row, f), f, v, e, case)
                if row in d.vfo and isinstance(v, (str, bool)):
                    out['vfo'].append((f, str(row), where_shown(sam, key, row, f), vfo_says(v, d.vfo[row][f][0]), sha_of(v)))
                P.setdefault(str(row), {})[f] = named.lines(f, w) if isinstance(w, str) else w


def in_metres(sam, d, out):
    """Radius of GPS Roaming in windows that were opened before any tab of Optional Setting since the start of the CPS: with Inch System they show
    metres, and feet later. Such a picture is compared with the cell. Its number is the value of the place if no later picture has one;
    "metres" in the table then says so."""
    P, inches = out['pictured'].setdefault('GPSRoaming', {}), inch_system(sam, d.inches)
    for (key, row, f), L in sam.metres.items():
        later = sam.seen.get((key, row), {}).get(f)
        for v, pic in L:
            if row not in d.at:
                continue
            if inches:
                w = judge(sam, out, pic, f, v, sam.exports['GPSRoaming'][d.at[row]][10], IN_METRES)
            else:
                w = judge(sam, out, pic, f, v, *d.get(row, f, sam.exports['GPSRoaming'])) if d.inches is not None else v
                if later is not None and not isinstance(v, tuple) and not isinstance(later, (tuple, list)) and v != later:
                    sam.error(pic, '%s, line %s: another picture shows something else' % (f, row))
                    w = ['!', 'two pictures that count show different things']
            old = P.get(str(row), {}).get(f)
            if old is None or isinstance(w, list):
                P.setdefault(str(row), {})[f] = w
                if inches:
                    out['metres'].append(row)
            elif inches and row in out['metres'] and old != w:
                sam.error(pic, '%s, line %s: another picture shows something else' % (f, row))
                P[str(row)][f] = ['!', 'two pictures that count show different things']


def inch_system(sam, seen):
    """Whether Distance Unit is Inch System: by its picture or the baseline, otherwise by the last step that set it"""
    last = [e[1] for s in sam.steps if s['step'][:3] == ['window', 'optional', 'GPS/Ranging'] for e in s.get('entered', []) if e[0] == 'Distance Unit']
    if seen is not None or not last:
        return bool(seen)
    c = sam.font.choices['GPS/Ranging: Distance Unit']
    return (c[last[-1][0]] if isinstance(last[-1], list) else last[-1]) == 'Inch System'


def vfo_says(v, e):
    """Whether a picture of line 4001 or 4002 shows what the rule for other channels says"""
    if isinstance(e, list):
        return 'no rule'
    e = e['text'] if isinstance(e, dict) else e
    return 'same' if v == e or isinstance(v, str) and isinstance(e, str) and e.strip(' ') and v.strip(' ') == e.strip(' ') else 'other'


def sha_of(v):
    return hashlib.sha256(json.dumps(v.strip(' ') if isinstance(v, str) else v).encode()).hexdigest()[:12]


def count_told(out, n, d, rows):
    """How many values of a list each case of a rule tells: those that no picture shows."""
    P, sums = out['pictured'].get(n, {}), {}
    for f in d.spec:
        c = sums[f] = collections.Counter({CELL: len(rows)})
        if 'values' in d.spec[f]:
            for v in d.spec[f]['values']:
                if isinstance(v, list):
                    c[CELL] -= 1
    for row in d.other.values():
        for f, (v, case) in row.items():
            sums[f][CELL] -= 1
            if not isinstance(v, list):
                sums[f][case] += 1
    for k, row in P.items():
        for f in row:
            if f in sums:
                v, case = d.get(int(k), f, rows)
                sums[f][case] -= not isinstance(v, list)
    out['by_rule'] += [(f, case, n) for f, c in sums.items() for case, n in c.items() if n]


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
        if 'picture' in s:                                  # named after the number of the step
            one = [q[:-4] for q in in_folder(os.path.join(sam.source, 'pictures'), sam.own + s['picture']) if '-list-' not in q]
            p = sam.png(one[0]) if wanted and len(one) == 1 else None
        else:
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
    out['states'] = states(sam, ground, was, old, now)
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
    out['gone_lines'], out['gone_boxes'] = gone_lines(sam, ground), gone_boxes(sam, ground, was, old)
    out['zone_b'] = zone_b(sam, ground)
    ids = {r[1] for r in sam.exports.get('DigitalContactList', [])}
    chosen = [i for s in sam.steps if s['step'][0] == 'friend' for i in s['step'][1]] + [i for i in ground['friends'] if isinstance(i, str)]
    for s in sam.steps:                                      # long lists: the record has the friends as they were after each step
        if s['step'][0] == 'long-friend' and isinstance(s.get('friends'), list):
            chosen = [f[1] for f in s['friends'] if isinstance(f, list) and len(f) > 1]
    out['friends_gone'] = len({i for i in chosen if i not in ids})


ALARM = {'Alarm Setting: Analog Emergency Channel': 'A', 'Alarm Setting: Digital Emergency Channel': 'D'}      # the types that are offered
NO_OFF = ('Work Mode: MEM Zone(B)', 'AM/FM: FM Work Channel', 'AM/FM: AM Work Channel', 'Auto repeater: Roaming Zone', *ALARM)     # always a line


def states(sam, ground, was, old, now):
    """{field: state} of the boxes with a line of a list, by the record and the exports: 'empty': there is no line to choose; 'missing': the
    line that was chosen isn't there any more; 'not offered': it is there, but the box doesn't offer it. For MEM Zone(B) 'missing,
    not in front' says that a line in front of it is there, and for Roaming Zone 'missing, in front' that all lines are behind it. For Analog Emergency Channel
    'not offered' is only said if the line stands behind the first one that is offered."""
    out = {}
    for f in (*NO_OFF, 'Auto repeater: Auto Repeater(UHF)', 'Auto repeater: Auto Repeater(VHF)'):
        l, c = SHOWS[f]
        if l not in sam.exports:
            continue
        v = was.get(f)
        named = bool(v) and v not in NO_LINE and not v.startswith('Channel VFO')
        rows = [r for r in sam.exports[l] if f not in ALARM or r[0] not in ('4001', '4002')]
        offered = [r for r in rows if f not in ALARM or r[4][:1] == ALARM[f]]
        if not offered:
            if named or f in NO_OFF:
                out[f] = 'empty'
            continue
        if not named:
            continue
        before = old if l == 'Channel' else {int(r[0]): r for r in rows_before(sam, l, ground) if len(r) > c and str(r[0]).isdigit()}
        at = [int(v)] if c == 0 and v.isdigit() else [k for k, r in before.items() if r[c] == v]
        there, good = {int(r[0]) for r in rows}, {int(r[0]) for r in offered}
        if v not in {r[c] for r in rows} and not (at and all(k in there for k in at)) or f in ALARM and at and not any(k in there for k in at):
            out[f] = 'missing'
            if f == 'Work Mode: MEM Zone(B)' and at and all(k > min(there) for k in at):
                out[f] = 'missing, not in front'
            if f == 'Auto repeater: Roaming Zone' and untouched_line(sam, ground, f, l, c, v) < min(there):
                out[f] = 'missing, in front'
        elif f in ALARM and at and not any(k in good for k in at):
            if ALARM[f] == 'D' or all(k > min(good) for k in at if k in there):
                out[f] = 'not offered'
    # Analog Emergency ID: a number of the DTMF codes or of the 5Tone codes
    f = 'Alarm Setting: Analog Emergency ID'
    v = emergency_id(sam, ground, was)
    if isinstance(v, str) and v.isdigit():
        for l in ('DTMFEncode', '5ToneEncode'):
            if l in sam.exports and v not in {r[0] for r in sam.exports[l]}:
                out[f + ', ' + l] = 'missing' if sam.exports[l] else 'empty'
    return out


def emergency_id(sam, ground, was):
    """The text that the box Analog Emergency ID had last, by the record"""
    f = 'Alarm Setting: Analog Emergency ID'
    v = [e[-1] for s in sam.steps for e in s.get('entered', []) if e[0] == 'Analog Emergency ID'] or [was.get(f, ground['fields'].get(f))]
    return v[-1]['text'] if isinstance(v[-1], dict) else v[-1]


def untouched_line(sam, ground, f, l, c, v):
    """The line that a box of Optional Setting names since the baseline, if the record shows that nothing could have changed it: no tab of
    Optional Setting was confirmed, and neither was Auto Repeater Offset Frequency, of which nobody knows which other boxes it writes
    (departures, section 27). Otherwise a number behind all lines."""
    if any(s['step'][0] == 'window' and s['step'][1] in ('optional', 'offset') for s in sam.steps):
        return 1 << 30
    at = [number_of(l, r, k) for k, r in enumerate(ground.get('zones', []) if l == 'RoamingZone' else []) if len(r) > c and r[c] == v]
    return at[0] if len(at) == 1 else 1 << 30


def zone_b(sam, ground):
    """{line of a zone: [the lines that the channel had which was chosen last as its B Channel]}, if the record tells it"""
    lines = {}
    for k, r in channels_before(sam, ground).items():
        lines.setdefault(r[1], []).append(k)
    out = {}
    for s in sam.steps if not on_other_lines(sam, 'Zone') else ():
        k = s['step']
        if k[0] == 'window' and k[1] == 'zone':
            for e in s.get('entered', []):
                name = e[2] if len(e) > 2 else s.get('names', {}).get(e[0])
                if e[0] == 'B Channel' and name in lines:
                    out[str(k[3])] = lines[name]
    return out


def rows_before(sam, name, ground):
    """The list as it was before its lines were edited: as it was imported last, or as in the baseline."""
    got = None
    for s in sam.steps:
        if s['step'][0] == 'import' and name in s['step'][1]:
            got = s['step'][1][name]
    if got is None:
        return ground['rows'].get(name, [])
    return [r for r in got if isinstance(r, list)]


def on_other_lines(sam, name):
    """Whether the lines of this list were imported again in another order: then a line of the export says nothing about what the record chose there."""
    return any(s['step'][:2] == ['lines', name] for s in sam.steps)


def chosen_after(sam, name):
    """Whether anything was entered in a window after the lines of this list were imported in another order: then it isn't clear which lines there were."""
    at = [i for i, s in enumerate(sam.steps) if s['step'][:2] == ['lines', name]]
    return bool(at) and any(s['step'][0] in ('window', 'import') for s in sam.steps[at[0]:])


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
        if k[0] in ('new', 'open') or k[0] == 'import' and 'AMAir' in k[1] or k[:2] == ['lines', 'AMAir']:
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
REFERS = (('Channel', 12, 'RadioIDList', 2), ('Channel', 22, 'ScanList', 1), ('HotKey_HotKey', 4, 'ContactTalkGroups', 2),
          ('HotKey_HotKey', 5, 'ContactTalkGroups', 2), ('HotKey_HotKey', 7, 'ContactTalkGroups', 2),
          ('Channel', 23, 'ReceiveGroupCallList', 1), ('Zone', 5, 'Channel', 1), ('Zone', 6, 'Channel', 1), ('Zone', 7, 'Channel', 1),
          ('Zone', 8, 'Channel', 1),
          ('ScanList', 10, 'Channel', 1), ('ScanList', 11, 'Channel', 1), ('ScanList', 12, 'Channel', 1))
NAME_COLUMN = {('HotKey_HotKey', 5): 4, ('HotKey_HotKey', 7): 4, ('Zone', 6): 5, ('Zone', 7): 5, ('ScanList', 11): 10, ('ScanList', 12): 10}


def gone_cells(sam, ground):
    """[list, line, column] where the cell named a record that isn't there any more: shown by what was imported or chosen, and by the exports."""
    out = []
    for n, c, other, oc in REFERS:
        there = {r[oc] for r in sam.exports.get(other, [])}
        box = {'Channel': ('channel', {12: 'Radio ID', 22: 'Scan List', 23: 'Receive Group List'}.get(c)), 'HotKey_HotKey': ('', ''),
               'Zone': ('zone', 'B Channel' if c == 8 else 'A Channel'), 'ScanList': ('scan', 'Priority Channel 2')}[n]
        nc = NAME_COLUMN.get((n, c), c)
        if on_other_lines(sam, n):
            continue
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
    # RoamingZone, column 2: the cell that was imported can't be cut into names that are there any more
    there = {r[5] for r in sam.exports.get('RoamingChannel', [])} - {''}
    before = {str(r[0]): r[2] for r in rows_before(sam, 'RoamingZone', ground) if len(r) > 2} if not on_other_lines(sam, 'RoamingZone') else {}
    for r in sam.exports.get('RoamingZone', []):
        v = before.get(r[0])
        if isinstance(v, str) and v and v != r[2] and not cuts(v, there):
            out.append(['RoamingZone', int(r[0]), 2])
    return out


# the same with more cells, for the conditions that say where the missing line was: (list, column with the name, the other list, its column,
# the window and the box that choose it)
PLACED = (('Channel', 9, 'ContactTalkGroups', 2, '', ''), ('Channel', 12, 'RadioIDList', 2, 'channel', 'Radio ID'), ('Channel', 22, 'ScanList', 1, 'channel', 'Scan List'),
          ('HotKey_HotKey', 4, 'ContactTalkGroups', 2, '', ''), ('Zone', 5, 'Channel', 1, 'zone', 'A Channel'), ('Zone', 8, 'Channel', 1, 'zone', 'B Channel'),
          ('ScanList', 7, 'Channel', 1, 'scan', 'Priority Channel 1'), ('ScanList', 10, 'Channel', 1, 'scan', 'Priority Channel 2'))


def line_numbers(sam, other, oc, ground):
    """{name: the lines that had it before the lines of this list were edited}"""
    out = {}
    for r in rows_before(sam, other, ground):
        if len(r) > oc and str(r[0]).isdigit():
            out.setdefault(r[oc], []).append(int(r[0]))
    return out


def gone_lines(sam, ground):
    """{list: {line: {column: [lines]}}}: the lines that the record can have meant which a cell named, where none of them is there any more"""
    out = {}
    for n, c, other, oc, window, box in PLACED:
        if other not in sam.exports or on_other_lines(sam, n) or chosen_after(sam, other) or sum(s['step'][0] == 'import' and other in s['step'][1] for s in sam.steps) > 1:
            continue                                            # imported twice: which lines there were when the name was chosen isn't clear
        lines, there = line_numbers(sam, other, oc, ground), {int(r[0]) for r in sam.exports[other]}
        names = {r[oc] for r in sam.exports[other]}
        before = {str(r[0]): r[c] for r in rows_before(sam, n, ground) if len(r) > c}
        for s in sam.steps:
            k = s['step']
            if window and k[0] == 'window' and k[1] == window:
                for e in s.get('entered', []):
                    if e[0] == box:
                        before[str(k[3])] = e[2] if len(e) > 2 else s.get('names', {}).get(box)
        for r in sam.exports.get(n, []):
            v = before.get(r[0])
            at = lines.get(v, []) if isinstance(v, str) and v not in NO_LINE else []
            if at and r[c] == '' and v not in names and not there & set(at):
                out.setdefault(n, {}).setdefault(r[0], {})[str(c)] = at
    return out


def gone_boxes(sam, ground, was, old):
    """{box: [lines]}: the lines that had the name which a box of its own showed last, where none of them is there, or for a box that offers
    only channels of one kind none is offered any more"""
    out = {}
    for f, v in was.items():
        l, c = SHOWS[f]
        if l not in sam.exports or not isinstance(v, str) or v in NO_LINE or v.startswith('Channel VFO'):
            continue
        at = [int(v)] if c == 0 and v.isdigit() else [k for k, r in old.items() if r[1] == v] if l == 'Channel' else line_numbers(sam, l, c, ground).get(v, [])
        now = {int(r[0]): r for r in sam.exports[l]}
        offered = lambda k: now[k][4] != 'A-Analog' if f.startswith('APRS: Report Channel') else now[k][4][:1] == ALARM[f] if f in ALARM else True
        if at and not any(k in now and offered(k) for k in at) and v not in {r[c] for k, r in now.items() if k not in at}:
            out[f] = at
    # Analog Emergency ID has the number of a line of the DTMF codes, or of the 5Tone codes
    for l in ('DTMFEncode', '5ToneEncode'):
        f = 'Alarm Setting: Analog Emergency ID'
        v = emergency_id(sam, ground, was)
        if isinstance(v, str) and v.isdigit() and sam.exports.get(l) and v not in {r[0] for r in sam.exports[l]}:
            out['%s, %s' % (f, l)] = [int(v)]
    return out


# ---------------------------------------------------------------- values that nobody touched

def one_for_untouched(job):
    folder, name = job
    font = FONT[0]
    sam = Sample(font, folder, name, older=True)
    win, lists, other = touched(sam)
    b = base_name(sam.rec)
    out = {'base': b, 'like': bool(sam.rec.get('like_base')), 'name': name, 'votes': []}
    if out['like']:
        out['exports'] = {n: table(r)[0] for n, r in sam.exports.items()}
        out['rows'] = {n: sam.exports[n] for n in WINDOW_ONLY}
        out['zones'] = sam.exports.get('RoamingZone', [])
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
                out['votes'].append((key, row, f, ['-', '3'] if isinstance(v, Blank) else v))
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
    for r in spread(one_for_untouched, [(folder, n) for n in names]):
        if 'broken' in r:
            raise SystemExit(r['broken'])
        g = ground.get(r['base'])
        if g is None:
            continue
        if r['like']:
            if g['exports'] not in (None, r['exports']):
                raise SystemExit('two samples like %s have different exports: %s' % (r['base'], r['name']))
            g['exports'], g['rows'], g['zones'] = r['exports'], r['rows'], r['zones']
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
    sam.steps, sam.exports, sam.older = steps(sam.rec), {}, True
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
    if sam.friends is not None and not any(isinstance(v, tuple) for f in sam.friends for v in f):
        g['friends'] = sam.friends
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
HEAVY = 4_000_000                                      # bytes of exports: such samples are done one at a time


def worker(job, work, chunk, folder):
    if not FONT:
        start(LETTERS)
    for i in chunk:
        p = os.path.join(folder, str(i))
        with open(p + '.part', 'wb') as f:
            pickle.dump(job(work[i]), f, protocol=5)
        os.replace(p + '.part', p)


def spread(job, work, heavy=()):
    """The results of all jobs in their order. Processes are started for some samples each; if one of them ends without its results,
    each of its samples is tried once more by itself, and only the one that ends its process again has none: {"broken": ...}."""
    if not FONT:
        start(LETTERS)
    how = multiprocessing.get_context('fork' if 'fork' in multiprocessing.get_all_start_methods() else None)
    light = [i for i in range(len(work)) if i not in heavy]
    size = max(1, min(12, len(light) // 12))
    todo = [light[i:i + size] for i in range(0, len(light), size)]
    big, running, broken = [[i] for i in heavy], [], {}
    with tempfile.TemporaryDirectory(prefix='expect-') as folder:
        while todo or big or running:
            while len(running) < JOBS[0] and (todo or big and not any(h for _, _, h in running)):
                h = bool(big) and not any(h for _, _, h in running)
                chunk = (big if h else todo).pop(0)
                p = how.Process(target=worker, args=(job, work, chunk, folder))
                p.start()
                running.append((p, chunk, h))
            multiprocessing.connection.wait([p.sentinel for p, _, _ in running])
            for x in [x for x in running if x[0].exitcode is not None]:
                running.remove(x)
                p, chunk, h = x
                p.join()
                left = [i for i in chunk if not os.path.exists(os.path.join(folder, str(i)))]
                if len(chunk) == 1 and left:
                    broken[left[0]] = 'the process ended with code %s' % p.exitcode
                else:
                    todo[:0] = [[i] for i in left]
        for i in range(len(work)):
            if i in broken:
                yield {'broken': broken[i], 'number': i}
                continue
            p = os.path.join(folder, str(i))
            with open(p, 'rb') as f:
                x = pickle.load(f)
            os.remove(p)
            yield x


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
    if isinstance(v, str) and v in MARKS and v:
        return '\\' + v                                 # a text that looks like one of the marks
    return '[x]' if v is True else '[ ]' if v is False else '(greyed)' if isinstance(v, Blank) else '(empty)' if v == '' else (
        '(not shown)' if v is NOT_SHOWN else '(unreadable)' if v is CANT else v)


MARKS = {'[x]': True, '[X]': True, '[ ]': False, '[]': False, '(empty)': '', '(greyed)': Blank(), '(not shown)': NOT_SHOWN, '(unreadable)': CANT}


def readings(path, folder):
    """Tab separated: picture, field, text, and perhaps the SHA-256 of the picture. How a text is written down is in
    anytone-rdt-d578uv-reading.md; a line without a text isn't read yet. Returns the readings and those that aren't used: they
    are of another picture, or can't be of this field."""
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
        k, v = (p[0].strip().removesuffix('.png'), p[1].strip()), p[2][1:] if p[2][:1] == '\\' and p[2][1:] in MARKS else MARKS.get(p[2], p[2])
        file = os.path.join(folder, 'pictures', k[0] + '.png')
        if len(p) == 4 and p[3].strip() and (not os.path.exists(file) or sha(file) != p[3].strip()):
            wrong.append((os.path.basename(path),) + k + ('read from another picture of this name',))
        elif v is not NOT_SHOWN and v is not CANT and isinstance(v, bool) != (k[1] in ticks):
            wrong.append((os.path.basename(path),) + k + ('a tick is [x] or [ ], another field a text',))
        elif k in out and (type(out[k]), out[k]) != (type(v), v):
            raise Stop('%s, line %d: a second reading of %s, %s' % (path, i + 1, *k))
        else:
            out[k] = v
    return out, wrong


def one_expected(job):
    """One sample. An error in it doesn't touch the others."""
    folder, name, records, prefix, base, read, third, older = job
    sam = None
    try:
        sam = Sample(FONT[0], folder, name, records, prefix, read, third, older)
        sam.read()
        ground = {b: dict(g, typed={(k[0], k[1]): v for k, v in g['typed']}) for b, g in base.items()}
        x = expected(sam, ground)
    except Exception as e:
        at = e.__traceback__
        while at.tb_next:
            at = at.tb_next
        x = {'sample': name, 'failed': '%s: %s (%s, line %d)' % (type(e).__name__, str(e)[:200], at.tb_frame.f_code.co_name, at.tb_lineno)}
    x['errors'] = sam.errors if sam else []
    x['proposed'] = sam.proposed if sam else []
    x['lists'] = {k: v for k, v in vars(sam).items() if k in ('differs', 'unread', 'troubles', 'used')} if sam else dict(differs=[], unread=[], troubles=[], used=())
    where, once = os.path.join(records or folder, 'pictures'), {}
    for (p, f), second in (sam.values if sam else {}).items():
        once.setdefault(p, [sha(os.path.join(where, p + '.png')), []])[1].append((f, second))
    x['lists']['values'] = once
    return x


def heavy(folder, names):
    """The numbers of the samples with long lists."""
    size = lambda n: sum(e.stat().st_size for e in os.scandir(os.path.join(folder, 'exports', n)))
    return [i for i, n in enumerate(names) if size(n) > HEAVY]


def make(args):
    folder, target, is_open = args['folder'], args['out'], args['open']
    start(LETTERS)
    LEARN[0] = args['learn']
    if not LEARN[0]:
        shown_rules()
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
    # Without --older every value is read twice: agreed has the list of the other readings, and each sample compares them itself.
    # With it a reading is (value, whole). whole: two people agree, or a third one has decided; it counts where the script reads nothing
    twice, agreed, apart, once = not args['older'], {}, set(), set()
    for k in set().union(*sets) if sets else ():
        v = [s[k] for s in sets if k in s and (twice or s[k] is not CANT)]
        if twice:
            agreed[k] = v
        elif not v:
            continue
        elif len(v) == 2 and v[0] == v[1]:
            agreed[k] = v[0], True
        elif len(v) == 2 and k in third and third[k] in v:
            agreed[k] = third[k], True
        elif len(v) == 2:
            apart.add(k)
        else:
            agreed[k] = v[0], is_open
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
    work = [(folder, n, args['records'], prefix, base) + mine.get(own(n), ({}, {})) + (args['older'],) for n in names]
    unread, differs, wx, texts, compared, told, troubles, failed, errors, used, seen, single = [], [], [], set(), {}, {}, [], [], [], set(), {}, 0
    vfo = []
    tmp = done + '.part'
    with open(tmp, 'w', encoding='utf-8', errors='surrogatepass', newline='\n') as f:
        say = lambda o: f.write(json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n')
        say({'kind': 'expected values', 'version': VERSION, 'open': is_open, 'older': args['older'], 'build': args['build'], 'samples': names,
             'letters': sha(LETTERS), 'script': sha(os.path.abspath(__file__)), 'untouched': sha(args['untouched']), 'twice': twice,
             'rules': sha(RULES_FILE) if os.path.exists(RULES_FILE) else None, 'reasons': REASONS, 'proposals': sorted(PROPOSALS)})
        for x in spread(one_expected, work, heavy(folder, names)):
            if 'broken' in x:
                x = {'sample': names[x['number']], 'failed': x['broken'], 'errors': [], 'proposed': [], 'lists': dict(differs=[], unread=[], troubles=[], used=(), values={})}
            name, L = x['sample'], x.pop('lists')
            unread += [(name,) + tuple(k) for k in L['unread']]
            troubles += [(name,) + tuple(k) for k in L['troubles']]
            differs += [(name,) + tuple(d) for d in L['differs']]
            errors += [(name,) + tuple(d) for d in x['errors']]
            used |= {tuple(k) for k in L['used']}
            seen.update(L['values'])
            if 'failed' in x:
                failed.append((name, x['failed']))
                say(dict(x, kind='sample'))
                continue
            for field, C in x.pop('compared').items():
                for case, (a, b, pic) in C.items():
                    n = compared.setdefault((field, case), [0, 0, pic])
                    n[0], n[1] = n[0] + a, n[1] + b
            for field, case, n in x['by_rule']:
                t = told.setdefault((field, case), [0, 0])
                t[0], t[1] = t[0] + n, t[1] + 1
            wx += [(name,) + tuple(d) for d in x.pop('window_export')]
            vfo += [(name,) + d for d in x.pop('vfo')]
            for k, t in x.pop('texts').items():
                if k not in texts:
                    texts.add(k)
                    f.write('{"kind":"rows","sha256":"%s","rows":' % k)
                    f.write(t)
                    f.write('}\n')
            say(dict(x, kind='sample'))
        single = sum(not second for _, L in seen.values() for _, second in L)
        say({'kind': 'end', 'samples': len(names), 'once': single if twice else 0, 'unread': len(unread), 'differ': len(differs), 'errors': len(errors),
             'failed': len(failed)})
    waiting = {u[1:] for u in unread}
    not_used += [('',) + k + ('nobody has to read it',) for k in sorted((set(agreed) - used - waiting) | (apart - waiting)) if not args['only'] and not is_open]
    font = FONT[0]
    troubles += [('', k[0], '%s: people read something that is not in the list of this box' % k[1]) for k in sorted(used)
                 if not twice and k in agreed and k[1] in font.choices and agreed[k][0] not in font.choices[k[1]] and agreed[k][0] not in ('', NOT_SHOWN)]
    look = [(p, f) for _, p, f in unread]                     # for a third look: only where there is a second reading
    if twice:
        look = sorted({k for k in look + [d[1:3] for d in differs] if k in agreed})
    hashes = {p: sha(q) if os.path.exists(q) else '' for p in {u[0] for u in look} for q in [os.path.join(where, 'pictures', p + '.png')]}
    once, apart = sorted(once & waiting), sorted(apart & waiting)
    listing(target, 'unread.tsv', ('sample', 'picture', 'field'), unread)
    says = [('# with (edge)',)] if 'edge' in PROPOSALS else []           # which way to write down a text at an edge holds for this form
    listing(target, 'to-read.tsv', ('picture', 'field', 'text', 'SHA-256 of the picture'), says + [(p, f, '', hashes[p]) for p, f in look])
    listing(target, 'read-by-the-script-only.tsv', ('picture', 'field', 'text', 'SHA-256 of the picture'),
            says + [(p, f, '', h) for p, (h, L) in sorted(seen.items()) for f, second in L if not second])
    listing(target, 'one-reading-only.tsv', ('picture', 'field'), once)
    listing(target, 'readings-differ.tsv', ('picture', 'field', 'first', 'second'), [k + tuple(spelled(s[k]) for s in sets) for k in apart])
    listing(target, 'readings-not-used.tsv', ('table', 'picture', 'field', 'why'), not_used)
    listing(target, 'script-and-reading-differ.tsv', ('sample', 'picture', 'field', 'what', 'one', 'other'), differs)
    listing(target, 'picture-and-rule-differ.tsv', ('sample', 'picture', 'field', 'picture', 'rule', 'case'), wx)
    listing(target, 'vfo-windows.tsv', ('sample', 'field', 'line', 'picture', 'against the rule for other channels', 'which value'), vfo)
    listing(target, 'compared-with-pictures.tsv', ('field', 'case', 'compared', 'differ', 'one of the pictures'),
            [k + (str(a), str(b), p) for k, (a, b, p) in sorted(compared.items())])
    listing(target, 'told-by-a-rule.tsv', ('field', 'case', 'values', 'samples', 'pictures of open samples that show it'),
            [k + (str(a), str(b), str(SHOWN.get(k, ''))) for k, (a, b) in sorted(told.items())])
    listing(target, 'troubles.tsv', ('sample', 'where', 'what'), troubles)
    listing(target, 'errors.tsv', ('sample', 'where', 'what'), errors)
    listing(target, 'samples-not-done.tsv', ('sample', 'error'), failed)
    read = sum(len(L) for _, L in seen.values())
    print('%d samples; %d values of pictures, %d of them read by this script only; %d not read; %d read differently; %d where script and reading differ' % (
        len(names), read, single, len(unread), len(apart), len(differs)))
    print('%d values of a rule compared with a picture, %d where they differ (the picture counts)' % (sum(a + b for a, b, _ in compared.values()), len(wx)))
    print('%d values told by a rule (told-by-a-rule.tsv)' % sum(a for a, _ in told.values()))
    print('%d troubles to look at (troubles.tsv); %d readings not used' % (len(troubles), len(not_used)))
    print('%d errors in %d samples (errors.tsv), %d samples not done (samples-not-done.tsv)' % (len(errors), len({e[0] for e in errors}), len(failed)))
    os.replace(tmp, done)
    print('expected.jsonl', sha(done))
    open(os.path.join(target, 'expected.sha256'), 'w').write(sha(done) + '  expected.jsonl\n')
    if PROPOSALS:
        print('MADE WITH PROPOSALS THAT NO PLAN HAS: %s. The check refuses this table unless it is told.' % ', '.join(sorted(PROPOSALS)))
    if twice and single:
        print('THE TABLE IS NOT FINISHED: %d values of pictures have no second reading (read-by-the-script-only.tsv is the form for it). No check can pass with it.' % single)
    if unread or differs:
        print('THE TABLE IS NOT FINISHED: something has to be read (to-read.tsv is the form for it). No check can pass with it.')
    if failed or errors:
        print('SAMPLES HAVE ERRORS: no check can pass with this table.')
    return 3 if failed or errors else 4 if twice and single else 1 if unread or differs else 0


AFTER_TAB = {(p, 'Channel: Talk Around(Simplex)') for p in ('random-13-30', 'wanted-08-alias-37')}      # tick-01-a to -d are these two again


def vfo_rules(folders):
    """{field: {"pictures": those of lines 4001 and 4002 that show what the rule for other channels says, "values": how many different ones they
    show, "against": those that show something else, "no rule": those for which that rule says nothing}}, from the lists vfo-windows.tsv of tables.
    The same sample of several builds has pictures of the same name: they count once, and against the rule if one of them is."""
    got = {}
    for d in folders:
        for i, l in enumerate(open(os.path.join(d, 'vfo-windows.tsv'), encoding='utf-8')):
            if i:
                _, f, _, pic, how, value = l.rstrip('\n').split('\t')
                got.setdefault(f, {}).setdefault(how, {})[pic] = value
    return {f: {'pictures': sorted(set(x.get('same', ())) - set(x.get('other', ()))), 'against': sorted(x.get('other', ())), 'no rule': sorted(x.get('no rule', ())),
                'values': len({v for p, v in x.get('same', {}).items() if p not in x.get('other', ())})} for f, x in got.items()}


def put_vfo_rules(target, folders):
    old = load(target)
    old['lines 4001 and 4002'] = L = vfo_rules(folders)
    json.dump(old, open(target, 'w', encoding='utf-8'), ensure_ascii=False, sort_keys=True, indent=0)
    print('%d fields of lines 4001 and 4002 seen; %d with two values at least and no picture against the rule' % (
        len(L), sum(x['values'] > 1 and not x['against'] for x in L.values())))


def rules(target, folders):
    """Which case of which rule pictures of open samples show, from the lists of tables that were made with --learn."""
    cases, late = {}, []
    for d in folders:
        for l in open(os.path.join(d, 'picture-and-rule-differ.tsv'), encoding='utf-8'):
            p = l.rstrip('\n').split('\t')
            if (p[1], p[2]) in AFTER_TAB:
                n = cases.setdefault(p[2], {}).setdefault(p[5], [0, 0, p[1]])
                n[1] -= 1
                late.append([p[1], p[2], p[5]])
        for i, l in enumerate(open(os.path.join(d, 'compared-with-pictures.tsv'), encoding='utf-8')):
            if i:
                f, c, a, b, p = l.rstrip('\n').split('\t')
                n = cases.setdefault(f, {}).setdefault(c, [0, 0, p])
                n[0], n[1] = n[0] + int(a), n[1] + int(b)
    json.dump({'about': ['SPDX-License-Identifier: MIT', 'Copyright (c) 2026 The RadioFoundry Authors',
                         'field: {case: [pictures of open samples that show what the rule says, pictures that show something else, one of the pictures]}',
                         'late: pictures that show something else and are not counted; they were taken after two presses of Tab (anytone-rdt-d578uv-tick.md)'],
               'late': sorted(late),
               'lines 4001 and 4002': vfo_rules(folders),
               'cases': cases}, open(target, 'w', encoding='utf-8'), ensure_ascii=False, sort_keys=True, indent=0)
    print('%d cases of %d fields' % (sum(map(len, cases.values())), len(cases)))


def listing(target, name, head, rows):
    with open(os.path.join(target, name), 'w', encoding='utf-8', errors='backslashreplace') as f:
        f.write('\t'.join(head) + '\n')
        for r in rows:
            f.write('\t'.join(str(spelled(c) if name not in ('to-read.tsv', 'read-by-the-script-only.tsv') else c).replace('\t', '\\t') for c in r) + '\n')


def main(argv):
    if len(argv) >= 4 and argv[1] == 'untouched':
        start(LETTERS)
        untouched(argv[2], argv[3])
        return 0
    if len(argv) >= 4 and argv[1] == 'rules':
        rules(argv[2], argv[3:])
        return 0
    if len(argv) >= 4 and argv[1] == 'vfo':
        put_vfo_rules(argv[2], argv[3:])
        return 0
    if len(argv) >= 4 and argv[1] == 'table':
        a = {'folder': argv[2], 'out': argv[3], 'untouched': None, 'records': None, 'prefix': '', 'reading': [], 'third': None,
             'only': [], 'proposal': [], 'open': False, 'older': False, 'learn': False, 'count': None, 'jobs': None, 'build': ''}
        i = 4
        while i < len(argv):
            k = argv[i][2:]
            if argv[i] in ('--open', '--older', '--learn'):
                a[k], i = True, i + 1
                continue
            if not argv[i].startswith('--') or k not in a or i + 1 >= len(argv) or argv[i] in argv[4:i] and not isinstance(a[k], list):
                break                                      # also an argument given twice: the second would take the place of the first without a word
            if isinstance(a[k], list):
                a[k].append(argv[i + 1])
            else:
                a[k] = int(argv[i + 1]) if k in ('count', 'jobs') else argv[i + 1]
            i += 2
        if i == len(argv) and a['untouched'] and len(a['reading']) < 3 and set(a['proposal']) <= set(PROPOSED):
            PROPOSALS.clear()
            PROPOSALS.update(a['proposal'])
            JOBS[0] = max(1, min(a['jobs'] or 3, 3))
            try:
                return make(a)
            except (Stop, OSError, ValueError) as e:
                print('the table cannot be made: %s' % e, file=sys.stderr)
                return 2
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
