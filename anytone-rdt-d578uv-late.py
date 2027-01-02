# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The open samples `late-*`: older samples made again from their own steps, by the same build, under a name of their own, because a picture of them is missing or was in doubt. Each has to be the same file as the older one. late-<name> is made from <name>.
`late-edited-02`: an older picture of line 3 of its Digital Contact List was taken after the script had pressed keys, and shows something else than the export. That window is opened first of all, as soon as the sample is saved again and exported.
The first 42 others: a line in front of the last one is missing in their list AM Air, and nobody has looked at the names behind the gap in the window. After the windows that the older sample opened, every line of AM Air that the export has is opened, and line 1 if the export hasn't got it; each gets a picture at once, before any key.
MORE are older samples in which other windows were never opened: after the same windows they get pictures of those of told(), which tell what no export has, and the texts of two boxes of APRS are copied after the picture.
The files `tick-*-ok*` have no steps of their own: they were made from a sample of anytone-rdt-d578uv-tick.py by opening one channel after a new start and closing it with OK, after the Tab key or at once. Here these are steps like any other.
The scripts of the other samples are only used here, not changed. What make.py made is made by it again, and what asked4-make.py made by that one: see MAKER.
late.py jobs <request file>: the list of jobs for the workflow. late.py make <program> <machine.json> <folder> <names, with commas> <part>/<parts> <forward|backward>: makes samples. late.py compare <found> <tables>: puts the tables of the two runners side by side and tells of each file whether it is the same as the older one."""
import importlib, json, os, sys, time, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); OLD = 'edited-02'; ID = 'late-' + OLD; WINDOW = ('digital', 3); HERE = os.path.dirname(os.path.abspath(__file__))
ALL = ('main', 'second', 'control')
def names(text, builds=('main',)): return {n: builds for n in text.split()}
LATE = {**names('edited-02', ALL), **names('edit-am-delete-1 edit-am-delete-2 edit-am-copy edit-am-cut-paste edit-am-delete-1-2 edit-am-delete-2-reopened wanted-03-am-a wanted-03-am-b wanted-08-d wanted2-04-b edited-09 edited-11 fresh-edited-05 fresh-edited-11'), **names('edited-08 edited-12 fresh-edited-08 fresh-edited-10', ALL),
    **names('asked4-a7-e asked4-a7-f asked4-a7-g asked5-1-a1 asked5-1-a2 asked5-1-a3 asked5-1-b1 asked5-1-b2 asked5-1-c1 asked5-1-c2-1 asked5-1-d1 asked5-1-d2-1 asked5-1-e1-1 asked5-1-e2 asked5-11-3a asked5-11-3b')}      # the older samples, and the builds that made them
TICKS = {'tick-01-a': 1, 'tick-01-b': 3, 'tick-01-c': 1, 'tick-01-d': 1, 'tick-07': 2}; WAYS = ('ok', 'ok-after-1', 'ok-at-once'); TWICE = {'asked5-1-b1-aes': 'asked5-1-b1'}      # the channel that was closed with OK; an older sample that is made a second time
PROGRAM = [f'program-band-{n}' for n in ('01', '04', '08', '14')] + ['program-' + n for n in 'default-channel extended-all mode-unique option-am-off option-aprs-off option-aprsrx-off option-bluetooth-off option-gps-off option-handset-off option-record-off options-none talker_alias-All_Checked talker_alias-All_UNChecked zone_hide-All_Checked zone_hide-All_UNChecked'.split()]
MORE = {**names(' '.join(f'{t}-{w}' for t in TICKS for w in WAYS), ALL), **names(' '.join(n + '-filled' for n in PROGRAM), ALL), **names('edit-channel-copy-3-insert-1 edited-01 rehearsal3-random-02 rehearsal3-edited-02 asked5-1-b1-aes')}
VFO = [('channel', '', 4001, 0), ('channel', '', 4002, 0)]; JUST = {'edit-channel-down-1': [('alarm', '', 1, 0)], 'third-edited-03': VFO, 'third-edited-05': VFO, 'wanted-08-e': VFO}; MORE.update(names(' '.join(JUST))); LATE.update(MORE)      # JUST: these need a picture of one or two windows and nothing else
COPY = ('APRS Map Icon', 'APRS Symbol Table')      # the two boxes that can't show every sign
def old_name(n): n = n.removeprefix('late-'); return TWICE.get(n, n)
def tick_of(n): return next(((t, n[len(t) + 1:]) for t in TICKS if n.startswith(t + '-ok')), None)
SET = {'edited': 'held', 'fresh': 'held2', 'third': 'held3', 'asked4': 'asked4', 'asked5': 'asked5', 'rehearsal3': 'rehearsal3', 'tick': 'tick'}      # which samples a name belongs to; the rest is in the first plan's
TABLES = ('open', 'held-back', 'held-back-2', 'held-back-3', 'asked4', 'asked5', 'rehearsal3', 'tick')
def maker(name): return 'asked' if name.removeprefix('late-').startswith('asked') else 'make'
def samples(only=None):
    want = [n for n in LATE if only is None or 'late-' + n in only]; ids = {n: (tick_of(n) or (old_name(n),))[0] for n in want}; old = {}
    for what in {SET.get(i.split('-')[0], 'open') for i in ids.values()}: old.update({x['id']: x for x in (importlib.import_module('anytone-rdt-d578uv-' + what).samples() if what.startswith('asked') else S.samples(what)) if x['id'] in ids.values()})
    return [dict(S.sample('late', n, old[i]['base'], *old[i]['steps'], *(closed(*tick_of(n)) if tick_of(n) else ()))) for n, i in ids.items()]
def closed(tick, way):
    """saved, opened after a new start and File, New, and one channel closed with OK: after two Tabs, or without any key. One Tab and three gave the same file"""
    row = TICKS[tick]; return [['reopen'], ['restart'], ['new'], ['last'], ['press', 'channel', '', row] if way == 'ok-at-once' else ['window', 'channel', '', row, []]]
def jobs(text):
    """every line: a build, names without `late-` and with commas, or `rest` for all of that build that no table on the branch has, how many jobs for each maker, and forward or backward if only one runner is asked for"""
    Q = importlib.import_module('anytone-rdt-d578uv-compare'); out = []
    for line in text.splitlines():
        if not line.strip() or line.startswith('#'): continue
        build, what, n, *one = line.split(); f = f'{HERE}/anytone-rdt-d578uv-hashes-late-{build}.tsv'; made = {r['sample'][5:] for r in Q.rows(f)} if os.path.exists(f) else set(); ids = [k for k, b in LATE.items() if build in b and k not in made] if what == 'rest' else what.split(',')
        if build not in ALL or one and one not in (['forward'], ['backward']) or not ids or not all(build in LATE.get(k, ()) for k in ids): raise ValueError(line)
        for m in ('make', 'asked'):
            own = [k for k in ids if maker(k) == m]; parts = min(int(n), len(own))
            for i in range(parts):
                for order in one or ('forward', 'backward'): out.append(dict(name=f'late-{build}-{"again" if one else "all"}-{m}-{len(out):02}-{i + 1}of{parts}-{order}', build=build, ids=','.join('late-' + k for k in own), part=f'{i}/{parts}', order=order))
    if not 0 < len(out) <= 250: raise ValueError(f'{len(out)} jobs')
    return out
def look(m):
    """the window is opened, a picture, closed with Cancel. No key is pressed in it"""
    window, row = WINDOW; w = m.c.open(window, row); m.first(m.now, w, window, '', row, None, 'opened')
    if not m.c.shut(): raise RuntimeError('the window did not close')
def told(name, folder, read):
    """the windows that a sample of MORE gets pictures of: (window, tab, line, last line of its table). Optional Setting comes first, since GPS Roaming goes by it"""
    if name in JUST: return JUST[name]
    rows = lambda k: read(f'{folder}\\{k}.CSV'); head, *channels = rows('Channel'); head = [h.strip() for h in head]; named = lambda h: sorted({int(r[head.index(h)]) for r in channels if r[head.index(h)].isdigit() and int(r[head.index(h)])}) if h in head else []; t = tick_of(name)
    contacts, *people = rows('ContactTalkGroups'); calls = [int(r[0]) for r in people if 'All Call' in r or '16777215' in r]
    return [('optional', 'GPS/Ranging', 1, 0), ('aprs', '', 1, 0), ('dtmf', '', 1, 0), ('2tone', '2tone-decode', 1, 16), *(('aes', '', n, 0) for n in named('Digital Encryption')), *(('arc4', '', n, 0) for n in named('ARC4')), *(('zone', '', int(r[0]), 0) for r in rows('Zone')[1:]), *(('contact', '', n, 0) for n in calls), *([('channel', '', TICKS[t[0]], 0)] if t else [])]
def maker_of(Maker):
    class Late(Maker):
        """with pictures of all lines of AM Air, after everything that the older sample opened"""
        def read_again(s, name):
            if name == ID: look(s)
            if name.startswith('late-'): s.more_open = ('', '', ())       # make.py opens every line of AM Air that the export has then, each with a picture at once
            return super().read_again(name)
        def open_more(s, id, folder):
            if id.startswith('late-') and not s.more_open: s.more_open = ('', '', ())       # a sample with `after` steps, as wanted2-04-b, doesn't come through read_again
            super().open_more(id, folder)
            if id.removeprefix('late-') in MORE: s.tell(id, folder)
            if s.more_open and not any(p['window'] == 'am' and p['row'] == 1 for p in s.pictures): w = s.c.open('am', 1); s.first(id, w, 'am', '', 1, None, 'opened'); s.c.shut()
        def tell(s, id, folder):
            """each window that has no picture yet is opened, gets a picture at once, and another for a tab and for each further page of a table. Two boxes of APRS are copied after the picture"""
            M = importlib.import_module('anytone-rdt-d578uv-make'); c = s.c
            for window, tab, row, last in told(id.removeprefix('late-'), folder, S.G.read):
                there = [p for p in s.pictures if (p['window'], p['tab'], p['row']) == (window, tab, row)]
                if window != 'aprs' and (any(p.get('lines', [0, 0])[1] >= last for p in there) if last else there): continue
                w = c.open(window, row); s.first(id, w, window, '', row, None, 'opened'); g = M.GRIDS.get(tab)
                if g: c.at(w, *g['tab']); time.sleep(0.3)
                elif tab: c.tab(w, tab)
                if tab: s.first(id, w, window, tab, row, None, 'tab')
                if g: s.pages(w, g, last, lambda lines: s.first(id, w, window, tab, row, None, 'next page', lines))
                for label in COPY if window == 'aprs' else (): text = c.text_in(w, c.field(w, 'aprs', label)); s.copied.append(dict(window=window, tab='', row=row, no=None, lines=None, field=label, **(dict(text=text) if text else dict(nothing=True))))
                if not c.shut(): raise RuntimeError(f'{window} did not close')
        def sample(s, x, base_steps):
            s.copied = []; r = super().sample(x, base_steps)
            if x['id'].removeprefix('late-') in MORE: r['copied'] = s.copied
            return r
    return Late
def make(argv):
    exe, machine, out, ids, part, order = argv[1:7]; own = samples(ids.split(','))
    if {x['id'] for x in own} != set(ids.split(',')) or len({maker(x['id']) for x in own}) != 1: raise ValueError(ids)
    M = importlib.import_module('anytone-rdt-d578uv-make'); old = sys.argv, M.Maker, S.samples; M.Maker = maker_of(M.Maker)
    try:
        if maker(own[0]['id']) == 'asked': R = importlib.import_module('anytone-rdt-d578uv-asked4-make'); R.A, R.NAME = types.SimpleNamespace(samples=lambda only=None: own, GROUPS={}, S=S, G=S.G, K=S.K), 'late'; R.make(argv)
        else: S.samples = lambda what: own; sys.argv = [argv[0], exe, machine, out, 'wanted3', 'ids=' + ids, part, order, 'all', 'none']; M.main()      # the record, the pictures and the exports go where those of wanted3 do
    finally:
        sys.argv, M.Maker, S.samples = old; t = out + '\\table\\'
        if os.path.exists(t + 'wanted3.tsv'): os.replace(t + 'wanted3.tsv', t + 'late.tsv')
def older(tables, rows, here):
    """{(build, sample): whether the file is the one that the same build made of the older sample}, for all samples of the tables"""
    out = {}
    for build in ALL:
        if not os.path.exists(new := f'{tables}/anytone-rdt-d578uv-hashes-late-{build}.tsv'): continue
        old = {r['sample']: r['sha256'] for t in TABLES if os.path.exists(f := f'{here}/anytone-rdt-d578uv-hashes-{t}-{build}.tsv') for r in rows(f)}
        out.update({(build, r['sample']): r['sha256'] == old.get(old_name(r['sample'])) for r in rows(new) if r['sample'].startswith('late-')})
    return out
def compare(argv):
    Q = importlib.import_module('anytone-rdt-d578uv-compare'); Q.FILE = {'late': 'late'}; sys.argv = argv; bad = 0
    try: Q.main()
    except SystemExit as e: bad = e.code
    done = older(argv[2], Q.rows, Q.HERE)
    for (build, name), same in done.items(): print(f'{name}, {build}: {"the same file as" if same else "ANOTHER FILE THAN"} {old_name(name)}')
    sys.exit(1 if bad or not all(done.values()) else 0)
if __name__ == '__main__':
    what, *rest = sys.argv[1:]
    if what == 'jobs': print('matrix=' + json.dumps(dict(include=jobs(open(rest[0], encoding='utf-8').read()))))
    else: {'make': make, 'compare': compare}[what]([sys.argv[0], *rest])
