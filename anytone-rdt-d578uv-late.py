# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The open samples `late-*`: older samples made again from their own steps, by the same build, under a name of their own, because a picture of them is missing or was in doubt. Each has to be the same file as the older one. late-<name> is made from <name>.
`late-edited-02`: an older picture of line 3 of its Digital Contact List was taken after the script had pressed keys, and shows something else than the export. That window is opened first of all, as soon as the sample is saved again and exported.
The others: a line in front of the last one is missing in their list AM Air, and nobody has looked at the names behind the gap in the window. After the windows that the older sample opened, every line of AM Air that the export has is opened, and line 1 if the export hasn't got it; each gets a picture at once, before any key.
The scripts of the other samples are only used here, not changed. What make.py made is made by it again, and what asked4-make.py made by that one: see MAKER.
late.py jobs <request file>: the list of jobs for the workflow. late.py make <program> <machine.json> <folder> <names, with commas> <part>/<parts> <forward|backward>: makes samples. late.py compare <found> <tables>: puts the tables of the two runners side by side and tells of each file whether it is the same as the older one."""
import importlib, json, os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); OLD = 'edited-02'; ID = 'late-' + OLD; WINDOW = ('digital', 3); HERE = os.path.dirname(os.path.abspath(__file__))
ALL = ('main', 'second', 'control')
def names(text, builds=('main',)): return {n: builds for n in text.split()}
LATE = {**names('edited-02', ALL), **names('edit-am-delete-1 edit-am-delete-2 edit-am-copy edit-am-cut-paste edit-am-delete-1-2 edit-am-delete-2-reopened wanted-03-am-a wanted-03-am-b wanted-08-d wanted2-04-b edited-09 edited-11 fresh-edited-05 fresh-edited-11'), **names('edited-08 edited-12 fresh-edited-08 fresh-edited-10', ALL),
    **names('asked4-a7-e asked4-a7-f asked4-a7-g asked5-1-a1 asked5-1-a2 asked5-1-a3 asked5-1-b1 asked5-1-b2 asked5-1-c1 asked5-1-c2-1 asked5-1-d1 asked5-1-d2-1 asked5-1-e1-1 asked5-1-e2 asked5-11-3a asked5-11-3b')}      # the older samples, and the builds that made them
SET = {'edited': 'held', 'fresh': 'held2', 'asked4': 'asked4', 'asked5': 'asked5'}      # which samples a name belongs to; the rest is in the first plan's
TABLES = ('open', 'held-back', 'held-back-2', 'asked4', 'asked5')
def maker(name): return 'asked' if name.removeprefix('late-').startswith('asked') else 'make'
def samples(only=None):
    want = {n for n in LATE if only is None or 'late-' + n in only}; old = {}
    for what in {SET.get(n.split('-')[0], 'open') for n in want}: old.update({x['id']: x for x in (importlib.import_module('anytone-rdt-d578uv-' + what).samples() if what.startswith('asked') else S.samples(what)) if x['id'] in want})
    return [dict(S.sample('late', n, old[n]['base'], *old[n]['steps'])) for n in LATE if n in want]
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
def maker_of(Maker):
    class Late(Maker):
        """with pictures of all lines of AM Air, after everything that the older sample opened"""
        def read_again(s, name):
            if name == ID: look(s)
            if name.startswith('late-'): s.more_open = ('', '', ())       # make.py opens every line of AM Air that the export has then, each with a picture at once
            return super().read_again(name)
        def open_more(s, id, folder):
            super().open_more(id, folder)
            if s.more_open and not any(p['window'] == 'am' and p['row'] == 1 for p in s.pictures): w = s.c.open('am', 1); s.first(id, w, 'am', '', 1, None, 'opened'); s.c.shut()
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
        old = {r['sample']: r['sha256'] for t in TABLES if os.path.exists(f := f'{here}/anytone-rdt-d578uv-hashes-{t}-{build}.tsv') for r in rows(f) if r['sample'] in LATE}
        out.update({(build, r['sample']): r['sha256'] == old.get(r['sample'][5:]) for r in rows(new) if r['sample'].startswith('late-')})
    return out
def compare(argv):
    Q = importlib.import_module('anytone-rdt-d578uv-compare'); Q.FILE = {'late': 'late'}; sys.argv = argv; bad = 0
    try: Q.main()
    except SystemExit as e: bad = e.code
    done = older(argv[2], Q.rows, Q.HERE)
    for (build, name), same in done.items(): print(f'{name}, {build}: {"the same file as" if same else "ANOTHER FILE THAN"} {name[5:]}')
    sys.exit(1 if bad or not all(done.values()) else 0)
if __name__ == '__main__':
    what, *rest = sys.argv[1:]
    if what == 'jobs': print('matrix=' + json.dumps(dict(include=jobs(open(rest[0], encoding='utf-8').read()))))
    else: {'make': make, 'compare': compare}[what]([sys.argv[0], *rest])
