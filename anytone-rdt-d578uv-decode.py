#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Reads one .rdt file of the CPS of the AnyTone AT-D578UV and writes what is in it.

    python3 anytone-rdt-d578uv-decode.py LAYOUT.json FILE.rdt OUT.json

LAYOUT.json is anytone-rdt-d578uv-layout.json; everything that is particular to the format comes from there. OUT.json is described in anytone-rdt-d578uv-output.md.
Exit code: 0 read; 1 refused (the message says why, OUT.json isn't written); 2 wrong call, or a file that can't be opened.
"""
import sys, json, itertools
from fractions import Fraction


class Refused(Exception):
    """this file isn't covered, or it is damaged"""


class Unknown(Exception):
    """the samples don't tell what the CPS shows for this"""


class Undecided(Exception):
    """a text longer than any sample had: it isn't known whether its closing zero is there"""
    def __init__(self, node, seen, long):
        self.node, self.seen, self.long = node, seen, long


# ---------------------------------------------------------------- the parts of the file, one after the other

class Reader:
    def __init__(self, layout, data, full):
        self.L, self.b, self.full, self.odd = layout, data, full, []

    def number(self, p, w, what):
        if p + w > len(self.b):
            raise Refused('the file ends in ' + what)
        return int.from_bytes(self.b[p:p + w], 'little')

    def parts(self, nodes, p, out, last=None):
        b = self.b
        for nd in nodes:
            t, name = nd['t'], nd['id']
            if t == 'bytes':
                q = p + nd['n']
                v = b[p:q]
            elif t == 'text':
                v, q = self.text(nd, p)
            elif t == 'opt':
                c = self.number(p, 1, name)
                q, v = p + 1, None
                if c:
                    v = {}
                    q = self.parts(nd['then'], q, v)
                out[name] = bytes([c])
                for x in nd['then']:
                    out[x['id']] = v[x['id']] if v else bytes(x['n']) if x['t'] == 'bytes' else b''
                p = q
                continue
            elif t == 'list':
                n = self.number(p, nd['w'], name)
                q, v = p + nd['w'], []
                for _ in range(n):
                    r = {}
                    q = self.parts(nd['item'], q, r)
                    v.append(r)
                last = v
            elif t == 'same':
                q, v = p, []
                for _ in last:
                    r = {}
                    q = self.parts(nd['item'], q, r)
                    v.append(r)
            elif t == 'block':
                e = p + nd['w'] + self.number(p, nd['w'], name)
                q, v = p + nd['w'], []
                if e > len(b):
                    raise Refused('the file ends in ' + name)
                while q < e - nd['tail']:
                    r = {}
                    q = self.parts(nd['item'], q, r)
                    v.append(r)
                if q != e - nd['tail']:
                    raise Refused('the records of %s don\'t fill the size that is given for them' % name)
                want = self.L['check']['tails'][name].get('with records' if v else 'without records', [])
                if v and b[q:e].hex() not in want:
                    self.odd.append('%s: the byte behind the records is %s, in all samples %s' % (name, b[q:e].hex(), ', '.join(want)))
                q = e
            elif t == 'sub':
                n = self.number(p, 1, name)
                q = p + 1 + n * nd['iw']
                v = b[p + 1:q]
            elif t == 'packed':
                v, q = self.packed(nd, p)
            else:
                raise Refused('the layout has a part of an unknown kind: ' + t)
            if q > len(b):
                raise Refused('the file ends in ' + name)
            out[name] = v
            p = q
        return p

    def text(self, nd, p):
        b, m = self.b, nd['max']
        q = b.find(0, p)
        if nd.get('len') == 'before':   # a byte before the text gives its length
            q = p + b[p - 1 - nd['back']]
            v = b[p:q]
            if len(v) and min(v) < 32:
                raise Refused('a control character in the text ' + nd['id'])
            return v, q
        if nd.get('open') and nd['id'] in self.full:
            m = self.full[nd['id']]
        elif nd.get('open') and (q < 0 or q - p > nd['longest_seen']):
            raise Undecided(nd['id'], nd['longest_seen'], (q if q >= 0 else len(b)) - p)
        if m is not None and (q < 0 or q - p >= m):
            v, q = b[p:p + m], p + m
        elif q < 0:
            raise Refused('the file ends in ' + nd['id'])
        else:
            v, q = b[p:q], q + 1
        if v and min(v) < 32:
            raise Refused('a control character in the text ' + nd['id'])
        return v, q

    def packed(self, nd, p):
        """texts of letters of fewer than 8 bits, each closed by a letter 0; then up to the next whole byte"""
        b, bits, out, cur, i = self.b, nd['bits'], [], bytearray(), 0
        mask = (1 << bits) - 1
        while len(out) < nd['n']:
            k = p + i * bits // 8
            if k >= len(b):
                raise Refused('the file ends in ' + nd['id'])
            pair = b[k:k + 2].ljust(2, b'\0')
            s = i * bits % 8
            c = (int.from_bytes(pair, 'little') >> s if nd['order'] == 'little' else int.from_bytes(pair, 'big') >> (16 - s - bits)) & mask
            i += 1
            if c:
                if c < 32:
                    raise Refused('a control character in the text ' + nd['id'])
                cur.append(c)
            else:
                out.append(bytes(cur))
                cur = bytearray()
        rest = -(i * bits) % 8
        if rest:
            last = b[p + i * bits // 8]
            fill = last >> (8 - rest) if nd['order'] == 'little' else last & ((1 << rest) - 1)
            if fill != self.L['check']['padding']:
                self.odd.append('%s at %d: the bits that fill up the last byte are %d, in all samples %s' % (nd['id'], p, fill, self.L['check']['padding']))
        return out, p + (i * bits + 7) // 8


# ---------------------------------------------------------------- one file

class File:
    def __init__(self, layout, data):
        self.L, self.data = layout, data
        self.notes = []
        C = layout['check']
        n = C['size']
        if len(data) < 64:
            raise Refused('the file is too short')
        self.tree = self.read()
        self.check()
        self.lists = {}   # name -> place -> record
        for name, l in layout['lists'].items():
            recs, places = self.tree[l['node']], []
            for k, r in enumerate(recs):
                r = dict(r)
                r['behind'] = self.tree[l['behind']['node']][k] if 'behind' in l else {}
                r.update(r['behind'])
                pl = l['number']
                r['place'] = self.code({'at': [self.item(l['node'])[0]['id'], pl.get('at', 0)], 'w': pl['w']}, r) + 1 - pl['first'] if pl else k + 1
                r['list'] = name
                places.append(r['place'])
                recs[k] = r
            if name in C['ascending'] and any(a >= b for a, b in zip(places, places[1:])):
                raise Refused('the numbers of the records of %s don\'t go up' % name)
            if name in C['never_twice'] and len(set(places)) < len(places):
                raise Refused('two records of %s have the same number' % name)
            if places and max(places) > C['highest_place'][name]:
                self.notes.append('%s: line %d; the samples have none above %d' % (name, max(places), C['highest_place'][name]))
            self.lists[name] = dict(zip(places, recs))
        for x in C['lengths']:
            for r in self.tree[layout['lists'][x['list']]['node']] if x['list'] else [None]:
                have, text = self.code({'at': x['at']}, r), r[x['text']] if r else self.tree[x['text']]
                if have != len(text) and not (len(text) == x.get('cut_at') and have > len(text)):
                    raise Refused('%s: a text has %d letters, but the file says %d' % (x['list'] or x['text'], len(text), have))
        for x in layout['unknown']:
            for r in self.tree[layout['lists'][x['list']]['node']] if x['list'] and 'bits' in x else []:
                have = self.bytes(x['at'], 1, r)[0] & x['bits']
                if str(have) not in x['values']:
                    self.notes.append('%s, byte %d of line %d of %s: bits %02x; the meaning is unknown' % (*x['at'], r['place'], x['list'], have))
        for x in C['unused_texts']:
            for r in self.tree[layout['lists'][x['list']]['node']]:
                have = self.text(r[x['node']][x['k']])
                if have not in x['values']:
                    self.notes.append('line %d of %s: text %d behind the record is %r, in the samples only %s; the meaning is unknown' % (r['place'], x['list'], x['k'] + 1, have, x['values']))
        for x in C['between_members']:
            for r in self.tree[layout['lists'][x['list']]['node']]:
                odd = set(r[x['node']][x['byte']::x['step']]) - set(x['values'])
                if odd:
                    self.notes.append('line %d of %s: byte %d of a member is %s, in all samples %s; the meaning is unknown' % (r['place'], x['list'], x['byte'], sorted(odd), x['values']))
        for name, l in layout['lists'].items():
            for k, r in enumerate(self.tree[l['behind']['node']] if l.get('behind', {}).get('zeros_behind_text') else [], 1):
                b = b''.join(x for x in r.values() if isinstance(x, bytes))
                if 0 in b and any(b[b.index(0):]):
                    self.notes.append('entry %d of %s: something stands behind the closing 0 of the text; the meaning is unknown' % (k, l['behind']['node']))
        for x in layout['constant']:
            for r in self.tree[layout['lists'][x['list']]['node']] if x['list'] else [None]:
                have = self.bytes(x['at'], x['bytes'], r)
                if 'bits' in x:
                    have = bytes([have[0] & x['bits']])
                if have.hex() != x['value']:
                    self.notes.append('%s, byte %d%s: %s, but %s in all samples; the meaning is unknown' % (x['at'][0], x['at'][1], ' of line %d of %s' % (r['place'], x['list']) if r else '', have.hex(), x['value']))

    def item(self, node):
        return next(n for n in self.L['structure'] if n['id'] == node)['item']

    def read(self):
        """a text that is longer than in any sample can be read in several ways; the one is taken with which the whole file fits"""
        good, bad, todo, tried = [], None, [{}], 0
        while todo:
            full = todo.pop(0)
            tried += 1
            if tried > 3000:
                raise Refused('too many ways to read this file')
            tree = {}
            try:
                R = Reader(self.L, self.data, full)
                end = R.parts(self.L['structure'], 0, tree)
                if end != len(self.data):
                    raise Refused('%d bytes are left at the end' % (len(self.data) - end))
                self.tree = tree
                self.check()
                self.fits(tree)
                good.append((full, tree, R.odd))
            except Undecided as u:
                todo = [dict(full, **{u.node: m}) for m in [None] + list(range(u.seen + 1, min(u.long, 64) + 1))] + todo
            except Refused as e:
                bad = bad or e
        if not good:
            raise bad
        self.notes += good[0][2]
        if any(t != good[0][1] for _, t, _ in good):
            raise Refused('a text is longer than in any sample, and the file can be read in %d ways' % len(good))
        if good[0][0]:
            self.notes.append('longer than in any sample: the text %s' % ', '.join(sorted(good[0][0])))
        return good[0][1]

    def fits(self, tree):
        """numbers of records and lengths of texts, while it isn't sure yet how to read the file"""
        for name, l in self.L['lists'].items():
            pl = l['number']
            if pl and name in self.L['check']['ascending']:
                first = self.item(l['node'])[0]['id']
                v = [int.from_bytes(r[first][pl.get('at', 0):pl.get('at', 0) + pl['w']], 'little') for r in tree[l['node']]]
                if any(a >= b for a, b in zip(v, v[1:])):
                    raise Refused('the numbers of the records of %s don\'t go up' % name)
        for x in self.L['check']['lengths']:
            for r in tree[self.L['lists'][x['list']]['node']] if x['list'] else [tree]:
                if r[x['at'][0]][x['at'][1]] != len(r[x['text']]) and not (len(r[x['text']]) == x.get('cut_at') and r[x['at'][0]][x['at'][1]] > len(r[x['text']])):
                    raise Refused('%s: a text doesn\'t have the length that the file gives' % (x['list'] or x['text']))

    def check(self):
        C = self.L['check']
        for x in C['signature']:
            have = self.bytes(x['at'], len(x['text']))
            if have != x['text'].encode():
                raise Refused('%r stands where all samples have %r: another program, model or version' % (have.decode('latin-1'), x['text']))
        size = int.from_bytes(self.tree[C['size']['node']], 'little')
        if size != len(self.data) - C['size']['less']:
            raise Refused('the file is %d bytes long, but it says %d' % (len(self.data), size + C['size']['less']))

    # -- values
    def bytes(self, at, w, r=None):
        part = r[at[0]] if r is not None and at[0] in r else self.tree[at[0]]
        return part[at[1]:at[1] + w]

    def code(self, e, r=None):
        c = int.from_bytes(self.bytes(e['at'], e.get('w', 1), r), e.get('order', 'little'))
        return c & e['mask'] if 'mask' in e else c

    def part(self, name, r):
        return r[name] if r is not None and name in r else self.tree[name]

    def text(self, b, e=None):
        t = b.decode(self.L['letters'], 'replace')
        for x, y in ((e or {}).get('letters') or {}).items():
            t = t.replace(x, y)
        return t

    def cell(self, name, place, column):
        """one cell of the export of a list; None if there is no such line"""
        r = self.lists[name].get(place)
        return None if r is None else self.value(self.L['lists'][name]['columns'][column]['enc'], r)

    def met(self, w, r):
        """a condition on another setting of the same line"""
        if w['is'] in ('missing', 'there'):   # is a line in front of this one missing?
            return (sum(p < r['place'] for p in self.lists[w['list']]) < r['place'] - 1) == (w['is'] == 'missing')
        return (self.code(w, r) in w['codes']) == (w['is'] == 'in')

    def one_result(self, v, u):
        """The CPS shows a number times a factor, rounded. The samples leave open how many decimals the factor has, and perhaps how a half is rounded: do all ways give the same number?"""
        ways = {int(x + Fraction(1, 2)) if w == 'up' else -int(-(x - Fraction(1, 2)) // 1) for k in ('from', 'to') for x in [v * Fraction(*u[k])] for w in u['half']}
        if len(ways) > 1:
            raise Unknown('the samples leave open whether the CPS shows %s here (rounding)' % ' or '.join(map(str, sorted(ways))))

    def missing(self, e, r):
        """the line that a cell names, if it isn't there and the cell shows a fixed text for it"""
        if e and e['as'] == 'ref' and e['missing'] is not None:
            c = self.code(e, r)
            if str(c) not in e['words'] and c + 1 - e['first'] not in self.lists[e['list']]:
                return c + 1 - e['first']
        return None

    def value(self, e, r=None):
        """the text that the CPS shows or exports"""
        if e is None:
            raise Unknown('not found in the samples')
        a = e['as']
        if a == 'place':
            return str(r['place'])
        if a == 'const':
            return e['text']
        if a == 'text':
            v = self.part([n for n in e['node'] if n][-1], r)
            if v and 'only_empty' in e:
                raise Unknown('a text where all samples have none')
            return self.text(v, e)
        if a == 'packed':
            return self.text(self.part(e['node'], r)[e['k']])
        if a == 'line_text':
            x = self.lists[e['list']].get(e['line'])
            return self.text(x[e['node']], e) if x else e['missing']
        if a == 'by_line':
            v = self.tree[e['node']]
            if r['place'] > len(v):
                return '' if e.get('until_zero') else '\0' * e['w']
            v = b''.join(x for x in v[r['place'] - 1].values() if isinstance(x, bytes))
            if e.get('until_zero'):
                return self.text(v if 0 not in v else v[:v.index(0)])
            return self.text(v if 0 not in v else v[:v.index(0) + 1].ljust(e['w'], b' '))
        if a in ('choice', 'table', 'tick'):
            i = self.choice(e, r)
            return e['texts'][i] if a == 'choice' and e.get('texts') else i
        if a == 'number':
            c = self.code(e, r)
            if str(c) in e.get('words', {}):
                return e['words'][str(c)]
            v = c * Fraction(*e['mul']) + Fraction(*e['add'])
            if any(self.bytes([e['at'][0], e['at'][1] + e['w']], e.get('zero_behind', 0), r)):
                raise Unknown('the bytes behind the number aren\'t 0; no sample has that')
            u = e.get('other_unit')
            if u and self.code(u['if']) == u['if']['code']:   # a setting of the file says in which unit the window shows it
                self.one_result(v, u)
                v *= Fraction(*u['mul'])
            if 'open' in e:
                self.one_result(c, e['open'])
            if e.get('no_finer') and (v * 10**e['decimals']).denominator != 1:
                raise Unknown('code %d needs more than %d decimals; no sample shows what the CPS makes of that' % (c, e['decimals']))
            if 'within' in e and abs(figures(v, e['figures']) - v) > e['within'] * Fraction(*e['mul']):
                raise Unknown('code %d has more than %d figures; no sample shows what the CPS makes of that' % (c, e['figures']))
            t = decimals(figures(v, e.get('figures')), e['decimals'])
            return e.get('before', '') + '0' * (e.get('pad', 0) - len(t.split('.')[0])) + t + e.get('behind', '')
        if a == 'units':
            v = self.code(e, r) * Fraction(*e['mul']) + Fraction(*e['add'])
            behind, one, dec = e['small'] if v < e['below'] else e['large']
            return decimals(v / one, dec) + behind
        if a in ('octal', 'hex'):
            c = self.code(e, r)
            for d, t in sorted(((int(d), t) for d, t in e['behind'].items()), reverse=True):
                if c >= d:
                    c -= d
                    if c >= (8 if a == 'octal' else 16)**e['figures']:
                        break
                    return e['before'] + ('%0*o' if a == 'octal' else '%0*X') % (e['figures'], c) + t
            raise Unknown('code %d' % c)
        if a == 'chars':
            v = self.bytes(e['at'], e['w'], r)
            if e['side'] == 'last':
                n = self.bytes([e['at'][0], e['at'][1] + e['count']], 1, r)[0]
                if n > e['w'] or v[:e['w'] - n].strip(bytes([e['fill'], 0])):
                    raise Unknown('the number of letters doesn\'t fit')
                v = v[e['w'] - n:]
            elif e['side'] == 'behind':
                v = v.rstrip(bytes([e['fill']]))
            if v and min(v) < 32:
                raise Unknown('not a text: ' + v.hex())
            return self.text(v)
        if a == 'parts':
            return e['between'].join('%0*d' % (e['pad'], x) for x in self.bytes(e['at'], e['w'], r))
        if a == 'degrees':
            d, m, h = self.bytes(e['at'], 3, r)
            return decimals(d + (m + Fraction(h, 100)) / 60, e['decimals'])
        if a == 'sum':
            s, v = self.value(e['sign'], r), Fraction(self.value(e['of'], r))
            return decimals(v if s == '0' else v + Fraction(self.value(e['plus'], r)) * (1 if s == '+' else -1), e['decimals'])
        if a == 'case':
            c = str(self.code(e, r))
            if c not in e['cases']:
                raise Unknown('code %s' % c)
            return self.value(e['cases'][c], r)
        if a == 'ref':
            c = self.code(e, r)
            if str(c) in e['words']:
                return e['words'][str(c)]
            t = self.cell(e['list'], c + 1 - e['first'], e['column'])
            if t is None and 'else' in e:   # the box shows the first member then
                there = [n for n in self.members(e['else'], r) if n in self.lists[e['list']]]
                if there:
                    return self.cell(e['list'], there[0], e['else']['column'])
            if t is None and e['missing'] is None:
                raise Unknown('line %d of %s doesn\'t exist' % (c + 1 - e['first'], e['list']))
            return e['missing'] if t is None else t
        if a == 'shown_by':   # the box doesn't always show the text that belongs to the code: another setting says when
            t = self.value(e['of'], r)
            fits = lambda rule: any(x == '*' or t is x or t == x for x in rule['own']) and all(self.met(w, r) for w in rule['where'])   # '*': any number
            for rule in e['rules']:
                if fits(rule):
                    return rule.get('shows', t)
            raise Unknown('what the box has for %r with these other settings: %s' % (t, next((x['why'] for x in e['not_seen'] if fits(x)), 'no picture shows it')))
        if a == 'refs':
            out = []
            for n in self.members(e, r):
                t = self.cell(e['list'], n, e['column'])
                if t is None and e['missing'] is None:
                    raise Unknown('line %d of %s doesn\'t exist' % (n, e['list']))
                out.append(e['missing'] if t is None else t)
            return e['between'].join(out)
        if a == 'listed':
            t, h = self.value(e['is'], r), e['holds']
            return e['listed'] if t == e['when'] and r['place'] in {self.code(h, x) + 1 - h['first'] for x in self.lists[e['list']].values()} else t
        if a == 'same_line':
            t = self.cell(e['list'], r['place'], e['column'])
            if t is None and not e['other']:
                raise Unknown('not in the file: the CPS exports this line from line %d of %s, which doesn\'t exist' % (r['place'], e['list']))
            return self.value(e['other'], r) if t is None else t
        if a == 'line_of':
            x = self.lists[e['list']].get(e['line'])
            t = None if x is None or not all(self.cell(e['list'], e['line'], k) for k in range(len(self.L['lists'][e['list']]['columns']))) else self.cell(e['list'], e['line'], e['column'])
            if t is None and e['missing'] is None:
                raise Unknown('line %d of %s doesn\'t exist' % (e['line'], e['list']))
            return e['missing'] if t is None else t
        if a == 'of_line':
            x = self.lists[r['list']].get(e['line'])
            t = self.value(e['enc'], x) if x else e['missing']
            if 'letters' in e:
                t = t[:self.bytes(e['letters'], 1, r)[0]]
            return t
        if a == 'by_place':
            if r['place'] == 1:
                return self.value(e['first_line'], r)
            one = self.lists[r['list']].get(1)
            if one and self.value(e['first_line'], one) not in e['settled_for']:
                raise Unknown('no sample has something in this column in line 1 and in another line')
            return self.value(e['other_lines'], r)
        raise Refused('the layout has an unknown encoding: ' + a)

    def members(self, e, r):
        v = r[e['node']]
        return [int.from_bytes(v[k:k + e['w']], e['order']) + 1 - e['first'] for k in range(e['off'], len(v), e['step'])]

    def choice(self, e, r=None):
        """number of the choice, counted from 0; for a tick true or false; for a table its text"""
        c = self.code(e, r)
        if 'from' in e and c >= e['from'][0]:
            return e['texts'].index(e['from'][1])
        if str(c) in e.get('untouched', {}):
            return e['untouched'][str(c)]
        if e['as'] == 'tick':
            if c not in (e['on'], e['off']):
                raise Unknown('code %d' % c)
            return c == e['on']
        if e['as'] == 'choice' and 'first' in e:
            m = e.get('mask', 255)
            i = (c // (m & -m) if 'mask' in e else c) - e['first']
            if not 0 <= i < len(e['texts']):
                raise Unknown('code %d' % c)
            return i
        if str(c) not in e['codes']:
            raise Unknown('code %d' % c)
        return e['codes'][str(c)]

    # -- what a field of a window shows
    def field(self, f, r=None):
        """text, true/false, or an object with more about a choice or a line of a list"""
        e = f['enc']
        if r is not None and isinstance(f.get('column'), int):
            shown = lambda: self.value(self.L['lists'][r['list']]['columns'][f['column']]['enc'], r)
            choice = e and e['as'] == 'choice' and e.get('texts')
            if not e or e['as'] == 'choice' and not choice or f.get('same_words') and not choice and e['as'] not in ('tick', 'shown_by'):
                return shown()
            if choice and f['same_words']:   # the window and the export use the same words
                t = shown()
                return {'choice': e['texts'].index(t) if t in e['texts'] else None, 'text': t}
        if e is None:
            raise Unknown('no place in the file was found for it')
        if e['as'] == 'case' and any(x['as'] == 'line' for x in e['cases'].values()):   # another setting says from which list the lines are
            c = str(self.code(e, r))
            if c not in e['cases']:
                raise Unknown('code %s of %s' % (c, e['by']))
            e = e['cases'][c]
            if e['as'] == 'const':
                return {'choice': None, 'text': e['text']}
        if e['as'] == 'line':
            return self.line(e, self.code(e, r))
        if e['as'] == 'shown_by' and e['of']['as'] == 'choice':
            t = self.value(e, r)
            return {'choice': e['of']['texts'].index(t), 'text': t}
        if e['as'] == 'member':
            c = self.code(e, r)
            if str(c) in e['words']:
                return {'choice': c, 'text': e['words'][str(c)]}
            z = self.lists['Zone'].get(self.line(e['zone'], self.code(e['zone'])).get('line'))
            if z is None:
                raise Unknown('the zone doesn\'t exist')
            m = self.members(next(x['enc'] for x in self.L['lists']['Zone']['columns'] if x['enc']['as'] == 'refs'), z)
            if c > len(m):
                if 'beyond' not in e:
                    raise Unknown('the zone has no member %d' % c)
                return {'choice': next((int(k) for k, t in e['words'].items() if t == e['beyond']), None), 'text': e['beyond'], 'missing_member': c}   # the file names this member; the box shows the word then
            return {'choice': c, 'text': self.cell('Channel', m[c - 1], 1), 'list': 'Channel', 'line': m[c - 1]}
        if e['as'] == 'table_line':
            return self.table_line(e, self.code(e, r))
        if e['as'] == 'tick':
            return self.choice(e, r)
        if e['as'] == 'choice':
            i = self.choice(e, r)
            if e.get('texts'):
                return {'choice': i, 'text': e['texts'][i]}
            raise Unknown('the choices are lines of a list')
        return self.value(e, r)

    def table_line(self, e, c):
        """a drop-down with the lines of a table that have a number"""
        if not c:
            return {'choice': 0, 'text': e['lead'][0]}
        T = self.L['tables'][e['table']]
        g = next(f for f in T['fields'] if f['field'] == e['shown'])
        no = {k + 1: self.value(moved(g['enc'], k * g['step'])) for k in range(T['lines'])}
        offered = [k for k in no if self.code(moved(g['enc'], (k - 1) * g['step']))]
        got = []
        for how in e['means']:
            k = c if how == 'line' else next((k for k in offered if no[k] == str(c)), None) if how == 'number' else offered[c - 1] if c <= len(offered) else None
            got.append(k if k in offered else None)
        if len(set(got)) > 1:
            raise Unknown('code %d can mean different lines of %s: %s' % (c, e['table'], ', '.join('%s: %s' % x for x in zip(e['means'], got))))
        if got[0] is None:
            raise Unknown('line %d of %s has no number' % (c, e['table']))
        return {'choice': len(e['lead']) + offered.index(got[0]), 'text': no[got[0]], 'list': e['table'], 'line': got[0]}

    def offered(self, e):
        """the lines that a drop-down shows"""
        L = self.L['lists'][e['list']]
        there = [p for p in sorted(self.lists[e['list']]) if p not in L.get('not_exported', ())]
        if e.get('only'):   # channels of a certain kind
            kind = next(k for k, x in enumerate(L['columns']) if x['name'] == 'Channel Type')
            fits = lambda p: self.cell(e['list'], p, kind).startswith(e['only'])
        else:
            fits = lambda p: True
        vfo = {'never': lambda p: False, 'always': lambda p: True}.get(e.get('vfo'), fits)
        return [p for p in there if (vfo if p in e.get('vfo_lines', ()) else fits)(p)]

    def line(self, e, c):
        """a drop-down with lines of a list: which one, what is its name, and how many are above it"""
        there = self.offered(e)
        w = e['words'].get(str(c))
        n = c + 1 - e['first']
        if w is None and n == 0 and e['lead']:
            w = e['lead'][0]
        missing = {}
        if w is None and n not in there:
            missing = {'missing_line': n}   # the file names this line, but it isn't offered; what follows is what the box shows then
            if e.get('gone') and e['gone'] != 'first':
                w = e['gone']
            elif not there and e.get('empty'):
                w = e['empty']
            elif not there or e.get('gone') == '':
                return {'choice': None, 'text': '', **missing}   # nothing to choose, or nothing chosen: an empty box
            elif e.get('gone') == 'first':
                n = there[0]
            else:
                raise Unknown('line %d of %s %s' % (n, e['list'], 'isn\'t one that is offered here' if n in self.lists[e['list']] else 'doesn\'t exist'))
        if w is not None:
            return {'choice': e['lead'].index(w) if w in e['lead'] else len(e['lead']) + len(there) + e['tail'].index(w), 'text': w, **missing}
        return {'choice': len(e['lead']) + there.index(n), 'text': str(n) if e['shown'] == 0 else self.cell(e['list'], n, e['shown']), 'list': e['list'], 'line': n, **missing}


def figures(v, n):
    if n is None:
        return v
    q = Fraction(10)**(n - len(str(int(abs(v)))))
    return Fraction(int(v * q + Fraction(1, 2))) / q


def decimals(v, n):
    """n decimals; None: as few as needed"""
    if n is None:
        n = 0
        while n < 10 and v * 10**n != int(v * 10**n):
            n += 1
    q = v * 10**n
    r = int(q + Fraction(1, 2)) if q >= 0 else -int(-q + Fraction(1, 2))
    return '%s%d' % ('-' if r < 0 else '', abs(r) // 10**n) + ('.%0*d' % (n, abs(r) % 10**n) if n else '')


# ---------------------------------------------------------------- OUT.json

def decode(layout, data):
    F = File(layout, data)

    def get(f, *a):
        try:
            return f(*a)
        except Unknown as e:
            return {'unknown': str(e)}
    M = layout['mode']
    mode = str(F.code({'at': M['at']}))
    if mode not in M['codes']:
        raise Refused('frequency mode %s isn\'t one of those in the samples' % mode)
    out = {'file': {'bytes': len(data), 'signature': [x['text'] for x in layout['check']['signature']], 'frequency_mode': {'code': int(mode), 'name': M['codes'][mode], 'range': M['ranges'].get(mode)}}, 'fields': {}, 'lists': {}, 'tables': {}, 'unexplained': [{'at': x['at'], 'value': F.bytes(x['at'], x['bytes']).hex()} for x in layout['unknown'] if not x['list']], 'notes': F.notes}
    for f in layout['fields']:
        out['fields'][f['window'] + ': ' + f['field']] = get(F.field, f)
    for name, l in layout['lists'].items():
        rows, hidden = [], []
        lines = dict(F.lists[name])
        for p, always in l.get('always_shown', {}).items():
            if int(p) not in lines:
                lines[int(p)] = {'place': int(p), 'list': name, 'always': always}
        for p, r in sorted(lines.items()):
            x = {'line': p, 'in_file': 'always' not in r}
            if 'columns' in l:
                if 'always' in r:
                    x['export'] = [get(F.value, c['enc'], r) if v == 'record' else v for c, v in zip(l['columns'], r['always'])]
                    x['fields'] = dict(l['always_fields'][str(p)])
                else:
                    x['export'] = [get(F.value, c['enc'], r) for c in l['columns']]
                    gone = {str(k): n for k, n in ((k, F.missing(c['enc'], r)) for k, c in enumerate(l['columns'])) if n is not None}
                    if gone:
                        x['missing_lines'] = gone   # column of the export -> the line that the file names there, which doesn't exist
            if 'always' not in r:
                x['fields'] = {f['window'] + ': ' + f['field']: get(F.field, f, r) for f in l['fields']}
                subs = [c['enc'] for c in l.get('columns', []) if c['enc'] and c['enc']['as'] == 'refs']
                if subs:
                    x['members'] = F.members(subs[0], r)
            (hidden if p in l.get('not_exported', ()) else rows).append(x)
        empty = l.get('without_record')
        if empty:   # a window with a fixed number of lines
            rows = sorted(rows + [{'line': p, 'in_file': False, 'fields': dict(empty['shows'])} for p in range(1, empty['lines'] + 1) if p not in lines], key=lambda x: x['line'])
        out['lists'][name] = {'header': [c['name'] for c in l['columns']] if 'columns' in l else None, 'lines': rows}
        if hidden:
            out['lists'][name]['not_exported'] = hidden
    for name, t in layout['tables'].items():
        rows = []
        for k in range(t['lines']):
            if t.get('empty') and F.bytes([line_start(t)[0], line_start(t)[1] + k * t['line_bytes']], t['line_bytes']).hex() == t['empty']:
                continue
            x, r = {'line': k + 1}, {'place': k + 1, 'list': name}
            if t['columns']:
                x['export'] = [get(F.value, c['encs'][k] if 'encs' in c else moved(c['enc'], k * c['step']), r) for c in t['columns']]
            if t.get('fields'):
                x['fields'] = {f['window'] + ': ' + f['field']: get(F.field, dict(f, enc=moved(f['enc'], k * f['step']))) for f in t['fields']}
            rows.append(x)
        out['tables'][name] = {'header': [c['name'] for c in t['columns']] or None, 'lines': rows}
    return out


def line_start(t):
    return min((f['enc']['at'] for f in t['fields']), key=lambda a: a[1])


def moved(e, d):
    if not d or not e or 'at' not in e:
        return e
    return dict(e, at=[e['at'][0], e['at'][1] + d])


def main(argv):
    if len(argv) != 4:
        print(__doc__.split('\n\n')[1], file=sys.stderr)
        return 2
    try:
        layout = json.load(open(argv[1], encoding='utf-8'))
        data = open(argv[2], 'rb').read()
    except (OSError, ValueError) as e:
        print('can\'t open: %s' % e, file=sys.stderr)
        return 2
    try:
        out = decode(layout, data)
    except Refused as e:
        print('refused: %s' % e, file=sys.stderr)
        return 1
    with open(argv[3], 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
        f.write('\n')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
