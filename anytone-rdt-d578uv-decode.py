#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Reads one .rdt file of the CPS of the AnyTone AT-D578UV and writes what is in it.

    python3 anytone-rdt-d578uv-decode.py LAYOUT.json FILE.rdt OUT.json

LAYOUT.json is anytone-rdt-d578uv-layout.json; everything that is particular to the format comes from there. OUT.json is described in anytone-rdt-d578uv-output.md.
Exit code: 0 read; 1 refused (the message says why, OUT.json isn't written); 2 wrong call, or a file that can't be opened.
"""
import sys, gc, json, itertools
from fractions import Fraction


WHOLE = {'as', 'at', 'w', 'order', 'mask', 'mul', 'add', 'decimals', 'seen', 'words', 'no_finer'}   # a number with nothing else to it
SAY = 20   # so many notes of one kind are written out


class Refused(Exception):
    """this file isn't covered, or it is damaged"""


class Unknown(Exception):
    """the samples don't tell what the CPS shows for this; more: what the file has"""
    def __init__(self, why, **more):
        super().__init__(why)
        self.more = more


class Undecided(Exception):
    """a text longer than any sample had: it isn't known whether its closing zero is there"""
    def __init__(self, node, seen, long):
        self.node, self.seen, self.long = node, seen, long


# ---------------------------------------------------------------- the parts of the file, one after the other

class Reader:
    def __init__(self, layout, data, full, kept=None):
        self.L, self.b, self.full, self.odd = layout, data, full, []
        self.ways = full
        self.kept = {} if kept is None else kept   # lists that were read in an earlier try: (part, place, ways) -> result

    def number(self, p, w, what):
        if p + w > len(self.b):
            raise Refused('the file ends in ' + what)
        return int.from_bytes(self.b[p:p + w], 'little')

    def parts(self, nodes, p, out, last=None):
        b = self.b
        for nd in nodes:
            t, name = nd['t'], nd['id']
            if t in ('list', 'block') and self.full:
                v, p = self.once(nd, p)
                last = v
                out[name] = v
                continue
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

    def once(self, nd, p):
        """a list, for a file that is tried in several ways: only what is inside it can change how it is read"""
        inside = [nd['item']]
        ways = []
        for nodes in inside:
            for x in nodes:
                if x['id'] in self.full:
                    ways.append((x['id'], self.full[x['id']]))
                inside += [x[k] for k in ('then', 'item') if k in x]
        k = nd['id'], p, tuple(ways)
        if k not in self.kept:
            R, out = Reader(self.L, self.b, {}, self.kept), {}
            R.ways, R.full = dict(ways), {}
            try:
                q = R.parts([nd], p, out)
                self.kept[k] = out[nd['id']], q, R.odd, None
            except (Refused, Undecided) as e:
                self.kept[k] = None, None, [], e
        v, q, odd, e = self.kept[k]
        if e:
            raise e
        self.odd += odd
        return v, q

    def text(self, nd, p):
        b, m = self.b, nd['max']
        q = b.find(0, p)
        if nd.get('len') == 'before':   # a byte before the text gives its length
            q = p + b[p - 1 - nd['back']]
            v = b[p:q]
            self.letters(nd, v)
            return v, q
        if nd.get('open') and nd['id'] in self.ways:
            m = self.ways[nd['id']]
        elif nd.get('open') and (q < 0 or q - p > nd['longest_seen']):
            raise Undecided(nd['id'], nd['longest_seen'], (q if q >= 0 else len(b)) - p)
        if m is not None and (q < 0 or q - p >= m):
            v, q = b[p:p + m], p + m
        elif q < 0:
            raise Refused('the file ends in ' + nd['id'])
        else:
            v, q = b[p:q], q + 1
        self.letters(nd, v)
        return v, q

    def letters(self, nd, v):
        """a text has no control characters; a tab only where a sample has one"""
        if len(v) and min(v) < 32 and (nd['id'] not in self.L['check'].get('tab_in', ()) or min(v.replace(b'\t', b' ')) < 32):
            raise Refused('a control character in the text ' + nd['id'])

    def packed(self, nd, p):
        """texts of letters of fewer than 8 bits, each closed by a letter 0; then up to the next whole byte"""
        b, bits, out, got, i = self.b, nd['bits'], [], bytearray(), 0
        little, end, ones = nd['order'] == 'little', 0, (1 << bits) - 1
        turns = range(0, 8 * bits, bits) if little else range(7 * bits, -1, -bits)
        while len(out) < nd['n']:   # eight letters at a time: they fill whole bytes
            k = p + end // 8 * bits
            if k + i % 8 * bits // 8 >= len(b):
                raise Refused('the file ends in ' + nd['id'])
            word = int.from_bytes(b[k:k + bits].ljust(bits, b'\0'), nd['order'])
            got += bytes([word >> j & ones for j in turns])
            end += 8
            while len(out) < nd['n']:
                z = got.find(0, i)
                if z < 0:
                    break
                t = bytes(got[i:z])
                if t and min(t) < 32:
                    raise Refused('a control character in the text ' + nd['id'])
                out.append(t)
                i = z + 1
            if len(out) < nd['n'] and len(got) > i and min(got[i:]) < 32:
                raise Refused('a control character in the text ' + nd['id'])
        q = p + (i * bits + 7) // 8
        if q > len(b):
            raise Refused('the file ends in ' + nd['id'])
        rest = -(i * bits) % 8
        if rest:
            last = b[q - 1]
            fill = last >> (8 - rest) if little else last & ((1 << rest) - 1)
            if fill != self.L['check']['padding']:
                self.odd.append('%s at %d: the bits that fill up the last byte are %d, in all samples %s' % (nd['id'], p, fill, self.L['check']['padding']))
        return out, q


# ---------------------------------------------------------------- one file

class File:
    def __init__(self, layout, data):
        self.L, self.data = layout, data
        self.notes, self.said, self.kept = [], {}, {}
        C = layout['check']
        n = C['size']
        if len(data) < 64:
            raise Refused('the file is too short')
        self.tree = self.read()
        self.check()
        self.lists = {}   # name -> place -> record
        for name, l in layout['lists'].items():
            recs, places = self.tree[l['node']], []
            first = self.item(l['node'])[0]['id']
            number = l['number']
            odd = (number['more']['at'], number['more']['never_set']) if number and 'more' in number else None
            for k, r in enumerate(recs):
                r = dict(r)
                r['behind'] = self.tree[l['behind']['node']][k] if 'behind' in l else {}
                r.update(r['behind'])
                if odd and r[first][odd[0]] & odd[1]:
                    raise Refused('%s, record %d: bits %02x of byte %d aren\'t 0. Beside them stand the highest bits of the number of the line, so it isn\'t known which line this is; no sample has that' % (name, k + 1, odd[1], odd[0]))
                r['place'] = line_code(r[first], number) + 1 - number['first'] if number else k + 1
                r['list'] = name
                places.append(r['place'])
                recs[k] = r
            if places and min(places) < 1:
                raise Refused('%s: a record has the line number %d; the first line of a list is 1' % (name, min(places)))
            if name in C['ascending'] and any(a >= b for a, b in zip(places, places[1:])):
                raise Refused('the numbers of the records of %s don\'t go up' % name)
            if name in C['never_twice'] and len(set(places)) < len(places):
                raise Refused('two records of %s have the same number' % name)
            if places and max(places) > C['highest_place'][name]:
                self.notes.append('%s: line %d; the samples have none above %d' % (name, max(places), C['highest_place'][name]))
            self.lists[name] = dict(zip(places, recs))
        for x in C['named_up_to']:   # this list names lines of the other one; which bytes its numbers have is only shown by low lines
            high = max((self.code(x, r) + 1 - x['first'] for r in self.lists[x['list']].values()), default=0)
            if high > x['highest_named']:
                self.notes.append('%s names line %d of %s; the samples have none above %d there, so it isn\'t shown how a higher one is written. The number is read as in other places of the file' % (x['list'], high, x['of'], x['highest_named']))
        for x in C['lengths']:
            for r in self.tree[layout['lists'][x['list']]['node']] if x['list'] else [None]:
                have, text = self.code({'at': x['at']}, r), r[x['text']] if r else self.tree[x['text']]
                if have != len(text) and not (len(text) == x.get('cut_at') and have > len(text)):
                    raise Refused('%s: a text has %d letters, but the file says %d' % (x['list'] or x['text'], len(text), have))
        for x in layout['unknown']:
            for r in self.tree[layout['lists'][x['list']]['node']] if x['list'] and 'bits' in x else []:
                have = self.bytes(x['at'], 1, r)[0] & x['bits']
                if str(have) not in x['values']:
                    self.note(1, x, '%s, byte %d of line %d of %s: bits %02x; the meaning is unknown' % (*x['at'], r['place'], x['list'], have))
        for x in C['unused_texts']:
            for r in self.tree[layout['lists'][x['list']]['node']]:
                have = self.text(r[x['node']][x['k']])
                if have not in x['values']:
                    self.note(2, x, 'line %d of %s: text %d behind the record is %r, in the samples only %s; the meaning is unknown' % (r['place'], x['list'], x['k'] + 1, have, x['values']))
        for x in C['between_members']:
            for r in self.tree[layout['lists'][x['list']]['node']]:
                odd = set(r[x['node']][x['byte']::x['step']]) - set(x['values'])
                if odd:
                    self.note(3, x, 'line %d of %s: byte %d of a member is %s, in all samples %s; the meaning is unknown' % (r['place'], x['list'], x['byte'], sorted(odd), x['values']))
        for name, l in layout['lists'].items():
            for k, r in enumerate(self.tree[l['behind']['node']] if l.get('behind', {}).get('zeros_behind_text') else [], 1):
                b = b''.join(x for x in r.values() if isinstance(x, bytes))
                if 0 in b and any(b[b.index(0):]):
                    self.note(4, name, 'entry %d of %s: something stands behind the closing 0 of the text; the meaning is unknown' % (k, l['behind']['node']))
        for x in layout['constant']:
            for r in self.tree[layout['lists'][x['list']]['node']] if x['list'] else [None]:
                have = self.bytes(x['at'], x['bytes'], r)
                if 'bits' in x:
                    have = bytes([have[0] & x['bits']])
                if have.hex() != x['value']:
                    self.note(5, x, '%s, byte %d%s: %s, but %s in all samples; the meaning is unknown' % (x['at'][0], x['at'][1], ' of line %d of %s' % (r['place'], x['list']) if r else '', have.hex(), x['value']))
        for (_, key), n in self.said.items():
            if n > SAY:
                self.notes.append('%s: %d more notes like this' % (key, n - SAY))

    def note(self, kind, x, text):
        """the same thing can be odd in each line of a long list: only the first ones are written out"""
        key = kind, x if isinstance(x, str) else '%s, %s' % (x.get('list') or 'the file', ' '.join(map(str, x.get('at') or [x.get('node')])))
        self.said[key] = self.said.get(key, 0) + 1
        if self.said[key] <= SAY:
            self.notes.append(text)

    def item(self, node):
        return next(n for n in self.L['structure'] if n['id'] == node)['item']

    def read(self):
        """a text that is longer than in any sample can be read in several ways; the one is taken with which the whole file fits"""
        good, bad, todo, tried, kept = [], None, [{}], 0, {}
        while todo:
            full = todo.pop(0)
            tried += 1
            if tried > 3000:
                raise Refused('too many ways to read this file')
            tree = {}
            try:
                R = Reader(self.L, self.data, full, kept)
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
        self.notes += good[0][2][:SAY] + (['%d more notes about the ends of lists or texts' % (len(good[0][2]) - SAY)] if len(good[0][2]) > SAY else [])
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
                v = [line_code(r[first], pl) for r in tree[l['node']]]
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

    def keep(self, key, make):
        if key not in self.kept:
            self.kept[key] = make()
        return self.kept[key]

    def beside(self, o, r):
        """The windows show one number for all contacts of one type. Where is the contact that has this type and this number itself? One of the states that the layout names"""
        has = lambda x, q: self.code(x, q) == x['code']
        if not has(o['own']['type'], r):
            return 'no All Call'
        holders = self.keep(('holders', o['list']), lambda: [(p, has(o['type'], q)) for p, q in self.lists[o['list']].items() if has(o['number'], q)])
        if not all(same for _, same in holders):
            return 'another type'
        if len(holders) > 1:
            return 'several'
        if holders:
            return 'this line' if holders[0][0] == r['place'] else 'another line'
        own = o['own']['list']
        here = self.keep(('holders', own), lambda: [(p, None) for p, q in self.lists[own].items() if has(o['own']['number'], q)]) if own != o['list'] else ()
        return 'none there, one here' if any(p != r['place'] for p, _ in here) else 'none'

    def met(self, w, r):
        """a condition on another setting of the same line"""
        if w['is'] == 'line':   # does it name a line of another list, and is that one there?
            if 'only' in w and self.code(w['only'], r) != w['only']['code']:   # the place holds something else in this record
                return 'other' in w['states']
            c = self.code(w, r)
            n = c + 1 - w['first']
            q = self.lists[w['list']].get(n)
            there = 'there' + (': ' + self.cell(w['list'], n, w['split']['column']) if 'split' in w else '') if q is not None else None   # and what does it have in this column?
            if there and 'one' in w.get('split', ()) and self.beside(w['split']['one'], q) not in ('no All Call', 'none', 'this line'):
                there += ', beside another one'
            return ('none' if str(c) in w['words'] else there or self.gone_case(w['list'], n)) in w['states']
        if w['is'] == 'beside':
            return self.beside(w, r) in w['states']
        return (self.code(w, r) in w['codes']) == (w['is'] == 'in')

    def rule_fits(self, rule, t, r):
        """does this rule of a box count for this text and this record? '*': any number"""
        return any(x == '*' or t is x or t == x for x in rule['own']) and all(self.met(w, r) for w in rule['where'])

    def which(self, e, t, r):
        """the number of the rule that says what the box shows; t: the text that belongs to its own code"""
        return next((k for k, rule in enumerate(e['rules']) if self.rule_fits(rule, t, r)), None)

    def one_result(self, v, u):
        """The CPS shows a number times a factor, rounded. The samples leave open how many decimals the factor has, and perhaps how a half is rounded: do all ways give the same number?"""
        ways = {int(x + Fraction(1, 2)) if w == 'up' else -int(-(x - Fraction(1, 2)) // 1) for k in ('from', 'to') for x in [v * Fraction(*u[k])] for w in u['half']}
        if len(ways) > 1:
            raise Unknown('the samples leave open whether the CPS shows %s here (rounding)' % ' or '.join(map(str, sorted(ways))))

    def gone_case(self, name, n):
        """in which place would this line be, which isn't there?"""
        there = self.keep(('order', name), lambda: sorted(self.lists[name]))
        return missing_case(n, there, False) if there else 'empty list'

    def missing(self, e, r):
        """[(line, case)]: the lines that a cell names and that aren't there"""
        while e and e['as'] in ('case', 'of_line'):
            if e['as'] == 'case':
                e = e['cases'].get(str(self.code(e, r)))
            else:
                r, e = self.lists[r['list']].get(e['line']), e['enc']
                if r is None:
                    return []
        if not e or e['as'] not in ('ref', 'refs'):
            return []
        if e['as'] == 'ref':
            c = self.code(e, r)
            names = [] if str(c) in e['words'] else [c + 1 - e['first']]
        else:
            names = self.members(e, r)
        return [(n, self.gone_case(e['list'], n)) for n in names if n not in self.lists[e['list']]]

    def text_for_missing(self, e, n):
        """what the export has for a line that isn't there, if a sample has one in such a place"""
        if e['missing'] is None:
            raise Unknown('line %d of %s doesn\'t exist' % (n, e['list']), missing_line=n)
        if self.gone_case(e['list'], n) not in e['missing_in']:
            raise Unknown('line %d of %s doesn\'t exist; no sample has a missing line in this place here (%s)' % (n, e['list'], self.gone_case(e['list'], n)), missing_line=n)
        return e['missing']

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
            if e['decimals'] == 0 and e['mul'] == [1, 1] and e['add'][1] == 1 and e.keys() <= WHOLE:
                return str(c + e['add'][0])
            v = c * Fraction(*e['mul']) + Fraction(*e['add'])
            if any(self.bytes([e['at'][0], e['at'][1] + e['w']], e.get('zero_behind', 0), r)):
                raise Unknown('the bytes behind the number aren\'t 0; no sample has that')
            u = e.get('other_unit')
            if u and self.code(u['if']) == u['if']['code']:   # a setting of the file says in which unit the window shows it
                self.one_result(v, u)
                if 'only_after' in u and v:   # the CPS shows it only after another window has been opened
                    raise Unknown('the CPS shows %s here until the window %s has been opened since it was started, and %s from then on; the file doesn\'t say which' % (decimals(v, e['decimals']), u['only_after']['window'], decimals(v * Fraction(*u['mul']), e['decimals'])))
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
            if v and min(v) < 32 and not (e.get('tab') and v == b'\t'):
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
            n = c + 1 - e['first']
            t = self.cell(e['list'], n, e['column'])
            if 'instead' in e:   # the box doesn't always show the line that the file names
                all_ = self.members(e['members'], r) if 'members' in e else [n]
                if t is None or n not in all_:
                    return self.instead(e, c, n, t is not None, all_)
            if 'among' in e and t is not None and n not in self.members(e['among'], r):
                raise Unknown('the file names line %d of %s, which is no member here; no sample has that' % (n, e['list']))
            if 'only_for' in e and t is not None and self.cell(e['list'], n, e['only_for']['column']) not in e['only_for']['texts']:
                raise Unknown('line %d of %s has %r in "%s"; no sample shows this box for it' % (n, e['list'], self.cell(e['list'], n, e['only_for']['column']), e['only_for']['name']))
            return self.text_for_missing(e, c + 1 - e['first']) if t is None else t
        if a == 'shown_by':   # the box doesn't always show the text that belongs to the code: another setting says when
            t = self.value(e['of'], r)
            fits = lambda rule: self.rule_fits(rule, t, r)
            for x in e.get('no_picture', ()):   # these come first
                if fits(x):
                    raise Unknown('what the box has for %r with these other settings: %s' % (t, x['why']))
            k = self.which(e, t, r)
            if k is not None:
                return e['rules'][k].get('shows', t)
            raise Unknown('what the box has for %r with these other settings: %s' % (t, next((x['why'] for x in e['not_seen'] if fits(x)), 'no picture shows it')))
        if a == 'refs':
            out = []
            for n in self.members(e, r):
                t = self.cell(e['list'], n, e['column'])
                out.append(self.text_for_missing(e, n) if t is None else t)
            return e['between'].join(out)
        if a == 'listed':
            t, h = self.value(e['is'], r), e['holds']
            return e['listed'] if t == e['when'] and r['place'] in self.keep(('listed', e['list']), lambda: {self.code(h, x) + 1 - h['first'] for x in self.lists[e['list']].values()}) else t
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

    def instead(self, e, c, n, there, members):
        """what a box shows for a line that isn't there, or that is there but is no member: only in the cases that pictures show"""
        case = 'there, no member' if there else self.gone_case(e['list'], n)
        x, more = e['instead'].get(case, {}), {} if there else {'missing_line': n}
        what = 'the file names line %d of %s, which %s' % (n, e['list'], 'is no member here' if there else 'doesn\'t exist')
        M = [k for k in members if k in self.lists[e['list']]] if 'members' in e else []
        y = x if M or 'without_members' not in x else x['without_members']
        if 'members' in e and not M and y is x and x.get('shows') != 'text' or not x or 'codes' in y and c not in y['codes']:
            raise Unknown('%s%s; no picture shows what the box has then (%s)' % (what, '' if M or 'members' not in e else ', and no member is there', case), **more)
        if 'text' in y:
            return y['text']
        ways = {'lowest': min(M), 'higher': min((k for k in M if k > n), default=None), 'next': next((k for k in members[members.index(n):] if k in self.lists[e['list']]), None) if n in members else None}
        if any(ways[w] not in (None, M[0]) for w in x.get('or', ())):   # the pictures leave open which of them it is
            raise Unknown('%s; the pictures leave open which member the box has then (%s)' % (what, case), **more)
        return self.cell(e['list'], M[0], e['members']['column'])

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
    def like_column(self, f):
        """does the window show what the export has? Then what the field is, made from that text; else None"""
        e = f['enc']
        choice = e and e['as'] == 'choice' and e.get('texts')
        if not e or e['as'] == 'choice' and not choice or f.get('same_words') and not choice and e['as'] not in ('tick', 'shown_by'):
            return lambda t: t
        if choice and f['same_words']:   # the window and the export use the same words
            return lambda t: {'choice': e['texts'].index(t) if t in e['texts'] else None, 'text': t}
        return None

    def like_export(self, f, e, r):
        """the text of the export, for a window that has the same words"""
        t = self.value(e, r)
        for n, case in self.missing(e, r) if 'missing_pictured' in f else ():
            if case not in f['missing_pictured']:
                raise Unknown('the file names line %d of another list, which doesn\'t exist; the export has %r, but no picture shows what the window has for a line in this place (%s)' % (n, t, case), missing_line=n)
        return t

    def field(self, f, r=None):
        """text, true/false, or an object with more about a choice or a line of a list"""
        e = f['enc']
        if r is not None and isinstance(f.get('column'), int):
            how = self.like_column(f)
            if how:
                return how(self.like_export(f, self.L['lists'][r['list']]['columns'][f['column']]['enc'], r))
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
            if 'no_zone' in e and not self.lists['Zone']:   # no zone at all: the same word, whatever member the file names
                return {'choice': next((int(k) for k, t in e['words'].items() if t == e['no_zone']['text']), None), 'text': e['no_zone']['text'], 'missing_member': c}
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

    def last_window(self, y, name, e, v, r):
        """the window of one of the two channels at the end: only what the pictures of these two lines show; e: the encoding of the box"""
        g = y['fields'].get(name)
        t = v.get('text') if isinstance(v, dict) else v
        if isinstance(v, dict) and 'unknown' in v:
            return v
        if g and 'list' in g:
            c = self.code(g, r)
            n = c + 1 - g['first']
            case = 'word: ' + g['words'][str(c)] if str(c) in g['words'] else 'there' if n in self.lists[g['list']] else self.gone_case(g['list'], n)
            if any(x['case'] == case and x.get('text', t) == t for x in g['seen']):
                return v
        elif g:
            part = self.which(e, self.value(e['of'], r), r) if e['as'] == 'shown_by' else self.code(e, r) if e['as'] == 'case' else min(self.code(e, r), 1) if e['as'] == 'table_line' else None
            if 'texts' in g and not g['seen'] or any(x.get('text', t) == t and x.get('part') == part for x in g['seen']):
                return v
        return {'unknown': 'no picture shows the window of this line (Channel VFO A or B) in this case'}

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
            n = e.get('no_number')
            if n:   # known only where a picture shows it: the place of the line among those with a number, and whether its other box is empty
                o = n['other']
                left = bool(self.bytes([o['at'][0], o['at'][1] + (c - 1) * o['step']], o['w']).strip(b'0\0'))
                case = 'empty list' if not offered else 'before' if c < offered[0] else 'behind' if c > offered[-1] else 'between'
                if any((x['case'], x['other_left']) == (case, left) for x in n['cases']):
                    return {'choice': 0 if n['text'] == e['lead'][0] else None, 'text': n['text'], 'list': e['table'], 'missing_line': c}
            raise Unknown('line %d of %s has no number' % (c, e['table']))
        return {'choice': len(e['lead']) + offered.index(got[0]), 'text': no[got[0]], 'list': e['table'], 'line': got[0]}

    def offered(self, e):
        """the lines that a drop-down shows"""
        L = self.L['lists'][e['list']]
        there = [p for p in sorted({*self.lists[e['list']], *(int(p) for p in L.get('always_shown', ()))}) if p not in L.get('not_exported', ())]   # a line that the CPS shows without a record is offered too
        if e.get('only'):   # channels of a certain kind
            kind = next(k for k, x in enumerate(L['columns']) if x['name'] == 'Channel Type')
            fits = lambda p: self.cell(e['list'], p, kind).startswith(e['only'])
        else:
            fits = lambda p: True
        vfo = {'never': lambda p: False, 'always': lambda p: True}.get(e.get('vfo'), fits)
        return [p for p in there if (vfo if p in e.get('vfo_lines', ()) else fits)(p)]

    def choices(self, e):
        """the lines that a drop-down shows, and how many are above each; worked out once"""
        return self.keep(('offered', e['list'], e.get('only'), e.get('vfo'), tuple(e.get('vfo_lines', ()))), lambda: (lambda x: (x, {n: k for k, n in enumerate(x)}))(self.offered(e)))

    def line(self, e, c):
        """a drop-down with lines of a list: which one, what is its name, and how many are above it"""
        there, at = self.choices(e)
        w = e['words'].get(str(c))
        n = c + 1 - e['first']
        if w is None and n == 0 and e['lead']:
            w = e['lead'][0]
        missing = {}
        if w is None and n not in at:
            missing = {'missing_line': n}   # the file names this line, but it isn't offered; what follows is what the box shows then
            if not there:
                if 'empty' not in e or c not in e.get('empty_for', (c,)):
                    raise Unknown('the file names line %d of %s, but there is none to choose; no picture shows the box then' % (n, e['list']), missing_line=n)
                w = e['empty']
            elif e.get('gone') is None:
                raise Unknown('line %d of %s %s' % (n, e['list'], 'isn\'t one that is offered here' if n in self.lists[e['list']] else 'doesn\'t exist'), missing_line=n)
            elif missing_case(n, there, n in self.lists[e['list']]) not in e.get('gone_in', ()):
                raise Unknown('the file names line %d of %s, which isn\'t %s; no picture shows what the box has for a line in this place (%s)' % (n, e['list'], 'offered' if e.get('only') else 'there', missing_case(n, there, n in self.lists[e['list']])), missing_line=n)
            elif e['gone'] == 'first':
                n = there[0]
            else:
                w = e['gone']
            if w == '':
                return {'choice': None, 'text': '', **missing}   # nothing to choose, or nothing chosen: an empty box
        if w is not None:
            return {'choice': e['lead'].index(w) if w in e['lead'] else len(e['lead']) + len(there) + e['tail'].index(w), 'text': w, **missing}
        return {'choice': len(e['lead']) + at[n], 'text': str(n) if e['shown'] == 0 else self.cell(e['list'], n, e['shown']), 'list': e['list'], 'line': n, **missing}


def missing_case(n, there, known):
    """where is a line that isn't among those that are there? known: it exists, but isn't offered"""
    return ('no line' if n < 1 else 'before' if n < there[0] else 'behind' if n > there[-1] else 'between') + (', not offered' if known else '')


def names_one(e):
    """does a cell show something of one line of another list?"""
    return bool(e) and (e['as'] == 'ref' or e['as'] == 'case' and any(map(names_one, e['cases'].values())) or e['as'] == 'of_line' and names_one(e['enc']))


def only_exported(e, f):
    """are there cases of a missing line that the export is known for, but not the window?"""
    if not e or 'missing_pictured' not in f:
        return False
    return any(only_exported(x, f) for x in [*e.get('cases', {}).values(), e.get('enc')]) or any(k not in f['missing_pictured'] for k in e.get('missing_in', ()))


def line_code(b, pl):
    """the number of the line as the record has it; 'more': its highest bits stand in some bits of another byte"""
    a = pl.get('at', 0)
    c = int.from_bytes(b[a:a + pl['w']], 'little')
    if 'more' in pl:
        m = pl['more']['mask']
        c += (b[pl['more']['at']] & m) // (m & -m) << 8 * pl['w']
    return c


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

def reads(e):
    """the bytes on which a value depends, if it depends on a few codes only: [(at, how many)]; else None"""
    if not e:
        return None
    if e['as'] in ('table', 'choice', 'tick') and 'list' not in e:
        return [(e['at'], e.get('w', 1))]
    if e['as'] == 'shown_by':
        of, where = reads(e['of']), [w for x in e['rules'] + e['not_seen'] + e.get('no_picture', []) for w in x['where']]
        if of and all('at' in w for w in where):
            return of + [(x['at'], x.get('w', 1)) for w in where for x in (w, w.get('only')) if x]
    return None


def decode(layout, data, at_once=True):
    """what OUT.json says. With at_once=False the lines of a list are made when they are asked for, once, one after the other: a long list doesn't have to be held in the memory"""
    F = File(layout, data)

    def get(f, *a):
        try:
            return f(*a)
        except Unknown as e:
            return {'unknown': str(e), **e.more}

    def once(f, x, e):
        """f(x, record), worked out once for each combination of the codes on which it depends: most lines of a long list have the same few"""
        on = reads(e)
        if on is None:
            return lambda r: get(f, x, r)
        met = {}

        def fast(r):
            k = tuple([F.bytes(at, w, r) for at, w in on])
            if k not in met:
                met[k] = get(f, x, r)
            return met[k]
        return fast
    M = layout['mode']
    mode = str(F.code({'at': M['at']}))
    if mode not in M['codes']:
        raise Refused('frequency mode %s isn\'t one of those in the samples' % mode)
    out = {'file': {'bytes': len(data), 'signature': [x['text'] for x in layout['check']['signature']], 'frequency_mode': {'code': int(mode), 'name': M['codes'][mode], 'range': M['ranges'].get(mode)}}, 'fields': {}, 'lists': {}, 'tables': {}, 'unexplained': [{'at': x['at'], 'value': F.bytes(x['at'], x['bytes']).hex()} for x in layout['unknown'] if not x['list']], 'notes': F.notes}
    for f in layout['fields']:
        out['fields'][f['window'] + ': ' + f['field']] = get(F.field, f)

    def shown(v, cells):
        """the box of a line that the file has no record of: a text, or what the export has, up to a zero and without the spaces that fill it up"""
        if not isinstance(v, dict) or 'as_export' not in v:
            return v
        t = cells[v['as_export']]
        return t if isinstance(t, dict) else t.split('\0')[0].rstrip(' ')

    def line(name, l, p, r, columns, fields, subs, cells):
        x = {'line': p, 'in_file': 'always' not in r}
        if 'columns' in l:
            if 'always' in r:
                x['export'] = [get(F.value, c['enc'], r) if v == 'record' else v for c, v in zip(l['columns'], r['always'])]
                x['fields'] = {f: shown(v, x['export']) for f, v in l['always_fields'][str(p)].items()}
            else:
                x['export'] = [f(r) for f in columns]
                gone = {str(k): m[0][0] for k, m in ((k, F.missing(l['columns'][k]['enc'], r)) for k in cells) if m}
                if gone:
                    x['missing_lines'] = gone   # column of the export -> the line that the file names there, which doesn't exist
        if 'always' not in r:
            x['fields'] = {f: v(r) if k is None else x['export'][k] if isinstance(x['export'][k], dict) else v(x['export'][k]) for f, k, v in fields}
            if str(p) in l.get('window_lines', {}):
                own = {'%s: %s' % (f['window'], f['field']): f['enc'] or l['columns'][f['column']]['enc'] for f in l['fields']}
                x['fields'] = {f: F.last_window(l['window_lines'][str(p)], f, own[f], v, r) for f, v in x['fields'].items()}
            if subs:
                x['members'] = F.members(subs[0], r)
        return x

    def all_lines(name, l, places):
        """the lines of a list; a window with a fixed number of lines has also those without a record"""
        E = [c['enc'] for c in l.get('columns', [])]
        columns = [once(F.value, e, e) for e in E]
        fields = []
        for f in l['fields']:
            k = f['column'] if isinstance(f.get('column'), int) else None
            how = F.like_column(f) if k is not None and not only_exported(E[k], f) else None
            fields.append((f['window'] + ': ' + f['field'], k if how else None, how or once(F.field, f, f['enc'])))
        subs = [e for e in E if e and e['as'] == 'refs']
        cells = [k for k, e in enumerate(E) if names_one(e)]
        there = F.lists[name]
        for p in places:
            if p in there:
                yield line(name, l, p, there[p], columns, fields, subs, cells)
            elif str(p) in l.get('always_shown', {}):
                yield line(name, l, p, {'place': p, 'list': name, 'always': l['always_shown'][str(p)]}, columns, fields, subs, cells)
            else:
                yield {'line': p, 'in_file': False, 'fields': dict(l['without_record']['shows'])}
    for name, l in layout['lists'].items():
        places = set(F.lists[name]) | {int(p) for p in l.get('always_shown', {})}
        hidden = sorted(places & set(l.get('not_exported', ())))
        places = sorted((places | set(range(1, l['without_record']['lines'] + 1) if l.get('without_record') else ())) - set(hidden))
        rows = all_lines(name, l, places)
        out['lists'][name] = {'header': l['header'] if 'columns' in l else None, 'lines': list(rows) if at_once or not places else rows}
        if hidden:
            out['lists'][name]['not_exported'] = list(all_lines(name, l, hidden))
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
        out['tables'][name] = {'header': t.get('header'), 'lines': rows}
    return out


def write(out, f):
    """one object, written so that a long list takes little time: each field and each line of a list stands in a line of its own"""
    text = json.JSONEncoder(ensure_ascii=False).encode

    def rows(x, depth):
        pad = '\n' + ' ' * depth
        if isinstance(x, dict) and x and depth < 4:
            for k, (a, v) in enumerate(x.items()):
                f.write('%s%s%s: ' % ('{' if not k else ',', pad, text(a)))
                rows(v, depth + 1)
            f.write('\n' + ' ' * (depth - 1) + '}')
        elif not isinstance(x, (dict, list, str, int, type(None))) or isinstance(x, list) and x and isinstance(x[0], dict):
            for k, v in enumerate(x):
                f.write('%s%s%s' % ('[' if not k else ',', pad, text(v)))
            f.write('\n' + ' ' * (depth - 1) + ']')
        else:
            f.write(text(x))
    rows(out, 1)
    f.write('\n')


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
    gc.disable()   # nothing here refers to itself: looking for that again and again takes a third of the time for a long list
    try:
        out = decode(layout, data, at_once=False)
    except Refused as e:
        print('refused: %s' % e, file=sys.stderr)
        return 1
    with open(argv[3], 'w', encoding='utf-8') as f:
        write(out, f)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
