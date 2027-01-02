# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Tests of the scripts of plan 4. They need no CPS and no sample: everything they read is a stand-in that they write themselves.
python3 -B anytone-rdt-d578uv-test-4.py [<part of a name> ...]"""
import builtins, contextlib, copy, csv, hashlib, importlib, io, json, os, pickle, re, shutil, subprocess, sys, tempfile, time, types, unittest, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); N = 'anytone-rdt-d578uv-'
class Nobody:
    """stands for the parts of Windows that the maker's scripts name as soon as they are loaded. Nothing here calls them"""
    def __getattr__(s, name): return Nobody()
    def __call__(s, *a, **k): return 0
if os.name != 'nt': win = types.ModuleType(N + 'win'); win.U = win.T = win.K = Nobody(); win.pid = lambda h: 0; sys.modules[N + 'win'] = win
O, W, G, F, P, Q = (importlib.import_module(N + m) for m in ('open-sets', 'files-4', 'gate-4', 'fourth', 'first-pictures', 'fourth-make'))
sha = lambda t: hashlib.sha256(str(t).encode()).hexdigest(); REAL = ('open-sets.py', 'files-4.py', 'gate-4.py')
# the exit code of a stand-in is 0, or 1 if the folder has a file named like the call
STUB = "import os, sys\nn = 'no-' + '-'.join([os.path.basename(sys.argv[0])[19:-3], *sys.argv[1:]]).replace('/', '_')\nprint(n); sys.exit(1 if any(n.startswith(f) for f in os.listdir('.') if f.startswith('no-')) else 0)\n"
PLAN = """# Plan 4
### Windows that show something else than the export
| Field | Export | Window | What holds | Where |
|---|---|---|---|---|
| `Name` | empty | `(empty)` | **rule** | a |
| Radius | `a \\| b` | c | opened, and **rule** for the unit | a |
| Other | a | b | before the lock | a |
| Mark | `1` | on | **rule**, only for samples from before the lock | a |

## Next
"""
class World:
    """a folder like the one in which the gate runs, with a git repository and the branch in it"""
    def __init__(s, d): s.d = d
    def put(s, f, t, mode='w'):
        p = f'{s.d}/{f}'; os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, mode, encoding=None if 'b' in mode else 'utf-8', newline=None if 'b' in mode else '\n') as g: g.write(t)
    def get(s, f):
        with open(f'{s.d}/{f}', encoding='utf-8') as g: return g.read()
    def table(s, f, head, *lines): s.put(N + f if '/' not in f else f, ''.join('\t'.join(map(str, x)) + '\n' for x in [head.split(), *lines]))
    def change(s, f, a, b): t = s.get(f); assert a in t, (f, a); s.put(f, t.replace(a, b, 1))
    def drop(s, f): (shutil.rmtree if os.path.isdir(f'{s.d}/{f}') else os.remove)(f'{s.d}/{f}')
    def git(s, *a): return subprocess.run(['git', '-c', 'user.name=x', '-c', 'user.email=x@example.invalid', '-c', 'commit.gpgsign=false', *a], cwd=s.d, check=True, capture_output=True)
    def commit(s): s.git('add', '-A'); s.git('commit', '-qm', 'x', '--allow-empty'); s.git('update-ref', 'refs/remotes/' + G.BRANCH, 'HEAD')
    def hashes(s, set_, build, names, steps=False, sha_=lambda n: sha(n)): s.table(f'hashes-{set_}-{build}.tsv', 'sample sha256 result' + ' steps' * steps, *([n, sha_(n), 'same', *([sha('steps ' + n)] if steps else [])] for n in names))
    def checked(s):
        """the output of the check for every open set, as it would be"""
        by = {}
        for r in O.rows(f'{s.d}/{O.LIST}', O.HEAD): by.setdefault(r['build'], []).extend((x['sample'], r['build'], x['sha256']) for x in O.rows(f'{s.d}/{N}{r["table"]}.tsv') if not x['sample'].startswith('second-opened-'))
        for b, rs in by.items(): s.table(f'check-open/{b}/files.tsv', 'sample build sha256 result', *([*r, 'right'] for r in dict.fromkeys(rs))); s.table(f'check-open/{b}/places.tsv', 'build what number', *([b, w, 0 if w in G.ZERO else 5] for w in [*G.ZERO, 'same', 'listed unknown']))
    def to_lock(s):
        for f in W.FILES: s.put(f, 'frozen ' + f)
        for f in (O.LIST, O.LATE): s.drop(f)
        for f in REAL: shutil.copy(f'{HERE}/{N}{f}', s.d)
        for f in ('first-pictures', 'fourth', 'compare', 'test-4'): s.put(f'{N}{f}.py', STUB)
        s.put(f'{N}check-test.py', "import os, sys\nif not (len(sys.argv) > 2 and os.listdir(sys.argv[1]) == ['a'] and os.listdir(sys.argv[2]) == []): sys.exit('no folders')\n" + STUB); s.put('sets-open/a', 'x')      # it needs the open sets and an empty folder
        s.hashes('held-back', 'main', ['random-12', 'random-13']); same = dict(zip([p[3] for p in O.PICTURES], [p[0] for p in O.PICTURES])); s.hashes('open', 'main', ['baseline-new', 'wanted-08-alias']); s.hashes('held-back-2', 'main', ['fresh-random-14', 'fresh-random-20']); s.hashes('tick', 'main', ['tick-01-a', 'tick-01-b', 'tick-01-c', 'tick-01-d'], sha_=lambda n: sha(same[n]))
        s.hashes('open', 'second', ['wanted-08-alias']); s.hashes('open', 'main_second', ['second-opened-random-13x', 'own'], sha_=lambda n: sha(n.removeprefix('second-opened-'))); s.hashes('zonebox', 'main', ['random-13x'])
        O.write(s.d); s.checked(); s.table('unread-pictures.tsv', 'sample build sha256', ['asked4-a15-e-1', 'main', sha(1)]); s.table('unknown-4.tsv', 'number field condition looks_for samples why'); s.put(G.PLAN, PLAN)
        s.put(N + 'rules-4.tsv', 'field\texport\twindow\tonly\nName\tempty\t(empty)\t\nRadius\ta \\| b\tc\t\nOther\ta\tb\tbefore the lock\nMark\t1\ton\tbefore the lock\n')
        s.put(N + 'scripts-4.tsv', '\t'.join(G.SCRIPT_HEAD) + '\n' + ''.join(f'{f}\tplanner\t{st}\tall\tall\tpython3 -B {N}test-4.py {st}\n' for f, st in (('gate-4.py', 'lock'), ('fourth.py', 'round'), ('failed-4.tsv', 'set')))); s.table('failed-4.tsv', 'sample build runs said')
        s.put(N + 'work-4.tsv', 'work\twho\tfile\tsha256\ttime\n' + ''.join(f'{w}\treader\t{G.PLAN}\t{sha(PLAN)}\t2027\n' for w in G.WORK)); s.put('table-open/main/numbers.tsv', 'what\tnumber\nother late pictures\t0\n'); s.put('table-open/main/earlier.tsv', 'table\tsha256\n' + ''.join(f'{x}\t{sha(x)}\n' for x in ('tick-main', 'late-main', 'late-second')))
        for x in ('tick-main', 'late-main', 'late-second'): s.put(f'table-open/{x}/numbers.tsv', 'what\tnumber\nother late pictures\t0\n'); s.put(f'table-open/{x}/expected.sha256', sha(x) + '  expected.json\n')
        s.commit()
    def to_rehearsal(s): W.write('rehearsal4-1', s.d); s.commit()
    def samples(s, set_, front): return {b: [f'{front}-{i:02}' for i in range(1, G.COUNT[b] + 1)] for b in G.BUILDS}
    def signed(s, set_):
        for b in G.BUILDS:
            lines = []
            for folder, order in (('pictures', 'forward'), ('pictures-2', 'backward'), ('records', 'forward'), ('records-2', 'backward'), ('exports', 'forward')):
                for n in ('fourth-01', 'fourth-02'): t = f'{folder} {n} {b}'; s.put(f'{set_}/{b}/{folder}/{n}/a.x', t); lines.append([n, order, f'{folder.removesuffix("-2")}/{n}/a.x', sha(t)])
            s.table(f'contents-{set_}-{b}.tsv', 'sample order file sha256', *lines); s.put(f'{set_}/archives/samples-{b}.tar.cms', b); s.table(f'archives-{set_}-{b}.tsv', 'archive order sha256 bytes', [f'samples-{b}.tar.cms', 'forward', sha(b), 9])
    def to_set(s):
        for b, names in s.samples('rehearsal4-1', 'rehearsal4-1').items(): s.hashes('rehearsal4-1', b, names, True)
        O.add(s.d, [f'hashes-rehearsal4-1-{b}' for b in G.BUILDS]); s.checked(); s.put('check-rehearsal4-1/output.txt', 'begun 2027\npassed\n'); s.commit()
    def to_freeze(s): W.write('freeze', s.d); s.commit()
    def to_open(s):
        for b, names in s.samples('held-back-4', 'fourth').items(): s.hashes('held-back-4', b, names, True)
        s.commit()
    def to_table(s): s.signed('held-back-4'); s.put(N + 'word-4.tsv', 'step\twho\tsays\ttime\ntable held-back-4\tchecker\tnot run\t2027\ncheck held-back-4\tchecker\tnot run\t2027\n'); s.commit()
    def to_hash(s):
        for b in G.BUILDS: d = f'table-held-back-4/{b}'; s.put(d + '/expected.json', b); s.put(d + '/expected.sha256', f'{sha(b)}  expected.json\n'); s.table(d + '/numbers.tsv', 'what number'); s.put(d + '/numbers.tsv', 'what\tnumber\nplaces\t9\nopen\t0\nno source\t0\nlisted unknown\t1\nwaiting for the eye\t0\nerrors of samples\t0\n')
    def to_check(s): s.commit()
    def to_report(s): t = 'begun 2027\nnot passed: 1 place\n'; s.put('check-4/output.txt', t); s.put('check-4/output.sha256', sha(t) + '  output.txt\n'); s.commit()
class One(G.Gate):
    """only the line that is asked for"""
    def line(s, text, f):
        if not s.only or text == s.only: super().line(text, f)
def quiet(f, *a):
    with contextlib.redirect_stdout(io.StringIO()) as o: r = f(*a)
    return r, o.getvalue()
def line(f, n, **cells):
    """a change of one line of a table: n is the first cell of it"""
    def change(w):
        L = [l.split('\t') for l in w.get(f).splitlines()]; i = next(i for i, l in enumerate(L) if i and l[0] == n)
        for k, v in cells.items(): L[i][L[0].index(k)] = v
        w.put(f, ''.join('\t'.join(l) + '\n' for l in L))
    return change
