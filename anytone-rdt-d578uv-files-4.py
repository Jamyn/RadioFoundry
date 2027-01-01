# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The lists of frozen files of plan 4, and which files a program opened while it ran.
files-4.py write <rehearsal4-n|freeze>: writes the SHA-256 of every file under "Freeze" in the plan, and Python's version, into -files-<name>.tsv (the freeze: -files-freeze-4.tsv). A list that is there isn't written again.
files-4.py unchanged <rehearsal4-n|freeze>: whether every file is still the one of that list.
files-4.py compare [<rehearsal4-n>]: the list of the freeze, or the files as they are now if there is none yet, against the list of the last round, line by line. Only open-sets.tsv may differ, and only by the lines of that round behind the others.
files-4.py made <step> <build> <file> <who>: adds a file that a step made for the next one, with its SHA-256, to -steps-made.tsv.
files-4.py run <step> <build> [<rehearsal4-n>] -- python3 -B <program> <arguments>: runs the program and writes -opened-<step>-<build>.tsv: each file that it opened, in all its processes, and of which of the five kinds it is.
Ends with 0 if all is well, with 1 if a file isn't as it has to be, with 2 if nothing could be done. run ends with the exit code of the program if that isn't 0."""
import csv, datetime, hashlib, importlib, os, platform, re, shutil, subprocess, sys, sysconfig, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); O = importlib.import_module('anytone-rdt-d578uv-open-sets'); NAME, Broken, rows, digest = O.NAME, O.Broken, O.rows, O.digest
FROZEN = {
    'the format': ['format.md', 'layout.json', 'decode.py'],      # the first name is still to be said by the format's author, and that of the second reading program by whoever writes it
    'the table': ['expect.py', 'expect-letters.json', 'expect-rules.json', 'rules-4.tsv', 'untouched.json', 'readings-open-4.tsv'],
    'the readings': ['second-reading.py', 'reading.md'],
    'the check': ['check.py', 'check-test.py', 'report-4.py'],
    'the planner': ['first-pictures.py', 'gate-4.py', 'open-sets.py', 'files-4.py', 'compare.py', 'fourth.py'],
    'the closed lists': ['unknown-4.tsv', 'late-pictures.tsv', 'unread-pictures.tsv', 'open-sets.tsv']}
FILES = [NAME + f for fs in FROZEN.values() for f in fs]; SETS = NAME + 'open-sets.tsv'; MADE = NAME + 'steps-made.tsv'; MADE_HEAD = ['step', 'build', 'file', 'sha256', 'time', 'who']; PYTHON = 'python'
LOG = 'D578UV_OPENED'; KINDS = ('frozen', 'sample', 'made by a step', 'written here', 'python', 'not allowed')
def used_by_planner(here=HERE):
    """what the planner's frozen scripts load besides: they name it themselves, and it is frozen with them"""
    todo = [f for f in FROZEN['the planner']]; out = []
    while todo:
        f = todo.pop(0)
        if not os.path.exists(f'{here}/{NAME}{f}'): continue
        for m in re.findall(r"""import_module\(f?['"]anytone-rdt-d578uv-([\w-]+)['"]\)""", O.text(f'{here}/{NAME}{f}')):
            if f'{m}.py' not in out and f'{m}.py' not in FROZEN['the planner'] and os.path.exists(f'{here}/{NAME}{m}.py'): out.append(f'{m}.py'); todo.append(f'{m}.py')
    return [NAME + f for f in sorted(out)]
def name_of(what):
    if what == 'freeze': return f'{NAME}files-freeze-4.tsv'
    if re.fullmatch(r'rehearsal4-[1-9]\d*', what): return f'{NAME}files-{what}.tsv'
    raise Broken(f'{what} is no round and not the freeze')
def now(here=HERE):
    """{file: SHA-256}, and the version of Python"""
    out = {}
    for f in [*FILES, *(f for f in used_by_planner(here) if f not in FILES)]:
        if not os.path.exists(f'{here}/{f}'): raise Broken(f'{f} is missing')
        out[f] = digest(f'{here}/{f}')
    return {**out, PYTHON: platform.python_version()}
def read(what, here=HERE):
    rs = rows(f'{here}/{name_of(what)}', ['file', 'sha256'])
    if len({r['file'] for r in rs}) != len(rs): raise Broken(f'{name_of(what)} names a file twice')
    return {r['file']: r['sha256'] for r in rs}
def write(what, here=HERE):
    f = f'{here}/{name_of(what)}'
    if os.path.exists(f): raise Broken(f'{name_of(what)} is there already')
    O.put(f, ['file', 'sha256'], [list(x) for x in now(here).items()])
