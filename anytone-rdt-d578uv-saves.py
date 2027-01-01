# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""A pilot, whose files don't count and aren't kept: does a codeplug stay the same file if it is opened, windows are only looked at, and it is saved several times?
Four codeplugs: two with empty lines between the channels of AM Air, two with DTMF codes that were imported. Each is saved, and then opened anew for every line of `sessions`. After each save there is the SHA-256 of the whole file, and nothing else of it is looked at.
The scripts of the other samples are only used here, not changed. All names and numbers are made up.
saves.py make <program> <machine.json> <folder> <forward|backward>"""
import importlib, os, random, shutil, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); A = importlib.import_module('anytone-rdt-d578uv-asked5'); S = A.S
WORDS = ('ALDERMOOR', 'BRACKEN', 'CLOVER', 'DOGWOOD', 'FOXGLOVE', 'GORSE', 'HEATHER', 'JUNIPER', 'MARIGOLD', 'NETTLE')
OTHERS = [('optional', 1, 'Work Mode'), ('optional', 1, 'AM/FM'), ('optional', 1, 'Power-on'), ('optional', 1, 'GPS/Ranging'), ('alarm', 1, ''), ('aprs', 1, ''), ('alias', 1, ''), ('2tone', 1, ''), ('5tone', 1, ''), ('hotkey', 1, ''), ('gpsroam', 1, ''), ('channel', 1, ''), ('channel', 4001, '')]
def am(r, at): return A.bring(AMAir=[[str(n), f'{f / 40:.4f}', '1', w] for n, f, w in zip(at, r.sample(range(4728, 5478), len(at)), r.sample(WORDS, len(at)))])
def codes(r, at): return A.bring(DTMFEncode=[[str(n), ''.join(r.choice('0123456789') for _ in range(r.randint(3, 9))) + 'ABCD'[n % 4] + str(n)] for n in at])
def samples():
    """am-a: six channels, lines 1 and 3 deleted after the file was opened again; am-b: three imported lines with gaps, line 1 empty from the start. dtmf-a: all sixteen codes; dtmf-b: three of them, not M1"""
    r = lambda k: random.Random(f'D578UV saves, {k}'); return [S.sample('saves', k, 'new', *steps) for k, steps in (('am-a', [am(r(1), range(1, 7)), A.AGAIN, A.keys('AM Air', 1, 'delete'), A.keys('AM Air', 3, 'delete')]), ('am-b', [am(r(2), (2, 5, 9))]), ('dtmf-a', [codes(r(3), range(1, 17))]), ('dtmf-b', [codes(r(4), (2, 5, 9))]))]
def own(id):
    """the windows of the list that this codeplug is about, and behind them the one of the other kind"""
    return {'saves-am-a': [('am', n, '') for n in range(1, 7)], 'saves-am-b': [('am', n, '') for n in (1, 2, 5, 9)]}.get(id, [('dtmf', 1, '')])
def sessions(id):
    """name: (the file that is opened after a new start, what is done then). `save` gives the file <name>-<number of the save>. A window is opened, photographed and closed without OK, but for `ok`"""
    w = own(id); each = lambda ws: [x for q in ws for x in (q, 'save')]; last = f'windows-{len(w) + 2}'
    out = {'alone': ('made', ['save'] * 3), 'windows': ('made', ['save', *each(w), *each(w[:1])]), 'export': ('made', ['save', 'export', 'save', *w, 'save']), 'others': ('made', ['save', *each(OTHERS), *each(w[:1])]), 'second': ('alone-1', ['save', *w, 'save', 'save', 'export']), 'after': (last, ['save', *w, 'save', 'export'])}
    if 'dtmf' in id: out.update({'ok': ('made', [('dtmf', 1, 'OK'), 'save']), 'ok-again': ('ok-1', ['save', ('dtmf', 1, ''), 'save', 'export'])})
    return out
def texts(folder): return {f: open(f'{folder}\\{f}', encoding='latin-1').read().splitlines() for f in sorted(os.listdir(folder))}
def changed(a, b):
    """what two exports have otherwise: list, number of lines, and the first of them"""
    return [[f, len(d), d[:20]] for f in sorted(set(a) | set(b)) for d in [[[x, y] for x, y in zip(a.get(f, []), b.get(f, [])) if x != y] + ([['lines', len(a.get(f, [])), len(b.get(f, []))]] if len(a.get(f, [])) != len(b.get(f, [])) else [])] if d]
def look(m, id, digest, read=texts):
    """goes through the sessions of a finished codeplug; gives a line for each save, and what the exports have otherwise"""
    files = {'made': f'{m.out}\\samples\\{id}.rdt'}; sums = {'made': digest(files['made'])['sha256']}; rows, exports = [], []; first = read(f'{m.out}\\exports\\{id}')
    for name, (start, steps) in sessions(id).items():
        m.fresh(); m.c.load(files[start]); n = k = 0; what = ['opened ' + start]; before = start
        for x in steps:
            if x == 'save':
                n += 1; tag = f'{name}-{n}'; files[tag] = f'{m.tmp}\\{id}-{tag}.rdt'; m.c.save(files[tag]); sums[tag] = digest(files[tag])['sha256']
                rows.append(dict(save=tag, after=what, sha256=sums[tag], as_made=sums[tag] == sums['made'], as_before=sums[tag] == sums[before], the_same_as=next(t for t in sums if sums[t] == sums[tag]))); before, what = tag, []
            elif x == 'export': e = f'{m.tmp}\\{id}-{name}-{n}'; shutil.rmtree(e, ignore_errors=True); m.c.exports(e); exports.append(dict(after=f'{name}-{n}', differs=changed(first, read(e)))); what.append('export')
            else:
                window, row, tab = x; w = m.c.open(window, row); k += 1
                if tab == 'OK': said = m.c.ok(w); what.append(f'{window} {row} OK {said}'); continue
                if tab: m.c.tab(w, tab)
                m.save_as(m.c.picture(w), f'{name}-{k:02}-{window}-{row}'); what.append(f'{window} {row} {tab}'.strip())
                if not m.c.shut(): raise RuntimeError(f'{window} did not close')
    return dict(saves=rows, exports=exports)
def make(argv):
    program, machine, out, order = argv; R = importlib.import_module('anytone-rdt-d578uv-asked4-make'); R.A, R.NAME = A, 'saves'; A.samples = lambda only=None: samples(); M = importlib.import_module('anytone-rdt-d578uv-make'); main = M.main
    def with_looks():                                         # the maker of asked4 is in place now
        class Maker(M.Maker):
            def sample(s, x, base_steps):
                r = super().sample(x, base_steps); t = time.time(); r['saves'] = look(s, x['id'], M.digest); r['seconds'].append(round(time.time() - t)); print(x['id'], len(r['saves']['saves']), 'saves,', len({q['sha256'] for q in r['saves']['saves']}), 'different files', flush=True); return r
        M.Maker = Maker; main()
    M.main = with_looks; R.make(['saves.py', program, machine, out, ','.join(x['id'] for x in samples()), '0/1', order])
if __name__ == '__main__': {'make': make}[sys.argv[1]](sys.argv[2:])
