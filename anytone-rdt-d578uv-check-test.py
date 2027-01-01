#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Tests anytone-rdt-d578uv-check.py and -expect.py with open samples.

  anytone-rdt-d578uv-check-test.py BUNDLE UNTOUCHED.json READINGS.tsv READINGS-FIRST-SET.tsv WORK OUT.txt [--lanes N]

BUNDLE is the folder with main, second, control, opened-by-second,
opened-by-control, first-set, added-tick, added-long, added-wanted3, added-zonebox, added-rehearsal3,
second-set, third-set, third-set-check, added-asked4, added-asked5, added-late and added-allcall, the layout and
the decoder. UNTOUCHED.json is made by "anytone-rdt-d578uv-expect.py untouched", the two tables of readings have the values that were read by eye. The
first set of held-back samples goes through the procedure for held-back samples,
but its pictures were read by the script and only what it couldn't read by eye.
Samples as the third plan has them, with a list of first pictures and two
readings of every value, are built from open samples. Two sets, and then two
parts of the test, work beside each other, each in processes of its own; all
together need less than 3 GB. --lanes 3 or 4 has more parts beside each other. All
paths may be relative. Nothing is written beside the scripts. WORK gets the tables
and the values that differ; they are not to be published. OUT.txt can be
published: it has no value of a sample.

Exit code: 0 if the check failed where it has to and passed where it has to.
"""
import collections
import concurrent.futures
import contextlib
import copy
import hashlib
import importlib.util
import io
import itertools
import json
import multiprocessing
import os
import random
import re
import resource
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'anytone-rdt-d578uv-check.py')
EXPECT = os.path.join(HERE, 'anytone-rdt-d578uv-expect.py')
SETS = (('main', 'main', 'main', []), ('second', 'second', 'second', []), ('control', 'control', 'control', []),
        ('opened-by-second', 'opened-by-second', 'second', ['--prefix', 'second-']),
        ('opened-by-control', 'opened-by-control', 'control', ['--prefix', 'control-']))
RICH = 'wanted-08-b'                    # every field of every window is set in it, and many lists have lines
FILLED, COLUMN = 'cell-friends-8', 'column-all-1'       # the first has the same file as the baseline "filled"
COPIES = 200


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


C = module(CHECK, 'check')
E = module(EXPECT, 'expect')
OUT = []
FAILED = []


def say(text=''):
    OUT.append(text)
    print(text, flush=True)


def test(what, right, more=''):
    say('  %s  %s%s' % ('ok    ' if right else 'FAILED', what, ': ' + more if more else ''))
    if not right:
        FAILED.append(what)


# ---------------------------------------------------------------- tables

class Table:
    """The samples of a table that are asked for, with their rows, to be altered and written again."""

    def __init__(self, path, names):
        self.head, samples, self.end, where = C.table_lines(path)
        self.samples = {x['sample']: x for x in map(json.loads, samples) if x['sample'] in names}
        self.rows, rows = {}, C.Rows(path, where)
        for x in self.samples.values():
            for k in self.needed(x):
                self.rows[k] = rows[k]

    @staticmethod
    def needed(x):
        return set(x.get('exports', {}).values()) | set(x.get('members', {}).values()) | {v for k, v in x.items() if k.startswith('derived_')}

    def set_rows(self, x, where, key, rows):
        t = json.dumps(rows, ensure_ascii=False, separators=(',', ':'))
        h = hashlib.sha256(t.encode('utf-8', 'surrogatepass')).hexdigest()
        self.rows[h] = rows
        (x[where] if where else x)[key] = h

    def shown(self, x, n, line, field):
        """What the table expects of a field of a window"""
        rows = self.rows[x['exports'][n]]
        i = next(i for i, row in enumerate(rows) if (str(i + 1) if n in ('APRS', 'GPSRoaming') else row[0]) == line)
        return C.Window(x, n, self.rows).line(int(line), i, rows[i])[0][field]

    @staticmethod
    def set_shown(x, n, line, field, value):
        """As if a picture showed this value"""
        x['pictured'].setdefault(n, {}).setdefault(line, {})[field] = value

    def write(self, path, xs, is_open=True, older=True, **end):
        xs = xs if isinstance(xs, list) else [xs]
        need = set().union(*map(self.needed, xs))
        one = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')) + '\n'
        with open(path, 'w', encoding='utf-8', errors='surrogatepass', newline='\n') as f:
            f.write(one(dict(self.head, samples=[x['sample'] for x in xs], open=is_open, older=older, twice=not older)))
            for h in sorted(need):
                f.write('{"kind":"rows","sha256":"%s","rows":%s' % (h, one(self.rows[h])[:-1]) + '}\n')
            for x in xs:
                f.write(one(dict(x, kind='sample')))
            f.write(one(dict({'kind': 'end', 'samples': len(xs), 'once': 0, 'unread': 0, 'differ': 0, 'errors': 0, 'failed': 0}, **end)))


class Listed(list):
    """Takes the lines of the values that differ: [(field, place, what, expected, decoder)]"""

    def write(self, line):
        _, field, place, what, a, b = line.rstrip('\n').split('\t')
        self.append((field, place, what, json.loads(a), json.loads(b)))


def plain_answer(d):
    """What the decoder said, without the lines that lie in files"""
    return {k: {n: dict(t, lines=list(t['lines'])) if isinstance(t, dict) and isinstance(t.get('lines'), C.Lines) else t for n, t in v.items()}
            if k in ('lists', 'tables') else v for k, v in d.items() if k not in ('notes', 'unexplained')}


class Bench:
    """Runs the whole check on one sample with an altered table, an altered file or another decoder."""

    def __init__(self, bundle, work):
        self.layout = os.path.join(bundle, 'anytone-rdt-d578uv-layout.json')
        self.decoder = os.path.join(bundle, 'anytone-rdt-d578uv-decode.py')
        self.work = work
        self.without = os.path.join(work, 'layout-without-vfo.json')
        d = json.load(open(self.layout, encoding='utf-8'))
        d['unknown_when'] = [q for q in d['unknown_when'] if C.normal(q[1]) != C.VFO and not C.VFO_UNLESS.fullmatch(C.normal(q[1]))]
        with open(self.without, 'w', encoding='utf-8') as f:
            json.dump(d, f)
        self.always = os.path.join(work, 'layout-vfo-always.json')
        d['unknown_when'] += [[f, C.VFO] for f in sorted({'Channel: ' + f for f in E.FIELDS['Channel'][1]} | set(C.ONLY_WINDOW['Channel']))]
        with open(self.always, 'w', encoding='utf-8') as f:
            json.dump(d, f)

    def layout_for(self, decoder):
        """The layout as it is; for the tests that need it, one that doesn't name the windows of Channel VFO A and B as unknown, or one that does
        so for every field, always: the decoder that perfect_decoder makes says "unknown" there"""
        name = os.path.basename(decoder)
        return self.without if name.startswith('unnamed-') else self.always if name.startswith(('always-', 'perfect-')) else self.layout

    def run(self, table, x, rdt, decoder=None, strict=False, files=None, lines=None, relative=False, refuse=False, more=(), **end):
        """strict: as for held-back samples. files: {name: content or None} to put beside the sample, or to take away.
        lines: changes the lines of the table. refuse: a table of open samples, and no --open. x: one sample, or several, whose files
        are in "files". end: of the last line of the table."""
        with tempfile.TemporaryDirectory(dir=self.work) as d:
            t, s = os.path.join(d, 'table.jsonl'), os.path.join(d, 'samples')
            os.mkdir(s)
            table.write(t, x, not strict, older=not strict, **end)
            if lines:
                with open(t, encoding='utf-8', errors='surrogatepass') as f:
                    l = lines(f.read().split('\n')[:-1])
                with open(t, 'w', encoding='utf-8', errors='surrogatepass') as f:
                    f.write('\n'.join(l) + '\n')
            if rdt is not None:
                with open(os.path.join(s, x['sample'] + '.rdt'), 'wb') as f:
                    f.write(rdt)
            for f, b in (files or {}).items():
                if b is None:
                    os.remove(os.path.join(s, f))
                else:
                    with open(os.path.join(s, f), 'wb') as g:
                        g.write(b)
            rep, dif = os.path.join(d, 'report'), os.path.join(d, 'differences')
            a = [CHECK, t, s, self.layout_for(decoder or self.decoder), decoder or self.decoder, rep, dif]
            if relative:
                a = [os.path.relpath(p, self.work) for p in a]
            p = subprocess.run([sys.executable, '-I', '-B'] + a + ['--jobs', '1', *more] + ['--older'] * (not strict) + ([] if strict or refuse else ['--open']),
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=self.work)
            wrong = None
            if os.path.exists(dif):
                rows = [l.split('\t') for l in open(dif, encoding='utf-8').read().split('\n')[1:] if l]
                wrong = [(r[1], r[2], r[3]) for r in rows]
            text = open(rep, encoding='utf-8').read() if os.path.exists(rep) else ''
            return p.returncode, wrong, text


def agreed(table, name, decoded, wrong):
    """The table of a sample in which the values that are known to differ are those of the decoder: a table with which
    the check passes, so that one altered value is all that is wrong. And how many values were set."""
    x = copy.deepcopy(table.samples[name])
    for field, place, what, want, have in wrong:
        v = C.plain(have)
        if field in x['fields']:
            x['fields'][field] = v
        elif field == 'Frequency Mode: range':
            x['range'] = None
        else:
            k, done = place[5:], False
            for n, L in x['lines'].items():
                if isinstance(L, dict) and field in L.get(k, {}):
                    L[k][field] = v
                    done = True
            for n in E.FIELDS:
                if not done and 'derived_' + n in x and field.startswith(E.FIELDS[n][0] + ': '):
                    table.shown(x, n, k, field)
                    table.set_shown(x, n, k, field, v)
                    done = True
            if not done:
                raise SystemExit('no place for %s, %s' % (field, place))
    return x, len(wrong)


# ---------------------------------------------------------------- which part of the file a byte is in

def places(dec, layout, data):
    """[(from, to, name of the part, list, record)] for every part of the file, by the walk of the decoder"""
    got = []

    class Walk(dec.Reader):
        def parts(self, nodes, p, out, last=None):
            for nd in nodes:
                q = super().parts([nd], p, out, last)
                if nd['t'] == 'list':
                    last = out[nd['id']]
                if nd['t'] in ('bytes', 'text', 'sub', 'packed'):
                    got.append((p, q, nd['id'], out))
                elif nd['t'] == 'block':
                    got.append((q - nd['tail'], q, nd['id'] + ' tail', out))
                p = q
            return p
    Walk(layout, data, {}).parts(layout['structure'], 0, {})
    return got


def named(layout, parts, data, at, new):
    """Does the layout name this byte, or these bits of it, as something whose meaning is unknown, or that carries no value here?"""
    whole = {}
    for a, b, node, out in parts:
        whole.setdefault(node, out)
    bits = data[at] ^ new
    for a, b, node, out in parts:
        if not a <= at < b:
            continue
        k = at - a
        if node.endswith(' tail'):
            return 'end of a list'
        for x in layout['constant'] + layout['unknown']:
            if x['at'][0] == node and x['at'][1] <= k < x['at'][1] + x['bytes']:
                mask = x.get('bits', 255)
                if not bits & ~(mask if isinstance(mask, int) else 255):
                    return 'meaning unknown'
        for x in layout['no_value']:
            if x['at'][0] == node and x['at'][1] <= k < x['at'][1] + x['bytes']:
                if 'used_only_if' in x:
                    def holds(c):
                        r = out if c['at'][0] in out else whole[c['at'][0]]
                        return (r[c['at'][0]][c['at'][1]] & c['mask']) in c['codes']
                    if not any(all(holds(c) for c in way) for way in x['used_only_if']):
                        return 'no value here'
                else:
                    return 'no value here'
        for x in layout['check'].get('unused_texts', []):
            if x['node'] == node:
                return 'meaning unknown'
        for x in layout['check'].get('between_members', []):
            if x['node'] == node and k % x['step'] == x['byte']:
                return 'meaning unknown'
        for n, l in layout['lists'].items():
            if l.get('behind', {}).get('zeros_behind_text') and node in out and any(node == y['id'] for y in items(layout, l['behind']['node'])) \
                    and 0 in data[a:at]:
                return 'behind the end of a text'
        return None
    return None


def items(layout, node):
    return next(n for n in layout['structure'] if n['id'] == node).get('item', [])


# ---------------------------------------------------------------- the tests

def altered_values(table, x):
    """(kind, what is altered, altered sample, field that has to be wrong)"""
    out = []

    def one(kind, what, field, change):
        y = copy.deepcopy(x)
        change(y)
        out.append((kind, what, y, field))

    def cell(n, k, c, new, field, kind, what):
        rows = copy.deepcopy(table.rows[x['exports'][n]])
        rows[k][c] = new(rows[k][c])
        one(kind, what, field, lambda y: table.set_rows(y, 'exports', n, rows))

    def shown(n, line, f, new, kind, what):
        one(kind, what, f, lambda y: table.set_shown(y, n, line, f, new(table.shown(x, n, line, f))))

    def lines(n, new, field, kind, what):
        rows = new(copy.deepcopy(table.rows[x['exports'][n]]))
        one(kind, what, field, lambda y: table.set_rows(y, 'exports', n, rows))

    choices = json.load(open(C.choices_file(), encoding='utf-8'))['choices']
    f = next(f for f in sorted(x['fields']) if isinstance(x['fields'][f], str) and x['fields'][f] in choices.get(f, ()) and len(choices[f]) > 2)
    other = lambda f, v: next(c for c in choices[f] if c != v)
    one('choice', 'field ' + f, f, lambda y: y['fields'].update({f: other(f, y['fields'][f])}))
    ch = table.rows[x['exports']['Channel']]
    first = ch[0][0]
    cell('Channel', 0, 5, lambda v: 'Low' if v != 'Low' else 'High', 'Channel, column 5', 'choice', 'cell of the export: Channel, column 5')
    shown('Channel', first, 'Channel: Transmit Power', lambda v: 'Low' if v != 'Low' else 'High', 'choice', 'field of a list: Channel: Transmit Power')
    cell('Channel', 0, 2, lambda v: v[:-1] + str((int(v[-1]) + 1) % 10), 'Channel, column 2', 'number', 'last digit of a frequency: Channel, column 2')
    cell('ContactTalkGroups', 0, 1, lambda v: str(int(v) + 1), 'ContactTalkGroups, column 1', 'number', 'ContactTalkGroups, column 1')
    f2 = 'VFO Scan: VFO Scan Start Freq(UHF)'
    one('number', 'field ' + f2, f2, lambda y: y['fields'].update({f2: y['fields'][f2][:-1] + '1'}))
    cell('Channel', 0, 1, lambda v: v.swapcase(), 'Channel, column 1', 'text', 'small and capital letters: Channel, column 1')
    cell('Channel', 0, 1, lambda v: v + ' ', 'Channel, column 1', 'text', 'a space at the end: Channel, column 1')
    f3 = 'GPS/Ranging: GPS Template Text'
    one('text', 'last letter of field ' + f3, f3, lambda y: y['fields'].update({f3: y['fields'][f3][:-1] + ('a' if y['fields'][f3][-1:] != 'a' else 'b')}))
    k = next(iter(x['lines']['AES Encryption Code']))
    f4 = 'AES Encryption Code: Encryption Key'
    one('text', 'a key as typed: ' + f4, f4, lambda y: y['lines']['AES Encryption Code'][k].update({f4: '0' + y['lines']['AES Encryption Code'][k][f4][1:] if y['lines']['AES Encryption Code'][k][f4][0] != '0' else '1' + y['lines']['AES Encryption Code'][k][f4][1:]}))
    t = next(f for f in sorted(x['fields']) if isinstance(x['fields'][f], bool))
    one('tick', 'field ' + t, t, lambda y: y['fields'].update({t: not y['fields'][t]}))
    shown('Channel', first, 'Channel: Work Alone', lambda v: not v, 'tick', 'field of a list: Channel: Work Alone')
    r = next(f for f in sorted(x['fields']) if isinstance(x['fields'][f], dict) and x['fields'][f].get('lines') and f in x['fields'])
    two = copy.deepcopy(table.shown(x, 'Channel', first, 'Channel: 2Tone ID'))
    two['lines'] = [two['lines'][0] + 1]
    one('reference', 'the line that Channel: 2Tone ID names', 'Channel: 2Tone ID', lambda y: table.set_shown(y, 'Channel', first, 'Channel: 2Tone ID', two))
    one('reference', 'the line that field %s names' % r, r, lambda y: y['fields'][r].update(lines=[y['fields'][r]['lines'][0] + 1]))
    m = copy.deepcopy(table.rows[x['members']['Zone']])
    z = next(q for q in m if m[q].get('lines') and len(m[q]['lines']) > 1 and all(m[q]['lines'][:2]) and m[q]['lines'][0] != m[q]['lines'][1])
    m1 = copy.deepcopy(m)
    m1[z]['lines'][0] = [9999]
    one('reference', 'the line of a member of a zone', 'Zone: members', lambda y: table.set_rows(y, 'members', 'Zone', m1))
    m2 = copy.deepcopy(m)
    m2[z]['lines'][:2] = m2[z]['lines'][1::-1]
    one('position', 'two members of a zone exchanged', 'Zone: members', lambda y: table.set_rows(y, 'members', 'Zone', m2))
    m3 = copy.deepcopy(m)
    m3[z]['number'] += 1
    m3[z]['lines'].append(m3[z]['lines'][-1])
    one('number of members', 'one member more in a zone', 'Zone: number of members', lambda y: table.set_rows(y, 'members', 'Zone', m3))

    def move(rows):
        """a record on another line"""
        rows[-1][0] = str(int(rows[-1][0]) + 1)
        return rows
    lines('RadioIDList', move, 'RadioIDList: place', 'position', 'the last record of RadioIDList one line further down')

    def swap(rows):
        rows[0][1:], rows[1][1:] = rows[1][1:], rows[0][1:]
        return rows
    lines('RadioIDList', swap, 'RadioIDList, column 1', 'position', 'two records of RadioIDList exchanged')
    lines('RadioIDList', lambda rows: rows[:-1], 'RadioIDList: number of records', 'number of records', 'RadioIDList with one record less')
    lines('RadioIDList', lambda rows: rows + [[str(int(rows[-1][0]) + 1)] + rows[-1][1:]], 'RadioIDList: number of records', 'number of records', 'RadioIDList with one record more')
    one('number of records', '2Tone decode with one record less', '2Tone decode: number of records', lambda y: y['lines']['2Tone decode'].pop(max(y['lines']['2Tone decode'], key=int)))
    one('number of records', 'Friend List with one friend less', 'Friend List: number of records', lambda y: y['friends'].pop())
    one('number', 'number of the frequency mode', 'Frequency Mode: number', lambda y: y.update(code=y['code'] + 1))
    one('number', 'size of the file', 'file: size', lambda y: y.update(bytes=y['bytes'] + 1))
    return out


FAKE = '''import json, subprocess, sys, os, time
layout, src, out = sys.argv[1:4]
p = subprocess.run([sys.executable, '-I', %(decoder)r, layout, src, out])
d = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else None
L = d['lists']; T = d['tables']; F = d['fields']; line = L['Channel']['lines']; code = p.returncode; raw = None
%(change)s
if d is not None:
    json.dump(d, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
if raw is not None:
    open(out, 'w').write(raw)
sys.exit(code)
'''

FAKES = (                               # (what the decoder does, its change, field that has to be named as wrong)
    ('leaves a list out', "del L['Zone']", 'list Zone'),
    ('leaves a table out', "del T['HotKey_QuickCall']", 'list HotKey_QuickCall'),
    ('gives a list without lines', "L['Zone']['lines'] = []", 'Zone: number of records'),
    ('leaves a field out', "del F['BT: BT On/Off']", 'BT: BT On/Off'),
    ('leaves a field of a line out', "del line[0]['fields']['Channel: Work Alone']", 'Channel: Work Alone'),
    ('leaves a column out', "line[0]['export'].pop()", 'Channel: columns'),
    ('leaves the members out', "del L['Zone']['lines'][0]['members']", 'Zone: members'),
    ('gives a field that is not expected', "F['BT: Another'] = 'Off'", 'BT: Another'),
    ('gives a list that is not expected', "L['Another'] = {'header': None, 'lines': []}", 'list Another'),
    ('gives a record too many', "line.append(dict(line[-1], line=line[-1]['line'] + 1))", 'Channel: number of records'),
    ('gives a record twice', "line.insert(1, line[0])", 'Channel: number of records'),
    ('leaves the last record out', "line.pop()", 'Channel: number of records'),
    ('exchanges two records', "a, b = line[0], line[1]; a['line'], b['line'] = b['line'], a['line']; line[0], line[1] = b, a", 'Channel, column 1'),
    ('gives the lines in another order', "line[0], line[1] = line[1], line[0]", 'Channel: place'),
    ('gives a member too many', "L['Zone']['lines'][0]['members'].append(1)", 'Zone: number of members'),
    ('gives the members in another order', "m = max(L['Zone']['lines'], key=lambda l: len(set(l['members'])))['members']; m.reverse()", 'Zone: members'),
    ('gives a friend that is not expected', "f = L['Friend List']['lines']; f.append(dict(f[-1], line=f[-1]['line'] + 1))", 'Friend List: number of records'),
    ('says "unknown" for a field that the layout does not name', "F['BT: BT On/Off'] = {'unknown': 'x'}", 'BT: BT On/Off'),
    ('says "unknown" for a cell that the layout does not name', "line[0]['export'][1] = {'unknown': 'x'}", 'Channel, column 1'),
    ('says "unknown" for a named condition that nothing shows', "F['AM/FM: FM Work Channel'] = {'unknown': 'x'}", 'AM/FM: FM Work Channel'),
    ('says "unknown" for a hot key whose channel is there', "k = [i for i, x in enumerate(L['HotKey_HotKey']['lines']) if x['line'] in {c['line'] for c in line}][0]; L['HotKey_HotKey']['lines'][k]['export'][6] = {'unknown': 'x'}", 'HotKey_HotKey, column 6'),
    ('says "unknown" for Talk Around on a digital channel', "k = [l for l in line if l['export'][4] == 'D-Digital'][0]; k['fields']['Channel: Talk Around(Simplex)'] = {'unknown': 'x'}", 'Channel: Talk Around(Simplex)'),
    ('says "unknown" for Squelch Mode where the cell is Carrier', "k = [l for l in line if l['export'][14] == 'Carrier'][0]; k['fields']['Channel: Squelch Mode'] = {'unknown': 'x'}", 'Channel: Squelch Mode'),
    ('says "unknown" for the Call Alert of a person', "k = [l for l in L['ContactTalkGroups']['lines'] if l['export'][3] == 'Private Call'][0]; k['fields']['Contact/Talk Groups: Call Alert'] = {'unknown': 'x'}", 'Contact/Talk Groups: Call Alert'),
    ('says "unknown" for a 2Tone ID whose line is there', "line[0]['fields']['Channel: 2Tone ID'] = {'unknown': 'x'}", 'Channel: 2Tone ID'),
    ('gives the number of R5toneBot as the export counts it', "k = [l for l in line if l['fields']['Channel: R5toneBot'] != 'customize'][0]; k['fields']['Channel: R5toneBot'] = k['export'][47]", 'Channel: R5toneBot'),
    ('gives the number of a zone instead of its name', "k = [l for l in T['GPSRoaming']['lines'] if l['fields']['GPS Roaming: Zone']]; k = k[0]; k['fields']['GPS Roaming: Zone'] = k['export'][1]", 'GPS Roaming: Zone'),
    ('gives the content of a hot key as the export has it', "L['HotKey_HotKey']['lines'][0]['fields']['Hot Key: Content'] = '0'", 'Hot Key: Content'),
    ('gives "true" as a text', "k = next(f for f in sorted(F) if isinstance(F[f], bool)); F[k] = str(F[k]).lower()", None),
    ('gives a number instead of a text', "line[0]['export'][11] = 7", 'Channel, column 11'),
    ('gives null', "F['BT: BT On/Off'] = None", 'BT: BT On/Off'),
    ('gives the right text and a wrong place in the drop-down', "F['BT: BT On/Off']['choice'] += 1", 'BT: BT On/Off'),
    ('gives the right name and a wrong line', "F['Work Mode: MEM Zone(A)']['line'] += 1", 'Work Mode: MEM Zone(A)'),
    ('gives another size of the file', "d['file']['bytes'] += 1", 'file: size'),
    ('writes its output and ends with code 1', "code = 1", 'file'),
    ('writes its output and ends with code 3', "code = 3", 'file'),
    ('ends with code 0 and writes nothing', "d = None; os.remove(out)", 'file'),
    ('writes no JSON', "d = None; raw = '{'", 'file'),
    ('writes an empty file', "d = None; raw = ''", 'file'),
    ('writes a list instead of an object', "d = None; raw = '[]'", 'file'),
    ('writes an object without content', "d = None; raw = '{}'", 'file'),
    ('writes a key twice', "raw = json.dumps(d)[:-1] + ', \"fields\": {}}'; d = None", 'file'),
    ('gives lists in another form', "L['Zone'] = 7", 'list Zone'),
)


def random_copies(bench, dec, layout, table, name, data, normal, jobs):
    """COPIES copies with one byte changed; for each: what the decoder says and what the check says"""
    rnd = random.Random('one byte, ' + name)
    todo = []
    for _ in range(COPIES):
        at = rnd.randrange(len(data))
        todo.append((at, rnd.choice([v for v in range(256) if v != data[at]])))
    x = copy.deepcopy(table.samples[name])
    C.SHARED.update(rows=table.rows, choices=json.load(open(C.choices_file(), encoding='utf-8'))['choices'], when=conditions(layout))
    x.pop('sha256', None)
    before, wrong0, _ = normal
    seen0 = {json.dumps(w, sort_keys=True) for w in wrong0}
    C.SHARED['rows'] = table.rows
    parts = places(dec, layout, data)

    def one(job):
        at, new = job
        path = os.path.join(bench.work, 'copy-%s-%d-%d.rdt' % (name, at, new))
        with open(path, 'wb') as f:
            f.write(data[:at] + bytes([new]) + data[at + 1:])
        r = C.Result(name, Listed())
        try:
            d = C.decode(bench.decoder, bench.layout, path, bench.work)
        except C.Broken:
            return at, new, 'error', ''
        finally:
            os.remove(path)
        C.compare(x, d, r)
        w = {json.dumps(v, sort_keys=True) for v in r.file}
        if w != seen0:
            return at, new, 'value', ''
        why = named(layout, parts, data, at, new)
        if json.dumps(plain_answer(d), sort_keys=True) != before:
            return at, new, 'not compared', why
        return at, new, 'named' if why else 'BLIND', why or ''
    return list(jobs.map(one, todo)), parts


def conditions(layout):
    when = collections.defaultdict(list)
    for f, c in layout['unknown_when']:
        when[f].append(c)
    return dict(when)


def one_set(job):
    """Table and check of all samples of one build"""
    bundle, folder, build, target, more, untouched, readings, bench = job
    if folder == REHEARSAL:
        return rehearsal_set(bundle, build, target, untouched, bench)
    base = os.path.join(bundle, folder)
    if folder.startswith('third-set'):
        return third_set(bundle, folder, build, target, more, untouched, bench)
    way = [] if isinstance(more, int) else ['--open']
    extra = ['--count', str(more), '--reading', readings, '--reading', readings] if isinstance(more, int) else (
        (['--reading', readings] if readings else []) + (['--records', os.path.join(bundle, 'main')] + more if more else []))
    make = lambda *extra: subprocess.run([sys.executable, '-I', '-B', EXPECT, 'table', base, target, '--untouched', untouched, '--older', '--build', build, '--jobs', '2', *way, *extra],
                                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    first = None
    if isinstance(more, int):                   # first without readings, to see what people are asked for
        a = make('--count', str(more))
        first = a.returncode, sorted(tuple(l.split('\t')[1:3]) for l in open(os.path.join(target, 'unread.tsv'), encoding='utf-8').read().split('\n')[1:] if l)
    a = make(*extra)
    if a.returncode != (1 if 'unread.tsv' in LISTED.get(os.path.basename(target), {}) else 0):        # asked4: one place that nobody can read, and it has to stay in the list
        return folder, None, a.stdout[-1000:] + a.stderr[-1000:], None
    if folder in [f for _, f, _, _ in (*ASKED5, *LATE_SETS, *ALLCALL)] and first_candidate(bench):
        for f in ('report.txt', 'differences.tsv'):
            if os.path.exists(os.path.join(target, f)):
                os.remove(os.path.join(target, f))
        return folder, TABLE_ONLY, '', first
    b = check_set(bench, target, os.path.join(base, 'samples'), bench.decoder, way)
    return folder, b.returncode, b.stderr[-2000:], first


def first_candidate(bench):
    return {C.sha(bench.layout)[:8], C.sha(bench.decoder)[:8]} == FIRST_CANDIDATE


def third_set(bundle, folder, build, target, count, untouched, bench):
    """The third set as at its check: the strict rules, two readings of every value, and the third look at those that differed"""
    known = os.path.join(bundle, 'third-set-check', build)
    a = subprocess.run([sys.executable, '-I', '-B', EXPECT, 'table', os.path.join(bundle, folder), target, '--untouched', untouched, '--build', build, '--jobs', '2', '--count', str(count),
                        '--reading', os.path.join(known, 'second-reading.tsv'), '--third', os.path.join(known, 'third-look.tsv')], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if not os.path.exists(os.path.join(target, 'expected.jsonl')):
        return folder, None, a.stdout[-1000:] + a.stderr[-1000:], None
    b = check_set(bench, target, os.path.join(bundle, folder, 'samples'), bench.decoder, ['--strict', '--unfinished'])
    return folder, b.returncode, b.stderr[-2000:], None


def check_set(bench, target, samples, decoder, way, name=''):
    return subprocess.run([sys.executable, '-I', '-B', CHECK, os.path.join(target, 'expected.jsonl'), samples, bench.layout_for(decoder), decoder,
                           os.path.join(target, name + 'report.txt'), os.path.join(target, name + 'differences.tsv')] + ['--jobs', '2', '--boxes'] + (way[1:] if way[:1] == ['--strict'] else ['--older'] + way),
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def open_samples(bundle, untouched, readings, readings_first, work, bench):
    """All sets, two beside each other; for each of them the scripts use two processes"""
    shows = collections.Counter()
    sets = [(n, f, b, m, readings) for n, f, b, m in SETS] + [(n, f, b, m, None) for n, f, b, m in (*ADDED, ('added-rehearsal3-main', REHEARSAL, 'main', 0))]
    sets += [(n, f, os.path.basename(f), k, readings_first) for n, f, k in FIRST] + [(n, f, b, m, None) for n, f, b, m in SECOND_SET]
    sets += [(n, f, b, m, None) for n, f, b, m in THIRD_SET] + [(n, f, b, m, readings) for n, f, b, m in (*ASKED4, *ASKED5, *LATE_SETS, *ALLCALL)]
    pool = concurrent.futures.ThreadPoolExecutor(2)              # two sets beside each other, in this order: main, which takes longest, first
    for n, f, b, m, eye in sets:
        WAITING[os.path.join(work, n)] = pool.submit(one_set, (bundle, f, b, os.path.join(work, n), m, untouched, eye, bench))
    a = whole_sets(bundle, untouched, readings, work, bench, SETS, '== All open samples of every build ==', DIFFER, shows)
    b = whole_sets(bundle, untouched, None, work, bench, ADDED, '== The open samples that were added later: tick, long, wanted3 and zonebox ==', DIFFER, shows)
    a = a + whole_sets(bundle, untouched, None, work, bench, [('added-rehearsal3-main', REHEARSAL, 'main', 0)], '== The rehearsal of the third set, as the third set: every value with a second reading ==',
                       'The second reading is made here from what the script reads, so it tests the way and not the reading. ' + DIFFER, shows)
    c = whole_sets(bundle, untouched, readings_first, work, bench, [(n, f, os.path.basename(f), k) for n, f, k in FIRST], '== The first set of held-back samples, by the procedure for held-back samples ==',
                   'Every build by itself, without --open, with --count, the baselines not counted, every value read by eye given as both readings. ' + DIFFER, shows)
    e = second_set(bundle, untouched, work, bench) + later_sets(bundle, untouched, readings, work, bench)
    say()
    say('== The rules for windows that were not opened again ==')
    cases = json.load(open(E.RULES_FILE, encoding='utf-8'))
    used = {(f, c): n for f, L in cases['cases'].items() for c, (n, against, _) in L.items() if n > 1 and not against}
    apart = sorted(k for k in used if used[k] != shows[k])
    say('    %d cases of rules in %d fields' % (len(used), len({f for f, _ in used})))
    test('every case that is used is shown by two pictures of these samples at least, and by as many as the file of the rules says', not apart,
         '; '.join('%s, %s: %d, not %d' % (k + (shows[k], used[k])) for k in apart[:5]))
    test('%d pictures say something else than a rule: just the two that were taken after two presses of Tab' % shows['differ'],
         sorted(l[0] for l in cases['late']) == ['random-13-30', 'wanted-08-alias-37'] and shows['differ'] == 2)
    return a + b + c + e


def second_set(bundle, untouched, work, bench):
    """The set of the second check. Its pictures aren't counted for the rules, which were made without them."""
    return whole_sets(bundle, untouched, None, work, bench, SECOND_SET, '== The second set of held-back samples, open since its check ==',
                      'No picture is set aside, as the third plan says. ' + DIFFER + ' Pictures that show something else than a rule are listed as a failed test: the departures name only two, in other sets.',
                      collections.Counter())


def later_sets(bundle, untouched, readings, work, bench):
    """The third set, "asked4", "asked5", "late" and "allcall". None of them counts for the rules, which were made without them, but for those of lines 4001 and 4002"""
    got = whole_sets(bundle, untouched, None, work, bench, THIRD_SET, '== The third set of held-back samples, open since its check, by the strict rules of the third plan ==',
                     'With the two readings and the third look of its check. No case of a rule is taken from it, but for the lines 4001 and 4002 of Channel, see there. ' + DIFFER, collections.Counter())
    for name, _, build, _ in THIRD_SET:
        same_as_checked(os.path.join(bundle, 'third-set-check', build, 'expected.jsonl'), os.path.join(work, name, 'expected.jsonl'), build)
    why = ('They were asked for to see what windows show in cases for which no plan has a rule. Where a picture shows something else than a rule, the picture counts; '
           'these cases are listed below and were not made rules. ')
    got += whole_sets(bundle, untouched, readings, work, bench, ASKED4, '== The open samples "asked4" ==', why + DIFFER, collections.Counter())
    got += whole_sets(bundle, untouched, readings, work, bench, ASKED5, '== The open samples "asked5" ==', why + 'Their steps and the radius of GPS Roaming have a part of their own below. ' + DIFFER,
                      collections.Counter())
    return got + whole_sets(bundle, untouched, readings, work, bench, (*LATE_SETS, *ALLCALL), '== The open samples "late" and "allcall": an All Call that shows as a group call ==',
                            why + 'The All Calls of all sets have a part of their own below. ' + DIFFER, collections.Counter())


def same_as_checked(old, new, build):
    """The table of the third set against the one of its check: what the corrected scripts make of it otherwise, and nothing else"""
    def load(path):
        out, where = {}, C.table_lines(path)
        rows = C.Rows(path, where[3])
        for l in where[1]:
            x = json.loads(l)
            out[x['sample']] = {k: v for k, v in x.items() if k not in ('proposed', 'gone_lines', 'gone_boxes', 'metres', 'inch_by_record')}
            out[x['sample']]['by_rule'] = sorted(q for q in x['by_rule'] if q[1] != E.VFO_RULE)
            rows.now = set()
            d = rows[x['derived_Channel']]
            # what the table says about lines 4001 and 4002 by itself: nothing in the older one, and now a value or nothing for each field
            vfo = [v for k in ('4001', '4002') for v in d['other'].get(k, {}).values()]
            out[x['sample']]['derived_Channel'] = hashlib.sha256(json.dumps({**d, 'other': {k: v for k, v in d['other'].items() if k not in ('4001', '4002')}}, sort_keys=True).encode()).hexdigest()
            n['values of lines 4001 and 4002 that have a source by the rule for other channels'] += sum(c == E.VFO_RULE for _, c in vfo)
            strange.extend(x['sample'] for v, c in vfo if c not in (E.VFO_RULE, E.VFO_CASE) and v[:1] != ['!'])
            z = rows[x['derived_Zone']]                # an empty cell of A Channel: a window that was not opened has no source now, since the two differ
            none = {k for k, v in z['other'].items() if v.get('Zone: A Channel', [None, None])[1] == E.NONE_CASE}
            if none or x['sample'] in empty:
                empty.add(x['sample'])
                n['boxes A Channel without a source, whose cell is empty'] += len(none)
                out[x['sample']]['by_rule'] = [q for q in out[x['sample']]['by_rule'] if q[0] != 'Zone: A Channel']
                z = {**z, 'other': {k: w for k, v in z['other'].items() for w in [{f: q for f, q in v.items() if f != 'Zone: A Channel' or q[1] != E.NONE_CASE}] if w}}
                out[x['sample']]['derived_Zone'] = hashlib.sha256(json.dumps(z, sort_keys=True).encode()).hexdigest()
            # cells that the window doesn't show, by pictures of "asked4" and "asked5": no source now if the window was not opened
            for l in ('ContactTalkGroups', 'DigitalContactList', 'HotKey_HotKey', 'Zone'):
                d = z if l == 'Zone' else rows[x['derived_' + l]]
                lines = {k: {f for f, q in v.items() if q[1] in (E.OTHER_NUMBER, E.OTHER_TYPE, E.NO_MEMBER, E.AS_GROUP, E.NUMBER_ELSEWHERE)} for k, v in d['other'].items()}
                lines = {k: v for k, v in lines.items() if v}
                if lines:
                    other[x['sample'], l] = lines
                    for k, v in lines.items():
                        n['of them with a picture'] += sum(f in x['pictured'].get(l, {}).get(k, {}) for f in v)
                        for f in v:
                            n['%s without a source, whose window shows something else than the cell' % f] += 1
                changed = other.get((x['sample'], l), {})     # always by the sorted text: the order in which the script writes the fields of a line says nothing
                fields = set().union(*changed.values())
                d = {**d, 'other': {k: w for k, v in d['other'].items() for w in [{f: q for f, q in v.items() if f not in changed.get(k, ())}] if w}}
                out[x['sample']]['derived_' + l] = hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()
                out[x['sample']]['by_rule'] = [q for q in out[x['sample']]['by_rule'] if q[0] not in fields]
            rows.kept.clear()
        return out
    n, strange, empty, other = collections.Counter(), [], set(), {}
    b = load(new)                                      # first, since it says which samples have such a cell
    known, n = collections.Counter(n), collections.Counter()
    a, more = load(old), []

    def walk(at, x, y):
        if x == y:
            return
        if isinstance(x, dict) and isinstance(y, dict):
            for k in sorted(set(x) | set(y)):
                walk(at + (k,), x.get(k), y.get(k))
        elif at[1:] == ('states', 'Auto repeater: Roaming Zone') and (x, y) == ('missing', 'missing, in front'):
            known['the state of Roaming Zone names the place of the missing zone'] += 1
        else:
            more.append('%s: %s' % (at[0], ', '.join(map(str, at[1:]))))
    walk((), a, b)
    test('third set, %s: the table of its check, but for what was corrected since' % build, not more and a.keys() == b.keys() and not strange and not +n,
         '; '.join(['%s: %d' % k for k in sorted(known.items())] + more[:5]))