def less(f, n): return lambda w: w.put(f, ''.join(l for l in w.get(f).splitlines(True) if l.split('\t')[0] != n))
def more(f, text): return lambda w: w.put(f, w.get(f) + text)
def both(*fs): return lambda w: [f(w) for f in fs]
commit = lambda w: w.commit(); drop = lambda f: lambda w: w.drop(f); put = lambda f, t='x': lambda w: w.put(f, t); change = lambda f, a, b: lambda w: w.change(f, a, b); H4 = N + 'hashes-held-back-4-'; R1 = N + 'hashes-rehearsal4-1-'; T4 = 'table-held-back-4/main/'
PLACES = 'check-open/main/places.tsv'; OPEN = [change(PLACES, f'{z}\t0', f'{z}\t1') for z in G.ZERO] + [change(PLACES, 'main\topen\t0\n', ''), line('check-open/main/files.tsv', 'random-12', result='wrong'), drop('check-open'), drop('check-open/second')]
NO = {      # step: {line of the gate: what makes it say no}
    'lock': {
        'the plan has no mark of a decision, and nothing that goes out before the lock': [more(G.PLAN, '**[D14]** x'), more(G.PLAN, '## Not part of the plan'), more(G.PLAN, '### Still to be decided'), drop(G.PLAN)],
        'the work before the lock is done': [*(less(N + 'work-4.tsv', w) for w in G.WORK), line(N + 'work-4.tsv', 'a', sha256=sha('x')), line(N + 'work-4.tsv', 'a', who=''), line(N + 'work-4.tsv', 'a', sha256='', file='elsewhere')],
        'the list of open sets and that of late pictures are complete': [less(N + 'open-sets.tsv', 'zonebox'), less(N + 'late-pictures.tsv', 'random-13'), put(N + 'hashes-new-main.tsv', 'sample\tsha256\tresult\n')],
        'no other old picture was taken too late': [change('table-open/main/numbers.tsv', '\t0', '\t1'), put('table-open/main/numbers.tsv', 'what\tnumber\nplaces\t9\n')],
        'the tables of tick and late were made before the others, and the others with them': [put('table-open/late-second/expected.sha256', sha('x') + '  expected.json\n'), less('table-open/main/earlier.tsv', 'tick-main'), drop('table-open/main/earlier.tsv'), drop('table-open/tick-main'), drop('table-open/tick-main/expected.sha256')],
        'every script for the lock is there, and its test is good': [line(N + 'scripts-4.tsv', 'gate-4.py', file='gone.py'), put('no-test-4-lock'), line(N + 'scripts-4.tsv', 'gate-4.py', command='true'), less(N + 'scripts-4.tsv', 'gate-4.py')],
        'the rules are those of the plan': [less(N + 'rules-4.tsv', 'Name'), more(N + 'rules-4.tsv', 'More\ta\tb\t\n'), line(N + 'rules-4.tsv', 'Name', window='x'), line(N + 'rules-4.tsv', 'Other', only=''), line(N + 'rules-4.tsv', 'Mark', only=''), less(N + 'rules-4.tsv', 'Mark'), line(N + 'rules-4.tsv', 'Mark', export='2')],
        'the list of unread places has open samples only': [more(N + 'unread-pictures.tsv', f'{n}-01\tmain\t{sha(1)}\n') for n in ('fourth-random', 'rehearsal4-1', 'reserve4')],
        'every open sample is read without a wrong, open or unexplained value': OPEN,
        'no seed of a round or of the set, and no sample of them, is on the branch': [both(put(N + f), commit) for f in ('held-back-4.py', 'seeds-4.json', 'rehearsal4-1.py', 'hashes-rehearsal4-1-main.tsv', 'hashes-reserve4-main.tsv')]},
    'rehearsal': {
        'the plan is on the branch, unchanged since the lock': [more(G.PLAN, 'x'), both(more(G.PLAN, 'x'), commit), both(drop(G.PLAN), commit)],
        'every script for the lock and for a round is there, and its test is good': [put('no-test-4-round'), put('no-test-4-lock'), line(N + 'scripts-4.tsv', 'fourth.py', file='gone.py')],
        'the rounds before this one are over': [],      # below, with a second round
        'every situation is drawn often enough': [put('no-fourth-situations-rehearsal4-1')], 'no text or number of an earlier sample comes up again': [put('no-fourth-apart-rehearsal4-1')],
        'the closed list of unknown conditions is there': [drop(N + 'unknown-4.tsv'), more(N + 'unknown-4.tsv', '1\ta\tb\tc\td\te\n'), put(N + 'unknown-4.tsv', 'number\n')],
        'the files of the round are listed, and the list is on the branch': [drop(N + 'files-rehearsal4-1.tsv'), more(N + 'files-rehearsal4-1.tsv', 'a\tb\n')], 'they are the files that are here': [more(N + 'check.py', 'x'), drop(N + 'check.py'), line(N + 'files-rehearsal4-1.tsv', 'python', sha256='3.0.0')],
        'every open sample is read as before the lock': OPEN},
    'set': {
        'the last round was passed': [change('check-rehearsal4-1/output.txt', 'passed', 'not passed'), put('check-rehearsal4-1/output.txt', 'begun 2027\n'), drop('check-rehearsal4-1')],
        'nothing was changed after it': [more(N + 'expect.py', 'x'), less(N + 'open-sets.tsv', 'rehearsal4-1'), line(N + 'open-sets.tsv', 'zonebox', samples='7')],
        'it has its samples': [lambda w: w.put(R1 + 'second.tsv', ''.join(w.get(R1 + 'second.tsv').splitlines(True)[:-2])), drop(R1 + 'main.tsv')],
        'they are the same on both runners': [line(R1 + 'control.tsv', 'rehearsal4-1-03', result='not the same')],
        'the builds agree, or took other steps': [line(R1 + 'second.tsv', 'rehearsal4-1-03', sha256=sha('x')), line(R1 + 'second.tsv', 'rehearsal4-1-03', sample='other')],
        'no window changed the file of two samples': [put('no-compare-windows-rehearsal4-1')], 'the drawing script is the one of that round': [more(N + 'fourth.py', '#')], 'no text or number of the set is in an open sample': [put('no-fourth-apart-held-back-4')], 'every situation is drawn often enough': [put('no-fourth-situations-held-back-4')],
        'every script for the set is there, and its test is good': [put('no-test-4-set'), line(N + 'scripts-4.tsv', 'failed-4.tsv', file='gone.tsv')]},
    'freeze': {
        'the files are those of the last round': [line(N + 'files-freeze-4.tsv', N + 'check.py', sha256=sha('x')), less(N + 'files-freeze-4.tsv', N + 'decode.py'), line(N + 'files-freeze-4.tsv', 'python', sha256='3.0.0')], 'they are the files that are here': [more(N + 'reading.md', 'x'), drop(N + 'files-freeze-4.tsv')],
        'every open sample is read, those of the rehearsal and the reserve too': [*OPEN, less('check-open/second/files.tsv', 'rehearsal4-1-02')],
        'the checker fails on every changed table, foreign table and damaged file': [put('no-check-test'), drop('sets-open')], 'the list of unknown conditions is closed': [more(N + 'unknown-4.tsv', 'x'), line(N + 'files-freeze-4.tsv', N + 'unknown-4.tsv', sha256=sha('x'))]},
    'open': {
        'the list of the files is on the branch': [more(N + 'files-freeze-4.tsv', 'a\tb\n')], 'they are the files that are here': [more(N + 'decode.py', 'x')],
        'every sample is in its table, or listed as failed': [line(H4 + 'main.tsv', 'fourth-03', result='not the same'), less(H4 + 'second.tsv', 'fourth-03'), more(N + 'failed-4.tsv', 'fourth-03\tmain\t1\tx\n'), both(less(H4 + 'second.tsv', 'fourth-03'), less(H4 + 'second.tsv', 'fourth-04'), more(N + 'failed-4.tsv', 'fourth-03\tsecond\t1\tx\nfourth-04\tsecond\t1\tx\n'))],
        'no sample of the reserve is on its way': [put(N + 'reserve-4.md', '# Reserve\n\n## reserve4-01\n')]},
    'table': {
        'the archives are those of the signed tables': [put('held-back-4/archives/samples-main.tar.cms'), drop('held-back-4/archives/samples-second.tar.cms'), drop(N + 'archives-held-back-4-control.tsv')],
        'the files in them too': [put('held-back-4/main/pictures/fourth-01/a.x'), drop('held-back-4/main/records-2/fourth-01/a.x'), put('held-back-4/second/exports/fourth-01/b.x'), drop('held-back-4')],
        'every wanted window has its first picture': [put(f'no-first-pictures-test-held-back-4_{b}') for b in G.BUILDS], 'the frozen files are unchanged': [more(N + 'layout.json', 'x')], 'the decoder was not run on a sample of the set': [less(N + 'word-4.tsv', 'table held-back-4')]},
    'hash': {
        'the readings are done or not needed': [change(T4 + 'numbers.tsv', 'eye\t0', 'eye\t2')], 'the table of each build is whole': [put(T4 + 'expected.json', 'x'), drop(T4 + 'expected.json'), change(T4 + 'numbers.tsv', 'places\t9', 'places\t0')],
        'the numbers of open places and of places without a source are written down': [change(T4 + 'numbers.tsv', 'open\t0\n', ''), change(T4 + 'numbers.tsv', 'no source\t0\n', '')], 'the frozen files are unchanged': [more(N + 'check.py', 'x')]},
    'check': {
        'the hash of each table is on the branch': [put(T4 + 'expected.sha256', f'{sha("x")}  expected.json\n')], 'the table is the one of the hash': [put(T4 + 'expected.json', 'x')], 'the frozen files are unchanged': [more(N + 'check.py', 'x')], 'they are those of the last round': [line(N + 'files-freeze-4.tsv', N + 'check.py', sha256=sha('x'))],
        'every open sample is read as at the freeze': OPEN, 'the checker has no output for the set yet': [put('check-4/output.txt', ''), put('check-4/other')], 'nobody ran the check before': [less(N + 'word-4.tsv', 'check held-back-4')], 'the command is known': [change(T4 + 'numbers.tsv', 'open\t0\n', '')]},
    'report': {
        'the first output of the check has its SHA-256 on the branch': [more('check-4/output.txt', 'x'), put('check-4/output.sha256', sha('x') + '\n'), both(put('check-4/output.sha256', sha('x') + '\n'), commit), both(drop('check-4/output.sha256'), commit)],
        'it was never changed': [both(more('check-4/output.sha256', '\n'), commit)], 'the result is known': [drop('check-4/output.txt'), put('check-4/output.txt', '')]}}
