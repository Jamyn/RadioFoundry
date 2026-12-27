#!/usr/bin/env python3
"""Works out the layout of .g77 files from the samples in a bundle.

    python3 analyse.py [BUNDLE] [--pad N|random] [--json FILE] [--md FILE] [--diffs FILE]

Nothing in here is a position, a record size, a signature or a value of the format. The script knows the CSV files and the tables of the
bundle, and it holds general encodings to try:

  uint / bcd     an integer in 1-4 bytes, binary or packed decimal, both byte orders, with a scale and with 0-3 top bits set apart
  bits           a number whose bits each have a weight of their own, found by solving equations, with a sign bit
  table          a few bits, and which text each pattern stands for
  text           one byte per character (or a multi-byte code page), up to an end mark
  ref            a number that says which item of another list is meant
  array          a run of refs at a fixed step

--pad puts that many random bytes in front of every sample (the same ones), as a control: every position has to move by that number.
"""
import argparse
import collections
import csv
import glob
import hashlib
import io
import itertools
import json
import os
import re
import sys
import time
from decimal import Decimal, InvalidOperation
from fractions import Fraction

import numpy as np

# Samples that NOTES.md says can't be used, by name.
EXCLUDED = {'E1-0029', 'E1-0030'}
# A window that was misread once, also from NOTES.md. Not used for the field it belongs to.
MISREAD = {'E5-B-F-0293'}
# Python's names of code pages to try for text that isn't plain ASCII.
CODECS = ['latin-1', 'cp1250', 'cp1251', 'cp1252', 'cp437', 'cp850', 'utf-8', 'utf-16-le', 'shift_jis', 'cp932', 'euc_jp', 'gb2312',
          'gbk', 'gb18030', 'big5', 'cp950', 'euc_kr', 'cp949']
NUM = re.compile(r'-?\d+(\.\d+)?$')


T0 = time.time()


def log(*a):
    print('%5.1f s' % (time.time() - T0), *a, file=sys.stderr, flush=True)


# ---------------------------------------------------------------- the bundle

class Bundle:
    def __init__(self, root, pad, without=None):
        self.root = root
        self.pad = pad
        rng = np.frombuffer(os.urandom(pad), dtype=np.uint8) if pad else np.zeros(0, np.uint8)
        paths = sorted(glob.glob(os.path.join(root, '**', '*.g77'), recursive=True))
        if without:
            paths = [p for p in paths if not re.search(without, os.path.relpath(p, root)[:-4])]
        self.names = [os.path.relpath(p, root)[:-4] for p in paths]
        self.index = {n: i for i, n in enumerate(self.names)}
        sizes = {os.path.getsize(p) for p in paths}
        if len(sizes) != 1:
            raise SystemExit('files of different sizes: %s' % sizes)
        self.size = sizes.pop() + pad
        self.data = np.zeros((len(paths), self.size), np.uint8)
        for i, p in enumerate(paths):
            self.data[i, :pad] = rng
            self.data[i, pad:] = np.fromfile(p, np.uint8)
        with open(os.path.join(root, 'results.csv'), newline='', encoding='utf-8-sig') as f:
            self.results = list(csv.DictReader(f))
        if without:
            self.results = [r for r in self.results if not re.search(without, r['Group'] + '/' + r['Sample'])]
        self.steps = {}
        csv.field_size_limit(10 ** 9)
        with open(os.path.join(root, 'provenance.csv'), newline='', encoding='utf-8-sig') as f:
            for r in csv.DictReader(f):
                if r['File'].endswith('.g77'):
                    self.steps[r['Group'] + '/' + r['File'][:-4]] = r['Input settings'].split('; ')
        self.exports = {}
        self.header = {}
        self.raw = {}
        for n in self.names:
            d = os.path.join(root, n)
            if not os.path.isdir(d):
                continue
            for p in sorted(glob.glob(os.path.join(d, '*.csv'))):
                f = os.path.basename(p)
                with open(p, 'rb') as fh:
                    b = fh.read()
                text = b.decode('utf-8')
                rows = list(csv.reader(io.StringIO(text), quoting=csv.QUOTE_NONE))
                if f in self.header and self.header[f] != rows[0]:
                    raise SystemExit('header of %s differs in %s' % (f, n))
                self.header[f] = rows[0]
                self.exports.setdefault(n, {})[f] = rows[1:]
                self.raw.setdefault(f, []).append((n, text))
        # results by sample, file, row
        self.by_sample = collections.defaultdict(list)
        for r in self.results:
            self.by_sample[r['Group'] + '/' + r['Sample']].append(r)


# ---------------------------------------------------------------- records

class List:
    """One CSV file: the places of its records, and all rows of all samples with the bytes around them."""

    def __init__(self, bundle, file):
        self.b = bundle
        self.file = file
        self.header = bundle.header[file]
        self.name_col = next(i for i, h in enumerate(self.header) if 'Name' in h)
        # a column in front of the name that holds the record's number
        self.key_col = self.name_col - 1 if self.name_col else None
        self.find_slots()
        self.place_rows()

    def find_slots(self):
        b = self.b
        cand = [(len(e[self.file]), n) for n, e in b.exports.items() if self.file in e]
        most = max(c[0] for c in cand)
        self.slot_sample = min(n for c, n in cand if c == most)
        rows = b.exports[self.slot_sample][self.file]
        data = b.data[b.index[self.slot_sample]].tobytes()
        places = []
        for i, r in enumerate(rows):
            t = r[self.name_col].encode('ascii')
            places.append([m.start() for m in re.finditer(re.escape(t), data)])
        single = [p[0] if len(p) == 1 else None for p in places]
        steps = collections.Counter(b_ - a_ for a_, b_ in zip(single, single[1:]) if a_ is not None and b_ is not None)
        self.stride = steps.most_common(1)[0][0]
        if any(p is None for p in single):
            raise SystemExit('%s: a name is found in several places' % self.file)
        if self.key_col is not None and [int(r[self.key_col]) for r in rows] != list(range(1, most + 1)):
            raise SystemExit('%s: record numbers are not 1..n' % self.file)
        self.slots = np.array(single)
        self.blocks = []
        start = 0
        for i in range(1, most + 1):
            if i == most or single[i] - single[i - 1] != self.stride:
                self.blocks.append({'first': start + 1, 'count': i - start, 'position': single[start]})
                start = i

    def place_rows(self):
        """Says for every exported row which record it is: by its number, or by the next record that holds its name."""
        b = self.b
        self.sample, self.slot, self.cells, self.rowno = [], [], [], []
        self.present = {}
        self.unplaced = []
        width = len(self.header)
        for n, e in b.exports.items():
            if self.file not in e:
                continue
            d = b.data[b.index[n]]
            last = 0
            used = []
            for k, r in enumerate(e[self.file]):
                t = r[self.name_col].strip('\t')
                if self.key_col is not None:
                    s = int(r[self.key_col])
                elif t.isascii() and '?' not in t:
                    s = None
                    raw = t.encode('ascii')
                    for q in range(last + 1, len(self.slots) + 1):
                        p = self.slots[q - 1]
                        if d[p:p + len(raw)].tobytes() == raw:
                            s = q
                            break
                    if s is None:  # the CSV shows some characters in another way
                        s = last + 1
                        self.unplaced.append((n, k + 1))
                else:
                    s = last + 1
                last = s
                used.append(s)
                self.sample.append(b.index[n])
                self.slot.append(s)
                self.rowno.append(k + 1)
                # rows with a wrong number of cells (a comma in a text) are kept without cells
                extra = r[width:] != [''] * (len(r) - width)
                if extra:
                    for x in b.by_sample[n]:
                        c = self.header.index(x['Field']) if x['File'] == self.file and x['Field'] in self.header else None
                        if c is not None and x['Row'] == str(k + 1) and ',' in x['Entered'] and ','.join(r[c:c + 2]) == x['Entered']:
                            r = r[:c] + [x['Entered']] + r[c + 2:]
                            extra = False
                            break
                self.cells.append(None if extra or len(r) < width else [c.strip('\t') for c in r[:width]])
            self.present[n] = used
        self.sample = np.array(self.sample)
        self.slot = np.array(self.slot)
        # window: a record's length before the name to two after it
        self.lo = -self.stride
        off = np.arange(self.lo, 2 * self.stride)
        pos = self.slots[self.slot - 1][:, None] + off[None, :]
        ok = (pos >= 0) & (pos < b.size)
        self.win = np.where(ok, b.data[self.sample[:, None], np.clip(pos, 0, b.size - 1)], 0).astype(np.uint8)
        self.good = np.array([c is not None for c in self.cells])
        self.col = {}
        for j, h in enumerate(self.header):
            self.col[h] = np.array([c[j] if c else None for c in self.cells], dtype=object)

    def where(self, i):
        """A readable name for row i."""
        c = self.cells[i]
        return {'sample': self.b.names[self.sample[i]], 'row': int(self.rowno[i]), 'record': int(self.slot[i]),
                'name': c[self.name_col] if c else None}


# ---------------------------------------------------------------- general solvers

def unique_pairs(win, vals):
    """Rows with equal bytes and equal value count once. Returns the indices of the first ones."""
    seen = {}
    for i, (w, v) in enumerate(zip(win, vals)):
        seen.setdefault((w.tobytes(), v), i)
    return np.array(sorted(seen.values()), dtype=int)


def bits_of(win):
    """Bits of every byte, bit 0 first: column 8*byte+bit."""
    return np.unpackbits(win, axis=1, bitorder='little')


def raw_int(win, a, w, order, kind, top):
    """The number in bytes a..a+w, or None if it isn't a packed decimal."""
    part = win[:, a:a + w].astype(np.int64)
    if order == 'big':
        part = part[:, ::-1]
    part = part.copy()
    if top:
        part[:, w - 1] &= (1 << (8 - top)) - 1
    if kind == 'uint':
        return sum(part[:, i] << (8 * i) for i in range(w)), None
    lo, hi = part & 15, part >> 4
    bad = ((lo > 9) | (hi > 9)).any(axis=1)
    return sum((lo[:, i] + 10 * hi[:, i]) * 100 ** i for i in range(w)), bad


def digits_scale(texts):
    return max(len(t.split('.')[1]) if '.' in t else 0 for t in texts)


def linear(raw, y):
    """a, b with y == a*raw+b for all rows, or None."""
    i = int(np.argmin(raw))
    j = int(np.argmax(raw))
    dr = int(raw[j]) - int(raw[i])
    if dr == 0:
        return None
    dy = int(y[j]) - int(y[i])
    if dy == 0 or ((y - y[i]) * dr != (raw - raw[i]) * dy).any():
        return None
    a = Fraction(dy, dr)
    return a, Fraction(int(y[i])) - a * int(raw[i])


def number_fits(win, y, must, near, tops=(0,)):
    """All integer encodings that explain y. must: bytes that have to be inside; near: bytes that may be."""
    out = []
    lo, hi = (min(must), max(must)) if must else (min(near), max(near))
    for w in (1, 2, 3, 4):
        for a in range(max(0, min(near)), max(near) - w + 2):
            if must and (a > lo or a + w - 1 < hi):
                continue
            for top in tops:
                for kind in ('uint', 'bcd'):
                    for order in (('little',) if w == 1 else ('little', 'big')):
                        raw, bad = raw_int(win, a, w, order, kind, top)
                        if bad is not None and bad.any():
                            continue
                        f = linear(raw, y)
                        if f:
                            out.append(dict(at=a, size=w, order=order, kind=kind, top=top, a=f[0], b=f[1], raw=raw))
    # no constant first, then the smallest one
    out.sort(key=lambda c: (c['b'] != 0, c['size'], c['top']))
    return out


