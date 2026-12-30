#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""How it is known that anytone-rdt-d578uv-read.py reads rightly.

    anytone-rdt-d578uv-read-test.py unknown BUNDLE [FOLDER]
                                                       each letter is taken out of the known ones in turn; no text
                                                       that has it may still be read
    anytone-rdt-d578uv-read-test.py drawn              texts drawn with the letters, above all those that are easily
                                                       mixed up, in all colours, whole and cut, have to come back
    anytone-rdt-d578uv-read-test.py disturbed BUNDLE [FOLDER]
                                                       pictures with wrong pixels, moved, cut, broken or missing: a value
                                                       may become empty, never another one, and nothing may crash
    anytone-rdt-d578uv-read-test.py focus BUNDLE       the dotted frame of the focus round tabs and ticks, and the chosen
                                                       line of a list: the same values; a frame that isn't whole: none
    anytone-rdt-d578uv-read-test.py form FORM FILLED   the filled form has the lines of the form, nothing else changed,
                                                       no text is empty, every (unreadable) has a note
    anytone-rdt-d578uv-read-test.py part BUNDLE FILLED OUT SEED NUMBER [FOLDER]
                                                       a random part of the values that were read, as sheets OUT-1.png ...
                                                       to look at, and OUT.tsv with what the program read there
