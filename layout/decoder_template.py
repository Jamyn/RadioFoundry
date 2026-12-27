#!/usr/bin/env python3
"""Reads a .g77 file and writes the CSV files that the CPS exports, and windows.json with the values that only its windows show.

    python3 decoder.py FILE.g77 OUT

Made by make_decoder.py from layout.json (SHA-256 @@SHA@@). Don't edit it.
It stops with exit code 2, and writes nothing, when the file holds something that the samples behind the layout never showed.
"""
import hashlib
import json
import os
import re
import sys
from fractions import Fraction

LAYOUT = json.loads('@@LAYOUT@@')

NUMBER = re.compile(r'-?\d+(\.\d+)?$')
LIKE_A_NUMBER = re.compile(r'[-+(]?[\d.]*\d[\d.]*([eE][-+]?\d+)?[-)]?$')


SEEN = {}


class Refused(Exception):
    pass


class NotInUse(Refused):
    """A reference to a record that is not in use."""


def write_number(v, rule):
    """v as the CPS writes it: digits in front of the point, digits behind it, fixed or as many as needed."""
    scaled = v * 10 ** rule['decimals']
    if scaled.denominator != 1:
        raise Refused('%s has more decimals than the samples' % v)
    n = abs(scaled.numerator)
    s = str(n).rjust(rule['decimals'] + 1, '0')
    head, tail = (s[:-rule['decimals']], s[-rule['decimals']:]) if rule['decimals'] else (s, '')
    if not rule['fixed_decimals']:
        tail = tail.rstrip('0')
    return ('-' if v < 0 else '') + head.rjust(rule['min_digits'], '0') + ('.' + tail if tail else '')


def decode_page(raw, page, extra):
    out, i = '', 0
    while i < len(raw):
        if raw[i] in extra:
            out += extra[raw[i]]
            i += 1
            continue
        for n in (1, 2, 3, 4):
            try:
                out += raw[i:i + n].decode(page)
                i += n
                break
            except UnicodeDecodeError:
                pass
        else:
            out += '?'
            i += 1 if raw[i] < 0x80 else 2
    return out