def differ(old, new, names=('the list', 'now')): return [f'{f}: {"only in " + names[0] if f not in new else "only in " + names[1] if f not in old else "another version of Python, " + old[f] + " and " + new[f] if f == PYTHON else "another SHA-256"}' for f in dict.fromkeys([*old, *new]) if old.get(f) != new.get(f)]
def unchanged(what, here=HERE):
    """what isn't as the list says. A file that the list has and that is gone is named, not a reason to stop"""
    old = read(what, here); new = {f: digest(f'{here}/{f}') for f in old if f != PYTHON and os.path.exists(f'{here}/{f}')}; new[PYTHON] = platform.python_version()
    return differ(old, new) + [f'{f}: is used and not in the list' for f in used_by_planner(here) if f not in old]
def added(text, round_):
    """(the list of open sets without the lines of this round, those lines), or None if they aren't behind all others"""
    L = text.splitlines(True); own = [i for i, l in enumerate(L) if i and l.split('\t')[0] == round_]
    return (''.join(L[:own[0]]), [L[i] for i in own]) if own and own == list(range(own[0], len(L))) else None
def rounds(here=HERE): return sorted((int(m[1]) for f in os.listdir(here) if (m := re.fullmatch(re.escape(NAME) + r'files-rehearsal4-(\d+)\.tsv', f))))
def compare(what=None, here=HERE):
    """the list of the freeze, or the files of now, against that of the last round"""
    if not rounds(here): raise Broken('no round has a list')
    what = what or f'rehearsal4-{rounds(here)[-1]}'
    if what != f'rehearsal4-{rounds(here)[-1]}': raise Broken(f'{what} is not the last round')
    frozen = os.path.exists(f'{here}/{name_of("freeze")}'); old, new = read(what, here), read('freeze', here) if frozen else now(here); bad = [b for b in differ(old, new, ('the list of the round', 'that of the freeze' if frozen else 'the files of now')) if not b.startswith(SETS + ':') or SETS not in old or SETS not in new]; text = O.text(f'{here}/{SETS}')
    if digest(f'{here}/{SETS}') != new.get(SETS): bad.append(f'{SETS}: is not the one of the freeze')
    got = added(text, what)
    if got is None: bad.append(f'{SETS}: the lines of {what} are not there, or not behind all others')
    elif hashlib.sha256(got[0].encode()).hexdigest() != old.get(SETS): bad.append(f'{SETS}: without the lines of {what} it is not the list of the round')
    elif sorted(l.split('\t')[1] for l in got[1]) != sorted(O.BUILDS): bad.append(f'{SETS}: {what} has {len(got[1])} lines and not one for each of the three builds')
    return bad