class Test(unittest.TestCase):
    def setUp(s): s.t = tempfile.mkdtemp(prefix='plan4-'); s.addCleanup(shutil.rmtree, s.t); s.w = World(s.t + '/w'); os.mkdir(s.w.d); s.w.git('init', '-q')
    def up_to(s, step):
        for x in G.STEPS[:G.STEPS.index(step) + 1]: getattr(s.w, 'to_' + x)()
    def other(s, f=None):
        """a copy of the folder, changed"""
        d = tempfile.mkdtemp(dir=s.t); shutil.copytree(s.w.d, d + '/w'); w = World(d + '/w')
        if f: f(w)
        return w
    def gate(s, step):
        """every line of this step says yes, and no after each of the things that are to bring it about, and no other line is there"""
        s.up_to(step); set_ = 'rehearsal4-1' if step == 'rehearsal' else G.SET; g = One(s.w.d, set_); g.only = None; r, out = quiet(g.step, step); s.assertEqual(r, 0, out); s.assertEqual([t for t, _, _ in g.lines], list(NO[step])); s.assertTrue(out.endswith(f'{step} {set_}: yes\n'))
        for text, fs in NO[step].items():
            for i, f in enumerate(fs):
                w = s.other(f); g = One(w.d, set_); g.only = text; r, out = quiet(g.step, step); s.assertEqual((r, [(t, ok) for t, ok, _ in g.lines]), (1, [(text, False)]), f'{i}: {out}'); s.assertTrue(out.startswith(f'no  {text}'), out); shutil.rmtree(w.d)
    def test_gate_lock(s): s.gate('lock')
    def test_gate_rehearsal(s):
        s.gate('rehearsal'); text = 'the rounds before this one are over'
        for f, n, good in ((None, 1, True), (None, 2, False), (put('check-rehearsal4-1/output.txt', 'begun\n'), 2, True), (put('check-rehearsal4-1/given-up.txt'), 2, True), (put('check-rehearsal4-1/output.txt'), 3, False)): g = One(s.other(f).d, f'rehearsal4-{n}'); g.only = text; r, out = quiet(g.step, 'rehearsal'); s.assertEqual(r == 0, good, out)
    def test_gate_set(s):
        s.gate('set'); g = One(s.other(line(R1 + 'second.tsv', 'rehearsal4-1-03', sha256=sha('x'), steps=sha('y'))).d); g.only = 'the builds agree, or took other steps'; r, out = quiet(g.step, 'set'); s.assertEqual(r, 0); s.assertIn('other steps taken: rehearsal4-1-03, second', out)
    def test_gate_freeze(s): s.gate('freeze')
    def test_gate_open(s):
        s.gate('open'); g = One(s.other(both(less(H4 + 'second.tsv', 'fourth-03'), more(N + 'failed-4.tsv', 'fourth-03\tsecond\t1\tx\n'))).d); g.only = 'every sample is in its table, or listed as failed'; s.assertEqual(quiet(g.step, 'open')[0], 0)
    def test_gate_table(s): s.gate('table')
    def test_gate_hash(s): s.gate('hash')
    def test_gate_check(s):
        s.gate('check')
        for f, said in ((None, 'check.py without --unfinished'), (change(T4 + 'numbers.tsv', 'open\t0', 'open\t3'), '3 open places: check.py with --unfinished')): g = One(s.other(f).d); g.only = 'the command is known'; r, out = quiet(g.step, 'check'); s.assertEqual(r, 0); s.assertIn(said, out)
    def test_gate_report(s): s.gate('report')
    def test_gate_command(s):
        """as it is called, and what it refuses"""
        s.up_to('lock'); run = lambda *a: subprocess.run([sys.executable, '-B', f'{N}gate-4.py', *a], cwd=s.w.d, capture_output=True, text=True); r = run('lock'); s.assertEqual(r.returncode, 0, r.stdout + r.stderr); s.w.drop(G.PLAN); r = run('lock'); s.assertEqual(r.returncode, 1); s.assertIn('lock held-back-4: NO, 2 of 10 lines', r.stdout)
        for a in ([], ['x'], ['lock', 'rehearsal4-1'], ['rehearsal'], ['table', 'x'], ['set', 'held-back-4'], ['open', 'rehearsal4-0']): s.assertEqual(run(*a).returncode, 2, a)
        r = run('set'); s.assertEqual(r.returncode, 1); s.assertIn('no round has begun', r.stdout)
    def test_open_sets(s):
        """what is wrong with the list, and with a run of the check over it; a run with one table taken out has to stop"""
        s.up_to('lock'); cs = [f'{s.w.d}/check-open/{b}' for b in ('main', 'second')]; s.assertEqual(O.listed(s.w.d), []); s.assertEqual(O.compare(cs, s.w.d), ([], {'hashes-open-main_second': 1})); M = 'check-open/main/files.tsv'
        for f, said in ((less(N + 'open-sets.tsv', 'zonebox'), 'hashes-zonebox-main is on the branch and not in the list'), (drop(N + 'hashes-zonebox-main.tsv'), 'is in the list and not on the branch'), (more(N + 'hashes-zonebox-main.tsv', f'a\t{sha(1)}\tsame\n'), 'another number of samples'), (line(N + 'hashes-zonebox-main.tsv', 'random-13x', sha256=sha(2)), 'another SHA-256'),
                        (line(N + 'hashes-zonebox-main.tsv', 'random-13x', result='other'), 'has the result other'), (lambda w: more(N + 'open-sets.tsv', w.get(N + 'open-sets.tsv').splitlines(True)[-1])(w), 'more than once'), (lambda w: (w.hashes('held-back-4', 'main', ['a']), O.add(w.d, ['hashes-held-back-4-main'])), 'belongs to the fourth set'), (line(N + 'late-pictures.tsv', 'random-13', channel='2'), 'late pictures is not the one'), (lambda w: w.put(N + 'open-sets.tsv', ''.join(sorted(w.get(N + 'open-sets.tsv').splitlines(True), key=lambda l: (not l.startswith('set\t'), l.startswith('tick\t'))))), 'do not stand in front'),
                        (less(M, 'random-12'), 'hashes-held-back-main: the check did not read random-12, main'), (line(M, 'random-12', sha256=sha(3)), 'read another file as random-12'), (more(M, f'foreign\tmain\t{sha(4)}\tright\n'), 'in no table: foreign, main'), (line(M, 'random-12', result='fine'), 'not one of the four words'), (line(M, 'random-12', result='open'), 'random-12, main: open'), (line(M, 'random-12', result='wrong'), 'random-12, main: wrong'),
                        (lambda w: (w.hashes('again', 'main', ['random-12']), O.write(w.d)), 'hashes-again-main: random-12, main is in hashes-held-back-main too'), (less(M, 'own'), 'did not read own')):
            w = s.other(f); bad, _ = O.compare([f'{w.d}/check-open/{b}' for b in ('main', 'second')], w.d); s.assertTrue([b for b in bad if said in b], (said, bad)); shutil.rmtree(w.d)
        for t in O.tables(s.w.d):      # a run without the files of one table
            own = {r['sample'] for r in O.rows(f'{s.w.d}/{N}{t}.tsv')}; b = O.build_of(t); f = f'check-open/{b}/files.tsv'; w = s.other(lambda w: w.put(f, ''.join(l for l in w.get(f).splitlines(True) if l.split('\t')[0] not in own))); bad, _ = O.compare([f'{w.d}/check-open/{b}' for b in ('main', 'second')], w.d); s.assertTrue([x for x in bad if x.startswith(t + ': the check did not read')], (t, bad)); shutil.rmtree(w.d)
        run = lambda w, *a: (r := subprocess.run([sys.executable, '-B', f'{N}open-sets.py', *a], cwd=w.d, capture_output=True, text=True), r.returncode)[1]; folders = ['check-open/main', 'check-open/second']
        s.assertEqual([run(s.w, 'list'), run(s.w, 'compare', *folders), run(s.w, 'compare', folders[0]), run(s.w), run(s.w, 'compare')], [0, 0, 1, 2, 2]); s.assertEqual(run(s.other(drop(M)), 'compare', *folders), 2); s.assertEqual(run(s.other(put(M, 'sample\tbuild\n')), 'compare', *folders), 2); s.assertEqual(run(s.other(more(M, 'a\n')), 'compare', *folders), 2); s.assertEqual(run(s.other(line(N + 'hashes-tick-main.tsv', 'tick-01-a', sha256=sha(1))), 'list'), 2)
        w = s.other(both(lambda w: w.hashes('new', 'main', ['n']), line(N + 'hashes-zonebox-main.tsv', 'random-13x', sha256=sha(2)))); s.assertEqual(O.write(w.d), ['hashes-new-main: new', 'hashes-zonebox-main: changed']); s.assertEqual(O.listed(w.d), []); s.assertEqual(O.write(w.d), []); s.assertTrue(w.get(N + 'open-sets.tsv').splitlines()[-1].startswith('new\tmain\thashes-new-main\t1\t'))
    def test_files(s):
        """the lists of frozen files: what the freeze may have that the round hadn't, and every other difference named"""
        s.up_to('freeze'); d = s.w.d; s.assertEqual(W.unchanged('freeze', d), []); s.assertEqual(W.compare(None, d), []); s.assertEqual([b.split(':')[0] for b in W.unchanged('rehearsal4-1', d)], [W.SETS])      # it has the lines of the round now
        s.assertRaisesRegex(W.Broken, 'there already', W.write, 'freeze', d); s.assertRaisesRegex(W.Broken, 'no round and not the freeze', W.write, 'rehearsal4-0', d); F = N + 'files-freeze-4.tsv'
        for f, said in ((line(F, N + 'check.py', sha256=sha(1)), 'check.py: another SHA-256'), (less(F, N + 'check.py'), 'only in the list of the round'), (more(F, f'more.py\t{sha(1)}\n'), 'more.py: only in that of the freeze'), (line(F, 'python', sha256='3.0.0'), 'another version of Python'), (more(N + 'open-sets.tsv', 'x\n'), 'is not the one of the freeze'), (less(N + 'open-sets.tsv', 'rehearsal4-1'), 'are not there, or not behind'),
                        (lambda w: w.put(W.SETS, ''.join(w.get(W.SETS).splitlines(True)[:-1])), 'has 2 lines'), (line(W.SETS, 'zonebox', samples='8'), 'is not the list of the round'), (lambda w: w.put(W.SETS, ''.join((L := w.get(W.SETS).splitlines(True))[:1] + L[-3:] + L[1:-3])), 'or not behind all others')):
            bad = W.compare(None, (w := s.other(f)).d); s.assertTrue([b for b in bad if said in b], (said, bad)); shutil.rmtree(w.d)
        for f, said in ((more(N + 'check.py', 'x'), 'check.py: another SHA-256'), (drop(N + 'check.py'), 'check.py: only in the list'), (both(put(N + 'extra.py'), more(N + 'fourth.py', f"import importlib; importlib.import_module('{N}extra')")), 'extra.py: is used and not in the list'), (line(F, 'python', sha256='3.0.0'), 'another version of Python')): bad = W.unchanged('freeze', (w := s.other(f)).d); s.assertTrue([b for b in bad if said in b], (said, bad)); shutil.rmtree(w.d)
        w = s.other(lambda w: W.write('rehearsal4-2', w.d)); s.assertRaisesRegex(W.Broken, 'not the last round', W.compare, 'rehearsal4-1', w.d); w = s.other(drop(N + 'format.md')); w.drop(F); s.assertRaisesRegex(W.Broken, 'format.md is missing', W.write, 'freeze', w.d); w = s.other(drop(N + 'files-rehearsal4-1.tsv')); s.assertRaisesRegex(W.Broken, 'no round has a list', W.compare, None, w.d); w = s.other(drop(F)); s.assertEqual(W.compare(None, w.d), [])
        w = s.other(more(F, f'{N}check.py\t{sha(1)}\n')); s.assertRaisesRegex(W.Broken, 'twice', W.unchanged, 'freeze', w.d); run = lambda *a: subprocess.run([sys.executable, '-B', f'{N}files-4.py', *a], cwd=d, capture_output=True).returncode; s.assertEqual([run('unchanged', 'freeze'), run('compare'), run('unchanged', 'rehearsal4-1'), run('write', 'freeze'), run('compare', 'rehearsal4-7'), run(), run('run', 'table')], [0, 0, 1, 2, 2, 2, 2])
    def test_opened(s):
        """a program is run, and each file that it or a process that it starts opens is named with its kind; one that it must not open stops it"""
        s.up_to('hash'); w = s.w; B = 'main'; P = N + 'expect.py'
        prog = f"import json, subprocess, sys\nfor f in sys.argv[2:]: open(f, 'rb').read()\nif sys.argv[1] == 'child': subprocess.run([sys.executable, '-c', 'open(\"{N}layout.json\").read()'], check=True)\nif sys.argv[1] == 'fork':\n    import os, tempfile\n    if not os.fork(): open('{N}rules-4.tsv').read(); d = tempfile.mkdtemp(); subprocess.run([sys.executable, '-B', '-P', '-s', '-c', 'import sys; open(sys.argv[1]).read()', os.path.abspath('{N}layout.json')], check=True, cwd=d); os._exit(0)\n    os.wait()\nif sys.argv[1] == 'write': open('out.txt', 'w').write('x'); open('out.txt').read()\nif sys.argv[1] == 'gone':\n    try: open('not-there')\n    except OSError: pass\nsys.exit(5 if sys.argv[1] == 'five' else 0)\n"
        w.put(P, prog); w.drop(N + 'files-freeze-4.tsv'); W.write('freeze', w.d); cwd = os.getcwd(); os.chdir(w.d); s.addCleanup(os.chdir, cwd)
        def opened(how, *files): code, lines = W.run('table', B, ['python3', '-B', P, how, *files], w.d); out = {f: k for f, _, k in lines}; return code, {f: k for f, k in out.items() if k != 'python'}, out
        s.assertEqual(opened('x')[:2], (0, {P: 'frozen'})); code, got, all_ = opened('x', N + 'rules-4.tsv', 'held-back-4/main/pictures/fourth-01/a.x'); s.assertEqual(got, {P: 'frozen', N + 'rules-4.tsv': 'frozen', 'held-back-4/main/pictures/fourth-01/a.x': 'sample'}); s.assertIn('python', all_.values()); s.assertEqual(opened('child')[1].get(N + 'layout.json'), 'frozen'); s.assertEqual(opened('fork')[1].get(N + 'layout.json'), 'frozen')
        s.assertEqual(opened('write')[1]['out.txt'], 'written here'); s.assertEqual(opened('gone')[1], {P: 'frozen'}); s.assertEqual(opened('five')[0], 5); w.put('first.tsv', 'a'); s.assertEqual(opened('x', 'first.tsv')[1]['first.tsv'], 'not allowed'); W.made('form', B, 'first.tsv', 'checker', w.d); s.assertEqual(opened('x', 'first.tsv')[1]['first.tsv'], 'made by a step'); w.put('first.tsv', 'b'); s.assertEqual(opened('x', 'first.tsv')[1]['first.tsv'], 'not allowed')
        w.put('copy/' + N + 'rules-4.tsv', 'another'); s.assertEqual(opened('x', f'copy/{N}rules-4.tsv')[1][f'copy/{N}rules-4.tsv'], 'not allowed'); s.assertEqual(opened('x', N + 'word-4.tsv')[1][N + 'word-4.tsv'], 'not allowed')
        for c in (['ls'], ['python3', '-I', P], ['python3', '-BE', P], ['python3', '-S', P]): s.assertRaisesRegex(W.Broken, 'python3', W.run, 'table', B, c, w.d)
        run = lambda *a: subprocess.run([sys.executable, '-B', f'{N}files-4.py', 'run', 'table', B, '--', 'python3', '-B', P, *a], cwd=w.d, capture_output=True, text=True); s.assertEqual([run('x').returncode, run('five').returncode], [0, 5]); r = run('x', 'first.tsv'); s.assertEqual(r.returncode, 1); s.assertIn('first.tsv: not allowed', r.stdout); s.assertIn(f'first.tsv\t{sha("b")}\tnot allowed', w.get(N + 'opened-table-main.tsv'))
    # ---- what is drawn: every set here is a throw-away one that no round has
    def drawn(s, word, again={}):
        """a whole set from seeds that belong to nothing, and how each of its samples was drawn"""
        L = F.L; longs = [(21234, 'none', 'mixed', L.ALL_EMPTY, True), (12111, 'down', 'full', (), False), (31209, 'up', 'mixed', L.ALL_EMPTY, True), (41357, 'none', 'short', ('Remarks', 'State'), True), (10500, 'none', 'mixed', (), False), (23600, 'up', 'mixed', (), True), (22700, 'down', 'mixed', (), True), (11800, 'none', 'full', (), False)]
        seed = lambda kind, n, which=None: f'only a test, {word}, {kind}, {n}, {which or again.get((kind, n), 1)}'; keep = os.environ.get('DRAWN'); f = f'{keep}/{word}-{len(again)}'
        if keep and os.path.exists(f):
            with open(f, 'rb') as g: return pickle.load(g), seed, longs
        xs = F.set_of('throwaway', seed, longs)
        if keep:                                              # the tests run at the same time in processes of their own, and several use the same set
            with open(f'{f}.{os.getpid()}', 'wb') as g: pickle.dump(xs, g)
            os.replace(f'{f}.{os.getpid()}', f)
        return xs, seed, longs
    def test_failed(s):
        """the list of failed samples against the tables of the set: the same, one too few, one too many, one twice, none, and a file that is missing. Once the real list is there, it is looked at too"""
        D = importlib.import_module(N + 'compare'); d = tempfile.mkdtemp(); s.addCleanup(shutil.rmtree, d); w = World(d)
        def run():
            with contextlib.redirect_stdout(io.StringIO()) as out: code = D.failed(d)
            return code, out.getvalue()
        listed = lambda *r: w.table('failed-4.tsv', 'sample build runs said', *r); s.assertEqual(run()[0], 2); [w.hashes('held-back-4', b, ['x-1', 'x-2', 'x-3']) for b in G.BUILDS]; s.assertEqual(run()[0], 2); listed(); s.assertEqual(run(), (0, '0 failed samples, as in the tables\n'))
        w.change(N + 'hashes-held-back-4-main.tsv', f'x-2\t{sha("x-2")}\tsame', 'x-2\tfailed\tfailed'); s.assertEqual(run(), (1, 'x-2, main failed and is not listed\n')); listed(['x-2', 'main', 2, 'x']); s.assertEqual(run()[0], 0); listed(['x-2', 'second', 2, 'x']); s.assertEqual(run(), (1, 'x-2, main failed and is not listed\nx-2, second is listed and did not fail\n')); listed(*[['x-2', 'main', 2, 'x']] * 2); s.assertEqual(run(), (1, 'x-2, main is listed 2 times\n'))
        if os.path.exists(f'{HERE}/{N}failed-4.tsv'): s.assertEqual(quiet(D.failed)[0], 0)
    def test_late(s):
        """the older samples that were made again: every one that the plan names is in the table of its build, the same on both runners and with the SHA-256 of the older file"""
        Q = importlib.import_module(N + 'late'); C = importlib.import_module(N + 'compare'); done = Q.older(HERE, C.rows, HERE); s.assertEqual({k: len([1 for b, _ in done if b == k]) for k in G.BUILDS}, dict(main=183, second=113, control=113)); s.assertEqual(set(done), {(b, 'late-' + n) for n, bs in Q.LATE.items() for b in bs}); s.assertEqual([k for k, same in done.items() if not same], [])
        for b in G.BUILDS: s.assertEqual({r['result'] for r in O.rows(f'{HERE}/{N}hashes-late-{b}.tsv', ['result'])}, {'same'})
    def test_open_sets_real(s):
        """the lists that are on the branch fit the tables that are on the branch, and writing them again changes nothing"""
        s.assertEqual(O.listed(), []); new = {t: O.line_of(t) for t in O.tables() if not t.startswith(O.FOURTH)}; s.assertEqual({r['table']: [r[h] for h in O.HEAD] for r in O.rows(f'{HERE}/{O.LIST}', O.HEAD)}, new); s.assertEqual([[r[h] for h in O.LATE_HEAD] for r in O.rows(f'{HERE}/{O.LATE}', O.LATE_HEAD)], O.late_lines())
    def test_scripts(s):
        """the list of the scripts: each line has a command that really runs something, and each of the planner's own for the lock and for a round is there"""
        rs = O.rows(f'{HERE}/{N}scripts-4.tsv', G.SCRIPT_HEAD); s.assertEqual({r['step'] for r in rs}, {'lock', 'round', 'set'}); names = [n for n in dir(Test) if n.startswith('test_')]
        for r in rs:
            c = r['command'].split(); s.assertEqual(c[:2], ['python3', '-B'])
            if c[2] == N + 'test-4.py': s.assertTrue(len(c) > 3 and all(any(a in n for n in names) for a in c[3:]) or r['step'] == 'set', r['file'])
            if r['whose'] == 'planner' and r['step'] != 'set': s.assertTrue(os.path.exists(f'{HERE}/' + (r['file'] if '/' in r['file'] else N + r['file'])), r['file'])
    def test_steps_kinds(s):
        """every form of every step that a set can have is in the list, with its meaning, and its open sample really has such a step; no sample of a set that was ever held back is named; and a form that the list doesn't have, or a wrong sample, is found"""
        T = importlib.import_module(N + 'steps-kinds'); rs = O.rows(f'{T.HERE}/{T.TABLE}', T.HEAD); listed = {(r['kind'], r['form']): r['sample'] for r in rs}; s.assertEqual(len(rs), len(listed)); old = {x['id']: x for x in T.opened()}
        for word, again in (('a', {}), ('kinds', {})):
            for k in T.of(s.drawn(word, again)[0]): s.assertIn(k, listed)
        for (k, f), id in listed.items(): s.assertIn((k, f), T.of([old[id]])); s.assertFalse(id.startswith(('fourth', 'rehearsal4', 'held', 'random', 'edited', 'fresh', 'third-', 'baseline')), id)
        s.assertEqual({k for k, _ in listed}, set(T.WHAT)); s.assertTrue(all('unknown' not in r['form'] and len(r['what']) > 20 for r in rs)); q = next(r for r in rs if r['kind'] == 'long'); s.assertEqual((q['sample'], q['form']), ('asked5-long-a', '{empty, first, lines, order, out, seed, texts}')); s.assertIn('first: [line, call type, call alert]', q['what']); s.assertIn('out: lines that are left out', q['what']); s.assertEqual([r['sample'] for r in rs if r['form'] == '{first, lines, seed}'], [])
        s.assertEqual(T.forms(['set', 'channel', '', 1, [['A', {'at': 1, 'to': 2}]]]), ['window, tab, line, [[field, {at, to}], ...]']); s.assertNotIn(('set', T.forms(['set', 'channel', '', 1, [['A', {'at': 1, 'to': 2}]]])[0]), listed); s.assertEqual(T.forms(['other', 1]), ['unknown'])
    def few(s, word, *names):
        """some samples of such a set, without drawing the others"""
        out = []
        for name in names: kind, n = name.split('-'); steps, situations = F.one(kind, int(n), f'only a test, {word}, {kind}, {int(n)}, 1', ()); out.append(dict(F.S.sample('throwaway-' + kind, n, 'new', *[F.S.ready(st) for st in steps]), situations=situations, number=int(n)))
        return out
    def test_fourth(s):
        """two throw-away sets have what the plan wants; the same seed gives the same samples, and another one others"""
        sets = [s.drawn(w)[0] for w in 'ab']
        for xs in sets: s.assertEqual(F.wrong(xs), [])
        xs = sets[0]; s.assertEqual(s.few('a', 'random-07', 'edited-09', 'edited-24'), [dict(x, id=x['id'], group=x['group']) for x in xs if x['id'].endswith(('random-07', 'edited-09', 'edited-24'))]); s.assertFalse(any(x['steps'] == y['steps'] for x, y in zip(xs, sets[1]))); s.assertEqual([len(F.made_by(xs, b)) for b in G.BUILDS], [G.COUNT[b] for b in G.BUILDS])
    def test_fourth_wishes(s):
        """each wish of the plan is noticed when a set doesn't meet it"""
        xs = s.drawn('a')[0]
        ed = lambda q: [x for x in q if '-edited-' in x['id']]; ra = lambda q: [x for x in q if '-random-' in x['id']]; import_ = lambda x: next(st[1] for st in x['steps'] if st[0] == 'import')
        def change(how, says):
            q = copy.deepcopy(xs); how(q); bad = F.wrong(q); s.assertTrue(any(re.search(says, t) for t in bad), (says, bad[:5]))
        def without(q, test): [x.__setitem__('steps', [st for st in x['steps'] if not test(st)]) for x in q]
        power = lambda q: [v for x in q for st in x['steps'] if st[0] == 'set' and st[2] == 'Power-on' for l, v in st[4] if l.startswith('Startup Channel')]; s.assertGreater(len(power(xs)), 4); change(lambda q: [v.__setitem__('at', v['at'] - 1) for v in power(q)], 'another Startup Channel')
        def analog(q): x = ed(q)[0]; n = max(n for n, c in F.R.play(x['steps']).at[F.CHANNEL].items() if c.kind in ('D-Digital', 'D+A TX D') and n not in F.R.VFO); x['steps'].insert(-1, F.put('channel', n, ('Channel Type', 'A-Analog')))
        change(analog, 'behind every digital channel')
        change(lambda q: q.pop(), 'main: not'); change(lambda q: [x['situations'].pop('7', 0) for x in q], 'situation 7 in 0 samples'); change(lambda q: [x['situations'].pop('12', 0) for x in F.made_by(q, 'second')], 'second: situation 12 in 0')
        change(lambda q: without(q, lambda st: st[0] == 'set' and ['Distance Unit', 'Inch System'] in st[4]), 'Inch System in 0'); change(lambda q: without(q, lambda st: st[:3] == ['set', 'channel', ''] and st[3] == F.R.VFO[0]), 'VFO A and VFO B'); change(lambda q: [st[4].remove(['Reverse', True]) for x in q for st in x['steps'] if st[:2] == ['set', 'channel'] and ['Reverse', True] in st[4]], 'Reverse in both VFOs in 0')
        change(lambda q: import_(ra(q)[0])['DTMFEncode'] if 'DTMFEncode' in import_(ra(q)[0]) else import_(ra(q)[0]).__setitem__('DTMFEncode', [['1', '1']]), 'codes of DTMF'); change(lambda q: import_(ra(q)[0])['ContactTalkGroups'][0].__setitem__(1, '9'), 'number from 1 to 10000'); change(lambda q: import_(ra(q)[0])['AMAir'][0].__setitem__(1, '118.12345'), 'fifth decimal'); change(lambda q: import_(ra(q)[0])['Zone'][0].__setitem__(2, ''), 'without members in Zone')
        change(lambda q: [import_(ra(q)[0])['Channel'][i].__setitem__(1, 'TWICE') for i in (0, 1)], 'a name twice in Channel'); change(lambda q: ed(q)[0]['steps'].append(['import', {}]), 'of which a channel has a number'); change(lambda q: without(ed(q)[:1], lambda st: st[:2] == ['set', 'digital']) or [import_(x).__setitem__('DigitalContactList', [r for r in import_(x)['DigitalContactList'] if r[8] != 'All Call']) for x in ed(q)], 'no All Call behind a missing line')
        change(lambda q: without(ra(q)[:1], lambda st: st[:2] == ['set', 'channel'] and st[3] not in F.R.VFO), 'not four channels by hand'); change(lambda q: q[-1]['steps'][1][1]['first'].clear(), 'among the first 40'); change(lambda q: ed(q)[0]['steps'].append(['set', 'channel', '', 1, [['Channel Type', 'D-Digital'], ['Reverse', True]]]), 'closes the CPS')
    def test_fourth_spaces(s):
        """no name or message has a space where a cell or a box would end in front of it without a sign, and one that has is noticed"""
        u = F.unbroken; s.assertEqual([u('contact', 'NP y5Di6nuZT'), u('contact', 'a b c d'), u('zone', 'ab cdef g h j'), u('channel', 'a b c'), u('sms', 'x ' * 17), u('sms', 'x ' * 17, False), u('sms', 'x ' * 16)], ['NP-y5Di6nuZT', 'a b c d', 'ab cdef-g-h-j', 'a b c', 'x-' * 17, 'x ' * 17, 'x ' * 16]); spaces = 0
        for x in s.drawn('a')[0]:
            kind = x['id'].split('-')[-2]; s.assertEqual(F.broken(x['steps'], kind), 0); rows = next((st[1] for st in x['steps'] if st[0] == 'import'), {}); spaces += sum(' ' in r[1] for r in rows.get('Channel', ()))
            for st in x['steps']:
                if st[0] in ('set', 'window') and st[1] in F.LABELS:
                    for v in st[4]:
                        if v[0] == F.LABELS[st[1]]: y = copy.deepcopy(x); next(w for t in y['steps'] if t == st for w in t[4] if w[0] == v[0])[1] = 'ABCDEFGH J'; s.assertEqual(F.broken(y['steps'], kind), 1); s.assertTrue(any('without a sign' in t for t in F.wrong_steps(y))); break
                    else: continue
                    break
        far = [[str(n), 'x ' * 17] for n in (5, 7, 9, 11)]; s.assertEqual([F.broken([['import', {'PrefabricatedSMS': far}]], k) for k in ('random', 'edited', 'long')], [3, 4, 4]); s.assertEqual(F.broken([['import', {'PrefabricatedSMS': far}], ['window', 'sms', '', 2, [['Content', 'x']]]], 'random'), 2)      # the keys name the first three that are there, on whatever line
        for x in s.drawn('a')[0]:
            if '-random-' not in x['id']: continue
            s.assertLessEqual(max([q['content']['at'] for st in x['steps'] if st[:2] == ['table', 'keys'] for _, q in st[2] if 'content' in q], default=0), 3)
        s.assertGreater(spaces, 50)      # a space among the first seven letters stays
    def test_fourth_apart(s):
        """no text or number of an older sample: what comes up again is found, a later seed is chosen for it, and then nothing is left; also lines of long lists"""
        older = [x for k in F.OLDER for x in F.S.samples(k)] + [x for m in F.LISTS for x in importlib.import_module(N + m).samples()]; s.assertGreater(len(older), 4000); xs, seed, longs = s.drawn('a'); short = [x for x in older if not any(st[0] == 'long' for st in x['steps'])]
        again = F.later(seed, longs, older); s.assertTrue(again); ys = s.drawn('a', again)[0]; s.assertEqual(F.wrong(ys), []); s.assertEqual(F.shared(ys, older), {}); bad = F.shared(xs, older); s.assertTrue(bad); s.assertLessEqual({(k.split('-')[-2], int(k[-2:])) for k in bad}, set(again)); s.assertEqual(len(F.shared(ys, short + ys[:1])), 1 + len(F.shared(ys[1:], ys[:1])))
        s.assertEqual(F.shared_long(ys, []), {}); q = copy.deepcopy(ys[-8:]); s.assertEqual(set(F.shared_long(q[:1], ys[-8:-7])), {q[0]['id']}); st = next(st for x in q for st in x['steps'] if st[0] == 'long-line' and st[2] != 'delete' and any(l == 'TG/DMR ID' for l, _ in st[2])); x = next(x for x in q if st in x['steps']); have = F.long_lines(next(k[1] for k in x['steps'] if k[0] == 'long'))[5][1]; [v.__setitem__(1, have) for v in st[2] if v[0] == 'TG/DMR ID']; s.assertEqual(set(F.shared_long(q, [])), {x['id']})
    def test_fourth_command(s):
        """the command works with the seeds of a round only, prints no value, and has the three exit codes"""
        def run(*a):
            with contextlib.redirect_stdout(io.StringIO()) as out: return F.main(['x', *a]), out.getvalue()
        xs = s.drawn('a')[0]; keep = F.samples, F.earlier; s.addCleanup(lambda: [setattr(F, k, v) for k, v in zip(('samples', 'earlier'), keep)])
        for name in ('rehearsal4-', 'rehearsal3', 'held-back-3', 'reserve4-1', '../x', 'rehearsal4-99'): s.assertEqual(run('situations', name)[0], 2)
        s.assertEqual([run()[0], run('draw', 'rehearsal4-1')[0]], [2, 2]); F.samples = lambda name: xs; s.assertEqual(run('situations', 'rehearsal4-1'), (0, '56 samples: nothing is wrong\n')); F.samples = lambda name: xs[:12]; F.earlier = lambda name: []; s.assertEqual(run('apart', 'rehearsal4-1')[0], 0)
        F.earlier = lambda name: xs[:1]; code, said = run('apart', 'rehearsal4-1'); s.assertEqual(code, 1); s.assertFalse(any(t in said for t in F.marks(xs[0]['steps']) - F.constants() if not t.isdigit())); F.samples = lambda name: xs[:-1]; s.assertEqual(run('situations', 'rehearsal4-1')[0], 1)
    # ---- first pictures
    def picture(s, white=False, boxes=(), full=False, w=760, h=20):
        """a picture as a window is saved: grey with something black in it, or all white, or grey with white boxes, which are empty or all but one of them"""
        import struct
        px = [bytearray((b'\xff' if white else b'\xf0') * (3 * w)) for _ in range(h)]; chunk = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
        if not white and not boxes: px[10][30:60] = bytes(30)
        for x, y in boxes:
            for k in range(y + 1, y + 13): px[k][3 * (x + 1):3 * (x + 81)] = b'\xff' * 240
        if full: x, y = boxes[-1]; px[y + 6][3 * (x + 30):3 * (x + 36)] = bytes(18)
        return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(b''.join(b'\0' + bytes(q) for q in px), 1)) + chunk(b'IEND', b'')
    def test_first_pictures_white(s):
        """a window that is drawn with all its boxes still white counts as white, and one with a single text in a box doesn't; in the windows that can be empty a white box is no fault"""
        def white(window, tab='', **k): f = tempfile.mktemp(); open(f, 'wb').write(s.picture(h=640, **k)); s.addCleanup(os.remove, f); return P.white(P.F.read(f), window, tab)
        for window, tab in (('optional', 'Work Mode'), ('optional', 'GPS/Ranging'), ('aprs', ''), ('channel', '')):
            boxes = [(x, y) for x, c in (P.T.OPTIONAL.get(tab) or P.T.WINDOWS[window]).items() for y, label in c.items() if y < 600 and x < 660 and P.V.kind(window, tab if window == 'optional' else '', label) != 'tick']; s.assertGreater(len(boxes), 3)
            s.assertTrue(white(window, tab, boxes=boxes), (window, tab)); s.assertFalse(white(window, tab, boxes=boxes, full=True)); s.assertTrue(white(window, tab, white=True))
        s.assertFalse(white('gpsroam', boxes=[(300, 100)]))
    def folder(s, xs):
        """what comes back from both runners for some samples: records, exports and first pictures"""
        d = tempfile.mkdtemp(); s.addCleanup(shutil.rmtree, d); png = s.picture(); h = hashlib.sha256(png).hexdigest(); w = World(d)
        for x in xs:
            ex = F.exported(x); r = dict(id=x['id'], base='new', steps=[dict(step=st) for st in x['steps']], steps_taken=[dict(taken=True) for _ in x['steps']]); os.makedirs(f'{d}/exports/{x["id"]}')
            for e, rows in ex.items():
                with open(f'{d}/exports/{x["id"]}/{e}.CSV', 'w', encoding='cp1252', newline='') as f: csv.writer(f).writerows(rows)
            r['wanted'] = P.wanted(r, P.export(f'{d}/exports/{x["id"]}')); r['first_pictures'] = [dict(window=q[0], tab=q[1], row=q[2], no=q[3] or None, lines=q[4] or None, after='opened', picture=f'{x["id"]}/{i:03}.png', sha256=h) for i, q in enumerate((q for g in P.turned(r['wanted'], x['number'] % 2 == 0) for q in g), 1)]
            for sub in ('', '-2'): w.put(f'records{sub}/{x["id"]}.json', json.dumps(r)); [w.put(f'pictures{sub}/{p["picture"]}', png, 'wb') for p in r['first_pictures']]
        return d, w
    def test_first_pictures(s):
        """list and test agree on good samples; and one fault after the other is refused, in the list, the records, and the pictures of either runner"""
        xs = s.few('pictures', 'random-02', 'edited-07'); d, w = s.folder(xs); tsv = d + '/windows.tsv'; a, b = (x['id'] for x in xs)
        def run(*q):
            with contextlib.redirect_stdout(io.StringIO()) as out: return P.main(['x', *q]), out.getvalue()
        s.assertEqual(run('list', d, tsv)[0], 0); s.assertEqual(run('test', d, tsv), (0, 'every window has its first picture\n')); good = w.get('windows.tsv'); rows = P.read(tsv); s.assertEqual({q[0] for q in rows}, {a, b})
        for id in (a, b):
            own = [q[1:] for q in rows if q[0] == id]; s.assertEqual({(q[0], q[1]) for q in own if q[0] in ('optional', 'hotkey', '2tone')}, {('optional', t) for t in P.T.OPTIONAL} | {('hotkey', t) for t in ('quick', 'state', 'keys')} | {('2tone', ''), ('2tone', '2tone-decode')}); s.assertEqual([sum(q[0] == k for q in own) for k in ('gpsroam', '5tone', 'dtmf', 'aprs', 'alarm', 'alias', 'friend')], [32, 16, 1, 1, 1, 1, 1]); s.assertEqual(len({P.key(q) for q in own}), len(own))
        rec = f'records/{a}.json'; rec2 = f'records-2/{b}.json'; old = {f: w.get(f) for f in (rec, rec2, f'records/{b}.json')}; one = json.loads(old[rec])['first_pictures'][5]['picture']; two = json.loads(old[rec2])['first_pictures'][7]['picture']; png = s.picture()
        def refused(how, says):
            how(); code, said = run('test', d, tsv); s.assertEqual(code, 1, says); s.assertRegex(said, says); w.put('windows.tsv', good); [w.put(f, t) for f, t in old.items()]; w.put(f'pictures/{one}', png, 'wb'); w.put(f'pictures-2/{two}', png, 'wb')
        def edit(f, how): r = json.loads(old[f]); how(r); w.put(f, json.dumps(r))
        for f, p in ((rec, f'pictures/{one}'), (rec2, f'pictures-2/{two}')):
            refused(lambda: edit(f, lambda r: r['first_pictures'].pop(5)), 'no first picture of'); refused(lambda: edit(f, lambda r: r['first_pictures'].append(dict(r['first_pictures'][5]))), '2 pictures of'); refused(lambda: edit(f, lambda r: r['first_pictures'].append(dict(r['first_pictures'][5], window='channel', tab='', row=3999, no=None, lines=None))), 'does not want'); refused(lambda: edit(f, lambda r: r['first_pictures'][5].update(after='key')), 'not allowed'); refused(lambda: edit(f, lambda r: r['first_pictures'][5].pop('after')), 'not allowed')
            refused(lambda: w.drop(p), 'is missing'); refused(lambda: w.put(p, png + b'x', 'wb'), 'another SHA-256'); refused(lambda: edit(f, lambda r: r['wanted'].pop()), 'the runner had another list'); blank = s.picture(True)
            def white(): w.put(p, blank, 'wb'); edit(f, lambda r: [q.update(sha256=hashlib.sha256(blank).hexdigest()) for q in r['first_pictures'] if q['picture'] == p.split('/', 1)[1]])
            refused(white, 'is white')
            def no_picture(): w.put(p, b'x', 'wb'); edit(f, lambda r: [q.update(sha256=hashlib.sha256(b'x').hexdigest()) for q in r['first_pictures'] if q['picture'] == p.split('/', 1)[1]])
            refused(no_picture, 'can not be read')
        lines = good.splitlines(True); refused(lambda: w.put('windows.tsv', ''.join(lines[:-1])), 'not on the list'); refused(lambda: w.put('windows.tsv', good + '\t'.join([a, 'channel', '', '3999', '', '', 'x']) + '\n'), 'only on the list'); refused(lambda: w.put('windows.tsv', ''.join([lines[0], lines[2], lines[1], *lines[3:]])), 'another order')
        s.assertEqual(run('test', d, tsv)[0], 0); w.drop(rec2); s.assertRegex(run('test', d, tsv)[1], 'other samples'); w.put(rec2, old[rec2]); w.put('windows.tsv', 'sample\n'); s.assertEqual(run('test', d, tsv)[0], 2); w.put('windows.tsv', good); w.put(rec, '{'); s.assertEqual([run('test', d, tsv)[0], run('list', d, tsv)[0]], [2, 2]); w.put(rec, old[rec]); w.drop(f'exports/{a}'); s.assertEqual(run('list', d, tsv)[0], 2); s.assertEqual([run()[0], run('list', d)[0], run('test', d, tsv, '--open')[0], run('list', d + '/none', tsv)[0]], [2] * 4)
    def test_first_pictures_open(s):
        """with --open the list of an older sample names the pictures that there are, whatever older records call the first page, the front tab and the first record; the others are empty"""
        xs = s.few('older', 'random-01'); d, w = s.folder(xs); f = f'records/{xs[0]["id"]}.json'; r = json.loads(w.get(f)); [r.pop(k) for k in ('steps_taken', 'wanted')]; gone = r['first_pictures'].pop(3)
        for p in r['first_pictures']:
            if p['tab'] in ('GPS/Ranging', 'keys'): p['tab'] = ''
            if p['window'] == '5tone' and p['no'] == '0': p['no'] = None
            if p['lines'] and p['lines'].startswith('1-'): p['lines'] = None
            elif p['lines']: p['lines'] = [int(k) for k in p['lines'].split('-')]
            p['row'] = int(p['row'])
        w.put(f, json.dumps(r))
        with contextlib.redirect_stdout(io.StringIO()) as out: s.assertEqual(P.main(['x', 'list', d, d + '/o.tsv', '--open']), 0)
        s.assertIn(', 1 of them not there', out.getvalue()); rows = [l.split('\t') for l in w.get('o.tsv').splitlines()]; s.assertEqual(rows[0][-1], 'picture'); s.assertEqual([tuple(q[1:6]) for q in rows[1:] if not q[7]], [(gone['window'], gone['tab'], gone['row'], gone['no'] or '', gone['lines'] or '')])
    # ---- the maker, with a stand-in for the CPS
    def stand_in(s, number=1, changes=None, empty=(), lost=(), deaf=(), white=False):
        """a maker whose CPS only writes down what is done to it. changes: the window after which the file is another; empty: boxes without a text; deaf: empty ones that take no focus; lost: boxes whose text the clipboard doesn't give"""
        M = importlib.import_module(N + 'make'); C, L = M.C, M.W; d = tempfile.mkdtemp(); s.addCleanup(shutil.rmtree, d); [os.makedirs(f'{d}/{q}') for q in ('pictures', 'samples', 'work', 'exports/x')]; done = []; png = s.picture(white=white); now = dict(file='second', window=None, clip=None, box=None, focus=None)
        slash = lambda p, *a, **k: builtins.open(str(p).replace('\\', '/'), *a, **k); pic = P.F.Picture(4, 1, b'\0' * 3 + b'\xff' * 9); blank = P.F.Picture(4, 1, b'\xff' * 12); cursor = P.F.Picture(4, 1, b'\xff' * 9 + b'\0' * 3); keep = [(M, 'open', None), (M, 'png', M.png), (M, 'time', M.time), (C, 'press', C.press), (C, 'clipboard', C.clipboard), (L, 'rect', getattr(L, 'rect', None)), (L, 'grab', getattr(L, 'grab', None)), (L, 'text', getattr(L, 'text', None)), (Q, 'time', Q.time)]
        s.addCleanup(lambda: [setattr(o, k, v) if v is not None else o.__dict__.pop(k, None) for o, k, v in keep]); M.open = slash; M.png = lambda p: png; M.time = Q.time = types.SimpleNamespace(sleep=lambda n: None, time=time.time); L.rect = lambda w: (0, 0, 1, 1); L.grab = lambda *a: (1, 1, b'\0\0\0'); L.text = lambda w: 'a title'
        def press(*k, times=1):
            done.append(('KEY', *k))
            if k == ('ctrl', 'c') and now['focus'] and now['focus'] not in empty: now['clip'] = None if now['focus'] in lost else f'text of {now["focus"]}'
        def opened(window, row=1): now.update(window=window, focus=None); done.append(('open', window, row)); return 1
        def shut():
            if changes == now['window'] and now['file'] == 'second': now['file'] = 'another'
            done.append(('shut',)); return True
        def labels(w, name): return {l: ('text', 0, 0, 1, 1, l) for c in (P.T.OPTIONAL.get(name) or P.T.WINDOWS[name]).values() for l in c.values() if P.V.TEXTS.get(name, {}).get(l)} | {'Color Code': ('combo', 0, 0, 1, 1, 'Color Code')}
        def at(w, *xy): done.append(('click', *xy)); now['focus'] = None if now['box'] in deaf else now['box']
        def crop(w, f): now['box'] = f[5]; return pic if f[5] not in empty else cursor if now['focus'] == f[5] else blank
        def save(p): done.append(('save',)); open(f'{d}/{p}'.replace('\\', '/') if not p.startswith(d) else p.replace('\\', '/'), 'w').write(now['file'])
        C.press = press; C.clipboard = lambda clear=False: now['clip']
        m = Q.maker_of(M.Maker, M, {'x': number}).__new__(type('Made', (Q.maker_of(M.Maker, M, {'x': number}),), {})); m.out, m.tmp, m.at_once, m.want, m.pictures, m.log = d, d + '/work', True, None, [], []; m.word = lambda: (done.append(('word',)), now.update(clip=Q.WORD)); m.fresh = lambda: done.append(('fresh',))
        m.c = types.SimpleNamespace(open=opened, shut=shut, at=at, tab=lambda w, t: done.append(('tab', t)), put=lambda w, n, l, v: done.append(('record', v[0])), still=lambda take: (done.append(('PICTURE',)), take())[1], labels=labels, crop=crop, greyed=lambda w, f: f[5] == 'Remarks', picture=lambda w: pic, save=save, load=lambda p: (done.append(('load',)), now.update(file='second')), reach=lambda w, g, line, bottom, col=None: (done.append(('further',)), (g['y'], line))[1], person=lambda n: opened('digital', n), free=lambda: done.append(('free',)))
        with open(d + '/work/again.rdt', 'w') as f: f.write('second')
        return m, done, d
    def made(s, x, **k):
        """the looks at one finished sample"""
        m, done, d = s.stand_in(number=x['number'], **k); m.log = [dict(step=st) for st in x['steps']]
        for e, rows in F.exported(x).items():
            with open(f'{d}/exports/x/{e}.CSV', 'w', encoding='cp1252', newline='') as f: csv.writer(f).writerows(rows)
        err = None
        try: m.open_more('x', d + '\\exports\\x')
        except Q.Failed as e: err = str(e)
        return m, done, err
    def boxes(s, copied): return sorted((q['window'], q['tab'], q['field']) for q in copied if q['window'] in ('optional', 'aprs', 'dtmf', 'alarm'))
    def test_maker(s):
        """a finished sample: every window on the list and no other, each picture at once, before any key or click but the one that brings its tab, record or page; only then the texts are copied, each with the script's own word on the clipboard before; no window is closed with OK; an even number goes through the windows backwards; and the third save comes last"""
        orders = []
        for x in s.few('maker', 'edited-03', 'edited-04'):
            m, done, err = s.made(x); s.assertIsNone(err); s.assertEqual(m.wanted, P.wanted(dict(steps=[dict(step=st) for st in x['steps']]), F.exported(x))); s.assertEqual(P.pictures(dict(first_pictures=m.pictures), m.wanted, m.out + '/pictures'), []); s.assertEqual(sorted(map(P.key_of, m.pictures)), sorted(map(P.key, m.wanted))); s.assertEqual(done[-1], ('save',)); s.assertEqual(m.saves, [m.saves[0]] * 2)
            i = 0; turns = []                                  # each window by itself
            while ('open', *done[i][1:]) == done[i] if i < len(done) - 1 else False: j = done.index(('shut',), i); turns.append(done[i:j]); i = j + 1
            s.assertEqual(i, len(done) - 1); s.assertTrue(all(('PICTURE',) in q for q in turns))
            for q in turns:
                s.assertEqual(q[1], ('PICTURE',), q[:3]); n = max(k for k, a in enumerate(q) if a == ('PICTURE',)); s.assertNotIn(('word',), q[:n]); s.assertNotIn(('KEY', 'ctrl', 'c'), q[:n])
                for k, a in enumerate(q[:n + 1]):
                    if a[0] in ('tab', 'record', 'further'): s.assertIn(('PICTURE',), q[k + 1:k + 2], (q[0], a))
            for k, a in enumerate(done):
                if a == ('KEY', 'ctrl', 'c'): s.assertEqual([b for b in done[:k] if b in (('word',), ('KEY', 'ctrl', 'c'))][-1], ('word',))
            s.assertFalse(any(a == ('KEY', 'enter') for a in done)); orders.append([q[0][1] for q in turns]); s.assertTrue(all(isinstance(p.get('sha256'), str) and (p['tab'] or p['window'] not in Q.FRONT) for p in m.pictures)); s.assertEqual({p['after'] for p in m.pictures}, set(P.AFTER)); s.assertEqual([p['lines'] for p in m.pictures if p['tab'] == 'state'], [[1, 24], [9, 32]])
            s.assertEqual(len({(q['window'], q['tab'], q['row'], q['no'], q['field']) for q in m.copied}), len(m.copied)); s.assertEqual(sum(q['field'] == 'Radius' for q in m.copied), 32); s.assertEqual([q['no'] for q in m.copied if q['field'] == 'Information ID'], list(range(16))); s.assertEqual([q['no'] for q in m.copied if q['field'] == 'Self ID'], [0]); s.assertEqual({q['text'] for q in m.copied if q['field'] == 'APRS Map Icon'}, {'text of APRS Map Icon'}); s.assertFalse(any(q['field'] in ('Color Code', 'Remarks') or 'search' in q['field'] for q in m.copied)); s.assertFalse(any(q['window'] == '2tone' for q in m.copied)); s.assertEqual(s.boxes(m.copied), s.boxes([dict(window=w, tab=t, row=1, field=l) for w, t in [('optional', t) for t in P.T.OPTIONAL] + [('aprs', ''), ('dtmf', ''), ('alarm', '')] for l in Q.typed(w, t) if P.V.TEXTS.get(t or w, {}).get(l)]))
        s.assertEqual([orders[0][0], orders[1][-1]], ['optional', 'optional']); s.assertGreater(orders[0].index('gpsroam'), orders[0].index('optional')); s.assertLess(orders[1].index('gpsroam'), orders[1].index('optional'))
    def test_maker_copies(s):
        """an empty box gives nothing, also one that can't be used, in which no key is pressed; a clipboard that gives no text is tried three times, and then the sample has failed"""
        x = s.few('copies', 'edited-03')[0]; m, done, err = s.made(x, empty=('APRS Map Icon', 'TOCALL'), deaf=('TOCALL',)); s.assertIsNone(err); own = {q['field']: q for q in m.copied if q['window'] == 'aprs'}; s.assertEqual([own[l].get('nothing') for l in ('APRS Map Icon', 'TOCALL', 'Your Call Sign')], [True, True, None]); s.assertNotIn('text', own['TOCALL'])
        i = done.index(('open', 'aprs', 1)); part = done[i:done.index(('shut',), i)]; s.assertEqual(sum(a == ('KEY', 'ctrl', 'c') for a in part), len(own) - 1); m, done, err = s.made(x, lost=('Your Call Sign',)); s.assertEqual(err, 'a box could not be copied: aprs, Your Call Sign'); i = done.index(('open', 'aprs', 1)); last = [k for k, a in enumerate(done) if a == ('KEY', 'ctrl', 'c')][-3:]; s.assertTrue(all(done[k - 4][0] == 'word' or ('word',) in done[k - 5:k] for k in last))
    def test_maker_third_save(s):
        """a third save that is another file: the sample has failed, and the first window after which it is so is named, without a value"""
        x = s.few('third', 'edited-03')[0]
        for window in ('dtmf', 'zone'):
            m, done, err = s.made(x, changes=window); s.assertEqual(err, f'the third save is another file: after {window}'); i = done.index(('load',)); s.assertEqual(done[i - 1], ('fresh',)); s.assertEqual(done[i + 1], ('save',)); s.assertNotIn(('PICTURE',), done[i:]); s.assertEqual([done[k - 1] for k in range(i + 2, len(done)) if done[k] == ('save',)], [('shut',)] * (done[i + 2:].count(('save',)))); s.assertTrue(m.pictures); s.assertTrue(m.at_once)
    def test_maker_record(s):
        """what the record of a finished sample says of its steps, and when a box didn't show what was chosen"""
        log = [dict(step=['a']), dict(step=['b'], refused='no'), dict(step=['c'], passed_over=[['DMR MODE', 'offers 2 choices'], 'Name'])]; t = Q.taken(log); s.assertEqual(t, [dict(taken=True), dict(taken=False), dict(taken=True, passed=[['DMR MODE', 'offers 2 choices'], 'Name'])]); s.assertEqual(Q.digest_of(t), Q.digest_of(json.loads(json.dumps(t)))); s.assertNotEqual(Q.digest_of(t), Q.digest_of(t[:2])); q = dict(window='zone', field='A Channel', meant='ABA', shown='ABA'); bad = lambda **k: Q.wrong_choice(dict(chosen=[q, {**q, **k}]))
        s.assertEqual([bad(), bad(shown='X or ABA'), bad(field='Contact', shown=None)], [None] * 3); s.assertEqual([bad(shown=None), bad(shown=''), bad(shown='ABAB'), bad(meant='7', shown='17')], ['zone, A Channel'] * 4); n = Q.readable([{'at': 3, 'is': '14'}, {'at': 1, 'is': 'ABA'}, 'x']); s.assertTrue(n[0]['is'].isupper()); s.assertEqual(json.dumps(n), json.dumps([{'at': 3, 'is': '14'}, {'at': 1, 'is': 'ABA'}, 'x']))
    def test_jobs(s):
        """the jobs of a round, a reserve and a try: the samples that each build makes, only names that the set has, both runners or the one that is asked for; and no set that the plan doesn't know"""
        keep = F.samples; s.addCleanup(setattr, F, 'samples', keep); xs = s.drawn('a')[0]; F.samples = lambda name: xs; names = {b: [x['id'] for x in F.made_by(xs, b)] for b in G.BUILDS}
        js = Q.jobs('# a round\nrehearsal4-1 main 3\n\nrehearsal4-1 second 2\n'); s.assertEqual(len(js), 10); s.assertEqual([j['name'] for j in js[:2] + js[-1:]], ['rehearsal4-1-main-all-00-1of3-forward', 'rehearsal4-1-main-all-01-1of3-backward', 'rehearsal4-1-second-all-09-2of2-backward']); s.assertEqual([j['ids'].split(',') for j in (js[0], js[-1])], [names['main'], names['second']]); s.assertTrue(all(j['keep'] is True and j['set'] == 'rehearsal4-1' for j in js)); s.assertEqual({(j['part'], j['order']) for j in js if j['build'] == 'main'}, {(f'{i}/3', o) for i in range(3) for o in ('forward', 'backward')})
        one = names['control'][0]; js = Q.jobs(f'held-back-4 control 1 {one} backward'); s.assertEqual([(j['name'], j['ids'], j['order']) for j in js], [('held-back-4-control-again-00-1of1-backward', one, 'backward')]); js = Q.jobs('try4 second 1 edited-01,asked4-a7-f'); s.assertEqual([(j['ids'], j['keep']) for j in js], [('try4-edited-01,try4-asked4-a7-f', False)] * 2)
        other = next(n for n in names['main'] if n not in names['control'])
        for bad in ('', 'rehearsal4-1 third 1', 'rehearsal3 main 1', 'rehearsal4-0 main 1', 'try4 main 1', 'try4 main 1 nobody', f'rehearsal4-1 control 1 {other}', f'rehearsal4-1 main 1 {one},{one}', 'rehearsal4-1 main 0', 'rehearsal4-1 main 1\nrehearsal4-2 main 1', f'rehearsal4-1 main 1 {one} forward backward'): s.assertRaises((ValueError, KeyError), Q.jobs, bad)
        ts = Q.samples('try4', ['edited-01', 'try4-asked4-a7-f']); s.assertEqual([(x['id'], x['number']) for x in ts], [('try4-edited-01', 1), ('try4-asked4-a7-f', 2)]); s.assertFalse(any(st[0] == 'then' for x in ts for st in x['steps']))
    def test_compare(s):
        """a round from the public tables of its jobs: the same on both runners or not, failed on one, missing; what is made later comes beside it; other steps taken by another build are no error, the same steps and another file are one; and a window that changed the file of two samples is named"""
        D = importlib.import_module(N + 'compare'); d = tempfile.mkdtemp(); s.addCleanup(shutil.rmtree, d); w = World(d); there = {'hashes', 'contents', 'archives'}
        def job(set_, build, order, lines, again='all', n=[0]):
            n[0] += 1; f = f'found/public-{set_}-{build}-{again}-{n[0]:02}-1of1-{order}'; w.table(f'{f}/{set_}.tsv', 'sample sha256 saved_again steps attempt said build', *([k, sha(v) if v != 'failed' else v, 'same', sha(st), 1, said, build] for k, v, st, said in lines)); w.table(f'{f}/contents.tsv', 'sample order file sha256', *([k, order, f'samples/{k}.rdt', sha(v)] for k, v, _, _ in lines if v != 'failed')); w.table(f'{f}/archives.tsv', 'archive order sha256 bytes', [f'samples-{n[0]}', order, sha(n[0]), 5])
        def run(here='here'):
            os.makedirs(f'{d}/{here}', exist_ok=True)
            with contextlib.redirect_stdout(io.StringIO()) as out: code = D.round_(d + '/found', d + '/tables', f'{d}/{here}')
            shutil.rmtree(d + '/found'); return code, out.getvalue()
        def lines(kind, b='main'): return O.rows(f'{d}/tables/{N}{kind}-r-{b}.tsv', ['sha256'])
        good = [('a', 1, 's', ''), ('b', 2, 't', '')]; [job('r', 'main', o, good) for o in D.RUNNERS]; [job('r', 'second', o, [('a', 1, 's', ''), ('b', 9, 'u', '')]) for o in D.RUNNERS]; code, said = run(); s.assertEqual(code, 0, said); s.assertIn('other steps taken: b, main and second', said); s.assertEqual([(r['sample'], r['sha256'], r['result'], r['steps']) for r in lines('hashes')], [('a', sha(1), 'same', sha('s')), ('b', sha(2), 'same', sha('t'))]); s.assertEqual([len(lines('contents')), len(lines('archives'))], [4, 2]); s.assertEqual(set(r['order'] for r in lines('contents')), set(D.RUNNERS))
        [job('r', 'main', o, good) for o in D.RUNNERS]; [job('r', 'control', o, [('a', 7, 's', '')]) for o in D.RUNNERS]; code, said = run(); s.assertEqual(code, 1); s.assertIn('a: main and control took the same steps and made another file', said); third = 'the third save is another file: after dtmf'
        job('r', 'main', 'forward', good); job('r', 'main', 'backward', [('a', 1, 's', third), ('b', 'failed', '', third + '; Stop')]); code, said = run(); s.assertEqual(code, 1); s.assertIn('b, main: failed', said); s.assertEqual([r['result'] for r in lines('hashes')], ['same', 'failed']); shutil.copytree(d + '/tables', d + '/second')
        job('r', 'main', 'backward', [('b', 2, 't', '')], 'again'); code, said = run('second'); s.assertEqual(code, 0, said); r = lines('hashes'); s.assertEqual([(q['sample'], q['result'], q['forward'] == q['backward'] == q['sha256']) for q in r], [('a', 'same', True), ('b', 'same', True)]); s.assertIn('after dtmf', r[1]['said']); s.assertEqual([len(lines('contents')), len(lines('archives'))], [4, 3])
        for what, says in (([('b', 3, 't', '')], 'b, main: differs'), ([('b', 2, 'x', '')], 'b, main: differs'), ([('a', 5, 's', '')], 'a: backward made another file than before')): job('r', 'main', 'backward', what, 'again'); code, said = run('second'); s.assertEqual(code, 1); s.assertIn(says, said)
        job('r', 'main', 'forward', good); code, said = run(); s.assertEqual(code, 1); s.assertIn('a, main: missing', said); job('r', 'main', 'forward', good); job('r', 'main', 'forward', [('a', 4, 's', '')]); s.assertIn('two jobs of one runner', run()[1]); os.makedirs(d + '/found/public-x'); code, said = run(); s.assertEqual(code, 1); s.assertIn('nobody asked', said); os.makedirs(d + '/found'); s.assertEqual(run()[0], 1)
        with contextlib.redirect_stdout(io.StringIO()) as out: s.assertEqual([D.windows('r', d + '/second'), D.windows('q', d + '/second')], [1, 2])
        s.assertIn('dtmf: a, b', out.getvalue()); w.change(f'second/{N}hashes-r-main.tsv', third, 'x')
        with contextlib.redirect_stdout(io.StringIO()): s.assertEqual(D.windows('r', d + '/second'), 0)
    def test_maker_run(s):
        """the samples of a job: one that fails is made again, one that fails twice is in the public table with the words for it, and nothing that is public has a text or number of a sample"""
        M = importlib.import_module(N + 'make'); d = tempfile.mkdtemp(); s.addCleanup(shutil.rmtree, d); [os.makedirs(f'{d}/{q}') for q in ('samples', 'records', 'exports', 'pictures', 'table', 'failed', 'look')]; xs = s.few('run', 'random-01', 'edited-02', 'edited-03'); xs = [dict(x, number=i) for i, x in enumerate(xs, 1)]; turns = []
        class Made:
            def __init__(m, exe, out): m.bases, m.c, m.log = {}, None, [['x']]
            def start(m): m.c = types.SimpleNamespace(close=lambda: None)
            def base(m, b, steps): builtins.open(f'{d}/b.rdt', 'w').write('b'); m.bases[b] = (f'{d}/b.rdt', dict(sha256=sha('b'), size=1), [])
            def sample(m, x, steps):
                turns.append(x['id']); n = turns.count(x['id']); k = x['number']
                with builtins.open(f'{d}/samples/{x["id"]}.rdt', 'w') as f: f.write(x['id'])
                with builtins.open(f'{d}/pictures/{x["id"]}-first-001.png', 'w') as f: f.write('p')
                if k == 2 and n == 1: raise Q.Failed('the third save is another file: after dtmf')
                if k == 3 and n == 1: raise M.C.Stop('A SECRET TEXT')
                return dict(id=x['id'], sha256=sha(x['id']), saved_again_same=True, steps_taken=[dict(taken=True)], seconds=[1, 2], first_pictures=[1], copied=[], chosen=[dict(window='zone', field='A Channel', meant='SECRET', shown='OTHER')] if k == 3 else [])
        old = {(o, k): o.__dict__.get(k) for o, k in ((M, 'Maker'), (M, 'open'), (M.C, 'screen'), (M.W, 'shot'), (M, 'shutil'))}; s.addCleanup(lambda: [setattr(o, k, v) if v is not None else o.__dict__.pop(k, None) for (o, k), v in old.items()]); fix = lambda p: str(p).replace('\\', '/'); M.Maker = Made; M.C.screen = lambda *a: 0; M.W.shot = lambda p: None; M.shutil = types.SimpleNamespace(copy=lambda a, b: shutil.copy(a, fix(b)), move=lambda a, b: shutil.move(fix(a), fix(b))); Q.open = lambda p, *a, **k: builtins.open(fix(p), *a, **k); s.addCleanup(lambda: Q.__dict__.pop('open', None))
        with contextlib.redirect_stdout(io.StringIO()) as out: code = Q.run(M, 'exe', dict(build='main'), d, 'rehearsal4-1', 'main', xs, '0/1', 'forward')
        s.assertEqual(code, 1); t = O.rows(f'{d}/table/rehearsal4-1.tsv', Q.HEAD); a, b, c = (x['id'] for x in xs); s.assertEqual([(r['sample'], r['sha256'], r['attempt'], r['said'], r['order']) for r in t], [(a, sha(a), '1', '', 'forward'), (b, sha(b), '2', 'the third save is another file: after dtmf', 'forward'), (c, 'failed', '2', 'Stop; a box did not show what was chosen in it: zone, A Channel', 'forward'), ('baseline-new', sha('b'), '1', '', 'forward')]); s.assertEqual(turns, [a, b, b, c, c])
        q = O.rows(f'{d}/table/contents.tsv', ['sample', 'order', 'file', 'sha256']); s.assertEqual([(r['sample'], r['file']) for r in q], [(n, f) for n in (a, b) for f in (f'samples/{n}.rdt', f'records/{n}.json', f'pictures/{n}-first-001.png')]); s.assertEqual(q[0]['sha256'], sha(a)); public = out.getvalue() + ''.join(builtins.open(f'{d}/table/{f}').read() for f in os.listdir(d + '/table')); s.assertNotIn('SECRET', public); s.assertFalse(any(m in public for x in xs for m in F.marks(x['steps']) - F.constants() if re.search('[A-Z]{4}', m)))
        s.assertEqual([sorted(f for f in os.listdir(f'{d}/{k}') if c in f) for k in ('samples', 'records', 'pictures')], [[]] * 3); s.assertTrue(os.path.exists(f'{d}/failed/{c}-2-{c}.json')); s.assertRaises(M.C.Stop, Q.run, M, 'exe', dict(build='second'), d, 'rehearsal4-1', 'main', xs, '0/1', 'forward')
        with builtins.open(d + '/x.cms', 'w') as f: f.write('c')
        Q.archive(['x', d, d + '/x.cms', 'backward']); s.assertEqual(O.rows(d + '/archives.tsv', ['archive', 'order', 'sha256', 'bytes']), [dict(archive='x.cms', order='backward', sha256=sha('c'), bytes='1')])
    def test_workflow(s):
        """the workflow keeps to the rules: only this branch and a list of paths, no more than eleven machines, the actions that are allowed, only what may stand in an expression; the files of a try aren't kept, and what failed in the set isn't shown to anybody"""
        with open(f'{HERE}/.github/workflows/{N}fourth.yml', encoding='utf-8') as f: t = f.read()
        s.assertIn("branches: [evidence/anytone-rdt-d578uv-more-samples]\n    paths: [anytone-rdt-d578uv-fourth-run.txt]\n", t); s.assertIn('\npermissions:\n  contents: read\njobs:', t); s.assertEqual([int(n) <= 11 for n in re.findall(r'max-parallel: (\d+)', t)], [True]); s.assertEqual(set(re.findall(r'runs-on: (\S+)', t)), {'windows-2025', 'ubuntu-24.04'}); s.assertEqual(t.count('runs-on:'), len(re.findall(r'^    timeout-minutes:', t, re.M))); s.assertNotRegex(t, r'secrets|(^|\s)[&*!][A-Za-z]|pull_request|schedule|workflow_dispatch')
        s.assertLessEqual(set(re.findall(r'uses: (\S+)', t)), {'actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1', 'actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9', 'actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333', 'actions/attest-build-provenance@4d101475d8b20a2381f78447822ac1eab6504dd8'}); s.assertTrue(all(re.match(r'(matrix|needs|steps|runner|env|strategy)\.|fromJSON\(needs\.', e.strip()) for e in re.findall(r'\$\{\{(.*?)\}\}', t))); s.assertEqual(t.count('retention-days: 5'), t.count('actions/upload-artifact'))
        up = [q for q in re.split(r'\n      - ', t) if 'name: samples-' in q]; s.assertEqual(len(up), 1); s.assertIn('if: always() && matrix.keep\n', up[0]); s.assertIn("if('${{ matrix.set }}' -ne 'held-back-4' -and (Test-Path \"$made\\failed\"))", t); s.assertIn("'${{ matrix.keep }}' -eq 'true'", t); s.assertNotIn(N + 'late', t)