class Decoder:
    def __init__(self, data):
        self.d = data
        self.warnings = []
        self.lists = {e['file']: e for e in LAYOUT['lists']}
        self.used = {}
        self.names = {}

    # ---- values

    def text(self, p, f, what):
        raw = self.d[p:p + f['size']]
        for i, x in enumerate(raw):
            if x in f['end_marks']:
                raw = raw[:i]
                break
        if 'characters' in f:
            m = {c['code']: c['value'] for c in f['characters']}
            if any(x not in m for x in raw):
                raise Refused('%s: a character with an unknown code' % what)
            return ''.join(m[x] for x in raw)
        if any((x < 32 or x == 127) and x not in f.get('control_characters_seen', []) for x in raw):
            raise Refused('%s: a control character that the samples do not show' % what)
        shown = {c['code']: c['value'] for c in f.get('shown_as', []) if c['code'] < 128}
        if raw.isascii():
            return ''.join(shown.get(x, chr(x)) for x in raw)
        if 'code_page' not in f:
            raise Refused('%s: a character outside ASCII' % what)
        extra = {c['code']: c['value'] for c in f.get('code_page_extra', [])}
        extra.update(shown)
        ways = {decode_page(raw, page, extra) for page in f['code_pages_to_agree']}
        if len(ways) != 1:
            raise Refused('%s: the code pages that fit the samples do not agree on %r' % (what, raw))
        return ways.pop()

    def reference(self, n, file, what):
        if n not in self.used[file]:
            raise NotInUse('%s: points to record %d of %s, which is not in use' % (what, n, file))
        name = self.names[file][n]
        if LIKE_A_NUMBER.match(name):
            self.warnings.append('%s: the name %r is a number; whether the CPS puts a tab in front of it here is not known' % (what, name))
        return name

    def value(self, start, f, what, strict=True):
        """start: where the record begins, 0 for fields with a position of their own."""
        d = self.d
        kind = f['encoding']
        p = start + (f['offset'] if start else f['position'])
        if kind != 'bits' and 'ref' not in f and 'switch' not in f:
            # the same bytes give the same text: worked out once
            key = id(f), strict, d[p:p + f['size']]
            if key not in SEEN:
                SEEN[key] = self.work_out(start, p, f, what, strict)
            return SEEN[key]
        return self.work_out(start, p, f, what, strict)

    def work_out(self, start, p, f, what, strict):
        d = self.d
        kind = f['encoding']

        def bit(x):
            return d[(start + x['offset']) if 'offset' in x else x['position']] >> x['bit'] & 1

        if kind == 'table':
            code = d[p] & f['mask']
            for c in f['codes']:
                if c['code'] == code:
                    return c['value']
            raise Refused('%s: value %d is not in the samples' % (what, code))
        if kind == 'text':
            return self.text(p, f, what)
        if kind == 'bits':
            n = sum(w['weight'] for w in f['weights'] if bit(w))
            if n > f['limit']:
                raise Refused('%s: %d is above the highest value in the samples' % (what, n))
            neg = 'sign' in f and bit(f['sign'])
            if neg and n == 0:
                raise Refused('%s: minus zero' % what)
            return write_number(Fraction(f['unit']) * (-n if neg else n), f['write'])
        if kind in ('uint', 'bcd'):
            raw = d[p:p + f['size']]
            if f['order'] == 'little':
                raw = raw[::-1]
            n = whole = int.from_bytes(raw, 'big')
            for c in f['classes']:
                if 'raw' in c and c['raw'] == whole:
                    return c['shape']
                if 'switch' in c and bit(f['switch']) == c['switch']:
                    return c['shape']
            top = f.get('top_bits_apart', 0)
            high = whole >> (8 * f['size'] - top) if top else 0
            n = whole & ((1 << (8 * f['size'] - top)) - 1)
            if kind == 'bcd':
                h = '%x' % n
                if not h.isdigit():
                    raise Refused('%s: not a packed decimal number' % what)
                n = int(h)
            for c in f['classes']:
                if 'scale' not in c or c.get('top_bits', 0) != high:
                    continue
                if c['shape'] == '@ref':
                    return self.reference(n, f['ref'], what)
                if strict and not c['raw_min'] <= n <= c['raw_max']:
                    raise Refused('%s: %d is outside the range of the samples' % (what, n))
                return c['shape'].replace('#', write_number(n * Fraction(c['scale']) + Fraction(c['offset']), c['write']))
            raise Refused('%s: value 0x%x is not in the samples' % (what, whole))
        raise Refused('%s: no known encoding' % what)

    def members(self, start, f, what):
        p = start + f['offset']
        nums = [int.from_bytes(self.d[p + k * f['step']:p + k * f['step'] + f['size']], f['order']) for k in range(f['count'])]
        filled = [n for n in nums if n != f['empty']]
        if nums[:len(filled)] != filled:
            raise Refused('%s: an empty place before a member' % what)
        return [self.reference(n, f['ref'], what) for n in filled]

    # ---- the file

    def check(self):
        d = self.d
        if len(d) != LAYOUT['file_size']:
            raise Refused('the file has %d bytes, not %d' % (len(d), LAYOUT['file_size']))
        for c in LAYOUT['constant']:
            if hashlib.sha256(d[c['position']:c['position'] + c['size']]).hexdigest() != c['sha256']:
                raise Refused('the %d bytes from %d are the same in all samples, but not in this file' % (c['size'], c['position']))
        for c in LAYOUT['constant_bits']:
            if d[c['position']] & c['mask'] != c['value']:
                raise Refused('bits of byte %d are the same in all samples, but not in this file' % c['position'])

    def places(self, e):
        for b in e['blocks']:
            for k in range(b['count']):
                yield b['first'] + k, b['position'] + k * e['record_size']

    def find_used(self, e):
        m = e['used_mark']
        out = {}
        if m['kind'] == 'byte':
            marks = self.d[m['position']::m['step']]
            return {n: p for n, p in self.places(e) if marks[n - 1] != m['unused_value']}
        for n, p in self.places(e):
            b = next(b for b in m['bits_from'] if b['first'] <= n < b['first'] + b['count'])
            x = b['bit'] + (n - b['first']) * m['bit_step']
            on = (self.d[b['position'] + x // 8] >> (7 - x % 8 if m['high_bit_first'] else x % 8) & 1) == m['used']
            if on:
                out[n] = p
        return out

    def run(self):
        self.check()
        for f, e in self.lists.items():
            self.used[f] = self.find_used(e)
            for n, p in self.used[f].items():
                for x in e['not_explained']:
                    if self.d[p + x['offset']] & x['mask'] not in x['values_in_used_records']:
                        if x['other_values'] == 'accepted':
                            self.warnings.append('%s record %d: unknown byte %d has a new value' % (f, n, x['offset']))
                            continue
                        raise Refused('%s record %d: byte %d has bits that the samples do not show' % (f, n, x['offset']))
            name = next(j for j in e['fields'] if j['encoding'] == 'text' and j['offset'] == 0)
            self.names[f] = {n: self.value(p, name, '%s record %d' % (f, n)) for n, p in self.used[f].items()}
        files = {f: self.csv(e) for f, e in self.lists.items()}
        return files, self.windows()

    def csv(self, e):
        f = e['file']
        lines = [e['header']]
        by_col = {}
        for j in e['fields']:
            for k, c in enumerate(j.get('columns', [])):
                by_col[c] = (j, k)
        for n, p in self.used[f].items():
            got = {}

            def cell(col):
                if col in got:
                    return got[col]
                if col == e['number_column']:
                    return str(n)
                j, k = by_col[col]
                what = '%s record %d, %s' % (f, n, j['name'])
                if 'blank_when' in j and cell(j['blank_when']['column']) == j['blank_when']['value']:
                    v = ''
                elif j['encoding'] == 'array':
                    m = self.members(p, j, what)
                    c = e['used_mark'].get('members')
                    if c and c['factor'] * self.d[e['used_mark']['position'] + (n - 1) * e['used_mark']['step']] + c['offset'] != len(m):
                        raise Refused('%s: the count and the members do not agree' % what)
                    for q, col2 in enumerate(j['columns']):
                        got[col2] = m[q] if q < len(m) else ''
                    return got[col]
                else:
                    v = self.value(p, j, what)
                if v and j.get('tab') == 'numbers' and LIKE_A_NUMBER.match(v):
                    t = LAYOUT['tab_before_numbers']
                    if not (re.match(r'-?\d+$', v) and t['lowest_seen'] <= int(v) <= t['highest_seen']):
                        self.warnings.append('%s: whether the CPS puts a tab in front of %r is not known' % (what, v))
                if v and (j.get('tab') == 'always' or j.get('tab') == 'numbers' and NUMBER.match(v)):
                    v = '\t' + v
                got[col] = v
                return v

            lines.append([cell(c) for c in e['header']] + [''] * e['empty_cells_behind'])
        return ''.join(','.join(r) + '\r\n' for r in lines)

    def windows(self):
        out = {}
        for j in LAYOUT['windows']:
            if j['name'] == 'Mode':
                out.setdefault(j['window'], {})['Mode'] = self.value(0, j, j['window'])
        for j in LAYOUT['windows']:
            w = out.setdefault(j['window'], {})
            if j['name'] == 'Mode' or 'only_in_modes' in j and w.get('Mode') not in j['only_in_modes']:
                continue
            # packed decimals of windows were tried with a few values only: any decimal number is taken
            strict = not (j['encoding'] == 'bcd' and j['grade'] != 'Shown')
            try:
                w[j['name']] = self.value(0, j, '%s, %s' % (j['window'], j['name']), strict)
            except NotInUse as err:
                # seen after a contact was deleted; what the window shows then is not known
                w[j['name']] = None
                self.warnings.append(str(err))
        for f, e in self.lists.items():
            extra = [j for j in e['fields'] if 'window' in j]
            if not extra:
                continue
            for n, p in self.used[f].items():
                name = self.names[f][n]
                if extra[0]['window'].endswith('>'):
                    w = out.setdefault(extra[0]['window'] + name, {})
                else:
                    w = out.setdefault(extra[0]['window'], {}).setdefault(str(n), {'Name': name})
                for j in extra:
                    if 'only_in_modes' in j and w.get('Mode') not in j['only_in_modes']:
                        continue
                    w[j['name']] = self.value(p, j, '%s record %d, %s' % (f, n, j['name']))
        return out


def decode(data):
    """Returns the texts of the CSV files, the windows and the warnings. Raises Refused."""
    x = Decoder(bytes(data))
    files, windows = x.run()
    return files, windows, x.warnings


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], 'rb') as f:
        data = f.read()
    try:
        files, windows, warnings = decode(data)
    except Refused as e:
        print('refused: %s' % e, file=sys.stderr)
        sys.exit(2)
    os.makedirs(sys.argv[2], exist_ok=True)
    for name, text in files.items():
        with open(os.path.join(sys.argv[2], name), 'w', encoding='utf-8', newline='') as f:
            f.write(text)
    with open(os.path.join(sys.argv[2], 'windows.json'), 'w', encoding='utf-8') as f:
        json.dump(windows, f, indent=1, ensure_ascii=False)
        f.write('\n')
    for w in warnings:
        print('warning: %s' % w, file=sys.stderr)


if __name__ == '__main__':
    main()