THIRD_SET = tuple(('third-set-' + b, os.path.join('third-set', b), b, n) for b, n in (('main', 44), ('second', 17), ('control', 17)))
ASKED4 = (('asked4-main', os.path.join('added-asked4', 'main'), 'main', []),)
ASKED5 = (('asked5-main', os.path.join('added-asked5', 'main'), 'main', []),)
LATE_SETS = tuple(('late-' + b, os.path.join('added-late', b), b, []) for b in ('main', 'second', 'control'))           # edited-02 of the first set, made again
ALLCALL = (('allcall-main', os.path.join('added-allcall', 'main'), 'main', []),)
# these samples were made after the first candidate of the format, which isn't to be compared with them: with it only their table is made
FIRST_CANDIDATE = {'a9fdb57f', '834a74ae'}            # how the SHA-256 of its layout and of its decoder begin
TABLE_ONLY = 'the first candidate: not compared'
# pictures of these sets that show something else than the rule of the older plans: field -> {sample: how many}. Neither plan has a rule for them. Where the
# window can be told from the cells to differ (an All Call that shows as a group call, TG/DMR ID of an All Call, Digi Call Type, Radio ID, B Channel that is no member) the cell isn't expected any more, and nothing is listed.
THIRD_CASES = {'APRS: APRS Map Icon': {'third-random-05': 1, 'third-random-17': 1}}
CASES = {**{n: THIRD_CASES for n, *_ in THIRD_SET}, 'asked4-main': {f: {'asked4-' + k: n for k, n in d.items()} for f, d in {
    'AM Air: Frequency[MHz]': {'a14-i': 3, 'a14-k': 3}, 'APRS: APRS Symbol Table': {'a15-a': 1, 'a15-b': 1}, 'APRS: APRS Map Icon': {'a15-a': 1, 'a15-b': 1, 'a15-e-2': 1}}.items()}}
# what else their lists have: in the third set the places where the script and the two readings differed, which the third look decided; in "asked4" ten
# buttons beside Contact whose name has "_", a letter that the script doesn't know, and one box with a tab, which nobody can tell from spaces
LISTED = {'third-set-main': {'script-and-reading-differ.tsv': 57}, 'third-set-second': {'script-and-reading-differ.tsv': 19}, 'third-set-control': {'script-and-reading-differ.tsv': 19},
          'asked4-main': {'troubles.tsv': 10, 'unread.tsv': 1}}
DIFFER = 'Where the check does not pass here, the decoder and the CPS differ. That is listed, and neither counted as a failure of this test nor taken into the check.'
ADDED = tuple(('added-%s-%s' % (k, b), os.path.join('added-' + k, b), b, []) for k, b in (
    ('tick', 'main'), ('tick', 'second'), ('tick', 'control'), ('long', 'main'), ('long', 'second'), ('long', 'control'), ('wanted3', 'main'), ('zonebox', 'main')))
LATE = {'first-set-main': ['random-13-30'], 'main': ['wanted-08-alias-37']}


def reasons_of(path):
    """Every (field, reason) of a table, and what isn't one of the four reasons or is a field that has a column"""
    got, wrong = collections.Counter(), set()
    columns = {first + ': ' + f for first, fields in E.FIELDS.values() for f in fields} | {'APRS: ' + f for f in E.APRS}

    def walk(field, v):
        if isinstance(v, dict):
            for k, w in v.items():
                walk(k if ': ' in k else field, w)
        elif isinstance(v, list) and v[:1] == ['-']:
            got[field, v[1]] += 1
            if v[1] not in E.REASONS or field in columns:
                wrong.add((field, v[1]))
        elif isinstance(v, list) and v[:1] not in (['!'], ['?']):
            for w in v:
                if isinstance(w, (dict, list)):
                    walk(field, w)
    head, samples, _, _ = C.table_lines(path)
    for l in samples:
        x = json.loads(l)
        for part in ('fields', 'lines', 'pictured', 'untouched', 'friends'):
            walk(part, x[part])
    return got, wrong, set(head['reasons']) == set('1234')


def checked_fields(target):
    """From the file of the report: the fields that count as checked and those that don't, and whether their values allow it"""
    report = open(os.path.join(target, 'report.txt'), encoding='utf-8').read()
    part = lambda a: [l[2:] for l in report.split('== ' + a)[1].split('\n==')[0].split('\nPASSED')[0].split('\nNOT PASSED')[0].split('\n')[1:] if l]
    yes, no = part('Fields that count as checked in this build'), part('Fields that do not count as checked in this build, and why')
    counts = {}
    for l in part('Values for each field'):
        n = ('  ' + l).split(None, 6)
        counts[n[6].removesuffix('   NOT CHECKED')] = list(map(int, n[:6]))
    fair = all(counts[f][1] >= 2 and not counts[f][2] for f in yes) and all(any(l.startswith(f + ': ') for f in counts) for l in no) and len(yes) + len(no) == len(counts)
    return yes, no, fair and all(counts[f][1] < 2 or counts[f][2] or any(l.startswith(f + ': ') and 'refused by --boxes' in l for l in no) for f in counts if f not in yes)


WAITING = {}                            # folder of a set -> its table and check, which another thread makes


def whole_sets(bundle, untouched, readings, work, bench, sets, title, remark, shows):
    """What the scripts say about whole sets. Returns the sets on which the check does not pass."""
    say()
    say(title)
    say(remark)
    work_list = [(bundle, folder, build, os.path.join(work, name), more, untouched, readings, bench) for name, folder, build, more in sets]
    results = [WAITING.pop(j[3]).result() if j[3] in WAITING else one_set(j) for j in work_list]
    apart = []
    by_eye = [l.rstrip('\n').split('\t') for l in open(readings, encoding='utf-8') if l.strip() and not l.startswith(('#', '<!--'))] if readings else []
    for (folder, code, error, first), job, (name, _, build, _) in zip(results, work_list, sets):
        target = job[3]
        if code != TABLE_ONLY and (code not in (0, 1) or not os.path.exists(os.path.join(target, 'report.txt'))):
            test(folder, False, 'the table or the check could not be made: ' + error[-300:])
            continue
        report = open(os.path.join(target, 'report.txt'), encoding='utf-8').read() if code != TABLE_ONLY else ''
        say()
        say('%s, table %s' % (folder, C.sha(os.path.join(target, 'expected.jsonl'))))
        for l in report.split('\n'):
            if l[:1].isdigit() and l.split(' ', 1)[1].startswith(('samples', 'values', 'errors')):
                say('    ' + l)
        rows_of = lambda f: [l.split('\t') for l in open(os.path.join(target, f), encoding='utf-8').read().split('\n')[1:] if l]
        if first is not None and first[0] == 'strict':
            _, without, form, seen = first
            test('%s without a second reading: exit code 4, no error, and the form for the second reader has every value and gives none' % folder,
                 without == 4 and {f[:2] for f in form} == set(seen) and all(f[2] == '' for f in form), '%d values' % len(form))
            opened = {q['picture'][:-4] for n in os.listdir(os.path.join(bundle, folder, 'records')) if n.startswith(R3)
                      for q in json.load(open(os.path.join(bundle, folder, 'records', n), encoding='utf-8'))['first_pictures'] if q['window'] == 'optional' and not q['tab']}
            asked = collections.Counter(p for p, f, *_ in form if p in opened)
            test('the window Optional Setting as it was opened is asked for too, in every such picture', opened and set(asked) == opened, '%d values in %d pictures' % (sum(asked.values()), len(opened)))
        elif first is not None:
            test('%s without readings: the table is not finished, and people are asked for just what was read by eye' % folder,
                 first == (1 if by_eye_of(by_eye, folder, bundle) else 0, by_eye_of(by_eye, folder, bundle)), '%d values' % len(first[1]))
        lists = {f: len(rows_of(f)) for f in ('samples-not-done.tsv', 'errors.tsv', 'troubles.tsv', 'readings-not-used.tsv', 'unread.tsv', 'script-and-reading-differ.tsv')}
        test('%s: no sample left out, no error in one, %s' % (folder, 'and in the other lists just what is known' if name in LISTED else 'nothing to look at, every picture read'),
             {f: n for f, n in lists.items() if n} == LISTED.get(name, {}), ', '.join('%s: %d' % q for q in lists.items() if q[1]))
        rows = rows_of('compared-with-pictures.tsv')
        for f, case, a, b, _ in rows:
            shows[f, case] += int(a)
            shows['differ'] += int(b)
        say('    %d expected values compared with the picture that shows the same field, in %d fields' % (sum(int(q[2]) + int(q[3]) for q in rows), len({q[0] for q in rows})))
        listed = rows_of('picture-and-rule-differ.tsv')
        if name in CASES:
            got = collections.defaultdict(collections.Counter)
            for l in listed:
                got[l[2]][l[0]] += 1
            test('%s: the pictures show what the rules say, but for the known cases, for which no plan has a rule' % folder, got == CASES[name], '%d differ' % len(listed))
            for f in sorted(got):
                say('    no rule: %s: %s' % (f, ', '.join('%s%s' % (k, ' (%d)' % n if n > 1 else '') for k, n in sorted(got[f].items()))))
        else:
            test('%s: the pictures show what the rules say%s' % (folder, ', but for the one taken after Tab' if name in LATE else ''), [l[1] for l in listed] == LATE.get(name, []) and
                 sum(int(q[3]) for q in rows) == len(listed), '%d differ' % len(listed))
        got, wrong, closed = reasons_of(os.path.join(target, 'expected.jsonl'))
        test('%s: not compared only for the four reasons, and only fields without a column in an export' % folder, closed and not wrong,
             ', '.join('reason %s: %d' % (q, sum(n for (_, w), n in got.items() if w == q)) for q in sorted({w for _, w in got})) + '; '.join(map(str, sorted(wrong)[:5])))
        if code == TABLE_ONLY:
            say('    The check was not run on these samples: layout and decoder are those of the first candidate, which was made before them. With another one it is run.')
            continue
        yes, no, fair = checked_fields(target)
        test('%s: the report names its build, and the fields that count as checked are those with two values that are all right' % folder, fair and '\nBuild: ' + build in report,
             '%d fields count as checked, %d do not' % (len(yes), len(no)))
        for l in report.split('== No picture, no rule')[1].split('\n==')[0].split('\n')[1:]:
            if l and not l.startswith('    '):
                say('    no source: ' + l)
        kinds, where = collections.Counter(), collections.defaultdict(set)
        with open(os.path.join(target, 'differences.tsv'), encoding='utf-8') as f:
            next(f)
            for l in f:
                c = l.split('\t')
                kinds[c[1], c[3]] += 1
                where[c[1], c[3]].add(c[0])
        for (f, what), n in sorted(kinds.items(), key=lambda x: (-x[1], x[0])):
            say('    decoder and CPS differ: %s: %s, %d values in %d samples, for example %s' % (f, what, n, len(where[f, what]), min(where[f, what])))
        strict, no_source = first is not None and first[0] == 'strict' or folder.startswith('third-set'), int(re.search(r'\n(\d+) values with no source', report)[1])
        test('%s: exit code and last line of the report say the same, and it is "passed" only without a difference%s' % (folder, ' and without a value that has no source' if strict else ''),
             (code == 0) == report.rstrip().endswith('\nPASSED') and (code == 0) == (not kinds and not (strict and no_source)), 'exit code %d' % code)
        if code:
            apart.append(folder)
    say()
    if by_eye:
        say('Read by eye: %d values, in %d fields.' % (len(by_eye), len({l[1].split(', ', 1)[-1] if l[1].startswith('line ') else l[1] for l in by_eye})))
    return apart


def by_eye_of(by_eye, folder, bundle):
    """Values that were read by eye in this folder; the names of the samples are the same in every build"""
    return sorted({tuple(l[:2]) for l in by_eye if os.path.exists(os.path.join(bundle, folder, 'pictures', l[0] + '.png'))})


# (field, list, cells of a line that meet a condition of the layout, by column)
MET = (
    *(('Channel: Color Code', 'Channel', {20: c, 45: '0', 36: 'Off'}) for c in ('0', '2', '4', '5', '7', '8', '10', '12', '13', '15')),
    *(('Channel: Color Code', 'Channel', {20: str(c), 45: m, 36: 'Off'}) for c in range(16) for m in '23'),
    *(('Channel: Color Code', 'Channel', {20: str(c), 45: '1', 36: 'On'}) for c in range(16)),
    ('Channel: Talk Around(Simplex)', 'Channel', {45: '2', 36: 'Off'}),
    ('Channel: Talk Around(Simplex)', 'Channel', {45: '3', 36: 'Off'}),
    ('Channel: Talk Around(Simplex)', 'Channel', {45: '1', 36: 'On'}),
    ('Channel: Talk Around(Simplex)', 'Channel', {31: 'On', 25: 'On', 45: '0', 36: 'Off'}),
    ('Channel: Talk Around(Simplex)', 'Channel', {4: 'D+A TX D', 45: '0', 36: 'Off'}),
    ('Channel: Talk Around(Simplex)', 'Channel', {31: 'Off', 25: 'On', 4: 'D-Digital', 45: '0', 36: 'Off'}),
    ('Channel: DMR MODE', 'Channel', {45: '1', 36: 'On'}),
    ('Channel: DMR MODE', 'Channel', {45: '2', 36: 'Off'}),
    ('Channel: DMR MODE', 'Channel', {45: '3', 36: 'Off'}),
    ('Contact/Talk Groups: Call Alert', 'ContactTalkGroups', {3: 'Group Call', 4: 'Ring'}),
    ('Contact/Talk Groups: Call Alert', 'ContactTalkGroups', {3: 'All Call', 4: 'Online Alert'}),
    ('Digital Contact List 1: Call Alert', 'DigitalContactList', {8: 'All Call', 9: 'Ring'}),
    ('Digital Contact List 1: Call Alert', 'DigitalContactList', {8: 'Group Call', 9: 'Online Reminder'}),
    ('Contact/Talk Groups: Call Type', 'ContactTalkGroups', {1: '16777215'}),
    ('Digital Contact List 1: Call Type', 'DigitalContactList', {1: '16777215'}),
    ('Hot Key: Digi Call Type', 'HotKey_HotKey', {4: 'Off', 8: 'Person Call'}),
    ('Hot Key: Digi Call Type', 'HotKey_HotKey', {4: 'Off', 8: 'All Call'}),
)
# an ordinary line, for which no condition is met
PLAIN = {'Channel': {4: 'D-Digital', 7: 'D023N', 14: 'Carrier', 15: 'DTMF', 25: 'Off', 31: 'Off', 36: 'Off', 45: '1'},
         'ContactTalkGroups': {1: '1234567', 3: 'Private Call', 4: 'None'}, 'DigitalContactList': {1: '1234567', 8: 'Private Call', 9: 'None'},
         'HotKey_HotKey': {4: 'Some name', 8: 'Off'}}

# what a cell has instead
OTHER = {'Channel': {4: ('D-Digital', 'A-Analog'), 7: ('D023N',), 14: ('Carrier',), 15: ('DTMF',), 20: ('16',), 25: ('Off',), 31: ('Off', 'On'), 36: ('On', 'Off'), 45: ('1', '0')},
         'ContactTalkGroups': {1: ('1234567',), 3: ('Private Call',), 4: ('None',)}, 'DigitalContactList': {1: ('1234567',), 8: ('Private Call',), 9: ('None',)},
         'HotKey_HotKey': {4: ('Some name',), 8: ('Off',)}}


def condition_tests(layout):
    """"Unknown" under a condition that the cells of the exported line have to show"""
    say()
    say('== Conditions for "unknown" that the export has to show ==')
    when = conditions(layout)
    # those that look at another list too are tested with the missing lines below
    every = {(f, c) for f, l in when.items() for c in l if c.endswith(C.UNSEEN) and not C.KEY_CALL.fullmatch(C.normal(c)) and not C.Contacts.words(f, C.normal(c)) and C.read_condition(f, c) != 'never'}

    def met(field, name, cells):
        row = [''] * 60
        for c, v in {**PLAIN[name], **cells}.items():
            row[c] = v
        return {(field, c) for c in when.get(field, ()) if C.Cells(name, row).meets(field, c)}
    hit, bad, gone = set(), [], []
    for field, name, cells in MET:
        got = met(field, name, cells)
        hit |= got
        if not got:
            gone.append('%s, %s' % (field, ' and '.join(cells.values())))
        for c in cells:                                 # one part of it isn't there
            other = next(v for v in OTHER[name][c] if v != cells[c])
            if got & met(field, name, {**cells, c: other}):
                bad.append('%s with another column %d' % (field, c))
    test('%d lines that meet a condition are accepted, and none with one of its cells changed' % (len(MET) - len(gone)), not bad, '; '.join(bad))
    if gone:
        say('  settings for which this layout names no condition any more: ' + '; '.join(gone))
    test('every condition of this kind in the layout is reached (%d)' % len(every), hit == every,
         '; '.join('%s: %s' % q for q in sorted(every - hit)))
    test('an ordinary line meets none', not any(met(f, n, {}) for f, n, _ in MET))
    pairs = [(met('Channel: DMR MODE', 'Channel', {45: '1', 36: 'Off'}), 'Repeater')] + [(met('Channel: Color Code', 'Channel', {20: c, 45: '0', 36: 'Off'}), c) for c in ('1', '3', '6', '9', '11', '14')]
    test('settings that pictures have together meet none', not any(q for q, _ in pairs), str([c for q, c in pairs if q]))
    single_condition_tests(layout)
    strange = ('', ' and X: Y in n1 + 1 is 0 (Off)', ' and Channel: Reverse in n1 + 1 is something')
    test('a condition that the check cannot read is not met', not any(
        C.Cells('Channel', ['Off'] * 60).meets(
            'Channel: Talk Around(Simplex)', 'if it has no tick%s%s' % (t, u)) for t in strange for u in C.UNSEEN))


