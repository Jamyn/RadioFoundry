# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Tests of the scripts of plan 4. They need no CPS and no sample: everything they read is a stand-in that they write themselves.
python3 -B anytone-rdt-d578uv-test-4.py [<part of a name> ...]"""
import contextlib, copy, csv, hashlib, importlib, io, json, os, re, shutil, subprocess, sys, tempfile, unittest, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); N = 'anytone-rdt-d578uv-'
O, W, G, F, P = (importlib.import_module(N + m) for m in ('open-sets', 'files-4', 'gate-4', 'fourth', 'first-pictures'))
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
        s.put(N + 'work-4.tsv', 'work\twho\tfile\tsha256\ttime\n' + ''.join(f'{w}\treader\t{G.PLAN}\t{sha(PLAN)}\t2027\n' for w in G.WORK)); s.put('table-open/main/numbers.tsv', 'what\tnumber\nother late pictures\t0\n'); s.commit()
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
        s.up_to('lock'); run = lambda *a: subprocess.run([sys.executable, '-B', f'{N}gate-4.py', *a], cwd=s.w.d, capture_output=True, text=True); r = run('lock'); s.assertEqual(r.returncode, 0, r.stdout + r.stderr); s.w.drop(G.PLAN); r = run('lock'); s.assertEqual(r.returncode, 1); s.assertIn('lock held-back-4: NO, 2 of 9 lines', r.stdout)
        for a in ([], ['x'], ['lock', 'rehearsal4-1'], ['rehearsal'], ['table', 'x'], ['set', 'held-back-4'], ['open', 'rehearsal4-0']): s.assertEqual(run(*a).returncode, 2, a)
        r = run('set'); s.assertEqual(r.returncode, 1); s.assertIn('no round has begun', r.stdout)
    def test_open_sets(s):
        """what is wrong with the list, and with a run of the check over it; a run with one table taken out has to stop"""
        s.up_to('lock'); cs = [f'{s.w.d}/check-open/{b}' for b in ('main', 'second')]; s.assertEqual(O.listed(s.w.d), []); s.assertEqual(O.compare(cs, s.w.d), ([], {'hashes-open-main_second': 1})); M = 'check-open/main/files.tsv'
        for f, said in ((less(N + 'open-sets.tsv', 'zonebox'), 'hashes-zonebox-main is on the branch and not in the list'), (drop(N + 'hashes-zonebox-main.tsv'), 'is in the list and not on the branch'), (more(N + 'hashes-zonebox-main.tsv', f'a\t{sha(1)}\tsame\n'), 'another number of samples'), (line(N + 'hashes-zonebox-main.tsv', 'random-13x', sha256=sha(2)), 'another SHA-256'),
                        (line(N + 'hashes-zonebox-main.tsv', 'random-13x', result='other'), 'has the result other'), (lambda w: more(N + 'open-sets.tsv', w.get(N + 'open-sets.tsv').splitlines(True)[-1])(w), 'more than once'), (lambda w: (w.hashes('held-back-4', 'main', ['a']), O.add(w.d, ['hashes-held-back-4-main'])), 'belongs to the fourth set'), (line(N + 'late-pictures.tsv', 'random-13', channel='2'), 'late pictures is not the one'),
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
        seed = lambda kind, n, which=None: f'only a test, {word}, {kind}, {n}, {which or again.get((kind, n), 1)}'; return F.set_of('throwaway', seed, longs), seed, longs
    def test_fourth(s):
        """three throw-away sets have what the plan wants; the same seed gives the same samples and another one others; and each wish of the plan is noticed when it isn't met"""
        sets = [s.drawn(w)[0] for w in 'abc']
        for xs in sets: s.assertEqual(F.wrong(xs), [])
        xs = sets[0]; s.assertEqual(s.drawn('a')[0], xs); s.assertFalse(any(x['steps'] == y['steps'] for x, y in zip(xs, sets[1]))); s.assertEqual([len(F.made_by(xs, b)) for b in G.BUILDS], [G.COUNT[b] for b in G.BUILDS])
        ed = lambda q: [x for x in q if '-edited-' in x['id']]; ra = lambda q: [x for x in q if '-random-' in x['id']]; import_ = lambda x: next(st[1] for st in x['steps'] if st[0] == 'import')
        def change(how, says):
            q = copy.deepcopy(xs); how(q); bad = F.wrong(q); s.assertTrue(any(re.search(says, t) for t in bad), (says, bad[:5]))
        def without(q, test): [x.__setitem__('steps', [st for st in x['steps'] if not test(st)]) for x in q]
        change(lambda q: q.pop(), 'main: not'); change(lambda q: [x['situations'].pop('7', 0) for x in q], 'situation 7 in 0 samples'); change(lambda q: [x['situations'].pop('12', 0) for x in F.made_by(q, 'second')], 'second: situation 12 in 0')
        change(lambda q: without(q, lambda st: st[0] == 'set' and ['Distance Unit', 'Inch System'] in st[4]), 'Inch System in 0'); change(lambda q: without(q, lambda st: st[:3] == ['set', 'channel', ''] and st[3] == F.R.VFO[0]), 'VFO A and VFO B'); change(lambda q: [st[4].remove(['Reverse', True]) for x in q for st in x['steps'] if st[:2] == ['set', 'channel'] and ['Reverse', True] in st[4]], 'Reverse in both VFOs in 0')
        change(lambda q: import_(ra(q)[0])['DTMFEncode'] if 'DTMFEncode' in import_(ra(q)[0]) else import_(ra(q)[0]).__setitem__('DTMFEncode', [['1', '1']]), 'codes of DTMF'); change(lambda q: import_(ra(q)[0])['ContactTalkGroups'][0].__setitem__(1, '9'), 'number from 1 to 10000'); change(lambda q: import_(ra(q)[0])['AMAir'][0].__setitem__(1, '118.12345'), 'fifth decimal'); change(lambda q: import_(ra(q)[0])['Zone'][0].__setitem__(2, ''), 'without members in Zone')
        change(lambda q: [import_(ra(q)[0])['Channel'][i].__setitem__(1, 'TWICE') for i in (0, 1)], 'a name twice in Channel'); change(lambda q: ed(q)[0]['steps'].append(['import', {}]), 'of which a channel has a number'); change(lambda q: without(ed(q)[:1], lambda st: st[:2] == ['set', 'digital']) or [import_(x).__setitem__('DigitalContactList', [r for r in import_(x)['DigitalContactList'] if r[8] != 'All Call']) for x in ed(q)], 'no All Call behind a missing line')
        change(lambda q: without(ra(q)[:1], lambda st: st[:2] == ['set', 'channel'] and st[3] not in F.R.VFO), 'not four channels by hand'); change(lambda q: q[-1]['steps'][1][1]['first'].clear(), 'among the first 40'); change(lambda q: ed(q)[0]['steps'].append(['set', 'channel', '', 1, [['Channel Type', 'D-Digital'], ['Reverse', True]]]), 'closes the CPS')
    def test_fourth_apart(s):
        """no text or number of an older sample: what comes up again is found, a later seed is chosen for it, and then nothing is left; also lines of long lists"""
        older = [x for k in F.OLDER for x in F.S.samples(k)] + [x for m in F.LISTS for x in importlib.import_module(N + m).samples()]; s.assertGreater(len(older), 4000); xs, seed, longs = s.drawn('apart'); short = [x for x in older if not any(st[0] == 'long' for st in x['steps'])]
        again = F.later(seed, longs, older); s.assertTrue(again); ys = s.drawn('apart', again)[0]; s.assertEqual(F.wrong(ys), []); s.assertEqual(F.shared(ys, older), {}); bad = F.shared(xs, older); s.assertTrue(bad); s.assertLessEqual({(k.split('-')[-2], int(k[-2:])) for k in bad}, set(again)); s.assertEqual(len(F.shared(ys, short + ys[:1])), 1 + len(F.shared(ys[1:], ys[:1])))
        s.assertEqual(F.shared_long(ys, []), {}); q = copy.deepcopy(ys[-8:]); s.assertEqual(set(F.shared_long(q[:1], ys[-8:-7])), {q[0]['id']}); st = next(st for x in q for st in x['steps'] if st[0] == 'long-line' and st[2] != 'delete' and any(l == 'TG/DMR ID' for l, _ in st[2])); x = next(x for x in q if st in x['steps']); have = F.long_lines(next(k[1] for k in x['steps'] if k[0] == 'long'))[5][1]; [v.__setitem__(1, have) for v in st[2] if v[0] == 'TG/DMR ID']; s.assertEqual(set(F.shared_long(q, [])), {x['id']})
    def test_fourth_command(s):
        """the command works with the seeds of a round only, prints no value, and has the three exit codes"""
        def run(*a):
            with contextlib.redirect_stdout(io.StringIO()) as out: return F.main(['x', *a]), out.getvalue()
        xs = s.drawn('command')[0]; keep = F.samples, F.earlier; s.addCleanup(lambda: [setattr(F, k, v) for k, v in zip(('samples', 'earlier'), keep)])
        for name in ('rehearsal4-', 'rehearsal3', 'held-back-3', 'reserve4-1', '../x', 'rehearsal4-99'): s.assertEqual(run('situations', name)[0], 2)
        s.assertEqual([run()[0], run('draw', 'rehearsal4-1')[0]], [2, 2]); F.samples = lambda name: xs; s.assertEqual(run('situations', 'rehearsal4-1'), (0, '56 samples: nothing is wrong\n')); F.earlier = lambda name: []; s.assertEqual(run('apart', 'rehearsal4-1')[0], 0)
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
        xs = s.drawn('pictures')[0]; xs = [next(x for x in xs if x['id'].endswith(e)) for e in ('random-02', 'edited-07')]; d, w = s.folder(xs); tsv = d + '/windows.tsv'; a, b = (x['id'] for x in xs)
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
        xs = s.drawn('older')[0][:1]; d, w = s.folder(xs); f = f'records/{xs[0]["id"]}.json'; r = json.loads(w.get(f)); [r.pop(k) for k in ('steps_taken', 'wanted')]; gone = r['first_pictures'].pop(3)
        for p in r['first_pictures']:
            if p['tab'] in ('GPS/Ranging', 'keys'): p['tab'] = ''
            if p['window'] == '5tone' and p['no'] == '0': p['no'] = None
            if p['lines'] and p['lines'].startswith('1-'): p['lines'] = None
            elif p['lines']: p['lines'] = [int(k) for k in p['lines'].split('-')]
            p['row'] = int(p['row'])
        w.put(f, json.dumps(r))
        with contextlib.redirect_stdout(io.StringIO()) as out: s.assertEqual(P.main(['x', 'list', d, d + '/o.tsv', '--open']), 0)
        s.assertIn(', 1 of them not there', out.getvalue()); rows = [l.split('\t') for l in w.get('o.tsv').splitlines()]; s.assertEqual(rows[0][-1], 'picture'); s.assertEqual([tuple(q[1:6]) for q in rows[1:] if not q[7]], [(gone['window'], gone['tab'], gone['row'], gone['no'] or '', gone['lines'] or '')])
def all_at_once(names):
    """each test in a process of its own, four at a time; what a failed one said is printed"""
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as pool: got = list(pool.map(lambda n: subprocess.run([sys.executable, '-B', os.path.abspath(__file__), '--one', n], capture_output=True, text=True), names))
    bad = [(n, r) for n, r in zip(names, got) if r.returncode or 'Ran 1 test' not in r.stderr]; print(''.join(f'{n}\n{r.stdout}{r.stderr}\n' for n, r in bad) + f'{len(names)} tests, {len(bad)} failed'); return 1 if bad or not names else 0
if __name__ == '__main__':
    if sys.argv[1:2] == ['--one']: unittest.main(argv=[sys.argv[0], 'Test.' + sys.argv[2]])
    sys.exit(all_at_once([n for n in unittest.TestLoader().getTestCaseNames(Test) if not sys.argv[1:] or any(a in n for a in sys.argv[1:])]))
