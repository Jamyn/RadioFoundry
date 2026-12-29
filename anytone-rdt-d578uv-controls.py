#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Is a result of anytone-rdt-d578uv-analyse.py there only because it was put in? Runs it on samples that were changed on purpose, and looks whether the layout follows.

    python3 anytone-rdt-d578uv-controls.py /bundle LAYOUT.json > anytone-rdt-d578uv-controls.txt

files:   in every file three bytes are put in near the beginning, two bytes of settings change places, and the codes of one setting are raised by 7. The layout has to show just that, and everything else as before.
records: in all records the names of two settings are exchanged, the values of a third are shuffled among its samples, and all samples of a fourth are taken away. The first two have to change places, the others must not be found.
fewer:   every second sample is taken away, but for those of the groups single, text, number, cell, needed and program: many texts were only ever set in one or two of these, and without them the analysis can't know that a text stands there (it then stops or loses its way; that was tried).
         What is still found should be the same, or be marked as likely. Then the samples that were taken away are read with the layout found without them.
first:   all samples of the first set (random-*, edited-*; they were held back once) are taken away, with their pictures. Then they are read with the layout found without them, as if they had never been seen.
pictures: the texts that were read from the pictures (table SHOWN of the analysis) are changed in several ways, one after the other. A wrong text has to stop the analysis, a text that is changed everywhere has to change the layout.
"""
import sys, os, re, json, copy, random, gc, io, collections, difflib, importlib.util
from multiprocessing import get_context

HERE = os.path.dirname(os.path.abspath(__file__))


def program(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, 'anytone-rdt-d578uv-%s.py' % name))
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


def place(layout, name):
    f = next(f for f in layout['fields'] if f['window'] + ': ' + f['field'] == name)
    return f['enc']


def absolute(reader, layout, data, at):
    """where a byte of the layout is in this file"""
    class Trace(reader.Reader):
        def parts(self, nodes, p, out, last=None):
            for nd in nodes:
                q = super().parts([nd], p, out, last)
                if nd['id'] == at[0]:
                    found.append(p)
                if nd['t'] == 'list':
                    last = out[nd['id']]
                p = q
            return p
    found = []
    Trace(layout, data, {}).parts(layout['structure'], 0, {})
    return found[0] + at[1]


# the settings that are used; any others would do
SWAP = 'Display: Menu Exit Time[s]', 'Alert Tone: SMS Alert'
RAISE = 'Power-on: Power-on Interface'
EXCHANGE = 'Key Function: Short Key P1', 'Key Function: Short Key P2'
SHUFFLE = 'Work Mode: VF/MR(A)'
AWAY = 'Record: Record Function'


# (window, field), {text: the text put in its place}, what has to happen
READ_WRONG = [(('Channel', 'DMR MODE'), {'Repeater': 'DMO/simplex', 'DMO/simplex': 'Repeater'}, 'the two texts change places'), (('Channel', 'DTMF ID'), {'2': '4'}, 'stop'), (('GPS Roaming', 'Zone'), {'ZONE ALPHA': 'ZONE GAMMA', 'ZONE GAMMA': 'ZONE ALPHA'}, 'stop'),
              (('Zone', 'B Channel'), {'STORK 13': 'STORK 14'}, 'stop'), (('Hot Key', 'Content'), {'STATE NO 4': 'Hot text number 3', 'Hot text number 3': 'STATE NO 4'}, 'stop'), (('ARC4 Encryption Code', 'No.'), {'Off': 'None'}, 'the other word'),
              (('2Tone decode', '2nd Tone Frequency[Hz]'), {'': '-'}, 'the other word'), (('Channel', 'R5toneBot'), {'customize': 'own'}, 'the other word'), (('Contact/Talk Groups', 'Call Alert'), {'None': 'Ring', 'Ring': 'None'}, 'another rule for each'),
              (('Channel', 'Talk Around(Simplex)'), {'ticked': 'not ticked', 'not ticked': 'ticked'}, 'no rule'), (('Digital Contact List 1', 'TG/DMR ID'), {'16777215': '16777216'}, 'the other number')]


def read_wrong(A, say):
    """lets the step run with each of the changed tables before it runs with the right one"""
    right, run = A.SHOWN, A.Boxes.run

    def several(self):
        for key, change, should in READ_WRONG:
            A.SHOWN = {k: {change.get(t, t): p for t, p in v.items()} if k == key else v for k, v in right.items()}
            trial = A.Boxes(self.layout, copy.deepcopy(self.out))
            trial.log = lambda *a: None
            try:
                run(trial)
                e = trial.find(key)[0]['enc']
                if e is None:
                    say.append('%s: %s: the texts exchanged; has to happen: %s; not settled, the field is unknown' % (*key, should))
                    continue
                got = 'found: ' + ('; '.join('%s%s -> %s' % (' or '.join('any number' if x == '*' else str(x) for x in r['own']), ''.join(', %s %s' % (w['by'], w['is']) if 'texts' not in w else ', %s %s %s' % (w['by'], 'not' if w['is'] == 'not' else 'is', '/'.join(w['texts'].get(str(c), str(c)) for c in w['codes'])) for w in r['where']), r.get('shows', 'the same')) for r in e['rules']) if 'rules' in e else json.dumps({k: e[k] for k in ('words', 'empty') if k in e}, ensure_ascii=False))
            except SystemExit as x:
                got = 'stopped: ' + str(x)[:160]
            say.append('%s: %s with %s; has to happen: %s; %s' % (*key, ', '.join('`%s` read as `%s`' % x for x in change.items()), should, got[:600]))
        A.SHOWN = right
        run(self)
    A.Boxes.run = several


def experiment(x):
    kind, root, path = x
    gc.disable()
    A, reader = program('analyse'), program('decode')
    old = json.load(open(path, encoding='utf-8'))
    SV, lines = A.survey(root)
    S = A.load_all(root, SV)
    say, rnd = [], random.Random(3)
    names = {f['window'] + ': ' + f['field']: f for f in old['fields']}
    if kind == 'files':
        a, b, c = (place(old, n)['at'] for n in (*SWAP, RAISE))
        for s in S:
            d = bytearray(s.data)
            i, j, k = (absolute(reader, old, s.data, x) for x in (a, b, c))
            d[i], d[j] = d[j], d[i]
            d[k] = (d[k] + 7) % 256
            d[16:16] = b'\x05\x06\x07'
            s.data = bytes(d)
    if kind == 'records':
        split = lambda n: tuple(n.split(': ', 1))
        ex = {split(EXCHANGE[0]): split(EXCHANGE[1]), split(EXCHANGE[1]): split(EXCHANGE[0])}
        for s in S:
            s.win = {((*ex[w, f][:1], r, ex[w, f][1]) if (w, f) in ex else (w, r, f)): v for (w, r, f), v in s.win.items()}
            s.touched = {((*ex[w, f][:1], r, ex[w, f][1]) if (w, f) in ex else (w, r, f)) for w, r, f in s.touched}
        w, f = split(SHUFFLE)
        some = [s for s in S if (w, 1, f) in s.win]
        vals = [s.win[w, 1, f] for s in some]
        rnd.shuffle(vals)
        for s, v in zip(some, vals):
            s.win[w, 1, f] = v
        w, f = split(AWAY)
        n = len(S)
        S = [s for s in S if (w, 1, f) not in s.win]
        say.append('%s: %d samples taken away' % (AWAY, n - len(S)))
        say.append('%s: the values of %d samples shuffled' % (SHUFFLE, len(some)))
    if kind == 'pictures':
        read_wrong(A, say)
    if kind == 'fewer':
        n = len(S)
        keep = ('single', 'text', 'number', 'cell', 'needed', 'program', 'baseline')
        left_out = [s for k, s in enumerate(S) if not (k % 2 or s.name.startswith(keep))]
        S = [s for k, s in enumerate(S) if k % 2 or s.name.startswith(keep)]
        say.append('%d of %d samples left' % (len(S), n))
    if kind == 'first':
        away = {s.name for s in S if not os.path.exists(os.path.join(root, 'main', 'samples', s.name + '.rdt'))}
        left_out, S = [s for s in S if s.name in away], [s for s in S if s.name not in away]
        say.append('%d samples left, %d taken away' % (len(S), len(left_out)))
    log = open(os.environ['CONTROL_LOG'] + kind, 'w', buffering=1) if 'CONTROL_LOG' in os.environ else io.StringIO()   # to look at while it runs
    try:
        new = A.derive(S, SV, lines, root, lambda *a: log.write(' '.join(map(str, a)) + '\n'))
    except SystemExit as e:
        return kind, say + ['the analysis stopped: %s' % e, '' if 'CONTROL_LOG' in os.environ else log.getvalue()[-300:]]
    if kind == 'pictures':
        plain = lambda x: json.dumps({k: v for k, v in x.items() if k != 'builds'}, sort_keys=True)
        return kind, say + ['with the right table again the layout is %s' % ('the same as before' if plain(json.loads(json.dumps(new))) == plain(old) else 'ANOTHER ONE')]
    # parts of the file are numbered in their order: if one isn't found, all behind it have other numbers. So they are matched by their kinds, in the order of the file
    every = lambda L: [x for n in L['structure'] for x in [n] + n.get('item', []) + n.get('then', [])]
    ids = lambda L: [x['id'] for x in every(L)]
    kinds = lambda L: [str((x['t'], x.get('n'), x.get('list'), x.get('field'), x.get('col'))) for x in every(L)]
    if len(ids(old)) != len(ids(new)):
        say.append('the structure has %d parts instead of %d' % (len(ids(new)), len(ids(old))))
    back = {}
    for op, a, b, c, d in difflib.SequenceMatcher(None, kinds(old), kinds(new), False).get_opcodes():
        back.update(zip(ids(new)[c:d], ids(old)[a:b]))
        if op != 'equal':
            for x in every(old)[a:b][d - c:]:
                say.append('a part that isn\'t found: %s, %s%s' % (x['id'], x['t'], ' (%s)' % ': '.join(x['field']) if 'field' in x else ''))

    def plain(e, back=back):
        if isinstance(e, dict):
            return {k: plain(v, back) for k, v in e.items() if k not in ('seen', 'place_shown_by', 'gone_shown_by', 'beyond_shown_by', 'within', 'taken_from', 'taken_over', 'untouched')}
        if isinstance(e, list) and len(e) == 2 and e[0] in back and isinstance(e[1], int):
            return [back[e[0]], e[1]]
        return [plain(x, back) for x in e] if isinstance(e, list) else back.get(e, e) if isinstance(e, str) else e
    size = {x['id']: x.get('n') for x in every(old)}
    say.append('parts of the file with another size: %s' % (', '.join('%s: %s bytes, were %s' % (back[x['id']], x.get('n'), size[back[x['id']]]) for x in every(new) if x['id'] in back and x.get('n') != size[back[x['id']]]) or 'none'))
    say.append('size field: file size less %d, was %d' % (new['check']['size']['less'], old['check']['size']['less']))
    N = {f['window'] + ': ' + f['field']: f for f in new['fields']}
    # the same place and the same way of writing, all codes known before with the same text: fewer samples only show fewer of them
    pairs = lambda e: ({(k, str(v)) for k, v in e['codes'].items()} if isinstance(e.get('codes'), dict) else {(str(v), i) for i, v in enumerate(e.get('codes') or ())})
    same, less, other, lost = 0, [], [], []
    for k, f in names.items():
        a, b = f['enc'], (N.get(k) or {}).get('enc')
        if a and not b:
            lost.append(k)
            continue
        x, y = plain(a, {}), plain(b)
        if x == y:
            same += 1
        elif x and x.get('at') == y.get('at') and x.get('as') == y.get('as') and x.get('mask') == y.get('mask') and x.get('first') == y.get('first') and pairs(y) <= pairs(x):
            less.append(k)
        else:
            keys = sorted(q for q in {*x, *y} if x.get(q) != y.get(q))
            other.append('%s (%s): %s, was %s' % (k, N[k]['sure'] + (', marked: same place as ' + N[k]['same_place_as'] if 'same_place_as' in N[k] else ''), str({q: y.get(q) for q in keys})[:160], str({q: x.get(q) for q in keys})[:160]))
    say.append('settings: %d as before, %d at the same place and in the same way with other limits or fewer known choices, %d otherwise, %d not found' % (same, len(less), len(other), len(lost)))
    say += ['   otherwise: ' + x for x in other]
    if less:
        say.append('   same place and way: ' + '; '.join(less))
    if lost:
        say.append('   not found: ' + '; '.join(lost))
    same, other = 0, []
    for l, x in old['lists'].items():
        for i, c in enumerate(x.get('columns', [])):
            try:
                d = new['lists'][l]['columns'][i]['enc']
            except (KeyError, IndexError):
                d = None
            if plain(c['enc'], {}) == plain(d):
                same += 1
            else:
                other.append('%s, column %s: %s' % (l, c['name'], str(plain(d))[:140]))
    say.append('columns of exports: %d as before, %d otherwise' % (same, len(other)))
    say += ['   otherwise: ' + x for x in other[:20]]
    if kind in ('fewer', 'first'):   # a real test: the samples that were left out are read with the new layout
        wrong, unknown, values, same_files = collections.Counter(), collections.Counter(), 0, 0
        for s in left_out:
            a = dict(leaves(reader.decode(old, s.data)))
            try:
                b = dict(leaves(reader.decode(new, s.data)))
            except reader.Refused as e:
                wrong['refused: %s' % str(e)[:60]] += 1
                continue
            values += len(a)
            bad = [k for k in a.keys() | b.keys() if a.get(k) != b.get(k)]
            for k in bad:
                (unknown if isinstance(b.get(k), str) and b[k].startswith('unknown') else wrong)[re.sub(r'/\d+(?=/|$)', '/n', k[0]) if 'export/' not in k[0] else re.sub(r'lines/\d+', 'lines/n', k[0])] += 1
            same_files += not bad
        say.append('the %d samples that were left out, read with the new layout: %d values; %d files without any difference to the full layout; otherwise %d, unknown instead %d' % (len(left_out), values, same_files, sum(wrong.values()), sum(unknown.values())))
        say += ['   otherwise in %d: %s' % (n, k) for k, n in sorted(wrong.items(), key=lambda x: (-x[1], x[0]))]
        say.append('   unknown instead: ' + '; '.join('%s (%d)' % x for x in sorted(unknown.items(), key=lambda x: (-x[1], x[0]))))
    return kind, say


def leaves(x, name=''):
    """all values of an OUT.json with their names"""
    if isinstance(x, dict) and 'unknown' in x:
        yield (name,), 'unknown: ' + x['unknown']
    elif isinstance(x, dict) and 'choice' in x:   # one value
        yield (name,), json.dumps(x)
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ('notes', 'unexplained'):
                yield from leaves(v, name + ('/' if name else '') + k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, '%s/%d' % (name, i))
        yield (name + '/number',), len(x)
    else:
        yield (name,), x


def main(argv):
    if len(argv) < 3 or set(argv[3:]) - {'files', 'records', 'fewer', 'first', 'pictures'}:
        print(__doc__, file=sys.stderr)
        return 2
    jobs = [(k, argv[1], argv[2]) for k in (argv[3:] or ['files', 'records', 'fewer', 'first', 'pictures'])]
    print('SPDX-License-Identifier: MIT\nCopyright (c) 2026 The RadioFoundry Authors\n\nControls of the analysis, made by anytone-rdt-d578uv-controls.py. Settings used: change places %s; codes raised %s; names exchanged %s; shuffled %s; taken away %s.' % (' / '.join(SWAP), RAISE, ' / '.join(EXCHANGE), SHUFFLE, AWAY))
    with get_context('spawn').Pool(3) as pool:   # each needs about a gigabyte of memory
        for kind, say in pool.imap(experiment, jobs):
            print('\n%s\n' % kind)
            for x in say:
                print('   ' + x)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
