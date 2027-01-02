# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""May the next step of plan 4 begin? gate-4.py <step> [<set>] prints each line that the plan asks for with yes or no, and ends with 0 only if every one is yes. With 1 at least one is no, with 2 there is no such step.
Steps: lock, rehearsal, set, freeze, open, table, hash, check, report. <set> is held-back-4, the fourth set, if nothing is said, or rehearsal4-<n> for the steps from rehearsal on; for the step rehearsal it is the round that is to begin.
--sets <folder> is where the exports, records, pictures and samples of the open sets are, for the tests that need them; `sets-open` beside this script if nothing is said.
It runs in the folder with the frozen files and what the steps made, reads the branch with git, and runs the scripts that the plan names. It opens no sample. What it prints is committed with the step."""
import importlib, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); O = importlib.import_module('anytone-rdt-d578uv-open-sets'); W = importlib.import_module('anytone-rdt-d578uv-files-4'); NAME, Broken, rows, digest = O.NAME, O.Broken, O.rows, O.digest
PLAN = NAME + 'plan-4.md'; SCRIPTS = NAME + 'scripts-4.tsv'; SCRIPT_HEAD = ['file', 'whose', 'step', 'what', 'test', 'command']; BRANCH = 'origin/evidence/anytone-rdt-d578uv-more-samples'; SET = 'held-back-4'
WORK = ('again', 'a', 'b', 'c', 'd', 'e', 'f', 'g'); COUNT = dict(main=56, second=23, control=23); MISSING = dict(main=2, second=1, control=1); ZERO = ('wrong: another value', 'wrong: unknown', 'wrong: missing', 'wrong: too much', 'open', 'no source'); BUILDS = O.BUILDS
STEPS = ('lock', 'rehearsal', 'set', 'freeze', 'open', 'table', 'hash', 'check', 'report'); TABLE_LINE = re.compile(r'(?<!\\)\|')
def plain(cell): return ' '.join(cell.replace('**', '').replace('`', '').split())
def rules_of(plan):
    """the lines with "rule" in the table "Windows that show something else than the export": [field, export, window, `before the lock` or nothing]"""
    i = plan.index('### Windows that show something else than the export'); part = plan[i:plan.index('\n## ', i)]; out = []
    for l in part.splitlines():
        c = [x.strip() for x in TABLE_LINE.split(l)[1:-1]]
        if len(c) == 5 and re.search(r'\*\*rules?\*\*', c[3]): out.append([plain(x) for x in c[:3]] + ['before the lock' if 'before the lock' in c[3] else ''])
    return out
def numbers(path, head=('what', 'number')):
    out = {}
    for r in rows(path, head): out[r[head[0]]] = out.get(r[head[0]], 0) + int(r[head[1]])
    return out
class Gate:
    def __init__(s, here=HERE, set_=SET, branch=BRANCH, sets=None): s.here, s.set, s.branch = here, set_, branch; s.sets = os.path.abspath(sets or f'{here}/sets-open'); s.lines = []; s.round = int(set_[11:]) if set_.startswith('rehearsal4-') else None; s.done = {}
    # what it asks
    def path(s, f): return f'{s.here}/{NAME}{f}'
    def bytes(s, f):
        with open(f'{s.here}/{f}', 'rb') as g: return g.read()
    def git(s, *a):
        r = subprocess.run(['git', *a], cwd=s.here, capture_output=True); return r.stdout if r.returncode == 0 else None
    def script(s, *a):
        """runs one of the scripts: (exit code, its last lines). SETS and WORK in a command are the folder of the open sets and an empty one"""
        if a not in s.done:
            work = tempfile.mkdtemp(prefix='gate-')
            try: r = subprocess.run([sys.executable, '-B', *({'SETS': s.sets, 'WORK': work}.get(x, x) for x in a)], cwd=s.here, capture_output=True, text=True, encoding='utf-8', errors='replace'); s.done[a] = r.returncode, ' / '.join((r.stdout + r.stderr).strip().splitlines()[-2:])[:300]
            finally: shutil.rmtree(work)
        return s.done[a]
    def own(s, script, *a): code, said = s.script(f'{NAME}{script}.py', *a); return code == 0, f'{script}.py {" ".join(a)}: {code}{"" if code == 0 else ", " + said}'
    def on_branch(s, *files):
        """whether these files are on the branch as they are here"""
        bad = []
        for f in files:
            there = s.git('show', f'{s.branch}:./{f}') if os.path.exists(f'{s.here}/{f}') else None
            if there is None: bad.append(f'{f} is not on the branch' if os.path.exists(f'{s.here}/{f}') else f'{f} is missing')
            elif there != s.bytes(f): bad.append(f'{f} is another one on the branch')
        return not bad, ', '.join(bad)
    def line(s, text, f):
        try: ok, said = f()
        except (Broken, OSError, UnicodeDecodeError, ValueError, KeyError, IndexError) as e: ok, said = False, f'{type(e).__name__}: {e}'
        s.lines.append((text, bool(ok), said)); print(f'{"yes" if ok else "no "} {text}' + (f': {said}' if said else ''), flush=True)
    # lines that more than one step has
    def scripts(s, *steps):
        rs = [r for r in rows(s.path('scripts-4.tsv'), SCRIPT_HEAD) if r['step'] in steps]; gone = [r['file'] for r in rs if not os.path.exists(f'{s.here}/' + (r['file'] if '/' in r['file'] else NAME + r['file']))]; bad = []
        if {r['step'] for r in rs} != set(steps): return False, 'the list has no line for one of the steps'
        for c in dict.fromkeys(r['command'] for r in rs):
            if not c.startswith('python3 -B ' + NAME): bad.append(f'"{c}" is no test'); continue
            code, said = s.script(*c.split()[2:]); bad += [f'{c}: {code}, {said}'] if code else []
        return not gone and not bad, '; '.join([*(f'{f} is missing' for f in gone), *bad]) or f'{len(rs)} files'
    def open_sets(s):
        folder = f'{s.here}/check-open'
        if not os.path.isdir(folder): return False, 'there is no folder check-open with the output of the check for each open set'
        ds = sorted(d for d in os.listdir(folder) if os.path.isdir(f'{folder}/{d}')); ok, said = s.own('open-sets', 'compare', *(f'check-open/{d}' for d in ds)); bad = [] if ok else [said]; n = {}; gone = set()
        for d in ds:
            k = numbers(f'{folder}/{d}/places.tsv'); gone |= {(d, z) for z in ZERO if z not in k}; n = {w: n.get(w, 0) + k.get(w, 0) for w in [*n, *(w for w in k if w not in n)]}
        bad += [f'{d}: nobody counted "{z}"' for d, z in sorted(gone)] + [f'{n[z]} places: {z}' for z in ZERO if n.get(z)]; return not bad, '; '.join(bad) or f'{len(ds)} outputs, {sum(n.values())} places'
    def unchanged(s, what): return s.own('files-4', 'unchanged', what)
    def frozen(s): return s.unchanged('freeze' if s.set == SET else s.set)
    def last(s):
        r = W.rounds(s.here)
        if not r: raise Broken('no round has begun')
        return f'rehearsal4-{r[-1]}'
    def rows_of(s, set_, build): return [r for r in rows(s.path(f'hashes-{set_}-{build}.tsv'), ['sample', 'sha256', 'result', 'steps']) if not O.is_baseline(r['sample'])]
    def failed(s): return [(r['sample'], r['build']) for r in rows(s.path('failed-4.tsv'), ['sample', 'build', 'runs', 'said'])]
    def passed(s, set_):
        f = f'{s.here}/check-{set_.removeprefix("held-back-")}/output.txt'; L = O.text(f).splitlines()
        return L[0].startswith('begun ') and L[-1].startswith('passed'), L[-1][:120]
    def word(s, step):
        rs = [r for r in rows(s.path('word-4.tsv'), ['step', 'who', 'says', 'time']) if r['step'] == f'{step} {s.set}']; return bool(rs), '; '.join(f'this rests on the word of {r["who"]}: {r["says"]}' for r in rs) or 'nobody has written it down'
    # the steps
    def lock(s):
        plan = lambda: O.text(f'{s.here}/{PLAN}')
        def text():
            t = plan(); bad = [w for w in sorted(set(re.findall(r'\[D(?:\d+|\.\.\.)\]', t))) if w != '[D...]'] + [w for w in ('Not part of the plan', 'A draft, until', 'Still to be decided') if w in t]; return not bad, ', '.join(bad)
        def work():
            rs = rows(s.path('work-4.tsv'), ['work', 'who', 'file', 'sha256', 'time']); bad = [f'nobody has written down "{w}"' for w in WORK if w not in {r['work'] for r in rs}]
            for r in rs:
                there = s.git('show', f'{s.branch}:./{r["file"]}')
                if there is not None and W.hashlib.sha256(there).hexdigest() != r['sha256']: bad.append(f'{r["file"]}, {r["work"]}, has another SHA-256 on the branch')
                if not re.fullmatch('[0-9a-f]{64}', r['sha256']) or not r['who']: bad.append(f'{r["work"]}: no SHA-256 or nobody named')
            return not bad, '; '.join(bad)
        def late():
            n = [numbers(f'{s.here}/table-open/{d}/numbers.tsv') for d in sorted(os.listdir(f'{s.here}/table-open'))]; k = [x['other late pictures'] for x in n]; return bool(k) and not any(k), f'{sum(k)} other pictures disagree with the export' if any(k) else ''
        def order():
            d = f'{s.here}/table-open'; ds = sorted(os.listdir(d)); first = {x: O.text(f'{d}/{x}/expected.sha256').split()[0] for x in ds if x.rsplit('-', 1)[0] in O.FIRST}; gone = [x for x in O.FIRST if not any(y.startswith(x + '-') for y in first)]; bad = []
            for x in ds:
                if x not in first and {r['table']: r['sha256'] for r in rows(f'{d}/{x}/earlier.tsv', ['table', 'sha256'])} != first: bad.append(x)
            return not gone and not bad, '; '.join([f'{x} has no table' for x in gone] + [f'{x} was made with others' for x in bad])
        def rules():
            want = rules_of(plan()); have = [[plain(r[h]) for h in ('field', 'export', 'window', 'only')] for r in rows(s.path('rules-4.tsv'), ['field', 'export', 'window', 'only'])]; have = [x for x in have if not x[3] or x in want]      # the other marked lines are those with "opened" and of VFO A and B, which the plan's text allows
            return bool(want) and sorted(want) == sorted(have), '; '.join([f'only in the plan: {x[0]}' for x in want if x not in have] + [f'only in the file: {x[0]}' for x in have if x not in want])[:400] or f'{len(want)} lines'
        def unread(): bad = [r['sample'] for r in rows(s.path('unread-pictures.tsv'), ['sample', 'build', 'sha256']) if re.match(r'(fourth|rehearsal4|reserve4)-', r['sample'])]; return not bad, ', '.join(bad)
        def seeds(): L = [f for f in (s.git('ls-tree', '--name-only', s.branch, './') or b'').decode().split() if re.fullmatch(re.escape(NAME) + r'(held-back-4\.py|seeds-.*|(rehearsal4|reserve4)-\d+\.py|hashes-(held-back-4|rehearsal4|reserve4)-.*)', f)]; return not L, ', '.join(L)
        s.line('the plan has no mark of a decision, and nothing that goes out before the lock', text); s.line('the work before the lock is done', work); s.line('the list of open sets and that of late pictures are complete', lambda: s.own('open-sets', 'list')); s.line('no other old picture was taken too late', late); s.line('the tables of tick and late were made before the others, and the others with them', order)
        s.line('every script for the lock is there, and its test is good', lambda: s.scripts('lock')); s.line('the rules are those of the plan', rules); s.line('the list of unread places has open samples only', unread); s.line('every open sample is read without a wrong, open or unexplained value', s.open_sets); s.line('no seed of a round or of the set, and no sample of them, is on the branch', seeds)
    def rehearsal(s):
        n = s.round; files = W.name_of(s.set)
        def plan(): c = (s.git('log', '--format=%H', s.branch, '--', PLAN) or b'').split(); ok, said = s.on_branch(PLAN); return ok and len(c) == 1, said or ('' if len(c) == 1 else f'the plan was changed in {len(c)} commits')
        def before():
            r = [k for k in W.rounds(s.here) if k < n]; bad = [] if r == list(range(1, n)) else [f'rounds {r} have a list, {n} can not be next']
            for k in r:
                f = f'{s.here}/check-rehearsal4-{k}/output.txt'
                if not os.path.exists(f) and not os.path.exists(f.replace('output.txt', 'given-up.txt')): bad.append(f'round {k} has no output and was not given up')
            return not bad, '; '.join(bad)
        def conditions(): rows(s.path('unknown-4.tsv'), ['number', 'field', 'condition', 'looks_for', 'samples', 'why']); return s.on_branch(NAME + 'unknown-4.tsv')
        s.line('the plan is on the branch, unchanged since the lock', plan); s.line('every script for the lock and for a round is there, and its test is good', lambda: s.scripts('lock', 'round')); s.line('the rounds before this one are over', before); s.line('every situation is drawn often enough', lambda: s.own('fourth', 'situations', s.set)); s.line('no text or number of an earlier sample comes up again', lambda: s.own('fourth', 'apart', s.set))
        s.line('the closed list of unknown conditions is there', conditions); s.line('the files of the round are listed, and the list is on the branch', lambda: s.on_branch(files)); s.line('they are the files that are here', lambda: s.unchanged(s.set)); s.line('every open sample is read as before the lock', s.open_sets)
    def set_(s):
        last = s.last()
        def same(): bad = [f'{r["sample"]}, {b}: {r["result"]}' for b in BUILDS for r in s.rows_of(last, b) if r['result'] != 'same']; return not bad, '; '.join(bad[:5])
        def builds():
            t = {b: {r['sample']: r for r in s.rows_of(last, b)} for b in BUILDS}; bad = []; other = []
            for b in BUILDS[1:]:
                for k, r in t[b].items():
                    m = t['main'].get(k)
                    if not m: bad.append(f'{k}, {b} is not in the main build')
                    elif m['steps'] != r['steps']: other.append(f'{k}, {b}')
                    elif m['sha256'] != r['sha256']: bad.append(f'{k}, {b}: the same steps and another file')
            return not bad, '; '.join(bad) or (f'other steps taken: {", ".join(other)}' if other else '')
        def draws(): old = W.read(last, s.here).get(NAME + 'fourth.py'); return old == digest(s.path('fourth.py')), ''
        def whole(): bad = [f'{b}: {len(s.rows_of(last, b))}' for b in BUILDS if not COUNT[b] - MISSING[b] <= len(s.rows_of(last, b)) <= COUNT[b]]; return not bad, ', '.join(bad)
        s.line('the last round was passed', lambda: s.passed(last)); s.line('nothing was changed after it', lambda: s.own('files-4', 'compare', last)); s.line('it has its samples', whole); s.line('they are the same on both runners', same); s.line('the builds agree, or took other steps', builds)
        s.line('no window changed the file of two samples', lambda: s.own('compare', 'windows', last)); s.line('the drawing script is the one of that round', draws); s.line('no text or number of the set is in an open sample', lambda: s.own('fourth', 'apart', SET)); s.line('every situation is drawn often enough', lambda: s.own('fourth', 'situations', SET)); s.line('every script for the set is there, and its test is good', lambda: s.scripts('lock', 'round', 'set'))
    def freeze(s):
        def closed(): f = NAME + 'unknown-4.tsv'; return W.read(s.last(), s.here).get(f) == W.read('freeze', s.here).get(f) == digest(f'{s.here}/{f}'), ''
        s.line('the files are those of the last round', lambda: s.own('files-4', 'compare')); s.line('they are the files that are here', lambda: s.unchanged('freeze')); s.line('every open sample is read, those of the rehearsal and the reserve too', s.open_sets); s.line('the checker fails on every changed table, foreign table and damaged file', lambda: s.own('check-test', 'SETS', 'WORK')); s.line('the list of unknown conditions is closed', closed)
    def made(s, build):
        """(samples that are in the table with "same", those that are listed as failed, what is wrong)"""
        rs = s.rows_of(s.set, build); failed = {k for k, b in s.failed() if b == build} if s.set == SET else set(); good = {r['sample'] for r in rs if r['result'] == 'same'}; return good, failed, [f'{r["sample"]}, {build}: {r["result"]}, and not listed as failed' for r in rs if r['result'] != 'same' and r['sample'] not in failed] + [f'{k}, {build} is listed as failed and is there' for k in good & failed]
    def open(s):
        def samples():
            bad = []
            for b in BUILDS:
                good, failed, wrong = s.made(b); bad += wrong + ([f'{b}: {len(good)} samples and {len(failed)} failed, not {COUNT[b]}'] if len(good) + len(failed) != COUNT[b] else []) + ([f'{b}: {len(failed)} are missing, and {MISSING[b]} may be'] if len(failed) > MISSING[b] else [])
            return not bad, '; '.join(bad)
        def reserve():
            f = s.path('reserve-4.md'); asked = set(re.findall(r'^#+ .*?\b(reserve4-\d\d)\b', O.text(f), re.M)) if os.path.exists(f) else set(); there = {r['sample'] for t in O.tables(s.here) if t.startswith('hashes-reserve4-') for r in rows(s.path(t + '.tsv'), ['sample'])}; return asked <= there and len(asked) <= 12, ', '.join(sorted(asked - there)) or ('more than 12' if len(asked) > 12 else '')
        name = W.name_of('freeze' if s.set == SET else s.set); s.line('the list of the files is on the branch', lambda: s.on_branch(name)); s.line('they are the files that are here', s.frozen); s.line('every sample is in its table, or listed as failed', samples); s.line('no sample of the reserve is on its way', reserve)
    def table(s):
        root = f'{s.here}/{s.set}'
        def signed():
            bad = []; n = 0
            for b in BUILDS:
                want = {(r['order'], r['file']): r['sha256'] for r in rows(s.path(f'contents-{s.set}-{b}.tsv'), ['order', 'file', 'sha256'])}
                for folder, order in (('pictures', 'forward'), ('pictures-2', 'backward'), ('records', 'forward'), ('records-2', 'backward'), ('exports', 'forward'), ('samples', 'forward')):
                    have = {os.path.relpath(f'{d}/{f}', f'{root}/{b}/{folder}').replace(os.sep, '/') for d, _, fs in os.walk(f'{root}/{b}/{folder}') for f in fs}; plain_ = folder.removesuffix('-2'); listed = {f[len(plain_) + 1:] for o, f in want if o == order and f.startswith(plain_ + '/')}
                    if folder == 'samples' and not have: continue      # nobody gets them before the table is done
                    bad += [f'{b}/{folder}/{f} is {"not in the table" if f not in listed else "missing"}' for f in sorted(have ^ listed)[:3]]; n += len(have); bad += [f'{b}/{folder}/{f} has another SHA-256' for f in sorted(have & listed) if digest(f'{root}/{b}/{folder}/{f}') != want[order, f'{plain_}/{f}']][:3]
            return not bad and n > 0, '; '.join(bad[:6]) or f'{n} files'
        def archives():
            bad = []
            for b in BUILDS:
                for r in rows(s.path(f'archives-{s.set}-{b}.tsv'), ['archive', 'sha256']):
                    f = f'{root}/archives/{r["archive"]}'
                    if not os.path.exists(f) or digest(f) != r['sha256']: bad.append(r['archive'] + (' is missing' if not os.path.exists(f) else ' has another SHA-256'))
            return not bad, ', '.join(bad[:5])
        def pictures():
            bad = [said for b in BUILDS for ok, said in [s.own('first-pictures', 'test', f'{s.set}/{b}', f'windows-{s.set}-{b}.tsv')] if not ok]; return not bad, '; '.join(bad)
        s.line('the archives are those of the signed tables', archives); s.line('the files in them too', signed); s.line('every wanted window has its first picture', pictures); s.line('the frozen files are unchanged', s.frozen); s.line('the decoder was not run on a sample of the set', lambda: s.word('table'))
    def hash(s):
        def readings(): n = {b: numbers(f'{s.here}/table-{s.set}/{b}/numbers.tsv') for b in BUILDS}; bad = [f'{b}: {k["waiting for the eye"]} places' for b, k in n.items() if k['waiting for the eye']]; return not bad, ', '.join(bad)
        def whole():
            bad = []
            for b in BUILDS:
                d = f'{s.here}/table-{s.set}/{b}'; sha, name = O.text(d + '/expected.sha256').split()
                if digest(f'{d}/{name}') != sha: bad.append(f'{b}: the table is not the one of expected.sha256')
                if not numbers(d + '/numbers.tsv').get('places'): bad.append(f'{b}: no place')
            return not bad, '; '.join(bad)
        def told(): n = {b: numbers(f'{s.here}/table-{s.set}/{b}/numbers.tsv') for b in BUILDS}; return True, '; '.join(f'{b}: {k["open"]} open, {k["no source"]} without a source, {k["listed unknown"]} listed unknown, {k["errors of samples"]} samples with an error' for b, k in n.items())
        s.line('the readings are done or not needed', readings); s.line('the table of each build is whole', whole); s.line('the numbers of open places and of places without a source are written down', told); s.line('the frozen files are unchanged', s.frozen)
    def check(s):
        def hashes(): return s.on_branch(*(f'table-{s.set}/{b}/expected.sha256' for b in BUILDS))
        def none(): d = f'{s.here}/check-{s.set.removeprefix("held-back-")}'; return not os.path.exists(d), 'there is an output already: the one time is used' if os.path.exists(d) else ''
        def which(): n = sum(numbers(f'{s.here}/table-{s.set}/{b}/numbers.tsv')['open'] for b in BUILDS); return True, f'{n} open places: check.py with --unfinished' if n else 'check.py without --unfinished'
        s.line('the hash of each table is on the branch', hashes); s.line('the table is the one of the hash', lambda: (all(digest(f'{s.here}/table-{s.set}/{b}/{n}') == h for b in BUILDS for h, n in [O.text(f'{s.here}/table-{s.set}/{b}/expected.sha256').split()]), '')); s.line('the frozen files are unchanged', s.frozen)
        if s.set == SET: s.line('they are those of the last round', lambda: s.own('files-4', 'compare')); s.line('every open sample is read as at the freeze', s.open_sets)
        s.line('the checker has no output for the set yet', none); s.line('nobody ran the check before', lambda: s.word('check')); s.line('the command is known', which)
    def report(s):
        d = f'check-{s.set.removeprefix("held-back-")}'; f = f'{d}/output.sha256'
        def first(): ok, said = s.on_branch(f); sha = O.text(f'{s.here}/{f}').split()[0]; same = digest(f'{s.here}/{d}/output.txt') == sha; return ok and same, said or ('' if same else 'output.txt is not the one of the hash')
        def once(): c = (s.git('log', '--format=%H', s.branch, '--', './' + f) or b'').split(); return len(c) == 1, '' if len(c) == 1 else f'the hash was committed {len(c)} times'
        def over(): L = O.text(f'{s.here}/{d}/output.txt').splitlines(); return True, L[-1][:120] if L[-1].startswith(('passed', 'not passed')) else "not passed: the check didn't come to its end"
        s.line('the first output of the check has its SHA-256 on the branch', first); s.line('it was never changed', once); s.line('the result is known', over)
    def step(s, what):
        {'set': s.set_}.get(what, getattr(s, what, None))(); bad = sum(not ok for _, ok, _ in s.lines); print(f'{what} {s.set}: ' + ('yes' if not bad else f'NO, {bad} of {len(s.lines)} lines')); return 1 if bad else 0
def main(argv):
    what, *rest = argv[1:] or ['']; sets = None
    if '--sets' in rest[:-1]: i = rest.index('--sets'); sets = rest[i + 1]; del rest[i:i + 2]
    set_ = rest[0] if rest else SET
    if what not in STEPS or len(rest) > 1 or not re.fullmatch(r'held-back-4|rehearsal4-[1-9]\d*', set_) or what in ('lock', 'set', 'freeze') and rest or what == 'rehearsal' and set_ == SET: print(__doc__); return 2
    try: return Gate(set_=set_, sets=sets).step(what)
    except Broken as e: print(f'no  {e}'); return 1
if __name__ == '__main__': sys.exit(main(sys.argv))
