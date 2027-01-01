#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Is a result of anytone-rdt-d578uv-analyse.py there only because it was put in? Runs it on samples that were changed on purpose, and looks whether the layout follows.

    python3 anytone-rdt-d578uv-controls.py /bundle LAYOUT.json > anytone-rdt-d578uv-controls.txt

files:   in every file three bytes are put in near the beginning, two bytes of settings change places, and the codes of one setting are raised by 7. In every record of a digital contact the four bits with the highest bits of the line number are turned round by one place, so that the bit that is never used stands below them. The layout has to show just that, and everything else as before.
records: in all records the names of two settings are exchanged, the values of a third are shuffled among its samples, and all samples of a fourth are taken away. The first two have to change places, the others must not be found.
fewer:   every second sample is taken away, but for those of the groups single, text, number, cell, needed and program: many texts were only ever set in one or two of these, and without them the analysis can't know that a text stands there (it then stops or loses its way; that was tried).
         Which half is taken away matters for the same reason: with the samples of odd numbers the structure is found, with those of even numbers it isn't, in any useful time. So this control says something about the half that is used, not about any half.
         The samples with long lists (added-long) and those that came after them (added-wanted3, added-rehearsal3, added-zonebox, added-asked4, added-asked5, added-late, added-allcall) are counted for themselves, each set apart, so that they don't change which half of the others it is. When they were counted together with the others, it was the other half, and the search for the structure came to no end.
         What is still found should be the same, or be marked as likely. Then the samples that were taken away are read with the layout found without them.
first:   all samples of the added sets are taken away, with their pictures: first-set (random-*, edited-*; they were held back once), added-tick, added-long, added-wanted3, added-rehearsal3, added-zonebox, added-asked4, added-asked5, added-late, added-allcall. Without added-long and the two after it no sample has more than 10,000 digital contacts, and without added-wanted3 and added-rehearsal3 no friend is in a line above 59 and few channels have a type other than A-Analog together with the other settings that count. Then they are read with the layout found without them, as if they had never been seen. Of the long lists only those may be read whose lines have numbers of two bytes; the others have to be refused.
pictures: the texts that were read from the pictures (table SHOWN of the analysis) are changed in several ways, one after the other. A wrong text has to stop the analysis, a text that is changed everywhere has to change the layout. And the lines of the channels whose window is unknown because no picture shows it have to go from the layout as soon as there is a picture. A picture just before OK counts for a line that isn't there only if nothing before wrote the box: made-up steps before it, and steps taken away, have to change that. And the pictures of windows that were opened again, which the layout names for MEM Zone(B), are taken away: the picture just before OK has to take their place, and without that one too the case has to be unknown.