def made(step, build, file, who, here=HERE):
    f = f'{here}/{MADE}'; new = not os.path.exists(f); line = [step, build, os.path.relpath(file, here).replace(os.sep, '/'), digest(file), datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S'), who]
    if any('\t' in x or '\n' in x for x in line): raise Broken('a tab in a name')
    with open(f, 'a', encoding='utf-8', newline='\n') as g: g.write('\t'.join(MADE_HEAD) + '\n' if new else ''); g.write('\t'.join(line) + '\n')
HOOK = '''import os, sys
def _begin(path):
    import threading; busy = threading.local()
    def hook(event, a):
        if event != 'open' or getattr(busy, 'on', False) or not isinstance(a[0], (str, bytes, os.PathLike)): return
        busy.on = True
        try:
            p = os.path.abspath(os.fsdecode(a[0])); mode = a[1] if isinstance(a[1], str) else ''; flags = a[2] if isinstance(a[2], int) else 0; w = bool(set(mode) & set('wax+')) or bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT)); fd = os.open(path, os.O_WRONLY | os.O_APPEND)
            try: os.write(fd, (('w' if w else 'r') + '\\t' + ('1' if w or os.path.isfile(p) else '0') + '\\t' + p.replace('\\n', '?') + '\\n').encode('utf-8', 'surrogateescape'))
            finally: os.close(fd)
        finally: busy.on = False
    sys.addaudithook(hook)
if os.environ.get('D578UV_OPENED'): _begin(os.environ['D578UV_OPENED'])
'''
def library():
    """the folders where this Python is installed"""
    return sorted({os.path.realpath(p) for p in (sysconfig.get_path('stdlib'), sysconfig.get_path('platstdlib')) if p})
def contents(here=HERE):
    """{SHA-256} of every file in the archives, samples and what was seen of them, from the signed tables of the runs"""
    out = set()
    for f in os.listdir(here):
        if re.fullmatch(re.escape(NAME) + r'(contents|hashes)-.+\.tsv', f): out |= {r['sha256'] for r in rows(f'{here}/{f}', ['sha256'])}
    return out
def kinds(log, here=HERE, frozen=None):
    """[file, SHA-256, kind] for each line of what was opened. log: [(how, whether it was there, path)] in order"""
    frozen = frozen or {}; signed = contents(here); steps = {(r['file'], r['sha256']) for r in rows(f'{here}/{MADE}', MADE_HEAD)} if os.path.exists(f'{here}/{MADE}') else set(); out = {}; wrote = set(); places = library()
    for how, there, p in log:
        if p == os.devnull or how == 'r' and not there and not os.path.exists(p): continue      # looked for and not found
        real = os.path.realpath(p)
        if how == 'w' and p not in out: wrote.add(p)
        if p in out: continue
        if p in wrote: out[p] = None; continue
        try: h = digest(p)
        except OSError: h = ''
        name = os.path.basename(p); rel = os.path.relpath(p, here).replace(os.sep, '/')
        out[p] = (h, 'frozen' if h and frozen.get(name) == h else 'python' if any(real.startswith(d + os.sep) for d in places) and 'site-packages' not in real and 'dist-packages' not in real else 'made by a step' if (rel, h) in steps else 'sample' if h and h in signed else 'not allowed')
    return [[os.path.relpath(p, here).replace(os.sep, '/'), *(v or (digest(p) if os.path.isfile(p) else '', 'written here'))] for p, v in out.items()]
def run(step, build, command, here=HERE, what='freeze'):
    """(exit code of the program, the lines of the files that it opened)"""
    if os.path.basename(command[0]) not in ('python', 'python3', os.path.basename(sys.executable)) or any(re.fullmatch(r'-[A-Za-z]*[IES][A-Za-z]*', c) for c in switches(command)): raise Broken('the program has to be started with python3 and without -I, -E and -S, otherwise nobody sees what it opens')
    d = tempfile.mkdtemp(prefix='opened-'); log = d + '/log'; frozen = read(what, here)
    try:
        os.mkdir(d + '/hook')
        for f, t in ((log, ''), (d + '/hook/sitecustomize.py', HOOK)):
            with open(f, 'w', encoding='utf-8') as g: g.write(t)
        env = {**os.environ, LOG: log, 'PYTHONPATH': d + '/hook' + (os.pathsep + os.environ['PYTHONPATH'] if os.environ.get('PYTHONPATH') else '')}; code = subprocess.run([sys.executable, *command[1:]], env=env).returncode
        with open(log, encoding='utf-8', errors='surrogateescape') as f: got = [l.rstrip('\n').split('\t', 2) for l in f]
        if not got: raise Broken('the program opened nothing that was seen')
        program = next((c for c in command[1:] if not c.startswith('-')), None); got = [('r', True, os.path.abspath(program))] * bool(program) + [(how, there == '1', p) for how, there, p in got if not p.startswith(d + os.sep)]; lines = kinds(got, here, frozen)
    finally: shutil.rmtree(d)
    return code, lines
def switches(command):
    """the switches of Python in a command: what stands in front of the name of the program"""
    out = []
    for c in command[1:]:
        if not c.startswith('-'): break
        out.append(c)
    return out
def main(argv):
    what, *rest = argv[1:] or ['']
    try:
        if what == 'write' and len(rest) == 1: write(rest[0]); print(f'{name_of(rest[0])}: {len(read(rest[0])) - 1} files'); return 0
        if what == 'unchanged' and len(rest) == 1: bad = unchanged(rest[0])
        elif what == 'compare' and len(rest) < 2: bad = compare(*rest)
        elif what == 'made' and len(rest) == 4: made(*rest); return 0
        elif what == 'run' and '--' in rest:
            i = rest.index('--'); step, build, *more = rest[:i]; round_ = more[0] if more else 'freeze'; code, lines = run(step, build, rest[i + 1:], what=round_); out = f'{HERE}/{NAME}opened-{step}-{build}.tsv'; O.put(out, ['file', 'sha256', 'kind'], sorted(lines)); bad = [f'{f}: {k}' for f, _, k in lines if k == 'not allowed']; print(f'{os.path.basename(out)}: {len(lines)} files')
            if code: print('\n'.join(bad)); return code
        else: print(__doc__); return 2
    except (Broken, OSError, UnicodeDecodeError, ValueError) as e: print(f'stopped: {type(e).__name__}: {e}'); return 2
    print('\n'.join(bad) or 'all files are as they have to be'); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main(sys.argv))