def picture_tests(bundle, untouched, work):
    """A sample whose export says something else than its picture: the field is that of the picture, the cell that of the export"""
    say()
    say('== Where a rule and a picture differ, in the way the held-back samples are done ==')
    name, field, column = 'single-channel-Talk_Around_Simplex-a', 'Channel: Transmit Power', 5
    base = os.path.join(bundle, 'main')
    with tempfile.TemporaryDirectory(dir=work) as d:
        os.makedirs(os.path.join(d, 'exports', name))
        for k in ('records', 'pictures'):
            os.symlink(os.path.join(base, k), os.path.join(d, k))
        for f in os.listdir(os.path.join(base, 'exports', name)):
            b = open(os.path.join(base, 'exports', name, f), 'rb').read()
            if f == 'Channel.CSV':
                head, line, rest = b.split(b'\r\n', 2)
                cells = line.split(b'","')
                shown = cells[column].decode()
                cells[column] = b'Low' if shown != 'Low' else b'High'
                b = b'\r\n'.join((head, b'","'.join(cells), rest))
            with open(os.path.join(d, 'exports', name, f), 'wb') as g:
                g.write(b)
        out = os.path.join(d, 'out')
        p = subprocess.run([sys.executable, '-I', EXPECT, 'table', d, out, '--untouched', untouched, '--count', '1', '--older'],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        there = os.path.exists(os.path.join(out, 'expected.jsonl'))
        test('the table is made', p.returncode == 0 and there)
        if there:
            t = Table(os.path.join(out, 'expected.jsonl'), {name})
            x = t.samples[name]
            listed = [l.split('\t') for l in open(os.path.join(out, 'picture-and-rule-differ.tsv'), encoding='utf-8').read().split('\n')[1:] if l]
            test('the difference is listed', [l[2] for l in listed] == [field])
            test('the field is expected as the picture shows it', t.shown(x, 'Channel', '1', field) == shown)
            test('the cell is expected as the export has it', t.rows[x['exports']['Channel']][0][column] == cells[column].decode() != shown)


def table_tests(bundle, untouched, work):
    """The script that makes the table: two readings, and a folder without .rdt files, layout and decoder"""
    say()
    say('== The table of expected values ==')
    names = ('text-am-Name-signs', 'text-am-Name-less')
    picture, field = 'text-am-Name-signs-0', 'AM Air: Name'
    main_folder = os.path.join(bundle, 'main')
    with tempfile.TemporaryDirectory(dir=work) as d:
        for k in ('exports', 'records', 'pictures'):
            os.mkdir(os.path.join(d, k))
        for n in names:
            os.symlink(os.path.join(main_folder, 'exports', n), os.path.join(d, 'exports', n))
            os.symlink(os.path.join(main_folder, 'records', n + '.json'), os.path.join(d, 'records', n + '.json'))
        for p in os.listdir(os.path.join(main_folder, 'pictures')):
            if p.startswith(names):
                os.symlink(os.path.join(main_folder, 'pictures', p), os.path.join(d, 'pictures', p))

        def reading(name, *rows):
            with open(os.path.join(d, name), 'w', encoding='utf-8') as f:
                f.writelines('\t'.join(r) + '\n' for r in rows)
            return os.path.join(d, name)

        def make(*more, count='2'):
            out = os.path.join(d, 'out')
            p = subprocess.run([sys.executable, '-I', EXPECT, 'table', d, out, '--untouched', untouched, '--count', count, '--older'] + list(more),
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            size = lambda f: open(os.path.join(out, f), encoding='utf-8').read().count('\n') - 1 if os.path.exists(os.path.join(out, f)) else None
            t = os.path.join(out, 'expected.jsonl')
            whole = os.path.exists(t) and not any(C.table_lines(t)[2][k] for k in ('unread', 'differ'))
            return p.returncode, whole, {f: size(f) for f in ('unread.tsv', 'one-reading-only.tsv', 'readings-differ.tsv', 'script-and-reading-differ.tsv')}
        a = reading('a.tsv', (picture, field, 'one'))
        same, other, none = reading('b.tsv', (picture, field, 'one')), reading('c.tsv', (picture, field, 'two')), reading('d.tsv')
        code, there, n = make()
        test('a picture that the script cannot read: it is listed, and the table is not finished', code == 1 and not there and n['unread.tsv'] == 1)
        code, there, n = make('--reading', a)
        test('one table of readings is not enough: the same', code == 1 and not there and n['unread.tsv'] == 1)
        t = os.path.join(d, 'out', 'expected.jsonl')
        run = lambda *more: subprocess.run([sys.executable, '-I', '-B', CHECK, t, os.path.join(main_folder, 'samples'), os.path.join(bundle, 'anytone-rdt-d578uv-layout.json'),
                                            os.path.join(bundle, 'anytone-rdt-d578uv-decode.py'), os.path.join(d, 'r.txt'), os.path.join(d, 'differ.tsv'), '--older', *more],
                                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        q = run()
        test('the check refuses a table that is not finished: exit code 2, nothing decoded', q.returncode == 2 and 'have to be read' in q.stderr and not os.path.exists(os.path.join(d, 'r.txt')))
        code, there, n = make('--reading', a, '--reading', none)
        test('a value that only one has read: it is listed, and the table is not finished', code == 1 and not there and n['one-reading-only.tsv'] == 1)
        code, there, n = make('--reading', a, '--reading', other)
        test('two readings that differ: listed, and the table is not finished', code == 1 and not there and n['readings-differ.tsv'] == 1)
        code, there, n = make('--reading', a, '--reading', other, '--third', reading('e.tsv', (picture, field, 'three')))
        test('a third reading that agrees with neither: listed, and the table is not finished', code == 1 and not there and n['readings-differ.tsv'] == 1)
        code, there, n = make('--reading', a, '--reading', other, '--third', other)
        test('a third reading that agrees with one: the table is made', code == 0 and there)
        code, there, n = make('--reading', a, '--reading', same)
        test('two equal readings: the table is made', code == 0 and there)
        wrong = [(picture, field, 'one'), ('text-am-Name-less-0', 'AM Air: Frequency[MHz]', '1.00000')]
        code, there, n = make('--reading', reading('f.tsv', *wrong), '--reading', reading('g.tsv', *wrong))
        test('a reading that differs from what the script read: listed, and the table is not finished', code == 1 and not there and n['script-and-reading-differ.tsv'] == 1)
        code, there, n = make('--reading', a, '--reading', same, count='3')
        test('a sample missing: no table', code not in (0,) and not there)
        say('  All of this was done in a folder that has exports, records and pictures only: no .rdt file, no layout, no decoder.')


# ---------------------------------------------------------------- the first set of held-back samples, and what can go wrong with a set

FIRST = (('first-set-main', os.path.join('first-set', 'main'), 36), ('first-set-second', os.path.join('first-set', 'second'), 12),
         ('first-set-control', os.path.join('first-set', 'control'), 12))
SECOND_SET = (('second-set-main', os.path.join('second-set', 'main'), 'main', []), ('second-set-second', os.path.join('second-set', 'second'), 'second', []),
              ('second-set-control', os.path.join('second-set', 'control'), 'control', []))
EVERY = 'random-23'                     # it has a picture of every window, twelve of tables, and lines in every list
STATE = 'cell-hotkey-state-1'           # an open sample with the one kind of table that no sample of the first set has
RED = b'\xff\0\0'


def write_picture(target, w, h, rows):
    part = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    if os.path.lexists(target):
        os.remove(target)
    with open(target, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                + part(b'IDAT', zlib.compress(b''.join(b'\0' + bytes(r) for r in rows), 1)) + part(b'IEND', b''))


def paint(source, target, spots):
    """A copy of a picture with some red dots, which no text of the CPS has."""
    w, h, rows = E.picture(source)
    rows = [bytearray(r) for r in rows]
    for x, y in spots:
        for a, b in ((0, 0), (1, 1), (2, 2)):
            rows[y + b][3 * (x + a):3 * (x + a) + 3] = RED
    write_picture(target, w, h, rows)


class Folder:
    """A folder with one sample, whose files can be altered."""

    def __init__(self, bundle, work, name=EVERY, folder=os.path.join('first-set', 'main')):
        self.name, self.base = name, os.path.join(bundle, folder)
        self.at = tempfile.mkdtemp(dir=work)
        for d in ('exports', 'records', 'pictures', os.path.join('exports', name)):
            os.mkdir(os.path.join(self.at, d))
        for f in os.listdir(os.path.join(self.base, 'exports', name)):
            os.symlink(os.path.join(self.base, 'exports', name, f), os.path.join(self.at, 'exports', name, f))
        os.symlink(os.path.join(self.base, 'records', name + '.json'), os.path.join(self.at, 'records', name + '.json'))
        for p in os.listdir(os.path.join(self.base, 'pictures')):
            if p.startswith(name + '-'):
                os.symlink(os.path.join(self.base, 'pictures', p), self.picture(p[:-4]))

    def picture(self, p):
        return os.path.join(self.at, 'pictures', p + '.png')

    def paint(self, spots):
        """spots: [(picture, x, y)]"""
        by = collections.defaultdict(list)
        for p, x, y in spots:
            by[p].append((x, y))
        for p, l in by.items():
            paint(os.path.join(self.base, 'pictures', p + '.png'), self.picture(p), l)

    def replace(self, path, data):
        path = os.path.join(self.at, path)
        os.remove(path)
        if data is not None:
            with open(path, 'wb') as f:
                f.write(data)

    def export(self, n):
        return os.path.join('exports', self.name, n + '.CSV')

    def make(self, untouched, *readings, more=(), out='out', cwd=None, relative=False, older=True):
        """Exit code, the sample and its rows, and the lists that were written; strict, as for a held-back set. No table: it isn't finished"""
        out = os.path.join(self.at, out)
        way = (lambda p: os.path.relpath(p, cwd)) if relative else (lambda p: p)
        a = [sys.executable, '-I', way(getattr(self, 'script', EXPECT)), 'table', way(self.at), way(out), '--untouched', way(untouched), *(() if '--count' in more else ('--count', '1')), '--jobs', '1'] + ['--older'] * older
        for r in readings:
            a += ['--reading', way(r)]
        p = subprocess.run(a + list(more), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=cwd)
        lists = {f[:-4]: [tuple(l.split('\t')) for l in open(os.path.join(out, f), encoding='utf-8').read().split('\n')[1:] if l]
                 for f in os.listdir(out) if f.endswith('.tsv')} if os.path.isdir(out) else {}
        there = os.path.join(out, 'expected.jsonl')
        t = Table(there, {self.name}) if os.path.exists(there) else None
        return p.returncode, t if t and not t.end['unread'] and not t.end['differ'] else None, lists

    def reading(self, name, rows):
        path = os.path.join(self.at, name)
        with open(path, 'w', encoding='utf-8') as f:
            f.writelines('\t'.join(r) + '\n' for r in rows)
        return path

    def gone(self):
        shutil.rmtree(self.at)


def everything_read(bundle, name=EVERY, folder=os.path.join('first-set', 'main')):
    """The sample as the script reads it, and every value of its pictures: {(picture, field): value}"""
    if not E.FONT:
        E.start(E.LETTERS)
    got = {}

    class Listening(E.Sample):
        def put(self, out, where, pic, field, v, *more, **k):
            super().put(out, where, pic, field, v, *more, **k)
            got[pic, field] = v
    sam = Listening(E.FONT[0], os.path.join(bundle, folder), name, older=True)
    sam.read()
    return sam, got


def spots_of(sam):
    """{what it is: (picture, field in the list for people, x, y)}: one box and one tick of every picture of a window,
    and one cell of every kind of table"""
    out, windows = {}, E.FONT[0].windows
    for (key, row), pic in sorted(sam.pictures.items()):
        if key in ('hotkey/keys', 'hotkey/state'):
            continue
        g = windows[key]
        shown = sam.seen[key, row]
        for f, (a, b, c, d) in sorted(g['boxes'].items()):
            full = g['name'] + ': ' + f
            if full in E.KEYS or full not in shown or full in ('Channel: CTCSS/DCS Decode', 'Channel: CTCSS/DCS Encode') or (
                    'Tone' in f and shown[full] == 'Off'):
                continue
            out['%s, line %s, a box' % (key, row)] = pic, full, (a + c) // 2, b + 8
            break
        for f, (x, y) in sorted(g['ticks'].items()):
            out['%s, line %s, a tick' % (key, row)] = pic, g['name'] + ': ' + f, x + 4, y + 4
            break
        if key == 'optional/Power-on':
            out[key + ', one letter'] = pic, 'Power-on: Power-on Display, line 1', 330, 160
        if key == '5tone/':
            a, b, c, d = g['boxes']['Information ID NO.']
            out[key + ', number of the record'] = pic, '5Tone Setting: Information ID NO.', (a + c) // 2, b + 8
    for pic, kind in sam.table_pictures():
        if kind == 'decode':
            out['table 2Tone, Decode, a cell'] = pic, 'line 1, 2Tone decode: 1st Tone Frequency[Hz]', 97, 101
        elif kind == 'keys':
            out['table Hot Key, a cell'] = pic, 'line 1, Hot Key: Mode', 118, 101
            out['table Hot Key, a name'] = pic, 'line 1, Hot Key: Call Object', 347, 101
        elif kind == 'state':
            out['table State Information, a cell'] = pic, 'line 1, Hot Key: State Information', 200, 101
        elif kind == 'friends':
            out['list of friends, an ID'] = pic, 'line 1, Friend List: TG/DMR ID', 295, 8
    return out


def same_table(a, b, name=EVERY):
    bare = lambda t: {k: v for k, v in t.samples[name].items() if k != 'errors'}
    return a is not None and b is not None and bare(a) == bare(b)


def unreadable_tests(bundle, untouched, work, jobs):
    """What can't be read is on the list for people, alone, and the table with their reading is the same as without the damage"""
    say()
    say('== One unreadable value in each kind of picture ==')
    say('Sample %s of the first set, by itself, made as a held-back sample is made. A few red dots are drawn into one place of a picture; no text of the CPS has them.' % EVERY)
    state, more = everything_read(bundle, STATE, 'main')
    sam, values = everything_read(bundle)
    values.update(more)
    spots = spots_of(sam)
    plain = Folder(bundle, work)
    code, right, lists = plain.make(untouched)
    test('without any damage the table is made', code == 0 and right is not None and not lists['unread'])
    plain.gone()
    kinds = {}
    for what, s in spots.items():                       # one of each kind by itself; all of them together below
        kinds.setdefault(('a tick' if what.endswith('a tick') else what if 'line' not in what else
                          what.split(', ')[0] + ', a box'), (what, s))
    for f in ('sms/', 'am/', 'aprs/', 'channel/', 'optional/GPS/Ranging'):
        what = next(w for w in spots if w.startswith(f) and w.endswith('a box'))
        kinds.setdefault(f + ', a box', (what, spots[what]))
    where = {q[0]: (STATE, 'main') for q in more}
    for w, s in spots_of(state).items():
        if w.startswith('table State'):
            kinds[w] = w, s
    d = Folder(bundle, work, STATE, 'main')
    others = {STATE: d.make(untouched)[1], EVERY: right}
    d.gone()
    answer = lambda q: (q[0], q[1], E.spelled(values[q[0], q[1]]))

    def alone(job):
        what, (pic, field, x, y) = job
        d = Folder(bundle, work, *where.get(pic, ()))
        d.paint([(pic, x, y)])
        code, made, lists = d.make(untouched)
        first = code == 1 and made is None and [l[1:3] for l in lists['unread']] == [(pic, field)] and not lists['samples-not-done']
        r = d.reading('a.tsv', [answer((pic, field))])
        code, made, lists = d.make(untouched, r, r)
        d.gone()
        return first, code == 0 and same_table(made, others[d.name], d.name), [l[1:3] for l in lists['unread']][:3]
    for (what, s), (first, second, more) in zip(kinds.values(), jobs.map(alone, kinds.values())):
        test('%s (%s): it alone is listed; when two have read it the table is the same as without the damage' % (what, s[1]), first and second,
             '' if first and second else '%s %s %s' % (first, second, more))

    d = Folder(bundle, work)
    d.paint([(p, x, y) for p, _, x, y in spots.values()])
    code, made, lists = d.make(untouched)
    want = {(p, f) for p, f, _, _ in spots.values()}
    test('%d places at the same time, in every picture of a window and in every kind of table: just these are listed' % len(want),
         code == 1 and made is None and {l[1:3] for l in lists['unread']} == want,
         '%d listed' % len(lists['unread']))
    form = [l[:2] + (answer(l)[2],) + l[3:4] for l in lists['to-read']]
    r = d.reading('a.tsv', form)
    code, made, lists = d.make(untouched, r, r)
    test('the form to-read.tsv, filled in: the table is the same as without the damage', code == 0 and same_table(made, right), '%d listed' % len(lists['unread']))
    d.gone()

    def whole(job):
        what, pics, change, code_wanted = job
        d = Folder(bundle, work)
        for p in pics:
            data = open(os.path.join(d.base, 'pictures', p + '.png'), 'rb').read()
            d.replace(os.path.join('pictures', p + '.png'), change(data))
        code, made, lists = d.make(untouched)
        there = {l[1] for l in lists['unread']}
        again = None
        if there:
            r = d.reading('a.tsv', [l[:2] + (E.spelled(values[l[:2]]) if l[:2] in values else '(not shown)',) + l[3:4] for l in lists['to-read']])
            again, made, _ = d.make(untouched, r, r)
        d.gone()
        return code == code_wanted and (not there or there == set(pics)) and {l[1] for l in lists['errors']} == set(pics) and made is not None and (
            again is None or again == 3 and same_table(made, right)) and not lists['samples-not-done'], '%d values listed, %d errors' % (len(there), len(lists['errors']))
    by = {}
    for (key, row), pic in sam.pictures.items():
        by.setdefault(key, pic)
    tables = {k: p for p, k in sam.table_pictures()}
    cut, none = (lambda b: b[:len(b) // 2]), (lambda b: None)
    todo = [('the file of a picture is cut off: channel', [by['channel/']], cut, 3), ('the same: 5Tone', [by['5tone/']], cut, 3),
            ('the same: table 2Tone, Decode', [tables['decode']], cut, 3), ('the same: table Hot Key', [tables['keys']], cut, 3),
            ('the same: list of friends', [tables['friends']], cut, 3), ('it is empty: APRS', [by['aprs/']], lambda b: b'', 3),
            ('there is no such file: channel', [by['channel/']], none, 3), ('there is no such file: table 2Tone, Decode', [tables['decode']], none, 3),
            ('there is no such file: list of friends', [tables['friends']], none, 3)]
    for (what, _, _, wanted), (right_one, more) in zip(todo, jobs.map(whole, todo)):
        test(what + (': the sample has an error, so it cannot pass; its places go to people, and then the values are the same' if 'no such file' not in what else
                     ': the sample has an error, so it cannot pass; the other values are there'), right_one, more)


def several_tables(bundle, untouched, work, jobs):
    """Samples with several pictures of tables, whatever their number and order are"""
    say()
    say('== Several pictures of tables in one sample ==')
    for name, folder, _ in FIRST:
        t, many = os.path.join(work, name, 'expected.jsonl'), []
        base = os.path.join(bundle, folder, 'pictures')
        for f in os.listdir(base):
            if f.endswith('-table-1.png'):
                many.append(f[:-len('-table-1.png')])
        table = Table(t, set(many))
        good = [n for n in many if table.samples[n]['lines']['2Tone decode'] and isinstance(table.samples[n]['lines']['2Tone decode'], dict)]
        test('%s: %d samples have more than one, and all of them have lines of 2Tone, Decode' % (name, len(many)), many and len(good) == len(many))
    sam, values = everything_read(bundle)
    tables = [p for p, k in sam.table_pictures() if k != 'friends']
    of = {k: p for p, k in sam.table_pictures()}
    plain = Folder(bundle, work)
    _, right, _ = plain.make(untouched)
    plain.gone()

    def moved(job):
        what, change, wanted = job
        d = Folder(bundle, work)
        change(d)
        code, made, lists = d.make(untouched)
        d.gone()
        return code == wanted and (len(lists['errors']) > 0) == (wanted == 3) and same_table(made, right), '%d errors, %d troubles noted' % (len(lists['errors']), len(lists['troubles']))

    def exchange(a, b):
        def change(d):
            x, y = (open(os.path.join(d.base, 'pictures', p + '.png'), 'rb').read() for p in (a, b))
            d.replace(os.path.join('pictures', a + '.png'), y)
            d.replace(os.path.join('pictures', b + '.png'), x)
        return change

    def one_more(d):
        n = '%s-table-%d' % (EVERY, len(tables))
        os.symlink(os.path.join(d.base, 'pictures', of['decode'] + '.png'), d.picture(n))

    def stranger(d):
        os.symlink(os.path.join(d.base, 'pictures', sam.pictures['channel/', 1] + '.png'), d.picture('%s-table-%d' % (EVERY, len(tables))))
    first = tables[0]
    todo = [('the pictures of 2Tone, Decode and of the first table exchanged', exchange(of['decode'], first if first != of['decode'] else tables[1]), 0),
            ('those of 2Tone, Decode and of the last table of the keys exchanged', exchange(of['decode'], [p for p, k in sam.table_pictures() if k == 'keys'][-1]), 0),
            ('the numbers of three lines of 2Tone, Decode cannot be read', lambda d: d.paint([(of['decode'], x, 101 + 19 * k) for k in (0, 4, 11) for x in (36, 40, 44)]), 0),
            ('a table more, which the record does not name', one_more, 3), ('a picture of a window among the tables', stranger, 3)]
    for (what, _, wanted), (ok, more) in zip(todo, jobs.map(moved, todo)):
        test(what + ': the same values' + (', and the sample has an error, so it cannot pass' if wanted else ''), ok, more)


MIXES = 60


def mixed(job):
    """One sample whose record, exports and pictures are mixed with those of another one, and damaged; an error that gets out of the script, or None"""
    bundle, untouched, seed = job
    if not E.FONT:
        E.start(E.LETTERS)
        E.shown_rules()
    if 'ground' not in C.SHARED:
        C.SHARED['ground'] = {b: dict(g, typed={(k[0], k[1]): v for k, v in g['typed']}) for b, g in json.load(open(untouched, encoding='utf-8')).items()}
    folder, rnd = os.path.join(bundle, 'first-set', 'main'), random.Random('mixed %d' % seed)
    names = E.sample_names(folder)
    name = rnd.choice(names)
    sam = E.Sample(E.FONT[0], folder, name, older=True)
    X, again = sam.exports, sam.rec['read_again']
    for _ in range(rnd.randrange(1, 4)):
        n, what = rnd.choice(sorted(X)), rnd.randrange(6)
        if what == 0:
            other = E.Sample(E.FONT[0], folder, rnd.choice(names), older=True).exports
            for n in rnd.sample(sorted(X), min(len(X), rnd.choice((1, 3, 10)))):
                X[n] = other.get(n, [])
        elif what == 1:
            X[n] = []
        elif what == 2:
            X.pop(n)
        elif what == 3 and X[n]:
            X[n] = [list(r) for r in X[n]]
            for _ in range(3):
                r = rnd.choice(X[n])
                r[rnd.randrange(len(r))] = rnd.choice(('', 'Off', 'None', '0', '-1', '99999', 'strange \u20ac', '1.5', 'A|B'))
        elif what == 4:
            for x in rnd.sample(again, min(len(again), 5)):
                for k in ('texts', 'same', 'other'):
                    x.pop(k, None)
        elif X[n]:
            X[n] = list(X[n])
            X[n].pop(rnd.randrange(len(X[n])))
    real = sam.png

    def png(p):
        q, v = rnd.random(), real(p)
        if q < .08 or not v:
            return None if q < .05 else (1, 1, [bytes(3)])
        if q < .4:
            rows = [bytearray(r) for r in v[2]]
            for _ in range(40):
                y, x = rnd.randrange(v[1]), rnd.randrange(v[0])
                rows[y][3 * x:3 * x + 3] = RED
            return v[0], v[1], [bytes(r) for r in rows]
        return v
    sam.png = png
    try:
        sam.strange_exports()
        sam.read()
        x = E.expected(sam, C.SHARED['ground'])
        json.dumps(x)
    except Exception as e:
        return '%d, %s: %s' % (seed, name, type(e).__name__)


def mixed_tests(bundle, untouched):
    """Samples as nobody has thought of them: no error may get out, for that would stop the table"""
    say()
    say('== Samples mixed with each other, and damaged at random ==')
    with multiprocessing.Pool(3) as p:
        out = [r for r in p.imap_unordered(mixed, [(bundle, untouched, i) for i in range(MIXES)]) if r]
    test('%d of them: none stops the script' % MIXES, not out, '; '.join(sorted(out)))


# ---------------------------------------------------------------- the third plan

PERFECT = '''import importlib.util, json, os, sys
sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location('check', %(check)r); c = importlib.util.module_from_spec(s); s.loader.exec_module(c)
layout, src, out = sys.argv[1:4]
digest = c.sha(src)
head, samples, end, where = c.table_lines(%(table)r)
x = next(x for x in map(json.loads, samples) if x.get('sha256') == digest)
name = x['sample']
rows = c.Rows(%(table)r, where)
rows.for_sample(x)
d = c.perfect(x, rows, json.load(open(c.choices_file(), encoding='utf-8'))['choices'])
if %(vfo)r and 'Channel' in d['lists']:            # nothing says what the windows of Channel VFO A and B show
    q = d['lists']['Channel']
    q['lines'] = [dict(l, fields={f: {'unknown': 'x'} for f in l['fields']}) if l['line'] in c.VFO_LINES else l for l in q['lines']]
%(change)s
say = lambda o: json.dumps(o, ensure_ascii=False)
with open(out, 'w', encoding='utf-8', errors='surrogatepass') as f:
    f.write('{"notes":[],"file":%%s,"fields":%%s' %% (say(d['file']), say(d['fields'])))
    for part in ('lists', 'tables'):
        f.write(',"%%s":{' %% part)
        for i, (n, t) in enumerate(d[part].items()):
            f.write('%%s%%s:{"header":null,"lines":[' %% (',' if i else '', say(n)))
            for k, l in enumerate(t['lines']):
                f.write((',' if k else '') + say(l) + '\\n')
            f.write(']}')
        f.write('}')
    f.write('}')
'''


def perfect_decoder(work, table, change='', vfo=True):
    """A decoder that gives the right answer to every sample of a table: with it an altered value is all that is wrong. vfo: whether it says
    "unknown" for the windows of Channel VFO A and B; it goes with the layout that names this, see Bench"""
    p = os.path.join(work, 'perfect-%s.py' % hashlib.sha256((table + change + str(vfo)).encode()).hexdigest()[:12])
    with open(p, 'w', encoding='utf-8') as f:
        f.write(PERFECT % {'check': CHECK, 'table': table, 'change': change, 'vfo': vfo})
    return p


def link(source, target):
    os.symlink(os.path.realpath(source), target)


class FirstFolder(Folder):
    """An open sample as the third plan has its samples: the record has a list first_pictures, and the pictures are named by it.
    Lines of AM Air that weren't opened again are taken out of the export, since every line of it needs a picture."""

    def __init__(self, bundle, work, name=EVERY, folder=os.path.join('first-set', 'main')):
        super().__init__(bundle, work, name, folder)
        self.rec = json.load(open(os.path.join(self.base, 'records', name + '.json'), encoding='utf-8'))
        sam = E.Sample(E.FONT[0], os.path.join(bundle, folder), name, older=True)
        tables, before = [p for p, _ in sam.table_pictures()], None
        again, self.rec['first_pictures'], self.old = self.rec['read_again'], [], []
        for i, x in enumerate(again):
            table = x['row'] == 'table'
            old = tables.pop(0) if table else '%s-%d' % (name, i)
            same = before and before['window'] == x['window'] and (table or x['window'] == '5tone')
            after = 'opened' if not same else 'record' if not table else 'page' if before['tab'] == x['tab'] else 'tab'
            title = x['window'] + ('' if table or x['window'] in ('5tone', '2tone', 'dtmf') else '---%d' % x['row'])
            pic = '%s-first-%03d' % (name, i + 1)
            self.rec['first_pictures'].append({'picture': pic + '.png', 'title': title, 'window': x['window'], 'tab': x['tab'], 'row': x['row'], 'no': x.get('no'), 'after': after})
            link(os.path.join(self.base, 'pictures', old + '.png'), self.picture(pic))
            self.old.append(old)
            before = x
        opened = {b'"%d"' % x['row'] for x in again if x['window'] == 'am'}
        head, *lines = open(os.path.join(self.base, self.export('AMAir')), 'rb').read().split(b'\r\n')[:-1]
        self.replace(self.export('AMAir'), b'\r\n'.join([head] + [l for l in lines if l.split(b',')[0] in opened]) + b'\r\n')
        self.save()

    def save(self):
        self.replace(os.path.join('records', self.name + '.json'), json.dumps(self.rec).encode())

    def values(self):
        """What the script reads in the first pictures of this folder: {(picture, field): (value, names, width, middle)}"""
        if not E.FONT:
            E.start(E.LETTERS)
        got = {}

        class Listening(E.Sample):
            def put(self, out, where, pic, field, v, text=None, names=(), width=None, middle=False, likely=None):
                super().put(out, where, pic, field, v, text, names, width, middle, likely)
                got[pic, field] = v, names, width, middle
        Listening(E.FONT[0], self.at, self.name).read()
        return got

    def second(self, change=None, name='second.tsv', more=()):
        """A second reading of every value, by the text for the second reader, as if somebody had read all of it rightly. change: {(picture, field):
        what is written instead, or None if the line is left empty}"""
        rows = []
        for (p, f), (v, *_) in sorted(self.values().items()):
            t = '' if isinstance(v, E.Unread) else '(not shown)' if isinstance(v, E.NoBox) else E.spelled(v)
            t = (change or {}).get((p, f), t)
            rows.append((p, f, t or '', C.sha(self.picture(p))))
        return self.reading(name, rows + list(more))

    def first(self, window, row=None, after=None):
        """The entry of a window in first_pictures"""
        return next(x for x in self.rec['first_pictures'] if x['window'] == window and row in (None, x['row']) and after in (None, x['after']))


def first_picture_tests(bundle, untouched, work, jobs):
    """The list first_pictures and the folder have to be the same; the first picture counts"""
    say()
    say('== First pictures, as the third plan has them ==')
    say('No open sample was made with every point of that plan, so two were built from open samples: %s, with every window and every kind of table, and %s, with '
        'sixteen records in one 5Tone window. Their pictures got the names, and their records the list.' % (EVERY, SIXTEEN))
    if not E.FONT:
        E.start(E.LETTERS)
    E.shown_rules()
    right, bare = {}, lambda t, n: {k: v for k, v in t.samples[n].items() if k not in ('errors', 'first')}
    for name, folder in ((EVERY, os.path.join('first-set', 'main')), (SIXTEEN, 'main')):
        d = FirstFolder(bundle, work, name, folder)
        code, made, lists = d.make(untouched, d.second(), older=False)
        right[name] = made
        old = Folder(bundle, work, name, folder)
        old.replace(old.export('AMAir'), open(os.path.join(d.at, d.export('AMAir')), 'rb').read())
        code2, plain, _ = old.make(untouched)
        test('%s, %d first pictures: the table is made without --older, no error, and it has the values of the sample as it was' % (name, len(d.rec['first_pictures'])),
             code == code2 == 0 and not lists['errors'] and made.samples[name]['first'] and bare(made, name) == bare(plain, name),
             'exit codes %s and %s; %s' % (code, code2, [l[1:] for l in lists['errors']][:2]))
        old.gone()
        d.gone()

    def entry(d):
        return d.first('channel', 2)

    def drop(d):
        d.rec['first_pictures'].remove(entry(d))
        d.save()

    def rename(d):
        x = entry(d)
        os.rename(d.picture(x['picture'][:-4]), d.picture('%s-first-900' % d.name))
        x['picture'] = '%s-first-900.png' % d.name
        d.save()

    def change(f):
        def do(d):
            f(d, d.rec)
            d.save()
        return do
    cut = lambda d: d.replace(os.path.join('pictures', entry(d)['picture']), b'\x89PNG')
    faults = [
        ('a picture of the list is not in the folder', lambda d: os.remove(d.picture(entry(d)['picture'][:-4]))),
        ('a picture of the folder is not in the list', drop),
        ('one picture more in the folder', lambda d: link(os.path.join(d.base, 'pictures', d.old[0] + '.png'), d.picture('%s-first-%03d' % (d.name, len(d.rec['first_pictures']) + 1)))),
        ('one picture twice in the list', change(lambda d, r: r['first_pictures'].append(dict(entry(d))))),
        ('a gap in the numbers', rename),
        ('no list in the record', change(lambda d, r: r.pop('first_pictures'))),
        ('an empty list', change(lambda d, r: r.update(first_pictures=[]))),
        ('the list is no list', change(lambda d, r: r.update(first_pictures={}))),
        ('an entry without its window', change(lambda d, r: entry(d).pop('window'))),
        ('a picture named in another way', change(lambda d, r: entry(d).update(picture=d.old[0] + '.png'))),
        ('the title is that of another line', change(lambda d, r: entry(d).update(title='channel---3'))),
        ('the file of a picture is cut off', cut),
        ('two entries exchanged', change(lambda d, r: r['first_pictures'].insert(0, r['first_pictures'].pop(3)))),
        ('a window that was opened again and has no first picture', change(lambda d, r: r['read_again'].append(dict(r['read_again'][0], window='zone', tab='', row=77)))),
        ('a line of AM Air without its picture', lambda d: d.replace(d.export('AMAir'), open(os.path.join(d.at, d.export('AMAir')), 'rb').read() + b'"99","118.00000","0","X"\r\n')),
        ('a window that no open sample has', change(lambda d, r: entry(d).update(window='another')))]

    def faulty(job):
        d = FirstFolder(bundle, work)
        second = d.second()
        job[1](d)
        code, made, lists = d.make(untouched, second, older=False)
        there = os.path.exists(os.path.join(d.at, 'out', 'expected.jsonl'))
        d.gone()
        return code == 3 and there and bool(lists['errors']) and not lists['samples-not-done'], '%d errors' % len(lists['errors'])
    for (what, _), (ok, more) in zip(faults, jobs.map(faulty, faults)):
        test(what + ': an error of the sample, exit code 3; the other values are there', ok, more)

    x, y = E.FONT[0].windows['channel/']['ticks']['Work Alone']
    field = 'Channel: Work Alone'

    def turned(source, target):
        """The picture with one tick box turned over"""
        w, h, rows = E.picture(source)
        rows = [bytearray(r) for r in rows]
        on = E.tick([bytes(r) for r in rows], x, y)
        ink = [] if on else E.TICK
        for i in range(81):
            a, b = x + i % 9, y + i // 9
            rows[b][3 * a:3 * a + 3] = b'\0\0\0' if i in ink else b'\xff\xff\xff'
        write_picture(target, w, h, rows)
        return not on

    def counts(job):
        what, change, wanted = job
        d = FirstFolder(bundle, work)
        e = d.first('channel', 1)
        new = change(d, e)
        d.save()
        code, made, lists = d.make(untouched, d.second(), older=False)
        d.gone()
        got = None if made is None else made.shown(made.samples[EVERY], 'Channel', '1', field)
        return wanted(code, got, new, lists), 'exit code %d, %d errors, %d to look at%s' % (code, len(lists['errors']), len(lists['troubles']), '; '.join([''] + [l[2] for l in lists['errors'][:2]]))

    def more_pictures(d, e, after, change=True):
        p = '%s-first-%03d' % (d.name, len(d.rec['first_pictures']) + 1)
        source = d.picture(e['picture'][:-4])
        i = d.rec['first_pictures'].index(e)
        if change:
            new = turned(source, d.picture(p))
        else:
            link(source, d.picture(p))
            new = None
        d.rec['first_pictures'].append(dict(e, picture=p + '.png', after=after))
        if after != 'opened':                      # it belongs to the window of the entry in front: so that window comes last
            moved = d.rec['first_pictures'].pop(i)
            d.rec['first_pictures'].insert(len(d.rec['first_pictures']) - 1, moved)
            for k, q in enumerate(d.rec['first_pictures']):          # numbers in the order of the list
                os.rename(d.picture(q['picture'][:-4]), d.picture('tmp-%d' % k))
                q['picture'] = '%s-first-%03d.png' % (d.name, k + 1)
            for k, q in enumerate(d.rec['first_pictures']):
                os.rename(d.picture('tmp-%d' % k), d.picture(q['picture'][:-4]))
        return new

    def first_turned(d, e):
        p = d.picture(e['picture'][:-4])
        source = os.path.realpath(p)
        os.remove(p)
        return turned(source, p)

    def old_turned(d, e):
        old = d.old[d.rec['first_pictures'].index(e)]
        p = d.picture(old)
        source = os.path.realpath(p)
        os.remove(p)
        return turned(source, p)
    was = right[EVERY].shown(right[EVERY].samples[EVERY], 'Channel', '1', field)
    todo = [('the first picture shows another tick than the export: the picture counts, and the difference is listed', first_turned,
             lambda code, got, new, lists: code == 0 and got is new and new != was and [l[2] for l in lists['picture-and-rule-differ']] == [field]),
            ('a picture that is not in the list, taken later in the same window, shows another tick: it is not looked at', old_turned,
             lambda code, got, new, lists: code == 0 and got is was and new != was and not lists['picture-and-rule-differ']),
            ('a later entry of the same opened window shows another tick: the first one counts, and the other is noted', lambda d, e: more_pictures(d, e, 'tab'),
             lambda code, got, new, lists: code == 0 and got is was and new != was and len(lists['troubles']) == 1),
            ('the window was opened once more and shows another tick: no value can agree with both, an error', lambda d, e: more_pictures(d, e, 'opened'),
             lambda code, got, new, lists: code == 3 and isinstance(got, list) and got[0] == '!'),
            ('it was opened once more and shows the same: no error', lambda d, e: more_pictures(d, e, 'opened', False),
             lambda code, got, new, lists: code == 0 and got is was)]
    for (what, _, _), (ok, more) in zip(todo, jobs.map(counts, todo)):
        test(what, ok, more)


SIXTEEN = 'wanted-16-every-second'


def second_reading_tests(bundle, untouched, work, bench, jobs):
    """Every value that the table takes from a picture is read twice, and a third look decides where the two differ"""
    say()
    say('== Two readings of every value, and a third look ==')
    say('The second reading is made here from what the script reads, and then altered: one value of each kind.')
    if not E.FONT:
        E.start(E.LETTERS)
    E.shown_rules()
    d = FirstFolder(bundle, work)
    got = d.values()
    whole = d.second()
    code, right, lists = d.make(untouched, whole, older=False)
    n = len(got)
    test('a second reading of every value that says the same: the table is made', code == 0 and right.end['once'] == 0 and right.head['twice'], '%d values' % n)
    data = open(os.path.join(d.base, 'samples', EVERY + '.rdt'), 'rb').read()
    open_in(os.path.join(d.at, 'out', 'expected.jsonl'), EVERY)
    shutil.copyfile(os.path.join(d.at, 'out', 'expected.jsonl'), os.path.join(d.at, 'right.jsonl'))
    good = perfect_decoder(work, os.path.join(d.at, 'right.jsonl'))

    def check(*more):
        s = os.path.join(d.at, 'samples')
        os.makedirs(s, exist_ok=True)
        if not os.listdir(s):
            link(os.path.join(d.base, 'samples', EVERY + '.rdt'), os.path.join(s, EVERY + '.rdt'))
        r = os.path.join(d.at, 'r.txt')
        p = subprocess.run([sys.executable, '-I', '-B', CHECK, os.path.join(d.at, 'out', 'expected.jsonl'), s, bench.layout_for(good), good, r, os.path.join(d.at, 'd.tsv'), *more],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        text = open(r, encoding='utf-8').read() if os.path.exists(r) else ''
        return p.returncode, text, p.stderr
    code, text, _ = check()
    test('the check of that table with a decoder without a mistake: passed, and the report says that no value was read only once',
         code == 0 and text.rstrip().endswith('\nPASSED') and '\n0 values of pictures that were read only once\n' in text)
    code, _, lists = d.make(untouched, older=False)
    form = lists['read-by-the-script-only']
    test('no second reading: an exit code of its own, 4, and the form for the second reader has every value and gives none',
         code == 4 and {f[:2] for f in form} == set(got) and all(f[2] == '' and len(f[3]) == 64 for f in form), 'exit code %d, %d lines' % (code, len(form)))
    code, text, err = check()
    test('the check refuses that table: exit code 2, nothing decoded', code == 2 and not text and 'have no second reading' in err)
    code, text, _ = check('--unfinished')
    test('with --unfinished it goes on, but the result is not passed', code == 1 and text.rstrip().endswith('NOT PASSED') and '\n%d values of pictures that were read only once\n' % n in text)

    def pick(kind):
        return next(k for k, (v, names, width, middle) in sorted(got.items()) if kind(k[1], v, width))
    wide = lambda v, width: type(v) is str and width and E.FONT[0].width(v) > width - 12
    kinds = {
        'a text': (pick(lambda f, v, w: f == 'Channel: Channel Name'), 'another'),
        'a number': (pick(lambda f, v, w: f == 'Contact/Talk Groups: TG/DMR ID'), '12345678'),
        'a tick': (pick(lambda f, v, w: v is True), '[ ]'),
        'a tick that is not there': (pick(lambda f, v, w: v is False), '[x]'),
        'a choice': (pick(lambda f, v, w: f == 'Channel: Channel Type'), 'A+D'),
        'something in an empty box': (pick(lambda f, v, w: type(v) is str and v == ''), '0'),
        'an empty box': (pick(lambda f, v, w: type(v) is str and v == ''), '(greyed)'),
        'nothing where the window has a box': (pick(lambda f, v, w: f == 'Channel: Color Code'), '(not shown)'),
        'a friend': (pick(lambda f, v, w: f == 'line 1, Friend List: TG/DMR ID'), '1'),
        'a friend more than the script sees': (pick(lambda f, v, w: f.endswith('Friend List: No.') and v == ''), '7'),
        'a cell of a table': (pick(lambda f, v, w: f == 'line 1, Hot Key: Mode'), 'x')}

    def one(job):
        """Exit code, table, lists of a run with one value altered, and with a third look"""
        i, (key, says, third) = job
        t = FirstFolder.__new__(FirstFolder)
        t.__dict__.update(d.__dict__)
        rows = [l.split('\t') for l in open(whole, encoding='utf-8').read().split('\n') if l]
        for r in rows:
            if tuple(r[:2]) == key:
                r[2] = says
        a = t.reading('second-%d.tsv' % i, [tuple(r) for r in rows])
        more = ['--third', t.reading('third-%d.tsv' % i, [key + (third,)])] if third else []
        return t.make(untouched, a, more=more, out='out-%d' % i, older=False)
    spelled = lambda v: '(not shown)' if isinstance(v, E.NoBox) else E.spelled(v)
    todo, what = [], []
    for kind, (key, says) in kinds.items():
        todo.append((key, says, None))
        what.append((kind + ', read differently: exit code 1, and the form for a third look has just this value, without the readings',
                     lambda c, m, l, key=key: c == 1 and m is None and [r[:3] for r in l['to-read']] == [key + ('',)] and len(l['script-and-reading-differ']) == 1))
    key, says = kinds['a text']
    same = lambda m, but=None: m is not None and m.samples[EVERY]['fields'] == right.samples[EVERY]['fields'] and m.samples[EVERY]['pictured'] == right.samples[EVERY]['pictured']
    line = str(next(x for x in d.rec['first_pictures'] if x['picture'] == key[0] + '.png')['row'])
    for w, s, t, f in (
            ('the second reader leaves a line empty: exit code 4, and the form has that value', '', None,
             lambda c, m, l: c == 4 and [r[:3] for r in l['read-by-the-script-only']] == [key + ('',)]),
            ('the third look agrees with the script: the table is made, with that value', says, got[key][0], lambda c, m, l: c == 0 and same(m)),
            ('the third look agrees with the second reading: the table is made, with that value, and the rule is listed as another one', says, says,
             lambda c, m, l: c == 0 and m.shown(m.samples[EVERY], 'Channel', line, key[1]) == says and [r[2] for r in l['picture-and-rule-differ']] == [key[1]]),
            ('the third look agrees with neither: exit code 1', says, 'a third', lambda c, m, l: c == 1 and m is None),
            ('the second reader cannot read it: exit code 1, for a third look', '(unreadable)', None, lambda c, m, l: c == 1 and [r[:2] for r in l['to-read']] == [key]),
            ('the second reader cannot read it, the third look agrees with the script: the table is made', '(unreadable)', got[key][0], lambda c, m, l: c == 0 and same(m)),
            ('both readings are the same, and a third look says something else: exit code 1', got[key][0], 'a third', lambda c, m, l: c == 1 and m is None)):
        todo.append((key, s, t))
        what.append((w, f))
    for (w, f), (code, made, lists) in zip(what, jobs.map(one, enumerate(todo))):
        test(w, f(code, made, lists), 'exit code %d' % code)
    rows = [l.split('\t') for l in open(whole, encoding='utf-8').read().split('\n') if l]
    code, made, lists = d.make(untouched, d.reading('old.tsv', [tuple(r[:3]) + ('0' * 64 if tuple(r[:2]) == key else r[3],) for r in rows]), older=False)
    test('a line that was read from another picture of this name: not used, exit code 4', code == 4 and [r[1:3] for r in lists['readings-not-used']] == [key])
    code, made, lists = d.make(untouched, d.reading('more.tsv', [tuple(r) for r in rows] + [(key[0], 'Channel: No Such Field', 'x', '')]), older=False)
    test('a line that no value of the table needs: listed, and nothing else', code == 0 and same(made) and [r[1:3] for r in lists['readings-not-used']] == [(key[0], 'Channel: No Such Field')])
    d.gone()

    # a picture that the script can't read
    def painted(job):
        change, readers, third = job
        t = FirstFolder(bundle, work)
        g = E.FONT[0].windows['channel/']['boxes']['Channel Name']
        p = t.first('channel', 1)['picture'][:-4]
        os.remove(t.picture(p))
        paint(os.path.join(t.base, 'pictures', t.old[[x['picture'][:-4] for x in t.rec['first_pictures']].index(p)] + '.png'), t.picture(p), [((g[0] + g[2]) // 2, g[1] + 8)])
        k = p, 'Channel: Channel Name'
        files = [t.second({k: s}, 'reading-%d.tsv' % i) for i, s in enumerate(readers)]
        got = t.make(untouched, *files, more=['--third', t.reading('third.tsv', [k + (third,)])] if third else [], older=False)
        t.gone()
        return got[0], got[1], got[2], k
    name = right.shown(right.samples[EVERY], 'Channel', '1', 'Channel: Channel Name')
    cases = [('the script cannot read a value, the second reader can: exit code 1, for a third look', None, (name,), None, lambda c, m, l, k: c == 1 and [r[:2] for r in l['to-read']] == [k]),
             ('and the third look agrees with the second reader: the table is made, the same as before', None, (name,), name, lambda c, m, l, k: c == 0 and same(m)),
             ('and the third look says something else: exit code 1', None, (name,), 'another', lambda c, m, l, k: c == 1),
             ('neither can read it: one third look is only one reading, exit code 1', None, ('(unreadable)',), name, lambda c, m, l, k: c == 1),
             ('neither can read it, but two others can: the table is made', None, (name, name), None, lambda c, m, l, k: c == 0 and same(m)),
             ('nobody has read it but the script, which cannot: exit code 4', None, ('',), None, lambda c, m, l, k: c == 4)]
    for (w, _, _, _, f), x in zip(cases, jobs.map(painted, [c[1:4] for c in cases])):
        test(w, f(*x), 'exit code %d' % x[0])

    # texts that are wider than their place
    s = E.Sample.__new__(E.Sample)
    s.font = E.FONT[0]
    cut, fails, places = 0, [], collections.Counter()
    for (p, f), (v, names, width, middle) in got.items():
        if not wide(v, width) or middle or f in E.SEVERAL:
            continue
        i = next(i for i in range(1, len(v) + 1) if s.font.width(v[:i]) > width - 8) if s.font.width(v) > width - 8 else len(v)
        if i >= len(v):
            continue
        cut += 1
        places[f] += 1
        part = v[:i - 1].rstrip(' ')
        for r, wanted in ((part + E.CUT, True), (v[:i] + E.CUT, True), (v, True), (part, False), (part[:-1] + '~' + E.CUT, False), (v[:1] + E.CUT, len(part) < 3), (E.CUT + part, False), ('~' + part + E.CUT, False)):
            if s.says(v, r, f, width, middle) != wanted:
                fails.append((f, r == v, len(r), wanted))
    test('texts that are wider than their box: the part that is seen, with (cut) behind it, or the whole text; no other text, and no shorter part', cut and not fails,
         '%d texts in %d fields; %s' % (cut, len(places), fails[:3]))
    f = 'Alarm Setting: Analog Emergency ID'
    marked = lambda v, r: s.says(v, E.MARKS.get(r, r), f, 100, False)
    test('an empty list to choose from that is greyed out is (greyed), not (empty), and the other way round',
         marked(E.Blank(), '(greyed)') and not marked(E.Blank(), '(empty)') and marked('', '(empty)') and not marked('', '(greyed)') and not marked(E.Blank(), '(not shown)'))
    test('a place where the window has no box is (not shown), and no other place is', marked(E.NoBox('Off'), '(not shown)') and not marked(E.NoBox('Off'), 'Off')
         and not marked(E.NoBox('Off'), '(empty)') and not marked('Off', '(not shown)'))
    f, v = 'Prefabricated SMS: Content', 'one two three four'
    test('a box with several lines: (new line) between them; with other letters, or a space more in a line, it is another text',
         s.says(v, 'one two(new line)three four', f, 200, False) and s.says(v, 'one two thr(new line)ee four', f, 200, False) and not s.says(v, 'one two(new line)three  four', f, 200, False)
         and not s.says(v, 'one two(new line)three fuor', f, 200, False))
    marks = E.MARKS
    text = open(os.path.join(HERE, 'anytone-rdt-d578uv-reading.md'), encoding='utf-8').read()
    first = {g['name'] for g in E.FONT[0].windows.values()} | {'2Tone decode', 'Hot Key', 'Friend List'}
    lack = [m for m in set(marks) - {'[X]', '[]'} | {E.CUT, E.NEW_LINE} | first if '`%s`' % m not in text]
    test('the text for the second reader has every mark and every window that the form can have', not lack, ', '.join(map(str, lack)))
    test('a text that looks like a mark has a backslash in front, and is read as the text', all(E.spelled(m) == '\\' + m for m in marks))


# read by eye in enlarged pictures of first-set/main, by the section "Texts at an edge" of the reading text
AT_EDGE = (('edited-01-4', 'GPS Roaming, tab ddd.ddddd: Zone', 'vG48oHgcuOoj2(edge)'), ('random-10-59', 'GPS Roaming, tab ddd.ddddd: Zone', 'I3p#9J BJ-IRBG(edge)'),
           ('random-21-57', 'GPS Roaming, tab ddd.ddddd: Zone', 'NK#BzgPNQ-H(edge)'), ('random-01-38', 'Scan List: Priority Channel 1', 'He.gs9+Oxhowh#Q(edge)'),
           ('random-24-58', 'GPS Roaming, tab ddd.ddddd: Zone', 'GO5v5i6BYRC(cut)'), ('random-13-table-0', 'line 2, Hot Key: Call Object', '(cut)jQiXDm/+I8RkJ(edge)'),
           ('random-24-table-0', 'line 2, Hot Key: Call Object', '(edge)*V MtAOGJbK4(edge)'), ('random-02-table-0', 'line 19, Hot Key: Call Object', '/mes7T5pL-D'),
           ('random-01-table-0', 'line 18, Hot Key: Call Object', '(cut)cOz4ISVnyaq(cut)'))


def places_read(bundle, name, folder=os.path.join('first-set', 'main')):
    """A sample as the script reads it: {(picture, field): (value, width, whether the text stands in the middle)}"""
    got = {}

    class Listening(E.Sample):
        def put(self, out, where, pic, field, v, text=None, names=(), width=None, middle=False, likely=None):
            super().put(out, where, pic, field, v, text, names, width, middle, likely)
            got[pic, field] = v, width, middle
    sam = Listening(E.FONT[0], os.path.join(bundle, folder), name, older=True)
    sam.read()
    return sam, got


TOUCHING = 'wanted-08-b', 'wanted-08-b-keys-0', 'line 24, Hot Key: Call Object', '(cut)XMZeVkrRZz5/o(cut)'       # both outermost letters are whole, touch the edge, and have a dot of a cut one beside them


def touching_tests(bundle, text):
    """A letter that is whole and touches the edge, and in the same column a dot of its neighbour, which is cut: one way to write it down"""
    G = E.FONT[0].glyph
    span = {c: (min(x for x, k in enumerate(m) if any(k)), max(x for x, k in enumerate(m) if any(k))) for c, (_, _, m) in G.items()}
    alone, same, mixed, tried = collections.defaultdict(set), [], [], 0
    for c, (_, _, m) in G.items():
        alone[tuple(m[span[c][0]:span[c][1] + 1])].add(c)
    for left in (False, True):
        looks = collections.defaultdict(set)
        for a, (la, sa, ma) in G.items():
            f, t = span[a]
            for b, (lb, sb, mb) in G.items():
                at = (lb - sb if left else sa + lb) - la           # the first column of the neighbour's drawing in those of this letter
                near = [mb[x - at] if 0 <= x - at < len(mb) else b'' for x in range(f, t + 1)]
                if not any(near[0 if left else -1]):
                    continue
                tried += 1
                both = [[(i + j, min(6, i + j), min(6, i + j) - 1) if i and j else (i + j,) for i, j in zip(ma[f + i], q or bytes(len(ma[f])))] for i, q in enumerate(near)]
                looks[tuple(bytes(min(6, v[0]) for v in q) for q in both)].add(a)
                for c, (_, _, mc) in G.items():                    # a part of a third letter that looks like both together
                    w, (fc, tc) = t - f + 1, span[c]
                    part = mc[tc - w + 1:tc + 1] if left else mc[fc:fc + w]
                    if tc - fc + 1 > w and all(v in k for p, q in zip(part, both) for v, k in zip(p, q)):
                        same.append((a, b, c))
        mixed += [(k, v) for k, v in looks.items() if len(v) > 1 or alone.get(k)]
    test('a whole letter with a dot of its neighbour in the same outermost column: of %d pairs none looks like a part of a third letter, like another whole letter or like the same one alone, so the text can ask for it' % tried,
         tried > 3000 and not same and not mixed, '%s %s' % (same[:3], mixed[:1]))
    name, picture, field, way = TOUCHING
    sam, got = places_read(bundle, name, 'main')
    v, width, middle = got[picture, field]
    look = (E.first_line(sam.font, v, width - 4) or v).strip(' ')
    E.PROPOSALS.add('edge')
    right, says = sam.at_edge(look, field.split(', ', 1)[1], width, middle, picture), lambda r: sam.says(v, r, field, width, middle, picture)
    core = way[len(E.CUT):-len(E.CUT)]
    others = {'the last letter left out': E.CUT + core[:-1] + E.CUT, 'the first one left out': E.CUT + core[1:] + E.CUT, '(edge) on the right': E.CUT + core + E.EDGE,
              '(edge) on the left': E.EDGE + core + E.CUT, 'no mark on the right': E.CUT + core, 'no mark on the left': core + E.CUT,
              'a part of the next letter written': E.CUT + core + 'j' + E.CUT, 'another last letter': E.CUT + core[:-1] + 'a' + E.CUT}
    taken = [k for k, r in others.items() if says(r)]
    E.PROPOSALS.clear()
    test('%s, %s, both sides: just one way is right, and %d others are a difference' % (picture, field, len(others)), right == {way} and not taken, '%d ways; %s' % (len(right), taken))
    test('the text for the readers has an example of it for the right side and one for the left', all(any(l.startswith('|') and l.endswith('| `%s` |' % r) and 'one more dot' in l for l in text.split('\n'))
         for r in ('Kilo Bravo 7(cut)', '(cut)lo Bravo 77')))


def edge_tests(bundle, untouched, work, bench, jobs):
    """The proposals: off unless they are given, and what the mark (edge) says and doesn't say"""
    say()
    say('== Proposals that no plan has: off unless they are given ==')
    if not E.FONT:
        E.start(E.LETTERS)
    text = open(os.path.join(HERE, 'anytone-rdt-d578uv-reading.md'), encoding='utf-8').read()
    test('the text for the readers has the mark, and says that it holds only if the form does', '`%s`' % E.EDGE in text and '`# with (edge)`' in text)
    touching_tests(bundle, text)
    E.PROPOSALS.clear()
    fails, tried, marked, ends = [], collections.Counter(), collections.Counter(), {}
    by_eye = {(p, f): r for p, f, r in AT_EDGE}
    seen = {}
    other = 'ABCDEFGHKMNabdehknopqsuvxyz0123456789'
    for name in sorted({p.rsplit('-', 1)[0].removesuffix('-table') for p, _, _ in AT_EDGE}):
        sam, got = places_read(bundle, name)
        for (p, f), (v, width, middle) in got.items():
            g = f.split(', ', 1)[1] if f.startswith('line ') else f
            if type(v) is not str or not width or g in E.SEVERAL or not v.strip(' ') or not middle and g not in sam.font.box_of:
                continue
            look = (E.first_line(sam.font, v, width - 4) or v if middle else v).strip(' ')
            if any(c != ' ' and c not in sam.font.glyph for c in look) or sam.font.width(look) < width - 40:
                continue
            E.PROPOSALS.add('edge')
            says = lambda r: sam.says(v, r, f, width, middle, p)
            right = sam.at_edge(look, g, width, middle, p)
            if (p, f) in by_eye:
                seen[p, f] = says(by_eye[p, f])
            if not right:
                fails.append((p, f, 'no way to write it down'))
            for r in right:
                a = next((m for m in (E.CUT, E.EDGE) if r.startswith(m)), '')
                b = next((m for m in (E.CUT, E.EDGE) if r.endswith(m)), '')
                core = r[len(a):len(r) - len(b)]
                marked[a, b] += 1
                if not says(r) or core not in look:
                    fails.append((p, f, 'right'))
                next_to = lambda c: other[(other.find(c) + 1) % len(other)]
                for what, x in (('another last letter', core[:-1] + next_to(core[-1])), ('another first letter', next_to(core[0]) + core[1:]),
                                ('another letter inside', core[:len(core) // 2] + next_to(core[len(core) // 2]) + core[len(core) // 2 + 1:]),
                                ('one letter less inside', core[:len(core) // 2] + core[len(core) // 2 + 1:]), ('a letter more at the end', core + '8'),
                                ('a letter more in front', '8' + core), ('two letters less at the end', core[:-2]), ('two letters less in front', core[2:]),
                                ('another text', core[::-1])):
                    for c, d in {(a, b), (a, E.CUT), (a, E.EDGE), (a, '')}:
                        if x.strip(' ') and x != core and x not in look or what.startswith('two'):
                            tried[what] += 1
                            if says(c + x + d):
                                fails.append((p, f, what))
                # a letter less that is seen whole, with a column between it and the edge or not
                if core[:-1].strip(' ') and not any(q.endswith(core[:-1].rstrip(' ') + b) for q in right):
                    tried['one letter less at the end'] += 1
                    if says(a + core[:-1].rstrip(' ') + b):
                        fails.append((p, f, 'one letter less at the end'))
            E.PROPOSALS.clear()
            if any(sam.says(v, r, f, width, middle, p) for r in right if E.EDGE in r):
                fails.append((p, f, 'taken without the proposal'))
            if (p, f) == ('edited-01-4', AT_EDGE[0][1]):
                E.PROPOSALS.add('edge')
                same = lambda t, r: sam.says(t, r, f, width, middle, p)
                r = by_eye[p, f]
                core = r[:-len(E.EDGE)]
                ends = {'goes on': same(v, r), 'ends': same(core, r), 'goes on with others': same(core + 'WW', r), 'another last letter': not same(core[:-1] + '3', r),
                        'and goes on': not same(core[:-1] + '3Y3', r), 'said to end, but it goes on': not same(v, core), 'said to be cut there': not same(core, core + E.CUT)}
                E.PROPOSALS.clear()
    test('%d places read by eye, by the new section: the same as the text' % len(by_eye), len(seen) == len(by_eye) and all(seen.values()), ', '.join(k[0] for k, ok in seen.items() if not ok))
    test('a text whose last seen letter touches the edge: (edge) is right if it ends there and if it goes on; another last letter is a difference in both cases', ends and all(ends.values()),
         ', '.join(k for k, ok in ends.items() if not ok))
    test('every text near an edge in the same samples: at least one way to write it down; other letters, more or fewer letters and another text are a difference; and without the proposal the mark is one',
         not fails and len(tried) == 10, '%s; %s' % (', '.join('%s: %d' % x for x in sorted(tried.items())), fails[:5]))
    say('    %d ways with the mark on the right side, %d on the left, %d with (cut) on a side' % (
        sum(n for (_, b), n in marked.items() if b == E.EDGE), sum(n for (a, _), n in marked.items() if a == E.EDGE), sum(n for k, n in marked.items() if E.CUT in k)))

    d = FirstFolder(bundle, work)
    whole = d.second()
    data = os.path.join(d.base, 'samples', EVERY + '.rdt')
    code, plain, _ = d.make(untouched, whole, older=False)
    shutil.copyfile(os.path.join(d.at, 'out', 'expected.jsonl'), os.path.join(d.at, 'plain.jsonl'))
    open_in(os.path.join(d.at, 'plain.jsonl'), EVERY)
    good = perfect_decoder(work, os.path.join(d.at, 'plain.jsonl'))
    code, made, lists = d.make(untouched, whole, more=['--proposal', 'edge', '--proposal', 'underscore', '--proposal', 'missing-member'], older=False)
    open_in(os.path.join(d.at, 'out', 'expected.jsonl'), EVERY)
    os.makedirs(os.path.join(d.at, 'samples'))
    link(data, os.path.join(d.at, 'samples', EVERY + '.rdt'))

    def check(*more):
        for f in ('r.txt', 'd.tsv'):
            if os.path.exists(os.path.join(d.at, f)):
                os.remove(os.path.join(d.at, f))
        p = subprocess.run([sys.executable, '-I', '-B', CHECK, os.path.join(d.at, 'out', 'expected.jsonl'), os.path.join(d.at, 'samples'), bench.layout_for(good), good,
                            os.path.join(d.at, 'r.txt'), os.path.join(d.at, 'd.tsv'), *more], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        there = os.path.join(d.at, 'r.txt')
        return p.returncode, open(there, encoding='utf-8').read() if os.path.exists(there) else '', p.stderr
    test('a table made with all three: the table names them, and a sample that none of them concerns has the same values', code == 0 and made is not None and plain.head['proposals'] == []
         and made.head['proposals'] == sorted(E.PROPOSED) and all(made.samples[EVERY][k] == plain.samples[EVERY][k] for k in ('fields', 'pictured', 'lines', 'members')))
    code, report, error = check()
    test('the check refuses it: exit code 2, nothing decoded', code == 2 and not report and 'proposals that no plan has' in error)
    code, report, _ = check('--proposals')
    test('told so, it goes on, and the report says it at the beginning, with a number for each, and in its last line', code == 0 and 'THE TABLE WAS MADE WITH PROPOSALS THAT NO PLAN HAS' in report
         and all('  %s: 0 values rest on it' % w in report for w in E.PROPOSED) and report.rstrip().endswith('\nPASSED, WITH PROPOSALS THAT NO PLAN HAS'))
    code, _, _ = d.make(untouched, whole, more=['--proposal', 'something'], older=False)
    test('another word is refused', code == 2)
    form = d.make(untouched, more=['--proposal', 'edge'], older=False)[2]['read-by-the-script-only']
    test('the form says that the mark holds, and only then', form[0] == ('# with (edge)',) and d.make(untouched, older=False)[2]['read-by-the-script-only'][0] != form[0])
    d.gone()

    # open samples of the third set: the readings that its check had
    if not os.path.isdir(os.path.join(bundle, 'third-set')):
        say('    The third set is not in this bundle.')
        return
    known = os.path.join(bundle, 'third-set-check', 'main')

    def third(job):
        name, words = job
        with tempfile.TemporaryDirectory(dir=work) as out:
            a = subprocess.run([sys.executable, '-I', '-B', EXPECT, 'table', os.path.join(bundle, 'third-set', 'main'), out, '--untouched', untouched, '--build', 'main', '--only', name, '--count', '1',
                                '--jobs', '1', '--reading', os.path.join(known, 'second-reading.tsv'), '--third', os.path.join(known, 'third-look.tsv')] + [x for w in words for x in ('--proposal', w)],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            t = Table(os.path.join(out, 'expected.jsonl'), {name})
            return a.returncode, t.samples[name]
    icons, group = ('third-random-05', 'third-random-17'), 'third-edited-05'
    todo = [(n, w) for n in icons for w in ((), ('underscore',))] + [(group, ()), (group, ('missing-member',))]
    got = dict(zip(todo, jobs.map(third, todo)))
    icon = 'APRS: APRS Map Icon'
    but = lambda a, b, k: {q: v for q, v in a.items() if q not in k} == {q: v for q, v in b.items() if q not in k}
    test('APRS Map Icon with nothing but _ in the export: without the word the picture alone counts, an empty box; with it the value of the export, listed as one that rests on the proposal; no other value changes',
         all(got[n, ()][1]['fields'][icon] == '' and got[n, ()][1]['proposed'] == [] and got[n, ('underscore',)][1]['fields'][icon] == '_'
             and [q[::2] for q in got[n, ('underscore',)][1]['proposed']] == [['underscore', icon]] and but(got[n, ()][1]['fields'], got[n, ('underscore',)][1]['fields'], {icon})
             and but(got[n, ()][1], got[n, ('underscore',)][1], {'fields', 'proposed'}) for n in icons))
    a, b = got[group, ()][1], got[group, ('missing-member',)][1]
    test('a group whose only member is gone: without the word nothing tells which member it has; with it one that is missing; nothing else changes',
         b['proposed'] == [['missing-member', '', 'ReceiveGroupCallList, line 2: members']] and a['members'] != b['members'] and but(a, b, {'members', 'proposed'}))


ALONE = set()                           # files of this run


def opened_zones(t, x):
    """As if a picture had shown every zone whose B Channel is none of its members: with the first member, as all such pictures have it. Then the table
    has a source for this box, and what a test alters is all that keeps the sample from passing. Returns the lines of these zones."""
    done, channels = [], t.rows[x['exports']['Channel']] if 'Channel' in x['exports'] else []
    for r in t.rows[x['exports']['Zone']] if 'Zone' in x['exports'] else []:
        if t.shown(x, 'Zone', r[0], 'Zone: B Channel') == ['!', E.NO_MEMBER]:
            first = r[2].split('|')[0]
            t.set_shown(x, 'Zone', r[0], 'Zone: B Channel', {'text': first, 'lines': [int(c[0]) for c in channels if c[1] == first] if first else []})
            done.append(r[0])
    return done


def answer_of(at, made, name):
    """The table of one sample in which those zones count as opened, as a file for the decoder that gives the right answer"""
    path = os.path.join(at, 'opened-zones.jsonl')
    opened_zones(made, made.samples[name])
    made.write(path, made.samples[name])
    return path


def open_in(path, name):
    """The same in the file of a table with one sample, which stays what it is otherwise"""
    t = Table(path, {name})
    opened_zones(t, t.samples[name])
    t.write(path, t.samples[name], is_open=t.head['open'], older=t.head['older'])


def altered_run(bench, work, target, samples, name, change, more=()):
    """The check of one sample of a table, after change(table, sample), with a decoder that gives the right answer for the table as it was.
    The zones whose B Channel has no source count as opened, see above. Exit code, wrong values, report"""
    alone = os.path.join(target, 'only-%s.jsonl' % name)            # so that the decoder doesn't have to read the lines of all samples
    t = Table(alone if alone in ALONE else os.path.join(target, 'expected.jsonl'), {name})
    if alone not in ALONE:
        opened_zones(t, t.samples[name])
        t.write(alone, t.samples[name])
        ALONE.add(alone)
    decoder = perfect_decoder(work, alone)
    x = copy.deepcopy(t.samples[name])
    change(t, x)
    with open(os.path.join(samples, name + '.rdt'), 'rb') as f:
        return bench.run(t, x, f.read(), decoder, strict=True, more=more)


AROUND = 'Channel: Talk Around(Simplex)'


def three_tables(bench, work, target, samples, boxes, long):
    """The three tables that the third plan adds to those with which the checker has to fail. boxes, long: names of samples."""
    done = {'On': 0, 'Off': 0}
    for name in boxes:
        t = Table(os.path.join(target, 'expected.jsonl'), {name})
        x = t.samples[name]
        rows = {r[0]: r for r in t.rows[x['exports']['Channel']]}
        for reverse in ('On', 'Off'):
            seen = [k for k, v in x['pictured'].get('Channel', {}).items() if AROUND in v and k in rows and (rows[k][25] in ('On', '1')) == (reverse == 'On')]
            seen.sort(key=lambda k: rows[k][31] not in ('On', '1'))             # those with Talk Around On first
            if not seen or done[reverse]:
                continue
            k = seen[0]
            v = t.shown(x, 'Channel', k, AROUND)
            before = altered_run(bench, work, target, samples, name, lambda t, x: None)
            code, wrong, report = altered_run(bench, work, target, samples, name, lambda t, x: t.set_shown(x, 'Channel', k, AROUND, not v))
            more = [w for w in wrong or () if w not in before[1]]
            test('one box of Talk Around(Simplex) turned over in a channel with Reverse %s (%s, line %s): not passed, and that box is named' % (reverse, name, k),
                 code == 1 and more == [(AROUND, 'line ' + k, 'another value')] and report.rstrip().endswith('NOT PASSED'), 'exit code %d, before %d' % (code, before[0]))
            done[reverse] += 1
    if boxes:
        test('there was a channel of both kinds', done == {'On': 1, 'Off': 1})
    for name in long:
        place = []

        def digit(t, x):
            rows = [list(r) if i >= len(t.rows[x['exports']['DigitalContactList']]) - 1000 else r for i, r in enumerate(t.rows[x['exports']['DigitalContactList']])]
            r = rows[-321]
            r[1] = r[1][:-1] + str((int(r[1][-1]) + 1) % 10)
            place.append('line ' + r[0])
            t.set_rows(x, 'exports', 'DigitalContactList', rows)
        code, wrong, report = altered_run(bench, work, target, samples, name, digit)
        test('one digit of one DMR ID changed in the last thousand lines of a long list (%s): not passed, and that line is named' % name,
             code == 1 and {(w[0], w[1]) for w in wrong} == {('DigitalContactList, column 1', place[0]), ('Digital Contact List 1: TG/DMR ID', place[0])} and report.rstrip().endswith('NOT PASSED'),
             'exit code %d, %d wrong values' % (code, len(wrong or ())))


def talk_around_tests(bundle, work):
    say()
    say('== Talk Around(Simplex), by the table of the third plan ==')
    ticked, total = {('On', 'Off')}, collections.Counter()
    for name in ('added-tick-main', 'added-tick-second', 'added-tick-control', 'added-wanted3-main'):
        path, wrong, n = os.path.join(work, name, 'expected.jsonl'), 0, collections.Counter()
        head, samples, _, where = C.table_lines(path)
        for l in samples:
            x = json.loads(l)
            rows = C.Rows(path, where)
            channels = rows[x['exports']['Channel']]
            window = C.Window(x, 'Channel', rows)
            for i, r in enumerate(channels):
                w, cases = window.line(int(r[0]), i, r)
                pair = tuple('On' if c in ('On', '1') else 'Off' for c in (r[31], r[25]))
                if r[0] in ('4001', '4002'):                 # Channel VFO A and B: the same rule, shown by pictures of their own
                    n['VFO' if AROUND in cases else 'VFO seen', pair] += 1
                    wrong += w[AROUND] is not (pair in ticked) or cases.get(AROUND, E.VFO_RULE) != E.VFO_RULE
                    continue
                n['seen' if AROUND not in cases else 'told', pair] += 1
                wrong += w[AROUND] is not (pair in ticked) or AROUND in cases and 'Talk Around(Simplex) %s, Reverse %s' % pair not in cases[AROUND]
        total += n
        test('%s: every box is expected as that table says, and those without a picture are listed as told by this rule, lines 4001 and 4002 by themselves' % name, not wrong and n,
             ', '.join('%s %s/%s: %d' % (k, *p, v) for (k, p), v in sorted(n.items())))
    test('all four pairs of cells have pictures', all(total['seen', (a, b)] for a in ('On', 'Off') for b in ('On', 'Off')))


WITHOUT = ('text-contact-Name-empty', 'wanted-08-e')         # open samples with channels that have no contact


def copied_tests(bundle, work):
    say()
    say('== Records that were copied and inserted ==')
    target = os.path.join(work, 'main')
    names = [n for n in E.sample_names(os.path.join(bundle, 'main')) if n.startswith(('edit-channel-copy', 'edit-contact-copy')) or n in WITHOUT]
    differ = [l.split('\t')[:4] for l in open(os.path.join(target, 'differences.tsv'), encoding='utf-8').read().split('\n')[1:] if l]
    t = Table(os.path.join(target, 'expected.jsonl'), set(names))
    lost, whole = [], 0
    for n in names:
        rows = t.rows[t.samples[n]['exports']['Channel']]
        whole += rows == E.export(os.path.join(bundle, 'main', 'exports', n, 'Channel.CSV'))[1] \
            and t.rows[t.samples[n]['exports']['ContactTalkGroups']] == E.export(os.path.join(bundle, 'main', 'exports', n, 'ContactTalkGroups.CSV'))[1]
        lost += [n for r in rows if r[9] == '']
    test('%d samples: every cell is expected as the export has it' % len(names), names and whole == len(names))
    test('channels without a contact are among them, and that is expected', set(lost) == set(WITHOUT), '%d channels in %d samples' % (len(lost), len(set(lost))))
    x = t.samples['wanted-08-e']
    row = next(r for r in t.rows[x['exports']['Channel']] if r[9] == '' and int(r[0]) < 4)
    test('one of them was opened again, wanted-08-e, line %s: its button is empty in the picture' % row[0], button(bundle, 'main', 'wanted-08-e', int(row[0])) == '')
    say('  Channels that lost their contact because another one was inserted in front of it are in the rehearsal, see there.')
    compared = [l.split('\t') for l in open(os.path.join(target, 'compared-with-pictures.tsv'), encoding='utf-8').read().split('\n') if l.startswith('Channel: Contact\t')]
    test('the button beside Contact in the window shows what the export has, or nothing', compared and not int(compared[0][3]), '%s pictures of the main build' % compared[0][2])
    for f, what in sorted({(d[1], d[3]) for d in differ if d[0] in names}):
        say('    decoder and CPS differ: %s: %s' % (f, what))


def button(bundle, folder, name, line):
    """What the button beside Contact shows"""
    if not E.FONT:
        E.start(E.LETTERS)
    sam = E.Sample(E.FONT[0], os.path.join(bundle, folder), name, older=True)
    sam.read()
    pic = sam.pictures['channel/', line]
    return next(v for p, v, _ in sam.buttons if p == pic)


def one_bad_sample_tests(bundle, untouched, work, bench):
    """What is wrong with one sample or one value stops nothing else, and is never passed"""
    say()
    say('== One bad sample among good ones ==')
    names = ['text-am-Name-less', RICH, 'text-contact-Name-empty']         # the script reads all of their pictures, and each value has a source but for B Channel
    target = os.path.join(work, 'main', 'expected.jsonl')
    t = Table(target, set(names))
    bad = names[1]
    base = {n: open(os.path.join(bundle, 'main', 'samples', n + '.rdt'), 'rb').read() for n in names}
    target = os.path.join(work, 'three.jsonl')                # only these three, for the decoder without a mistake
    as_made = copy.deepcopy(t.samples)
    for n in names:
        opened_zones(t, t.samples[n])
    t.write(target, [t.samples[n] for n in names])

    def run(change=None, decoder='', more=(), **end):
        xs = [copy.deepcopy(t.samples[n]) for n in names]
        if change:
            xs[1] = change(xs[1]) or xs[1]
        p = perfect_decoder(work, target, 'if name == %r:\n    %s' % (bad, decoder) if decoder else '')
        got = bench.run(t, xs, None, p, strict=True, files={n + '.rdt': b for n, b in base.items()}, more=more, **end)
        os.remove(p)
        return got
    code, wrong, report = run()
    test('three samples and a decoder without a mistake: passed', code == 0 and report.rstrip().endswith('\nPASSED'), '; '.join(map(str, (wrong or [])[:3])))
    field = next(f for f, v in sorted(t.samples[bad]['fields'].items()) if isinstance(v, str) and v)

    def value(v):
        return lambda x: x['fields'].update({field: v})
    for what, change, decoder, more, end in (
            ('the table has no values for it', lambda x: {'sample': x['sample'], 'failed': 'x', 'errors': []}, '', (), {}),
            ('the table names an error of it', lambda x: x.update(errors=[['here', 'something']]), '', (), {}),
            ('one of its values has no source and no reason', value(['!', 'a case']), '', (), {}),
            ('one of its values is not read, and the check goes on by --unfinished', value(['?', 'a picture']), '', ('--unfinished',), {'unread': 1}),
            ('one of its values has a form that no table has', value(['x', 'y']), '', (), {}),
            ('one of its values is another one', value('not this'), '', (), {}),
            ('the decoder ends with an error', None, 'sys.exit(5)', (), {}),
            ('the decoder is killed', None, 'os.kill(os.getpid(), 9)', (), {}),
            ('the process of the check is killed', None, 'os.kill(os.getppid(), 9)', (), {}),
            ('the output is cut off', None, 'open(out, "w").write("{\\"file\\": {}, "); sys.exit(0)', (), {}),
            ('a list of the output has another form', None, 'd["lists"]["Zone"] = {"lines": [7, None, {}, {"line": "1"}]}', (), {}),
            ('a line of the output has another form', None, 'd["lists"]["RadioIDList"] = {"lines": [{"line": 1, "export": 3, "fields": []}]}', (), {})):
        code, wrong, report = run(change, decoder, more, **end)
        test(what + ': not passed, and the two others are compared', code == 1 and report.rstrip().endswith('NOT PASSED') and '\n3 samples, in 2 of them every value is right, was read and has a source\n' in report,
             'exit code %d' % code)
    x = copy.deepcopy(t.samples[names[0]])
    x['fields'][next(f for f, v in sorted(x['fields'].items()) if isinstance(v, str) and v)] = ['!', 'a case']
    p = perfect_decoder(work, target)
    rdt = base[names[0] + '.rdt'] if names[0] + '.rdt' in base else base[names[0]]
    code, _, report = bench.run(t, x, rdt, p)
    test('a value with no source in an open sample from before the third plan: passed, as the first plan says, and it is listed with its number', code == 0
         and '\n1 values with no source and no reason of the plan\n' in report and '\n    %s: 1\n' % names[0] in report and report.rstrip().endswith('\nPASSED'), 'exit code %d' % code)
    code, _, report = bench.run(t, x, rdt, p, strict=True)
    test('the same in a sample that has to meet the third plan: not passed', code == 1 and report.rstrip().endswith('NOT PASSED'), 'exit code %d' % code)
    code, _, report = bench.run(t, t.samples[names[0]], rdt, p, strict=True, lines=lambda l: [l[0].replace('"twice": true', '"twice": false').replace('"twice":true', '"twice":false')] + l[1:])
    test('a table that does not say how often its pictures were read is refused', code == 2 and not report)
    os.remove(p)
    r = C.Result('x')
    r.good('a field', 'one', 'a rule')
    r.good('a field', 'two', None, False)
    test('a value of the window of a Channel VFO does not help a field to its two different values', len(r.values['a field']) == 1 and r.compared['a field'] == 2)
    with tempfile.TemporaryDirectory(dir=work) as d:
        for k in ('exports', 'records', 'pictures'):
            os.mkdir(os.path.join(d, k))
        for n in names:
            link(os.path.join(bundle, 'main', 'exports', n), os.path.join(d, 'exports', n))
            if n != bad:
                link(os.path.join(bundle, 'main', 'records', n + '.json'), os.path.join(d, 'records', n + '.json'))
        for p in os.listdir(os.path.join(bundle, 'main', 'pictures')):
            if p.startswith(tuple(names)):
                link(os.path.join(bundle, 'main', 'pictures', p), os.path.join(d, 'pictures', p))
        with open(os.path.join(d, 'records', bad + '.json'), 'w') as f:
            f.write('{"id": ')
        out = os.path.join(d, 'out')
        p = subprocess.run([sys.executable, '-I', '-B', EXPECT, 'table', d, out, '--untouched', untouched, '--count', '3', '--older'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        made = Table(os.path.join(out, 'expected.jsonl'), set(names))
        bare = lambda x: {k: v for k, v in x.items()}
        test('the record of one is no JSON: the table is made with the two others, exit code 3', p.returncode == 3 and 'failed' in made.samples[bad]
             and all(bare(made.samples[n]) == bare(as_made[n]) for n in names if n != bad))
        good = perfect_decoder(work, target)
        s = os.path.join(d, 'samples')
        os.mkdir(s)
        for n in names:
            link(os.path.join(bundle, 'main', 'samples', n + '.rdt'), os.path.join(s, n + '.rdt'))
        q = check_set(bench, out, s, good, [])
        report = open(os.path.join(out, 'report.txt'), encoding='utf-8').read()
        test('and the check with that table: not passed, two of three samples right', q.returncode == 1 and '\n3 samples, in 2 of them every value is right, was read and has a source\n' in report and report.rstrip().endswith('NOT PASSED'))
        os.remove(good)

    def end(i):
        if i == 7:
            os._exit(9)
        return i * i
    for what, how in (('table', lambda: [None if isinstance(x, dict) else x for x in E.spread(end, list(range(30)))]),
                      ('check', lambda: check_spread(end, work))):
        got = how()
        test('a process of the %s ends in the middle of its work: only that sample is without a result' % what, got == [None if i == 7 else i * i for i in range(30)])


def check_spread(job, work):
    with tempfile.TemporaryDirectory(dir=work) as d:
        return list(C.spread(job, list(range(30)), [], d, lambda: None, ()))


def long_tests(bundle, untouched, work, bench):
    """Digital Contact Lists up to 500,000 lines"""
    say()
    say('== Long lists ==')
    say('The decoder of the bundle does not know all of them. So the answer without a mistake, made from the table, is given for each file; the check gets it as it gets every other one.')
    for name, folder in (('added-long-main', 'long'), ('added-wanted3-main', 'wanted3')):
        target, samples = os.path.join(work, name), os.path.join(bundle, 'added-' + folder, 'main', 'samples')
        t = os.path.join(target, 'expected.jsonl')
        head, lines, _, where = C.table_lines(t)
        xs = [json.loads(l) for l in lines]
        size = lambda x: where[x['exports']['DigitalContactList']][1]
        rows = C.Rows(t, where)
        whole, n, gaps = 0, 0, []
        for x in xs:
            if size(x) < C.HEAVY // 4:
                continue
            n += 1
            L = rows[x['exports']['DigitalContactList']]
            whole += L == E.export(os.path.join(bundle, 'added-' + folder, 'main', 'exports', x['sample'], 'DigitalContactList.CSV'))[1]
            if int(L[-1][0]) != len(L):
                gaps.append(x['sample'])
        test('%s: %d long lists, every line and every cell of the export is in the table' % (name, n), n and whole == n, 'lines without a contact in %s' % (', '.join(gaps) or 'none'))
        decoder = perfect_decoder(work, t)
        begun = time.monotonic()
        p = subprocess.Popen([sys.executable, '-I', '-B', CHECK, t, samples, bench.layout_for(decoder), decoder, os.path.join(target, 'right-report.txt'),
                              os.path.join(target, 'right-differences.tsv'), '--older', '--open'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        said, error = p.communicate()
        most = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024
        compared = next((l for l in said.split('\n') if 'values compared' in l), error[-200:])
        test('%s: the check passes with the right answers, %s' % (name, compared), p.returncode == 0)
        say('    %d seconds; the largest process of this test so far had %d MB, so the check and the decoder have less than %d MB together' % (time.monotonic() - begun, most, 2 * most + 200))
        test('less than 6 GB', 2 * most + 200 < 6000)
        if folder == 'long':
            inside = [x['sample'] for x in xs if x['sample'].endswith(('-edited', '-filled'))]
            three_tables(bench, work, target, samples, [], inside + ['long-500000'])
            name = inside[0]
            long_changes(bench, work, target, samples, name)
        else:
            far = [(x['sample'], int(f[0])) for x in xs for f in x['friends'] if size(x) > C.HEAVY and f[0].isdigit()]
            test('friends in far lines of long lists, read from their pictures', max(l for _, l in far) > 100000, '%d friends in %d samples, up to line %d' % (len(far), len({s for s, _ in far}), max(l for _, l in far)))
            boxes = [x['sample'] for x in xs if size(x) < C.HEAVY]
            three_tables(bench, work, target, samples, boxes, [])
            name = far[0][0]
            other_friend(bench, work, target, samples, name)
        os.remove(decoder)


# ---------------------------------------------------------------- the rehearsal of the third set

REHEARSAL = os.path.join('added-rehearsal3', 'main')
R3 = 'rehearsal3-'
BEHIND = 'All Call, and a line in front is missing'


def second_of(base, names, path):
    """A second reading of every value of these samples, made from what the script reads: it tests the way, not the reading."""
    if not E.FONT:
        E.start(E.LETTERS)
    got = {}

    class Listening(E.Sample):
        def put(self, out, where, pic, field, v, *more, **named):
            super().put(out, where, pic, field, v, *more, **named)
            got[pic, field] = v
    for n in names:
        Listening(E.FONT[0], base, n).read()
    with open(path, 'w', encoding='utf-8') as f:
        for (p, field), v in sorted(got.items()):
            t = '' if isinstance(v, E.Unread) else '(not shown)' if isinstance(v, E.NoBox) else E.spelled(v)
            f.write('\t'.join((p, field, t, C.sha(os.path.join(base, 'pictures', p + '.png')))) + '\n')
    return got


def rehearsal_set(bundle, build, target, untouched, bench):
    """As the third set: without --older and --open; first without a second reading, then with one."""
    base = os.path.join(bundle, REHEARSAL)
    names = sorted(n[:-5] for n in os.listdir(os.path.join(base, 'records')) if n.startswith(R3))
    make = lambda *extra: subprocess.run([sys.executable, '-I', '-B', EXPECT, 'table', base, target, '--untouched', untouched, '--build', build, '--jobs', '2', '--count', str(len(names)), *extra],
                                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    a = make()
    form = [tuple(l.split('\t')) for l in open(os.path.join(target, 'read-by-the-script-only.tsv'), encoding='utf-8').read().split('\n')[1:] if l]
    second = os.path.join(target, 'second.tsv')
    got = second_of(base, names, second)
    first = 'strict', a.returncode, form, got
    a = make('--reading', second)
    if a.returncode:
        return REHEARSAL, None, a.stdout[-1000:] + a.stderr[-1000:], None
    b = check_set(bench, target, os.path.join(base, 'samples'), bench.decoder, ['--strict'])
    return REHEARSAL, b.returncode, b.stderr[-2000:], first


SECOND_PAGE = 'next page'
DECODE = '2Tone decode'


class Rehearsed(FirstFolder):
    """A sample of the rehearsal whose list first_pictures can be made anew"""

    def __init__(self, bundle, work, name):
        Folder.__init__(self, bundle, work, name, REHEARSAL)
        self.rec = json.load(open(os.path.join(self.base, 'records', name + '.json'), encoding='utf-8'))

    def relist(self, entries):
        """entries: [(entry, file)]; the pictures get their names and numbers in this order"""
        for q in self.rec['first_pictures']:
            os.remove(self.picture(q['picture'][:-4]))
        self.rec['first_pictures'] = []
        for i, (q, source) in enumerate(entries):
            name = '%s-first-%03d' % (self.name, i + 1)
            self.rec['first_pictures'].append(dict(q, picture=name + '.png'))
            link(source, self.picture(name))
        self.save()

    def pages(self, second=True, source=None):
        """2Tone, Decode with the second page as a first picture right behind the first one, or without it. source: another file as that page"""
        entries, page = [], os.path.join(self.base, 'pictures', self.name + '-2tone-decode-1.png')
        for q in self.rec['first_pictures']:
            file = os.path.realpath(self.picture(q['picture'][:-4]))
            if (q['window'], q['tab'], q['after']) == ('2tone', '2tone-decode', SECOND_PAGE):
                page = file
            else:
                entries.append((q, file))
        k = next(i for i, (q, _) in enumerate(entries) if (q['window'], q['tab']) == ('2tone', '2tone-decode'))
        self.first_page, self.second_page = entries[k][1], page
        if second:
            entries.insert(k + 1, (dict(entries[k][0], after=SECOND_PAGE), source or page))
            self.page = '%s-first-%03d' % (self.name, k + 2)
        self.relist(entries)

    def lines_set(self):
        return {c[0] for s in self.rec['steps'] if s['step'][:2] == ['table', '2tone-decode'] for c in s['cells']}


def next_page_tests(bundle, untouched, work, bench, jobs):
    """The second page of a long table is a first picture too: copies of samples of the rehearsal, with that page and without it"""
    say()
    say('== The next page of a table ==')
    if not E.FONT:
        E.start(E.LETTERS)
    E.shown_rules()
    base = os.path.join(bundle, REHEARSAL)
    records = {n[:-5]: json.load(open(os.path.join(base, 'records', n), encoding='utf-8')) for n in sorted(os.listdir(os.path.join(base, 'records'))) if n.startswith(R3)}
    names = [n for n, r in records.items() if any(q['tab'] == '2tone-decode' for q in r['first_pictures'])]
    data = {n: open(os.path.join(base, 'samples', n + '.rdt'), 'rb').read() for n in names}
    main = min(n for n in names if 'edited' in n)
    other = next(n for n in names if n != main)

    def built(job):
        """The table of a copy, and the check of it with the answer that has no mistake, or with another one"""
        name, change, more = job
        d = Rehearsed(bundle, work, name)
        change(d)
        code, made, lists = d.make(untouched, d.second(), older=False)
        got = {'code': code, 'made': made, 'lists': lists, 'set': d.lines_set(), 'page': getattr(d, 'page', None)}
        if made:
            answer = answer_of(d.at, made, name)
            for what, (altered, extra) in {'right': (None, ''), **more}.items():
                x = copy.deepcopy(made.samples[name])
                if altered:
                    altered(made, x)
                p = perfect_decoder(d.at, answer, extra)
                got[what] = bench.run(made, x, data[name], p, strict=True)
        d.gone()
        return got
    lines = lambda g, n: {int(k): v for k, v in g['made'].samples[n]['lines'][DECODE].items()} if g['made'] else {}
    hidden = lambda g, n: {int(k) for k in g['made'].samples[n]['hidden'].get(DECODE, ())} if g['made'] else None
    H = DECODE + ': place: ' + E.HIDDEN
    clean = lambda g: g['code'] == 0 and not any(g['lists'][q] for q in ('errors', 'troubles', 'unread'))
    row = "q = d['tables' if '2Tone decode' in d['tables'] else 'lists']['2Tone decode']; "
    given = row + "q['lines'] = sorted(list(q['lines']) + [{'line': 14, 'fields': {}}], key=lambda l: l['line'])"
    missing = row + "q['lines'] = [l for l in q['lines'] if l['line'] != 14]"
    todo = [(n, lambda d: d.pages(), {'gone': (None, missing)} if n == main else {}) for n in names] + [(n, lambda d: d.pages(False), {'given': (None, given)} if n == main else {}) for n in names]
    got = list(jobs.map(built, todo))
    full, bare = dict(zip(names, got)), dict(zip(names, got[len(names):]))

    def form(name):
        d = Rehearsed(bundle, work, name)
        d.pages()
        code, _, lists = d.make(untouched, older=False)
        d.gone()
        return code, {r[1] for r in lists['read-by-the-script-only'] if r[0] == d.page}
    forms = dict(zip(names, jobs.map(form, names)))
    for n in names:
        f, b = full[n], bare[n]
        far = {k for k in f['set'] if k > 12}
        test('%s with the second page in the list, after "%s": no error, all %d lines that were set have a source, and the check passes' % (n, SECOND_PAGE, len(f['set'])),
             clean(f) and hidden(f, n) == set() and set(lines(f, n)) >= f['set'] and f['right'][0] == 0 and f['right'][2].rstrip().endswith('\nPASSED'), 'exit code %d' % f['code'])
        code, asked = forms[n]
        test('that page is in the form for the second reader, with every field of the lines %s' % ', '.join(map(str, sorted(far))),
             code == 4 and far and all('line %d, %s: %s' % (k, DECODE, q) in asked for k in far for q in ('1st Tone Frequency[Hz]', '2nd Tone Frequency[Hz]', 'Response', 'Name')), '%d places' % len(asked))
        same = {k: v for k, v in lines(b, n).items()}
        test('without it: the same values in all other lines, these lines have no source, and the check does not pass',
             clean(b) and hidden(b, n) == far and all(lines(f, n)[k] == v for k, v in same.items() if k not in far) and b['right'][0] == 1 and b['right'][1] == [] and H in b['right'][2])
    test('line 14 of %s, seen on the second page and left out by the decoder: a wrong value' % main, full[main]['gone'][0] == 1 and bool(full[main]['gone'][1]))
    test('the same line, seen nowhere, left out or given by the decoder: not a wrong value, and not passed', all(
        q[0] == 1 and q[1] == [] and H in q[2] for q in (bare[main]['right'], bare[main]['given'])))

    def altered(t, x):
        v = x['lines'][DECODE]['14']
        v[DECODE + ': Name'] = v[DECODE + ': Name'][:-1] + ('x' if v[DECODE + ': Name'][-1] != 'x' else 'y')

    def set_more(d):
        d.pages()
        s = next(s for s in d.rec['steps'] if s['step'][:2] == ['table', '2tone-decode'])
        s['cells'].append([16] + s['cells'][-1][1:])
        s['step'][2].append([16] + s['step'][2][-1][1:])
        d.save()

    def elsewhere(d):
        d.pages(source=os.path.join(base, 'pictures', next(q['picture'] for q in d.rec['first_pictures'] if q['window'] == 'channel')))

    def unlisted(d):
        d.pages()
        d.rec['first_pictures'] = [q for q in d.rec['first_pictures'] if q['picture'][:-4] != d.page]
        d.save()

    def no_file(d):
        d.pages()
        os.remove(d.picture(d.page))

    def first_again(d):
        d.pages(False)
        d.pages(source=d.first_page)
    foreign = Rehearsed(bundle, work, other)
    foreign.pages()
    strange = foreign.second_page
    foreign.gone()
    todo = [(main, lambda d: d.pages(), {'altered': (altered, '')}), (main, set_more, {}), (main, elsewhere, {}), (main, unlisted, {}), (main, no_file, {}), (main, first_again, {}),
            (main, lambda d: d.pages(source=strange), {})]
    a, m, e, u, f, g, s = jobs.map(built, todo)
    F = full[main]
    far = {k for k in F['set'] if k > 12}
    test('one letter of the name in line 14 altered: not passed, and that value is named', a['altered'][0] == 1 and [w[:2] for w in a['altered'][1]] == [(DECODE + ': Name', 'line 14')])
    test('line 16 was set too, and the second page does not show it whole: it alone has no source', clean(m) and hidden(m, main) == {16} and m['right'][0] == 1 and m['right'][1] == [])
    test('the page is a picture of another window: every place of the table in it is listed for a third look, and the table is not finished',
         e['code'] == 4 and e['made'] is None and {l[1] for l in e['lists']['unread']} == {e['page']}, '%d places' % len(e['lists']['unread']))
    test('the page is in the folder and not in the list: an error', u['code'] == 3 and any(l[1] == u['page'] for l in u['lists']['errors']))
    test('the page is in the list and not in the folder: an error', f['code'] == 3 and any(l[1] == f['page'] for l in f['lists']['errors']))
    test('the keys moved nothing, the second page is the first one again: the lines behind it have no source', clean(g) and hidden(g, main) == far and g['right'][0] == 1)
    near = {k for k in lines(F, main) if k <= 12}
    test('the second page shows other values in lines of the first page (that of %s): the first page counts, and it is noted' % other,
         s['code'] == 0 and s['lists']['troubles'] and all(lines(s, main)[k] == lines(F, main)[k] for k in near) and any(lines(s, main).get(k) != lines(F, main)[k] for k in far),
         '%d to look at' % len(s['lists']['troubles']))
    d = Rehearsed(bundle, work, main)
    d.pages()
    values = d.values()
    code, _, _ = d.make(untouched, d.second({q: None for q in values if q[0] == d.page}), older=False)
    d.gone()
    test('the second reader wrote nothing for the second page: the table is not finished', code == 4, 'exit code %d' % code)


# ---------------------------------------------------------------- the two values of section 25 of the departures

AFTER_TABS = {('first-set-main', 'random-13', 'Channel: Talk Around(Simplex)', 'line 1'): 'random-13-30',
              ('main', 'wanted-08-alias', 'Channel: Talk Around(Simplex)', 'line 3'): 'wanted-08-alias-37'}


def only_the_two(work, names):
    """Whether the two values named in section 25 of the departures are the only wrong ones in all open samples. names: the folders of all sets.
    What stands against it, in words; nothing, if it is so."""
    against, found = [], {}
    for name in names:
        d = os.path.join(work, name)
        rows = lambda f: [l.split('\t') for l in open(os.path.join(d, f), encoding='utf-8').read().split('\n')[1:] if l]
        try:
            wrong, pictures, errors, undone = rows('differences.tsv'), rows('picture-and-rule-differ.tsv'), rows('errors.tsv'), rows('samples-not-done.tsv')
            count = int(re.search(r'\n\d+ values compared, (\d+) wrong\n', open(os.path.join(d, 'report.txt'), encoding='utf-8').read())[1])
        except (OSError, TypeError):
            against.append('%s: there is no result' % name)
            continue
        more, wrong = [], [w for w in wrong if w[3] != C.LOST]          # these aren't among the wrong values of the report either
        for w in wrong:
            k = name, *w[:3]
            pic = AFTER_TABS.get(k)
            if pic and k not in found and w[3:] == ['another value', 'false', 'true'] and [q[1] for q in pictures if (q[0], q[2]) == (k[1], k[2])] == [pic]:
                found[k] = pic
            else:
                more.append(w)
        if more:
            against.append('%s: %d other wrong values in %d samples' % (name, len(more), len({w[0] for w in more})))
        if count != len(wrong):
            against.append('%s: the report names %d wrong values, and the list has %d' % (name, count, len(wrong)))
        if errors or undone:
            against.append('%s: %d errors, %d samples not done' % (name, len(errors), len(undone)))
    against += ['%s, %s: the value of picture %s is not listed as wrong' % (k[1], k[3], p) for k, p in AFTER_TABS.items() if k not in found]
    return against


def section_25(work, names, rehearsal):
    """Said with every decoder; it is no failure of this test if a decoder doesn't meet it"""
    say()
    say('== The condition for the third set (departures, section 25) ==')
    say('Only two values may be wrong in all open samples, both Talk Around(Simplex): line 1 of random-13 (first-set, main, picture random-13-30), and line 3 of '
        'wanted-08-alias (main, picture wanted-08-alias-37). The rehearsal has to pass without any exception. This is about the decoder named above, not about the check.')
    against = only_the_two(work, names)
    for l in against:
        say('    ' + l)
    lost = sum(l.split('\t')[3] == C.LOST for n in names for p in [os.path.join(work, n, 'differences.tsv')] if os.path.exists(p) for l in open(p, encoding='utf-8').read().split('\n')[1:] if l)
    say('    Not among them: %d "unknown" that only the stricter form for boxes refuses (--boxes), which is younger than this condition' % lost)
    say('    The two values and no other are wrong: %s' % ('NO' if against else 'YES'))
    report = os.path.join(work, rehearsal, 'report.txt')
    passed = os.path.exists(report) and open(report, encoding='utf-8').read().rstrip().endswith('\nPASSED')
    say('    The rehearsal passes: %s' % ('YES' if passed else 'NO'))
    say('    The condition is %s.' % ('met' if passed and not against else 'NOT MET'))
    return passed and not against


def section_25_tests(work):
    say()
    say('== The same condition, with made-up results ==')
    head = {'differences.tsv': 'sample\tfield\tplace\twhat\texpected\tdecoder', 'picture-and-rule-differ.tsv': 'sample\tpicture\tfield\tpicture\trule\tcase',
            'errors.tsv': 'sample\twhere\twhat', 'samples-not-done.tsv': 'sample\twhat'}
    A = 'Channel: Talk Around(Simplex)'
    first, second = ['random-13', A, 'line 1', 'another value', 'false', 'true'], ['wanted-08-alias', A, 'line 3', 'another value', 'false', 'true']
    late = {'first-set-main': ['random-13', 'random-13-30', A, '[ ]', '[x]', ''], 'main': ['wanted-08-alias', 'wanted-08-alias-37', A, '[ ]', '[x]', '']}
    names = ['main', 'second', 'first-set-main']

    def result(wrong, pictures=late, errors=None, count=None, leave_out=None):
        with tempfile.TemporaryDirectory(dir=work) as d:
            for n in names:
                if n == leave_out:
                    continue
                os.mkdir(os.path.join(d, n))
                parts = {'differences.tsv': wrong.get(n, []), 'picture-and-rule-differ.tsv': [pictures[n]] if n in pictures else [], 'errors.tsv': [errors] if errors and n == 'second' else [],
                         'samples-not-done.tsv': []}
                for f, rows in parts.items():
                    with open(os.path.join(d, n, f), 'w', encoding='utf-8') as q:
                        q.write('\n'.join([head[f]] + ['\t'.join(r) for r in rows]) + '\n')
                with open(os.path.join(d, n, 'report.txt'), 'w', encoding='utf-8') as q:
                    q.write('x\n9 values compared, %d wrong\n' % (len(wrong.get(n, [])) if count is None else count))
            return only_the_two(d, names)
    both = {'first-set-main': [first], 'main': [second]}
    other = lambda i, v: {'first-set-main': [first[:i] + [v] + first[i + 1:]], 'main': [second]}
    test('exactly these two: met', result(both) == [])
    bad = {'none wrong': result({}), 'one of them only': result({'main': [second]}), 'one more in the same sample': result({**both, 'main': [second, second[:2] + ['line 4'] + second[3:]]}),
           'one more in another set': result({**both, 'second': [second]}), 'another line': result(other(2, 'line 2')), 'another field': result(other(1, 'Channel: Band Width')),
           'another sample': result(other(0, 'random-14')), 'the wrong way round': result(other(4, 'true')), 'missing in the output': result(other(3, 'missing in the output')),
           'one of them twice': result({**both, 'main': [second, second]}), 'no picture that differs': result(both, {}),
           'another picture': result(both, {**late, 'main': ['wanted-08-alias', 'wanted-08-alias-38', A, '[ ]', '[x]', '']}), 'an error in a table': result(both, errors=['a', 'b', 'c']),
           'a list that is shorter than the report says': result(both, count=5), 'a set without a result': result(both, leave_out='second')}
    test('%d others, each with something more, less or else: not met' % len(bad), all(bad.values()), '; '.join(k for k, v in bad.items() if not v))


def opened_optional_tests(bundle, untouched, work, jobs):
    """Optional Setting just opened, before a tab is clicked: the record doesn't say which tab is in front, the picture does"""
    say()
    say('== Optional Setting as it was opened ==')
    if not E.FONT:
        E.start(E.LETTERS)
    font, tabs, plain, apart = E.FONT[0], collections.Counter(), 0, []
    for folder, prefix in ((REHEARSAL, R3), (os.path.join('first-set', 'main'), 'random-2')):
        base = os.path.join(bundle, folder)
        for n in sorted(os.listdir(os.path.join(base, 'records'))):
            if not n.startswith(prefix):
                continue
            rec, name = json.load(open(os.path.join(base, 'records', n), encoding='utf-8')), n[:-5]
            entries = [(q['picture'][:-4], q['tab']) for q in rec['first_pictures'] if q['window'] == 'optional'] if 'first_pictures' in rec else [
                ('%s-%d' % (name, i), q['tab']) for i, q in enumerate(rec['read_again']) if q['window'] == 'optional']
            for pic, tab in entries:
                w, h, rows = E.picture(os.path.join(base, 'pictures', pic + '.png'))
                front = E.front_tab(font, rows, (w, h))
                if not tab:
                    plain += 1
                    tabs['opened', front] += 1
                elif front != tab:
                    apart.append(pic)
                else:
                    tabs[tab] += 1
    test('the tab in front, told by the picture, is the one that was clicked by the record: all 17 tabs', not apart and len([t for t in tabs if type(t) is str]) == 17,
         '%d pictures; %d more were taken before a click' % (sum(n for t, n in tabs.items() if type(t) is str), plain))

    w, h, rows = E.picture(os.path.join(bundle, REHEARSAL, 'pictures', R3 + 'random-02-first-019.png'))

    def filled(x0, x1, y0, y1, colour):
        out = [bytearray(r) for r in rows]
        for y in range(y0, y1):
            out[y][3 * x0:3 * x1] = colour * (x1 - x0)
        return out
    line, ground = b'\x64' * 3, b'\xf0' * 3
    changes = {'the line under the tabs closed everywhere': filled(289, 376, 102, 103, line), 'the line open under a second tab': filled(32, 109, 102, 103, ground),
               'the name of a tab in the lowest row gone': filled(34, 108, 85, 100, ground), 'the name of a tab in a row behind gone': filled(54, 120, 44, 60, ground),
               'a stroke through the name of a tab': filled(140, 180, 92, 93, b'\0\0\0'), 'the whole head of the window gone': filled(20, 740, 40, 104, ground)}
    for what, r in changes.items():
        try:
            got = E.front_tab(font, [bytes(q) for q in r], (w, h))
        except E.Unread as e:
            got = e
        test('%s: no tab is told' % what, isinstance(got, E.Unread), str(got))

    def run(job):
        what, change, _ = job
        d = FirstFolder(bundle, work)
        change(d)
        d.save()
        code, made, lists = d.make(untouched, d.second(), older=False)
        d.gone()
        return code, made, lists

    def entries(d):
        return [q for q in d.rec['first_pictures'] if q['window'] == 'optional']

    def just_opened(d, spoil=None):
        """In front of every tab that was clicked the picture of the window as it was opened, here with that tab"""
        out = []
        for q in d.rec['first_pictures']:
            if q['window'] == 'optional':
                out.append((dict(q, tab='', after='opened'), q['picture'][:-4]))
                q = dict(q, after='tab')
            out.append((q, q['picture'][:-4]))
        sources = [os.path.realpath(d.picture(p)) for _, p in out]
        for p in {p for _, p in out}:
            os.remove(d.picture(p))
        d.rec['first_pictures'] = []
        for i, ((q, _), source) in enumerate(zip(out, sources)):
            name = '%s-first-%03d' % (d.name, i + 1)
            d.rec['first_pictures'].append(dict(q, picture=name + '.png'))
            if spoil and q['window'] == 'optional' and not q['tab']:
                spoil, _ = None, write_picture(d.picture(name), *spoil(*E.picture(source)))
            else:
                link(source, d.picture(name))

    def headless(w, h, rows):
        rows = [bytearray(r) for r in rows]
        for y in range(40, 104):
            rows[y][60:3 * 740] = ground * 720
        return w, h, rows
    plain = FirstFolder(bundle, work)
    _, right, _ = plain.make(untouched, plain.second(), older=False)
    plain.gone()
    same = lambda m: m is not None and all(m.samples[EVERY][k] == right.samples[EVERY][k] for k in ('fields', 'pictured', 'lines'))
    n = len(entries(FirstFolder(bundle, work)))
    todo = [('%d pictures of the window as it was opened, each with a tab in front that the record does not name: the same table' % n, just_opened,
             lambda c, m, l: c == 0 and same(m)),
            ('in one of them the head of the window is gone: an error of the sample, exit code 3', lambda d: just_opened(d, headless),
             lambda c, m, l: c == 3 and len(l['errors']) == 1 and 'which tab is in front is not clear' in l['errors'][0][2]),
            ('the record names another tab than the picture has in front: an error', lambda d: entries(d)[0].update(tab=entries(d)[1]['tab']),
             lambda c, m, l: c == 3 and any('is in front, and the record says' in e[2] for e in l['errors']))]
    for (what, _, wanted), (code, made, lists) in zip(todo, jobs.map(run, todo)):
        test(what, wanted(code, made, lists), 'exit code %d, %d errors' % (code, len(lists['errors'])))


def long_changes(bench, work, target, samples, name):
    """A long list altered in its places and its order"""
    for what, change, field in (
            ('a line of a long list one number further, into the gap or behind the end', 'move', 'DigitalContactList: place'),
            ('the last line of a long list missing', 'less', 'DigitalContactList: number of records'),
            ('two lines in the middle exchanged', 'swap', 'DigitalContactList, column 1')):
        def alter(t, x):
            L = list(t.rows[x['exports']['DigitalContactList']])
            if change == 'less':
                L.pop()
            elif change == 'move':
                L[-1] = [str(int(L[-1][0]) + 1)] + L[-1][1:]
            else:
                i = len(L) // 2
                L[i], L[i + 1] = L[i][:1] + L[i + 1][1:], L[i + 1][:1] + L[i][1:]
            t.set_rows(x, 'exports', 'DigitalContactList', L)
        code, wrong, _ = altered_run(bench, work, target, samples, name, alter)
        test('%s (%s): not passed' % (what, name), code == 1 and any(w[0] == field for w in wrong or ()), '%d wrong values' % len(wrong or ()))


def other_friend(bench, work, target, samples, name):
    code, wrong, _ = altered_run(bench, work, target, samples, name, lambda t, x: x['friends'][0].__setitem__(2, x['friends'][0][2][:-1] + str((int(x['friends'][0][2][-1]) + 1) % 10)))
    test('one digit of the DMR ID of a friend changed (%s): not passed' % name, code == 1 and any(w[0] == 'Friend List: TG/DMR ID' for w in wrong or ()))


def rehearsal_tests(bundle, untouched, work, bench, jobs):
    """The rehearsal, gone through as the set will be: what has no source, and the tables with which the checker has to fail"""
    say()
    say('== The rehearsal of the third set ==')
    target, base = os.path.join(work, 'added-rehearsal3-main'), os.path.join(bundle, REHEARSAL)
    samples, path = os.path.join(base, 'samples'), os.path.join(target, 'expected.jsonl')
    head, lines, _, where = C.table_lines(path)
    xs, rows = {x['sample']: x for x in map(json.loads, lines)}, C.Rows(path, where)
    say('With the answer that has no mistake, made from the table:')
    p = perfect_decoder(work, path)
    b = check_set(bench, target, samples, p, ['--strict'], 'right-')
    os.remove(p)
    report = open(os.path.join(target, 'right-report.txt'), encoding='utf-8').read()
    listed = collections.defaultdict(set)
    for l in report.split('== No picture, no rule')[1].split('\n==')[0].split('\n')[1:]:
        if l.startswith('    '):
            listed[what].add(l.strip())
        elif l:
            what = l.rsplit(':', 1)[0]
    hidden, behind, number, outside = set(), set(), set(), set()
    for n, x in xs.items():
        set_lines = {c[0] for s in json.load(open(os.path.join(base, 'records', n + '.json'), encoding='utf-8'))['steps'] if s['step'][:2] == ['table', '2tone-decode'] for c in s['cells']}
        shown = {int(k.split(',')[0][5:]) for k in (r[1] for r in (l.split('\t') for l in open(os.path.join(target, 'second.tsv'), encoding='utf-8')) if r[0].startswith(n + '-')) if '2Tone decode' in k}
        hidden |= {(n, k) for k in set_lines - shown}
        contacts = rows[x['exports']['DigitalContactList']]
        behind |= {(n, int(r[0])) for i, r in enumerate(contacts) if r[8] == 'All Call' and int(r[0]) != i + 1 and r[0] not in x['pictured'].get('DigitalContactList', {})}
        # an All Call whose cell has another number than 16777215: pictures of "asked4" and "asked5" show 16777215 there
        number |= {(l, n, int(r[0])) for l, kind in (('DigitalContactList', 8), ('ContactTalkGroups', 3)) for r in rows[x['exports'][l]]
                   if r[kind] == 'All Call' and r[1] != '16777215' and r[0] not in x['pictured'].get(l, {}) and not (l == 'DigitalContactList' and (n, int(r[0])) in behind)}
        # a zone whose B Channel in the export is none of its members: pictures of "asked4" show the first member there
        outside |= {(n, int(r[0])) for r in rows[x['exports']['Zone']] if r[8] and tuple(r[8:11]) not in set(zip(*(c.split('|') for c in r[2:5]))) and r[0] not in x['pictured'].get('Zone', {})}
    H = '2Tone decode: %s: ' + E.HIDDEN
    place = lambda S: {'%s, line %d' % q for q in S}
    wanted = {H % f: place(hidden) for f in ('place', '1st Tone Frequency[Hz]', '2nd Tone Frequency[Hz]', 'Response', 'Name')}
    wanted[H % 'number of records'] = {n for n, _ in hidden}
    wanted.update({'Digital Contact List 1: %s: %s' % (f, BEHIND): place(behind) for f in ('Call Type', 'TG/DMR ID')})
    wanted.update({'%s: TG/DMR ID: %s' % (t, E.OTHER_NUMBER): place({q[1:] for q in number if q[0] == l}) for l, t in (('DigitalContactList', 'Digital Contact List 1'), ('ContactTalkGroups', 'Contact/Talk Groups'))})
    wanted['Zone: B Channel: ' + E.NO_MEMBER] = place(outside)
    test('no value is wrong%s' % (', but it is not passed: some values have no source and none of the four reasons' if any(wanted.values()) else ', every value has a source or a reason: passed'),
         b.returncode == (1 if any(wanted.values()) else 0) and '\n== Wrong values: 0 ==' in report)
    wanted = {k: v for k, v in wanted.items() if v}
    test('these are the lines of 2Tone, Decode that were set and that no first picture shows, and without a picture every All Call behind a missing line or with another number in its cell, and the B Channel of every zone that is none of its members; nothing else',
         dict(listed) == wanted, '%d lines in %d samples, %d and %d contacts, and %d zones' % (len(hidden), len({n for n, _ in hidden}), len(behind), len(number), len(outside)))
    whole = sorted(n for n in xs if n not in {m for m, _ in hidden | behind} | {m for _, m, _ in number})
    for n in whole:
        code, wrong, report = altered_run(bench, work, target, samples, n, lambda t, x: None)
        test('%s, as if these zones had been opened: every value has a source or one of the four reasons, and it is passed' % n, code == 0 and report.rstrip().endswith('\nPASSED'))

    say('  The three tables that the third plan adds, from the rehearsal:')
    boxes = [n for n in whole if len(rows[xs[n]['exports']['Channel']]) and not C.Rows(path, where).size(xs[n]) > C.HEAVY]
    boxes += [n for n in [R3 + 'random-01'] if n not in boxes]
    long = sorted(n for n in xs if n.startswith(R3 + 'long'))
    three_tables(bench, work, target, samples, boxes, long)
    say('  The older ones of this kind, from the rehearsal:')
    long_changes(bench, work, target, samples, R3 + 'long-02')
    for n in long:
        other_friend(bench, work, target, samples, n)

    lost = [(n, i, r[0]) for n in xs if 'edited' in n for i, r in enumerate(rows[xs[n]['exports']['Channel']]) if r[9] == '']
    seen = [q for q in lost if q[2] in xs[q[0]]['pictured'].get('Channel', {})]
    test('channels that lost their contact through an inserted one: expected without it, as the export has them', lost and seen, '%d channels, %d of them opened again' % (len(lost), len(seen)))
    n, i, r = next(q for q in seen if q[0] in whole)

    def contact(t, x):
        L = [list(q) for q in t.rows[x['exports']['Channel']]]
        L[i][9] = t.rows[x['exports']['ContactTalkGroups']][0][2]
        t.set_rows(x, 'exports', 'Channel', L)
    code, wrong, _ = altered_run(bench, work, target, samples, n, contact)
    test('one of them with a contact (%s, line %s): not passed, and that cell is named' % (n, r), code == 1 and wrong == [('Channel, column 9', 'line ' + r, 'another value')])

    def closed(t, x):
        t.set_rows(x, 'exports', 'ContactTalkGroups', [[str(j + 1)] + q[1:] for j, q in enumerate(t.rows[x['exports']['ContactTalkGroups']])])
    code, wrong, _ = altered_run(bench, work, target, samples, n, closed)
    test('the lines of a list with gaps numbered without gaps (%s): not passed' % n, code == 1 and any(w[0] == 'ContactTalkGroups: place' for w in wrong))

    rich, other = R3 + 'random-02', R3 + 'random-01'
    table = Table(path, {rich, other})
    opened_zones(table, table.samples[rich])
    data = {n: open(os.path.join(samples, n + '.rdt'), 'rb').read() for n in (rich, other)}
    code, wrong, _ = bench.run(table, table.samples[rich], data[rich], strict=True)
    C.SHARED.update(rows=table.rows, choices=json.load(open(C.choices_file(), encoding='utf-8'))['choices'], when=conditions(json.load(open(bench.layout, encoding='utf-8'))))
    d, res = C.decode(bench.decoder, bench.layout, os.path.join(samples, rich + '.rdt'), work), C.Result(rich, Listed())
    C.compare(table.samples[rich], d, res)
    x, changed = agreed(table, rich, None, list(res.file))
    code, wrong, report = bench.run(table, x, data[rich], strict=True)
    open_ones = [l for l in report.split('== No picture, no rule')[1].split('\n==')[0].split('\n')[1:] if l and not l.startswith('    ')]
    test('%s, with %d values that are known to differ set to what the decoder says: nothing is wrong any more%s' % (
        rich, changed, ', and only what it gives for the windows of Channel VFO A and B has no source' if open_ones else ', and it passes'),
         wrong == [] and code == (1 if open_ones else 0) and (rich in {n for n, _ in hidden | behind} or all(C.VFO_CASE in l for l in open_ones)), '%d fields' % len(open_ones))
    named = lambda wrong, f: any(w[0] in (f, '2Tone decode: place' if f == '2Tone decode: number of records' else f) for w in wrong or ())
    A = altered_values(table, x)
    bad = [what for (_, what, _, f), (code, wrong, _) in zip(A, jobs.map(lambda a: bench.run(table, a[2], data[rich], strict=True), A)) if code != 1 or not named(wrong, f)]
    test('one value of that table altered, %d kinds: each time the altered value is among those named as wrong' % len(A), not bad, '; '.join(bad))
    code, wrong, _ = bench.run(table, dict(copy.deepcopy(table.samples[other]), sample=rich), data[rich], strict=True, more=['--open'])
    test('the table of another sample: not passed', code == 1, '; '.join(sorted({w[2] for w in wrong})))
    y = dict(copy.deepcopy(table.samples[other]), sample=rich)
    y.pop('sha256')
    code, wrong, _ = bench.run(table, y, data[rich], strict=True, more=['--open'])
    test('the same, SHA-256 of the file not looked at', code == 1 and len(wrong) > 100, '%d wrong' % len(wrong))
    y = copy.deepcopy(x)
    y.pop('sha256')
    b = data[rich]
    for what, c in (('cut off in the middle', b[:len(b) // 2]), ('cut off by one byte', b[:-1]), ('empty', b''), ('one byte 0 at the end', b + b'\0'), ('the file twice', b + b)):
        code, wrong, _ = bench.run(table, y, c, strict=True, more=['--open'])
        test('a damaged file, %s: not passed' % what, code == 1 and [w[0] for w in wrong] == ['file'])

    def fake(a):
        what, change, _ = a
        p = os.path.join(work, 'fake-r-%s.py' % hashlib.sha256(what.encode()).hexdigest()[:12])
        with open(p, 'w') as f:
            f.write(FAKE % {'decoder': bench.decoder, 'change': change})
        got = bench.run(table, x, b, p, strict=True)
        os.remove(p)
        return got
    bad = [what for (what, _, f), (code, wrong, _) in zip(FAKES, jobs.map(fake, FAKES)) if code != 1 or not wrong or f is not None and not named(wrong, f)]
    test('the %d decoders that do something wrong, with this sample: not passed, and what is wrong is named' % len(FAKES), not bad, '; '.join(bad))


# ---------------------------------------------------------------- the windows of Channel VFO A and B

NAME_AT = {4001: 'VFO A', 4002: 'VFO B'}


def title_letters(bundle, other=False):
    """The letters of "VFO A" and "VFO B" cut from titles of the rehearsal: {letter: columns}. other: from other titles, where there are some"""
    base, titles = os.path.join(bundle, REHEARSAL), {}
    for n in sorted(os.listdir(os.path.join(base, 'records'))):
        for q in json.load(open(os.path.join(base, 'records', n), encoding='utf-8')).get('first_pictures', ()):
            titles.setdefault(re.sub(r'---\d+$', '', q['title']), os.path.join(base, 'pictures', q['picture']))
    list_window = os.path.join(base, 'pictures', R3 + 'edited-01-far.png')           # the main window: its title is two dots lower
    places = {'V': (list_window, 241, 249) if other else (list_window, 73, 81), 'F': (list_window, 258, 263) if other else (titles['FM Channel Edit'], 28, 33),
              'O': (titles['ZONE_BARS'], 35, 44) if other else (titles['Optional Setting'], 28, 37), 'M': (list_window, 321, 331),
              'A': (titles['ZONE_BARS'], 71, 79) if other else (titles['AM Channel Edit'], 28, 36), 'B': (titles['Analog Address Book Edit'], 115, 121) if other else (titles['ZONE_BARS'], 65, 70)}
    out = {}
    for c, (p, a, b) in places.items():
        rows, top = E.picture(p)[2], 8 if p == list_window else 6
        out[c] = [bytes(rows[y][3 * a:3 * b]) for y in range(top, top + 15)]
    return out


def turned_letters(letters):
    """Letters as columns of 15 dots instead of rows"""
    return [(c, [bytes(r[3 * x] for r in rows) for x in range(len(rows[0]) // 3)]) for c, rows in letters.items()]


def looks_like(c, columns):
    """Whether a drawing has the shape of this letter. It asks nothing about where the drawing comes from."""
    rows = [[x for x, q in enumerate(columns) if q[y] < 0xf3 - 60] for y in range(3, 12)]
    if not all(rows) or any(q[y] < 0xf3 - 60 for q in columns for y in (*range(3), *range(12, 15))):
        return False
    first, last = [r[0] for r in rows], [r[-1] for r in rows]
    wide = [b - a + 1 for a, b in zip(first, last)]
    falls = lambda L: all(a >= b for a, b in zip(L, L[1:]))
    split = lambda y: len(rows[y]) < wide[y]                            # paper between two strokes
    if c == 'V':
        return falls(last) and falls(first[::-1]) and wide[0] >= 6 and wide[-1] <= 2 and split(0)
    if c == 'A':
        return falls(last[::-1]) and falls(first) and wide[0] <= 2 and wide[-1] >= 6 and split(8) and not split(6)
    if c == 'O':
        return wide[4] >= 7 and max(wide[0], wide[8]) < wide[4] and split(4) and not split(0) and not split(8)
    straight = max(first) - min(first) == 0
    if c == 'F':
        return straight and wide[0] >= 4 and wide[4] >= 3 and max(wide[y] for y in (1, 2, 3, 5, 6, 7, 8)) <= 2
    return c == 'B' and straight and min(wide) >= 4 and split(2) and split(6) and not split(0) and not split(4) and not split(8)


def named_title(source, target, name, letters, at=(0, 9, 15, 27)):
    """The picture of a channel's window with this name in its title instead of the number"""
    w, h, rows = E.picture(source)
    rows = [bytearray(r) for r in rows]
    for y in range(6, 21):
        rows[y][3 * 174:3 * (w - 60)] = b'\xf3' * (3 * (w - 60 - 174))
        for c, x in zip(name.replace(' ', ''), at):
            part = letters[c][y - 6]
            rows[y][3 * (174 + x):3 * (174 + x) + len(part)] = part
    write_picture(target, w, h, rows)


class WithVFO(Rehearsed):
    """A sample of the rehearsal in which the windows of lines 4001 and 4002 were opened again too. They show what the windows of two other
    channels show, and the export has the cells of those channels there."""

    def __init__(self, bundle, work, name, names=None, titles=None, letters=None, at=(0, 9, 15, 27)):
        super().__init__(bundle, work, name)
        channels = [q for q in self.rec['first_pictures'] if q['window'] == 'channel']
        self.source, self.vfo = {4001: channels[0], 4002: channels[-1]}, {}
        rows = open(os.path.join(self.base, self.export('Channel')), 'rb').read().split(b'\r\n')
        cells = {int(r.split(b'","')[0].strip(b'"')): r for r in rows[1:] if r}
        for line, q in self.source.items():
            p = '%s-first-%03d' % (name, len(self.rec['first_pictures']) + 1)
            shown, said = (names or {}).get(line, NAME_AT[line]), (titles or {}).get(line, NAME_AT[line])
            if shown:
                named_title(self.picture(q['picture'][:-4]), self.picture(p), shown, letters or title_letters(bundle), at)
            else:
                link(self.picture(q['picture'][:-4]), self.picture(p))             # the number stays in the title
            self.rec['first_pictures'].append(dict(q, picture=p + '.png', row=line, title='Channel Information Edit---' + said, after='opened'))
            self.vfo[line] = p
            own, other = cells[line].split(b'","'), cells[q['row']].split(b'","')
            rows[rows.index(cells[line])] = b'","'.join(own[:2] + other[2:])
        self.replace(self.export('Channel'), b'\r\n'.join(rows))
        self.save()


def vfo_tests(bundle, untouched, work, bench, jobs):
    """Channel VFO A and B: their pictures are read as any other; without one the rule of the other channels holds only for the fields for which
    pictures of these two lines show it"""
    say()
    say('== The windows of Channel VFO A and B ==')
    say('These are pictures of other channels of a sample of the rehearsal, with the name in the title, put together from letters of other titles.')
    if not E.FONT:
        E.start(E.LETTERS)
    E.shown_rules()
    name = R3 + 'random-02'
    data = open(os.path.join(bundle, REHEARSAL, 'samples', name + '.rdt'), 'rb').read()
    letters, others = title_letters(bundle), title_letters(bundle, True)
    fields = sorted(['Channel: ' + f for f in E.FIELDS['Channel'][1]] + C.ONLY_WINDOW['Channel'])

    # titles by themselves
    font, base = E.FONT[0], os.path.join(bundle, REHEARSAL)
    numbers = [q['picture'] for n in sorted(os.listdir(os.path.join(base, 'records'))) for q in json.load(open(os.path.join(base, 'records', n), encoding='utf-8')).get('first_pictures', ())
               if q['window'] == 'channel']
    test('in all pictures of channels of the rehearsal the title has no name, but a number', all(E.title_name(font, E.picture(os.path.join(base, 'pictures', p))[2]) is None for p in numbers),
         '%d pictures' % len(numbers))
    data_letters = font.title['letters']
    drawn = [(c, [bytes.fromhex(x) for x in g]) for c, L in data_letters.items() for g in L] + [(c, g) for L in (letters, others) for c, g in turned_letters(L)]
    wrong_shape = [c for c, g in drawn if looks_like(c, g) != (c != 'M')]
    test('each drawing of a letter has the shape of that letter, and of no other', not wrong_shape and not any(looks_like(o, g) for c, g in drawn for o in 'VFOAB' if o != c), '%d drawings %s' % (len(drawn), wrong_shape))
    ink = lambda g: [tuple((E.GROUND - min(v, E.GROUND)) / E.GROUND for v in q) for q in g]
    alone = {}
    for c, L in data_letters.items():
        L = [ink([bytes.fromhex(x) for x in g]) for g in L]
        for k, g in enumerate(L):
            around = [(0.0,) * 15] * 4
            alone.setdefault(c, []).append(E.title_letter(around + g + around, 4, L[:k] + L[k + 1:], 2.5)[0])
    test('each drawing of the letters fits those of the same letter from other places', all(max(v) < (0.55 if c == 'V' else 0.4) for c, v in alone.items()), ', '.join('%s %.2f' % (c, max(v)) for c, v in alone.items()))
    source, bad, tried = os.path.join(base, 'pictures', numbers[0]), [], 0
    with tempfile.TemporaryDirectory(dir=work) as d:
        p = os.path.join(d, 'title.png')

        def read():
            try:
                return E.title_name(font, E.picture(p)[2])
            except E.Unread as e:
                return e
        for n in NAME_AT.values():
            for L in (letters, others):
                same = {c: [x.hex() for x in g] for c, g in turned_letters(L)}         # these drawings themselves are taken out of the data
                font.title['letters'] = {c: [g for g in D if g != same[c]] for c, D in data_letters.items()}
                for at in ((0, 9, 14, 26), (0, 9, 15, 27), (1, 9, 15, 26), (1, 10, 16, 28)):
                    named_title(source, p, n, L, at)
                    tried += 1
                    bad += [(n, at, read())] if read() != n else []
        font.title['letters'] = data_letters
        test('both names are read rightly from letters of different titles, none of which is in the data, up to a dot nearer or further apart', not bad, '%d titles %s' % (tried, bad[:2]))
        strange = {}
        for what, n in (('VFO F', 'VFO F'), ('VFO', 'VFO'), ('OFV A', 'OFV A'), ('VFO O', 'VFO O'), ('AFO B', 'AFO B'), ('MFO A', 'MFO A'), ('MFO B', 'MFO B')):
            named_title(source, p, n, letters)
            strange[what] = read()
        named_title(source, p, 'VFO A', letters)
        w, h, rows = E.picture(p)
        for what, x0, x1, y0, y1 in (('a letter painted over', 201, 210, 9, 17), ('the name painted over', 174, 211, 9, 14), ('more letters behind it', 217, 229, 9, 17), ('the beginning painted over', 60, 70, 9, 17)):
            r = [bytearray(q) for q in rows]
            for y in range(y0, y1):
                r[y][3 * x0:3 * x1] = b'\0' * 3 * (x1 - x0)
            write_picture(p, w, h, r)
            strange[what] = read()
        test('%d other or damaged titles: none is taken for one of the two names' % len(strange), not any(v in NAME_AT.values() for v in strange.values()), '; '.join(k for k, v in strange.items() if v in NAME_AT.values()))

    def built(job):
        make, second, runs = job
        d = make()
        reading = d.second() if second else None
        code, made, lists = d.make(untouched, *([reading] if second else []), older=False)
        got = {'code': code, 'made': made, 'lists': lists, 'vfo': getattr(d, 'vfo', {}), 'source': {k: q['picture'][:-4] for k, q in getattr(d, 'source', {}).items()}}
        answer = answer_of(d.at, made, name) if made else None
        for what, (vfo, change, layout) in runs.items() if made else ():
            p = perfect_decoder(d.at, answer, change, vfo)
            # True: a layout that doesn't name the condition; False: one that names it for every field
            p, was = os.path.join(d.at, {'own': 'own-.py', True: 'unnamed-.py', False: 'always-.py'}[layout]), p
            os.rename(was, p)
            got[what] = bench.run(made, made.samples[name], data, p, strict=True)
        d.gone()
        return got
    line = lambda k: "q = d['lists']['Channel']; q['lines'] = list(q['lines']); l = next(l for l in q['lines'] if l['line'] == %d); " % k
    wrong = line(4001) + "l['fields']['Channel: Receive Frequency'] = '1.00000'"
    tick = line(4002) + "l['fields']['Channel: Work Alone'] = not l['fields']['Channel: Work Alone']"
    unknown = line(3) + "l['fields']['Channel: Receive Frequency'] = {'unknown': 'x'}"
    cell = line(4001) + "l['export'] = l['export'][:2] + ['1.00000'] + l['export'][3:]"
    right = lambda **k: lambda: WithVFO(bundle, work, name, **k)
    LESS = ['Channel: Reverse', 'Channel: Work Alone']

    def fewer():                                           # the same sample, with a file of the rules in which no picture shows two of the fields
        d = Rehearsed(bundle, work, name)
        d.script = os.path.join(d.at, 'fewer', os.path.basename(EXPECT))
        os.mkdir(os.path.dirname(d.script))
        for p in (EXPECT, E.LETTERS):
            shutil.copy(p, os.path.dirname(d.script))
        rules = json.load(open(E.RULES_FILE, encoding='utf-8'))
        for f in LESS:
            del rules['lines 4001 and 4002'][f]
        with open(os.path.join(d.at, 'fewer', os.path.basename(E.RULES_FILE)), 'w', encoding='utf-8') as out:
            json.dump(rules, out)
        return d
    todo = [(right(), False, {}),
            (right(), True, {'unknown': (True, '', False), 'right': (False, '', False), 'wrong': (False, wrong, False), 'tick': (False, tick, False), 'elsewhere': (True, unknown, False),
                             'cell': (True, cell, False), 'not named': (True, '', True)}),
            (right(letters=others, at=(1, 9, 15, 26)), True, {}),
            (lambda: Rehearsed(bundle, work, name), True, {'unknown': (True, '', False), 'value': (False, '', False), 'not named': (True, '', True), 'cell': (True, cell, False), 'own': (True, '', 'own')}),
            (right(names={4001: 'VFO B'}), True, {'unknown': (True, '', False)}),
            (right(names={4001: 'VFO B', 4002: 'VFO A'}, titles={4001: 'VFO B', 4002: 'VFO A'}), True, {}),
            (right(titles={4002: 'VFO A'}), True, {}), (right(titles={4001: '4001'}), True, {}), (right(names={4001: ''}), True, {}), (right(names={4002: 'VFO F'}), True, {})]

    def ordinary():                                        # an ordinary channel whose picture has the name of a VFO in its title
        d = Rehearsed(bundle, work, name)
        q = next(q for q in d.rec['first_pictures'] if q['window'] == 'channel')
        source = os.path.realpath(d.picture(q['picture'][:-4]))
        named_title(source, d.picture(q['picture'][:-4]), 'VFO A', letters)
        return d
    todo += [(ordinary, True, {}), (fewer, True, {'unknown': (True, '', False), 'value': (False, '', False)})]
    form, a, b, bare, wrong_name, turned, record, number, still, unclear, plain, less = jobs.map(built, todo)
    asked = {(p, f) for p, f, *_ in form['lists']['read-by-the-script-only']}
    same = all({f for p, f in asked if p == form['vfo'][k]} == {f for p, f in asked if p == form['source'][k]} for k in NAME_AT)
    n = sum(p in form['vfo'].values() for p, _ in asked)
    test('first pictures of lines 4001 and 4002, without a second reading: exit code 4, no error, and the form has every place of the two windows, as of other channels',
         form['code'] == 4 and not form['lists']['errors'] and same and n > 60, '%d places' % n)

    def shown(g, k):
        v = g['made'].samples[name]['pictured']['Channel']
        return v.get(str(k))
    clean = lambda g: g['code'] == 0 and not g['lists']['errors'] and not g['lists']['troubles']
    rows = lambda g: next(iter(g['made'].samples[name]['pictured']['Channel']))
    first = {k: next(q['row'] for q in json.load(open(os.path.join(base, 'records', name + '.json'), encoding='utf-8'))['first_pictures'] if q['picture'][:-4] == a['source'][k]) for k in NAME_AT}
    text = lambda v: v['text'] if isinstance(v, dict) else v
    alike = lambda g: all({f: text(v) for f, v in shown(g, k).items()} == {f: text(v) for f, v in shown(g, first[k]).items()} for k in NAME_AT)
    test('with a second reading: the table is finished, and what the two windows show is expected there', clean(a) and alike(a), '%d and %d fields' % tuple(len(shown(a, k)) for k in sorted(NAME_AT)))
    test('the names put together from other letters, at other places: the same', clean(b) and alike(b))
    unknowns = lambda r: int(re.search(r'\n(\d+) values unknown and not solved', r[2])[1])
    test('the decoder says "unknown" for every field of the two windows: passed, and all of them are listed as unknown', a['unknown'][0] == 0 and unknowns(a['unknown']) >= 2 * len(fields) - 2,
         '%d values' % unknowns(a['unknown']))
    test('it gives what the pictures show: passed', a['right'][0] == 0 and unknowns(a['right']) == 0)
    test('it gives another frequency for line 4001: that value is wrong, and no other', a['wrong'][0] == 1 and [w[:2] for w in a['wrong'][1]] == [('Channel: Receive Frequency', 'line 4001')])
    test('it gives another tick for line 4002: the same', a['tick'][0] == 1 and [w[:2] for w in a['tick'][1]] == [('Channel: Work Alone', 'line 4002')])
    test('it says "unknown" for a field of line 3: wrong, since the condition is not met there', a['elsewhere'][0] == 1 and [w[:2] for w in a['elsewhere'][1]] == [('Channel: Receive Frequency', 'line 3')])
    test('another cell of the export in line 4001: wrong, with and without a picture', all(g['cell'][0] == 1 and [w[:2] for w in g['cell'][1]] == [('Channel, column 2', 'line 4001')] for g in (a, bare)))
    when = [(f, C.VFO_UNLESS.fullmatch(C.normal(c)) or C.VFO_TWO.fullmatch(C.normal(c)), C.normal(c) == C.VFO) for f, c in json.load(open(bench.layout, encoding='utf-8'))['unknown_when']]
    names = {f: {n for g, m, every in when if g == f for n in (('4001', '4002') if every else (m[1],) if m else ())} for f in {q[0] for q in when}}
    names = {f: n for f, n in names.items() if n}
    test('the layout names a condition for each of the two lines in %d fields of their windows, and in no other field' % len(names), set(names) <= set(fields) and all(len(n) == 2 for n in names.values()),
         'none for ' + (', '.join(f.split(': ')[1] for f in sorted(set(fields) - set(names))) or 'nothing'))
    test('"unknown" in every field of the two windows, with the layout as it is: refused where the export has the value that the condition excepts, and nowhere else than there',
         bare['own'][0] == 1 and {w[1] for w in bare['own'][1]} == {'line 4001', 'line 4002'} and unknowns(bare['own']) + len(bare['own'][1]) == unknowns(bare['unknown']),
         '%d refused, %d accepted' % (len(bare['own'][1]), unknowns(bare['own'])))
    test('"unknown" with a layout that does not name the condition: every such value is wrong', all(
        g['not named'][0] == 1 and len(g['not named'][1]) >= 2 * len(fields) - 2 and {w[1] for w in g['not named'][1]} == {'line 4001', 'line 4002'} for g in (a, bare)))
    test('without a picture of them: "unknown" passes', clean(bare) and bare['unknown'][0] == 0 and unknowns(bare['unknown']) >= 2 * len(fields) - 2)
    lone = lambda g: sorted(set(re.findall(r'^(Channel: .*): ' + re.escape(C.VFO_CASE) + r': (\d+) values', g['value'][2], re.M)))
    unproved = ['Channel: ' + f for f in E.FIELDS['Channel'][1] if 'Channel: ' + f not in E.VFO_SHOWN]
    test('without a picture of them, and the decoder gives values: not wrong, and passed only if their pictures prove the rule for every field',
         bare['value'][0] == (1 if unproved else 0) and bare['value'][1] == [] and lone(bare) == sorted((f, '2') for f in unproved), 'not proved: ' + (', '.join(f.split(': ')[1] for f in unproved) or 'none'))
    test('with a file of the rules in which no picture shows two of the fields: these have no source, so it is not passed; "unknown" passes',
         clean(less) and less['value'][0] == 1 and less['value'][1] == [] and lone(less) == sorted((f, '2') for f in set(unproved) | set(LESS)) and less['unknown'][0] == 0,
         ', '.join(f.split(': ')[1] for f in LESS))
    # names that do not fit
    error = lambda g, words, at: g['code'] == 3 and [l[1] for l in g['lists']['errors']] == [g['vfo'].get(k, k) for k in at] and all(words in l[2] for l in g['lists']['errors'])
    test('the picture of line 4001 has VFO B in its title: an error of the sample, exit code 3', error(wrong_name, 'the title has VFO B', [4001]) and shown(wrong_name, 4001) is None, str(wrong_name['lists']['errors'][:2]))
    test('then the check does not pass, also with "unknown"', wrong_name['unknown'][0] == 1)
    test('the two names exchanged, in the pictures and in the record: errors', turned['code'] == 3 and {l[1] for l in turned['lists']['errors']} == set(turned['vfo'].values()))
    test('the record has the title of VFO A for line 4002: an error', error(record, 'its title does not have the name', [4002]))
    test('the record has the number 4001 in the title: an error', error(number, 'its title does not have the name', [4001]))
    test('the picture of line 4001 has a number in its title: an error', error(still, 'the title has a number', [4001]))
    test('the name in the picture is not clear: an error', error(unclear, 'is not clear', [4002]))
    test('the picture of another channel has the name of a VFO: an error', plain['code'] == 3 and ['the title has VFO A' in l[2] for l in plain['lists']['errors']] == [True])


def single_condition_tests(layout):
    """Every condition of the layout by itself: accepted with what shows it, and refused as soon as one part of that is missing"""
    say()
    say('== Every condition of the layout by itself ==')
    when = conditions(layout)
    kinds = {(f, c): C.read_condition(f, c) for f, l in when.items() for c in l}
    test('every condition of the layout is one that the check knows', all(kinds.values()), '; '.join('%s: %s' % q for q, k in sorted(kinds.items()) if not k)[:600])
    # the report names what the check doesn't know: each word of a condition counts, and the field too
    new = [('Zone: A Channel', 'if it names a line that is gone, in words of tomorrow'), ('Hot Key: Content', C.VFO)]
    new += [(f, c + ' x') for i, (f, c) in enumerate(sorted(kinds)) if kinds[f, c] != 'file' and i % 5 == 0]
    said = C.told_wordings({'unknown_when': sorted(q for q in kinds if kinds[q]) + new})       # what the layout itself has of this kind is a failure above already
    at = next(i for i, l in enumerate(said) if 'DOES NOT KNOW' in l)
    test('%d other wordings put into the layout: the report names each of them, with its field, as one that the check does not know, and no other' % len(new),
         said[at].startswith('%d IN WORDS' % len(new)) and sorted(said[at + 1:]) == sorted('    %s: %s' % q for q in new))
    say('    What the report says about the layout as it is:')
    for l in C.told_wordings(layout)[2:]:
        say('    ' + l)

    class Rows(dict):
        pass

    def sample(**more):
        x = {'exports': {}, 'states': {}, 'gone_cells': [], 'hidden': {}, 'lines': {}, 'fields': {}, 'friends_gone': False, 'zone_b': {}, 'members': {}, 'am_first': False, 'feet': None}
        rows = Rows()
        for n, r in more.pop('lists', {}).items():
            x['exports'][n] = n
            rows[n] = r
        members = more.pop('members', None)
        if members is not None:
            x['members']['Zone'] = 'members'
            rows['members'] = members
        x.update(more)
        return x, rows

    def line(k, **cells):
        r = [''] * 60
        r[0] = str(k)
        for c, v in cells.items():
            r[int(c[1:])] = v
        return r

    def met(x, rows, field, n=None, k=1, row=None):
        """The conditions of this field that the check sees as met"""
        c = C.Check(when, {}, rows, C.Result('x'))
        c.numbers = {}
        shown = list(c.states(x, field)) if n is None else c.shown(x, n, k, row, field)
        return {q for q in when.get(field, ()) if any(hasattr(s, 'meets') and s.meets(field, q) for s in shown) or c.met(q, shown)}
    hit, bad, gone = set(), [], []

    def pair(what, field, yes, no, words=1, of=None):
        """yes: with everything that shows the condition; no: samples each of which lacks a part. of: the words that are meant, normal; if the
        layout has none of them for this field, there is nothing to test"""
        if of is not None and not {C.normal(q) for q in when.get(field, ())} & set(of):
            gone.append(what)
            return
        got = {q for q in met(*yes) if of is None or C.normal(q) in of}
        if len(got) != words:
            bad.append('%s: %d conditions met' % (what, len(got)))
        hit.update((field, q) for q in got)
        for i, q in enumerate(no):
            if met(*q) & got:
                bad.append('%s: accepted without what shows it (%d)' % (what, i + 1))
    named = lambda k: line(k, c1='N%d' % k)
    channels = {'Channel': [named(k) for k in (1, 2, 5)]}
    # a line that a cell named and that is gone: the record and the exports before tell it
    for f, (c, words) in C.REFERENCE.items():
        n = {'Channel': 'Channel', 'Zone': 'Zone', 'Scan List': 'ScanList', 'Hot Key': 'HotKey_HotKey'}[f.split(':')[0]]
        other = words.split(' list ')[1].split(',')[0]
        if words not in {C.normal(q) for q in when.get(f, ())}:
            gone.append(f + ', a missing line')
            continue
        r, there = line(1), {other: [named(7)]} if other != 'Channel' else dict(channels)
        no = [(*sample(lists={n: [r], **there}), f, n, 1, r), (*sample(lists={n: [r], **there}, gone_cells=[[n, 2, c]]), f, n, 1, r)]
        if 'while the list has others' in words:
            no.append((*sample(lists={n: [r], other: []}, gone_cells=[[n, 1, c]]), f, n, 1, r))
        pair(f, f, (*sample(lists={n: [r], **there}, gone_cells=[[n, 1, c]]), f, n, 1, r), no)
    for f, (other, c) in C.NAMES.items():
        r, there = line(1, **{'c%d' % c: '3'}), line(1, **{'c%d' % c: '7'})
        pair(f, f, (*sample(lists={other: [named(7)]}), f, 'Channel', 1, r), [(*sample(lists={other: [named(7)]}), f, 'Channel', 1, there), (*sample(lists={other: []}), f, 'Channel', 1, r)],
             of=[C.OTHERS % other])
    for f, c in C.R5.items():
        r = lambda v: line(1, **{'c%d' % c: v})
        pair(f, f, (*sample(lists={'5ToneEncode': []}), f, 'Channel', 1, r('4')), [(*sample(lists={'5ToneEncode': []}), f, 'Channel', 1, r('0')), (*sample(lists={'5ToneEncode': []}), f, 'Channel', 1, r('100')),
             (*sample(lists={'5ToneEncode': [named(7)]}), f, 'Channel', 1, r('4')), (*sample(), f, 'Channel', 1, r('4'))], of=[C.R5TONE])
    f, r = 'Channel: 2TONE Decode', lambda v: line(1, c34=v)
    table = {'lines': {'2Tone decode': {'2': {}, '4': {}}}}
    pair(f, f, (*sample(**table), f, 'Channel', 1, r('3')), [(*sample(**table), f, 'Channel', 1, r('4')), (*sample(**table), f, 'Channel', 1, r('0')), (*sample(lines={'2Tone decode': {}}), f, 'Channel', 1, r('3')),
         (*sample(lines={'2Tone decode': ['-', '3']}), f, 'Channel', 1, r('3')), (*sample(hidden={'2Tone decode': {'3': 'x'}}, **table), f, 'Channel', 1, r('3'))])
    f = 'Hot Key: Content'
    for kind, other in C.CONTENT.items():
        r = lambda v, t=kind: line(1, c8=t, c9=v, c4='N')
        pair('%s, %s' % (f, kind), f, (*sample(lists={other: [named(7)]}), f, 'HotKey_HotKey', 1, r('3')), [(*sample(lists={other: [named(7)]}), f, 'HotKey_HotKey', 1, r('7')),
             (*sample(lists={other: [named(7)]}), f, 'HotKey_HotKey', 1, r('0')), (*sample(lists={other: [named(7)]}), f, 'HotKey_HotKey', 1, r('3', 'Call'))], of=[C.LINE % other])
    r = lambda v, t='All Call': line(1, c8=t, c9=v, c4='N')
    pair(f + ', All Call', f, (*sample(), f, 'HotKey_HotKey', 1, r('3')), [(*sample(), f, 'HotKey_HotKey', 1, q) for q in (r('0'), r(''), r('3', 'Group Call'), r('3', 'Hot Text'), r('3', ''))], of=[C.CONTENT_ALL_CALL])
    f, unnamed = 'Scan List: Priority Channel 1', {'Channel': channels['Channel'] + [line(6)]}
    if C.PRIORITY_1 in {C.normal(q) for q in when.get(f, ())}:
        pair(f, f, (*sample(lists=channels), f, 'ScanList', 1, line(1)), [(*sample(lists=channels), f, 'ScanList', 1, line(1, c7='Off')), (*sample(lists=unnamed), f, 'ScanList', 1, line(1)), (*sample(), f, 'ScanList', 1, line(1))])
    else:
        gone.append(f + ', an empty cell')
    # B Channel of a zone. Channels 1, 2 and 5 are there
    f = 'Zone: B Channel'
    zone = lambda lines, chosen=(), lists=channels: sample(lists=lists, members={'1': {'number': len(lines), 'lines': lines}}, zone_b={'1': list(chosen)} if chosen else {})
    r, none = line(1, c2='N'), line(1)
    pair(f + ' of a zone without members', f, (*zone([]), f, 'Zone', 1, none), [(*zone([]), f, 'Zone', 1, line(1, c8='N1')), (*zone([], lists=unnamed), f, 'Zone', 1, none), (*zone([[5]]), f, 'Zone', 1, r)],
         of=[C.NO_MEMBERS])
    ways = {'the first member has not the lowest number': zone([[5], [1]]), 'the record names a line behind it': zone([[2], [5]], [4]), 'no line in front is missing': zone([[2], [5]])}
    refused = {'a line in front is missing, and the record names none': zone([[5]]), 'the record names a line in front': zone([[5]], [3]), 'the chosen line is there': zone([[5]], [2]),
               'a channel without a name': zone([[5], [1]], lists=unnamed), 'members that are not known': zone([None, None])}
    for what, s in ways.items():
        pair('%s, %s' % (f, what), f, (*s, f, 'Zone', 1, r), [(*q, f, 'Zone', 1, r) for q in refused.values()] + [(*s, f, 'Zone', 1, line(1, c2='N', c8='N1'))], of=[C.B_CHANNEL])
    # the line in front of all others is gone, and no member is there
    alone = {k: {'number': 0, 'lines': []} for k in '12'}
    front = lambda k=1, **more: sample(lists={'Channel': [named(q) for q in (2, 5)]}, gone_lines={'Zone': {'1': {'8': [k]}}}, members=alone, **more)
    pair(f + ', no member is there', f, (*front(), f, 'Zone', 1, none), [(*front(), f, 'Zone', 1, r), (*front(3), f, 'Zone', 1, none), (*front(7), f, 'Zone', 1, none), (*front(2), f, 'Zone', 1, none),
         (*front(), f, 'Zone', 2, line(2)), (*sample(lists={'Channel': [named(2)]}, members=alone), f, 'Zone', 1, none), (*sample(lists={'Channel': []}, members=alone, gone_lines={'Zone': {'1': {'8': [1]}}}), f, 'Zone', 1, none)], of=[C.B_NO_MEMBER_THERE])
    for f in C.AM_FIRST:
        r = line(1, c1='108.0000', c2='1')
        pair(f, f, (*sample(am_first=True), f, 'AMAir', 1, r), [(*sample(), f, 'AMAir', 1, r), (*sample(am_first=True), f, 'AMAir', 2, r), (*sample(am_first=True), f, 'AMAir', 1, line(1, c1='109.0000', c2='1'))],
             of=[C.AM_FIRST[f]])
    for f in C.GAP:
        n, r = 'DigitalContactList', line(3, c8='All Call')
        gap, whole = {n: [named(1), r]}, {n: [named(1), named(2), r]}
        pair(f, f, (*sample(lists=gap), f, n, 3, r), [(*sample(lists=whole), f, n, 3, r), (*sample(lists={n: [named(1), line(3, c8='Group Call')]}), f, n, 3, line(3, c8='Group Call'))], of=[C.GAP[f]])
    f, unit, metric = 'GPS Roaming: Radius', {'GPS/Ranging: Distance Unit': 'Inch System'}, {'GPS/Ranging: Distance Unit': 'Metric'}
    number = next(str(i) for i in range(30001) if C.two_feet(str(i)))
    pair(f + ', two factors', f, (*sample(fields=unit), f, 'GPSRoaming', 1, line(1, c10=number)), [(*sample(fields=unit), f, 'GPSRoaming', 1, line(1, c10='100')), (*sample(), f, 'GPSRoaming', 1, line(1, c10=number)),
         (*sample(fields=metric), f, 'GPSRoaming', 1, line(1, c10=number))], of=[C.TWO_FEET])
    # metres or feet: the picture of the unit shows it, or the step of the record that confirmed it if there is no such picture
    unread = {'GPS/Ranging: Distance Unit': ['-', '1']}
    for what, s in (('the picture has the unit', sample(fields=unit)), ('the record has the unit', sample(fields=unread, inch_by_record=True))):
        pair('%s, metres or feet, %s' % (f, what), f, (*s, f, 'GPSRoaming', 1, line(1, c10='100')), [(*s, f, 'GPSRoaming', 1, line(1, c10='0')), (*s, f, 'GPSRoaming', 1, line(1)),
             (*sample(fields=metric), f, 'GPSRoaming', 1, line(1, c10='100')), (*sample(fields=unread), f, 'GPSRoaming', 1, line(1, c10='100')), (*sample(), f, 'GPSRoaming', 1, line(1, c10='100')),
             (*sample(fields=unread, inch_by_record=False, metres=[1]), f, 'GPSRoaming', 1, line(1, c10='100'))], of=[C.METRES_OR_FEET])
    # boxes that are there once
    for (f, state), words in C.STATES.items():
        base, _, other = f.partition(', ')
        if words not in {C.normal(q) for q in when.get(base, ())}:
            gone.append('%s, %s' % (f, state))
            continue
        kind = {'fields': {base.replace('Emergency ID', 'ENI Type Select'): {'DTMFEncode': 'DTMF', '5ToneEncode': '5Tone'}[other]}} if other else {}
        no = [(*sample(states={}, **kind), base), (*sample(states={f: 'something else'}, **kind), base)]
        if other:
            no.append((*sample(states={f: state}), base))
        pair('%s: %s' % (f, state), base, (*sample(states={f: state}, **kind), base), no)
    for f in sorted(f for f in when if f.startswith('Channel: ')):
        if any(C.normal(c) == C.VFO for c in when[f]):
            r = line(4001, c1='Channel VFO A')
            got = {(f, q) for q in met(*sample(), f, 'Channel', 4001, r) & met(*sample(), f, 'Channel', 4002, r) if C.normal(q) == C.VFO}
            if not got or any(C.normal(q) == C.VFO for q in met(*sample(), f, 'Channel', 4000, r)):
                bad.append(f + ' in the lines 4001 and 4002')
            hit |= got
    test('%d conditions are accepted with what shows them, and refused without a part of it' % len(hit), not bad, '; '.join(bad)[:900])
    if gone:
        say('  the check knows conditions that this layout does not name; they are not needed: ' + '; '.join(gone))

    bad = []
    # What is told by one value, or by a cell of the export
    for f in C.NUMBERED:
        for words, yes in ((C.NO_NUMBER % C.NUMBERED[f], True), (C.NO_NUMBER_UNLESS[C.NUMBERED[f]], False)):
            own = [q for q in when.get(f, ()) if C.normal(q) == words]
            if not own:
                continue
            r, s = C.Result('x'), C.Result('x')
            C.Check({f: own}, {}, {}, r).value(f, 'line 1', {'text': '3', 'lines': None, 'gone': True}, {'unknown': 'x'})
            C.Check({f: own}, {}, {}, s).value(f, 'line 1', {'text': '3', 'lines': None}, {'unknown': 'x'})
            if yes:
                test('%s: "unknown" is accepted if the picture shows a line without a number, and not otherwise' % f, not r.wrong and bool(s.wrong))
                hit |= {(f, q) for q in own}
            else:
                test('%s: the words have exceptions for what the line without a number still has. No export has that line, so "unknown" is refused, with such a picture too' % f, bool(r.wrong) and bool(s.wrong))
    single = 0
    for f, words, want in (('AES Encryption Code: Encryption Key', C.NO_KEY, ['-', '1', 'key']), ('5Tone Setting: Information Function Name', C.SQUELCH, ''),
                           ('Power-on: Startup Channel A', C.NO_ZONE, ''), ('Power-on: Startup Channel B', C.NO_ZONE, '')):
        own = [q for q in when.get(f, ()) if C.normal(q) == words]
        if not own:
            say('  the check knows a condition for %s that this layout does not name' % f)
            continue
        single += 1
        with_it, without = C.Result('x'), C.Result('x')
        c = lambda r: C.Check({f: own}, {}, {}, r)
        c(with_it).value(f, '', want, {'unknown': 'x'}, () if words == C.NO_KEY else [words])
        c(without).value(f, '', want[:2] if words == C.NO_KEY else want, {'unknown': 'x'})
        if with_it.wrong or not without.wrong:
            bad.append(f)
        hit |= {(f, q) for q in own}
    test('%d conditions of single boxes: the same' % single, not bad, '; '.join(bad))
    # the function name of a 5Tone record: what has to be together is found on the way through the table, as the check does it
    own, got = [q for q in when[C.FUNCTION_NAME] if C.normal(q) == C.SQUELCH], {}
    for what, named, option, text in (('typed, Squelch Off, and the picture has the name', [2], 'Squelch Off', 'ABC'), ('the box is empty', [2], 'Squelch Off', ''), ('the box has spaces only', [2], 'Squelch Off', '  '),
                                      ('another option', [2], 'Cancel Call', 'ABC'), ('another record was typed', [3], 'Squelch Off', 'ABC'), ('no picture', [2], 'Squelch Off', ['-', '1'])):
        r = C.Result('x')
        x = {'named': named, 'hidden': {}, 'told_lines': {}, 'lines': {'5Tone information': {'2': {C.FUNCTION: option, C.FUNCTION_NAME: text}}}}
        C.Check({C.FUNCTION_NAME: own}, {}, {}, r).unexported(x, '5Tone information', [{'line': 2, 'fields': {C.FUNCTION: option, C.FUNCTION_NAME: {'unknown': 'x'}}}])
        got[what] = bool(r.unknown) and not r.wrong
    test('5Tone, Information Function Name: "unknown" is accepted if a name was typed and the picture shows it with Squelch Off, and in %d other cases not' % (len(got) - 1),
         [k for k, v in got.items() if v] == ['typed, Squelch Off, and the picture has the name'], ', '.join(k for k, v in got.items() if v))
    bad = []
    # cells: accepted by the whole way through a list
    cells = [((n, c), words) for (n, c), words in C.CELL_REFERENCE.items()] + [(('HotKey_HotKey', 6), C.HOTKEY)] + [(('AMAir', 1), C.FIFTH)]
    listed = {(f, q) for f, l in when.items() for q in l if ', column "' in f and kinds[f, q] == 'evidence'}
    always = {(f, q) for f, q in listed if C.normal(q) == C.ALWAYS} | {(f, q) for f, l in when.items() for q in l if C.normal(q) == C.ALWAYS}
    hit |= always
    for f, q in sorted((f, q) for f, q in listed - always if not C.GONE.fullmatch(C.normal(q)) and C.normal(q) != C.NO_MEMBER):
        n = f.split(', ')[0]
        at = [c for (m, c), words in cells if m == n and words == C.normal(q) and ({**C.HEADERS, ('HotKey_HotKey', 6): 'Call Object TG/DMR ID', ('AMAir', 1): f.split('"')[1]}).get((m, c)) == f.split('"')[1]]
        if not at:
            bad.append('no column for %s' % f)
            continue
        c = at[0]
        other = 'Channel' if C.normal(q) == C.HOTKEY else C.normal(q).split(' list ')[1].split(',')[0] if ' list ' in q else 'Channel'
        width = c + 3
        row = ['7'] + ['x'] * (width - 1)

        def run(evidence):
            lists = {n: [row], **({other: [['7' if n == 'HotKey_HotKey' and c == 6 and not evidence else '9'] + ['N'] * 4]} if other != n else {})}
            x, rows = sample(lists=lists, gone_cells=[[n, 7, c]] if evidence else [])
            x.update(lines={}, told_lines={})
            header = ['h%d' % i for i in range(width)]
            header[c] = f.split('"')[1]
            r = C.Result('x')
            k = C.Check({f: [q]}, {}, rows, r)
            k.numbers = {}

            class Alone:
                def __init__(self, *a):
                    pass

                def line(self, *a):
                    return {'AM Air: Frequency[MHz]': '118.00003' if evidence else '118.00000'} if n == 'AMAir' else {}, {}
            real, C.Window = C.Window, Alone
            try:
                k.members = lambda *a: None
                if n in C.MEMBERS:
                    x['members'][n], rows['m'] = 'm', {'7': None}
                k.exported(x, n, {'header': header, 'lines': [{'line': 7, 'export': [{'unknown': 'x'} if i == c else v for i, v in enumerate(row)], 'fields': {'AM Air: Frequency[MHz]': '118.00003' if evidence else '118.00000'} if n == 'AMAir' else {}}]})
            finally:
                C.Window = real
            return [w for w in r.wrong if w[0] == '%s, column %d' % (n, c)]
        if run(True) or not run(False):
            bad.append('%s: %s' % (f, 'refused with what shows it' if run(True) else 'accepted without it'))
        hit.add((f, q))
    test('the cells of the export that name a line which is gone, Hot Key and AM Air: the same', not bad, '; '.join(bad)[:900])
    hit |= missing_line_tests(when, kinds, sample, line)
    hit |= no_member_tests(when, kinds, sample, line)
    hit |= vfo_line_tests(when, kinds, line)
    hit |= contact_condition_tests(when, kinds, sample, line)
    hit |= friend_condition_tests(when, line)
    own = {(f, c) for (f, c), k in kinds.items() if k == 'evidence' and not C.normal(c).endswith(C.UNSEEN)}
    test('every condition that something can show is reached here or by the cells of one line (%d)' % len(own), hit >= own, '; '.join('%s: %s' % q for q in sorted(own - hit))[:900])
    file = sorted((f, c) for (f, c), k in kinds.items() if k == 'file')
    every = sorted({v for k, v in vars(C).items() if k in ('VFO', 'NO_ZONE', 'NO_KEY', 'SQUELCH', 'HOTKEY', 'ANALOG', 'DIGITAL', 'DIGITAL_NONE', 'R5TONE', 'DECODE', 'NO_MEMBERS', 'ZONE_B', 'B_CHANNEL', 'PRIORITY_1', 'TWO_FEET', 'TWO_METRES', 'FIFTH',
                                                               'NO_MEMBER', 'B_NO_MEMBER', 'B_NO_MEMBER_TOO', 'FRIEND_TYPE', 'B_NO_MEMBER_THERE', 'B_LEFT_OPEN', 'CONTENT_ALL_CALL', 'METRES_OR_FEET')}
                   | {*C.AM_FIRST.values(), *C.GAP.values(), *C.STATES.values(), *C.CELL_REFERENCE.values(), *(w for _, w in C.REFERENCE.values())})
    taken = [(f, c) for f, c in file if C.Check.met(c, every) or any(C.Cells(n, [''] * 60).meets(f, C.normal(c)) for n in C.CELL)]
    test('the %d conditions about something that only the file has are met by nothing' % len(file), not taken, str(taken[:2]))
    longer = [c for c in every if any(C.Check.met(c + t, [c]) or C.Check.met(t + c, [c]) or C.Check.met(c[:-1], [c]) for t in (' ', ' or if it is another code'))]
    test('a condition with other words, however few, is not met', not longer, '; '.join(longer)[:300])


def missing_line_tests(when, kinds, sample, line):
    """Conditions that say where the missing line was: every place is tried, and "unknown" is accepted for just those that the words name"""
    hit, bad, tried = set(), [], 0
    there, at = (3, 5, 9), {'zero': 0, 'front': 1, 'between': 7, 'behind': 12}
    windows = {'Channel: Radio ID': 'Channel', 'Channel: Scan List': 'Channel', 'Hot Key: Call Object': 'HotKey_HotKey', 'Hot Key: Digi Call Type': 'HotKey_HotKey',
               'Zone: A Channel': 'Zone', 'Scan List: Priority Channel 1': 'ScanList', 'Zone: B Channel': 'Zone', 'Scan List: Priority Channel 2': 'ScanList'}
    # here the cell of the export has the number of the line itself: (list of the line, column, other cells), by the other list
    numbered = {**{(f, other): ('Channel', c, {}) for f, (other, c) in C.NAMES.items()}, **{('Hot Key: Content', other): ('HotKey_HotKey', 9, {'c8': kind}) for kind, other in C.CONTENT.items()}}
    windows.update({f: n for (f, _), (n, _, _) in numbered.items()})

    def rows_of(numbers, analog=()):
        return [line(k, c1='N%d' % k, c2='N%d' % k, c4='A-Analog' if k in analog else 'D-Digital') for k in numbers]

    def says(field, condition, lists, record, row, boxes=None, **more):
        """Whether the check takes this condition for shown"""
        m = re.fullmatch(r'(\w+), column "(.*)"', field)
        n = m[1] if m else windows.get(field)
        x, rows = sample(lists={**({n: [row]} if n else {}), **lists}, gone_lines=record, gone_boxes=boxes or {}, members={'1': {'number': 0, 'lines': []}}, **more)
        c = C.Check({field: [condition]}, {}, rows, C.Result('x'))
        c.numbers = {}
        if m:
            k = next(k for (l, k), h in C.GONE_HEADERS.items() if (l, h) == (n, m[2]))
            shown = [C.Gone(C.GONE_CELL[n, k][1], c.places(x, n, 1, k, row), row)]
        else:
            shown = c.shown(x, n, 1, row, field) if n else c.box_places(x, field)
        return c.met(condition, shown) or any(hasattr(s, 'meets') and s.meets(field, condition) for s in shown)
    for (f, q), kind in sorted(kinds.items()):
        words = C.normal(q)
        m, key = C.GONE.fullmatch(words), C.KEY_CALL.fullmatch(words)
        box = f in C.BOXES or f == C.EMERGENCY_ID
        if kind != 'evidence' or not (m or key) or not box and f not in windows and ', column "' not in f:
            continue                                            # Roaming Zone, MEM Zone(B) and 2TONE Decode have tests of their own
        parts = C.Gone.parts(m[1], C.GONE_PARTS) if m else C.Gone.parts(key[2], C.KEY_PARTS)
        other = m[2] if m else 'ContactTalkGroups'
        if box:
            kind_box, name, more = 'Alarm Setting: Analog ENI Type Select', f, {}
            if f == C.EMERGENCY_ID:                              # the number of a line of one list or of the other
                name, more = '%s, %s' % (f, other), {'fields': {kind_box: 'DTMF'}}
            # for an analog emergency channel the lines that are offered are the analog ones, for all other boxes that look at the type the digital ones
            turned = f in C.EMERGENCY and C.EMERGENCY[f] == 'A'
            lines = lambda numbers, apart=(): {other: rows_of(numbers, set(numbers) - set(apart) if turned else apart)}
            for k, state in [(at[w], w) for w in ('front', 'between', 'behind')] + [(0, 'zero')] * (f.startswith('APRS: ')):
                tried += 1
                if says(f, q, lines(there), {}, None, {name: [k]}, **more) != (state in parts):
                    bad.append('%s: a line %s' % (f, state))
            if f.startswith('APRS: ') or f in C.EMERGENCY:
                for k, state in ((2, 'front, not offered'), (7, 'between, not offered'), (12, 'behind, not offered')):
                    tried += 1
                    if says(f, q, lines((*there, k), {k}), {}, None, {name: [k]}) != (state in parts):
                        bad.append('%s: a line %s' % (f, state))
                if says(f, q, lines((1, *there), {1}), {}, None, {name: [2]}):
                    bad.append(f + ': behind the first line of the list and in front of the first that is offered')
            if f in C.EMERGENCY:                                 # Channel VFO A and B are no lines of this list
                tried += 1
                for k, state in ((12, 'behind, not offered'), (7, 'between, not offered')):
                    if says(f, q, lines((*there, k, 4001, 4002), {k}), {}, None, {name: [k]}) != (state in parts):
                        bad.append('%s: a line %s, with the lines 4001 and 4002' % (f, state))
            if more and (says(f, q, lines(there), {}, None, {name: [12]}, fields={kind_box: '5Tone'}) or says(f, q, lines(there), {}, None, {name: [12]}) or says(f, q, lines(there), {}, None, {f: [12]}, **more)):
                bad.append(f + ': accepted with the other type, or without one')
            no = [(lines(there), {}), (lines(there), {name: [5]}), ({other: []}, {name: [5]}), ({}, {name: [1]}), (lines(there), {name: [5, 12]})]
            bad += ['%s: accepted without what shows it (%d)' % (f, i + 1) for i, (l, b) in enumerate(no) if says(f, q, l, {}, None, b, **more) and 'empty' not in parts]
            hit.add((f, q))
            continue
        if (f, other) in numbered:
            n, c, cells = numbered[f, other]
            row = lambda k, **cells_: line(1, **{**cells, 'c%d' % c: str(k), **cells_})
            for state, k in [*at.items(), ('empty', 5)]:
                tried += 1
                if says(f, q, {other: rows_of(there) if state != 'empty' else []}, {}, row(k)) != (state in parts):
                    bad.append('%s: a line %s' % (f, state))
            if says(f, q, {other: rows_of(there)}, {}, row(5)) or says(f, q, {}, {}, row(12)) or cells and says(f, q, {other: rows_of(there)}, {}, row(12, c8='Call')):
                bad.append('%s: accepted though the line is there, the list is not known or the kind is another' % f)
            hit.add((f, q))
            continue
        n = windows.get(f) or f.split(',')[0]
        c = str(C.GONE_CELL[n, C.GONE_FIELD[f] if f in C.GONE_FIELD else next(k for (l, k), h in C.GONE_HEADERS.items() if (l, h) == (n, f.split('"')[1]))][0])
        kinds_of = re.findall('`([^`]*)`', key[1]) if key else ['']
        row = line(1, c3='Digital', c8=kinds_of[0]) if key else line(1)
        for state, k in [*at.items(), ('empty', 5)]:
            tried += 1
            if says(f, q, {other: rows_of(there) if state != 'empty' else []}, {n: {'1': {c: [k]}}}, row) != (state in parts):
                bad.append('%s: a line %s' % (f, state))
        full = {other: rows_of(there)}
        refused = {'no record': (full, {}, row), 'the line is there': (full, {n: {'1': {c: [5]}}}, row), 'another line of the list': (full, {n: {'2': {c: [1]}}}, row),
                   'two lines had the name, one is there': (full, {n: {'1': {c: [1, 5]}}}, row), 'the other list is not known': ({}, {n: {'1': {c: [1]}}}, row)}
        if key:
            refused['another kind of call'] = full, {n: {'1': {c: [1]}}}, line(1, c3='Digital', c8='something')
            for v in kinds_of:
                if says(f, q, full, {}, line(1, c3='Analog', c8=v)) != key[3].startswith('or '):
                    bad.append('%s: %s with Analog' % (f, v))
                # the contact is there: its type is what counts, and two contacts of one name have to be both of a type that the words name
                contacts = lambda *types: {other: [line(k + 1, c2='C', c3=t) for k, t in enumerate(types)]}
                types = ('Private Call', 'Group Call', 'All Call')
                for t in itertools.product(types, types):
                    tried += 1
                    if says(f, q, contacts(*t), {}, line(1, c3='Digital', c4='C', c8=v)) != all('there, ' + w in parts for w in t):
                        bad.append('%s: %s with contacts of the types %s' % (f, v, ' and '.join(t)))
                # an All Call, and another contact that has 16777215 or hasn't: some words are about each All Call, some only about one beside such a contact
                every, beside = 'there, All Call' in parts, 'there, All Call, beside another one' in parts
                for others, near in (((), False), (((2, '16777215', 'All Call'),), True), (((2, '16777215', 'Group Call'),), True), (((2, '7', 'All Call'),), False), (((1, '16777215', 'All Call'),), False),
                                     (((1, '16777215', 'All Call'), (4, '16777215', 'All Call')), True)):
                    tried += 1
                    rows = {1: line(1, c1='5', c2='C', c3='All Call'), **{k: line(k, c1=n, c2='C' if k == 1 else 'D', c3=w) for k, n, w in others}}
                    if says(f, q, {other: [rows[k] for k in sorted(rows)]}, {}, line(1, c3='Digital', c4='C', c8=v)) != (every or near and beside):
                        bad.append('%s: %s with an All Call beside %s' % (f, v, others))
                if says(f, q, contacts('All Call'), {}, line(1, c3='Digital', c4='D', c8=v)):
                    bad.append('%s: %s with a name that no contact has' % (f, v))
        bad += ['%s: accepted though: %s' % (f, k) for k, (l, r, w) in refused.items() if says(f, q, l, r, w)]
        hit.add((f, q))
    # a list without a line, and a box of GPS Roaming that has the number of one
    f = 'GPS Roaming: Zone'
    for q in when.get(f, ()):
        if C.normal(q) == C.NONE % 'Zone':
            def gps(zones, v):
                x, rows = sample(lists={'Zone': rows_of(zones), 'GPSRoaming': []})
                c = C.Check({f: [q]}, {}, rows, C.Result('x'))
                c.numbers = {}
                return any(s.meets(f, q) for s in c.shown(x, 'GPSRoaming', 1, line(1, c1=v), f) if hasattr(s, 'meets'))
            tried += 1
            if not gps((), '0') or gps((1,), '0') or gps((1,), '4') or gps((), ''):
                bad.append(f)
            hit.add((f, q))
    for k in range(1, 9):
        f = 'APRS: Report Channel %d' % k
        for q in when.get(f, ()):
            if C.normal(q) == C.DIGITAL_NONE:
                tried += 1
                if not says(f, q, {'Channel': rows_of((1, 2), (1, 2))}, {}, None, {f: [2]}) or says(f, q, {'Channel': rows_of((1, 2), (1,))}, {}, None, {f: [1]}) or says(
                        f, q, {'Channel': rows_of((1, 2), (1, 2))}, {}, None, {}):
                    bad.append(f + ', none offered')
                hit.add((f, q))
    test('%d conditions that say where the missing line was: of %d places each is accepted just where the words name it, and never without the record' % (len(hit), tried), not bad, '; '.join(bad)[:900])
    return hit


def no_member_tests(when, kinds, sample, line):
    """A cell with a channel that is there but is none of the members: the exports of Channel and of the list show it together"""
    hit, bad, tried = set(), [], 0
    channels = {'Channel': [line(k, c1='N%d' % k, c2='r%d' % k, c3='t%d' % k) for k in (1, 3, 5, 7)] + [line(8, c1='N7', c2='other', c3='t7')]}
    members = {'c2': 'N5|N7', 'c3': 'r5|r7', 'c4': 't5|t7'}
    for (f, q), kind in sorted(kinds.items()):
        words = C.normal(q)
        m = C.GONE.fullmatch(words)
        if kind != 'evidence' or words not in (C.NO_MEMBER, C.B_NO_MEMBER, C.B_NO_MEMBER_TOO) and not (m and m[2] == 'Channel' and 'no member' in (C.Gone.parts(m[1], C.GONE_PARTS) or ())):
            continue
        column = re.fullmatch(r'(\w+), column "(.*)"', f)
        n = column[1] if column else {'Zone': 'Zone', 'Scan List': 'ScanList'}[f.split(':')[0]]
        k = next(k for (l, k), h in C.GONE_HEADERS.items() if (l, h) == (n, column[2])) if column else C.GONE_FIELD[f]
        c = C.GONE_CELL[n, k][0]

        def says(named, lists=channels, **cells):
            row = line(1, **{**members, **{'c%d' % (c + i): v for i, v in enumerate(named)}, **cells})
            x, rows = sample(lists={n: [row], **lists}, members={'1': {'number': 0, 'lines': []}})
            check = C.Check({f: [q]}, {}, rows, C.Result('x'))
            check.numbers = {}
            shown = [C.Gone(C.GONE_CELL[n, k][1], check.places(x, n, 1, k, row), row)] if column else check.shown(x, n, 1, row, f)
            return check.met(q, shown) or any(hasattr(s, 'meets') and s.meets(f, q) for s in shown)
        for what, got, yes in (('another channel that is there', says(('N3', 'r3', 't3')), True), ('the channel on line 1', says(('N1', 'r1', 't1')), words not in (C.B_NO_MEMBER, C.B_NO_MEMBER_TOO)),
                               ('a channel with the name of a member', says(('N7', 'other', 't7')), True), ('a member', says(('N5', 'r5', 't5')), False), ('the last member', says(('N7', 'r7', 't7')), False),
                               ('a name that no channel has', says(('N9', 'r9', 't9')), False), ('a name with other frequencies', says(('N3', 'r5', 't5')), False), ('an empty cell', says(('', '', '')), False),
                               ('no export of Channel', says(('N3', 'r3', 't3'), {}), False), ('no member at all', says(('N3', 'r3', 't3'), c2='', c3='', c4=''), True)):
            tried += 1
            if got != yes:
                bad.append('%s: %s' % (f, what))
        hit.add((f, q))
    test('%d conditions about a channel that is there but is no member: accepted in just the cases that the two exports show, of %d' % (len(hit), tried), not bad, '; '.join(bad)[:900])
    return hit


# What the lists have: contacts of Contact/Talk Groups and of Digital Contact List as (line, number, type), None for a list without an export, then
# what the words of the layout say about it for a contact of Contact/Talk Groups on line 5 and for one of Digital Contact List on line 5. By hand.
ANOTHER, SEVERAL, OTHER_KIND, ONLY_DIGITAL = ('the All Call with 16777215 in ContactTalkGroups is on a line with another number', 'two or more All Calls of ContactTalkGroups have the number 16777215',
                                              'a contact of ContactTalkGroups with the number 16777215 is no All Call', 'no contact of ContactTalkGroups has the number 16777215, but another one of DigitalContactList')
BIG, AC, GC, PC = '16777215', 'All Call', 'Group Call', 'Private Call'
CONTACTS = (
    ('nobody has it', (), (), (), ()),
    ('other numbers only', ((2, '7', AC), (9, '8', GC)), ((3, '9', AC),), (), ()),
    ('one on another line', ((2, BIG, AC),), (), (ANOTHER,), (ANOTHER,)),
    ('one on the line with this number', ((5, BIG, AC),), (), (), ()),
    ('two on other lines', ((2, BIG, AC), (9, BIG, AC)), (), (SEVERAL,), (SEVERAL,)),
    ('two, one on the line with this number', ((5, BIG, AC), (9, BIG, AC)), (), (SEVERAL,), (SEVERAL,)),
    ('a group call on another line', ((2, BIG, GC),), (), (OTHER_KIND,), (OTHER_KIND,)),
    ('a private call on the line with this number', ((5, BIG, PC),), (), (OTHER_KIND,), (OTHER_KIND,)),
    ('one on another line, and a group call', ((2, BIG, AC), (9, BIG, GC)), (), (ANOTHER, OTHER_KIND), (ANOTHER, OTHER_KIND)),
    ('another digital contact only', ((2, '7', AC),), ((3, BIG, AC),), (), (ONLY_DIGITAL,)),
    ('another digital contact only, a private call', (), ((3, BIG, PC),), (), (ONLY_DIGITAL,)),
    ('only the digital contact on this line', (), ((5, BIG, AC),), (), ()),
    ('another digital contact, and one on the line with this number', ((5, BIG, AC),), ((3, BIG, AC),), (), ()),
    ('no export of Contact/Talk Groups', None, ((3, BIG, AC),), (), ()))


def contact_condition_tests(when, kinds, sample, line):
    """An All Call, and which other contacts have the number 16777215: both lists are changed, and the words have to fit what is there"""
    hit, bad, tried, met = set(), [], 0, collections.Counter()
    for (f, q), kind in sorted(kinds.items()):
        words = C.normal(q)
        plain = f in ('Contact/Talk Groups: Call Type', 'Digital Contact List 1: Call Type') and 'Radio ID' in words
        if kind != 'evidence' or not (C.Contacts.words(f, words) or plain):
            continue
        mine = 'ContactTalkGroups' if f.startswith('Contact/') else 'DigitalContactList'
        for (what, contacts, digital, group_words, digital_words), number, call, alert in itertools.product(CONTACTS, (None, '1234567', BIG), (AC, GC, PC), ('None', 'Ring', 'Online Alert', 'Online Reminder')):
            own = next((r for r in (contacts if mine == 'ContactTalkGroups' else digital) or () if r[0] == 5), None)
            if contacts is None and mine == 'ContactTalkGroups' or (number is None) != (own is not None) or own and own[2] != call:
                continue                                        # the line itself is one of those of the situation, or a further one without the number
            if own is None and number == BIG and mine == 'ContactTalkGroups':
                continue                                        # then it is one of the contacts that have it there, and the situation is another one
            number = own[1] if own else number
            row = line(5, c1=number, c3=call, c4=alert) if mine == 'ContactTalkGroups' else line(5, c1=number, c8=call, c9=alert)
            lists = {n: sorted([line(k, c1=v, **{column: w}) for k, v, w in L if (n, k) != (mine, 5)] + [row] * (n == mine), key=lambda r: int(r[0]))
                     for n, L, column in (('ContactTalkGroups', contacts, 'c3'), ('DigitalContactList', digital, 'c8')) if L is not None}
            x, rows = sample(lists=lists)
            c = C.Check({f: [q]}, {}, rows, C.Result('x'))
            c.numbers = {}
            got = any(hasattr(s, 'meets') and s.meets(f, q) for s in c.shown(x, mine, 5, row, f))
            fits = any(w in words for w in (group_words if mine == 'ContactTalkGroups' else digital_words))
            if 'it is no All Call or' in words:
                want = number == BIG and (call != AC or fits)
            elif plain:
                want = number == BIG and call != AC
            else:
                want = call == AC and fits and (not f.endswith('Call Alert') or '`%s`' % alert in words)
            tried += 1
            met[f, q] += got
            if got != want:
                bad.append('%s (%s): %s, %s, %s, number %s' % (f, words[:40], what, call, alert, number))
        # other words, and the words of another field
        for other in (words.replace('16777215', '16777216'), words.replace('two or more', 'three or more'), words.replace(' or ', ' and '), words.replace('no picture', 'one picture')):
            if other != words and C.read_condition(f, other):
                bad.append('%s: known in other words' % f)
        if not plain and any(C.Contacts.words(g, words) for g in ('Hot Key: Digi Call Type', 'Friend List: TG/DMR ID', 'Contact/Talk Groups: Name')):
            bad.append('%s: known for another field' % f)
        hit.add((f, q))
    test('%d conditions about contacts with the number 16777215: in %d situations each is accepted just where the two exports show it, and each is accepted in some' % (len(hit), tried),
         not bad and all(met[q] for q in hit), '; '.join(bad)[:900])
    return hit


def friend_condition_tests(when, line):
    """A friend whose ID the decoder doesn't know: the picture has the friends with the numbers of their lines, and the export has the contacts"""
    f, hit, bad = 'Friend List: TG/DMR ID', set(), []
    people = [['3', 'N3', '777', 'C3'], ['4', 'N4', '888', 'C4']]
    # (what, the types of the contacts 3 and 4, the friends of the window, how many are gone, IDs of the decoder, how many wrong values for each of the two conditions)
    cases = (('a group call', {3: GC, 4: PC}, people, 0, (None, '888'), {'type': 0, 'gone': 1}), ('an All Call', {3: AC, 4: PC}, people, 0, (None, '888'), {'type': 0, 'gone': 1}),
             ('a private call', {3: PC, 4: PC}, people, 0, (None, '888'), {'type': 1, 'gone': 1}), ('one group call, and two without an ID', {3: GC, 4: PC}, people, 0, (None, None), {'type': 1, 'gone': 1}),
             ('a contact that the export does not have', {4: PC}, people, 0, (None, '888'), {'type': 1, 'gone': 1}), ('nobody in the window', {3: GC, 4: PC}, [], 0, (None,), {'type': 1, 'gone': 1}),
             ('a group call that is no friend', {3: PC, 4: PC, 5: GC}, people, 0, (None, '888'), {'type': 1, 'gone': 1}), ('a friend that is gone', {3: PC, 4: PC}, people, 1, ('777', '888', None), {'type': 1, 'gone': 0}))
    own = {q: 'type' if C.normal(q) == C.FRIEND_TYPE else 'gone' for q in when.get(f, ()) if C.read_condition(f, q) == 'evidence'}
    for q, kind in own.items():
        for what, types, friends, gone, ids, wanted in cases:
            r = C.Result('x')
            rows = {'D': [line(k, c8=v) for k, v in types.items()]}
            x = {'friends': copy.deepcopy(friends), 'friends_gone': gone, 'told': {}, 'exports': {'DigitalContactList': 'D'}}
            C.Check({f: [q]}, {}, rows, r).friends(x, [{'line': i + 1, 'fields': {f: {'unknown': 'x'} if v is None else v}} for i, v in enumerate(ids)])
            if bool(r.wrong) != bool(wanted[kind]):
                bad.append('%s, %s: %s' % (kind, what, 'refused' if r.wrong else 'accepted'))
        hit.add((f, q))
    test('%d conditions about friends: each is accepted just where the picture and the export show it, in %d cases' % (len(hit), len(cases)), not bad, '; '.join(bad)[:600])
    return hit


# lines 4001 and 4002, "unless it has A and B is C; or it has ...": cells of the line, and whether another case than those is shown. Written by hand from
# the words of the layout, so that the way in which the check reads them is tested too. Cells that aren't named are those of an ordinary line.
VFO_PLAIN = {'c4': 'A-Analog', 'c6': '12.5K', 'c7': 'Off', 'c8': 'Off', 'c14': 'Carrier', 'c15': 'Off', 'c20': '1', 'c25': 'Off', 'c31': 'Off', 'c36': 'Off', 'c45': '0'}
VFO_CASES = {
    'Channel: Band Width': (({}, False), ({'c4': 'D-Digital'}, False), ({'c6': '25K'}, False), ({'c6': '25K', 'c4': 'D-Digital'}, True), ({'c6': '25K', 'c4': 'D+A TX D'}, True)),
    'Channel: Color Code': (({}, False), ({'c20': '14', 'c45': '2'}, False), ({'c20': '15'}, False), ({'c20': '15', 'c45': '1'}, False), ({'c20': '15', 'c45': '2'}, True), ({'c20': '15', 'c45': '3'}, True)),
    'Channel: DMR MODE': (({}, False), ({'c36': 'On'}, False), ({'c45': '2', 'c36': 'On'}, False), ({'c45': '3', 'c36': 'On'}, False), ({'c45': '2'}, True), ({'c45': '3'}, True), ({'c45': '1'}, True),
                          ({'c45': '1', 'c36': 'On'}, True)),
    'Channel: Optional Signal': (({}, False), ({'c4': 'D+A TX D'}, False), *(({'c15': s, 'c4': t}, t not in ('A-Analog', 'D-Digital')) for s in ('DTMF', '2Tone', '5Tone') for t in (
        'A-Analog', 'D-Digital', 'A+D TX A', 'D+A TX D'))),
    'Channel: Squelch Mode': (({}, False), ({'c14': 'CTCSS/DCS', 'c8': '67.0', 'c25': 'On'}, False), ({'c14': 'CTCSS/DCS', 'c7': '67.0'}, False), ({'c14': 'CTCSS/DCS', 'c8': '67.0'}, True),
                              ({'c14': 'CTCSS/DCS', 'c7': '67.0', 'c25': 'On'}, True), ({'c14': 'CTCSS/DCS'}, True), ({'c14': 'CTCSS/DCS', 'c25': 'On'}, True), ({'c14': 'Optional Signal', 'c15': 'DTMF'}, False),
                              ({'c14': 'Optional Signal'}, True), ({'c14': 'Optional Signal', 'c15': 'DTMF', 'c4': 'A+D TX A'}, True),
                              *(({'c14': s, 'c15': 'DTMF', 'c7': '67.0'}, False) for s in ('CTC/DCS&Optional Signal', 'CTC/DCS|Optional Signal')),
                              *(({'c14': s, 'c15': 'DTMF', 'c8': '67.0', 'c25': 'On'}, False) for s in ('CTC/DCS&Optional Signal', 'CTC/DCS|Optional Signal')),
                              *(({'c14': s, 'c15': o, 'c7': d, 'c4': t}, True) for s in ('CTC/DCS&Optional Signal', 'CTC/DCS|Optional Signal') for o, d, t in (
                                  ('Off', '67.0', 'A-Analog'), ('DTMF', 'Off', 'A-Analog'), ('DTMF', '67.0', 'D+A TX D')))),
    'Channel: Talk Around(Simplex)': (({}, False), ({'c25': 'On'}, False), ({'c31': 'On'}, False), ({'c31': 'On', 'c25': 'On'}, True))}


def vfo_line_tests(when, kinds, line):
    """ "in line 4001, unless it is A": accepted if the export shows another value than A, on that line only"""
    hit, bad = set(), []
    for (f, q), kind in sorted(kinds.items()):
        words = C.normal(q)
        m = C.VFO_TWO.fullmatch(words)
        if m and kind == 'evidence':
            n, away = m[1], '4002' if m[1] == '4001' else '4001'
            if m['names']:
                c, free, names = C.VfoLine.CELLS[f], m['names'].split(' or '), m['list'] in C.VfoLine.NAMES
                if names:
                    tries = [('N5', {'N5'}, 'line'), ('None', {'N5'}, 'none'), ('', set(), 'nothing'), ('', {'N5'}, None), ('N6', {'N5'}, None), ('N5', None, None)]
                else:
                    less = 1 if f in C.R5 else 0
                    tries = [(str(5 - less), {3, 5}, 'line'), (str(1 - less), {3, 5}, 'front'), (str(4 - less), {3, 5}, 'between'), (str(9 - less), {3, 5}, 'behind'), (str(5 - less), set(), 'empty'),
                             ('x', {3}, None), (str(5 - less), None, None)] + ([('0', {3, 5}, 'zero')] if not less else [('100', {3, 5}, 'customize')])
                excepted = lambda state: C.NAMED.get(state) in free or state == 'empty' and C.CUSTOMIZE in free
                got = [C.VfoLine(line(n, **{'c%d' % c: v}), None, lambda q: L).meets(f, q) == (state is not None and not excepted(state)) for v, L, state in tries]
                shows = next((v, L) for v, L, state in tries if state is not None and not excepted(state))
                got.append(not C.VfoLine(line(away, **{'c%d' % c: shows[0]}), None, lambda q: shows[1]).meets(f, q))
            elif f == 'Channel: Channel Name':
                but = re.findall('`([^`]*)`', m['is'])
                tries = [(n, 'another', True), *((n, v, False) for v in but), (away, 'another', False), (n, but[0] + ' ', True)]
                got = [C.VfoLine(line(k, c1=v), None, lambda q: None).meets(f, q) == yes for k, v, yes in tries]
            elif f in VFO_CASES:
                got = [C.VfoLine(line(k, **{**VFO_PLAIN, **cells}), None, lambda q: None).meets(f, q) == (yes and k == n) for cells, yes in VFO_CASES[f] for k in (n, away)]
            else:
                got = [False]                                       # words that have no case here
            if not all(got):
                bad.append('%s, line %s: %s' % (f, n, got))
            hit.add((f, q))
            continue
        m = C.VFO_UNLESS.fullmatch(words)
        if not m or kind != 'evidence':
            continue
        n, away = m[1], '4002' if m[1] == '4001' else '4001'
        if m[2] and f != 'Channel: DMR MODE':
            but = {'no tick': False, 'a tick': True}.get(m[2], m[2].strip('`'))
            other = (not but) if isinstance(but, bool) else but + ' x'
            tries = [(n, other, True), (n, but, False), (n, None, False), (away, other, False)]
            got = [C.VfoLine(line(k), v, lambda q: None).meets(f, q) == yes for k, v, yes in tries]
        elif m[2]:
            tries = [(n, '2', 'Off', True), (n, '0', 'On', True), (n, '0', 'Off', False), (away, '2', 'Off', False)]
            got = [C.VfoLine(line(k, c45=a, c36=b), None, lambda q: None).meets(f, q) == yes for k, a, b, yes in tries]
        else:
            c, names, free = C.VfoLine.CELLS[f], m[4] in C.VfoLine.NAMES, m[3].split(' or ')
            if names:
                tries = [('N5', {'N5'}, 'line'), ('None', {'N5'}, 'none'), ('', set(), 'nothing'), ('', {'N5'}, None), ('N6', {'N5'}, None), ('N5', None, None)]
            else:
                less = 1 if f in C.R5 else 0
                tries = [(str(5 - less), {3, 5}, 'line'), (str(1 - less), {3, 5}, 'front'), (str(4 - less), {3, 5}, 'between'), (str(9 - less), {3, 5}, 'behind'), (str(5 - less), set(), 'empty'),
                         ('x', {3}, None), (str(5 - less), None, None)] + ([('0', {3, 5}, 'zero')] if not less else [('100', {3, 5}, 'customize')])
            got = [C.VfoLine(line(n, **{'c%d' % c: v}), None, lambda q: L).meets(f, q) == (state is not None and C.NAMED.get(state) not in free) for v, L, state in tries]
            got.append(not C.VfoLine(line(away, **{'c%d' % c: tries[0][0]}), None, lambda q: tries[0][1]).meets(f, q))
        if not all(got):
            bad.append('%s, line %s: %s' % (f, n, got))
        hit.add((f, q))
    test('%d conditions of the lines 4001 and 4002: accepted if the export shows another value than the one that is excepted, and not otherwise' % len(hit), not bad, '; '.join(bad)[:900])
    return hit


def asked5_tests(bundle, untouched, work):
    """What "asked5" brought: steps of new kinds, the radius in two units, and three rules that its pictures speak against"""
    say()
    say('== What the samples "asked5" show: new steps, the radius in metres or feet, and cells that the window does not show ==')
    main = os.path.join('added-asked5', 'main')
    out = {}
    path = os.path.join(work, 'asked5-main', 'expected.jsonl')
    where = C.table_lines(path)
    rows = C.Rows(path, where[3])
    for l in where[1]:
        x = json.loads(l)
        if x.get('sample'):
            out[x['sample']] = x
    radius = 'GPS Roaming: Radius'
    feet = {n: {k: v.get(radius) for k, v in out[n]['pictured']['GPSRoaming'].items()} for n in ('asked5-unit-a', 'asked5-unit-b', 'asked5-10-4a')}
    cells = {n: {r_no + 1: int(r[10]) for r_no, r in enumerate(rows[out[n]['exports']['GPSRoaming']])} for n in feet}
    say('The window shows metres with Inch System until a tab of Optional Setting is opened, and feet from then on. The record has the order of the windows.')
    test('both samples that show the radius in both units: no error, the value is the one in feet, and it is the cell divided by 0.3048',
         all(out[n]['metres'] == [] and len(feet[n]) == 6 and all(v == str((cells[n][int(k)] * 20000 + 3048) // 6096) for k, v in feet[n].items()) for n in ('asked5-unit-a', 'asked5-unit-b')))
    n = 'asked5-10-4a'
    test('a sample in which no tab of Optional Setting was opened: the value is that of the cell, and the table names the lines as seen in metres',
         sorted(out[n]['metres']) == list(range(1, 33)) and all(v == str(cells[n][int(k)]) for k, v in feet[n].items()), '%d lines' % len(out[n]['metres']))
    test('no other sample has such lines but %s-4b' % n[:-3], sorted(k for k, x in out.items() if x['metres']) == [n, n[:-1] + 'b'])

    def made(change, name='asked5-unit-a'):
        d = Folder(bundle, work, name, main)
        change(d)
        code, _, lists = d.make(untouched, more=('--open',))
        d.gone()
        return code, lists

    def put(to, of):
        def change(d):
            data = open(os.path.join(d.base, 'pictures', 'asked5-unit-a-first-%s.png' % of), 'rb').read()
            os.remove(d.picture('asked5-unit-a-first-' + to))
            with open(d.picture('asked5-unit-a-first-' + to), 'wb') as f:
                f.write(data)
        return change

    def step(old, new):
        def change(d):
            r = json.load(open(os.path.join(d.base, 'records', d.name + '.json'), encoding='utf-8'))
            for s in r['steps']:
                if s['step'][0] == old:
                    s['step'][0] = new
            d.replace(os.path.join('records', d.name + '.json'), json.dumps(r).encode())
        return change

    def no_start(d):
        r = json.load(open(os.path.join(d.base, 'records', d.name + '.json'), encoding='utf-8'))
        r['windows']['opened_again'] = [x for x in r['windows']['opened_again'] if x[2] != 'the file opened once more']
        d.replace(os.path.join('records', d.name + '.json'), json.dumps(r).encode())

    plain, early, late = made(lambda d: None), made(put('001', '009')), made(put('009', '001'))
    only = lambda lists: [l for l in lists['picture-and-rule-differ'] if radius in l[2]]
    test('the sample as it is: nothing differs', plain[0] == 0 and not only(plain[1]) and not plain[1]['errors'], str(plain[0]))
    test('feet in the window that was opened before Optional Setting: listed as not what the cell has',
         len(only(early[1])) == 1 and only(early[1])[0][1].startswith('asked5-unit-a-first-001') and only(early[1])[0][5] == E.IN_METRES)
    test('metres in a window that was opened after it: an error, since the later picture of the same box has feet', late[0] == 3 and any('another picture' in l[2] for l in late[1]['errors']),
         str(late[0]))
    gone = made(no_start)
    test('a record that does not say where the CPS was started once more: an error', gone[0] == 3 and any('started once more' in l[2] for l in gone[1]['errors']))
    for old, name in (('once-more', 'asked5-unit-a'), ('lines', 'asked5-1-a1')):
        other = made(step(old, old + '-x'), name)
        test('a step "%s-x", which no open sample has: an error' % old, other[0] == 3 and any(old + '-x' in l[2] for l in other[1]['errors']))

    say('Cells that the window does not show. No older plan has a rule for these cases, so a window that was not opened has no source:')
    found, same = collections.defaultdict(set), []
    for n, x in out.items():
        for name, column in (('Channel', 12), ('ContactTalkGroups', 1), ('DigitalContactList', 1), ('HotKey_HotKey', 8)):
            at = {(str(k + 1) if name == 'GPSRoaming' else r[0]): r for k, r in enumerate(rows[x['exports'][name]])}
            for k, fields in rows[x['derived_' + name]]['other'].items():
                for f, (v, case) in fields.items():
                    if case not in (E.OTHER_NUMBER, E.NO_RADIO, E.OTHER_TYPE):
                        continue
                    shown = x['pictured'].get(name, {}).get(k, {}).get(f)
                    shown = shown['text'] if isinstance(shown, dict) else shown
                    if v != ['!', case] or shown == at[k][column]:
                        same.append((n, name, k))
                    if isinstance(shown, str):
                        found[f, case].add((n, k, shown))
    for (f, case), L in sorted(found.items()):
        say('    %s: %s: %d lines in %d samples' % (f, case, len(L), len({q[0] for q in L})))
    test('each case is seen in two samples at least, never does the window show the cell, and none has a value by a rule', not same and len(found) == 4 and all(len({q[0] for q in L}) > 1 for L in found.values()),
         str(same[:3]) if same else '')
    test('the window shows 16777215 for every All Call among them, and the first radio ID for every empty cell',
         all(q[2] == '16777215' for (f, c), L in found.items() if c == E.OTHER_NUMBER for q in L) and
         all(q[2] == rows[out[q[0]]['exports']['RadioIDList']][0][2] for (f, c), L in found.items() if c == E.NO_RADIO for q in L))
    moved = {n: {s['step'][1] for s in json.load(open(os.path.join(bundle, main, 'records', n + '.json'), encoding='utf-8'))['steps'] if s['step'][0] == 'lines'} for n in out}
    test('a list that was imported again with other lines: none of its lines is said to have named a record that is gone',
         any(moved.values()) and not [n for n, L in moved.items() if {c[0] for c in out[n]['gone_cells']} & L or set(out[n]['gone_lines']) & L], '%d samples' % sum(map(bool, moved.values())))


ALL_CALL_LISTS = (('ContactTalkGroups', 3, 4, 'Contact/Talk Groups: '), ('DigitalContactList', 8, 9, 'Digital Contact List 1: '))


def all_call_shown(x, rows):
    """Every All Call of the two lists of contacts in one sample: (list, line, what the window shows by the description in the notes, what a picture shows,
    what the table has for a window that was not opened, where 16777215 is)"""
    lists = {n: rows[x['exports'][n]] if n in x['exports'] else [] for n, *_ in ALL_CALL_LISTS}
    big = {r[0]: r[3] for r in lists['ContactTalkGroups'] if r[1] == E.ALL_CALL}
    for n, kind, alert, first in ALL_CALL_LISTS:
        derived = rows[x['derived_' + n]]
        for r in lists[n]:
            if r[kind] != 'All Call':
                continue
            group = any(k != r[0] and v == 'All Call' for k, v in big.items())
            by_notes = {'Call Type': 'Group Call' if group else 'All Call', 'TG/DMR ID': ('' if r[1] == E.ALL_CALL else r[1]) if group else E.ALL_CALL,
                        'Call Alert': 'Online Alert' if r[alert] == 'Ring' else 'None'}
            seen, other = x['pictured'].get(n, {}).get(r[0], {}), derived['other'].get(r[0], {})
            place = 'not in Contact/Talk Groups' if not big else 'only on a line of Contact/Talk Groups with another number' if r[0] not in big else 'on the line with the same number, and there only' if len(big) == 1 else 'on several'
            yield n, r[0], by_notes, {f: seen.get(first + f) for f in by_notes if first + f in seen}, {f: other.get(first + f, [None])[0] for f in by_notes}, place


# windows that were opened, and whose record names the text that was copied from APRS Map Icon as their source: it has _
COPIED_LOW = {'main': ['wanted-08-a'], 'first-set-main': ['edited-10', 'random-04', 'random-07', 'random-13'], 'first-set-second': ['edited-10', 'random-07'], 'first-set-control': ['edited-10', 'random-07'],
              'second-set-main': ['fresh-random-12'], **{'added-tick-' + b: ['tick-01-a'] for b in ('main', 'second', 'control')}}


def all_call_tests(bundle, untouched, work):
    """What "late" and "allcall" brought: an All Call shows as a group call if Contact/Talk Groups has one with 16777215 on a line with another number"""
    say()
    say('== All Calls in the two lists of contacts: what every picture of them shows, in all sets ==')
    say('The description in the notes about the samples: an All Call shows as Group Call, with the number of the export or nothing for 16777215, if Contact/Talk Groups has an All Call')
    say('with 16777215 on a line with another number. Otherwise it shows as All Call with 16777215. No plan has it as a rule, so a window that was not opened has no source then.')
    sets = [n for n, *_ in (*SETS, *ADDED, *FIRST, *SECOND_SET, *THIRD_SET, *ASKED4, *ASKED5, *LATE_SETS, *ALLCALL)] + ['added-rehearsal3-main']
    count, against, ruled, groups, icons, samples = collections.Counter(), [], [], collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
    for name in sets:
        path = os.path.join(work, name, 'expected.jsonl')
        where = C.table_lines(path)
        rows = C.Rows(path, where[3])
        for l in where[1]:
            x = json.loads(l)
            if not x.get('sample') or 'exports' not in x:
                continue
            for f in E.HIDES_LOW:
                v = x['fields'].get(f)
                icons[name, '_' if isinstance(v, str) and any(c == '_' or c < ' ' for c in v) else 'none' if v == ['!', E.NOT_TO_BE_SEEN] else ''].add(x['sample'])
            for n, line, notes, seen, other, place in all_call_shown(x, rows):
                count[place, 'opened' if 'Call Type' in seen else 'not opened', notes['Call Type']] += 1
                if 'Call Type' in seen:
                    samples[place].add(x['sample'])
                if seen.get('Call Type') == 'Group Call':
                    groups[x['sample']].add((n, line))
                against += ['%s, %s, line %s: %s' % (name, x['sample'], line, f) for f, v in seen.items() if v != notes[f]]
                ruled += ['%s, %s, line %s: %s' % (name, x['sample'], line, f) for f in ('Call Type', 'TG/DMR ID') if notes['Call Type'] == 'Group Call' and other[f][:1] != ['!']]
            rows.kept.clear()
    for (place, how, kind), k in sorted(count.items()):
        say('    16777215 %s, %s, by the description %s: %d All Calls' % (place, how, kind, k))
    opened = sum(k for (_, how, _), k in count.items() if how == 'opened')
    test('no picture speaks against the description', not against and opened > 250, '; '.join(against[:5]) or '%d contacts in windows that were opened again' % opened)
    late = {n for n in groups if n.startswith(('late-', 'allcall-'))}
    test('a group call is shown in %d samples, and only where the description says so' % len(groups), late == {'late-edited-02', 'allcall-g', 'allcall-i', 'allcall-j'} and groups.keys() - late == {'edited-02'},
         ', '.join('%s %d' % (n, len(groups[n])) for n in sorted(groups)))
    test('where the description has Group Call, no value rests on a rule: the picture, or no source', not ruled, '; '.join(ruled[:5]))
    none, low = ({n: sorted(v) for (n, w), v in icons.items() if w == k} for k in ('none', '_'))
    test('APRS Map Icon and APRS Symbol Table: no source in just the windows that nobody opened', none == {'added-tick-' + b: ['tick-01-a-ok', 'tick-01-a-ok-after-1', 'tick-01-a-ok-at-once'] for b in ('main', 'second', 'control')}, str(none)[:600])
    test('_ is expected only where a window was opened and its record names the text that was copied from the box', low == COPIED_LOW, str(low)[:900])

    say('The situations, one by one, with exports that no sample has:')
    AC, GC, big, small = 'All Call', 'Group Call', E.ALL_CALL, '1234567'

    class Lists:
        pass
    def case(contacts, digital, name, line):
        N = Lists()
        N.big = None if contacts is None else {k: t for k, (v, t) in contacts.items() if v == big}
        N.big_digital = {k: t for k, (v, t) in digital.items() if v == big}
        v, t = (contacts if name == 'ContactTalkGroups' else digital)[line]
        return E.all_call_case(name, [line, v], N)
    D, K = 'DigitalContactList', 'ContactTalkGroups'
    for what, got, want in (
            ('the same line of Contact/Talk Groups has it', case({'3': (big, AC)}, {'3': (big, AC)}, D, '3'), None),
            ('another line has it', case({'2': (big, AC)}, {'3': (big, AC)}, D, '3'), E.AS_GROUP),
            ('another line has it, and the cell another number', case({'2': (big, AC)}, {'3': (small, AC)}, D, '3'), E.AS_GROUP),
            ('another line of the same list has it', case({'2': (big, AC), '5': (small, AC)}, {}, K, '5'), E.AS_GROUP),
            ('the All Call that has it itself', case({'2': (big, AC), '5': (small, AC)}, {}, K, '2'), None),
            ('no line has it', case({'2': (small, AC)}, {'3': (small, AC)}, D, '3'), None),
            ('a group call on another line has it', case({'2': (big, GC)}, {'3': (big, AC)}, D, '3'), E.NUMBER_ELSEWHERE),
            ('two lines have it', case({'2': (big, AC), '3': (big, AC)}, {'3': (big, AC)}, D, '3'), E.NUMBER_ELSEWHERE),
            ('only another line of Digital Contact List has it', case({}, {'2': (big, AC), '3': (small, AC)}, D, '3'), E.NUMBER_ELSEWHERE),
            ('no export of Contact/Talk Groups', case(None, {'3': (big, AC)}, D, '3'), E.NUMBER_ELSEWHERE)):
        test('%s: %s' % (what, 'the rule holds' if want is None else 'no source'), got == want)

    say('With altered pictures and exports:')
    name = 'late-edited-02'
    t = Table(os.path.join(work, LATE_SETS[0][0], 'expected.jsonl'), {name})
    x, first = copy.deepcopy(t.samples[name]), ALL_CALL_LISTS[1][3]
    x['pictured'][D]['3'][first + 'Call Type'] = AC
    got = [(n, line, f) for n, line, notes, seen, _, _ in all_call_shown(x, t.rows) for f, v in seen.items() if v != notes[f]]
    test('a picture that showed All Call in line 3 of %s would be found as one against the description' % name, got == [(D, '3', 'Call Type')])

    name, first = 'edited-01', ALL_CALL_LISTS[0][3]            # first set: an All Call whose window was not opened, and another line has 16777215
    d = Folder(bundle, work, name)

    def closed():
        code, made, _ = d.make(untouched, more=('--open',))
        if not made:
            return code, None
        y = made.samples[name]
        return code, [(line, y['pictured'].get(K, {}).get(line), {f: made.shown(y, K, line, first + f) for f in ('Call Type', 'TG/DMR ID')}) for line in lines]
    export = open(os.path.join(d.at, d.export(K)), 'rb').read()
    cells = [l.split(b'","') for l in export.split(b'\r\n')]
    has = [l for l in cells[1:] if len(l) > 3 and l[3] == b'All Call']
    lines = [l[0].strip(b'"').decode() for l in has if l[1] != big.encode()]
    before = closed()
    test('%s, line %s of Contact/Talk Groups, whose window was not opened: no source' % (name, ', '.join(lines)),
         len(lines) == 1 and before[1] is not None and before[1][0][1:] == (None, {'Call Type': ['!', E.AS_GROUP], 'TG/DMR ID': ['!', E.AS_GROUP]}))
    d.replace(d.export(K), export.replace(b'","' + big.encode() + b'","', b'","7654321","'))
    after = closed()
    test('the same with an export in which no line has 16777215: All Call by the rule, and for the number no source, as before', after[1] is not None and after[1][0][1:] == (None, {'Call Type': AC, 'TG/DMR ID': ['!', E.OTHER_NUMBER]}), str(after[0]))
    d.gone()


def vfo_rule_faults(folders, rules):
    """What is wrong with the part of the file of the rules for lines 4001 and 4002, by the pictures of these tables"""
    now, put, out = E.vfo_rules(folders), rules.get('lines 4001 and 4002', {}), []
    for f in sorted(set(now) | set(put)):
        a, b = now.get(f), put.get(f)
        if a is None or b is None or a != b:
            out.append('%s: not what the pictures show%s' % (f, ', %s is against the rule' % ', '.join(a['against']) if a and a['against'] else ''))
    return out


def vfo_rule_tests(bundle, untouched, work):
    """For which fields of lines 4001 and 4002 the rule of the other channels is a source: counted again, and with a picture against it"""
    say()
    say('== Lines 4001 and 4002: the fields for which their pictures show that the rule of the other channels holds ==')
    say('Pictures of open samples only. A field needs two different values of its own, and no picture against the rule. Without that its value has no source.')
    names = ['asked4-main', *(n for n, *_ in THIRD_SET), 'asked5-main']
    folders, rules = [os.path.join(work, n) for n in names], json.load(open(E.RULES_FILE, encoding='utf-8'))
    faults = vfo_rule_faults(folders, rules)
    E.shown_rules()
    L = rules['lines 4001 and 4002']
    fields = ['Channel: ' + f for f in E.FIELDS['Channel'][1]]
    test('the file of the rules has for every field the pictures that these tables have, and none is against the rule', not faults and not any(x['against'] for x in L.values()), '; '.join(faults[:4]))
    left = [f for f in fields if f not in E.VFO_SHOWN]
    test('the rule is used for %d fields, each with two different values at least; not for the others' % len(E.VFO_SHOWN),
         set(E.VFO_SHOWN) <= set(fields) and all(L[f]['values'] >= 2 and len(L[f]['pictures']) >= 2 for f in E.VFO_SHOWN) and all(f not in L or L[f]['values'] < 2 or L[f]['against'] for f in left),
         'not for ' + (', '.join(f.split(': ')[1] for f in left) or 'none'))
    for f in fields:
        x = L.get(f, {'pictures': [], 'values': 0})
        say('    %s: %d values in %d pictures%s' % (f, x['values'], len(x['pictures']), '' if f in E.VFO_SHOWN else '   NOT USED'))
    seen = sorted({p for x in L.values() for p in x['pictures']})
    say('    The pictures: ' + ', '.join(seen))

    # a picture against the rule: the cell of the export is changed in a copy, so that the picture shows something else
    name, field, column = 'asked4-a1-b', 'Channel: Work Alone', 32
    d = Folder(bundle, work, name, os.path.join('added-asked4', 'main'))
    head, *rows = open(os.path.join(d.at, d.export('Channel')), 'rb').read().split(b'\r\n')
    for i, l in enumerate(rows):
        c = l.split(b'","')
        if c[0] == b'"4001':
            c[column] = {b'On': b'Off', b'Off': b'On', b'1': b'0', b'0': b'1'}[c[column]]
            rows[i] = b'","'.join(c)
    d.replace(d.export('Channel'), b'\r\n'.join([head] + rows))
    code, made, lists = d.make(untouched, more=('--open',))
    told = [l for l in lists['vfo-windows'] if l[4] == 'other']
    test('a picture of line 4001 shows another %s than the export says: it is listed as against the rule, and nothing else is' % field.split(': ')[1], [(l[1], l[2]) for l in told] == [(field, '4001')], ', '.join(l[3] for l in told[:3]))
    against = [os.path.join(d.at, 'out')] + folders
    faults = vfo_rule_faults(against, rules)
    test('with this picture the count above fails, and names the field and the picture', len(faults) == 1 and faults[0].startswith(field + ': ') and told[0][3] in faults[0], '; '.join(faults[:3]))
    path = os.path.join(d.at, 'rules.json')
    shutil.copyfile(E.RULES_FILE, path)
    with contextlib.redirect_stdout(io.StringIO()):
        E.put_vfo_rules(path, against)
    before = set(E.VFO_SHOWN)
    E.shown_rules(path)
    test('made anew with this picture, the file of the rules no longer has a rule for that field, and for all others as before', before - set(E.VFO_SHOWN) == {field} and set(E.VFO_SHOWN) <= before)
    E.shown_rules()
    one = [l for l in open(os.path.join(folders[0], 'vfo-windows.tsv'), encoding='utf-8')]
    keep = one[1].split('\t')
    os.mkdir(os.path.join(d.at, 'one'))
    with open(os.path.join(d.at, 'one', 'vfo-windows.tsv'), 'w', encoding='utf-8') as f:
        f.writelines([one[0]] + ['\t'.join([keep[0], keep[1], '4001', 'p%d' % k, 'same', keep[5]]) for k in range(9)])
    got = E.vfo_rules([os.path.join(d.at, 'one')])[keep[1]]
    test('nine pictures that all show one value: no rule', got['values'] == 1 and len(got['pictures']) == 9)
    d.gone()


def chosen_box_tests(work, bench, bundle):
    """--boxes: the record and the export alone don't show that a box names a line that is gone"""
    say()
    say('== The stricter form for boxes whose chosen line is gone (--boxes) ==')
    layout = json.load(open(bench.layout, encoding='utf-8'))
    when = {}
    for f, c in layout['unknown_when']:
        when.setdefault(f, []).append(c)
    numbered = re.compile(r'if it names a line|if there is no zone')
    unknown = {'unknown': 'x'}

    def said(field, want, case, boxes, cell=None, more=()):
        """What becomes of an "unknown" whose condition the record shows: accepted, refused by --boxes, or wrong"""
        one = next((c for c in when.get(field, ()) if numbered.match(c)), 'if it names a line: words of this test, since the layout has none for this box')
        r = C.Result('x')
        row = [''] * 60
        if cell is not None:
            row[C.CHOSEN[field]] = cell
        C.Check({field: [one]}, {}, None, r, boxes).value(field, 'line 1', want, unknown, [C.normal(one)] + ([C.Cells('Channel', row)] if cell is not None else []) + list(more), case)
        return 'accepted' if r.unknown else 'lost' if r.lost else 'wrong' if r.wrong else None
    there = {'text': 'x', 'lines': [5]}
    single, celled = [f for f, c in C.CHOSEN.items() if c is None], [f for f, c in C.CHOSEN.items() if c is not None]
    test('%d boxes and %d kinds of cells are concerned' % (len(C.CHOSEN), len(C.CHOSEN_CELLS)), len(single) == 12 and len(celled) == 2 and len(C.CHOSEN_CELLS) == 8)
    for what, want, case, without, by in (
            ('nobody opened the window: nothing shows what the box names', ['!', 'a case'], None, 'accepted', 'lost'),
            ('a reason of the plan and no picture', ['-', '1'], None, 'accepted', 'lost'),
            ('only a rule tells what the box shows', '', 'a rule', 'accepted', 'lost'),
            ('the picture shows an empty box', '', None, 'accepted', 'accepted'),
            ('the picture shows a line that is there', there, None, 'accepted', 'lost'),
            ('the picture shows a choice that is no line', 'Off', None, 'accepted', 'lost')):
        bad = [f for f in single if (said(f, want, case, False), said(f, want, case, True)) != (without, by)]
        test('%s: %s without the word, %s with it, in each of the 12 boxes without a column' % (what, without, {'lost': 'refused and listed apart', 'accepted': 'accepted'}[by]), not bad, ', '.join(bad))
    for what, cell, by in (('the cell is empty', '', 'accepted'), ('the cell has `None`', 'None', 'lost'), ('the cell has a name', 'x', 'lost')):
        bad = [f for f in celled if (said(f, 'None', 'a rule', False, cell), said(f, 'None', 'a rule', True, cell)) != ('accepted', by)]
        test('a box with a column, and %s: %s' % (what, {'lost': 'refused with the word', 'accepted': 'accepted'}[by]), not bad, ', '.join(bad))
    for what, states, by in (('that channel is there and is no member, so the cell shows what is named', {'no member'}, 'accepted'), ('the line that was named is gone', {'front'}, 'lost'), ('nothing is known about it', set(), 'lost')):
        bad = [f for f in celled if (said(f, 'Off', 'a rule', False, 'x', [C.Gone('Channel', states)]), said(f, 'Off', 'a rule', True, 'x', [C.Gone('Channel', states)])) != ('accepted', by)]
        test('the cell has a name, and %s: %s' % (what, {'lost': 'refused with the word', 'accepted': 'accepted'}[by]), not bad, ', '.join(bad))
    r = C.Result('x')
    C.Check(when, {}, None, r, True).value('AM/FM: FM Work Channel', '', '', unknown, [], None)
    test('an empty box, and the record does not show that the line is gone: wrong with the word too', r.wrong and not r.lost and not r.unknown)
    r = C.Result('x')
    other = next(f for f in when if f not in C.CHOSEN and any(C.normal(c).startswith('if it names a line') for c in when[f]))
    C.Check(when, {}, None, r, True).value(other, '', ['!', 'x'], unknown, [C.normal(next(c for c in when[other] if C.normal(c).startswith('if it names a line')))], None)
    test('a box that is not one of them (%s): as without the word' % other, r.unknown and not r.lost)

    # whole samples, with the decoder
    names = ('asked4-a7-a', 'asked4-a7-c', 'asked4-a6-b', 'asked4-a7-l', 'asked4-a1-b')
    t = Table(os.path.join(work, 'asked4-main', 'expected.jsonl'), set(names))
    want = {'asked4-a7-a': ['AM/FM: FM Work Channel'], 'asked4-a7-c': [], 'asked4-a6-b': ['Alarm Setting: Analog Emergency Channel', 'Alarm Setting: Digital Emergency Channel'],
            'asked4-a7-l': ['Power-on: Startup Channel A', 'Power-on: Startup Channel B'], 'asked4-a1-b': []}
    number = lambda text, words: int(re.search(r'\n(\d+) ' + words, text)[1])
    for n in names:
        data = open(os.path.join(bundle, 'added-asked4', 'main', 'samples', n + '.rdt'), 'rb').read()
        code, plain, a = bench.run(t, t.samples[n], data)
        code_2, rows, b = bench.run(t, t.samples[n], data, more=('--boxes',))
        lost = [w for w in rows if w[2] == C.LOST]
        fits = lambda text, k: number(text, 'values unknown and not solved') + k
        # Where the format doesn't say "unknown" any more, nothing can be lost; then this says so and isn't wrong
        now = [f for f in want[n] if f in {w[0] for w in lost}]
        test('%s: refused by the word alone: %s; nothing else changes, and both numbers are in the report' % (n, ', '.join(now) or 'nothing'),
             sorted(w[0] for w in lost) == sorted(now) and [w for w in rows if w[2] != C.LOST] == plain and '--boxes' not in a and fits(a, 0) == fits(b, len(lost)) and
             number(b, 'values unknown and refused by the stricter form') == len(lost) and re.search(r'compared, (\d+) wrong', a)[1] == re.search(r'compared, (\d+) wrong', b)[1] and
             code_2 == (1 if code or lost else 0), '%d refused, %d expected with the format of 2026-12-31' % (len(lost), len(want[n])))

    # cells of an export: a decoder that says "unknown" where the record names a line that is gone, and the cell shows what is named now
    # An empty cell has the line that it named. Words that say where the missing line was are met only if it was there, and not at all by a cell that
    # names something else; then the "unknown" is wrong with the word and without it.
    for name, folder, n, strict, listed, line, columns, kept in (
            ('main', 'main', 'edit-channel-cut-2', False, 'ScanList', 1, (10, 11, 12), None), ('third-set-main', os.path.join('third-set', 'main'), 'third-edited-01', True, 'Channel', 3, (23,), None),
            ('third-set-main', os.path.join('third-set', 'main'), 'third-edited-02', True, 'RoamingZone', 8, (2,), None),
            ('asked4-main', os.path.join('added-asked4', 'main'), 'asked4-a3-f', False, 'Zone', 21, (8, 9, 10), 55)):
        t = Table(os.path.join(work, name, 'expected.jsonl'), {n})
        data = open(os.path.join(bundle, folder, 'samples', n + '.rdt'), 'rb').read()
        p = os.path.join(work, 'fake-boxes.py')
        with open(p, 'w') as f:
            f.write(FAKE % {'decoder': bench.decoder, 'change': "for c in %r:\n    next(l for l in L[%r]['lines'] if l['line'] == %d)['export'][c] = {'unknown': 'x'}" % (columns, listed, line)})
        got = {}
        for word in ((), ('--boxes',)):
            _, plain, _ = bench.run(t, t.samples[n], data, strict=strict, more=word)
            _, faked, _ = bench.run(t, t.samples[n], data, p, strict=strict, more=word)
            got[word] = [w for w in faked if w not in plain]
        os.remove(p)
        cells = [('%s, column %d' % (listed, c), 'line %d' % line, C.LOST) for c in columns]
        there = [int(q[0]) for q in t.rows[t.samples[n]['exports']['Channel']]]
        place = 'in front of the first one' if kept and kept < min(there) else 'behind the last one' if kept and kept > max(there) else 'between two others'
        said_of = {C.normal(c) for h in (C.GONE_HEADERS[listed, q] for q in columns) for c in when.get('%s, column "%s"' % (listed, h), ())}
        fits = any(c.startswith("if it names a line that doesn't exist") or kept and 'missing ' + place in c for c in said_of)
        test('%s, line %d, %s %s, %s: "unknown" is %s' % (listed, line, 'columns' if len(columns) > 1 else 'column', ', '.join(map(str, columns)),
             'an empty cell, the line was %s' % place if kept else 'a cell that names something else',
             'accepted without the word, and %s with it' % ('accepted' if kept else 'refused') if fits else 'wrong without the word and with it, by the words of this layout'),
             got[()] == [] and sorted(got[('--boxes',)]) == sorted([] if kept else cells) if fits else
             got[()] == got[('--boxes',)] and sorted(w[:2] for w in got[()]) == sorted(c[:2] for c in cells) and not any(w[2] == C.LOST for w in got[()]), '%d refused' % len(got[('--boxes',)]))


def zone_box_tests(bundle, work, bench):
    """Work Mode, MEM Zone(B), where the zone that it names isn't there"""
    say()
    say('== MEM Zone(B) without a zone on line 1 ==')
    box, words = 'Work Mode: MEM Zone(B)', C.ZONE_B

    class Sam:
        def __init__(self, before, now):
            row = lambda k: [str(k), 'Z%d' % k]
            self.steps, self.exports = [{'step': ['import', {'Zone': [row(k) for k in before]}]}], {'Zone': [row(k) for k in now]}
    state = lambda named, before, now: E.states(Sam(before, now), {'rows': {}, 'fields': {}}, {box: named}, {}, {}).get(box)
    met = lambda s: C.Check.met(words, C.Check.states({'fields': {}, 'states': {box: s} if s else {}}, box))
    tried = {'between two others': (state('Z5', (3, 5, 8), (3, 8)), True), 'behind the last': (state('Z8', (3, 5, 8), (3, 5)), True), 'in front of the first': (state('Z3', (3, 5, 8), (5, 8)), False),
             'still there': (state('Z5', (3, 5, 8), (3, 5)), False), 'nobody chose one': (state('', (3, 5, 8), (3, 8)), False), 'no zone at all': (state('Z5', (3, 5, 8), ()), False)}
    bad = [k for k, (s, yes) in tried.items() if met(s) != yes]
    test('"unknown" is accepted for a chosen zone that is missing between two others or behind the last, and in no other case', not bad, ', '.join(bad))
    base = os.path.join(bundle, 'added-zonebox', 'main')
    names = sorted(n[:-5] for n in os.listdir(os.path.join(base, 'records')))
    t = Table(os.path.join(work, 'added-zonebox-main', 'expected.jsonl'), set(names))
    for n in names:
        x, data = t.samples[n], open(os.path.join(base, 'samples', n + '.rdt'), 'rb').read()
        zones = t.rows[x['exports']['Zone']]
        own = all(x['fields'][f] == {**x['fields'][f], 'text': zones[0][1], 'lines': [int(zones[0][0])]} for f in (box, 'Work Mode: MEM Zone(A)'))
        test('%s: both boxes are expected as the first picture shows them, with the first zone, which is not on line 1' % n, own and zones[0][0] != '1')
        code, wrong, _ = bench.run(t, x, data)
        test('%s: passed' % n, code == 0 and wrong == [])
        y = copy.deepcopy(x)
        y['fields'][box].update(text=zones[1][1], lines=[int(zones[1][0])])
        code, wrong, _ = bench.run(t, y, data)
        test('%s, with the second zone expected in MEM Zone(B): that box is wrong, and nothing else' % n, code == 1 and [w[0] for w in wrong] == [box])
        p = os.path.join(work, 'fake-zone-%s.py' % n)
        with open(p, 'w') as f:
            f.write(FAKE % {'decoder': bench.decoder, 'change': "F['%s'] = {'unknown': 'x'}" % box})
        code, wrong, _ = bench.run(t, x, data, p)
        os.remove(p)
        test('%s, and the decoder says "unknown" there: wrong' % n, code == 1 and [w[0] for w in wrong] == [box])

def new_condition_tests(bundle, work, bench, jobs):
    """Conditions with a number or with other lines in them: accepted where the exports, the record or the pictures show them, and nowhere else"""
    say()
    say('== Conditions for "unknown" that need more than the cells of one line ==')
    test('two factors give another number of feet for 88 numbers of metres up to 30000, as the layout says', sum(C.two_feet(str(i)) for i in range(30001)) == 88)
    names = ('pair-36-ba', 'pair-36-ab', 'wanted-09-feet-then-meter', 'wanted-09-meter-then-feet', 'wanted-08-a')
    t = Table(os.path.join(work, 'main', 'expected.jsonl'), set(names))
    test('the feet that were typed are known only if they were typed as feet', [t.samples[n]['feet'] for n in names] == [123, None, 1000, None, None],
         str([t.samples[n]['feet'] for n in names]))
    t = Table(os.path.join(work, 'first-set-main', 'expected.jsonl'), {'edited-02', 'random-05', 'random-15'})
    data = {n: open(os.path.join(bundle, 'first-set', 'main', 'samples', n + '.rdt'), 'rb').read() for n in t.samples}
    kind, ident, alt, feet, am = 'Digital Contact List 1: Call Type', 'Digital Contact List 1: TG/DMR ID', 'APRS: Aprs Alt Data', 'GPS Roaming: Radius', 'AMAir, column 1'
    inch = "k = [l for l in T['GPSRoaming']['lines'] if l['line'] == %d][0]; k['fields']['GPS Roaming: Radius'] = {'unknown': 'x'}"
    contact = "k = [l for l in L['DigitalContactList']['lines'] if l['line'] == %d][0]; k['fields']['%s'] = {'unknown': 'x'}"
    high = "F['APRS: Aprs Alt Data'] = {'unknown': 'x'}"
    air = "L['AMAir']['lines'][0]['export'][1] = {'unknown': 'x'}"

    def typed(n, unit=None):
        def change(x):
            x['feet'] = n
            if unit:
                x['fields'][alt + ' unit'] = unit
        return change

    def fifth(x):
        k = t.rows[x['exports']['AMAir']][0][0]
        t.set_shown(x, 'AMAir', k, 'AM Air: Frequency[MHz]', t.shown(x, 'AMAir', k, 'AM Air: Frequency[MHz]')[:-1] + '3')

    same = lambda x: None
    words = {f: {C.normal(c) for c in l} for f, l in conditions(json.load(open(bench.layout, encoding='utf-8'))).items()}
    gap, gap_id, either = C.GAP[kind] in words.get(kind, ()), C.GAP[ident] in words.get(ident, ()), C.METRES_OR_FEET in words.get(feet, ())
    two, five = C.TWO_FEET in words.get(feet, ()), C.FIFTH in words.get('AMAir, column "Frequency[MHz]"', ())
    say('The layout has words for: %s' % ', '.join(w for w, yes in (('an All Call behind a missing line', gap), ('its TG/DMR ID', gap_id), ('metres or feet', either), ('two factors for feet', two), ('a fifth decimal of AM Air', five)) if yes))
    said = {f: {q for q in words.get(f, ()) if C.Contacts.words(f, q) and SEVERAL in q and OTHER_KIND in q and 'Radio ID' not in q} for f in (kind, ident)}

    def groups(*more, others=True):
        # the export of Contact/Talk Groups with further lines that have 16777215, or without those it has; the decoder's own lines differ then, and that is no "unknown"
        def change(x):
            rows = [list(r) for r in t.rows[x['exports']['ContactTalkGroups']] if others or r[1] != BIG]
            t.set_rows(x, 'exports', 'ContactTalkGroups', rows + [[str(900 + k), BIG, 'N%d' % k, call, 'None'] for k, call in more])
        return change
    nobody, step = {'GPS/Ranging: Distance Unit': ['-', '1']}, lambda yes: lambda x: (x['fields'].update(nobody), x.update(inch_by_record=yes))
    todo = [  # (what, sample, what the decoder says, change of the table, field, whether it is accepted)
        ('Call Type of an All Call behind a missing line', 'edited-02', contact % (3, kind), same, kind, gap),
        ('its TG/DMR ID', 'edited-02', contact % (3, ident), same, ident, gap_id),
        ('Call Type of an All Call, no line missing in front', 'random-05', contact % (1, kind), same, kind, False),
        *(('%s of an All Call, and Contact/Talk Groups has %s' % (short, how), 'edited-02', contact % (3, field), change, field, yes and bool(said[field]))
          for short, field in (('Call Type', kind), ('TG/DMR ID', ident)) for how, change, yes in (
              ('one with 16777215 on another line', groups(), False), ('two with 16777215', groups((7, 'All Call')), True), ('a group call with 16777215 besides', groups((7, 'Group Call')), True),
              ('nobody with 16777215, and no other digital contact has it', groups(others=False), False))),
        ('its TG/DMR ID, no line missing in front', 'random-05', contact % (1, ident), same, ident, False),
        ('Call Type of another contact behind the missing line', 'edited-02', "k = [l for l in L['DigitalContactList']['lines'] if l['line'] > 3 and l['export'][8] != 'All Call'][0]; k['fields']['%s'] = {'unknown': 'x'}" % kind, same, kind, False),
        ('Radius in feet, the factors give two numbers', 'random-15', inch % 8, same, feet, two or either),
        ('Radius in feet, they give the same number', 'random-15', inch % 1, same, feet, either),
        ('Radius in metres', 'random-15', inch % 8, lambda x: x['fields'].update({'GPS/Ranging: Distance Unit': 'Metric'}), feet, False),
        ('Radius, and no picture and no step has the unit', 'random-15', inch % 8, step(False), feet, False),
        ('Radius, no picture of the unit, and a step that confirmed Inch System', 'random-15', inch % 8, step(True), feet, either),
        ('altitude in metres, typed in metres', 'random-15', high, same, alt, False),
        ('altitude in metres, 625 feet typed before: what was typed does not prove what the file has', 'random-15', high, typed(625, 'Meter'), alt, False),
        ('altitude in metres, 812 feet typed before: the same', 'random-15', high, typed(812, 'Meter'), alt, False),
        ('altitude in metres, 1000 feet typed before', 'random-15', high, typed(1000, 'Meter'), alt, False),
        ('altitude in feet, 625 typed', 'random-15', high, typed(625, 'Feet'), alt, False),
        ('frequency of an AM Air line, four decimals in the window', 'random-15', air, same, am, False),
        ('the same, a fifth decimal in the window', 'random-15', air, fifth, am, five)]

    def one(job):
        what, name, says, change, field, _ = job
        x = copy.deepcopy(t.samples[name])
        change(x)
        p = os.path.join(work, 'fake-%s.py' % hashlib.sha256(what.encode()).hexdigest()[:12])
        with open(p, 'w') as f:
            f.write(FAKE % {'decoder': bench.decoder, 'change': says})
        code, wrong, _ = bench.run(t, x, data[name], p, strict=True)
        os.remove(p)
        line = re.search(r"\['line'\] == (\d+)", says)            # the decoder can say "unknown" for other lines by itself; they are judged for themselves
        return code, [w for w in wrong or () if w[0] == field and w[2].startswith('unknown') and (line is None or w[1] == 'line ' + line[1])]
    for (what, name, _, _, _, accepted), (code, wrong) in zip(todo, jobs.map(one, todo)):
        test('"unknown" for %s (%s): %s' % (what, name, 'accepted' if accepted else 'a wrong value'), code in (0, 1) and len(wrong) == (0 if accepted else 1), 'exit code %d' % code)


def set_tests(bundle, untouched, work, bench, jobs):
    """What a folder of samples can have in it besides, or lack"""
    say()
    say('== Files and folders that are not as they should be ==')
    d = Folder(bundle, work)
    code, table, _ = d.make(untouched)
    x = table.samples[EVERY]
    data = open(os.path.join(bundle, 'first-set', 'main', 'samples', EVERY + '.rdt'), 'rb').read()
    code, wrong, report = bench.run(table, x, data, strict=True)
    normal = wrong
    whole = code
    test('the check of this one sample, strict: it ends, and has a report', code in (0, 1) and report.rstrip().endswith('PASSED'), '%d wrong values' % len(wrong))
    for what, change, wanted in (
            ('the two baselines beside the samples', {'baseline-new.rdt': data, 'baseline-filled.rdt': data}, (0, 1)),
            ('another kind of file beside them', {'list.txt': b'x', 'a.rdt.part': b'x'}, (0, 1)),
            ('an .rdt file that the table does not name', {'another.rdt': data}, (2,)),
            ('the file is missing', {EVERY + '.rdt': None}, (2,)),
            ('one bit of the file is changed', {EVERY + '.rdt': data[:-1] + bytes([data[-1] ^ 1])}, (2,))):
        code, wrong, report = bench.run(table, x, data, strict=True, files=change)
        test(what + (': nothing is decoded, no report, exit code 2' if 2 in wanted else ': the same result as without'),
             code in wanted and (code == 2 and wrong is None and not report or code != 2 and wrong == normal))
    for what, change in (('no lines of samples', lambda l: l[:-2] + l[-1:]), ('the first line gone', lambda l: l[1:]), ('the last line gone', lambda l: l[:-1]), ('cut off in the last line', lambda l: l[:-1] + [l[-1][:len(l[-1]) // 2]]),
                         ('one digit in the lines of a list changed', lambda l: l[:1] + [l[1].translate({48: 49})] + l[2:] if '0' in l[1][100:] else l[:1] + [l[1][:-3] + '0' + l[1][-3:]] + l[2:]),
                         ('the rows of a list gone', lambda l: l[:1] + l[2:])):
        code, wrong, report = bench.run(table, x, data, strict=True, lines=change)
        test('the table is damaged, %s: exit code 2, no report' % what, code == 2 and wrong is None and not report)
    code, wrong, report = bench.run(table, x, data, strict=False, refuse=True)
    test('a table that was made with --open is refused without it', code == 2 and not report)
    code, wrong, report = bench.run(table, x, data, strict=True, unread=1)
    test('a table with a value that nobody has read is refused', code == 2 and not report)
    code, wrong, report = bench.run(table, x, data, strict=True, more=('--look',))
    test('--look: no decoder is run, and there is no report', code == 0 and wrong is None and not report)

    code, wrong, report = bench.run(table, x, data, strict=True, relative=True)
    test('the check with relative paths: the same result', code in (0, 1) and wrong == normal)
    code, made, _ = d.make(untouched, cwd=os.path.dirname(d.at), relative=True, out='out2')
    test('the table with relative paths: the same', code == 0 and same_table(made, table))
    # the same sample under a name as the second set has them
    new = 'fresh-' + EVERY
    f = Folder(bundle, work)
    for k in ('exports', 'records', 'pictures'):
        for p in os.listdir(os.path.join(f.at, k)):
            os.rename(os.path.join(f.at, k, p), os.path.join(f.at, k, 'fresh-' + p))
    r = json.load(open(os.path.join(f.at, 'records', new + '.json'), encoding='utf-8'))
    os.remove(os.path.join(f.at, 'records', new + '.json'))
    with open(os.path.join(f.at, 'records', new + '.json'), 'w', encoding='utf-8') as g:
        json.dump(dict(r, id=new), g)
    f.name = new
    code, made, _ = f.make(untouched)
    test('a sample whose name begins with "fresh-": the same table', code == 0 and dict(made.samples[new], sample=EVERY) == x)
    f.gone()
    for p in ('baseline-new', 'baseline-filled', '.hidden', '__MACOSX'):
        os.mkdir(os.path.join(d.at, 'exports', p))
    open(os.path.join(d.at, 'exports', 'Thumbs.db'), 'w').close()
    code, made, _ = d.make(untouched)
    test('folders of the baselines and hidden ones, and a file, beside the exports of the sample: the same table', code == 0 and same_table(made, table))
    code, made, _ = d.make(untouched, more=('--count', '2'))
    test('another number of samples than --count: exit code 2', code == 2 and made is None)
    code, _, _ = d.make(untouched, more=('--jobs', '1'))
    test('an argument that is given twice: exit code 2', code == 2)
    d.gone()

    sam, values = everything_read(bundle)
    pic, field, px, py = next(s for w, s in spots_of(sam).items() if w.startswith('radioid/') and w.endswith('a box'))
    d = Folder(bundle, work)
    d.paint([(pic, px, py)])
    text = E.spelled(values[pic, field])
    other = d.reading('other.tsv', [(pic, field, text, C.sha(os.path.join(d.base, 'pictures', pic + '.png')))])     # the picture of this name in another build
    code, made, lists = d.make(untouched, other, other)
    test('a reading of a picture of the same name in another build: it is not used, and that is listed', code == 1 and made is None and len(lists['readings-not-used']) == 2
         and [l[1:3] for l in lists['unread']] == [(pic, field)])
    a = d.reading('a.tsv', [('picture', 'field', 'text'), (pic + '.png', field, text), (pic, 'RadioID: No such field', 'x')])
    code, made, lists = d.make(untouched, a, a)
    test('a reading that nobody needs, a line with headings, a name with .png: they stop nothing', code == 0 and same_table(made, table), '%d not used' % len(lists['readings-not-used']))
    d.gone()

    when = {}
    for f, c in json.load(open(bench.layout, encoding='utf-8'))['unknown_when']:
        when.setdefault(f, []).append(c)

    def lack(job):
        what, change, fair = job
        error = not what.startswith(('no line in', 'windows were', 'the record has no texts'))
        d = Folder(bundle, work)
        change(d)
        code, made, lists = d.make(untouched)
        asked = len(lists.get('unread', ()))
        if asked:                                       # a name that is cut off in its box, and no export that completes it
            r = d.reading('a.tsv', [l[:2] + (E.spelled(values[l[:2]]),) + l[3:4] for l in lists['to-read']])
            code, made, lists = d.make(untouched, r, r)
        d.gone()
        if code not in (0, 3) or made is None:
            return False, 'exit code %d, %d not done' % (code, len(lists.get('samples-not-done', ())))
        errors = len(lists['errors'])
        code, wrong, report = bench.run(made, made.samples[EVERY], data, strict=True)
        more = [w for w in wrong or () if w not in normal]
        # an "unknown" whose condition only this export can show is refused without it, as it has to be
        m = re.match(r'no export of (\w+)$', what)
        alone = [w for w in more if m and w[2].startswith('unknown, but') and any('list %s' % m[1] in c for c in when.get(w[0], ()))]
        more = [w for w in more if w not in alone]
        as_before = what.startswith('the record has no texts')              # no value comes from them, so the result is that of the whole record
        return code == (whole if as_before else 1) and report.rstrip().endswith('\nNOT PASSED' if code else '\nPASSED') and not (fair and more) and bool(errors) == error, '%s%d values for people, %d errors of the sample' % (
            '%d more wrong values, as %s; ' % (len(more), more[0][0]) if more else
            '%d "unknown" refused, since only this export shows the condition: %s; ' % (len(alone), ', '.join(sorted({w[0] for w in alone}))) if alone else '', asked, errors)
    raw = lambda d, n: open(os.path.join(d.base, 'exports', EVERY, n + '.CSV'), 'rb').read()

    def without(*names):
        return lambda d: [d.replace(d.export(n), None) for n in names]

    def last_gone(*names):
        def change(d):
            for n in names:
                head, *lines = raw(d, n).split(b'\r\n')[:-1]
                d.replace(d.export(n), b'\r\n'.join([head] + lines[:-1]) + b'\r\n')
        return change

    def no_lines(*names):
        return lambda d: [d.replace(d.export(n), raw(d, n).split(b'\r\n')[0] + b'\r\n') for n in names]

    def record(change):
        def do(d):
            r = json.load(open(os.path.join(d.base, 'records', EVERY + '.json'), encoding='utf-8'))
            change(r)
            d.replace(os.path.join('records', EVERY + '.json'), json.dumps(r).encode())
        return do
    lists_ = sorted(sam.exports)
    def no_pictures(d):
        for p in os.listdir(os.path.join(d.at, 'pictures')):
            os.remove(os.path.join(d.at, 'pictures', p))
    todo = [('no export of %s' % n, without(n), True) for n in lists_] + [
        ('no export of any list', without(*lists_), True), ('the export of Zone is cut off', lambda d: d.replace(d.export('Zone'), raw(d, 'Zone')[:-20]), True),
        ('the file of the export of Zone is empty', lambda d: d.replace(d.export('Zone'), b''), True),
        ('no line in the exports of Zone, DTMFEncode and RoamingChannel', no_lines('Zone', 'DTMFEncode', 'RoamingChannel'), False),
        ('no line in any export', no_lines(*[n for n in lists_ if n not in E.EMPTY_EXPORT]), False),
        ('windows were opened whose lines are gone', last_gone('Channel', 'Zone', 'ScanList', 'ContactTalkGroups', 'AMAir', 'RadioIDList'), False),
        ('the record has no texts, no "same" and no "other"', record(lambda r: [x.pop(k, None) for x in r['read_again'] for k in ('texts', 'same', 'other')]), True),
        ('the record names a window that no open sample has', record(lambda r: r['read_again'].append({'window': 'another', 'tab': '', 'row': 1, 'no': None, 'same': [], 'other': [], 'texts': {}})), True),
        ('the record names no window that was opened again', record(lambda r: r.update(read_again=[])), True),
        ('no picture at all', no_pictures, True)]
    for (what, _, fair), (ok, more) in zip(todo, jobs.map(lack, todo)):
        test(what + ': the table is made, and the check ends ' + ('as with the texts' if 'no texts' in what else 'with "not passed"') + (' without another wrong value' if fair else ''), ok, more)


def own_tests(bundle, untouched, work, bench):
    layout, dec = json.load(open(bench.layout, encoding='utf-8')), module(bench.decoder, 'decoder')
    with concurrent.futures.ThreadPoolExecutor(3) as jobs:
        table = Table(os.path.join(work, 'main', 'expected.jsonl'), {RICH, FILLED, COLUMN})
        files = {n: open(os.path.join(bundle, 'main', 'samples', n + '.rdt'), 'rb').read() for n in (RICH, FILLED, COLUMN)}
        C.SHARED.update(rows=table.rows, choices=json.load(open(C.choices_file(), encoding='utf-8'))['choices'], when=conditions(layout))
        normal = {}
        for n in files:
            d = C.decode(bench.decoder, bench.layout, os.path.join(bundle, 'main', 'samples', n + '.rdt'), work)
            r = C.Result(n, Listed())
            C.compare(table.samples[n], d, r)
            normal[n] = json.dumps(plain_answer(d), sort_keys=True), list(r.file), r
        x, changed = agreed(table, RICH, None, normal[RICH][1])

        say()
        say('== The check passes when everything is right ==')
        say('Sample %s. For this and the next parts, %d values of its table that are known to differ were set to what the decoder says.' % (RICH, changed))
        code, wrong, report = bench.run(table, x, files[RICH])
        test('passed, exit code 0', code == 0 and wrong == [] and report.rstrip().endswith('\nPASSED'))
        if changed:
            code, wrong, _ = bench.run(table, table.samples[RICH], files[RICH])
            test('with the known differences: not passed, exit code 1', code == 1)
        texts = {r[1] for n in ('Channel', 'ContactTalkGroups', 'Zone') for r in table.rows[x['exports'][n]] if len(r[1]) > 5 and not r[1].startswith('Channel VFO ')}
        texts |= {v for L in x['lines'].values() if isinstance(L, dict) for row in L.values() for f, v in row.items() if 'Encryption' in f and isinstance(v, str) and len(v) > 5}
        test('the report has none of %d names and keys of the sample' % len(texts), not any(t in report for t in texts))

        say()
        say('== One value of that table altered ==')
        say('Each time the exit code has to be 1, and the altered value among those named as wrong.')
        A = altered_values(table, x)
        for (kind, what, y, field), (code, wrong, _) in zip(A, jobs.map(lambda a: bench.run(table, a[2], files[RICH]), A)):
            test('%s; %s' % (kind, what), code == 1 and any(w[0] == field for w in wrong or ()), '%d wrong' % len(wrong or ()))

        say()
        say('== The table of another sample ==')
        y = copy.deepcopy(table.samples[FILLED])
        code, wrong, _ = bench.run(table, y, files[RICH])
        test('file of %s, table of %s' % (RICH, FILLED), code == 1, '; '.join(sorted({w[2] for w in wrong})))
        y.pop('sha256')
        code, wrong, _ = bench.run(table, y, files[RICH])
        test('the same, SHA-256 of the file not looked at', code == 1 and len(wrong) > 100, '%d wrong' % len(wrong))

        say()
        say('== Damaged files (the table without the SHA-256 of the file, so that the decoder has to notice) ==')
        y = copy.deepcopy(x)
        y.pop('sha256')
        data = files[RICH]
        for what, b in (('cut off in the middle', data[:len(data) // 2]), ('cut off by one byte', data[:-1]), ('empty', b''), ('one byte 0 at the end', data + b'\0'),
                        ('a text at the end', data + b'text'), ('the file twice', data + data), ('no file', None)):
            code, wrong, _ = bench.run(table, y, b)
            test(what, code == 1 and [w[0] for w in wrong] == ['file'], '; '.join(w[2] for w in wrong))
        code, wrong, _ = bench.run(table, x, data[:-1] + bytes([data[-1] ^ 1]))
        test('one bit changed, table with the SHA-256', code == 1, '; '.join(w[2] for w in wrong))

        say()
        say('== Decoders that do something wrong ==')

        def fake(a):
            what, change, field = a
            p = os.path.join(work, 'fake-%s.py' % hashlib.sha256(what.encode()).hexdigest()[:12])
            with open(p, 'w') as f:
                f.write(FAKE % {'decoder': bench.decoder, 'change': change})
            got = bench.run(table, x, files[RICH], p)
            os.remove(p)
            return got
        for (what, _, field), (code, wrong, _) in zip(FAKES, jobs.map(fake, FAKES)):
            right = code == 1 and bool(wrong) and (field is None or any(w[0] == field for w in wrong))
            test(what, right, '%d wrong' % len(wrong or ()))
        old, C.SECONDS = C.SECONDS, 2
        p = os.path.join(work, 'fake-slow.py')
        with open(p, 'w') as f:
            f.write('import time\ntime.sleep(60)\n')
        try:
            C.decode(p, bench.layout, p, work)              # a short file: the time grows with its length
            test('does not end', False)
        except C.Broken as e:
            test('does not end', 'did not end' in str(e))
        C.SECONDS = old
        os.remove(p)
        d = tempfile.mkdtemp(dir=work)
        say('  An old output cannot be taken for a new one: every file is decoded in a new folder of its own, which is removed afterwards.')
        os.rmdir(d)

        say()
        say('== Copies with one byte changed ==')
        for n, what in ((FILLED, 'the baseline "filled" (the file of %s, which is the same)' % FILLED), (COLUMN, COLUMN)):
            if n == FILLED:
                same = C.sha(os.path.join(bundle, 'main', 'samples', 'baseline-filled.rdt')) == hashlib.sha256(files[n]).hexdigest()
                test('%s has the file of the baseline' % n, same)
            got, parts = random_copies(bench, dec, layout, table, n, files[n], normal[n], jobs)
            c = collections.Counter(g[2] for g in got)
            say('  %d copies of %s, %d bytes' % (len(got), what, len(files[n])))
            say('    %4d the decoder refuses the file' % c['error'])
            say('    %4d the check finds at least one other value' % c['value'])
            say('    %4d the decoder gives another value, but it is one that is not compared' % c['not compared'])
            say('    %4d nothing changes, and the layout names the place as unknown or without a value (%.1f %%)' % (c['named'], 100 * c['named'] / len(got)))
            for w, k in sorted(collections.Counter(g[3] for g in got if g[2] == 'named').items()):
                say('           %4d %s' % (k, w))
            test('no copy is left over', not c['BLIND'], ', '.join('byte %d' % g[0] for g in got if g[2] == 'BLIND'))
            with open(os.path.join(work, 'copies-%s.tsv' % n), 'w') as f:
                for g in got:
                    at = [(q[2], g[0] - q[0]) for q in parts if q[0] <= g[0] < q[1]]
                    f.write('\t'.join(map(str, (g[0], '%02x>%02x' % (files[n][g[0]], g[1]), g[2], g[3], at))) + '\n')


def part(name, bundle, untouched, work):
    """One part of the tests, with the tables of the whole sets"""
    bench = Bench(bundle, work)
    with concurrent.futures.ThreadPoolExecutor(3) as jobs:
        {'own': lambda: own_tests(bundle, untouched, work, bench),
         'several': lambda: several_tables(bundle, untouched, work, jobs),
         'unreadable': lambda: unreadable_tests(bundle, untouched, work, jobs),
         'first': lambda: first_picture_tests(bundle, untouched, work, jobs),
         'second': lambda: second_reading_tests(bundle, untouched, work, bench, jobs),
         'edge': lambda: edge_tests(bundle, untouched, work, bench, jobs),
         'around': lambda: talk_around_tests(bundle, work),
         'copied': lambda: copied_tests(bundle, work),
         'bad': lambda: one_bad_sample_tests(bundle, untouched, work, bench),
         'long': lambda: long_tests(bundle, untouched, work, bench),
         'optional': lambda: opened_optional_tests(bundle, untouched, work, jobs),
         'page': lambda: next_page_tests(bundle, untouched, work, bench, jobs),
         'section 25': lambda: section_25_tests(work),
         'vfo': lambda: vfo_tests(bundle, untouched, work, bench, jobs),
         'vfo rule': lambda: vfo_rule_tests(bundle, untouched, work),
         'zone': lambda: zone_box_tests(bundle, work, bench),
         'boxes': lambda: chosen_box_tests(work, bench, bundle),
         'asked5': lambda: asked5_tests(bundle, untouched, work),
         'all call': lambda: all_call_tests(bundle, untouched, work),
         'rehearsal': lambda: rehearsal_tests(bundle, untouched, work, bench, jobs),
         'conditions': lambda: new_condition_tests(bundle, work, bench, jobs),
         'set': lambda: set_tests(bundle, untouched, work, bench, jobs),
         'mixed': lambda: mixed_tests(bundle, untouched),
         'cells': lambda: condition_tests(json.load(open(bench.layout, encoding='utf-8'))),
         'picture': lambda: picture_tests(bundle, untouched, work),
         'table': lambda: table_tests(bundle, untouched, work)}[name]()


ORDER = ('own', 'several', 'unreadable', 'first', 'second', 'edge', 'around', 'copied', 'bad', 'long', 'optional', 'page', 'section 25', 'vfo', 'vfo rule', 'asked5', 'all call', 'zone', 'boxes', 'rehearsal', 'conditions',
         'set', 'mixed', 'cells', 'picture', 'table')
LANES = (('long', 'rehearsal'), tuple(n for n in ORDER if n not in ('long', 'rehearsal')))         # these two need the most memory, so never both


TAKES = {'unreadable': 444, 'set': 200, 'mixed': 195, 'own': 183, 'first': 151, 'second': 140, 'edge': 95, 'page': 61, 'vfo': 60, 'optional': 28, 'several': 24, 'all call': 21}       # seconds, about


def lanes_for(number):
    """LANES, or for a larger machine the parts of the second one spread over more"""
    rest = [[] for _ in range(number - 1)]
    for n in sorted(LANES[1], key=lambda n: -TAKES.get(n, 5)):
        min(rest, key=lambda l: sum(TAKES.get(q, 5) for q in l)).append(n)
    return LANES if number == 2 else (LANES[0], *map(tuple, rest))


def beside(where, work, number):
    """The parts, two or more beside each other, each in a process and a folder of its own; what they say comes in the order of ORDER.
    A part that ends otherwise than it should counts as failed."""
    tables = [n for n in os.listdir(work) if os.path.exists(os.path.join(work, n, 'expected.jsonl'))]
    got = {}

    def lane(names):
        for n in names:
            d = os.path.join(work, 'part-' + n.replace(' ', '-'))
            os.makedirs(d, exist_ok=True)
            for t in tables:
                if not os.path.lexists(os.path.join(d, t)):
                    os.symlink(os.path.join('..', t), os.path.join(d, t))
            out = os.path.join(d, 'part.json')
            if os.path.exists(out):
                os.remove(out)
            begin = time.monotonic()
            p = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), '--part', n, where[0], where[1], d], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            got[n] = (json.load(open(out, encoding='utf-8')) if os.path.exists(out) else [[], []]), p.returncode, p.stderr[-1500:]
            print('part %s: %d s, exit code %d' % (n, time.monotonic() - begin, p.returncode), file=sys.stderr, flush=True)
    lanes = lanes_for(number)
    with concurrent.futures.ThreadPoolExecutor(len(lanes)) as pool:
        list(pool.map(lane, lanes))
    for n in ORDER:
        (said, failed), code, error = got[n]
        for l in said:
            say(l)
        FAILED.extend(failed)
        if code or not said:
            print(error, file=sys.stderr)
            test('the part "%s" of this test ran to its end' % n, False, 'exit code %d' % code)


def one_part(argv):
    name, bundle, untouched, work = argv[2], *[os.path.abspath(p) for p in argv[3:6]]
    part(name, bundle, untouched, work)
    with open(os.path.join(work, 'part.json'), 'w', encoding='utf-8') as f:
        json.dump([OUT, FAILED], f)
    return 0


def main(argv):
    if len(argv) == 6 and argv[1] == '--part':
        return one_part(argv)
    number = 2
    if len(argv) == 9 and argv[7] == '--lanes' and argv[8] in ('2', '3', '4'):
        argv, number = argv[:7], int(argv[8])
    if len(argv) != 7:
        print(__doc__, file=sys.stderr)
        return 2
    bundle, untouched, readings, readings_first, work, target = [os.path.abspath(p) for p in argv[1:]]      # the decoder runs in another folder
    os.makedirs(work, exist_ok=True)
    bench = Bench(bundle, work)
    say('# SPDX-License-Identifier: MIT')
    say('# Copyright (c) 2026 The RadioFoundry Authors')
    say()
    say('AnyTone D578UV .rdt: test of the check, with open samples')
    say()
    say('SHA-256')
    for p in (CHECK, EXPECT, E.RULES_FILE, C.choices_file(), os.path.abspath(__file__), bench.layout, bench.decoder):
        say('  %s  %s' % (C.sha(p), os.path.basename(p)))
    for p, n in ((untouched, 'untouched values (not published)'), (readings, 'readings by eye (not published)'),
                 (readings_first, 'readings by eye, first set (not published)')):
        say('  %s  %s' % (C.sha(p), n))

    apart = open_samples(bundle, untouched, readings, readings_first, work, bench)
    beside(argv[1:5], work, number)
    say()
    section_25(work, [n for n, *_ in SETS] + [n for n, *_ in ADDED] + [n for n, *_ in FIRST] + [n for n, *_ in SECOND_SET] + ['added-rehearsal3-main'], 'added-rehearsal3-main')
    say('    The third set, "asked4", "asked5", "late" and "allcall" are not in it: the condition is older than they are, and no plan extends it to them.')
    say()
    say('Sets on which the check does not pass, because the decoder and the CPS differ: %s' % (', '.join(apart) or 'none'))
    say('%d tests failed%s' % (len(FAILED), ': ' + '; '.join(FAILED) if FAILED else ''))
    with open(target, 'w', encoding='utf-8') as f:
        f.write('\n'.join(OUT) + '\n')
    return 1 if FAILED else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