The five run one after the other, each in a process of its own, because the long lists need much memory.
"""
import sys, os, re, json, copy, random, gc, io, signal, itertools, collections, difflib, importlib.util
from multiprocessing import get_context

sys.dont_write_bytecode = True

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


def every_field(layout):
    """the fields of windows, those that are there once and those on the lines of lists and tables"""
    return {f['window'] + ': ' + f['field']: f for fs in [layout['fields'], *(x.get('fields', []) for part in ('lists', 'tables') for x in layout[part].values())] for f in fs}


def encodings(layout):
    """how each field is written; of one that the window shows as the export does: its column"""
    out = {k: f['enc'] for k, f in every_field(layout).items()}
    for x in layout['lists'].values():
        for f in x.get('fields', []):
            if not f['enc'] and f.get('same_words') and isinstance(f.get('column'), int):
                out[f['window'] + ': ' + f['field']] = x['columns'][f['column']]['enc']
    return out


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


CONTACTS = 'DigitalContactList'


def turned(reader, layout, data):
    """the file with the lowest four bits of the byte with the highest bits of a line number turned round by one place, in all records of digital contacts"""
    l = layout['lists'][CONTACTS]
    first = next(n for n in layout['structure'] if n['id'] == l['node'])['item'][0]['id']

    class Trace(reader.Reader):
        def parts(self, nodes, p, out, last=None):
            for nd in nodes:
                q = super().parts([nd], p, out, last)
                if nd['id'] == first:
                    found.append(p)
                if nd['t'] == 'list':
                    last = out[nd['id']]
                p = q
            return p
    found, d = [], bytearray(data)
    Trace(layout, data, {}).parts(layout['structure'], 0, {})
    for p in found:
        c = d[p + l['number']['more']['at']]
        d[p + l['number']['more']['at']] = c & 0xf0 | c << 1 & 0xf | c >> 3 & 1
    return bytes(d)


def numbers_said(layout):
    """how the lines of the digital contacts are numbered, in short"""
    n = layout['lists'][CONTACTS]['number']
    m = n.get('more')
    return '%d bytes at byte %d%s' % (n['w'], n.get('at', 0), ', highest bits in bits %02x of byte %d, bits %02x beside them never set, first in line %d' % (m['mask'], m['at'], m['never_set'], n['split']['first_line_with']) if m else ', no more bits')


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
              (('Channel', 'Band Width'), {'12.5K': '25K', '25K': '12.5K'}, 'the two texts change places'), (('Channel', 'Optional Signal'), {'DTMF': '2Tone'}, 'another text for `DTMF`'),
              (('Channel', 'Color Code'), {'0': '1', '1': '0'}, 'the two texts change places, and 15 is shown as `1` with DMR MODE 2 and 3'), (('Channel', 'Squelch Mode'), {'Carrier': 'CTCSS/DCS', 'CTCSS/DCS': 'Carrier'}, 'the two texts change places in every rule'), (('Channel', 'Squelch Mode'), {'CTCSS/DCS': 'Optional Signal'}, 'another text for `CTCSS/DCS`'),
              (('Channel', 'Talk Around(Simplex)'), {'ticked': 'not ticked', 'not ticked': 'ticked'}, 'stop'), (('Digital Contact List 1', 'TG/DMR ID'), {'16777215': '16777216'}, 'not settled: the pictures of both lists count for this number, and the other list still has 16777215'),
              (('Zone', 'A Channel'), {'RUPIGIVA': 'DATO_'}, 'stop'), (('Hot Key', 'Digi Call Type'), {'Person Call': 'All Call', 'All Call': 'Person Call'}, 'the two texts change places in every rule, or stop'),
              (('Digital Contact List 1', 'Call Type'), {'Group Call': 'All Call', 'All Call': 'Group Call'}, 'the two texts change places in every rule, or stop')]


def before(kinds, key, pictures, add=(), away=()):
    """the steps before the window of this box, with a kind of step added to the first one or taken away"""
    at = min(nr for nr, w, _, _ in pictures if w == key[0])
    return {n: (k | set(add) if n == min(kinds) else k) - set(away) if n < at else k for n, k in kinds.items()}


# (box, what is changed, samples, change of the pictures and steps, pictures that have to be found). A picture counts only if the file still named the line of the baseline: OK in another tab before writes the box
FIVE = {'tick-01-b': 21, 'wanted-08-alias': 21, 'wanted-08-amateur': 22, 'wanted-08-d': 22, 'wanted-08-e': 21}
THREE = ['rehearsal3-edited-02-entered-1', 'third-edited-05-entered-1', 'third-edited-09-entered-4']
THEIRS = tuple(p.split('-entered-')[0] for p in THREE)
BEFORE_OK = [
    (('Work Mode', 'MEM Zone(B)'), 'the records as they are', (), None, THREE),
    (('Work Mode', 'MEM Zone(B)'), 'a made-up OK in another tab before', THEIRS, lambda p, k, key: (p, before(k, key, p, add=['window optional'])), []),
    (('Work Mode', 'MEM Zone(B)'), 'a made-up choice in the box', THEIRS, lambda p, k, key: ([(*x[:3], x[3] | {key[1]}) for x in p], k), []),
    (('AM/FM', 'FM Work Channel'), 'the records as they are', (), None, []),
    (('AM/FM', 'FM Work Channel'), 'five samples without the OK in other tabs before', tuple(FIVE), lambda p, k, key: (p, before(k, key, p, away=['window optional'])), ['%s-entered-%d' % x for x in FIVE.items()]),
]


def read_wrong(A, say):
    """lets the step run with each of the changed tables before it runs with the right one"""
    right, run = A.SHOWN, A.Boxes.run

    def several(self):
        for key, change, should in READ_WRONG:
            texts = {}
            for t, p in right[key].items():   # two texts can become the same
                texts[change.get(t, t)] = (texts.get(change.get(t, t), '') + ' ' + p).strip()
            A.SHOWN = {k: texts if k == key else v for k, v in right.items()}
            trial = A.Boxes(self.layout, copy.deepcopy(self.out))
            trial.log = lambda *a: None
            trial.last_windows = dict   # they are tried for themselves, below
            try:
                run(trial)
                e = trial.find(key)[0]['enc']
                if e is None:
                    say.append('%s: %s: the texts exchanged; has to happen: %s; not settled, the field is unknown' % (*key, should))
                    continue
                got = 'found: ' + ('; '.join('%s%s -> %s' % (' or '.join('any number' if x == '*' else str(x) for x in r['own']), ''.join(', %s %s' % (w['by'], ' or '.join(w['states']) if w['is'] == 'beside' else w['is']) if 'texts' not in w else ', %s %s %s' % (w['by'], 'not' if w['is'] == 'not' else 'is', '/'.join(w['texts'].get(str(c), str(c)) for c in w['codes'])) for w in r['where']), r.get('shows', 'the same')) for r in e['rules']) if 'rules' in e else json.dumps({k: e[k] for k in ('words', 'empty') if k in e}, ensure_ascii=False))
            except SystemExit as x:
                got = 'stopped: ' + str(x)[:160]
            say.append('%s: %s with %s; has to happen: %s; %s' % (*key, ', '.join('`%s` read as `%s`' % x for x in change.items()), should, got[:600]))
        A.SHOWN = right
        run(self)
        for key, what, names, change, should in BEFORE_OK:
            kept = {n: (self.S[n].before_ok, self.S[n].kinds) for n in names if n in self.S}
            for n in kept:
                self.S[n].before_ok, self.S[n].kinds = change(*kept[n], key)
            e = next(e for k, _, _, e, _, _ in self.boxes_with_lines() if k == key)
            got = sorted(p for s, p, vec, lines in self.left_before_ok(key, e)[0] if str(self.code(e, None, vec)) not in e['words'] and self.offered_now(s, e, lines) and self.code(e, None, vec) + 1 - e['first'] not in self.offered_now(s, e, lines))
            for n, (a, b) in kept.items():
                self.S[n].before_ok, self.S[n].kinds = a, b
            say.append('%s: %s: %s: pictures just before OK that show it with a line that isn\'t there; has to happen: %s; found: %s%s' % (*key, what, ', '.join(sorted(should)) or 'none', ', '.join(got) or 'none', '' if got == sorted(should) else ' - OTHERWISE'))
        key, two = ('Work Mode', 'MEM Zone(B)'), ['zonebox-1-first-002', 'zonebox-2-first-002']
        total = None
        # source: the bundle notes: zonebox-1 and -2 were made for this box; asked5-1-* and -11-* have codeplugs without a zone on line 1 too. The layout names some examples and how many pictures there are
        for what, away, no_ok, should in (('the pictures as they are', (), False, None), ('without those of zonebox-*', ('zonebox-',), False, None), ('without those of asked5-*', ('asked5-',), False, {'before': two}), ('without those of zonebox-* and asked5-*', ('zonebox-', 'asked5-'), False, {'before': THREE}), ('without any', ('zonebox-', 'asked5-'), True, {})):
            kept = [(s, s.pics, s.before_ok) for s in self.S.values()]
            for s in self.S.values():
                if away and s.name.startswith(away):
                    s.pics = {}
                if no_ok:
                    s.before_ok = []
            trial = A.Boxes(self.layout, copy.deepcopy(self.out))
            trial.log = lambda *a: None
            trial.missing_cases()
            e = next(e for k, _, _, e, _, _ in trial.boxes_with_lines() if k == key)
            by = e.get('gone_in_shown_by', {})
            for s, a, b in kept:
                s.pics, s.before_ok = a, b
            if should is None:   # all pictures, or two fewer
                number = sum(v.get('pictures', len(v['names'])) for v in by.values())
                total = number if total is None else total
                want = total - (2 if away else 0)
                if away and not want:
                    continue   # there are no others: the next ones say it
                good = number == want >= (0 if away else 2) and e.get('gone_in', []) == ['before'] and not any(n.startswith(away) for v in by.values() for n in v['names'] if away)
                say.append('%s: %s, %s: the pictures of a line that isn\'t there; has to happen: %s, all in front of the first zone; found: %d, known: %s%s' % (*key, what, 'two fewer' if away else 'at least the two of zonebox-*', number, e.get('gone_in'), '' if good else ' - OTHERWISE'))
                continue
            got = {k: v['names'] for k, v in by.items()}
            good = got == should and e.get('gone_in', []) == sorted(should)
            say.append('%s: %s, %s: the pictures of a line that isn\'t there; has to happen: %s; found: %s, known: %s%s' % (*key, what, json.dumps(should), json.dumps(got), e.get('gone_in'), '' if good else ' - OTHERWISE'))
        known, whole = A.LAST_SHOWN, self.last_windows()   # the windows of the two lines at the end: known just as far as the table of their pictures goes?
        for name in sorted(n for n in known if n in self.pics):
            A.LAST_SHOWN = {k: v for k, v in known.items() if k != name}
            less = self.last_windows()
            left = {p: y['pictures'] for p, y in less.items()}
            should = {p: [n for n in y['pictures'] if n != name] for p, y in whole.items()}
            few = lambda a, b: a != b and ('texts' in b and 'texts' not in a or all(x in b['seen'] for x in a['seen']) and ('texts' in b or 'texts' not in a))   # a box that follows the general rule is known for every text
            boxes = [(less[p]['fields'].get(k, {'seen': []}), y) for p in whole for k, y in whole[p]['fields'].items()]
            fewer, more = sum(few(a, b) for a, b in boxes), sum(a != b and not few(a, b) and a.get('texts', 0) >= b.get('texts', 0) for a, b in boxes)
            say.append('Channel, the windows of the last two lines, without the picture %s: has to happen: the others stay; found: %s; %d boxes with less, %d with more%s' % (name, json.dumps(left), fewer, more, '' if left == should and not more else ' - OTHERWISE'))
            A.LAST_SHOWN = {**known, name: dict(known[name], **{'2Tone ID': '99'})}
            try:
                self.last_windows()
                got = 'nothing noticed - OTHERWISE'
            except SystemExit as x:
                got = 'stopped: %s' % x
            say.append('Channel, the windows of the last two lines, %s with another 2Tone ID; has to happen: the run stops; %s' % (name, got))
        A.LAST_SHOWN = known
        names = A.MISSING_SHOWN   # an empty cell of a contact that isn't there: another text has to be noticed
        A.MISSING_SHOWN = {k: dict(v, text='Off') for k, v in names.items()}
        try:
            A.Boxes(self.layout, copy.deepcopy(self.out)).missing_words()
            got = 'nothing noticed - OTHERWISE'
        except SystemExit as x:
            got = 'stopped: %s' % x
        A.MISSING_SHOWN = names
        say.append('Hot Key, Call Object: another text in the pictures of a missing contact; has to happen: the run stops; %s' % got)
    A.Boxes.run = several


LONGEST = 3600   # seconds for one analysis


def experiment(x):
    """-> kind, the new layout if samples are to be read with it, their names, what is to be said"""
    kind, root, path = x
    gc.disable()
    A, reader = program('analyse'), program('decode')
    old = json.load(open(path, encoding='utf-8'))
    SV, lines = A.survey(root)
    S = A.load_all(root, SV)
    say, rnd = [], random.Random(3)
    names = every_field(old)
    if kind == 'files':
        a, b, c = (place(old, n)['at'] for n in (*SWAP, RAISE))
        for s in S:
            d = bytearray(s.data)
            i, j, k = (absolute(reader, old, s.data, x) for x in (a, b, c))
            d[i], d[j] = d[j], d[i]
            d[k] = (d[k] + 7) % 256
            d = bytearray(turned(reader, old, bytes(d)))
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
        sets = collections.defaultdict(list)
        for s in S:
            p = A.where_is(root, 'main', 'samples', s.name + '.rdt')
            sets[next((x for x in ('added-long', 'added-wanted3', 'added-rehearsal3', 'added-zonebox', 'added-asked4', 'added-asked5', 'added-late', 'added-allcall', 'second-set', 'third-set') if x in p), '')].append(s.name)
        odd = {x for some in sets.values() for x in some[1::2]}
        left_out = [s.name for s in S if s.name in odd and not s.name.startswith(keep)]
        S = [s for s in S if s.name not in odd or s.name.startswith(keep)]
        say.append('%d of %d samples left' % (len(S), n))
    if kind == 'first':
        away = {s.name for s in S if not os.path.exists(os.path.join(root, 'main', 'samples', s.name + '.rdt'))}
        left_out, S = [s.name for s in S if s.name in away], [s for s in S if s.name not in away]
        say.append('%d samples left, %d taken away' % (len(S), len(left_out)))
    s = None   # nor is the last sample needed any more
    log = open(os.environ['CONTROL_LOG'] + kind, 'w', buffering=1) if 'CONTROL_LOG' in os.environ else io.StringIO()   # to look at while it runs
    if hasattr(signal, 'SIGALRM'):   # an analysis that has lost its way may not come to an end
        def too_long(*_):
            raise SystemExit('no end after %d minutes' % (LONGEST // 60))
        signal.signal(signal.SIGALRM, too_long)
        signal.alarm(LONGEST)
    try:
        new = A.derive(S, SV, lines, root, lambda *a: log.write(' '.join(map(str, a)) + '\n'))
        if hasattr(signal, 'SIGALRM'):
            signal.alarm(0)
    except SystemExit as e:
        return kind, None, [], say + ['the analysis stopped: %s' % e, '' if 'CONTROL_LOG' in os.environ else log.getvalue()[-300:]]
    if kind == 'pictures':
        plain = lambda x: json.dumps({k: v for k, v in x.items() if k != 'builds'}, sort_keys=True)
        return kind, None, [], say + ['with the right table again the layout is %s' % ('the same as before' if plain(json.loads(json.dumps(new))) == plain(old) else 'ANOTHER ONE')]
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
            return {k: plain(v, back) for k, v in e.items() if k not in ('seen', 'place_shown_by', 'gone_shown_by', 'gone_in_shown_by', 'empty_shown_by', 'missing_in', 'pictures', 'pictures_without', 'beyond_shown_by', 'within', 'taken_from', 'taken_over', 'untouched', 'evidence')}
        if isinstance(e, list) and len(e) == 2 and isinstance(e[0], str) and e[0] in back and isinstance(e[1], int):
            return [back[e[0]], e[1]]
        return [plain(x, back) for x in e] if isinstance(e, list) else back.get(e, e) if isinstance(e, str) else e
    size = {x['id']: x.get('n') for x in every(old)}
    say.append('parts of the file with another size: %s' % (', '.join('%s: %s bytes, were %s' % (back[x['id']], x.get('n'), size[back[x['id']]]) for x in every(new) if x['id'] in back and x.get('n') != size[back[x['id']]]) or 'none'))
    say.append('numbers of the lines of digital contacts: %s; were: %s' % (numbers_said(new), numbers_said(old)))
    say.append('size field: file size less %d, was %d' % (new['check']['size']['less'], old['check']['size']['less']))
    N = every_field(new)
    # the same place and the same way of writing, all codes known before with the same text: fewer samples only show fewer of them
    pairs = lambda e: ({(k, str(v)) for k, v in e['codes'].items()} if isinstance(e.get('codes'), dict) else {(str(v), i) for i, v in enumerate(e.get('codes') or ())})
    same, less, other, lost = 0, [], [], []
    was, now = encodings(old), encodings(new)
    for k in names:
        a, b = was[k], now.get(k)
        if a and not b:
            lost.append(k)
            continue
        x, y = plain(a, {}), plain(b)
        if x == y:
            same += 1
            continue
        if 'shown_by' in (x.get('as'), y.get('as')):   # what the box shows depends on another setting: the place and the codes are compared; the rules can be fewer
            x, y = (e['of'] if e.get('as') == 'shown_by' else e for e in (x, y))
        if x and x.get('at') == y.get('at') and x.get('as') == y.get('as') and x.get('mask') == y.get('mask') and x.get('first') == y.get('first') and pairs(y) <= pairs(x):
            less.append(k)
        else:
            keys = sorted(q for q in {*x, *y} if x.get(q) != y.get(q))
            other.append('%s (%s): %s, was %s' % (k, N[k]['sure'] + (', marked: same place as ' + N[k]['same_place_as'] if 'same_place_as' in N[k] else ''), str({q: y.get(q) for q in keys})[:160], str({q: x.get(q) for q in keys})[:160]))
    say.append('settings: %d as before, %d at the same place and in the same way with other limits, fewer known choices or fewer rules for the box, %d otherwise, %d not found' % (same, len(less), len(other), len(lost)))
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
    some = kind in ('fewer', 'first')   # a real test: the samples that were left out are read with the new layout
    return kind, new if some else None, left_out if some else [], say


def begin(old, new):
    global OLD, NEW, READER
    gc.disable()
    OLD, NEW, READER = old, new, program('decode')


def read_one(path):
    """one sample read with both layouts -> its name, how many values it has, how many of which are another one, how many unknown. The lines of a list one after the other: a long one isn't held in the memory"""
    wrong, unknown = collections.Counter(), collections.Counter()
    data, name = open(path, 'rb').read(), os.path.basename(path)[:-4]
    try:
        b = READER.decode(NEW, data, at_once=False)
    except READER.Refused as e:
        wrong['refused: %s' % str(e)[:60]] += 1
        return name, 0, wrong, unknown
    a = READER.decode(OLD, data, at_once=False)
    values = 0

    def compare(x, y, at=''):
        nonlocal values
        values += sum(1 for _ in leaves(x, at))
        for k, u, v in differences(x, y, at):
            (unknown if isinstance(v, str) and v.startswith('unknown') else wrong)[(re.sub(r'/\d+(?=/|$)', '/n', k[0]) if 'export/' not in k[0] else re.sub(r'lines/\d+', 'lines/n', k[0])) + (' (the same text, as a text and as a line of a list)' if other_form(u, v) else '')] += 1
    lines = [{l: x['lists'][l].pop('lines') for l in x['lists']} for x in (a, b)]
    compare(a, b)
    for l in {**lines[0], **lines[1]}:
        for i, (x, y) in enumerate(itertools.zip_longest(lines[0].get(l, ()), lines[1].get(l, ()))):
            compare(x, y, 'lists/%s/lines/%d' % (l, i))
    return name, values, wrong, unknown


