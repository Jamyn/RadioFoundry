#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Tests anytone-rdt-d578uv-check.py and -expect.py with open samples.

  anytone-rdt-d578uv-check-test.py BUNDLE UNTOUCHED.json READINGS.tsv READINGS-FIRST-SET.tsv WORK OUT.txt

BUNDLE is the folder with main, second, control, opened-by-second,
opened-by-control and first-set, the layout and the decoder. UNTOUCHED.json is
made by "anytone-rdt-d578uv-expect.py untouched", the two tables of readings have
the values that were read by eye. The first set of held-back samples goes through
the procedure for held-back samples. Never more than three processes work at the
same time. All paths may be relative. WORK gets the tables and the values that differ; they are not to
be published. OUT.txt can be published: it has no value of a sample.

Exit code: 0 if the check failed where it has to and passed where it has to.
"""
import collections
import concurrent.futures
import copy
import hashlib
import importlib.util
import json
import multiprocessing
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, 'anytone-rdt-d578uv-check.py')
EXPECT = os.path.join(HERE, 'anytone-rdt-d578uv-expect.py')
SETS = (('main', 'main', []), ('second', 'second', []), ('control', 'control', []),
        ('opened-by-second', 'opened-by-second', ['--prefix', 'second-']),
        ('opened-by-control', 'opened-by-control', ['--prefix', 'control-']))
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
        self.rows, self.samples = {}, {}
        with open(path, encoding='utf-8', errors='surrogatepass') as f:
            self.head = json.loads(next(f))
            keep = [l for l in f if '"kind":"rows"' in l[:20] or '"kind":"sample"' in l]
        for l in keep:
            if '"kind":"rows"' not in l[:20]:
                x = json.loads(l)
                if x['sample'] in names:
                    self.samples[x['sample']] = x
        need = set()
        for x in self.samples.values():
            need |= set(x['exports'].values()) | set(x['members'].values()) | {v for k, v in x.items() if k.startswith('derived_')}
        for l in keep:
            if '"kind":"rows"' in l[:20]:
                o = json.loads(l)
                if o['sha256'] in need:
                    self.rows[o['sha256']] = o['rows']

    def set_rows(self, x, where, key, rows):
        t = json.dumps(rows, ensure_ascii=False, separators=(',', ':'))
        h = hashlib.sha256(t.encode('utf-8', 'surrogatepass')).hexdigest()
        self.rows[h] = rows
        (x[where] if where else x)[key] = h

    def write(self, path, x, is_open=True):
        need = set(x['exports'].values()) | set(x['members'].values()) | {v for k, v in x.items() if k.startswith('derived_')}
        with open(path, 'w', encoding='utf-8', errors='surrogatepass') as f:
            head = dict(self.head, samples=[x['sample']], open=is_open)
            for o in [head] + [{'kind': 'rows', 'sha256': h, 'rows': self.rows[h]} for h in sorted(need)] + [dict(x, kind='sample')]:
                # the rows' lines begin with their kind in this order of the keys too
                o = dict(sorted(o.items()))
                f.write(json.dumps(o, ensure_ascii=False, separators=(',', ':')) + '\n')


class Bench:
    """Runs the whole check on one sample with an altered table, an altered file or another decoder."""

    def __init__(self, bundle, work):
        self.layout = os.path.join(bundle, 'anytone-rdt-d578uv-layout.json')
        self.decoder = os.path.join(bundle, 'anytone-rdt-d578uv-decode.py')
        self.work = work

    def run(self, table, x, rdt, decoder=None, strict=False, files=None, lines=None, relative=False, refuse=False):
        """strict: as for held-back samples. files: {name: content or None} to put beside the sample, or to take away.
        lines: changes the lines of the table. refuse: a table of open samples, and no --open."""
        with tempfile.TemporaryDirectory(dir=self.work) as d:
            t, s = os.path.join(d, 'table.jsonl'), os.path.join(d, 'samples')
            os.mkdir(s)
            table.write(t, x, not strict)
            if lines:
                with open(t, encoding='utf-8', errors='surrogatepass') as f:
                    l = lines(f.read().split('\n')[:-1])
                with open(t, 'w', encoding='utf-8', errors='surrogatepass') as f:
                    f.write('\n'.join(l))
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
            a = [CHECK, t, s, self.layout, decoder or self.decoder, rep, dif]
            if relative:
                a = [os.path.relpath(p, self.work) for p in a]
            p = subprocess.run([sys.executable, '-I'] + a + ['--jobs', '1'] + ([] if strict or refuse else ['--open']),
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
            k = place[5:]
            done = False
            for n, L in x['lines'].items():
                if isinstance(L, dict) and field in L.get(k, {}):
                    L[k][field] = v
                    done = True
            for key in [key for key in x if key.startswith('derived_')]:
                rows = table.rows[x[key]]
                if field in rows.get(k, {}):
                    rows = copy.deepcopy(rows)
                    rows[k][field] = v
                    table.set_rows(x, None, key, rows)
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
        rows = copy.deepcopy(table.rows[x['derived_' + n]])
        rows[line][f] = new(rows[line][f])
        one(kind, what, f, lambda y: table.set_rows(y, None, 'derived_' + n, rows))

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
    two = copy.deepcopy(table.rows[x['derived_Channel']])
    two[first]['Channel: 2Tone ID']['lines'] = [two[first]['Channel: 2Tone ID']['lines'][0] + 1]
    one('reference', 'the line that Channel: 2Tone ID names', 'Channel: 2Tone ID', lambda y: table.set_rows(y, None, 'derived_Channel', two))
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
    parts = places(dec, layout, data)

    def one(job):
        at, new = job
        path = os.path.join(bench.work, 'copy-%s-%d-%d.rdt' % (name, at, new))
        with open(path, 'wb') as f:
            f.write(data[:at] + bytes([new]) + data[at + 1:])
        r = C.Result(name)
        try:
            d = C.decode(bench.decoder, bench.layout, path, bench.work)
        except C.Broken:
            return at, new, 'error', ''
        finally:
            os.remove(path)
        C.compare(x, d, r)
        w = {json.dumps(v, sort_keys=True) for v in r.wrong}
        if w != seen0:
            return at, new, 'value', ''
        strip = lambda d: {k: v for k, v in d.items() if k not in ('notes', 'unexplained')}
        why = named(layout, parts, data, at, new)
        if json.dumps(strip(d), sort_keys=True) != before:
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
    bundle, folder, target, more, untouched, readings, bench = job
    base = os.path.join(bundle, folder)
    way = [] if isinstance(more, int) else ['--open']
    extra = ['--count', str(more), '--reading', readings, '--reading', readings] if isinstance(more, int) else (
        ['--reading', readings] + (['--records', os.path.join(bundle, 'main')] + more if more else []))
    make = lambda *extra: subprocess.run([sys.executable, '-I', EXPECT, 'table', base, target, '--untouched', untouched, *way, *extra],
                                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    first = None
    if isinstance(more, int):                   # first without readings, to see what people are asked for
        a = make('--count', str(more))
        first = a.returncode, sorted(tuple(l.split('\t')[1:3]) for l in open(os.path.join(target, 'unread.tsv'), encoding='utf-8').read().split('\n')[1:] if l)
    a = make(*extra)
    if a.returncode:
        return folder, None, a.stdout[-1000:] + a.stderr[-1000:], None
    b = subprocess.run([sys.executable, '-I', CHECK, os.path.join(target, 'expected.jsonl'), os.path.join(base, 'samples'), bench.layout, bench.decoder,
                        os.path.join(target, 'report.txt'), os.path.join(target, 'differences.tsv')] + way,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return folder, b.returncode, b.stderr[-2000:], first


def open_samples(bundle, untouched, readings, readings_first, work, bench):
    """All sets, one after the other; for each of them the scripts use three processes"""
    a = whole_sets(bundle, untouched, readings, work, bench, SETS, '== All open samples of every build ==',
                   'The plan asks that the check passes on them. Where it does not, the decoder and the CPS differ; the check is not adapted to that.')
    whole_sets(bundle, untouched, readings_first, work, bench, FIRST, '== The first set of held-back samples, by the procedure for held-back samples ==',
               'Every build by itself, without --open, with --count, the baselines not counted, every value read by eye given as both readings. '
               'Where the check does not pass, the decoder and the CPS differ.')
    return a


def whole_sets(bundle, untouched, readings, work, bench, sets, title, remark):
    say()
    say(title)
    say(remark)
    work_list = [(bundle, folder, os.path.join(work, name), more, untouched, readings, bench) for name, folder, more in sets]
    results = map(one_set, work_list)
    passed = True
    by_eye = [l.rstrip('\n').split('\t') for l in open(readings, encoding='utf-8') if l.strip() and not l.startswith(('#', '<!--'))]
    for (folder, code, error, first), job in zip(results, work_list):
        passed = passed and code == 0
        if code is None or not os.path.exists(os.path.join(job[2], 'report.txt')):
            test(folder, False, 'the table or the check could not be made: ' + error[-300:])
            continue
        report = open(os.path.join(job[2], 'report.txt'), encoding='utf-8').read()
        lines = report.split('\n')
        say()
        say('%s, table %s' % (folder, C.sha(os.path.join(job[2], 'expected.jsonl'))))
        for l in lines:
            if l[:1].isdigit() and l.split(' ', 1)[1].startswith(('samples', 'values')):
                say('    ' + l)
        if first is not None:
            test('%s without readings: no table, and people are asked for just what was read by eye' % folder,
                 first == (1, sorted({tuple(l[:2]) for l in by_eye})), '%d values' % len(first[1]))
        size = lambda f: open(os.path.join(job[2], f), encoding='utf-8').read().count('\n') - 1
        test('%s: no sample left out, no missing or strange file, no reading that is not used' % folder,
             not size('samples-not-done.tsv') and not size('troubles.tsv') and not size('readings-not-used.tsv'))
        unread = size('unread.tsv')
        differ = open(os.path.join(job[2], 'script-and-reading-differ.tsv'), encoding='utf-8').read().count('\n') - 1
        say('    %d values of pictures that neither the script nor anybody has read' % unread)
        say('    %d values where the script and the reading by eye differ' % differ)
        rows = [l.split('\t') for l in open(os.path.join(job[2], 'compared-with-pictures.tsv'), encoding='utf-8').read().split('\n')[1:] if l]
        count = lambda c, s=None: sum(int(q[c]) for q in rows if s in (None, q[0]))
        say('    %d expected values compared with the picture that shows the same field: %d from an export, %d from a rule for a field that can '
            'differ from its cell, %d of fields that nobody touched; in %d fields' % (
                count(2), count(2, 'export'), count(2, 'rule'), count(2, 'untouched'), len({q[1] for q in rows})))
        for q in rows:
            if q[0] == 'rule':
                say('        %s: %s' % (q[1], q[2]))
        for q in rows:
            if q[3] != '0':
                say('    differs from the picture: %s, %s of %s' % (q[1], q[3], q[2]))
        listed = open(os.path.join(job[2], 'picture-and-rule-differ.tsv'), encoding='utf-8').read().count('\n') - 1
        test('no expected value of %s differs from a picture' % folder, count(2) > 0 and count(3) == listed == 0,
             '%d compared, %d differ' % (count(2), count(3)))
        test('every picture of %s is read' % folder, unread == 0 and differ == 0)
        few = [l.strip() for l in report.split('== Fields with fewer than two different values')[1].split('\n')[1:] if l.startswith('  ')]
        say('    %d fields with fewer than two different values, so not checked: %s' % (len(few), ', '.join(few)))
        kinds = collections.Counter()
        where = collections.defaultdict(set)
        for l in open(os.path.join(job[2], 'differences.tsv'), encoding='utf-8').read().split('\n')[1:]:
            if l:
                c = l.split('\t')
                kinds[c[1], c[3]] += 1
                where[c[1], c[3]].add(c[0])
        for (f, what), n in sorted(kinds.items(), key=lambda x: (-x[1], x[0])):
            say('    wrong: %s: %s, %d values in %d samples, for example %s' % (f, what, n, len(where[f, what]), min(where[f, what])))
        test('the check passes on all of %s' % folder, code == 0, 'exit code %d' % code)
    say()
    say('Read by eye: %d values, in %d fields.' % (len(by_eye), len({l[1].split(', ', 1)[-1] if l[1].startswith('line ') else l[1] for l in by_eye})))
    return passed


# (field, list, cells of a line that meet a condition of the layout, by column)
MET = (
    ('Channel: Squelch Mode', 'Channel', {14: 'CTCSS/DCS', 7: 'Off'}),
    ('Channel: Squelch Mode', 'Channel', {14: 'Optional Signal', 7: 'Off'}),
    ('Channel: Squelch Mode', 'Channel', {14: 'CTC/DCS&Optional Signal', 7: 'Off'}),
    ('Channel: Squelch Mode', 'Channel', {14: 'CTC/DCS|Optional Signal', 7: 'Off'}),
    ('Channel: DMR MODE', 'Channel', {45: '1', 36: 'On'}),
    ('Channel: DMR MODE', 'Channel', {45: '2', 36: 'Off'}),
    ('Channel: DMR MODE', 'Channel', {45: '3', 36: 'Off'}),
    ('Contact/Talk Groups: Call Alert', 'ContactTalkGroups', {3: 'Group Call', 4: 'Ring'}),
    ('Contact/Talk Groups: Call Alert', 'ContactTalkGroups', {3: 'All Call', 4: 'Online Alert'}),
    ('Digital Contact List 1: Call Alert', 'DigitalContactList', {8: 'All Call', 9: 'Ring'}),
    ('Digital Contact List 1: Call Alert', 'DigitalContactList', {8: 'Group Call', 9: 'Online Reminder'}),
    ('Hot Key: Digi Call Type', 'HotKey_HotKey', {4: 'Off', 8: 'Person Call'}),
    ('Hot Key: Digi Call Type', 'HotKey_HotKey', {4: 'Off', 8: 'All Call'}),
)
# an ordinary line, for which no condition is met
PLAIN = {'Channel': {4: 'D-Digital', 7: 'D023N', 14: 'Carrier', 15: 'DTMF', 31: 'Off', 36: 'Off', 45: '1'},
         'ContactTalkGroups': {3: 'Private Call', 4: 'None'}, 'DigitalContactList': {8: 'Private Call', 9: 'None'},
         'HotKey_HotKey': {4: 'Some name', 8: 'Off'}}

# what a cell has instead
OTHER = {'Channel': {4: ('D-Digital', 'A-Analog'), 7: ('D023N',), 14: ('Carrier',), 15: ('DTMF',), 31: ('Off',), 36: ('On', 'Off'), 45: ('0', '1')},
         'ContactTalkGroups': {3: ('Private Call',), 4: ('None',)}, 'DigitalContactList': {8: ('Private Call',), 9: ('None',)},
         'HotKey_HotKey': {4: ('Some name',), 8: ('Off',)}}


def condition_tests(layout):
    """"Unknown" under a condition that the cells of the exported line have to show"""
    say()
    say('== Conditions for "unknown" that the export has to show ==')
    when = conditions(layout)
    every = {(f, c) for f, l in when.items() for c in l if c.endswith(C.UNSEEN)}

    def met(field, name, cells):
        row = [''] * 60
        for c, v in {**PLAIN[name], **cells}.items():
            row[c] = v
        return {(field, c) for c in when.get(field, ()) if C.Cells(name, row).meets(field, c)}
    hit, bad = set(), []
    for field, name, cells in MET:
        got = met(field, name, cells)
        hit |= got
        if not got:
            bad.append('%s is not accepted' % field)
        for c in cells:                                 # one part of it isn't there
            other = next(v for v in OTHER[name][c] if v != cells[c])
            if got & met(field, name, {**cells, c: other}):
                bad.append('%s with another column %d' % (field, c))
    test('%d lines that meet a condition are accepted, and none with one of its cells changed' % len(MET), not bad, '; '.join(bad))
    test('every condition of this kind in the layout is reached (%d)' % len(every), hit == every,
         '; '.join('%s: %s' % q for q in sorted(every - hit)))
    test('an ordinary line meets none', not any(met(f, n, {}) for f, n, _ in MET))
    strange = ('', ' and X: Y in n1 + 1 is 0 (Off)', ' and Channel: Optional Signal in n1 + 1 is something')
    test('a condition that the check cannot read is not met', not any(
        C.Cells('Channel', [('Optional Signal' if c == 14 else 'Off') for c in range(60)]).meets(
            'Channel: Squelch Mode', 'if it has `Optional Signal`%s%s' % (t, C.UNSEEN)) for t in strange))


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
        p = subprocess.run([sys.executable, '-I', EXPECT, 'table', d, out, '--untouched', untouched, '--count', '1'],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        there = os.path.exists(os.path.join(out, 'expected.jsonl'))
        test('the table is made', p.returncode == 0 and there)
        if there:
            t = Table(os.path.join(out, 'expected.jsonl'), {name})
            x = t.samples[name]
            listed = [l.split('\t') for l in open(os.path.join(out, 'picture-and-rule-differ.tsv'), encoding='utf-8').read().split('\n')[1:] if l]
            test('the difference is listed', [l[2] for l in listed] == [field])
            test('the field is expected as the picture shows it', t.rows[x['derived_Channel']]['1'][field] == shown)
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
            p = subprocess.run([sys.executable, '-I', EXPECT, 'table', d, out, '--untouched', untouched, '--count', count] + list(more),
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            size = lambda f: open(os.path.join(out, f), encoding='utf-8').read().count('\n') - 1 if os.path.exists(os.path.join(out, f)) else None
            return p.returncode, os.path.exists(os.path.join(out, 'expected.jsonl')), {f: size(f) for f in (
                'unread.tsv', 'one-reading-only.tsv', 'readings-differ.tsv', 'script-and-reading-differ.tsv')}
        a = reading('a.tsv', (picture, field, 'one'))
        same, other, none = reading('b.tsv', (picture, field, 'one')), reading('c.tsv', (picture, field, 'two')), reading('d.tsv')
        code, there, n = make()
        test('a picture that the script cannot read: it is listed, and there is no table', code == 1 and not there and n['unread.tsv'] == 1)
        code, there, n = make('--reading', a)
        test('one table of readings is refused', code == 2 and not there)
        code, there, n = make('--reading', a, '--reading', none)
        test('a value that only one has read: it is listed, and there is no table', code == 1 and not there and n['one-reading-only.tsv'] == 1)
        code, there, n = make('--reading', a, '--reading', other)
        test('two readings that differ: listed, no table', code == 1 and not there and n['readings-differ.tsv'] == 1)
        code, there, n = make('--reading', a, '--reading', other, '--third', reading('e.tsv', (picture, field, 'three')))
        test('a third reading that agrees with neither: listed, no table', code == 1 and not there and n['readings-differ.tsv'] == 1)
        code, there, n = make('--reading', a, '--reading', other, '--third', other)
        test('a third reading that agrees with one: the table is made', code == 0 and there)
        code, there, n = make('--reading', a, '--reading', same)
        test('two equal readings: the table is made', code == 0 and there)
        wrong = [(picture, field, 'one'), ('text-am-Name-less-0', 'AM Air: Frequency[MHz]', '1.00000')]
        code, there, n = make('--reading', reading('f.tsv', *wrong), '--reading', reading('g.tsv', *wrong))
        test('a reading that differs from what the script read: listed, no table', code == 1 and not there and n['script-and-reading-differ.tsv'] == 1)
        code, there, n = make('--reading', a, '--reading', same, count='3')
        test('a sample missing: no table', code not in (0,) and not there)
        say('  All of this was done in a folder that has exports, records and pictures only: no .rdt file, no layout, no decoder.')


# ---------------------------------------------------------------- the first set of held-back samples, and what can go wrong with a set

FIRST = (('first-set-main', os.path.join('first-set', 'main'), 36), ('first-set-second', os.path.join('first-set', 'second'), 12),
         ('first-set-control', os.path.join('first-set', 'control'), 12))
EVERY = 'random-23'                     # it has a picture of every window, twelve of tables, and lines in every list
STATE = 'cell-hotkey-state-1'           # an open sample with the one kind of table that no sample of the first set has
RED = b'\xff\0\0'


def paint(source, target, spots):
    """A copy of a picture with some red dots, which no text of the CPS has."""
    w, h, rows = E.picture(source)
    rows = [bytearray(r) for r in rows]
    for x, y in spots:
        for a, b in ((0, 0), (1, 1), (2, 2)):
            rows[y + b][3 * (x + a):3 * (x + a) + 3] = RED
    part = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    if os.path.lexists(target):
        os.remove(target)
    with open(target, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                + part(b'IDAT', zlib.compress(b''.join(b'\0' + bytes(r) for r in rows), 1)) + part(b'IEND', b''))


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

    def make(self, untouched, *readings, more=(), out='out', cwd=None, relative=False):
        """Exit code, the sample and its rows, and the lists that were written; strict, as for a held-back set"""
        out = os.path.join(self.at, out)
        way = (lambda p: os.path.relpath(p, cwd)) if relative else (lambda p: p)
        a = [sys.executable, '-I', way(EXPECT), 'table', way(self.at), way(out), '--untouched', way(untouched), '--count', '1', '--jobs', '1']
        for r in readings:
            a += ['--reading', way(r)]
        p = subprocess.run(a + list(more), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=cwd)
        lists = {f[:-4]: [tuple(l.split('\t')) for l in open(os.path.join(out, f), encoding='utf-8').read().split('\n')[1:] if l]
                 for f in os.listdir(out) if f.endswith('.tsv')} if os.path.isdir(out) else {}
        there = os.path.join(out, 'expected.jsonl')
        return p.returncode, Table(there, {self.name}) if os.path.exists(there) else None, lists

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
        def put(self, out, where, pic, field, v, text=None, seen_of=None):
            super().put(out, where, pic, field, v, text, seen_of)
            got[pic, field] = v
    sam = Listening(E.FONT[0], os.path.join(bundle, folder), name)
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
    return a is not None and b is not None and a.samples[name] == b.samples[name]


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
        if code == 1:
            r = d.reading('a.tsv', [l[:2] + (E.spelled(values[l[:2]]) if l[:2] in values else '(not shown)',) + l[3:4] for l in lists['to-read']])
            again, made, _ = d.make(untouched, r, r)
        d.gone()
        return code == code_wanted and (code == 0 or there == set(pics)) and bool(lists['troubles']) and (
            again is None or again == 0 and same_table(made, right)) and not lists['samples-not-done'], '%d values listed, %d troubles' % (len(lists['unread']), len(lists['troubles']))
    by = {}
    for (key, row), pic in sam.pictures.items():
        by.setdefault(key, pic)
    tables = {k: p for p, k in sam.table_pictures()}
    cut, none = (lambda b: b[:len(b) // 2]), (lambda b: None)
    todo = [('the file of a picture is cut off: channel', [by['channel/']], cut, 1), ('the same: 5Tone', [by['5tone/']], cut, 1),
            ('the same: table 2Tone, Decode', [tables['decode']], cut, 1), ('the same: table Hot Key', [tables['keys']], cut, 1),
            ('the same: list of friends', [tables['friends']], cut, 1), ('it is empty: APRS', [by['aprs/']], lambda b: b'', 1),
            ('there is no such file: channel', [by['channel/']], none, 0), ('there is no such file: table 2Tone, Decode', [tables['decode']], none, 0),
            ('there is no such file: list of friends', [tables['friends']], none, 0)]
    for (what, _, _, wanted), (right_one, more) in zip(todo, jobs.map(whole, todo)):
        test(what + (': all its places go to people; then the table is the same' if wanted else ': it is noted, and the table is made without it'), right_one, more)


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
        what, change = job
        d = Folder(bundle, work)
        change(d)
        code, made, lists = d.make(untouched)
        d.gone()
        return code == 0 and same_table(made, right), '%d troubles noted' % len(lists['troubles'])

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
    todo = [('the pictures of 2Tone, Decode and of the first table exchanged', exchange(of['decode'], first if first != of['decode'] else tables[1])),
            ('those of 2Tone, Decode and of the last table of the keys exchanged', exchange(of['decode'], [p for p, k in sam.table_pictures() if k == 'keys'][-1])),
            ('the numbers of three lines of 2Tone, Decode cannot be read', lambda d: d.paint([(of['decode'], x, 101 + 19 * k) for k in (0, 4, 11) for x in (36, 40, 44)])),
            ('a table more, which the record does not name', one_more), ('a picture of a window among the tables', stranger)]
    for (what, _), (ok, more) in zip(todo, jobs.map(moved, todo)):
        test(what + ': the same table of expected values', ok, more)


MIXES = 60


def mixed(job):
    """One sample whose record, exports and pictures are mixed with those of another one, and damaged; an error that gets out of the script, or None"""
    bundle, untouched, seed = job
    if not E.FONT:
        E.start(E.LETTERS)
    if 'ground' not in C.SHARED:
        C.SHARED['ground'] = {b: dict(g, typed={(k[0], k[1]): v for k, v in g['typed']}) for b, g in json.load(open(untouched, encoding='utf-8')).items()}
    folder, rnd = os.path.join(bundle, 'first-set', 'main'), random.Random('mixed %d' % seed)
    names = E.sample_names(folder)
    name = rnd.choice(names)
    sam = E.Sample(E.FONT[0], folder, name)
    X, again = sam.exports, sam.rec['read_again']
    for _ in range(rnd.randrange(1, 4)):
        n, what = rnd.choice(sorted(X)), rnd.randrange(6)
        if what == 0:
            other = E.Sample(E.FONT[0], folder, rnd.choice(names)).exports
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
        E.settle(x)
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


# set: the samples, pictures and fields
ASIDE = {'main': [('wanted-08-alias', 'wanted-08-alias-37', 'Channel: Talk Around(Simplex)')],
         'first-set-main': [('random-13', 'random-13-30', 'Channel: Talk Around(Simplex)')]}


def set_aside_tests(bundle, untouched, work, jobs):
    """Departure 18: the one sign by which a picture is set aside for a field"""
    say()
    say('== Pictures that are set aside for a field (departure 18) ==')
    for name in [n for n, _, _ in SETS + FIRST]:
        rows = [tuple(l.split('\t')) for l in open(os.path.join(work, name, 'pictures-set-aside.tsv'), encoding='utf-8').read().split('\n')[1:] if l]
        for r in rows:
            say('    %s: %s, %s; before OK: %s' % (name, r[1], r[2], r[5]))
        wanted = ASIDE.get(name, [])
        test('%s: just the ones that departure 18 names' % name, [r[:3] for r in rows] == wanted, '%d' % len(rows))
    for name, folder, _ in FIRST:
        t = Table(os.path.join(work, name, 'expected.jsonl'), {'edited-02'})
        x = t.samples['edited-02']
        w, cells = t.rows[x['derived_DigitalContactList']]['3'], next(r for r in t.rows[x['exports']['DigitalContactList']] if r[0] == '3')
        first = 'Digital Contact List 1: '
        test('%s: line 3 of Digital Contact List 1 in edited-02: the picture counts, against the export' % name,
             (w[first + 'Call Type'], w[first + 'TG/DMR ID'], w[first + 'Call Alert']) == ('Group Call', '', 'None') and cells[8] == 'All Call' and cells[1] != '')

    sample, field, full = 'random-13', 'Talk Around(Simplex)', 'Channel: Talk Around(Simplex)'
    pic, before = sample + '-30', sample + '-entered-30'
    if not E.FONT:
        E.start(E.LETTERS)
    x, y = E.FONT[0].windows['channel/']['ticks'][field]

    def one(job):
        what, change, wanted = job
        d = Folder(bundle, work, sample)
        r = json.load(open(os.path.join(d.base, 'records', sample + '.json'), encoding='utf-8'))
        steps = [s for s in r['steps'] if isinstance(s, dict) and s['step'][0] == 'window' and s['step'][1] == 'channel' and s['step'][3] == 1]
        change(d, r, r['read_again'][30], steps[-1])
        d.replace(os.path.join('records', sample + '.json'), json.dumps(r).encode())
        code, made, lists = d.make(untouched)
        asked = [l[1:3] for l in lists['unread']]
        if code == 1:
            a = d.reading('a.tsv', [(before, full, '[x]')])
            code, made, lists = d.make(untouched, a, a)
        d.gone()
        if made is None:
            return False, 'exit code %d' % code
        got = made.rows[made.samples[sample]['derived_Channel']]['1'][full]
        return got is wanted and bool(lists['pictures-set-aside']) == wanted and asked == ([(before, full)] if 'cannot be read' in what else []), ''

    def text(d, r, entry, step):
        entry.setdefault('texts', {})[field] = 'x'

    def other(d, r, entry, step):
        entry['same'].remove(field)
        entry['other'].append(field)

    def neither(d, r, entry, step):
        entry['same'].remove(field)

    def later(sets):
        """One more step in the same window, whose picture before OK has no tick"""
        def change(d, r, entry, step):
            r['steps'].append({'step': step['step'], 'entered': [e for e in step['entered'] if (e[0] == field) == sets][:1], 'passed_over': [], 'changed': [], 'said': []})
            n = len([p for p in os.listdir(os.path.join(d.at, 'pictures')) if p.startswith(sample + '-entered-')])
            os.symlink(os.path.join(d.base, 'pictures', pic + '.png'), d.picture('%s-entered-%d' % (sample, n)))
        return change
    todo = [('the record as it is', lambda d, r, entry, step: None, True),
            ('the field has a text in the record', text, False), ('the record names it under "other"', other, False), ('the record names it nowhere', neither, False),
            ('the step names it under "changed"', lambda d, r, entry, step: step['changed'].append(field), False),
            ('the step did not set it', lambda d, r, entry, step: step.update(entered=[e for e in step['entered'] if e[0] != field]), False),
            ('the step was made on another line', lambda d, r, entry, step: step['step'].__setitem__(3, 2), False),
            ('a later step in the same window did not set it', later(False), True), ('a later step set it, and shows it without the tick', later(True), False),
            ('there is no picture before OK', lambda d, r, entry, step: os.remove(d.picture(before)), False),
            ('the picture before OK shows the same', lambda d, r, entry, step: d.replace(os.path.join('pictures', before + '.png'), open(os.path.join(d.base, 'pictures', pic + '.png'), 'rb').read()), False),
            ('the picture before OK cannot be read there: people read it', lambda d, r, entry, step: d.paint([(before, x + 4, y + 4)]), True)]
    for (what, _, wanted), (ok, more) in zip(todo, jobs.map(one, todo)):
        test('%s, %s: %s' % (pic, what, 'the picture before OK counts' if wanted else 'the picture counts'), ok, more)


def new_condition_tests(bundle, work, bench, jobs):
    """Conditions with a number or with other lines in them: accepted where the exports, the record or the pictures show them, and nowhere else"""
    say()
    say('== Conditions for "unknown" that need more than the cells of one line ==')
    test('two factors give another number of feet for 88 numbers of metres up to 30000, and of metres for 189 numbers of feet up to 9999, as the layout says',
         sum(C.two_feet(str(i)) for i in range(30001)) == 88 and sum(C.two_metres(i) for i in range(10000)) == 189)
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
        rows = copy.deepcopy(t.rows[x['derived_AMAir']])
        k = min(rows, key=int)
        rows[k]['AM Air: Frequency[MHz]'] = rows[k]['AM Air: Frequency[MHz]'][:-1] + '3'
        t.set_rows(x, None, 'derived_AMAir', rows)

    same = lambda x: None
    todo = [  # (what, sample, what the decoder says, change of the table, field, whether it is accepted)
        ('Call Type of an All Call behind a missing line', 'edited-02', contact % (3, kind), same, kind, True),
        ('its TG/DMR ID', 'edited-02', contact % (3, ident), same, ident, True),
        ('Call Type of an All Call, no line missing in front', 'random-05', contact % (1, kind), same, kind, False),
        ('its TG/DMR ID, no line missing in front', 'random-05', contact % (1, ident), same, ident, False),
        ('Call Type of another contact behind the missing line', 'edited-02', "k = [l for l in L['DigitalContactList']['lines'] if l['line'] > 3 and l['export'][8] != 'All Call'][0]; k['fields']['%s'] = {'unknown': 'x'}" % kind, same, kind, False),
        ('Radius in feet, the factors give two numbers', 'random-15', inch % 8, same, feet, True),
        ('Radius in feet, they give the same number', 'random-15', inch % 1, same, feet, False),
        ('Radius in metres', 'random-15', inch % 8, lambda x: x['fields'].update({'GPS/Ranging: Distance Unit': 'Metric'}), feet, False),
        ('Radius, and the unit is not known', 'random-15', inch % 8, lambda x: x['fields'].update({'GPS/Ranging: Distance Unit': ['-', 'N19']}), feet, False),
        ('altitude in metres, typed in metres', 'random-15', high, same, alt, False),
        ('altitude in metres, 625 feet typed before', 'random-15', high, typed(625, 'Meter'), alt, True),
        ('altitude in metres, 812 feet typed before', 'random-15', high, typed(812, 'Meter'), alt, True),
        ('altitude in metres, 1000 feet typed before', 'random-15', high, typed(1000, 'Meter'), alt, False),
        ('altitude in feet, 625 typed', 'random-15', high, typed(625, 'Feet'), alt, False),
        ('frequency of an AM Air line, four decimals in the window', 'random-15', air, same, am, False),
        ('the same, a fifth decimal in the window', 'random-15', air, fifth, am, True)]

    def one(job):
        what, name, says, change, field, _ = job
        x = copy.deepcopy(t.samples[name])
        change(x)
        p = os.path.join(work, 'fake-%s.py' % hashlib.sha256(what.encode()).hexdigest()[:12])
        with open(p, 'w') as f:
            f.write(FAKE % {'decoder': bench.decoder, 'change': says})
        code, wrong, _ = bench.run(t, x, data[name], p, strict=True)
        os.remove(p)
        return code, [w for w in wrong or () if w[0] == field and w[2].startswith('unknown')]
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
    for what, change in (('no lines of samples', lambda l: l[:-1]), ('the first line gone', lambda l: l[1:]), ('cut off in the last line', lambda l: l[:-1] + [l[-1][:len(l[-1]) // 2]]),
                         ('the rows of a list gone', lambda l: l[:1] + l[2:])):
        code, wrong, report = bench.run(table, x, data, strict=True, lines=change)
        test('the table is damaged, %s: exit code 2, no report' % what, code == 2 and wrong is None and not report)
    code, wrong, report = bench.run(table, x, data, strict=False, refuse=True)
    test('a table that was made with --open is refused without it', code == 2 and not report)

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

    def lack(job):
        what, change, fair = job
        d = Folder(bundle, work)
        change(d)
        code, made, lists = d.make(untouched)
        asked = len(lists.get('unread', ()))
        if code == 1:                                   # a name that is cut off in its box, and no export that completes it
            r = d.reading('a.tsv', [l[:2] + (E.spelled(values[l[:2]]),) + l[3:4] for l in lists['to-read']])
            code, made, lists = d.make(untouched, r, r)
        d.gone()
        if code or made is None:
            return False, 'exit code %d, %d not done' % (code, len(lists.get('samples-not-done', ())))
        code, wrong, report = bench.run(made, made.samples[EVERY], data, strict=True)
        more = [w for w in wrong or () if w not in normal]
        return code in (0, 1) and not (fair and more), '%s%d values for people, %d troubles noted' % (
            '%d more wrong values, as %s; ' % (len(more), more[0][0]) if more else '', asked, len(lists['troubles']))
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
        test(what + ': the table is made, and the check ends with a result' + (' without another wrong value' if fair else ''), ok, more)


def main(argv):
    if len(argv) != 7:
        print(__doc__, file=sys.stderr)
        return 2
    bundle, untouched, readings, readings_first, work, target = [os.path.abspath(p) for p in argv[1:]]      # the decoder runs in another folder
    os.makedirs(work, exist_ok=True)
    bench = Bench(bundle, work)
    layout = json.load(open(bench.layout, encoding='utf-8'))
    dec = module(bench.decoder, 'decoder')
    say('# SPDX-License-Identifier: MIT')
    say('# Copyright (c) 2026 The RadioFoundry Authors')
    say()
    say('AnyTone D578UV .rdt: test of the check, with open samples')
    say()
    say('SHA-256')
    for p in (CHECK, EXPECT, C.choices_file(), os.path.abspath(__file__), bench.layout, bench.decoder):
        say('  %s  %s' % (C.sha(p), os.path.basename(p)))
    for p, n in ((untouched, 'untouched values (not published)'), (readings, 'readings by eye (not published)'),
                 (readings_first, 'readings by eye, first set (not published)')):
        say('  %s  %s' % (C.sha(p), n))

    with concurrent.futures.ThreadPoolExecutor(3) as jobs:
        all_pass = open_samples(bundle, untouched, readings, readings_first, work, bench)
        table = Table(os.path.join(work, 'main', 'expected.jsonl'), {RICH, FILLED, COLUMN})
        files = {n: open(os.path.join(bundle, 'main', 'samples', n + '.rdt'), 'rb').read() for n in (RICH, FILLED, COLUMN)}
        C.SHARED.update(rows=table.rows, choices=json.load(open(C.choices_file(), encoding='utf-8'))['choices'], when=conditions(layout))
        normal = {}
        for n in files:
            d = C.decode(bench.decoder, bench.layout, os.path.join(bundle, 'main', 'samples', n + '.rdt'), work)
            r = C.Result(n)
            C.compare(table.samples[n], d, r)
            normal[n] = json.dumps({k: v for k, v in d.items() if k not in ('notes', 'unexplained')}, sort_keys=True), r.wrong, r
        x, changed = agreed(table, RICH, None, normal[RICH][1])

        say()
        say('== The check passes when everything is right ==')
        say('Sample %s. For this and the next parts, %d values of its table that are known to differ were set to what the decoder says.' % (RICH, changed))
        if all_pass:
            test('the check passes on all open samples, so no value of the table was changed', changed == 0 and x == table.samples[RICH])
        code, wrong, report = bench.run(table, x, files[RICH])
        test('passed, exit code 0', code == 0 and wrong == [] and report.rstrip().endswith('\nPASSED'))
        if changed:
            code, wrong, _ = bench.run(table, table.samples[RICH], files[RICH])
            test('with the known differences: not passed, exit code 1', code == 1)
        texts = {r[1] for n in ('Channel', 'ContactTalkGroups', 'Zone') for r in table.rows[x['exports'][n]] if len(r[1]) > 5}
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
            C.decode(p, bench.layout, os.path.join(bundle, 'main', 'samples', RICH + '.rdt'), work)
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
        several_tables(bundle, untouched, work, jobs)
        unreadable_tests(bundle, untouched, work, jobs)
        set_aside_tests(bundle, untouched, work, jobs)
        new_condition_tests(bundle, work, bench, jobs)
        set_tests(bundle, untouched, work, bench, jobs)
        mixed_tests(bundle, untouched)
    condition_tests(layout)
    picture_tests(bundle, untouched, work)
    table_tests(bundle, untouched, work)
    say()
    say('%d tests failed%s' % (len(FAILED), ': ' + '; '.join(FAILED) if FAILED else ''))
    with open(target, 'w', encoding='utf-8') as f:
        f.write('\n'.join(OUT) + '\n')
    return 1 if FAILED else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