The first five end with OK or with the mistakes; the last is for the eyes.
"""
import collections
import importlib.util
import json
import os
import random
import struct
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('read', os.path.join(HERE, 'anytone-rdt-d578uv-read.py'))
rd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rd)
with open(os.path.join(HERE, rd.DATA), encoding='utf-8') as f:
    DATA = json.load(f)


def forms(bundle, folder=None):
    """(folder, lines of its form) of all folders, or of one"""
    for d in sorted(os.listdir(bundle)):
        if folder and d != folder:
            continue
        p = os.path.join(bundle, d, 'form.tsv')
        if os.path.isfile(p):
            with open(p, encoding='utf-8') as f:
                yield d, [q.split('\t') for q in f.read().split('\n')[1:] if q and q[0] != '#']


def picture(bundle, d, p):
    with open(os.path.join(bundle, d, 'pictures', p + '.png'), 'rb') as f:
        return rd.Picture(f.read())


def png(w, h, rows):
    def chunk(k, b):
        return struct.pack('>I', len(b)) + k + b + struct.pack('>I', zlib.crc32(k + b))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(b''.join(b'\0' + bytes(r) for r in rows), 6)) + chunk(b'IEND', b''))


# ---------------------------------------------------------------- unknown letters

def unknown(bundle, folder=None):
    """all different lines of a sample of the pictures, read again with one letter less"""
    reader = rd.Reader(DATA)
    lines = {}
    keep = reader.letters.text

    def note(font, seen, m, n, align):
        r = keep(font, seen, m, n, align)
        lines[tuple(seen), m, n, font, json.dumps(align)] = r
        return r
    reader.letters.text = note
    rnd = random.Random(5)
    for d, form in forms(bundle, folder):
        pics = collections.defaultdict(list)
        for p, field, _, _ in form:
            pics[p].append(field)
        names = sorted(pics)
        for p in rnd.sample(names, min(len(names), 420)):
            pic = picture(bundle, d, p)
            for field in pics[p]:
                try:
                    reader.value(pic, *rd.split(field))
                except (rd.Unsure, rd.Elsewhere):
                    pass
    reader.letters.text = keep
    out, tried, wrong = collections.Counter(), 0, []
    font_of = {}
    for (seen, m, n, font, align), text in lines.items():
        plain = text.replace('(cut)', '')
        for c in sorted(set(plain) - {' '}):
            k = id(font), c
            if k not in font_of:
                f = rd.Font.__new__(rd.Font)
                f.space, f.items = font.space, [q for q in font.items if q[0] != c]
                f.lmin = font.lmin
                font_of[k] = f
            tried += 1
            try:
                r = keep(font_of[k], list(seen), m, n, json.loads(align))
            except rd.Unsure:
                out['empty'] += 1
                continue
            a, b = r.replace('(cut)', ''), plain
            if '(cut)' in r and (a in b):
                out['only the letters before it, and (cut)'] += 1
            else:
                out['WRONG'] += 1
                wrong.append((c, text, r))
    print('%d different lines, %d readings with a letter missing: %s' % (len(lines), tried, dict(out)))
    for q in wrong[:40]:
        print('  without %r: %r is read as %r' % q)
    return not wrong


# ---------------------------------------------------------------- drawn texts

def draw(text, scheme, w, h, base, pen, clip):
    """rows of a box with this text; ink over ink is added"""
    t = DATA['colours'][scheme]
    px = [[[0, 0, 0] for _ in range(w)] for _ in range(h)]
    for ch in text:
        if ch == ' ':
            pen += DATA['space']
            continue
        g = DATA['letters'][ch]
        for j, r in enumerate(g['rows']):
            for i, c in enumerate(r.split()):
                x, y = pen + g['left'] + i, base + g['top'] + j
                if clip[0] <= x < clip[2] and clip[1] <= y < clip[3]:
                    for k, v in enumerate(c):
                        if v != '.':
                            px[y][x][k] = min(6, px[y][x][k] + int(v))
        pen += g['adv']
    return [bytearray(t[k][q[k]] for q in r for k in range(3)) for r in px], pen


def width(text):
    return sum(DATA['space'] if c == ' ' else DATA['letters'][c]['adv'] for c in text)


def drawn():
    letters = rd.Letters(DATA)
    rnd = random.Random(11)
    known = ''.join(sorted(DATA['letters']))
    mixed = ['0O', '1lI|', '5S', '8B', 'VVW', 'rnm', ',.', ':.', "'", '-~', '0OQDC', 'il|I1j', 'cl', 'd', 'vvw', 'nn', 'ft', 'fi', 'rt', '([|])', '/\\']
    n, wrong, needless, empty = 0, [], [], collections.Counter()
    for round_ in range(6000):
        a = rnd.choice(mixed) if rnd.random() < .6 else known
        text = ''.join(rnd.choice(a) for _ in range(rnd.randint(1, 14)))
        if rnd.random() < .3:
            p = rnd.randint(0, len(text))
            text = (text[:p] + ' ' * rnd.randint(1, 2) + text[p:]).strip()
        scheme = rnd.choice(['black', 'grey', 'face', 'greyface', 'blueface'])
        h = rnd.choice([18, 20])
        w = width(text) + 24 if round_ % 3 else rnd.randint(40, 90)
        clip = (2, 2, w - 2, h - 2)
        full = width(text)
        middle = rnd.random() < .5
        lo = (w - full) // 2 if middle else 10
        rows, end = draw(text, scheme, w, h, 14, lo, clip)
        n += 1
        try:
            r = letters.line(rows, 14, clip, [scheme], {'centre': [w - 1, w + 1], 'room': 1} if middle else {})
        except rd.Unsure as e:
            r = None
            empty[str(e).split(':')[0]] += 1
            if lo >= 9 and end <= w - 9 and not any(q in text for q in rd.TWINS) and 'more than one' not in str(e) and not (h == 18 and '  ' in text):
                needless.append((text, str(e), w, lo))
        if r is not None:
            body = r.replace('(cut)', '')
            if r.startswith('(cut)') or r.endswith('(cut)'):
                good = body in text and (r.endswith('(cut)') or text.endswith(body)) and (r.startswith('(cut)') or text.startswith(body))
            else:
                good = r == text
            if not good:
                wrong.append((text, r, w, lo))
    print('%d texts drawn, %d read wrongly, %d empty without need; empty: %s' % (n, len(wrong), len(needless), dict(empty)))
    for q in (wrong + needless)[:30]:
        print('  ', q)
    # a low box doesn't show what is only below the letters, an underline for example: 5 or 6 wide room without ink
    hidden = 0
    for round_ in range(1500):
        text = ''.join(rnd.choice(known) for _ in range(rnd.randint(1, 9)))
        p, add = rnd.randint(0, len(text)), rnd.choice([5, 6])
        w = 150
        lo = (w - width(text) - add) // 2
        a, end = draw(text[:p], 'black', w, 18, 14, lo, (2, 2, w - 2, 16))
        b, _ = draw(text[p:], 'black', w, 18, 14, end + add, (2, 2, w - 2, 16))
        try:
            r = letters.line([bytearray(map(min, x, y)) for x, y in zip(a, b)], 14, (2, 2, w - 2, 16), ['black'], {'centre': [w - 1, w], 'room': 1})
            wrong.append((text[:p] + '_' + text[p:], r))
        except rd.Unsure:
            hidden += 1
    print('%d of 1500 texts with a sign that is not seen are empty' % hidden)
    for q in [q for q in wrong if len(q) == 2][:20]:
        print('  ', q)
    # two different short texts may never look the same
    looks, twins = {}, []
    font = letters.font(0, rd.NR)
    items = sorted(DATA['letters'])
    for a in items:
        for text in [a] + [a + b for b in items]:
            rows, end = draw(text, 'black', 40, 20, 14, 10, (0, 0, 40, 20))
            k = b''.join(bytes(r) for r in rows)
            if k in looks:
                twins.append((looks[k], text))
            looks[k] = text
    print('%d texts of one and two letters, %d pairs that look the same %s' % (len(looks), len(twins), twins[:20]))
    return not wrong and not needless and not twins


# ---------------------------------------------------------------- disturbed pictures

def disturbed(bundle, folder=None):
    reader = rd.Reader(DATA)
    rnd = random.Random(23)
    count, wrong = collections.Counter(), []

    def ask(pic, field):
        try:
            return reader.value(pic, *rd.split(field))
        except rd.Elsewhere:
            return '(not shown)'
        except rd.Unsure:
            return ''
    for d, form in forms(bundle, folder):
        pics = collections.defaultdict(list)
        for p, field, _, _ in form:
            pics[p].append(field)
        names = sorted(pics)
        for p in rnd.sample(names, min(len(names), 55)):
            fields = pics[p] if len(pics[p]) < 30 else rnd.sample(pics[p], 30)
            pic = picture(bundle, d, p)
            good = {f: ask(pic, f) for f in fields}
            rows = [bytes(r) for r in pic.rows]
            for kind in ('pixel', 'pixel', 'dark pixels', 'line', 'moved', 'patch'):
                pic.known = {}
                new = [bytearray(r) for r in rows]
                if kind == 'moved':
                    dx, dy = rnd.choice([(1, 0), (0, 1), (3, 0), (0, 24), (0, -24)])
                    new = [new[(y - dy) % pic.h] for y in range(pic.h)]
                    new = [r[-3 * dx:] + r[:-3 * dx] if dx else r for r in new]
                elif kind == 'patch':
                    x, y, s = rnd.randrange(pic.w - 40), rnd.randrange(pic.h - 20), rnd.randint(3, 40)
                    c = bytes(rnd.randrange(256) for _ in range(3))
                    for q in range(y, min(pic.h, y + 18)):
                        new[q][3 * x:3 * (x + s)] = c * s
                else:
                    for f in fields:        # near the values
                        w = reader.windows.get(rd.split(f)[0]) or []
                        at = [v['fields'][rd.split(f)[1]]['box'] for v in w if rd.split(f)[1] in v['fields']]
                        x0, y0, x1, y1 = at[0] if at else (20, 60, pic.w - 20, pic.h - 60)
                        x, y = rnd.randrange(x0, x1), rnd.randrange(y0, y1)
                        if kind == 'line':
                            new[y][3 * x:3 * min(x1, x + 5)] = b'\0' * len(new[y][3 * x:3 * min(x1, x + 5)])
                        elif kind == 'pixel':
                            new[y][3 * x + rnd.randrange(3)] = rnd.choice([0, 58, 102, 144, 182, 219, 255, rnd.randrange(256)])
                        else:
                            new[y][3 * x:3 * x + 3] = bytes(3)
                pic.rows = new
                for f in fields:
                    r = ask(pic, f)
                    count['same' if r == good[f] else 'empty' if r == '' else 'other'] += 1
                    # another value is only right if it is what the disturbed picture shows: a box or window that is gone
                    if r not in ('', good[f]):
                        wrong.append((kind, d + '/' + p, f, good[f], r))
    print('values from disturbed pictures:', dict(count))
    for q in wrong[:40]:
        print('  ', q)
    # files that can't be read, through the whole program
    with tempfile.TemporaryDirectory() as t:
        import hashlib
        some = png(260, 202, [b'\xf0' * 780] * 202)
        files = {'empty': b'', 'text': b'hello', 'cut': some[:60], 'small': png(1, 1, [b'\0\0\0']), 'other': some,
                 'broken': some[:45] + b'\xff\xff' + some[47:]}
        lines = ['picture\tfield\ttext\tSHA-256 of the picture']
        for k, b in files.items():
            with open(os.path.join(t, k + '.png'), 'wb') as f:
                f.write(b)
            for field in ('AM Air: Name', 'line 99, Hot Key: Mode', 'line x, Friend List: Name', 'Nothing: At all', 'nonsense', ''):
                lines.append('%s\t%s\t\t%s' % (k, field, hashlib.sha256(b).hexdigest()))
        lines += ['missing\tAM Air: Name\t\t00', 'other\tAM Air: Name\t\t00', '# a remark', 'too\tfew', '../x\tAM Air: Name\t\t00']
        with open(os.path.join(t, 'form.tsv'), 'w') as f:
            f.write('\n'.join(lines) + '\n')
        code = rd.main(['x', os.path.join(t, 'form.tsv'), t, os.path.join(t, 'out.tsv')])
        with open(os.path.join(t, 'out.tsv')) as f:
            out = f.read().split('\n')
        filled = [q for q in out[1:] if q.count('\t') == 3 and q.split('\t')[2] != '(unreadable)']
        ok = code == 0 and len(out) == len(lines) + 1 and not filled
        print('%d lines about broken, missing and unknown files: %d values, program ended with %d' % (len(lines) - 1, len(filled), code))
        if filled:
            print(filled[:5])
    return ok and not wrong


# ---------------------------------------------------------------- the focus

TABS = {'GPS Roaming': (138, 117, 238, 130), 'GPS Roaming, tab ddd.ddddd': (248, 117, 350, 130),
        '2Tone Setting': (18, 40, 214, 54), '2Tone decode': (226, 40, 424, 54)}
# chosen lines of the lists in Zone, Scan List and Receive Group Call List, the same kind of list as in Friend List;
# what stands there was looked at. (picture in first-main, left, right, lowest row, start of the text)
CHOSEN = [('edited-01-0', 24, 75, 109, 2, '1'), ('edited-01-7', 16, 67, 141, 2, '24'),
          ('edited-09-1', 76, 272, 109, 5, 'S0GIIr#qM3Xtx0'), ('random-01-45', 223, 272, 321, 5, '1875705'),
          ('random-15-45', 223, 272, 168, 5, '9238126'),
          ('random-18-45', 223, 289, 253, 5, '10738978'), ('random-21-45', 223, 272, 117, 5, '7014806'),
          ('random-15-45', 24, 222, 168, 2, '.oS.m')]


def frame(rows, x0, y0, x1, y1, how):
    """draws the dotted frame of the focus; how: whole, open (no upper side), or damaged in one of several ways"""
    dots = [(x, y1) for x in range(x0, x1 + 1)] + [(x, y) for x in (x0, x1) for y in range(y0, y1)]
    if how != 'open':
        dots += [(x, y0) for x in range(x0 + 1, x1)]
    odd = how == 'shifted'
    dots = sorted(p for p in dots if (p[0] + p[1]) % 2 == odd)
    if how == 'one dot less':
        del dots[len(dots) // 2]
    if how == 'one side less':
        dots = [p for p in dots if p[0] != x1]
    new = [bytearray(r) for r in rows]
    for x, y in dots:
        new[y][3 * x:3 * x + 3] = rd.BLACK
    if how == 'something more':
        new[y1 - 4][3 * x0 + 6:3 * x0 + 9] = rd.BLACK
    return new


def pic_plain(rows, x, y, colour):
    return bytes(rows[y][3 * x:3 * x + 3]) == colour


def focus(bundle):
    reader = rd.Reader(DATA)
    count, wrong = collections.Counter(), []

    def ask(pic, field):
        try:
            return reader.value(pic, *rd.split(field))
        except rd.Elsewhere:
            return '(not shown)'
        except rd.Unsure:
            return ''

    def compare(what, pic, fields, good, same):
        pic.known = {}
        for f in fields:
            r = ask(pic, f)
            count[what, 'the same' if r == good[f] else 'unread' if r == '' else 'another'] += 1
            if r != (good[f] if same else ''):
                wrong.append((what, f, good[f], r))
    done = collections.Counter()
    for d, form in forms(bundle):
        pics = collections.defaultdict(list)
        for p, field, _, _ in form:
            pics[p].append(field)
        for p, fields in pics.items():
            window = rd.split(fields[0])[0]
            views = reader.windows[window]
            ticks = [(n, f) for n, f in views[0]['fields'].items() if f['kind'] == 'tick' and 'label' in f]
            if not (window in TABS or ticks or window == 'Friend List') or done[d, window] == 3:
                continue
            pic = picture(bundle, d, p)
            good = {f: ask(pic, f) for f in fields}
            fields = [f for f in fields if good[f]]
            if '(not shown)' in good.values() and window != 'Channel':
                continue
            done[d, window] += 1
            rows = pic.rows
            if window in TABS:
                x0, y0, x1, y1 = TABS[window]
                ink = [x for x in range(x0, x1) if any(pic.px(x, y) != rd.FACE for y in range(y0 + 1, y1))]
                box = ink[0] - 1, y0, ink[-1] + 2, y1 + 3
                if pic.px(box[0], y1) in (rd.BLACK, rd.FACE) and rd.BLACK in [pic.px(x, y1 + 3) for x in range(x0, x1)]:
                    count['tab that had the focus already', 'picture'] += 1
                    compare('tab that had the focus already', pic, fields, good, bool(fields))
                    continue
                for how in ('whole', 'open'):
                    pic.rows = frame(rows, *box, how)
                    compare('tab, frame ' + how, pic, fields, good, True)
                for how in ('one dot less', 'shifted', 'one side less', 'something more'):
                    pic.rows = frame(rows, *box, how)
                    compare('tab, frame damaged', pic, fields, good, False)
            for name, f in ticks:
                x0, y0, x1, y1 = f['label']['rect']
                pic.rows = frame(rows, x0 - 2, y0 - 2, x1 + 1, y1 + 1, 'whole')
                compare('tick, frame whole', pic, [q for q in fields if q == window + ': ' + name], good, True)
            if window == 'Friend List':
                pic.rows = rows
                table = next(v for v in views if reader.shows(pic, v))['tables'][0]
                marked = DATA['colours']['marked']
                cells = sorted(table['columns'].values())
                for k in (1, 2, 5, 11, 22):
                    top = table['top'] + (k - 1) * table['step']
                    low = top + table['height'] - 1
                    new = [bytearray(r) for r in rows]
                    # the chosen line has a grey ground as long as the list doesn't have the focus
                    black = DATA['colours']['face' if pic_plain(rows, cells[0][1] - 3, top, rd.FACE) else 'black']
                    for x0, x1 in cells:
                        for y in range(top, low + 1):
                            for x in range(x0, x1):
                                dot = (x + y) % 2 == 0 and (y == low or x == cells[0][0] or x == cells[-1][1] - 1)
                                new[y][3 * x:3 * x + 3] = rd.DOT if dot else bytes(
                                    marked[i][black[i].index(rows[y][3 * x + i])] for i in range(3))
                    line = [f for f in fields if f.startswith('line %d,' % k)]
                    pic.rows = new
                    compare('chosen line of a list', pic, line, good, True)
                    for x0, x1 in cells:        # one dot less in each cell
                        x = (x0 + x1) // 2
                        x += (x + low) % 2
                        new[low][3 * x:3 * x + 3] = rd.BLUE
                    compare('chosen line, a dot less', pic, line, good, False)
    for p, x0, x1, low, start, text in CHOSEN:
        pic = picture(bundle, 'first-main', p)
        try:
            r = reader.letters.line([pic.rows[y][3 * x0:3 * x1] for y in range(low - 15, low + 1)], 12, (0, 0, x1 - x0, 16),
                                    ['black', 'marked'], {'start': start}, True)
        except rd.Unsure as e:
            r = str(e)
        count['chosen line in a real picture', 'right' if r == text else 'wrong'] += 1
        if r != text:
            wrong.append((p, text, r))
    for q in sorted(count.items()):
        print('  %-36s %-10s %d' % (q[0] + (q[1],)) if len(q[0]) == 2 else q)
    for q in wrong[:30]:
        print('  ', q)
    return not wrong


# ---------------------------------------------------------------- the filled form

def form(form_, filled):
    with open(form_, encoding='utf-8', newline='') as f:
        a = f.read().split('\n')
    with open(filled, encoding='utf-8', newline='') as f:
        b = f.read().split('\n')
    bad = [] if len(a) == len(b) else ['%d lines, not %d' % (len(b), len(a))]
    count, unread = collections.Counter(), 0
    for i, (x, y) in enumerate(zip(a, b)):
        p, q = x.split('\t'), y.split('\t')
        if i and x and x[0] != '#':
            if len(q) != 4 or p[:2] + p[3:] != q[:2] + q[3:]:
                bad.append('line %d is changed' % (i + 1))
            t = q[2]
            if not t:
                bad.append('line %d is empty' % (i + 1))
            unread += t == '(unreadable)'
            count[t if t in rd.MARKS else 'empty' if not t else 'cut' if '(cut)' in t else 'text'] += 1
            if t != t.strip():
                bad.append('line %d: space at the edge' % (i + 1))
        elif x != y:
            bad.append('line %d is changed' % (i + 1))
    with open(filled + '.notes.tsv', encoding='utf-8') as f:
        notes = sum(1 for q in f) - 1
    if notes != unread:
        bad.append('%d values are unreadable, but there are %d notes' % (unread, notes))
    print(os.path.basename(filled), dict(count))
    for q in bad[:20]:
        print('  ', q)
    return not bad


# ---------------------------------------------------------------- a random part to look at

DIGITS = ['757557', '262227', '717477', '717177', '557117', '747177', '747577', '711222', '757577', '757177']


def number(n):
    """a number as rows of small squares, 3 x 6 each"""
    rows = []
    for j in range(6):
        rows.append([b for c in str(n) for b in [int(v) for v in '{:03b}'.format(int(DIGITS[int(c)][j]))] + [0]])
    return rows


def spot(reader, window, name, pic):
    """the rectangle of a value, with something around it"""
    for v in reader.windows[window]:
        if not reader.shows(pic, v):
            continue
        if name in v['fields']:
            x0, y0, x1, y1 = v['fields'][name]['box']
            if v['fields'][name]['kind'] == 'lines':
                y1 = y0 + 120
            return x0 - 3, y0 - 3, x1 + 3, y1 + 3
        if name in v.get('letters', {}):
            b = v['letters'][name]['boxes']
            return b[0][0] - 3, b[0][1] - 3, b[-1][2] + 3, b[-1][3] + 3
        for t in v.get('tables', []):
            k, _, c = name[5:].partition(', ')
            if c in t['columns']:
                k = reader.row(pic, t, int(k))
                x0, x1 = t['columns'][c]
                y = t['top'] + (k - 1) * t['step']
                return x0 - 2, y - 2, x1 + 2, y + t['height'] + 2


def kind_of(name, text, pic, at):
    c = collections.Counter(pic.px(x, y) for x in range(at[0] + 5, at[2] - 25) for y in range(at[1] + 5, at[3] - 5))
    colour = 'marked' if c.get(b'\x00\x78\xd4') else 'grey' if text not in rd.MARKS and not any(max(q) < 100 for q in c) else 'black'
    kind = text if text in rd.MARKS else 'number' if text.replace('.', '').isdigit() else 'cut' if '(cut)' in text else 'text'
    return colour, kind


def part(bundle, filled, out, seed, number_of, folder=None):
    """from every window and every kind of value something, the rest at random"""
    rnd = random.Random(seed)
    reader = rd.Reader(DATA)
    pool = collections.defaultdict(list)
    for d, _ in forms(bundle, folder):
        with open(os.path.join(filled, d + '.tsv'), encoding='utf-8') as f:
            for line in f.read().split('\n')[1:]:
                if line and line[0] != '#':
                    p, field, text, _ = line.split('\t')
                    if text != '(unreadable)':
                        w, name = rd.split(field)
                        k = text if text in rd.MARKS else 'number' if text.replace('.', '').isdigit() else 'cut' if '(cut)' in text else 'text'
                        pool[w, k].append((d, p, field, text))
    keys = sorted(pool)
    share = {'(empty)': 1, '[ ]': 1, '(greyed)': 1, '(not shown)': 2, '[x]': 2, 'number': 5, 'text': 14, 'cut': 6}
    order = [k for k in keys for _ in range(share.get(k[1], 3))]
    rnd.shuffle(order)
    first = list(keys)
    rnd.shuffle(first)
    chosen, i = [], 0
    order = first + order
    while len(chosen) < number_of and any(pool.values()):
        k = order[i % len(order)]
        i += 1
        if pool[k]:
            chosen.append(pool[k].pop(rnd.randrange(len(pool[k]))))
    rnd.shuffle(chosen)
    S, W = 3, 1500
    x = y = high = sheet = 0
    canvas, log = [], ['number\tsheet\tfolder\tpicture\tfield\tcolour\ttext']
    kinds = collections.Counter()

    def flush():
        nonlocal canvas, x, y, high, sheet
        if canvas:
            sheet += 1
            with open('%s-%d.png' % (out, sheet), 'wb') as f:
                f.write(png(W, len(canvas), canvas))
        canvas, x, y, high = [], 0, 0, 0
    for n, (d, p, field, text) in enumerate(chosen, 1):
        pic = picture(bundle, d, p)
        window, name = rd.split(field)
        at = spot(reader, window, name, pic)
        colour, kind = kind_of(name, text, pic, at)
        kinds[d.split('-')[-1]] += 1
        kinds[colour] += 1
        kinds[kind] += 1
        kinds['window ' + window] += 1
        x0, y0, x1, y1 = max(0, at[0]), max(0, at[1]), min(pic.w, at[2]), min(pic.h, at[3])
        # only the part with something in it, if the box is wide
        while x1 - x0 > 330 and len({pic.px(q, r) for q in range(x1 - 40, x1 - 6) for r in range(y0 + 6, y1 - 6)}) == 1:
            x1 -= 30
        while x1 - x0 > 330 and len({pic.px(q, r) for q in range(x0 + 6, x0 + 40) for r in range(y0 + 6, y1 - 6)}) == 1:
            x0 += 30
        while y1 - y0 > 50 and len({pic.px(q, r) for q in range(x0 + 6, x1 - 6) for r in range(y1 - 20, y1 - 6)}) == 1:
            y1 -= 12
        w, h = (x1 - x0) * S + 60, (y1 - y0) * S + 8
        if x + w > W:
            x, y, high = 0, y + high, 0
        if y + h > 1500:
            flush()
        while len(canvas) < y + h:
            canvas.append(bytearray(b'\xff\xe0\xff' * W))
        for j, r in enumerate(number(n)):
            for i_, b in enumerate(r):
                if b:
                    for q in range(3):
                        canvas[y + 4 + 3 * j + q][3 * (x + 2 + 3 * i_):3 * (x + 5 + 3 * i_)] = b'\x90\0\0' * 3
        for j in range(y0, y1):
            row = bytearray()
            for q in range(x0, x1):
                row += pic.px(q, j) * S
            row = row[:3 * (W - x - 54)]
            for q in range(S):
                canvas[y + 2 + (j - y0) * S + q][3 * (x + 54):3 * (x + 54) + len(row)] = row
        log.append('%d\t%d\t%s\t%s\t%s\t%s\t%s' % (n, sheet + 1, d, p, field, colour, text))
        x += w
        high = max(high, h)
    flush()
    with open(out + '.tsv', 'w', encoding='utf-8') as f:
        f.write('\n'.join(log) + '\n')
    print('%d values with seed %s on %d sheets' % (len(chosen), seed, sheet))
    print(', '.join('%s: %d' % q for q in sorted(kinds.items())))
    return True


if __name__ == '__main__':
    a = sys.argv[1:]
    todo = {'unknown': (unknown, 1), 'drawn': (drawn, 0), 'disturbed': (disturbed, 1), 'focus': (focus, 1),
            'form': (form, 2), 'part': (part, 5)}
    if not a or a[0] not in todo or len(a) - 1 not in (todo[a[0]][1], todo[a[0]][1] + (a[0] in ('unknown', 'disturbed', 'part'))):
        sys.exit(__doc__)
    if a[0] == 'part':
        a[4:6] = [int(a[4]), int(a[5])]
    good = todo[a[0]][0](*a[1:])
    print('OK' if good else 'NOT OK')
    sys.exit(not good)
