#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The auditor's second program: the tick of Talk Around(Simplex), the new samples, the older pictures, the reader's comparison, and what changed on the branch.

  anytone-rdt-d578uv-audit-2.py BUNDLE REPOSITORY WORK OLD [--table FILE] [PART ...]

BUNDLE has open/, held-back-2/ and later/, REPOSITORY is a clone of the evidence branch, WORK a folder for decoded files, OLD the commit that the first audit saw. FILE is the table of expected values of the second set, main build, that -expect.py makes; it isn't published.
Parts, all of them if none is named:
  looks     two rules, written down below, against every reading in the table of looks; and other rules, to see whether the table can tell them apart
  signed    the table of looks and the tables of hashes against the signed ones
  boxes     tick and focus in the pictures of the new samples, read here, against the table of looks
  older     every channel that was opened again in the samples of the first bundle: tick and focus in its picture, frequencies, tones and Reverse in its export
  both      lines of the held-back samples that have both Talk Around(Simplex) and Reverse; with --table also what the table of expected values has for them
  exports   the new samples: frozen decoder against exports; what OK changed
  reader    what compare.txt, tests.txt and the patch have, counted
  history   what changed on the branch since OLD
It takes the reading of CSV and PNG files and of signatures from anytone-rdt-d578uv-audit.py, which has to be in the same folder, and nothing from the scripts of the branch but -decode.py, the thing that is tested.
The output has names, places and numbers, and no value of a sample. Exit code: 0 if nothing differs, else 1.
"""
import collections, glob, importlib.util, json, os, re, subprocess, sys
sys.dont_write_bytecode = True
q = importlib.util.spec_from_file_location('audit', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anytone-rdt-d578uv-audit.py')); A = importlib.util.module_from_spec(q); q.loader.exec_module(A)
P, say, bad, tsv = A.P, A.say, A.bad, A.tsv
Count = collections.Counter
FREQ = ('Receive Frequency', 'Transmit Frequency', 'Correct Frequency[Hz]')
ORDER = ('Channel Name',) + FREQ      # the way of Tab from Channel Name on
SHOWS = (('first', 'focus_first'), ('half_a_second_later', 'focus_first'), ('after_tab_1', 'focus_after_tab_1'), ('after_tab_2', 'focus_after_tab_2'), ('after_tab_3', 'focus_after_tab_3'))
LIT = (b'\x00\x78\xd4', b'\x00\x78\xd7')
def channels(p):
    """{line: what the export has for the settings that matter here}"""
    head, *rows = A.cells(p); at = {h.strip(): i for i, h in enumerate(head)}
    return {int(r[0]): dict(rx=r[at['Receive Frequency']], tx=r[at['Transmit Frequency']], on=r[at['Talk Around(Simplex)']] == 'On', rev=r[at['Reverse']] == 'On', type=r[at['Channel Type']], tone=r[at['CTCSS/DCS Decode']] != 'Off' or r[at['CTCSS/DCS Encode']] != 'Off') for r in rows}
def opens_on_tone(c): return c['tone'] and c['type'] != 'D-Digital'
def left(path): return any(a in FREQ and a != b for a, b in zip(path, path[1:]))
def ticked(c, path):
    """the two rules of -tick.md: path is every field that had the focus, in order, the present one last"""
    return c['on'] and not c['rev'] and not (c['rx'] != c['tx'] and left(path))
OTHER = {
    'the export alone': lambda c, p: c['on'],
    'without the rule for Reverse': lambda c, p: c['on'] and not (c['rx'] != c['tx'] and left(p)),
    'without the rule for the frequencies': lambda c, p: c['on'] and not c['rev'],
    'only more than 47.4 MHz apart': lambda c, p: c['on'] and not c['rev'] and not (abs(float(c['rx']) - float(c['tx'])) > 47.4 and left(p)),
    'also with the same frequency twice': lambda c, p: c['on'] and not c['rev'] and not left(p),
    'on entering a frequency field': lambda c, p: c['on'] and not c['rev'] and not (c['rx'] != c['tx'] and any(f in FREQ for f in p)),
    'only on leaving Receive Frequency': lambda c, p: c['on'] and not c['rev'] and not (c['rx'] != c['tx'] and any(a == FREQ[0] != b for a, b in zip(p, p[1:]))),
    'not on leaving Correct Frequency[Hz]': lambda c, p: c['on'] and not c['rev'] and not (c['rx'] != c['tx'] and any(a in FREQ[:2] and a != b for a, b in zip(p, p[1:]))),
    'comes back once the focus is elsewhere': lambda c, p: c['on'] and not c['rev'] and not (c['rx'] != c['tx'] and left(p) and p[-1] in FREQ)}

def table(): return tsv(f'{R}/{P}-tick-looks.tsv')
def readings(r, c):
    """(place, what the table says, path) of every reading of a look whose path is known"""
    path = []
    for k, f in SHOWS:
        if not r[k]: continue
        if k != 'half_a_second_later': path = path + [r[f]]
        yield k, r[k], path
    if r['look'] == 'another way':
        path = [r['focus_first']]
        for x in r['own_look_after'].split(', '):
            if x.startswith('click into '): path = path + [x[11:]]
            elif x == 'two Tabs': path = path + list(ORDER[1:3])
        yield 'own', r['own_look'], path
    if r['look'] == 'compared by the script':
        n = int(r['own_look_after'].split()[0]); path = ['a tone'] + ['another'] * n if opens_on_tone(c) else list(ORDER[:n + 1])
        if (path[-1] in ORDER) != (r['own_look_focus'] in ORDER) or path[-1] in ORDER and path[-1] != r['own_look_focus']: bad(r['sample'], 'line', r['channel'], 'another focus than this program expects')
        yield 'own', r['own_look'], path

def looks():
    say('== looks =='); T = table(); X = {}; n = Count(); wrong = Count(); seen = collections.defaultdict(set); own = Count(); pairs = collections.defaultdict(dict); same = lambda r: tuple(v for k, v in r.items() if k not in ('runner', 'number', 'looks_before_since_start', 'channel_before', 'window_before'))
    for r in T:
        if r['sample'] not in X: X[r['sample']] = channels(f'{B}/later/tick/exports/{r["sample"]}/Channel.CSV')
        c = X[r['sample']][int(r['channel'])]
        if (r['export'] == 'On') != c['on'] or r['receive'] and (r['receive'], r['transmit'], r['channel_type']) != (c['rx'], c['tx'], c['type']): bad(r['sample'], 'look', r['number'], 'the table has another cell than the export')
        k = (r['sample'], r['build'], r['look'], r['channel'], r['looks_before_in_all'], r['own_look_after']); pairs[k][r['runner']] = same(r)
        if r['look'] == 'fields set by the steps': own['the same as the export' if (r['own_look'] == 'ticked') == c['on'] else 'otherwise'] += 1; own['of these with a rule that would take the tick away'] += c['on'] and (c['rev'] or c['rx'] != c['tx']); continue
        for where, shown, path in readings(r, c):
            n['readings'] += 1; n['On in the export' if c['on'] else 'Off in the export'] += 1
            if shown not in ('ticked', 'not ticked'): bad(r['sample'], r['number'], where, 'neither ticked nor not ticked'); continue
            if ticked(c, path) != (shown == 'ticked'): bad(r['sample'], 'look', r['number'], where, 'the two rules say otherwise')
            for name, f in OTHER.items(): wrong[name] += f(c, path) != (shown == 'ticked')
            if c['on']:
                kind = 'Reverse' if c['rev'] else 'the same frequency' if c['rx'] == c['tx'] else 'left' if left(path) else 'not left'; n[kind] += 1; seen[kind].add((r['sample'], r['channel'])); seen[kind, c['type']].add((r['sample'], r['channel']))
    for k, v in pairs.items():
        if len(v) != 2 or v['forward'] != v['backward']: bad(*k, 'the two runners differ')
    say(f'  {len(T)} looks, {len(pairs)} pairs of the two runners; {n["readings"]} readings that the two rules can be tested with: {n["On in the export"]} with On in the export, {n["Off in the export"]} with Off')
    say('  of those with On:'); ticks = {'Reverse': 'never ticked', 'the same frequency': 'always ticked', 'left': 'never ticked', 'not left': 'always ticked'}
    for k, t in (('Reverse', 'Reverse On'), ('the same frequency', 'the same frequency twice'), ('left', 'two frequencies, a frequency field was left'), ('not left', 'two frequencies, none was left')): say(f'    {n[k]:5} {t}: {ticks[k]}, {len(seen[k])} channels, by type {sorted(len(seen[x]) for x in seen if isinstance(x, tuple) and x[0] == k)}')
    say(f'  windows in which the steps set fields: {own["the same as the export"]} the same as the export, {own["otherwise"]} otherwise; {own["of these with a rule that would take the tick away"]} have two frequencies or Reverse. The table does not say what was done in them, so they test nothing')
    d = {f'{abs(float(c["rx"]) - float(c["tx"])):.5f}' for s, l in seen['left'] for c in [X[s][int(l)]]}; say(f'  different distances at which the tick went away: {len(d)}; the smallest is the step of a 12.5 kHz raster: {min(map(float, d)) == 0.0125}')
    say('  readings that another rule gets wrong:'); [say(f'    {wrong[k]:5} {k}') for k in OTHER]
    for k in OTHER:
        if not wrong[k]: bad('the table cannot tell this rule from the two:', k)

def signed():
    say('== signed =='); T = table(); S = {}; runs = sorted(os.path.basename(p) for p in glob.glob(f'{R}/{P}-signed-tables/run-*') if os.path.exists(f'{p}/{P}-tick-looks.tsv')); key = lambda r: tuple(r.get(k, '') for k in T[0]); X = {}
    for u in runs: S[u] = tsv(f'{R}/{P}-signed-tables/{u}/{P}-tick-looks.tsv')
    have = {key(r) for r in T}; all_ = {}
    for u in runs:
        for r in S[u]: all_.setdefault(key(r), u)
    n = Count(all_.get(key(r), 'none') for r in T); n['none'] and bad('looks that no signed table has:', n['none']); say(f'  the table has {len(T)} looks, from the signed runs {dict(sorted(n.items()))}')
    for u in runs:
        no = [r for r in S[u] if key(r) not in have]; c = Count((r['sample'], r['build'], r['runner']) for r in no); wrong = 0; m = 0
        for r in no:
            if r['sample'] not in X: X[r['sample']] = channels(f'{B}/later/tick/exports/{r["sample"]}/Channel.CSV')
            q = X[r['sample']][int(r['channel'])]
            if r['look'] != 'fields set by the steps':
                for _, shown, path in readings(r, q): m += 1; wrong += ticked(q, path) != (shown == 'ticked')
        say(f'  {u}: {len(S[u])} looks, {len(no)} of them not in the table: {dict(c)}; the two rules on these: {m} readings, {wrong} otherwise')
    H = {b: {r['sample']: r for r in tsv(f'{R}/{P}-hashes-tick-{b}.tsv')} for b in ('main', 'second', 'control')}
    for b, h in H.items():
        rows = collections.defaultdict(list)
        for u in runs:
            for r in tsv(f'{R}/{P}-signed-tables/{u}/{P}-hashes-tick-{b}.tsv'): rows[r['sample']].append(r)
        two = [s for s, r in h.items() if any(x['sha256'] == r['sha256'] and x['result'] == 'same' for x in rows[s])]; miss = sorted(set(h) - set(two)); miss and bad(b, 'not signed as the same on two runners:', *miss)
        fail = Count(x['result'] for v in rows.values() for x in v); say(f'  {b}: {len(h)} samples, {len(two)} signed as the same on two runners; not the same as the main build: {sum(H["main"][s]["sha256"] != r["sha256"] for s, r in h.items())}; results in the signed tables: {dict(fail)}')
    old = {**{r['sample']: r['sha256'] for t in ('open-main', 'held-back-main', 'held-back-2-main') for r in tsv(f'{R}/{P}-hashes-{t}.tsv')}}
    for a, b in (('random-13', 'a'), ('wanted-08-alias', 'b'), ('fresh-random-14', 'c'), ('fresh-random-20', 'd')):
        if old[a] != H['main'][f'tick-01-{b}']['sha256']: bad(f'tick-01-{b}', 'is not the same file as', a)
    say('  tick-01-a to -d against the older files: compared, 4')

def focus(p):
    """the place of the text that is marked in a picture, and so the field with the focus"""
    w, h, Y = A.png(p); xs, ys = [], []
    for y in range(h):
        for c in LIT:
            i = Y[y].find(c)
            while i >= 0:
                if i % 3 == 0: xs.append(i // 3); ys.append(y)
                i = Y[y].find(c, i + 1)
    return min(ys) if ys else None
LINE = {38: 'Channel Name', 78: 'Receive Frequency', 102: 'Transmit Frequency', 126: 'Correct Frequency[Hz]', 518: 'Decode Tone', 542: 'Encode Tone', 422: 'Analog APRS Report Freq', None: 'no text marked'}      # the height in the window; part boxes checks them against the table of looks
def tick(p): b = A.drawings(p).get((436, 77, 11, 10)); return None if b is None else b[0] != 'empty'

def boxes():
    say('== boxes =='); n = Count(); D = f'{B}/later/tick/pictures'
    for r in table():
        if (r['build'], r['runner']) != ('main', 'forward'): continue
        for i, (k, f) in enumerate(SHOWS):
            p = f'{D}/{r["sample"]}-look-{int(r["number"]):03}-{i}.png'
            if not os.path.exists(p): continue
            n['pictures'] += 1; t, l = tick(p), LINE.get(focus(p), 'elsewhere')
            if t != (r[k] == 'ticked'): bad(os.path.basename(p), 'the tick is not as in the table')
            if l != r[f] and not (l == 'no text marked' and r[f] == 'Auto Scan'): bad(os.path.basename(p), 'the focus is not as in the table')
    say(f'  {n["pictures"]} pictures of looks of tick-01-c and tick-07: tick and focus compared with the table')

def older():
    say('== older =='); n = Count(); G = collections.defaultdict(list); off = Count(); both = Count()
    for d in ('open/main', 'open/first-set/main', 'held-back-2/main', 'open/second', 'open/control', 'open/first-set/second', 'open/first-set/control', 'held-back-2/second', 'held-back-2/control'):
        for f in sorted(glob.glob(f'{B}/{d}/records/*.json')):
            s = os.path.basename(f)[:-5]; e = f'{B}/{d}/exports/{s}/Channel.CSV'
            if not os.path.exists(e): continue
            C = channels(e); m = sum(c['on'] and c['rev'] for c in C.values()); both[d] += m; again = json.load(open(f, encoding='utf-8')).get('read_again', []); i = -1
            for x in again:
                i += x['row'] != 'table'; p = f'{B}/{d}/pictures/{s}-{i}.png'
                if x['window'] != 'channel' or x['row'] not in C or not os.path.exists(p): continue
                c = C[x['row']]; t = tick(p)
                if not c['on']: off[t] += 1; t and bad(d, s, 'picture', i, 'a tick without On in the export'); continue
                l = LINE.get(focus(p), 'elsewhere'); n[d] += 1; tone = opens_on_tone(c); path = ['a tone', 'another'] if tone else list(ORDER[:ORDER.index(l) + 1]) if l in ORDER else None
                if path is None: bad(d, s, 'picture', i, 'a focus that the way of Tab does not explain:', l)
                elif ticked(c, path) != t: bad(d, s, 'picture', i, 'the two rules say otherwise')
                if tone and l in ORDER: bad(d, s, 'picture', i, 'the focus is not where a window with a tone has it')
                if c['rev']: bad(d, s, 'picture', i, 'Reverse is On')
                kind = 'the same frequency twice' if c['rx'] == c['tx'] else 'the window opens on a tone' if tone else 'the focus is still in Channel Name' if l == ORDER[0] else 'the focus is in ' + l
                G['main build' if d.endswith('/main') else 'second and control build', kind, t].append(f'{s}, picture {i}')
                if c['rx'] != c['tx']: n['the same' if 'Talk Around(Simplex)' in x['same'] else 'other'] += 1; t or x['same'].count('Talk Around(Simplex)') or bad(d, s, 'picture', i, 'the record does not have the tick as before OK')
    say('  the pictures of channels whose export has the state for which the two rules say something:'); say(f'  opened again: {({k: v for k, v in n.items() if "/" in k})}; in the other state: {off[False]} as the export, {off[True]} otherwise')
    for (b, k, t), v in sorted(G.items()): say(f'  {b}: {len(v):3} {"as the export" if t else "OTHERWISE THAN THE EXPORT"}: {k}' + ('' if t else ': ' + '; '.join(v)))
    say(f'  with two different frequencies: the record has the box as before OK in {n["the same"]} of {n["the same"] + n["other"]}, also where the picture differs')
    say(f'  lines with On in both Talk Around(Simplex) and Reverse, opened again or not: {({k: v for k, v in both.items() if v})}')

def both():
    say('== both =='); n = Count(); f = 'Channel: Talk Around(Simplex)'; C, X = A.checker() if TABLE else (None, {})
    for k in ('main', 'second', 'control'):
        for e in sorted(glob.glob(f'{B}/held-back-2/{k}/exports/fresh-*/Channel.CSV')):
            s = e.split('/')[-2]; m = [l for l, c in channels(e).items() if c['on'] and c['rev']]; n[k, 'lines'] += len(m); n[k, 'samples'] += bool(m); os.makedirs(W, exist_ok=True); D = {l['line']: l for l in A.decoded(k, s)['lists']['Channel']['lines']}; seen = {x['row'] for x in A.rec(k, s)['read_again'] if x['window'] == 'channel'}
            for l in m:
                n[k, 'the decoder gives a tick for the window'] += D[l]['fields'][f] is True; n[k, 'the window was opened again'] += l in seen
                if k == 'main' and X: w = X[s]['lines']['Channel'].get(str(l), {}); n[k, 'the table of expected values has a tick, by the rule from the export'] += f not in w and C.SHARED['rows'][X[s]['derived_Channel']][str(l)].get(f) is True
    say('  lines of Channel in the held-back samples of the second set with On in both Talk Around(Simplex) and Reverse, for which the new samples have a window without a tick:')
    for k in ('main', 'second', 'control'): say(f'    {k}:', ', '.join(f'{b}: {v}' for (a, b), v in n.items() if a == k))

def decoded(s):
    p = f'{W}/{s}.json'
    if not os.path.exists(p):
        os.makedirs(W, exist_ok=True); r = subprocess.run([sys.executable, '-I', f'{R}/{P}-decode.py', f'{R}/{P}-layout.json', f'{B}/later/tick/samples/{s}.rdt', p], capture_output=True, text=True)
        if r.returncode: raise SystemExit(f'{s}: the decoder ended with {r.returncode}')
    return json.load(open(p, encoding='utf-8'))
def exports():
    say('== exports =='); names = sorted(os.path.basename(p)[:-4] for p in glob.glob(f'{B}/later/tick/samples/*.rdt')); H = {r['sample']: r['sha256'] for r in tsv(f'{R}/{P}-hashes-tick-main.tsv')}; n, un = Count(), Count(); D = {}
    for s in names:
        if H.get(s) != A.sha(open(f'{B}/later/tick/samples/{s}.rdt', 'rb').read()): bad(s, 'another SHA-256 than in the table')
        if not os.path.isdir(f'{B}/later/tick/exports/{s}'): n['samples without an export'] += 1; continue
        d = decoded(s); D[s] = d; T = {**d['lists'], **d['tables']}; n['samples'] += 1
        if d['notes'] or [x['at'] for x in d['unexplained']] != [['n122', 2]]: bad(s, 'the decoder has notes, or unexplained bytes besides the one that every file has')
        for f in sorted(glob.glob(f'{B}/later/tick/exports/{s}/*.CSV')):
            name = os.path.basename(f)[:-4]; head, *rows = A.cells(f); n['lists'] += 1
            if name in ('AESEncryptionCode', 'ARC4EncryptionCode'): n['lists that the CPS exports empty'] += 1; rows and bad(s, name, 'has lines'); continue
            want = [i + 1 for i in range(len(rows))] if name in ('GPSRoaming', 'APRS') else [int(r[0]) for r in rows]
            if [l['line'] for l in T[name]['lines']] != want: bad(s, name, 'lines'); continue
            n['lines of Channel'] += len(rows) * (name == 'Channel')
            for l, r in zip(T[name]['lines'], rows):
                if len(r) != len(l['export']): bad(s, name, l['line'], 'number of cells')
                for c, (a, b) in enumerate(zip(r, l['export'])):
                    if isinstance(b, dict): un[f'{name}, column {c}'] += 1
                    elif a != b: bad(s, name, 'line', l['line'], 'column', c)
                    else: n['cells'] += 1; n['cells of Channel'] += name == 'Channel'
    say(f'  {dict(n)}; unknown cells: {dict(sorted(un.items()))}')
    say('  the codeplug after OK against the one before:')
    for s in names:
        if '-ok' not in s: continue
        base = s[:s.index('-ok')]; E = lambda x: {os.path.basename(f): open(f, 'rb').read() for f in glob.glob(f'{B}/later/tick/exports/{x}/*.CSV')}; a, b = E(base), E(s); other = [k for k in a if a[k] != b.get(k)]; (set(a) != set(b)) and bad(s, 'other lists')
        x, y = (A.cells(f'{B}/later/tick/exports/{k}/Channel.CSV') for k in (base, s)); cells = [(u[0], x[0][i].strip()) for u, v in zip(x, y) for i, (e, g) in enumerate(zip(u, v)) if e != g]; again = json.load(open(f'{B}/later/tick/records/{base}.json', encoding='utf-8'))['saved_again']['sha256']; row = {'a': 1, 'b': 3, 'c': 1, 'd': 1}.get(base[-1], 2)
        fields = []
        def walk(u, v, path):
            if type(u) != type(v): fields.append(path); return
            if isinstance(u, dict): [walk(u.get(k), v.get(k), path + (k,)) for k in {**u, **v}]
            elif isinstance(u, list) and len(u) == len(v): [walk(i, j, path + (str(k),)) for k, (i, j) in enumerate(zip(u, v))]
            elif u != v: fields.append(path)
        walk({k: v for k, v in D[base].items() if k != 'file'}, {k: v for k, v in D[s].items() if k != 'file'}, ()); bits = sum(c1 != c2 for c1, c2 in zip(*(open(f'{B}/later/tick/samples/{k}.rdt', 'rb').read() for k in (base, s)))) if H[s] != H[base] else 0
        kind = 'the same file' if H[s] == H[base] else 'the file that the CPS writes when it opens and saves the older one' if H[s] == again else f'{bits} bytes differ'
        if cells and (cells != [(str(row), 'Talk Around(Simplex)')] or other != ['Channel.CSV']): bad(s, 'other cells changed')
        if bool(cells) != (not s.endswith('at-once') or base == 'tick-07'): bad(s, 'not as -tick.md says')
        say(f'    {s}: {len(cells)} cells, {kind}; places in the decoder\'s output that differ: {len(fields)}')

def reader():
    say('== reader =='); C = open(f'{B}/later/reader/compare.txt', encoding='utf-8').read(); part = C.split('\nEvery field of the decoder, and where it goes\n')[1].split('\nDifferences\n')[0].splitlines()
    vals = re.findall(r'^  (\w+)\.(\w+): (\d+), different: (\d+)$', C, re.M); model = [x for x in vals if x[0] != 'notes']; note = [x for x in vals if x[0] == 'notes']
    say(f'  compare.txt: {len(model)} fields of the editing model, {sum(int(x[2]) for x in model)} values, {sum(int(x[3]) for x in vals)} different; {len(note)} notes')
    goes = [l.rsplit(': ', 1)[1] for l in part]; k = Count('taken over, all or in part' if g.startswith('taken over') else 'as the window APRS' if g.startswith('as the fields') else 'only the note cps_settings' if g == 'cps_settings' else 'only another note' for g in goes)
    say(f'  places of the decoder\'s output that it names: {len(part)}: {dict(k)}')
    for title in re.findall(r'^Damaged files, seed (\d+)$', C, re.M):
        block = C.split(f'Damaged files, seed {title}\n')[1].split('\nRefused though')[0]; rows = re.findall(r'^  (.+?); the reader (opens|refuses: \w+); the decoder: (.+): (\d+)$', block, re.M); s = Count()
        for a, b, c, m in rows: s[('opens' if b == 'opens' else 'refuses') + ' / decoder ' + ('not asked' if c == 'not asked' else 'refuses' if c == 'refuses' else 'has notes' if c.startswith('has notes') else 'reads')] += int(m)
        say(f'  damaged files, seed {title}: {sum(s.values())}: {dict(sorted(s.items()))}')
    seen = {}; total = 0; most = Count(); known = Count()
    for d in ('main', 'control', 'second', 'first-set/main', 'first-set/control', 'first-set/second', 'opened-by-control', 'opened-by-second'):
        fs = glob.glob(f'{B}/open/{d}/samples/*.rdt'); total += len(fs); known[d] = len(fs)
        for f in fs: seen.setdefault(A.sha(open(f, 'rb').read()), f)
    say(f'  .rdt files in open/: {total}, {len(seen)} of them different: {dict(known)}'); sums = [int(m.replace(',', '')) for m in re.findall(r'all: (\d+), (\d+) of', C)[0]]
    if sums != [total, len(seen)]: bad('compare.txt has other numbers of files')
    held = {A.sha(open(f, 'rb').read()) for f in glob.glob(f'{B}/held-back-2/main/samples/fresh-*.rdt')}; tk = {A.sha(open(f, 'rb').read()) for f in glob.glob(f'{B}/later/tick/samples/*.rdt')}; say(f'  held-back samples of the second set among them: {len(held & set(seen))} of {len(held)}; samples about the tick: {len(tk & set(seen))} of {len(tk)}')
    n = Count()
    for f in seen.values():
        e = os.path.dirname(f).replace('/samples', '/exports') + '/' + os.path.basename(f)[:-4]
        if not os.path.exists(e + '/Channel.CSV'): n['no export'] += 1; continue
        rows = [int(r[0]) for r in A.cells(e + '/Channel.CSV')[1:]]; k = sum(i <= 4000 for i in rows); n['channels'] += k; n['kept'] += min(k, 1024); n['files with more than 1024'] += k > 1024
    say(f'  channels in the exports of the different files: {n["channels"]} without the two VFO lines, {n["kept"]} of them within the first 1024 of a file, {n["files with more than 1024"]} files with more, {n["no export"]} files without an export; compare.txt compares {next(int(x[2]) for x in model if x[:2] == ("channels", "number"))} (with the stations of FM and AM Air)')
    t = open(f'{B}/later/reader/tests.txt', encoding='utf-8').read(); p = open(f'{B}/later/reader/reader.patch', encoding='utf-8').read(); files = re.findall(r'^diff --git a/(\S+)', p, re.M); say(f'  reader.patch: {len(files)} files; tests.txt: {len(re.findall("^✔", t, re.M))} passed, {len(re.findall("^✖", t, re.M))} failed, {len(re.findall("^﹣", t, re.M))} skipped; a SHA-256 of the reader in compare.txt or tests.txt: {bool(re.search("[0-9a-f]{64}", C + t))}')
    names = [x for f in ('site/tests/rdt.test.mjs',) if f in files for x in re.findall(r"^\+\s*test\([\"'`](.+?)[\"'`],", p.split(f'diff --git a/{f}')[1].split('\ndiff --git')[0], re.M)]; say(f'  tests in the new test file: {len(names)}, of them passed in tests.txt: {sum(("✔ " + x.replace(chr(92), "")) in t for x in names)}')
    N = open(f'{B}/later/reader/notes.md', encoding='utf-8').read(); say(f'  reviews that notes.md speaks of: {len(set(re.findall("Changes after the (first|second|third|fourth) review", N)))}; reports in reviews/: {sorted(os.listdir(f"{B}/later/reviews"))}')
    say(f'  files of the reader\'s comparison itself in the bundle: {[f for f in ("compare.py", "damage.py", "mutate.py") if glob.glob(f"{B}/later/**/{f}", recursive=True)]}')

def history():
    say('== history =='); G = lambda *a: A.git(*a).decode(); OK = subprocess.run(['git', '-C', R, 'merge-base', '--is-ancestor', OLD, 'HEAD']).returncode == 0; say(f'  {OLD[:7]} is in the history of {G("rev-parse", "--short", "HEAD").strip()}: {OK}'); OK or bad('the history was changed')
    st = [l.split('\t') for l in G('diff', '--name-status', OLD, 'HEAD').splitlines()]; say(f'  files added {sum(a == "A" for a, *_ in st)}, changed {sum(a == "M" for a, *_ in st)}, others {[x for x in st if x[0] not in "AM"]}'); changed = {x[-1].replace(P + '-', '', 1) for x in st if x[0] != 'A'}
    say('  changed:', ', '.join(sorted(changed)))
    hard = ['plan.md', 'sources.md', 'layout.json', 'layout.md', 'decode.py', 'output.md', 'analyse.py', 'check.py', 'check-rules.md', 'expect.py', 'expect-letters.json', 'check-test.py', 'expected.sha256', 'check-result-main.txt', 'check-result-second.txt', 'check-result-control.txt', 'held-back.py', 'survey.md', 'survey-notes.md', 'bundle-notes.md']; files = {l.replace(P + '-', '', 1) for l in G('ls-tree', '-r', '--name-only', OLD).splitlines()}
    for f in hard:
        if f not in files: bad('no such file at', OLD[:7], f)
        elif f in changed: bad('changed:', f)
    old = [f for f in files if f.startswith(('signed-tables/', 'hashes-'))]; [bad('changed:', f) for f in old if f in changed]; say(f'  of {len(hard)} frozen, locked or published files and {len(old)} tables of hashes, changed: {len([f for f in hard + old if f in changed])}')
    for f in ('deviations.md', 'later.md', 'known-material.md', 'attestations.txt'):
        d = G('diff', '-U0', OLD, 'HEAD', '--', f'{P}-{f}').splitlines(); say(f'  {f}: {sum(l.startswith("+") and not l.startswith("+++") for l in d)} lines added, {sum(l.startswith("-") and not l.startswith("---") for l in d)} taken out')
    for f in ('md', 'py', 'txt'):
        if subprocess.run(['git', '-C', R, 'show', f'HEAD:{P}-audit.{f}'], capture_output=True).stdout != open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'{P}-audit.{f}'), 'rb').read(): bad('the published audit is not the one that was written:', f)
    mine = [c for c in G('rev-list', '--no-merges', f'{OLD}..HEAD', '--author=planner').split()]; touched = sorted({f.replace(P + '-', '', 1) for c in mine for f in G('show', '--format=', '--name-only', c).split()}); say(f'  commits of the planner: {len(mine)}; files: {", ".join(touched)}')

def main(argv):
    global B, R, W, OLD, TABLE
    TABLE = None
    if '--table' in argv: i = argv.index('--table'); TABLE = os.path.abspath(argv[i + 1]); del argv[i:i + 2]
    if len(argv) < 5: print(__doc__, file=sys.stderr); return 2
    B, R, W = map(os.path.abspath, argv[1:4]); OLD = argv[4]; A.B, A.R, A.W, A.TABLE, A.READ = B, R, W, TABLE, None; F = dict(looks=looks, signed=signed, boxes=boxes, older=older, both=both, exports=exports, reader=reader, history=history); parts = argv[5:] or list(F)
    for x in parts: F[x]()
    say(f'== {len(A.BAD)} differences in {", ".join(parts)} =='); return 1 if A.BAD else 0

if __name__ == '__main__': sys.exit(main(sys.argv))