def all_at_once(names):
    """each test in a process of its own, four at a time; what a failed one said is printed"""
    from concurrent.futures import ThreadPoolExecutor
    first = ('apart', 'wishes', 'fourth', 'gate', 'maker'); names = sorted(names, key=lambda n: next((i for i, f in enumerate(first) if f in n), 9))      # the long ones first
    with tempfile.TemporaryDirectory() as d, ThreadPoolExecutor(4) as pool: one = lambda n: subprocess.run([sys.executable, '-B', os.path.abspath(__file__), '--one', n], capture_output=True, text=True, env={**os.environ, 'DRAWN': d}); first_ = [one(n) for n in names[:1]]; got = first_ + list(pool.map(one, names[1:]))
    slow = sorted(((float(m[1]), n) for n, r in zip(names, got) if (m := re.search(r'Ran 1 test in ([\d.]+)s', r.stderr))), reverse=True)[:3]; bad = [(n, r) for n, r in zip(names, got) if r.returncode or 'Ran 1 test' not in r.stderr]; print(''.join(f'{n}\n{r.stdout}{r.stderr}\n' for n, r in bad) + f'{len(names)} tests, {len(bad)} failed; the slowest: ' + ', '.join(f'{n} {k:.0f} s' for k, n in slow)); return 1 if bad or not names else 0
if __name__ == '__main__':
    if sys.argv[1:2] == ['--one']: unittest.main(argv=[sys.argv[0], 'Test.' + sys.argv[2]], warnings='ignore')
    names = unittest.TestLoader().getTestCaseNames(Test); none = [a for a in sys.argv[1:] if not any(a in n for n in names)]      # a word that fits no test would be a test that is always good
    sys.exit('no test has the name ' + ', '.join(none) if none else all_at_once([n for n in names if not sys.argv[1:] or any(a in n for a in sys.argv[1:])]))
