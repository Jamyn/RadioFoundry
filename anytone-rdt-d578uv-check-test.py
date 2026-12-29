#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Tests anytone-rdt-d578uv-check.py and -expect.py with open samples.

  anytone-rdt-d578uv-check-test.py BUNDLE UNTOUCHED.json READINGS.tsv WORK OUT.txt

BUNDLE is the folder with main, second, control, opened-by-second and
opened-by-control, the layout and the decoder. UNTOUCHED.json is made by
"anytone-rdt-d578uv-expect.py untouched", READINGS.tsv has the values that were
read by eye. All paths may be relative. WORK gets the tables and the values that differ; they are not to
be published. OUT.txt can be published: it has no value of a sample.

Exit code: 0 if the check failed where it has to and passed where it has to.
"""
import collections
import concurrent.futures
import copy
import hashlib
import importlib.util
import json
import os
import random
import subprocess
import sys
import tempfile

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

    def write(self, path, x):
        need = set(x['exports'].values()) | set(x['members'].values()) | {v for k, v in x.items() if k.startswith('derived_')}
        with open(path, 'w', encoding='utf-8', errors='surrogatepass') as f:
            head = dict(self.head, samples=[x['sample']], open=True)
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

    def run(self, table, x, rdt, decoder=None, whole=False):
        with tempfile.TemporaryDirectory(dir=self.work) as d:
            t, s = os.path.join(d, 'table.jsonl'), os.path.join(d, 'samples')
            os.mkdir(s)
            table.write(t, x)
            if rdt is not None:
                with open(os.path.join(s, x['sample'] + '.rdt'), 'wb') as f:
                    f.write(rdt)
            rep, dif = os.path.join(d, 'report'), os.path.join(d, 'differences')
            p = subprocess.run([sys.executable, '-I', CHECK, t, s, self.layout, decoder or self.decoder, rep, dif, '--open'],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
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
    extra = ['--records', os.path.join(bundle, 'main')] + more if more else []
    a = subprocess.run([sys.executable, '-I', EXPECT, 'table', base, target, '--untouched', untouched, '--open', '--reading', readings] + extra,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if a.returncode:
        return folder, None, a.stderr[-2000:], None
    b = subprocess.run([sys.executable, '-I', CHECK, os.path.join(target, 'expected.jsonl'), os.path.join(base, 'samples'), bench.layout, bench.decoder,
                        os.path.join(target, 'report.txt'), os.path.join(target, 'differences.tsv'), '--open'],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return folder, b.returncode, b.stderr[-2000:], a.stdout


def open_samples(bundle, untouched, readings, work, bench):
    say()
    say('== All open samples of every build ==')
    say('The plan asks that the check passes on them. Where it does not, the decoder and the CPS differ; the check is not adapted to that.')
    work_list = [(bundle, folder, os.path.join(work, name), more, untouched, readings, bench) for name, folder, more in SETS]
    with concurrent.futures.ThreadPoolExecutor(2) as two:
        results = list(two.map(one_set, work_list))
    passed = True
    for (folder, code, error, made), job in zip(results, work_list):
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
        unread = open(os.path.join(job[2], 'unread.tsv'), encoding='utf-8').read().count('\n') - 1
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
    by_eye = [l for l in open(readings, encoding='utf-8') if l.strip() and not l.startswith('#')]
    say('Read by eye: %d values, in %d fields.' % (len(by_eye), len({l.split('\t')[1].split(', ', 1)[-1] if l.split('\t')[1].startswith('line ') else l.split('\t')[1] for l in by_eye})))
    return passed


# (field, list, cells of a line that meet a condition of the layout, by column)
MET = (
    ('Channel: Talk Around(Simplex)', 'Channel', {31: 'On', 45: '0', 36: 'On', 4: 'A-Analog'}),
    ('Channel: Talk Around(Simplex)', 'Channel', {31: 'On', 45: '0', 36: 'On', 4: 'A+D TX A'}),
    ('Channel: Talk Around(Simplex)', 'Channel', {31: 'On', 45: '0', 36: 'On', 4: 'D+A TX D'}),
    ('Channel: Squelch Mode', 'Channel', {14: 'CTCSS/DCS', 7: 'Off'}),
    ('Channel: Squelch Mode', 'Channel', {14: 'CTCSS/DCS', 15: 'Off', 4: 'D-Digital'}),
    ('Channel: Squelch Mode', 'Channel', {14: 'Optional Signal', 15: 'Off'}),
    ('Channel: Squelch Mode', 'Channel', {14: 'CTC/DCS&Optional Signal', 15: 'Off', 4: 'A-Analog'}),
    ('Channel: Squelch Mode', 'Channel', {14: 'CTC/DCS|Optional Signal', 15: 'Off', 4: 'D+A TX D'}),
    ('Channel: DMR MODE', 'Channel', {45: '1', 36: 'On'}),
    ('Channel: DMR MODE', 'Channel', {45: '2', 36: 'Off'}),
    ('Channel: DMR MODE', 'Channel', {45: '3', 36: 'Off'}),
    ('Contact/Talk Groups: Call Alert', 'ContactTalkGroups', {3: 'Group Call', 4: 'Ring'}),
    ('Contact/Talk Groups: Call Alert', 'ContactTalkGroups', {3: 'All Call', 4: 'Online Alert'}),
    ('Digital Contact List 1: Call Alert', 'DigitalContactList', {8: 'All Call', 9: 'Ring'}),
    ('Digital Contact List 1: Call Alert', 'DigitalContactList', {8: 'Group Call', 9: 'Online Reminder'}),
    ('Digital Contact List 1: Call Alert', 'DigitalContactList', {8: 'All Call', 9: 'Online Alert'}),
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


def main(argv):
    if len(argv) != 6:
        print(__doc__, file=sys.stderr)
        return 2
    bundle, untouched, readings, work, target = [os.path.abspath(p) for p in argv[1:]]      # the decoder runs in another folder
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
    for p, n in ((untouched, 'untouched values (not published)'), (readings, 'readings by eye (not published)')):
        say('  %s  %s' % (C.sha(p), n))

    with concurrent.futures.ThreadPoolExecutor(4) as jobs:
        all_pass = open_samples(bundle, untouched, readings, work, bench)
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
