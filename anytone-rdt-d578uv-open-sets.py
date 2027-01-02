# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The list of all open sets of plan 4, and whether the check really ran on each of their files.
open-sets.py write: writes anytone-rdt-d578uv-open-sets.tsv and -late-pictures.tsv from the tables that are on the branch; only before the lock, and a line that is there already isn't changed without being named.
open-sets.py list: whether the list has every table with its SHA-256 and its number of samples, and the list of late pictures its four lines with their proof.
open-sets.py compare <folder of a check> [<folder> ...]: the same, and every line of the tables against the files.tsv in these folders. Ends with 0 if all is well, with 1 if something isn't, and each such line is printed, with 2 if a file is missing or has another form.
Nothing here opens a sample."""
import csv, hashlib, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); NAME = 'anytone-rdt-d578uv-'; TABLE = NAME + 'hashes-'; FOURTH = 'hashes-held-back-4-'
LIST, LATE = NAME + 'open-sets.tsv', NAME + 'late-pictures.tsv'; BUILDS = ('main', 'second', 'control'); WORDS = ('right', 'with listed unknown', 'open', 'wrong')
HEAD = ['set', 'build', 'table', 'samples', 'sha256']; LATE_HEAD = ['sample', 'build', 'channel', 'field', 'sha256', 'picture_of', 'old_table', 'old_line', 'new_table', 'new_line']
DOUBLE = {'hashes-open-main_second': 'second-opened-', 'hashes-open-main_control': 'control-opened-'}      # the two tables of which a line can be a file that another table has too, and the front of their names
FIRST = ('tick', 'late')      # the sets whose tables of expected values are made before all others, since an older sample can have its pictures there
PICTURES = (('random-13', 1, 'held-back', 'tick-01-a'), ('wanted-08-alias', 3, 'open', 'tick-01-b'), ('fresh-random-14', 1, 'held-back-2', 'tick-01-c'), ('fresh-random-20', 1, 'held-back-2', 'tick-01-d')); BOX = 'Talk Around(Simplex)'
class Broken(Exception): """a file is missing or has another form: nothing can be said"""
def rows(path, head=()):
    if not os.path.exists(path): raise Broken(f'{os.path.basename(path)} is missing')
    with open(path, encoding='utf-8', newline='') as f: r = list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    if not r or not set(head) <= set(r[0]): raise Broken(f'{os.path.basename(path)} has no column {", ".join(h for h in head if not r or h not in r[0])}')
    if any(len(x) != len(r[0]) for x in r): raise Broken(f'{os.path.basename(path)}: a line with more or fewer cells than the first one')
    return [dict(zip(r[0], x)) for x in r[1:]]
def text(path):
    with open(path, encoding='utf-8') as f: return f.read()
def digest(path):
    with open(path, 'rb') as f: return hashlib.sha256(f.read()).hexdigest()
def is_baseline(name): return re.fullmatch(r'baseline-(new|filled)', name) is not None
def tables(here=HERE): return sorted(f[len(NAME):-4] for f in os.listdir(here) if f.startswith(TABLE) and f.endswith('.tsv'))
def build_of(table): return {t: 'main' for t in DOUBLE}.get(table) or table.rsplit('-', 1)[1]
def line_of(table, here=HERE):
    f = f'{here}/{NAME}{table}.tsv'; return [table[len('hashes-'):].rsplit('-', 1)[0] if table not in DOUBLE else table[len('hashes-'):], build_of(table), table, str(sum(not is_baseline(r['sample']) for r in rows(f, ['sample', 'sha256']))), digest(f)]
def late_lines(here=HERE):
    out = []
    for old, channel, kind, new in PICTURES:
        where = []
        for table, name in ((f'hashes-{kind}-main', old), ('hashes-tick-main', new)):
            rs = rows(f'{here}/{NAME}{table}.tsv', ['sample', 'sha256']); n = [i for i, r in enumerate(rs) if r['sample'] == name]
            if len(n) != 1: raise Broken(f'{table} has {name} {len(n)} times')
            where.append((table, str(n[0] + 2), rs[n[0]]['sha256']))
        if where[0][2] != where[1][2]: raise Broken(f'{old} and {new} are not the same file')
        out.append([old, 'main', str(channel), BOX, where[0][2], new, *where[0][:2], *where[1][:2]])
    return out
def put(path, head, lines):
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write(''.join('\t'.join(x) + '\n' for x in [head, *lines]))
def write(here=HERE):
    old = {r['table']: [r[h] for h in HEAD] for r in rows(f'{here}/{LIST}', HEAD)} if os.path.exists(f'{here}/{LIST}') else {}; new = {t: line_of(t, here) for t in tables(here) if not t.startswith(FOURTH)}
    said = [f'{t}: {"new" if t not in old else "changed"}' for t, l in new.items() if old.get(t) != l] + [f'{t}: gone' for t in old if t not in new]
    put(f'{here}/{LIST}', HEAD, sorted((new[t] for t in [*(t for t in old if t in new), *(t for t in new if t not in old)]), key=lambda l: l[0] not in FIRST)); put(f'{here}/{LATE}', LATE_HEAD, late_lines(here)); return said
def add(here, names):
    """after the lock lines are only added, behind the others"""
    with open(f'{here}/{LIST}', 'a', encoding='utf-8', newline='\n') as f: f.write(''.join('\t'.join(line_of(t, here)) + '\n' for t in names))
def listed(here=HERE):
    """what is wrong with the list and with that of the late pictures, as sentences"""
    bad = []; rs = rows(f'{here}/{LIST}', HEAD); known = [r['table'] for r in rs]; there = tables(here)
    for t in sorted({t for t in known if known.count(t) > 1}): bad.append(f'{t} is in the list more than once')
    for t in there:
        if t not in known and not t.startswith(FOURTH): bad.append(f'{t} is on the branch and not in the list of open sets')
        if t in known and t.startswith(FOURTH): bad.append(f'{t} belongs to the fourth set and is in the list of open sets')
    order = [r['set'] not in FIRST for r in rs]
    if order != sorted(order): bad.append(f'the tables of {" and ".join(FIRST)} do not stand in front of the others')
    for r in rs:
        if r['table'] not in there: bad.append(f'{r["table"]} is in the list and not on the branch'); continue
        now = dict(zip(HEAD, line_of(r['table'], here)))
        for h, what in (('set', 'set'), ('build', 'build'), ('samples', 'number of samples'), ('sha256', 'SHA-256')):
            if now[h] != r[h]: bad.append(f'{r["table"]}: the list has another {what}')
        bad += [f'{r["table"]}: {x["sample"]} has the result {x["result"]}' for x in rows(f'{here}/{NAME}{r["table"]}.tsv') if x.get('result') != 'same']
    late = [[r[h] for h in LATE_HEAD] for r in rows(f'{here}/{LATE}', LATE_HEAD)]
    if late != late_lines(here): bad.append('the list of late pictures is not the one that the tables prove')
    return bad
def checked(folders):
    """every line that the check wrote: {(sample, build, sha256): [results]}"""
    out = {}
    for d in folders:
        for r in rows(f'{d}/files.tsv', ['sample', 'build', 'sha256', 'result']): out.setdefault((r['sample'], r['build'], r['sha256']), []).append((r['result'], d))
    if not out: raise Broken('the check has no line at all')
    return out
def compare(folders, here=HERE):
    """(what is wrong, how many lines of a table were covered by a line of the check that covers another one too, by table)"""
    bad = listed(here); ran = checked(folders); used = {}; twice = {}; wanted = set()
    for r in sorted(rows(f'{here}/{LIST}', HEAD), key=lambda r: r['table'] in DOUBLE):      # the two last, so that what they share is known
        if not os.path.exists(f := f'{here}/{NAME}{r["table"]}.tsv'): continue
        for x in rows(f, ['sample', 'sha256']):
            key = (x['sample'], r['build'], x['sha256']); wanted.add(key); front = DOUBLE.get(r['table']); short = (x['sample'].removeprefix(front), *key[1:]) if front else key
            if is_baseline(x['sample']): continue
            hit = key if key in ran else short if short in ran else None
            if hit is None: other = [k for k in ran if k[:2] == key[:2]]; bad.append(f'{r["table"]}: the check {"read another file as" if other else "did not read"} {key[0]}, {key[1]}'); continue
            if hit in used and not front: bad.append(f'{r["table"]}: {key[0]}, {key[1]} is in {used[hit]} too')
            elif hit in used: twice[r['table']] = twice.get(r['table'], 0) + 1
            used.setdefault(hit, r['table'])
    for (sample, build, sha), results in ran.items():
        if (sample, build, sha) not in wanted and (sample, build, sha) not in used: bad.append(f'the check read a file that is in no table: {sample}, {build}')
        for word, _ in results:
            if word not in WORDS: bad.append(f'{sample}, {build}: "{word}" is not one of the four words')
            elif word in ('open', 'wrong'): bad.append(f'{sample}, {build}: {word}')
    return bad, twice
def main(argv):
    what, *rest = argv[1:] or ['']
    try:
        if what == 'write' and not rest: print('\n'.join(write()) or 'nothing new'); bad = listed()
        elif what == 'list' and not rest: bad = listed()
        elif what == 'compare' and rest: bad, twice = compare(rest); [print(f'{t}: {n} files that another line of the tables has too, read once') for t, n in twice.items()]
        else: print(__doc__); return 2
    except (Broken, OSError, UnicodeDecodeError, KeyError) as e: print(f'stopped: {type(e).__name__}: {e}'); return 2
    print('\n'.join(bad) or 'the open sets are complete'); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main(sys.argv))