def read_left_out(root, old, new, names):
    where = program('analyse').where_is
    paths = [where(root, 'main', 'samples', n + '.rdt') for n in names]
    paths.sort(key=lambda p: -os.path.getsize(p))
    wrong, unknown, values, same_files, long = collections.Counter(), collections.Counter(), 0, 0, {}
    with get_context('spawn').Pool(max(1, min(3, os.cpu_count() - 1, int(free_memory() * 0.8 // 1.5e9))), begin, (old, new)) as pool:
        for name, n, w, u in pool.imap_unordered(read_one, paths, 1):
            if os.path.getsize(where(root, 'main', 'samples', name + '.rdt')) > 1e6:
                long[name] = 'refused' if any(k.startswith('refused') for k in w) else 'otherwise' if w else 'as with the full layout' + (', %d values unknown' % sum(u.values()) if u else '')
            values += n
            same_files += not w and not u
            wrong.update(w)
            unknown.update(u)
    say = ['the %d samples that were left out, read with the new layout: %d values; %d files without any difference to the full layout; otherwise %d, unknown instead %d' % (len(names), values, same_files, sum(wrong.values()), sum(unknown.values()))]
    say += ['   otherwise in %d: %s' % (n, k) for k, n in sorted(wrong.items(), key=lambda x: (-x[1], x[0]))]
    if long:
        say.append('   files with a long list: ' + '; '.join('%s: %s' % x for x in sorted(long.items())))
    say.append('   unknown instead: ' + '; '.join('%s (%d)' % x for x in sorted(unknown.items(), key=lambda x: (-x[1], x[0]))))
    return say


def other_form(u, v):
    """a box that shows a line of a list is a text in one of the two and an object with the same text in the other; values as leaves() gives them"""
    if not isinstance(u, str) or not isinstance(v, str):
        return False
    line = [x.startswith('{"choice"') for x in (u, v)]
    text = [json.loads(x)['text'] if o else x for x, o in zip((u, v), line)]
    return line[0] != line[1] and text[0] == text[1]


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


def differences(a, b, name=''):
    """(name, value of a, value of b) where they aren't the same; part by part, so that a long list isn't held a second time"""
    both = lambda t: isinstance(a, t) and isinstance(b, t)
    if a == b:
        return
    if both(dict) and not {'unknown', 'choice'} & {*a, *b}:
        for k in {**a, **b}:
            if k not in ('notes', 'unexplained'):
                yield from differences(a.get(k), b.get(k), name + ('/' if name else '') + k)
    elif both(list):
        if len(a) != len(b):
            yield (name + '/number',), len(a), len(b)
        for i in range(max(len(a), len(b))):
            yield from differences(a[i] if i < len(a) else None, b[i] if i < len(b) else None, '%s/%d' % (name, i))
    else:
        x, y = dict(leaves(a, name)), dict(leaves(b, name))
        yield from ((k, x.get(k), y.get(k)) for k in sorted({*x, *y}) if x.get(k) != y.get(k))


def free_memory():
    try:
        return 1024 * int(re.search(r'MemAvailable:\s+(\d+)', open('/proc/meminfo').read()).group(1))
    except (OSError, AttributeError):
        return 4e9


def main(argv):
    if len(argv) < 3 or set(argv[3:]) - {'files', 'records', 'fewer', 'first', 'pictures'}:
        print(__doc__, file=sys.stderr)
        return 2
    jobs = [(k, argv[1], argv[2]) for k in (argv[3:] or ['files', 'records', 'fewer', 'first', 'pictures'])]
    print('SPDX-License-Identifier: MIT\nCopyright (c) 2026 The RadioFoundry Authors\n\nControls of the analysis, made by anytone-rdt-d578uv-controls.py. Settings used: change places %s; codes raised %s; names exchanged %s; shuffled %s; taken away %s.' % (' / '.join(SWAP), RAISE, ' / '.join(EXCHANGE), SHUFFLE, AWAY))
    old = json.load(open(argv[2], encoding='utf-8'))
    for x in jobs:   # one at a time: each needs several GB
        with get_context('spawn').Pool(1) as pool:
            kind, new, names, say = pool.apply(experiment, (x,))
        if new:
            say += read_left_out(argv[1], old, new, names)
        print('\n%s\n' % kind)
        for x in say:
            print('   ' + x, flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