def weight_fit(win, y, bitlist):
    """y as a sum of weights, one for each bit, with a sign bit. Solved over all rows and checked on all rows."""
    bits = bits_of(win)
    neg = y < 0
    sign = [b for b in bitlist if neg.any() and (bits[y != 0][:, b] == neg[y != 0]).all()]
    rest = [b for b in bitlist if b not in sign]
    if len(sign) > 1:
        return None
    x = np.unique(np.column_stack([bits[:, rest], np.abs(y)]), axis=0)
    m, v = x[:, :-1].astype(float), x[:, -1].astype(float)
    sol, _, rank, _ = np.linalg.lstsq(m, v, rcond=None)
    w = np.rint(sol).astype(np.int64)
    if (bits[:, rest].astype(np.int64) @ w != np.abs(y)).any():
        return None
    return dict(sign=sign[0] if sign else None, weights=[(b, int(k)) for b, k in zip(rest, w)], full_rank=int(rank) == len(rest))


def table_fit(win, vals, mask):
    """mask: {byte: bits}. A pattern of these bits for every value, and the other way round."""
    keys = sorted(mask)
    codes = [tuple(int(w[k] & mask[k]) for k in keys) for w in win]
    fwd, back = {}, {}
    for c, v in zip(codes, vals):
        if fwd.setdefault(c, v) != v or back.setdefault(v, c) != c:
            return None
    return fwd


def table_search(win, vals):
    """Every run of bits inside one byte that tells the values apart, the shortest first."""
    out = []
    u = unique_pairs(win, vals)
    win, vals = win[u], [vals[i] for i in u]
    num = {v: i for i, v in enumerate(sorted(set(vals)))}
    y = np.array([num[v] for v in vals])
    for width in range(1, 9):
        if 1 << width < len(num):
            continue
        for shift in range(0, 9 - width):
            m = ((1 << width) - 1) << shift
            code = win & m
            for byte in range(win.shape[1]):
                pair = np.unique(code[:, byte].astype(int) * 1000 + y)
                if len(pair) == len(num) and len(np.unique(pair // 1000)) == len(num):
                    out.append((byte, m))
        if out:
            break
    return out


def shape(v):
    """The value with its number taken out: ('D#N', '023')."""
    m = re.match(r'^([^\d-]*)(-?\d+(?:\.\d+)?)([^\d]*)$', v)
    if m and len(m.group(1)) + len(m.group(3)) <= 2:
        return m.group(1) + '#' + m.group(3), m.group(2)
    return v, None


def by_class(vals):
    cl = collections.defaultdict(list)
    for i, v in enumerate(vals):
        k, n = shape(v)
        cl['=' + k if n is None and '#' in k else k].append(i)
    return {k: np.array(v) for k, v in cl.items()}


def solve(win, vals, sbits, refs=None):
    """Finds the encoding of one column. win: rows x bytes; vals: texts; sbits: bits that were seen to change with this column alone.
    refs: for a column with names of another list, the number of the item for every row, or -1. Returns a dict, or None."""
    u = unique_pairs(win, vals)
    win = win[u]
    vals = [vals[i] for i in u]
    if refs is not None:
        refs = np.asarray(refs)[u]
    sbytes = sorted({b // 8 for b in sbits})
    mask = {k: sum(1 << (b % 8) for b in sbits if b // 8 == k) for k in sbytes}
    classes = {'@ref': np.flatnonzero(refs >= 0)} if refs is not None else {}
    if refs is not None:
        for k, idx in by_class([v if r < 0 else '@ref' for v, r in zip(vals, refs)]).items():
            if k != '@ref':
                classes[k] = idx
    else:
        classes = by_class(vals)
    numeric = {k: v for k, v in classes.items()
               if (k == '@ref' or shape(vals[v[0]])[1] is not None) and len({vals[i] for i in v}) >= 2}
    distinct = len(set(vals))
    # a short list of choices
    if refs is None and len(sbytes) == 1 and (len(classes) > 1 or distinct <= 2):
        t = table_fit(win, vals, mask)
        if t:
            nums = sorted(c[0] for c in t)
            low = mask[sbytes[0]] & -mask[sbytes[0]]
            if [n // low for n in nums] == list(range(len(nums))) or distinct <= 4:
                return dict(kind='table', at=sbytes[0], size=1, mask=mask[sbytes[0]], codes={c[0]: v for c, v in t.items()})
    if not numeric:
        return None
    # number per class
    texts = [shape(vals[i])[1] for k, idx in numeric.items() if k != '@ref' for i in idx]
    dec = {k: 0 if k == '@ref' else digits_scale([shape(vals[i])[1] for i in idx]) for k, idx in numeric.items()}

    def yval(k, idx):
        if k == '@ref':
            return refs[idx].astype(np.int64)
        return np.array([int(Decimal(shape(vals[i])[1]).scaleb(dec[k])) for i in idx], dtype=np.int64)

    near = list(range(max(0, sbytes[0] - 3), min(win.shape[1], sbytes[-1] + 4)))
    main = max(numeric, key=lambda k: len({vals[i] for i in numeric[k]}))
    inside = bits_of(win[numeric[main]])
    moving = sorted({b // 8 for b in sbits if inside[:, b].min() != inside[:, b].max()})
    best = None
    alternatives = []
    for top in (0, 1, 2, 3):
        per = {}
        for k, idx in numeric.items():
            fits = number_fits(win[idx], yval(k, idx), moving if k == main else [], near, (top,))
            per[k] = fits
        common = [c for c in per[main] if all(any(same_place(c, d) for d in per[k]) for k in per)]
        # the bits on top have to tell the classes apart
        if top and common:
            c = common[0]
            hb = c['at'] + (c['size'] - 1 if c['order'] == 'little' else 0)
            tops = {k: {int(x) >> (8 - top) for x in win[idx][:, hb]} for k, idx in numeric.items()}
            if any(len(t) != 1 for t in tops.values()) or len({min(t) for t in tops.values()}) != len(tops):
                common = []
        if common:
            best = common[0]
            alternatives = [c for c in common[1:] if (c['b'] == 0) == (best['b'] == 0) and c['size'] == best['size']]
            break
    out = dict(classes={})
    if best:
        out.update(kind=best['kind'], at=best['at'], size=best['size'], order=best['order'], top=best['top'])
        if alternatives:
            out['alternatives'] = [{k: c[k] for k in ('at', 'size', 'order', 'kind')} for c in alternatives]
        hb = best['at'] + (best['size'] - 1 if best['order'] == 'little' else 0)
        for k, idx in numeric.items():
            f = next(d for d in per[k] if same_place(best, d))
            out['classes'][k] = dict(scale=f['a'] / 10 ** dec[k], offset=f['b'] / 10 ** dec[k],
                                     raw_min=int(f['raw'].min()), raw_max=int(f['raw'].max()))
            if best['top']:
                out['classes'][k]['top_bits'] = int(win[idx[0], hb] >> (8 - best['top']))
        raw = raw_int(win, best['at'], best['size'], best['order'], 'uint', 0)[0]
        cover = range(best['at'], best['at'] + best['size'])
    else:
        idx = numeric[main]
        f = weight_fit(win[idx], yval(main, idx), sorted(sbits))
        if f is None:
            # numbers without a rule: a pattern for each
            t = table_fit(win, vals, mask) if len(sbytes) == 1 and refs is None else None
            if t:
                return dict(kind='table', at=sbytes[0], size=1, mask=mask[sbytes[0]], codes={c[0]: v for c, v in t.items()})
            return None
        out.update(kind='bits', sign=f['sign'], weights=f['weights'], unit=Fraction(1, 10 ** dec[main]), full_rank=f['full_rank'],
                   limit=int(np.abs(yval(main, idx)).max()))
        out['classes'][main] = {}
        if len(classes) > 1:
            return None
        return out
    # the other texts: a value of their own, or a switch bit somewhere else
    normal = {int(r) for k, idx in numeric.items() for r in raw[idx]}
    switch = None
    for k, idx in classes.items():
        if k in numeric:
            continue
        own = {int(r) for r in raw[idx]}
        if len(own) == 1 and not own & normal:
            out['classes'][k] = dict(raw=own.pop())
            continue
        allbits = bits_of(win)
        found = [s for s in sbits if s // 8 not in cover and len(set(allbits[idx, s])) == 1 and
                 all((allbits[i2, s] != allbits[idx[0], s]).all() for i2 in numeric.values())]
        if len(found) != 1:
            return None
        switch = found[0]
        out['classes'][k] = dict(switch=int(allbits[idx[0], switch]))
    if switch is not None:
        out['switch'] = switch
    return out


def same_place(c, d):
    return all(c[k] == d[k] for k in ('at', 'size', 'order', 'kind', 'top'))


def describe(c, base):
    return '%s, %s end first, %d byte(s) from %d' % (c['kind'], c['order'], c['size'], c['at'] + base)


def settle(fields):
    """Several places can explain a number when a neighbour's byte happens to have the right digit. A byte belongs to one field only."""
    alone = [r for r in fields if not any(c['at'] != r['at'] for c in r.get('alternatives', []))]
    taken = {p for r in alone if 'at' in r for p in range(r['at'], r['at'] + r.get('size', 1))}
    for r in fields:
        if r in alone:
            continue
        here = {k: r[k] for k in ('at', 'size', 'order', 'kind')}
        free = [c for c in [here] + r['alternatives'] if not taken & set(range(c['at'], c['at'] + c['size']))]
        if free:
            r['overlap'] = [describe(c, 0) for c in [here] + r['alternatives'] if c not in free]
            r.update(free[0])
            r['alternatives'] = free[1:]


def text_fit(win, vals, starts, limit):
    """Where a text is and how characters are written. Returns fits with a map byte -> character that holds in every row."""
    out = []
    rows = [(w, v) for w, v in zip(win, vals) if v and v.isascii() and '?' not in v]
    longest = max(len(v) for _, v in rows)
    for a in starts:
        if a < 0 or a + longest > win.shape[1]:
            continue
        m, ok = {}, True  # byte -> character; two bytes may be shown as one character, not the other way round
        for w, v in rows:
            for i, c in enumerate(v):
                if m.setdefault(int(w[a + i]), c) != c:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            continue
        ends = {int(w[a + len(v)]) for w, v in rows if len(v) < longest}
        if ends & set(m):
            continue
        out.append(dict(at=a, size=longest, map=m, ends=sorted(ends)))
    return out


def codec_fit(pairs):
    """pairs: bytes and the text the CPS shows for them. Which code pages say the same? A pair of bytes that a page doesn't have is one '?'."""
    out = []
    for name in CODECS:
        extra = {}
        ok = True
        for raw, text in pairs:
            if decode_text(raw, name, extra) == text:
                continue
            # one byte of its own that the page doesn't have
            for k, x in enumerate(raw):
                front = decode_text(raw[:k], name, extra)
                if x < 0x80 or extra or not text.startswith(front) or len(text) <= len(front) or text[len(front)] == '?':
                    continue
                if decode_text(raw, name, {x: text[len(front)]}) == text:
                    extra = {x: text[len(front)]}
                    break
            else:
                ok = False
                break
        if ok:
            out.append((name, extra))
    return out


def decode_text(raw, codec, extra):
    out, i = '', 0
    while i < len(raw):
        if raw[i] in extra:
            out += extra[raw[i]]
            i += 1
            continue
        for n in (1, 2, 3, 4):
            try:
                out += raw[i:i + n].decode(codec)
                i += n
                break
            except UnicodeDecodeError:
                pass
        else:
            out += '?'
            i += 1 if raw[i] < 0x80 or codec in ('latin-1',) else 2
    return out


def fmt_rule(texts):
    """How numbers are written: digits in front, digits behind the point, fixed or as many as needed."""
    nums = [t for t in texts]
    lead = max(len(t.lstrip('-').split('.')[0]) for t in nums)
    zero = [t for t in nums if len(t.lstrip('-').split('.')[0]) > 1 and t.lstrip('-')[0] == '0']
    decs = {len(t.split('.')[1]) if '.' in t else 0 for t in nums}
    fixed = len(decs) == 1
    return dict(min_digits=lead if zero else 1, decimals=max(decs), fixed_decimals=fixed)


# ---------------------------------------------------------------- the fields of a list

def modal(l, sel):
    """The most common cells of a sample, without name and number."""
    c = collections.Counter(tuple(l.cells[i][l.name_col + 1:]) for i in sel)
    return c.most_common(1)[0][0]


def one_change(l):
    """Bits that change in rows that differ from the usual row of their sample in one column. Per column: bits and example rows.
    A value that was tried in several places has to change the same bits in all of them: a real field moves with its row."""
    seen = {}
    shows = collections.defaultdict(list)
    first = l.name_col + 1
    allbits = np.unpackbits(l.win, axis=1, bitorder='little')
    for s in np.unique(l.sample):
        sel = [i for i in np.flatnonzero(l.sample == s) if l.cells[i]]
        if len(sel) < 3:
            continue
        usual = modal(l, sel)
        same = [i for i in sel if tuple(l.cells[i][first:]) == usual]
        if len(same) < 2:
            continue
        ref = allbits[same].mean(axis=0) > 0.5
        for i in sel:
            d = [j for j, (x, y) in enumerate(zip(l.cells[i][first:], usual)) if x != y]
            if len(d) != 1:
                continue
            # the record itself and up to the neighbour's name
            h = l.header[first + d[0]]
            key = (h, usual[d[0]], l.cells[i][first + d[0]])
            changed = set(np.flatnonzero(allbits[i] != ref).tolist())
            seen[key] = seen[key] & changed if key in seen else changed
            shows[h].append(i)
    bits = collections.defaultdict(set)
    for (h, _, _), c in seen.items():
        bits[h] |= c
    return bits, shows


def list_refs(l, vals, others):
    """Is this a column with names of another list? Returns the list and the item's number for each row."""
    texts = {v for v in vals if v}
    for o in others:
        num = np.full(len(vals), -1)
        cache = {}
        hit = set()
        for i, v in enumerate(vals):
            if not v:
                continue
            s = l.b.names[l.sample[i]]
            if s not in cache:
                e = l.b.exports[s].get(o.file, [])
                c = collections.Counter(r[o.name_col].strip('\t') for r in e)
                cache[s] = {r[o.name_col].strip('\t'): q for r, q in zip(e, o.present.get(s, [])) if c[r[o.name_col].strip('\t')] == 1}
            q = cache[s].get(v)
            if q:
                num[i] = q
                hit.add(v)
        if len(hit) >= 2 and len(texts - hit) <= 1:
            return o, num
    return None, None


def window_column(l, file, field):
    """A column that only a window shows, for records whose number is known. Rows without a line in results.csv get None."""
    shown = {}
    usual = None
    for r in l.b.results:
        if r['File'] == file and r['Field'] == field and r['Row']:
            usual = r['Baseline']
            if r['Exported']:
                shown[r['Group'] + '/' + r['Sample'], int(r['Row'])] = r['Exported']
    # samples without such lines: "channel windows with Next: Mode = - x196, AM x1" after "open Channels / NAME" in the input settings
    told = {n for n, _ in shown}
    for n in l.present:
        opened = None
        for st in l.b.steps[n]:
            m = re.match(r'^open \S+ / (.*)$', st)
            if m:
                opened = m.group(1)
            m = re.match(r'^channel windows with Next: %s = (.*)$' % re.escape(field), st)
            if m and n not in told and opened:
                names = {}
                for i in np.flatnonzero(l.sample == l.b.index[n]):
                    names[l.col[l.header[l.name_col]][i]] = int(l.slot[i])
                walk = [q for q in l.present[n] if q >= names[opened]]
                todo = [w for part in m.group(1).split(', ') for w in [part.rsplit(' x', 1)[0]] * int(part.rsplit(' x', 1)[1])]
                for q, w in zip(walk, todo):
                    if w != '-':
                        shown[n, q] = w
    return np.array([shown.get((l.b.names[s], int(k))) for s, k in zip(l.sample, l.slot)], dtype=object), usual


def solve_mode(l, file, field):
    """A field with more choices in the window than in the CSV. The CSV's words are matched to the window's by their first letters."""
    shown, usual = window_column(l, file, field)
    if usual is None:
        return None
    best = None
    for h in l.header[l.name_col + 1:]:
        words = {v for v in l.col[h] if v}
        twin = [w for w in words if w.startswith(usual)]
        if len(twin) == 1 and len(words) == 2:
            best = (h, twin[0])
    if best is None:
        return None
    h, twin = best
    vals = np.array([s if s else usual if c == twin else c for s, c in zip(shown, l.col[h])], dtype=object)
    sel = np.flatnonzero(l.good)
    zero = -l.lo
    win = l.win[sel][:, zero:zero + l.stride]
    cand = table_search(win, list(vals[sel]))
    if not cand:
        return None
    k, m = cand[0]
    t = table_fit(win, list(vals[sel]), {k: m})
    table = {}
    for c, v in t.items():
        rows = sel[(win[:, k] & m) == c[0]]
        table[c[0]] = {l.col[h][i] for i in rows}
    if any(len(v) != 1 for v in table.values()):
        return None
    where = dict(kind='table', at=k + zero, size=1, mask=m, places_that_fit=len(cand))
    return h, dict(where, codes={c: next(iter(v)) for c, v in table.items()}), dict(where, codes={c[0]: v for c, v in t.items()}), vals


def solve_list(l, others):
    b = l.b
    fields = {}
    good = np.flatnonzero(l.good)
    zero = -l.lo  # window column of the name
    in_rec = range(zero, zero + l.stride)

    # name
    vals = l.col[l.header[l.name_col]]
    fit = [f for f in text_fit(l.win[good], vals[good], [zero], None)][0]
    fields[l.header[l.name_col]] = dict(kind='text', **fit)
    name_bytes = set(range(fit['at'], fit['at'] + fit['size']))

    bits, shows = one_change(l)
    # columns that belong together: the same word with a number behind it
    groups = collections.OrderedDict()
    for h in l.header[l.name_col + 1:]:
        m = re.match(r'^(.*?)(\d+)$', h)
        groups.setdefault(m.group(1) if m else h, []).append(h)
    for g, cols in groups.items():
        if len(cols) >= 5:
            fields[g + '1-%d' % len(cols)] = solve_array(l, cols, others)
            continue
        for h in cols:
            vals = l.col[h]
            sel = np.array([i for i in good if vals[i] != ''], dtype=int)
            sb = {x for x in bits.get(h, ()) if x // 8 not in name_bytes and x // 8 in in_rec}
            fields[h] = solve_column(l, h, sel, sb, others)
            fields[h]['shown_by_single_changes'] = [l.where(i) for i in shows.get(h, [])]
    return fields


def solve_column(l, h, sel, sb, others):
    vals = l.col[h]
    blank = l.good & (vals == '')
    o, num = list_refs(l, vals, others)
    if o is not None:
        r = solve(l.win[sel], list(vals[sel]), sb, num[sel]) if sb else None
        if r:
            r['ref'] = o.file
            return r
    texts = {v for v in vals[sel]}
    r = None
    if sb:
        allv = np.flatnonzero(l.good)
        # blank can be a value of its own (nothing entered) or say that the column doesn't apply
        if blank.any() and not blank_rule(l, h):
            r = solve(l.win[allv], list(vals[allv]), sb)
        elif len(sel):
            r = solve(l.win[sel], list(vals[sel]), sb)
    if r is None and any(not NUM.match(t) for t in texts) and sb:
        allv = np.flatnonzero(l.good) if not blank_rule(l, h) else sel
        fits = text_fit(l.win[allv], vals[allv], sorted({x // 8 for x in sb}), None)
        fits = [f for f in fits if f['at'] == min(x // 8 for x in sb)]
        if fits:
            r = dict(kind='text', **fits[0])
    if r is None:
        # no row differs in this column alone: look at every bit of the record
        lo = -l.lo
        cand = table_search(l.win[sel][:, lo:lo + l.stride], list(vals[sel]))
        if cand:
            k, m = cand[0]
            t = table_fit(l.win[sel][:, lo:lo + l.stride], list(vals[sel]), {k: m})
            r = dict(kind='table', at=k + lo, size=1, mask=m, codes={c[0]: v for c, v in t.items()}, places_that_fit=len(cand))
    return r or dict(kind='unknown', bits=sorted(sb))


def blank_rule(l, h):
    """Which value of another column makes this one blank in every row?"""
    vals = l.col[h]
    good = np.flatnonzero(l.good)
    blank = {i for i in good if vals[i] == ''}
    if not blank:
        return None
    for g in l.header[:]:
        if g == h or l.header.index(g) <= l.name_col:
            continue
        other = l.col[g]
        on = {other[i] for i in blank}
        if len(on) == 1 and '' not in on and all(other[i] not in on for i in good if i not in blank):
            return dict(column=g, value=on.pop())
    return None


def solve_array(l, cols, others):
    good = np.flatnonzero(l.good)
    flat = [(i, k, l.col[c][i]) for k, c in enumerate(cols) for i in good]
    o = None
    nums = {}
    for k, c in enumerate(cols):
        for cand in others:
            q, n = list_refs(l, l.col[c], [cand])
            if q is not None:
                o = q
                nums[k] = n
                break
    if o is None:
        return dict(kind='unknown')
    # members after the second column may name only a few items: fill in from the same list
    for k, c in enumerate(cols):
        if k not in nums:
            v = l.col[c]
            n = np.full(len(v), -1)
            cache = {}
            for i in good:
                if v[i]:
                    s = l.b.names[l.sample[i]]
                    if s not in cache:
                        e = l.b.exports[s][o.file]
                        cnt = collections.Counter(r[o.name_col].strip('\t') for r in e)
                        cache[s] = {r[o.name_col].strip('\t'): q for r, q in zip(e, o.present[s]) if cnt[r[o.name_col].strip('\t')] == 1}
                    n[i] = cache[s].get(v[i], -1)
            nums[k] = n
    n = np.stack([nums[k] for k in range(len(cols))], axis=1)[good]
    blank = np.stack([l.col[c] == '' for c in cols], axis=1)[good]
    win = l.win[good]
    fits = []
    for w in (1, 2, 3, 4):
        for step in range(w, 9):
            for a in range(win.shape[1] - step * (len(cols) - 1) - w + 1):
                for order in (('little',) if w == 1 else ('little', 'big')):
                    ok = True
                    empty = None
                    for k in range(len(cols)):
                        raw = raw_int(win, a + k * step, w, order, 'uint', 0)[0]
                        m = n[:, k] >= 0
                        if (raw[m] != n[m, k]).any():
                            ok = False
                            break
                        e = np.unique(raw[blank[:, k]])
                        if len(e) > 1 or (len(e) == 1 and empty not in (None, int(e[0]))):
                            ok = False
                            break
                        if len(e):
                            empty = int(e[0])
                    if ok:
                        fits.append(dict(kind='array', at=a, size=w, step=step, order=order, count=len(cols), empty=empty, ref=o.file,
                                         raw_max=int(n.max())))
        if fits:
            break
    if not fits:
        return dict(kind='unknown')
    fits[0]['alternatives'] = len(fits) - 1
    fits[0]['unique'] = len(fits) == 1
    gap = [i for i in range(len(good)) if (np.diff(blank[i].astype(int)) < 0).any()]
    fits[0]['blank_before_a_member'] = len(gap)
    return fits[0]


# ---------------------------------------------------------------- which records are in use

def solve_use(l):
    """Looks in the whole file for a bit or a byte that says whether a record is in use."""
    b = l.b
    names = list(l.present)
    idx = np.array([b.index[n] for n in names])
    seen = {}
    for i, k in enumerate(idx):
        seen.setdefault(hashlib.md5(b.data[k].tobytes()).digest(), i)
    first = sorted(seen.values())
    idx = idx[first]
    data = b.data[idx]
    names = [names[i] for i in first]
    used = np.zeros((len(names), len(l.slots)), bool)
    for i, n in enumerate(names):
        for s in l.present[n]:
            used[i, s - 1] = True
    vary = np.flatnonzero((data != data[0]).any(axis=0))
    d = data[:, vary]
    test = [s for s in range(len(l.slots)) if used[:, s].any() and not used[:, s].all()]
    # single bits
    rng = np.random.RandomState(1)
    r = rng.randint(1, 2 ** 40, size=len(names)).astype(np.int64)
    hashes = {}
    for bit in range(8):
        h = ((d >> bit) & 1).astype(np.int64).T @ r
        for v, h_ in zip(vary, h):
            hashes.setdefault(int(h_), []).append(int(v) * 8 + bit)
    full = int(r.sum())
    bitc, bytec = {}, {}
    done = {}  # records that are used in the same samples give the same answer
    for s in test:
        key = used[:, s].tobytes()
        if key in done:
            bitc[s], bytec[s] = done[key]
            continue
        k = int(used[:, s].astype(np.int64) @ r)
        bitc[s] = {1: set(hashes.get(k, [])), 0: set(hashes.get(full - k, []))}
        off, on = d[~used[:, s]], d[used[:, s]]
        const = (off == off[0]).all(axis=0) & (on != off[0]).all(axis=0)
        bytec[s] = {int(vary[j]): int(off[0, j]) for j in np.flatnonzero(const)}
        done[key] = bitc[s], bytec[s]
    block_of = {}
    for q, blk in enumerate(l.blocks):
        for s in range(blk['first'] - 1, blk['first'] - 1 + blk['count']):
            block_of[s] = (q, s - blk['first'] + 1, blk['position'])
    found = []
    # one bit per record at a fixed step, at the same distance from the start of every block
    step_list = {}
    for sense in (1, 0):
        for msb in (0, 1):
            def addr(x):
                return x if not msb else (x // 8) * 8 + 7 - x % 8
            s0, s1 = test[0], next((s for s in test[1:] if block_of[s][0] == block_of[test[0]][0]), None)
            if s1 is None:
                continue
            for x in bitc[s0][sense]:
                for y in bitc[s1][sense]:
                    q, rem = divmod(addr(y) - addr(x), block_of[s1][1] - block_of[s0][1])
                    if rem or q == 0:
                        continue
                    base = addr(x) - q * block_of[s0][1] - 8 * block_of[s0][2]
                    if all(addr(base + 8 * block_of[s][2] + q * block_of[s][1]) in bitc[s][sense] for s in test):
                        found.append(dict(kind='bit', used=sense, bit_step=q, high_bit_first=bool(msb), base=base))
    for x, c in bytec[test[0]].items():
        s0 = test[0]
        s1 = next((s for s in test[1:] if block_of[s][0] == block_of[s0][0]), None)
        if s1 is None:
            continue
        for y, c1 in bytec[s1].items():
            if c1 != c:
                continue
            q, rem = divmod(y - x, block_of[s1][1] - block_of[s0][1])
            if rem or q == 0:
                continue
            base = x - q * block_of[s0][1] - block_of[s0][2]
            if all(bytec[s].get(base + block_of[s][2] + q * block_of[s][1]) == c for s in test):
                found.append(dict(kind='byte', unused_value=c, step=q, base=base))
    uniq = []
    for f in found:
        if f not in uniq:
            uniq.append(f)
    # a mark that has a place of its own first, then the first byte of the record
    uniq.sort(key=lambda f: (0 if f['kind'] == 'bit' and f['bit_step'] == 1 else 1 if f['kind'] == 'byte' and f['step'] == 1 else 2,
                             abs(f['base'])))
    return uniq, len(names), [s + 1 for s in range(len(l.slots)) if s not in test]


def use_position(l, u, s):
    """Byte and bit mask of the mark for record s (from 1)."""
    for blk in l.blocks:
        if blk['first'] <= s < blk['first'] + blk['count']:
            k = s - blk['first']
            if u['kind'] == 'bit':
                x = u['base'] + 8 * blk['position'] + u['bit_step'] * k
                return x // 8, 1 << ((7 - x % 8) if u['high_bit_first'] else x % 8)
            return u['base'] + blk['position'] + u['step'] * k, 0xff


def member_count(l, u, arr):
    """If the mark is a byte, does it also say how many members the record has?"""
    n = []
    for i in range(len(l.sample)):
        if l.cells[i]:
            p, _ = use_position(l, u, int(l.slot[i]))
            n.append((int(l.b.data[l.sample[i], p]), sum(1 for c in l.cells[i][l.name_col + 1:] if c)))
    raw = np.array([x for x, _ in n], dtype=np.int64)
    y = np.array([y for _, y in n], dtype=np.int64)
    f = linear(raw, y)
    return (int(f[0]), int(f[1]), int(y.min()), int(y.max())) if f else None


# ---------------------------------------------------------------- windows

def window_series(b):
    """Fields that were typed in a window: for every field the samples of its series, with the value each one shows."""
    out = collections.OrderedDict()
    series = collections.defaultdict(list)
    for r in b.results:
        if r['File'].endswith('.csv') or r['File'] == 'Channel window' or r['File'].startswith('APRS>') or r['Sample'] in EXCLUDED:
            continue
        # the samples of one series follow each other from one start
        series[(r['Group'], r['Sample'].rsplit('-', 1)[0])].append(r)
    for (grp, ser), rows in series.items():
        base = {}
        for r in rows:
            if r['Test'] == 'base':
                base[r['Field']] = (r['Exported'], grp + '/' + r['Sample'])
        for f in base:
            out.setdefault((rows[0]['File'], f), []).append((grp, ser, rows, base))
    return out


def solve_window_field(b, file, field, series, lists):
    """All samples of the series, each with the value this field has in it."""
    idx, vals, own, entered, single = [], [], [], [], set()
    for grp, ser, rows, base in series:
        start, bs = base[field]
        ref = b.data[b.index[bs]]
        for r in rows:
            n = grp + '/' + r['Sample']
            mine = r['Field'] == field
            if mine and r['Sample'] in MISREAD:
                continue
            v = r['Exported'] if mine else start
            idx.append(b.index[n])
            vals.append(v)
            own.append(mine and r['Test'] != 'base')
            entered.append(r['Entered'] if mine else '@first')
            if own[-1]:
                x = b.data[idx[-1]] ^ ref
                for p in np.flatnonzero(x):
                    single |= {8 * int(p) + q for q in range(8) if x[p] >> q & 1}
    if not single:
        return dict(kind='unknown', bits=[]), own, idx, vals, entered
    lo, hi = min(single) // 8 - 4, max(single) // 8 + 5
    lo = max(0, lo)
    note = None
    win = b.data[np.array(idx)][:, lo:hi]
    sb = {x - 8 * lo for x in single}
    shift = 0
    # a window that shows the same whatever was chosen: use the position in the list instead
    o_vals = [v for v, m in zip(vals, own) if m]
    if len(set(o_vals)) == 1 and len(o_vals) > 2 and {base[field][0] for _, _, _, base in series} == set(o_vals):
        note = 'the window always shows %r; the position in the list that was chosen is used instead' % o_vals[0]
        first = o_vals[0]
        num = np.array([int(e[1:]) - 1 if e.startswith('#') else 0 for e in entered])
        r = None
        for w in (1, 2):
            for a in range(win.shape[1] - w + 1):
                for order in ('little', 'big')[:w]:
                    raw = raw_int(win, a, w, order, 'uint', 0)[0]
                    if r is None and (raw == num % 256 ** w).all():
                        r = dict(kind='uint', at=a, size=w, order=order, top=0,
                                 classes={'@ref': dict(scale=Fraction(1), offset=Fraction(0), raw_min=1, raw_max=int(raw.max())),
                                          first: dict(raw=0)})
        if r:
            r['ref'] = next((l.file for l in lists if l.file.startswith(field)), None)
        r = r or dict(kind='unknown', bits=sorted(sb))
    else:
        # names of a list
        r = None
        for l in lists:
            for s in {b.names[i].split('/')[0] for i in idx}:
                pass
            nm = {}
            e = b.exports[l.slot_sample][l.file]
            for q, row in enumerate(e):
                nm[row[l.name_col]] = q + 1
            hit = {v for v in vals if v in nm}
            if len(hit) >= 2 and len(set(vals) - hit) <= 1:
                num = np.array([nm.get(v, -1) for v in vals])
                r = solve(win, vals, sb, num)
                if r:
                    r['ref'] = l.file
                    break
        if r is None:
            r = solve(win, vals, sb)
        if r is None:
            fits = [f for f in text_fit(win, vals, [min(sb) // 8], None)]
            if fits:
                r = dict(kind='text', **fits[0])
        if r is None:
            r = dict(kind='unknown', bits=sorted(sb))
    move(r, lo)
    if note:
        r['note'] = note
    return r, own, idx, vals, entered


def move(r, by):
    """From places in the piece that was searched to places in the file or the record."""
    if 'at' in r:
        r['at'] += by
    for c in r.get('alternatives', []) if r['kind'] != 'array' else []:
        c['at'] += by
    if 'switch' in r:
        r['switch'] += 8 * by
    if r.get('sign') is not None:
        r['sign'] += 8 * by
    if 'weights' in r:
        r['weights'] = [(x + 8 * by, w) for x, w in r['weights']]
    if 'bits' in r:
        r['bits'] = [x + 8 * by for x in r['bits']]
    return r


def field_bits(r):
    """Bits that belong to a field, relative to the same start as the field."""
    k = r['kind']
    if k == 'unknown':
        return set()
    if k == 'table':
        return {8 * r['at'] + i for i in range(8) if r['mask'] >> i & 1}
    if k == 'bits':
        return {x for x, _ in r['weights']} | ({r['sign']} if r['sign'] is not None else set())
    if k == 'array':
        return {8 * (r['at'] + i * r['step'] + j) + q for i in range(r['count']) for j in range(r['size']) for q in range(8)}
    s = {8 * r['at'] + i for i in range(8 * r['size'])}
    if 'switch' in r:
        s.add(r['switch'])
    return s


# ---------------------------------------------------------------- report

def runs(a):
    a = sorted(a)
    out = []
    for x in a:
        if out and x == out[-1][1] + 1:
            out[-1][1] = x
        else:
            out.append([x, x])
    return out


def bitname(x, word='offset'):
    return {word: x // 8, 'bit': x % 8}


def frac(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else '%d/%d' % (x.numerator, x.denominator)


def encoding_json(r, texts, word='offset'):
    """The field as it goes in layout.json. texts: all values seen, for the way numbers are written."""
    k = r['kind']
    j = {'encoding': k}
    if k == 'table':
        j.update(size=1, mask=r['mask'], codes=[{'code': c, 'value': v} for c, v in sorted(r['codes'].items())])
    elif k == 'text':
        odd = {x: c for x, c in r['map'].items() if ord(c) != x}
        j.update(size=r['size'], end_marks=r['ends'])
        if len(odd) * 2 > len(r['map']):  # not ASCII: a code of its own for every character
            j['characters'] = [{'code': x, 'value': c} for x, c in sorted(r['map'].items())]
        if len(odd) * 2 <= len(r['map']) and any(x < 32 for x in r['map']):
            j['control_characters_seen'] = sorted(x for x in r['map'] if x < 32)
        if odd and len(odd) * 2 <= len(r['map']):
            j['shown_as'] = [{'code': x, 'value': c} for x, c in sorted(odd.items())]
    elif k == 'array':
        j.update(size=r['size'], order=r['order'], step=r['step'], count=r['count'], empty=r['empty'], ref=r['ref'], raw_max=r['raw_max'])
    elif k == 'bits':
        j.update(limit=r['limit'], weights=[dict(bitname(x, word), weight=w) for x, w in sorted(r['weights'], key=lambda t: t[1])], unit=frac(r['unit']))
        if r['sign'] is not None:
            j['sign'] = bitname(r['sign'], word)
        j['write'] = fmt_rule([t for t in texts if NUM.match(t)])
    elif k in ('uint', 'bcd'):
        j.update(size=r['size'], order=r['order'])
        if r['top']:
            j['top_bits_apart'] = r['top']
        if r.get('ref'):
            j['ref'] = r['ref']
        if 'switch' in r:
            j['switch'] = bitname(r['switch'], word)
        cl = []
        for name, c in r['classes'].items():
            e = {'shape': name}
            for q in ('raw', 'raw_min', 'raw_max', 'top_bits', 'switch'):
                if q in c:
                    e[q] = c[q]
            if 'scale' in c:
                e['scale'] = frac(c['scale'])
                e['offset'] = frac(c['offset'])
                if name != '@ref':
                    e['write'] = fmt_rule([shape(t)[1] for t in texts if shape(t)[0] == name])
            cl.append(e)
        # texts that have a value of their own come first
        cl.sort(key=lambda e: 'raw' not in e)
        j['classes'] = cl
    if k != 'array' and r.get('alternatives'):
        j['also_fits'] = [describe(c, 0) for c in r['alternatives']]
    if r.get('overlap'):
        j['fits_but_overlaps'] = r['overlap']
    if r.get('note'):
        j['note'] = r['note']
    return j


def tested(b, file, fields):
    """Tests, and entered values that didn't come back, from results.csv."""
    if not hasattr(b, 'by_field'):
        b.by_field = collections.defaultdict(list)
        for r in b.results:
            b.by_field[r['File'], r['Field']].append(r)
    rows = [r for x in fields for r in b.by_field[file, x]]
    tests = {r['Test'] for r in rows} - {'-', 'base'}
    lost = [(r['Entered'], r['Exported'], r['Result']) for r in rows if r['Result'] in ('changed', 'dropped', 'missing')]
    return sorted(tests), lost


# ---------------------------------------------------------------- the whole layout

LIST_ORDER = ['Channels.csv', 'Contacts.csv', 'TG_Lists.csv', 'Zones.csv', 'DTMF.csv', 'APRS.csv']
_shared = {}
_states = {}


def _part(job):
    """One independent piece of the search, run in a process of its own."""
    b, lists = _shared['b'], _shared['lists']
    kind, key = job
    if kind == 'fields':
        l = lists[key]
        return solve_list(l, [o for o in lists.values() if o is not l])
    if kind == 'use':
        return solve_use(lists[key])
    if kind == 'mode':
        return solve_mode(lists[key], 'Channel window', 'Mode')
    if kind == 'windows':
        out = []
        for (file, field), series in window_series(b).items():
            r, own, idx, vals, entered = solve_window_field(b, file, field, series, list(lists.values()))
            out.append((file, field, series, r, own, idx, vals, entered))
        return out


def state_after(steps, prefix):
    """The last value given to every field of a window, from the input settings, with the item that was open."""
    key = (id(steps), prefix)
    if key in _states:
        return _states[key]
    out, opened = {}, None
    _states[key] = out
    for st in steps:
        if prefix not in st and not st.startswith('open '):
            continue
        m = re.match(r'^open (.*) / (.*)$', st)
        if m:
            opened = m.group(2)
        m = re.match(r'^%s / (.*?) = (.*)$' % re.escape(prefix), st)
        if m:
            out[m.group(1), opened] = m.group(2)
    return out


def record_of(l, sample, name):
    raw = name.encode('ascii')
    d = l.b.data[l.b.index[sample]]
    hit = [q + 1 for q, p in enumerate(l.slots) if d[p:p + len(raw)].tobytes() == raw]
    return hit[0] if len(hit) >= 1 else None


def window_only_in_record(l, rows):
    """rows: (sample, record, value). A field of a list's record that no CSV column shows: the shortest run of bits that fits."""
    pos = np.array([l.slots[q - 1] for _, q, _ in rows])
    idx = np.array([l.b.index[s] for s, _, _ in rows])
    win = l.b.data[idx[:, None], pos[:, None] + np.arange(l.stride)]
    vals = [v for _, _, v in rows]
    cand = table_search(win, vals)
    if len(cand) != 1:
        return dict(kind='unknown', bits=[], places_that_fit=len(cand))
    k, m = cand[0]
    return dict(kind='table', at=k, size=1, mask=m, codes={c[0]: v for c, v in table_fit(win, vals, {k: m}).items()}, places_that_fit=1)


def rows_text(shows):
    """{'sample': 'rows 2-9, 12'}"""
    per = collections.OrderedDict()
    for w in shows:
        per.setdefault(w['sample'], []).append(w['row'])
    return {s: ', '.join('%d' % x if x == y else '%d-%d' % (x, y) for x, y in runs(set(r))) for s, r in per.items()}


def number_gaps(r, seen):
    """Bits of a number that never changed: digits that stayed the same, or holes below the highest bit that did change."""
    if r['kind'] not in ('uint', 'bcd', 'bits'):
        return []
    if r['kind'] == 'bits':
        return []
    w = r['size']
    part = seen[:, r['at']:r['at'] + w]
    if r['order'] == 'big':
        part = part[:, ::-1]
    bits = np.unpackbits(part, axis=1, bitorder='little')
    if r['top']:
        bits = bits[:, :8 * w - r['top']]
    lo, hi = bits.min(axis=0), bits.max(axis=0)
    move = lo != hi
    gaps = []
    group = 4 if r['kind'] == 'bcd' else bits.shape[1]
    for g in range(0, bits.shape[1], group):
        mv, one = move[g:g + group], lo[g:g + group]
        top = max(np.flatnonzero(mv), default=-1)
        hole = [i for i in range(len(mv)) if not mv[i] and (one[i] or i < top)]
        if hole:
            what = 'digit %d from the right' % (g // 4 + 1) if r['kind'] == 'bcd' else 'the number'
            gaps.append('%s: bit(s) %s never changed' % (what, ', '.join(str(i) for i in hole)))
    return gaps


def tab_rule(cells):
    """When does the CPS write a tab in front of a cell?"""
    with_tab = {c[1:] for c in cells if c.startswith('\t')}
    without = {c for c in cells if c and not c.startswith('\t')}
    if not with_tab:
        return 'never'
    if not without:
        return 'always'
    if all(NUM.match(c) for c in with_tab) and not any(NUM.match(c) for c in without):
        return 'numbers'
    return 'unclear'


def build(b):
    import multiprocessing
    lists = {f: List(b, f) for f in LIST_ORDER}
    if set(lists) != set(b.header):
        raise SystemExit('other CSV files than expected: %s' % sorted(b.header))
    log('records placed')
    _shared.update(b=b, lists=lists)
    jobs = [('fields', f) for f in LIST_ORDER] + [('use', f) for f in LIST_ORDER] + [('mode', 'Channels.csv'), ('windows', None)]
    with multiprocessing.get_context('fork').Pool(b.jobs) as pool:
        res = dict(zip(jobs, pool.map(_part, jobs, chunksize=1)))
    log('searches done')

    n_files = len(b.names)
    vary = np.zeros(b.size, np.uint8)  # bits that differ between samples
    for i in range(1, n_files):
        vary |= b.data[i] ^ b.data[0]
    owned = np.zeros(b.size, np.uint8)
    in_list = np.zeros(b.size, bool)

    layout = collections.OrderedDict()
    layout['about'] = ('Layout of .g77 files, worked out by analyse.py from the samples only. Positions count from 0. Offsets count from '
                       'the start of a record. bit 0 is the lowest bit of a byte.')
    with open(os.path.join(b.root, 'SHA256SUMS'), 'rb') as f:
        layout['samples'] = {'files': n_files, 'SHA256SUMS': hashlib.sha256(f.read()).hexdigest()}
    layout['file_size'] = b.size
    layout['lists'] = []
    layout['windows'] = []
    parts = {}

    # ---- lists
    codec_votes = {}
    tab_seen = set()
    for f in LIST_ORDER:
        l = lists[f]
        zero = -l.lo
        fields = res['fields', f]
        for r in fields.values():
            move(r, -zero)
        extra = []
        if f == 'Channels.csv':
            mode = res['mode', f]
            if mode:
                h, csv_field, win_field, mvals = mode
                shows = fields[h].get('shown_by_single_changes', [])
                fields[h] = move(csv_field, -zero)
                fields[h]['shown_by_single_changes'] = shows
                extra.append(('Channel window', 'Mode', move(win_field, -zero), mvals))
        # windows of single items
        if f == 'Channels.csv':
            rows = []
            for n in b.names:
                for (field, item), v in state_after(b.steps[n], 'Channel').items():
                    if field == 'Force DMO':
                        rows.append((n, record_of(l, n, item), v))
            if rows:
                extra.append(('Channel window', 'Force DMO', window_only_in_record(l, rows), rows))
        per = collections.defaultdict(list)
        stem = f.split('.')[0]
        for r in b.results:
            if r['File'].startswith(stem + '>'):
                n = r['Group'] + '/' + r['Sample']
                per[r['Field']].append((n, record_of(l, n, r['File'].split('>')[1]), r['Exported']))
        for field, rows in per.items():
            extra.append((stem + '>', field, window_only_in_record(l, rows), rows))

        uses, n_use, untested = res['use', f]
        if len(uses) != 1:
            raise SystemExit('%s: %d rules for used records fit these samples: %s' % (f, len(uses), uses[:4]))
        u = uses[0]
        rec_owned = np.zeros(l.stride, np.uint8)
        raw_cols = {h: [r[j] for e in b.exports.values() if f in e for r in e[f] if j < len(r)] for j, h in enumerate(l.header)}
        used_rows = l.win[:, zero:zero + l.stride]
        out_fields = []

        def add(name, r, columns, kind_of='csv', window=None, vals=None, shown=None):
            bits = field_bits(r)
            for x in bits:
                rec_owned[x // 8] |= 1 << (x % 8)
            j = collections.OrderedDict(name=name)
            if window:
                j['window'] = window
            if columns:
                j['columns'] = columns
            if bits:
                j['offset'] = r.get('at', min(bits) // 8)
                j['position'] = l.blocks[0]['position'] + j['offset']
            texts = []
            for c in columns or []:
                texts += [v for v in l.col[c] if v]
            j.update(encoding_json(r, sorted(set(texts))))
            if 'ref' in j and j['ref'] == f:
                raise SystemExit('a list that refers to itself')
            gaps = []
            if r['kind'] == 'unknown':
                j['grade'] = 'Unknown'
            else:
                gaps += number_gaps(r, used_rows)
                if r.get('places_that_fit', 1) > 1:
                    gaps.append('%d places fit' % r['places_that_fit'])
                if r['kind'] == 'text' and 'characters' not in j:
                    have = {ord(c) for v in texts for c in v} | {c['code'] for c in j.get('shown_as', [])}
                    miss = [chr(x) for x in range(32, 127) if x not in have]
                    if miss:
                        gaps.append('characters not seen in the export: %s' % ' '.join(miss))
                    gaps.append('characters outside ASCII: only a few were tried, and the CPS changes most of them')
                if columns and r['kind'] == 'text':
                    pass
                ch = r.get('shown_by_single_changes')
                if ch and len({x['record'] for x in ch}) < 2:
                    gaps.append('changed in one record only')
                if r['kind'] == 'table' and shown is None:
                    v2 = vals if vals is not None else l.col[columns[0]]
                    for c, v in sorted(r['codes'].items()):
                        at = {int(l.slot[i]) for i in np.flatnonzero((used_rows[:, r['at']] & r['mask']) == c) if v2[i] not in (None, '')}
                        if len(at) < 2:
                            gaps.append('%s in one record only' % (v or 'blank'))
                if shown is not None:
                    recs = {q for _, q, _ in shown}
                    if name == 'Force DMO' and mode:
                        k0, c0 = mode[2]['at'], mode[2]['codes']
                        j['only_in_modes'] = sorted({c0[int(b.data[b.index[s], l.slots[q - 1] + k0]) & mode[2]['mask']] for s, q, _ in shown})
                    if len(recs) < 2:
                        gaps.append('tried in one record only (%s)' % ', '.join(sorted({s for s, _, _ in shown})))
                j['grade'] = 'Partly shown' if gaps else 'Shown'
            if gaps:
                j['gaps'] = gaps
            if columns:
                rules = {tab_rule(raw_cols[c]) for c in columns} - {'never'}
                j['tab'] = rules.pop() if len(rules) == 1 else 'never' if not rules else 'unclear'
                if j['tab'] == 'numbers':
                    tabbed = {x[1:] for c in columns for x in raw_cols[c] if x.startswith('\t')}
                    tab_seen.update(tabbed)
                br = blank_rule(l, columns[0])
                if br:
                    j['blank_when'] = br
                tests, lost = tested(b, f, columns)
                j['tests'] = tests
                keep = collections.Counter()
                for e, x, w in lost:
                    if not (br and x == ''):
                        keep['%s -> %s (%s)' % (e, x or 'blank', w)] += 1
                if keep and r['kind'] != 'array':
                    j['not_kept'] = [k for k, _ in keep.most_common(24)]
            sh = r.get('shown_by_single_changes')
            if sh:
                j['samples_one_change'] = rows_text(sh)
            if r['kind'] == 'table' and shown is None:
                v2 = vals if vals is not None else l.col[columns[0]]
                for c in j['codes']:
                    hit = [i for i in range(len(v2)) if (used_rows[i, r['at']] & r['mask']) == c['code'] and v2[i] not in (None, '')]
                    c['sample'] = '%s record %d' % (b.names[l.sample[hit[0]]], l.slot[hit[0]])
                    c['rows'] = len(hit)
            if shown is not None:
                j['samples'] = sorted({s for s, _, _ in shown})
            else:
                j['rows_checked'] = int(l.good.sum())
                j['samples_checked'] = len(l.present)
            out_fields.append(j)
            return j

        for name, r in fields.items():
            m = re.match(r'^(.*?)1-(\d+)$', name) if r['kind'] == 'array' else None
            add(name, r, ['%s%d' % (m.group(1), k + 1) for k in range(int(m.group(2)))] if m else [name])
        for window, name, r, info in extra:
            if name == 'Mode':
                add(name, r, None, window=window, vals=info)
            else:
                add(name, r, None, window=window, shown=info)

        # code pages
        for j in out_fields:
            if j['encoding'] != 'text' or 'characters' in j or not j.get('columns'):
                continue
            pairs = set()
            swap = {c['code']: c['value'] for c in j.get('shown_as', []) if c['code'] < 128}
            for i in range(len(l.sample)):
                v = l.cells[i] and l.col[j['columns'][0]][i]
                if not v:
                    continue
                raw = used_rows[i, j['offset']:j['offset'] + j['size']].tobytes()
                for e in j['end_marks']:
                    raw = raw.split(bytes([e]))[0]
                if not raw.isascii() or not v.isascii() or '?' in v:
                    pairs.add((raw, v))
            fits = codec_fit(sorted(pairs))
            j['_codecs'] = fits
            j['_odd'] = len(pairs)
            for name, _ in fits:
                codec_votes[name] = codec_votes.get(name, 0) + (1 if 'latin-1' not in dict(fits) else 0)

        entry = collections.OrderedDict(file=f, header=l.header, record_size=l.stride,
                                        blocks=l.blocks, records=len(l.slots), found_in=l.slot_sample,
                                        number_column=l.header[l.key_col] if l.key_col is not None else None)
        # does a line end with an empty cell behind the last column?
        ends = {len(r) - len(l.header) for e in b.exports.values() if f in e for r, c in zip(e[f], range(10 ** 6))}
        entry['empty_cells_behind'] = min(ends)
        # the mark
        mark = collections.OrderedDict()
        p1, m1 = use_position(l, u, 1)
        mark['kind'] = u['kind']
        if u['kind'] == 'bit':
            mark.update(bits_from=[dict(first=blk['first'], count=blk['count'], position=use_position(l, u, blk['first'])[0],
                                        bit=int(np.log2(use_position(l, u, blk['first'])[1]))) for blk in l.blocks],
                        bit_step=u['bit_step'], high_bit_first=u['high_bit_first'], used=u['used'])
        else:
            mark.update(position=p1, step=u['step'], unused_value=u['unused_value'])
            arr = next((r for r in fields.values() if r['kind'] == 'array'), None)
            if arr and u['step'] != l.stride:
                c = member_count(l, u, arr)
                if c:
                    mark['members'] = dict(value='%d * mark %+d' % (c[0], c[1]), factor=c[0], offset=c[1], seen='%d-%d' % (c[2], c[3]))
        mark['samples_compared'] = n_use
        mark['grade'] = 'Partly shown' if untested else 'Shown'
        if untested:
            mark['gaps'] = ['record(s) %s in use in every sample with an export' % ', '.join(map(str, untested))]
        for q in range(1, len(l.slots) + 1):
            p, m = use_position(l, u, q)
            owned[p] |= m
        entry['used_mark'] = mark
        entry['fields'] = out_fields
        layout['lists'].append(entry)
        parts[f] = dict(owned=rec_owned, use=u)
        for p in l.slots:
            owned[p:p + l.stride] |= rec_owned
            in_list[p:p + l.stride] = True

    best = sorted(codec_votes, key=lambda c: (-codec_votes[c], CODECS.index(c)))
    for e in layout['lists']:
        for j in e['fields']:
            if '_codecs' in j:
                fits = dict(j.pop('_codecs'))
                j.pop('_odd')
                if fits:
                    pick = 'latin-1' if 'latin-1' in fits else next(c for c in best if c in fits)
                    j['code_page'] = pick
                    if fits[pick]:
                        j['code_page_extra'] = [{'code': k, 'value': v} for k, v in fits[pick].items()]
                    j['code_pages_that_fit'] = list(fits)
                    top = [c for c in fits if codec_votes.get(c, 0) == max(codec_votes.get(q, 0) for q in fits)]
                    # pages that the lists with the most telling texts leave open
                    j['code_pages_to_agree'] = list(fits) if 'latin-1' in fits else top

    whole = [int(x) for x in tab_seen if re.match(r'-?\d+$', x)]
    layout['tab_before_numbers'] = {'lowest_seen': min(whole), 'highest_seen': max(whole), 'with_decimals_seen': any('.' in x for x in tab_seen)}
    # ---- windows
    offered = collections.defaultdict(set)
    vfo_mode = collections.OrderedDict()
    for file, field, series, r, own, idx, vals, entered in res['windows', None]:
        title = file.split('>')[-1]
        for grp, ser, rows, base in series:
            for n in sorted({grp + '/' + x['Sample'] for x in rows}):
                st = {k: v for (k, _), v in state_after(b.steps[n], title).items()}
                if 'Mode' in st:
                    offered[file, field].add(st['Mode'])
                    vfo_mode.setdefault(file, {})[n] = st['Mode']
    spans = {}
    for file, field, series, r, own, idx, vals, entered in res['windows', None]:
        bits = field_bits(r)
        if bits:
            s = spans.setdefault(file, [min(bits) // 8, max(bits) // 8])
            s[0], s[1] = min(s[0], min(bits) // 8), max(s[1], max(bits) // 8)
    items = list(res['windows', None])
    for w in {x[0] for x in items}:
        settle([x[3] for x in items if x[0] == w])
    for file, per in vfo_mode.items():
        lo, hi = spans[file][0] - 8, spans[file][1] + 9
        names = list(per)
        win = b.data[np.array([b.index[n] for n in names])][:, lo:hi]
        cand = table_search(win, [per[n] for n in names])
        if len(cand) == 1:
            k, m = cand[0]
            r = dict(kind='table', at=k + lo, size=1, mask=m, codes={c[0]: v for c, v in table_fit(win, [per[n] for n in names], {k: m}).items()})
        else:
            r = dict(kind='unknown', bits=[], places_that_fit=len(cand))
        r['note'] = 'the values come from the input settings in provenance.csv'
        items.append((file, 'Mode', None, r, [True] * len(names), [b.index[n] for n in names], [per[n] for n in names], None))
    for file, field, series, r, own, idx, vals, entered in items:
        bits = field_bits(r)
        for x in bits:
            owned[x // 8] |= 1 << (x % 8)
        j = collections.OrderedDict(window=file, name=field)
        if bits:
            j['position'] = r.get('at', min(bits) // 8)
        j.update(encoding_json(r, sorted(set(vals)), 'position'))
        gaps = []
        small = dict(r, at=0)
        if 'at' in r:
            seen = b.data[np.array(idx)[:, None], np.arange(r['at'], r['at'] + r.get('size', 1))]
        if r['kind'] == 'unknown':
            j['grade'] = 'Unknown'
        else:
            gaps += number_gaps(small, seen)
            if r['kind'] == 'uint' and 'ref' not in r and '#' in r['classes']:
                have = {int(x) for x in raw_int(seen, 0, r['size'], r['order'], 'uint', r['top'])[0]}
                n_all = r['classes']['#']['raw_max'] - r['classes']['#']['raw_min'] + 1
                if len(have) < n_all and r['size'] == 1:
                    gaps.append('%d of the %d values between the lowest and the highest were tried' % (len(have), n_all))
            if r['kind'] == 'text':
                have = {c for v in vals for c in v}
                gaps.append('characters tried: %s' % ''.join(sorted(have)))
            if r['kind'] == 'table' and len(r['codes']) == 1:
                gaps.append('one value only')
            if 'always shows' in r.get('note', ''):
                gaps.append(r['note'])
            j['grade'] = 'Partly shown' if gaps else 'Shown'
        if gaps:
            j['gaps'] = gaps
        if offered.get((file, field)) and len(offered[file, field]) < 4:
            j['only_in_modes'] = sorted(offered[file, field])
        tests, lost = tested(b, file, [field])
        j['tests'] = tests or ['E5']
        far = [(int(e[1:]) - 1, i) for e, i, o in zip(entered or [], idx, own) if o and re.match(r'^#\d+$', e)]
        if r.get('ref') and any(k > r['classes']['@ref']['raw_max'] for k, _ in far):
            full = 256 ** r['size']
            if all(int(raw_int(b.data[i:i + 1], r['at'], r['size'], r['order'], 'uint', 0)[0][0]) == k % full for k, i in far):
                j['above_the_range'] = 'a choice above %d is stored without its higher bits' % (full - 1)
        if lost:
            j['not_kept'] = sorted({'%s -> %s (%s)' % (e, x or 'blank', w) for e, x, w in lost})
        mine = sorted(b.names[i] for i, o in zip(idx, own) if o)
        j['samples'] = '%s ... %s (%d files)' % (mine[0], mine[-1], len(mine)) if len(mine) > 3 else mine
        if r['kind'] == 'table':
            for c in j['codes']:
                c['sample'] = min(b.names[i] for i, v in zip(idx, vals) if v == c['value'])
        j['samples_checked'] = len(set(idx))
        layout['windows'].append(j)

    log('fields done')
    # ---- what is left
    left = vary & ~owned
    unknown = []
    for f in LIST_ORDER:
        l = lists[f]
        u = parts[f]['use']
        pos = l.slots[:, None] + np.arange(l.stride)
        flags = np.stack([use_position(l, u, q + 1) for q in range(len(l.slots))])
        used = np.zeros((n_files, len(l.slots)), bool)
        for q, (p, m) in enumerate(flags):
            x = b.data[:, p]
            used[:, q] = (x != u['unused_value']) if u['kind'] == 'byte' else ((x & m) != 0) == bool(u['used'])
        free = ~parts[f]['owned']
        loose = []
        for o in np.flatnonzero(free):
            v = b.data[:, pos[:, o]]
            seen_used = sorted(int(x) for x in np.unique(v[used] & free[o]))
            mv = int(np.bitwise_or.reduce(left[pos[:, o]]))
            # a byte that no field uses and that changes without any change in an export: other values don't matter to the fields
            loose.append({'offset': int(o), 'mask': int(free[o]), 'values_in_used_records': seen_used,
                          'other_values': 'accepted' if mv and free[o] == 255 else 'refused'})
            if mv:
                usual = seen_used[0] if len(seen_used) == 1 else int(np.bincount((v[used] & free[o])).argmax())
                other = used & ((v & free[o]) != usual)
                e = collections.OrderedDict(list=f, offset=int(o), position=int(pos[0, o]), bits_that_change=mv,
                                            values_in_used_records=seen_used, usual=usual)
                if other.any():
                    recs = np.flatnonzero(other.any(axis=0)) + 1
                    who = np.flatnonzero(other.any(axis=1))
                    e['other_values_in'] = '%d samples, records %s; such as %s' % (
                        len(who), ', '.join('%d-%d' % (x, y) if x != y else str(x) for x, y in runs(recs.tolist())[:12]), b.names[who[0]])
                else:
                    e['other_values_in'] = 'records that are not in use'
                unknown.append(e)
        layout['lists'][LIST_ORDER.index(f)]['not_explained'] = loose
        left[pos.ravel()] = 0
    for p, q in runs(np.flatnonzero(left).tolist()):
        d = b.data[:, p:q + 1]
        ref = d[0]
        who = np.flatnonzero((d != ref).any(axis=1))
        unknown.append(collections.OrderedDict(list=None, position=p, size=q - p + 1, bits_that_change=[int(x) for x in left[p:q + 1]],
                                               differs_in='%d samples, such as %s' % (len(who), b.names[who[0]])))
    for e in unknown:
        e['grade'] = 'Unknown'
    layout['unknown'] = unknown
    const = (vary == 0) & ~in_list & (owned == 0)
    # content isn't printed: New puts the CPS's own default data there
    layout['constant'] = [{'position': p, 'size': q - p + 1, 'sha256': hashlib.sha256(b.data[0, p:q + 1].tobytes()).hexdigest()}
                          for p, q in runs(np.flatnonzero(const).tolist())]
    fixed = []
    for p in np.flatnonzero(~in_list & ~const):
        m = int(~(vary[p] | owned[p]) & 255)
        if m:
            fixed.append({'position': int(p), 'mask': m, 'value': int(b.data[0, p] & m)})
    layout['constant_bits'] = fixed
    vb = vary != 0
    layout['bytes'] = {'that_differ': int(vb.sum()),
                       'in_a_field_or_mark': int((vb & (owned != 0) & ((vary & ~owned) == 0)).sum()),
                       'partly_or_not_explained': int((vb & ((vary & ~owned) != 0)).sum()),
                       'constant_outside_records': int(const.sum()),
                       'constant_inside_records': int((~vb & in_list).sum()),
                       'constant_in_a_window_field': int((~vb & ~in_list & (owned != 0)).sum())}
    return layout, report(b, layout, lists), lists, parts


# ---------------------------------------------------------------- text of the report

def enc_text(j):
    e = j['encoding']
    if e == 'table':
        return 'bits 0x%02x: %s' % (j['mask'], ', '.join('%d=%s' % (c['code'], c['value'] or 'blank') for c in j['codes'][:40]))
    if e == 'text':
        t = 'text, %d characters, ends at %s' % (j['size'], ' or '.join('0x%02x' % x for x in j['end_marks']) or 'the last one')
        if 'characters' in j:
            t += '; ' + ' '.join('%d=%s' % (c['code'], c['value']) for c in j['characters'])
        for c in j.get('shown_as', []):
            t += '; the export shows 0x%02x as %r' % (c['code'], c['value'])
        if 'code_page' in j:
            t += '; code page %s' % j['code_page']
            if len(j['code_pages_that_fit']) > 1:
                t += ' (also fit: %s)' % ', '.join(c for c in j['code_pages_that_fit'] if c != j['code_page'])
            for c in j.get('code_page_extra', []):
                t += ', 0x%02x=%s' % (c['code'], c['value'])
        return t
    if e == 'array':
        return '%d numbers of %d bytes (%s), record numbers in %s, %s = none' % (j['count'], j['size'], j['order'], j['ref'], j['empty'])
    if e == 'bits':
        w = '; '.join('+%d.%d=%d' % (x['offset'], x['bit'], x['weight']) for x in j['weights'])
        return 'sum of bits (byte.bit=weight) %s; unit %s, up to %d seen%s' % (
            w, j['unit'], j['limit'], '; sign +%d.%d' % (j['sign']['offset'], j['sign']['bit']) if 'sign' in j else '')
    if e in ('uint', 'bcd'):
        t = '%s, %s' % ('packed decimal' if e == 'bcd' else 'integer', j['order'] + ' end first' if j['size'] > 1 else 'one byte')
        if 'top_bits_apart' in j:
            t += ', %d top bits apart' % j['top_bits_apart']
        for c in j['classes']:
            n = c['shape'] or 'blank'
            if c['shape'] == '@ref':
                n = 'record number in %s' % j.get('ref')
            if 'raw' in c:
                t += '; 0x%x=%s' % (c['raw'], n)
            elif 'scale' in c:
                t += '; %s: %d..%d' % (n, c['raw_min'], c['raw_max'])
                if c['scale'] != '1':
                    t += ' x %s' % c['scale']
                if c['offset'] != '0':
                    t += ' + %s' % c['offset']
                if 'top_bits' in c:
                    t += ' (top bits %d)' % c['top_bits']
            if 'switch' in c:
                t += '; %s when bit %s.%d is %d' % (n, '+%d' % j['switch']['offset'] if 'offset' in j['switch'] else j['switch']['position'], j['switch']['bit'], c['switch'])
        return t
    return 'unknown'


def size_text(j):
    if j['encoding'] == 'table':
        return '%d bit' % bin(j['mask']).count('1')
    if j['encoding'] == 'array':
        return '%d x %d' % (j['count'], j['size'])
    if j['encoding'] == 'bits':
        return '%d bit' % (len(j['weights']) + ('sign' in j))
    return str(j.get('size', ''))


def shown_text(j):
    if 'samples_one_change' in j:
        k = list(j['samples_one_change'].items())
        t = '; '.join('%s rows %s' % x for x in k[:4])
        if len(k) > 4:
            t += '; and %d more samples' % (len(k) - 4)
    elif isinstance(j.get('samples'), str):
        t = j['samples']
    elif 'samples' in j:
        t = ', '.join(j['samples'])
    elif 'codes' in j and 'sample' in j['codes'][0]:
        t = '; '.join('%s: %s' % (c['value'], c['sample']) for c in j['codes'])
    else:
        t = 'all rows'
    if 'rows_checked' in j:
        t += '. Fits all %d rows of %d exports' % (j['rows_checked'], j['samples_checked'])
    elif 'samples_checked' in j:
        t += '. Fits all %d files of the series' % j['samples_checked']
    return t


def cell(t):
    return str(t).replace('|', '\\|').replace('\n', ' ')


def report(b, y, lists):
    o = []
    w = o.append
    w('# Layout of `.g77` files\n')
    w('Printed by `analyse.py` from %d samples. Positions count from 0, bit 0 is the lowest bit. Offsets count from the start of a record.\n'
      % y['samples']['files'])
    w('File size: %d bytes, in every sample.\n' % y['file_size'])
    n = y['bytes']
    w('| Bytes | |\n|---|---|')
    w('| Differ between samples | %d |' % n['that_differ'])
    w('| of these: every changing bit belongs to a field or a mark | %d |' % n['in_a_field_or_mark'])
    w('| of these: some or all changing bits are unknown | %d |' % n['partly_or_not_explained'])
    w('| Never differ, outside the records | %d |' % n['constant_outside_records'])
    w('| Never differ, inside the records | %d |' % n['constant_inside_records'])
    w('| Never differ, but belong to a field of a window (its row names the bits) | %d |\n' % n['constant_in_a_window_field'])
    grades = collections.Counter(j['grade'] for e in y['lists'] for j in e['fields'])
    grades.update(j['grade'] for j in y['windows'])
    grades.update(e['used_mark']['grade'] for e in y['lists'])
    grades['Unknown'] += len(y['unknown'])
    w('Grades: %s. The marks of used records and the entries of the Unknown list count as fields here.\n' % ', '.join('%s %d' % x for x in sorted(grades.items())))
    for e in y['lists']:
        w('## %s\n' % e['file'])
        w('%d records of %d bytes. Places found in %s.\n' % (e['records'], e['record_size'], e['found_in']))
        w('| Records | Position of the first |\n|---|---|')
        for blk in e['blocks']:
            w('| %d-%d | %d (0x%05x) |' % (blk['first'], blk['first'] + blk['count'] - 1, blk['position'], blk['position']))
        m = e['used_mark']
        w('')
        if m.get('kind') == 'bit':
            w('In use: one bit per record, %d = used, %s bit first. %s. Grade: %s.%s\n' % (
                m['used'], 'highest' if m['high_bit_first'] else 'lowest',
                '; '.join('records from %d: byte %d (0x%05x) bit %d' % (q['first'], q['position'], q['position'], q['bit']) for q in m['bits_from']),
                m['grade'], ' Gap: %s.' % '; '.join(m['gaps']) if 'gaps' in m else ''))
        elif m.get('kind') == 'byte':
            w('In use: the byte at %d (0x%05x) + %d x (record - 1) is not 0x%02x.%s Grade: %s.%s\n' % (
                m['position'], m['position'], m['step'], m['unused_value'],
                ' Members = %s (%s seen).' % (m['members']['value'], m['members']['seen']) if 'members' in m else '', m['grade'],
                ' Gap: %s.' % '; '.join(m['gaps']) if 'gaps' in m else ''))
        w('| Field | Offset | Size | Encoding and values | Grade | Shown by |\n|---|---|---|---|---|---|')
        for j in e['fields']:
            name = j['name'] + (' (only in the window)' if 'window' in j else '')
            g = j['grade'] + (': ' + '; '.join(j['gaps']) if 'gaps' in j else '')
            enc = enc_text(j)
            if j.get('tab', 'never') != 'never':
                enc += '. The CSV has a tab in front %s' % {'always': 'always', 'numbers': 'when the text is a number'}.get(j['tab'], '(rule unclear)')
            if 'blank_when' in j:
                enc += '. Blank in the CSV when %s is %s' % (j['blank_when']['column'], j['blank_when']['value'])
            w('| %s | %s | %s | %s | %s | %s |' % tuple(cell(x) for x in (name, j.get('offset', ''), size_text(j), enc, g, shown_text(j))))
        w('')
    w('## Windows\n')
    w('| Window | Field | Position | Size | Encoding and values | Grade | Shown by |\n|---|---|---|---|---|---|---|')
    for j in y['windows']:
        g = j['grade'] + (': ' + '; '.join(j['gaps']) if 'gaps' in j else '')
        enc = enc_text(j)
        for k, t in (('also_fits', 'Also fits'), ('fits_but_overlaps', 'Fits too, but uses a byte of another field')):
            if k in j:
                enc += '. %s: %s' % (t, '; '.join(j[k]))
        if 'above_the_range' in j:
            enc += '. ' + j['above_the_range']
        if 'only_in_modes' in j:
            enc += '. Offered in mode %s only' % ', '.join(j['only_in_modes'])
        w('| %s | %s | %s | %s | %s | %s | %s |' % tuple(cell(x) for x in (
            j['window'].split('>')[-1], j['name'], '%d (0x%05x)' % (j['position'], j['position']) if 'position' in j else '', size_text(j), enc, g,
            shown_text(j))))
    w('')
    ch = next((e for e in y['lists'] if e['number_column']), None)
    for win in sorted({j['window'] for j in y['windows'] if 'VFO' in j['window']}):
        mine = [j for j in y['windows'] if j['window'] == win and 'position' in j]
        first = min(j['position'] for j in mine)
        start = min(x['offset'] for x in ch['fields'] if x['offset'] > 0)
        same, other = [], []
        for j in mine:
            place = j['position'] - first + start
            hit = [x['name'] for x in ch['fields'] if x['offset'] == place and x.get('mask') in (j.get('mask'), None)]
            (same if hit else other).append('%s = %s' % (j['name'], hit[0]) if hit else j['name'])
        w('%s next to a channel record that starts at %d: the same places for %s.%s\n' % (
            win.split('>')[-1], first - start, '; '.join(same), ' No such field in a channel: %s.' % ', '.join(other) if other else ''))
    w('\n## Values that the CPS did not keep\n')
    w('| Field | Entered -> exported |\n|---|---|')
    for e in y['lists']:
        for j in e['fields']:
            if 'not_kept' in j:
                w('| %s: %s | %s |' % (e['file'], j['name'], cell('; '.join(j['not_kept']))))
    for j in y['windows']:
        if 'not_kept' in j:
            w('| %s: %s | %s |' % (j['window'].split('>')[-1], j['name'], cell('; '.join(j['not_kept']))))
    w('\n## Unknown\n')
    w('Bits that differ between samples and that no field explains.\n')
    w('| Where | Bits | Values in used records | Other values in |\n|---|---|---|---|')
    for e in y['unknown']:
        if e['list']:
            w('| %s offset %d | 0x%02x | %s (usual %d) | %s |' % (
                e['list'], e['offset'], e['bits_that_change'], ', '.join(map(str, e['values_in_used_records'])), e['usual'], e['other_values_in']))
        else:
            w('| position %d (0x%05x), %d bytes | %s | | %s |' % (
                e['position'], e['position'], e['size'], ' '.join('%02x' % x for x in e['bits_that_change']), e['differs_in']))
    w('\n## Constant\n')
    w('The same in all samples. No meaning is claimed. The content is not printed, because New puts default data of the CPS there; `layout.json` has a hash for each run.\n')
    w('| Position | Bytes |\n|---|---|')
    for c in y['constant']:
        w('| %d (0x%05x) | %d |' % (c['position'], c['position'], c['size']))
    w('\nBits that never change in bytes that otherwise do: %s.\n' % (', '.join('%d mask 0x%02x' % (c['position'], c['mask']) for c in y['constant_bits']) or 'none'))
    w('Offsets of records with bits that no field uses and that are the same in every used record: %s.\n' % '; '.join(
        '%s %s' % (e['file'], ', '.join('%d (0x%02x)' % (x['offset'], x['mask']) for x in e['not_explained'] if len(x['values_in_used_records']) == 1) or 'none')
        for e in y['lists']))
    w('## Controls\n')
    w('| Compared | Bytes that differ |\n|---|---|')
    for x, z in control_pairs(b):
        d = np.flatnonzero(b.data[b.index[x]] != b.data[b.index[z]])
        w('| %s, %s | %s |' % (x, z, where_text(d, lists, y) if len(d) else 'none'))
    return '\n'.join(o) + '\n'


def control_pairs(b):
    """Samples that the plan says to compare: the same test, or before and after an edit."""
    out = []
    per = collections.defaultdict(list)
    for n in b.names:
        g, s = n.split('/')
        if g in ('A', 'G'):
            m = re.match(r'^(A\d|G)-?(.*)$', s)
            per[g, m.group(1)].append(n)
    for k, v in per.items():
        out += [(v[0], z) for z in v[1:]]
    full = [n for n in b.names if n.endswith('-full') and n.startswith('A/')]
    for n in b.names:
        if n == 'A/A5' and full:
            out.append((full[0], n))
        for tail in ('-before', '-fresh'):
            if n.startswith('H/') and n.endswith(tail) and n[:-len(tail)] in b.index:
                out.append((n, n[:-len(tail)]))
    return out


def where_text(d, lists, y):
    c = collections.Counter()
    for p in d.tolist():
        for f, l in lists.items():
            q = np.searchsorted(l.slots, p, side='right') - 1
            if q >= 0 and p < l.slots[q] + l.stride:
                o = p - int(l.slots[q])
                e = next(e for e in y['lists'] if e['file'] == f)
                name = [j['name'] for j in e['fields'] if 'offset' in j and any(o == x for x in span(j))]
                c['%s: %s' % (f.split('.')[0], name[0] if name else 'offset %d' % o)] += 1
                break
        else:
            c['outside the records'] += 1
    return '%d: %s' % (len(d), ', '.join('%s %d' % x for x in c.most_common(9))) + (', ...' if len(c) > 9 else '')


def span(j):
    if j['encoding'] == 'bits':
        return {x['offset'] for x in j['weights']} | ({j['sign']['offset']} if 'sign' in j else set())
    n = j['count'] * j['step'] if j['encoding'] == 'array' else j.get('size', 1)
    return set(range(j['offset'], j['offset'] + n))


def diffs(b, lists, path):
    """For every line of results.csv: the bytes that differ from the baseline (section 6 of the plan)."""
    with open(path, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['Sample', 'File', 'Row', 'Name', 'Field', 'Exported', 'Record or position', 'Bytes: offset old>new'])
        recs = {}
        for f, l in lists.items():
            zero = -l.lo
            rec = l.win[:, zero:zero + l.stride]
            for s in np.unique(l.sample):
                sel = np.flatnonzero(l.sample == s)
                good = [i for i in sel if l.cells[i]]
                usual = modal(l, good)
                same = [i for i in good if tuple(l.cells[i][l.name_col + 1:]) == usual]
                ref = np.packbits(np.unpackbits(rec[same], axis=1, bitorder='little').mean(axis=0) > 0.5, bitorder='little')
                name_len = max(len(l.cells[i][l.name_col]) for i in good)
                for i in sel:
                    d = [k for k in np.flatnonzero(rec[i] != ref) if k >= 16 or f == 'APRS.csv' and k >= name_len]
                    recs[b.names[s], f, l.cells[i][l.name_col] if l.cells[i] else None, int(l.slot[i])] = (int(l.slot[i]), rec[i], ref, d)
        by_row = {(n, f, q): v for (n, f, _, q), v in recs.items()}
        gone = collections.defaultdict(set)  # rows without a name are dropped, and the next ones move up
        for r in b.results:
            if r['Result'] == 'missing' and 'Name' in r['Field']:
                gone[r['Group'] + '/' + r['Sample'], r['File']].add(int(r['Row']))
        base = {}
        for r in b.results:
            if r['Test'] == 'base':
                base[r['Group'], r['Sample'].rsplit('-', 1)[0], r['Field']] = r['Group'] + '/' + r['Sample']
        for r in b.results:
            n = r['Group'] + '/' + r['Sample']
            line = [n, r['File'], r['Row'], r['Name'], r['Field'], r['Exported'].strip('\t')]
            if r['File'] in lists or r['File'] == 'Channel window':
                f = r['File'] if r['File'] in lists else 'Channels.csv'
                q = int(r['Row']) if r['Row'] else 0
                if lists[f].key_col is None:
                    q = 0 if q in gone[n, f] else q - sum(1 for x in gone[n, f] if x < q)
                v = by_row.get((n, f, q))
                if v is None:
                    w.writerow(line + ['', ''])
                    continue
                w.writerow(line + ['record %d' % v[0], ' '.join('%d %02x>%02x' % (k, v[2][k], v[1][k]) for k in v[3])])
            else:
                z = base.get((r['Group'], r['Sample'].rsplit('-', 1)[0], r['Field']))
                if z is None or n not in b.index:
                    w.writerow(line + ['', ''])
                    continue
                x, y0 = b.data[b.index[n]], b.data[b.index[z]]
                w.writerow(line + ['file', ' '.join('%d %02x>%02x' % (k, y0[k], x[k]) for k in np.flatnonzero(x != y0))])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('bundle', nargs='?', default='/bundle')
    ap.add_argument('--pad', default='0')
    ap.add_argument('--json')
    ap.add_argument('--md')
    ap.add_argument('--diffs')
    ap.add_argument('--without', help='leave out the samples whose GROUP/NAME matches, to test on them')
    ap.add_argument('--jobs', type=int, default=min(4, os.cpu_count() or 1))
    a = ap.parse_args()
    pad = int.from_bytes(os.urandom(2), 'big') % 5000 + 1 if a.pad == 'random' else int(a.pad)
    log('reading', a.bundle, 'pad', pad)
    b = Bundle(a.bundle, pad, a.without)
    b.jobs = max(1, a.jobs)
    layout, md, lists, parts = build(b)
    if a.json:
        with open(a.json, 'w') as f:
            json.dump(layout, f, indent=1, ensure_ascii=False)
            f.write('\n')
    if a.md:
        with open(a.md, 'w') as f:
            f.write(md)
    print(md)
    if a.diffs:
        diffs(b, lists, a.diffs)
    log('done')


if __name__ == '__main__':
    main()
