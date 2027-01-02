# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""compare.py <folder with the tables of all jobs> <output folder>: puts the tables of the two runners side by side. A sample is accepted only if both made it with the same SHA-256.
Tables of samples that are held back hold only names and hashes. Ends with an error if a sample failed, is missing on one runner or differs, also from the table of an earlier run that is on the branch, or from the same sample made by the main build in other jobs. Whether another build makes the same file is only told.
compare.py round <folder with the tables of all jobs> <output folder>: the same for a rehearsal, a reserve or the fourth set, by plan 4. What is made later, on the runner where it failed, is put beside what the tables on the branch have. Two builds that took the same steps have to make the same file; if the steps differ, that is told, and it isn't an error.
compare.py windows <set>: whether two samples of a set failed because the same window changed the file, also if they were made later. Ends with 0 if none did, 1 if one did, 2 if there is no table.
compare.py failed: whether anytone-rdt-d578uv-failed-4.tsv has the same samples as failed as the tables of the fourth set. Exit codes as for windows."""
import csv, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); FILE = {'open': 'open', 'held': 'held-back', 'held2': 'held-back-2', 'tick': 'tick', 'long': 'long', 'held3': 'held-back-3', 'rehearsal3': 'rehearsal3', 'wanted3': 'wanted3'}      # the names of the tables
def rows(path):
    with open(path, encoding='utf-8', newline='') as f: r = list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    return [dict(zip(r[0], x)) for x in r[1:]]
def left_out(here=HERE):
    """{(job, sample)} of files that don't count, from the lists on the branch; the reasons are in anytone-rdt-d578uv-deviations.md"""
    return {(r['job'], r['sample']) for f in ('anytone-rdt-d578uv-left-out.tsv', 'anytone-rdt-d578uv-left-out-held-back.tsv', 'anytone-rdt-d578uv-left-out-held-back-2.tsv', 'anytone-rdt-d578uv-left-out-held-back-3.tsv') if os.path.exists(f'{here}/{f}') for r in rows(f'{here}/{f}')}
def join(tables):
    """tables: (order, rows). Gives {sample: {order: row}}; the baselines, which every job makes, must be the same in all jobs"""
    out = {}
    for order, rs in tables:
        for r in rs:
            old = out.setdefault(r['sample'], {}).get(order)
            if old and 'failed' in (old['sha256'], r['sha256']): r = old if r['sha256'] == 'failed' else r      # made in a later run, or by another job
            elif old and old['sha256'] != r['sha256']: r = {**r, 'sha256': 'differs between jobs'}
            out[r['sample']][order] = r
    return out
def verdict(two, once=False):
    """once: only one runner was asked for, since the other one has made the sample in an earlier run"""
    a, b = (two.get(o, {}).get('sha256') for o in ('forward', 'backward'))
    return 'one runner' if once and (a or b) and not (a and b) and 'failed' not in (a, b) else 'missing' if not a or not b else 'failed' if 'failed' in (a, b) else 'same' if a == b and len(a) == 64 else 'differs'
ROUND = ['sample', 'sha256', 'result', 'steps', 'forward', 'backward', 'other_steps', 'saved_again', 'attempts', 'said', 'build', 'program_sha256', 'installer_sha256', 'windows', 'code_page', 'locale', 'commit', 'run']; RUNNERS = ('forward', 'backward')
def one(name, two, old):
    """the line of a sample: what the two runners made of it now, or in an earlier run. A runner that has made it keeps its file, and another one from a later run is an error"""
    got = {o: two[o]['sha256'] if o in two else (old or {}).get(o, '') for o in RUNNERS}; steps = {o: two[o]['steps'] if o in two else ((old or {}).get('other_steps') if o == 'backward' else '') or (old or {}).get('steps', '') for o in RUNNERS}; bad = [f'{name}: {o} made another file than before' for o in RUNNERS if o in two and old and len(old.get(o, '')) == 64 and len(got[o]) == 64 and old[o] != got[o]]
    if old: got = {o: old[o] if len(old.get(o, '')) == 64 and len(got[o]) != 64 else got[o] for o in RUNNERS}
    made = [o for o in RUNNERS if len(got[o]) == 64]; result = 'failed' if 'failed' in got.values() else 'missing' if len(made) < 2 else 'differs' if got['forward'] != got['backward'] or steps['forward'] != steps['backward'] else 'same'; r = two.get('forward') or two.get('backward') or {}; first = made[0] if made else 'forward'
    join_ = lambda k: '/'.join(dict.fromkeys(v for v in [(old or {}).get(k, ''), *(two[o].get(k, '') for o in RUNNERS if o in two)] if v)); said = '; '.join(v for v in [(old or {}).get('said', ''), *(f'{o}: {two[o]["said"]}' for o in RUNNERS if o in two and two[o].get('said'))] if v)
    return {**(old or {}), **r, 'sample': name, 'sha256': got[first] if made else '', 'result': result, 'steps': steps[first] if made else '', **got, 'other_steps': steps['backward'] if steps['backward'] != steps['forward'] else '', 'saved_again': join_('saved_again'), 'attempts': '/'.join(two.get(o, {}).get('attempt', '-') for o in RUNNERS), 'said': said, 'commit': join_('commit'), 'run': join_('run')}, bad
def put(path, head, lines):
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write(''.join('\t'.join(str(q.get(h, '')) for h in head) + '\n' for q in [dict(zip(head, head)), *lines]))
def round_(found, out, here=HERE):
    os.makedirs(out, exist_ok=True); sets, bad = {}, []
    for d in sorted(os.listdir(found)):                       # public-<set>-<build>-<all or again>-<number>-<part>-<runner>
        m = re.fullmatch(r'public-(.+)-(main|second|control)-(all|again)-\d+-\d+of\d+-(forward|backward)', d)
        if not m: bad.append(f'{d}: nobody asked for this'); continue
        q = sets.setdefault(m[1], {}).setdefault(m[2], dict(rows=[], contents=[], archives=[])); f = f'{found}/{d}/'
        for name, k in ((m[1], 'rows'), ('contents', 'contents'), ('archives', 'archives')):
            if os.path.exists(f + name + '.tsv'): q[k] += [dict(r, order=m[4]) for r in rows(f + name + '.tsv')]
            else: bad.append(f'{d} has no table {name}')
    for set_, builds in sets.items():
        have = {}
        for build, q in builds.items():
            name = f'anytone-rdt-d578uv-hashes-{set_}-{build}.tsv'; before = {r['sample']: r for r in rows(f'{here}/{name}')} if os.path.exists(f'{here}/{name}') else {}; now = {}
            for r in q['rows']:
                old = now.setdefault(r['sample'], {}).get(r['order'])
                if old and old['sha256'] != r['sha256']: bad.append(f'{r["sample"]}, {build}: two jobs of one runner made other files')
                now[r['sample']][r['order']] = r
            lines = []
            for k in sorted(set(before) | set(now)): line, said = one(k, now.get(k, {}), before.get(k)); lines.append(line); bad += [f'{build}, {t}' for t in said]
            put(f'{out}/{name}', ROUND, lines); have[build] = {r['sample']: r for r in lines}; count = {}
            for r in lines: count[r['result']] = count.get(r['result'], 0) + 1
            print(set_, build, count); bad += [f'{r["sample"]}, {build}: {r["result"]}' for r in lines if r['result'] != 'same']
            for kind, head, key in (('contents', ['sample', 'order', 'file', 'sha256'], ('order', 'sample')), ('archives', ['archive', 'order', 'sha256', 'bytes'], ('order', 'archive'))):
                f = f'anytone-rdt-d578uv-{kind}-{set_}-{build}.tsv'; new = {tuple(r[h] for h in key) for r in q[kind]}; old = [r for r in rows(f'{here}/{f}') if tuple(r[h] for h in key) not in new] if os.path.exists(f'{here}/{f}') else []; put(f'{out}/{f}', head, sorted(old + q[kind], key=lambda r: [r[h] for h in head]))
        main = have.get('main') or {r['sample']: r for f in [f'{here}/anytone-rdt-d578uv-hashes-{set_}-main.tsv'] if os.path.exists(f) for r in rows(f)}
        for build, own in have.items():
            for k, r in own.items() if build != 'main' and main else ():
                m = main.get(k)
                if not m or 'same' != r['result'] or 'same' != m['result']: continue
                if r['steps'] != m['steps']: print(f'other steps taken: {k}, main and {build}')
                elif r['sha256'] != m['sha256']: bad.append(f'{k}: main and {build} took the same steps and made another file')
    if not sets: bad.append('no tables')
    print('\n'.join(bad)); return 1 if bad else 0
def windows(set_, here=HERE):
    """a window that changed the file of two samples isn't chance, whatever became of them"""
    there = {}; files = [f for b in ('main', 'second', 'control') if os.path.exists(f := f'{here}/anytone-rdt-d578uv-hashes-{set_}-{b}.tsv')]
    if not files: print('stopped: no table of this set'); return 2
    for f in files:
        for r in rows(f): [there.setdefault(w, set()).add(r['sample']) for w in re.findall(r'the third save is another file: after ([\w ]+)', r['said'])]
    bad = {w: sorted(n) for w, n in there.items() if len(n) > 1}; print('\n'.join(f'{w}: {", ".join(n)}' for w, n in sorted(bad.items())) or 'no window changed the file of two samples'); return 1 if bad else 0
def failed(here=HERE, set_='held-back-4'):
    """what is listed as failed is what failed or is missing on a runner in the tables of the set, no more and no less, and each once"""
    f = f'{here}/anytone-rdt-d578uv-failed-4.tsv'; files = {b: f'{here}/anytone-rdt-d578uv-hashes-{set_}-{b}.tsv' for b in ('main', 'second', 'control')}; gone = [os.path.basename(p) for p in (f, *files.values()) if not os.path.exists(p)]
    if gone: print('stopped: ' + ', '.join(gone) + ' is missing'); return 2
    listed = [(r['sample'], r['build']) for r in rows(f)]; there = {(r['sample'], b) for b, p in files.items() for r in rows(p) if r['result'] in ('failed', 'missing')}; bad = [f'{k}, {b} is listed {listed.count((k, b))} times' for k, b in sorted(set(listed)) if listed.count((k, b)) > 1]
    bad += [f'{k}, {b} failed and is not listed' for k, b in sorted(there - set(listed))] + [f'{k}, {b} is listed and did not fail' for k, b in sorted(set(listed) - there)]; print('\n'.join(bad) or f'{len(listed)} failed samples, as in the tables'); return 1 if bad else 0
def main():
    if sys.argv[1:] == ['failed']: sys.exit(failed())
    if sys.argv[1:2] == ['round']: sys.exit(round_(*sys.argv[2:4]))
    if sys.argv[1:2] == ['windows']: sys.exit(windows(sys.argv[2]))
    found, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); sets = {}; looks = []; once = set(); bad = 0; no = left_out()
    for d in sorted(os.listdir(found)):                       # public-<kind>-<build>-...-<order>
        _, kind, build, *_, order = d.split('-')
        for f in sorted(os.listdir(f'{found}/{d}')):
            if f.endswith('-looks.tsv'): looks += rows(f'{found}/{d}/{f}')
            elif f.endswith('.tsv'):
                rs = [r for r in rows(f'{found}/{d}/{f}') if (d[7:], r['sample']) not in no]; sets.setdefault((kind, build), []).append((order, rs))
                if '-again-' in d: once |= {(kind, build, r['sample']) for r in rs}
    for (kind, build), tables in sets.items():
        all = join(tables); held = kind.startswith('held'); head = ['sample', 'sha256', 'result'] if held else ['sample', 'group', 'sha256', 'size', 'baseline', 'result', 'other_sha256', 'attempts', 'saved_again', 'build', 'program_sha256', 'installer_sha256', 'windows', 'code_page', 'locale', 'commit', 'run']; count = {}
        file = f'anytone-rdt-d578uv-hashes-{FILE[kind]}-{build}.tsv'; before = {r['sample']: r['sha256'] for r in rows(f'{HERE}/{file}')} if os.path.exists(f'{HERE}/{file}') else {}; again = [n for n in all if n in before]
        if again: other_day = [n for n in again if (all[n].get('forward') or all[n]['backward'])['sha256'] != before[n]]; bad += len(other_day); print(kind, build, 'made before:', len(again), 'now with another hash:', other_day)
        with open(f'{out}/{file}', 'w', encoding='utf-8', newline='\n') as f:
            f.write('\t'.join(head) + '\n')
            for name in sorted(all):
                two = all[name]; v = verdict(two, (kind, build, name) in once); count[v] = count.get(v, 0) + 1; r = two.get('forward') or two['backward']; other = two.get('backward', {}); bad += v not in ('same', 'one runner')
                more = dict(result=v, other_sha256='' if v == 'same' else other.get('sha256', ''), **({k: r[k] + '/' + other[k] for k in ('commit', 'run') if k in r and other and r[k] != other.get(k)}), attempts='/'.join(two.get(o, {}).get('attempt', '-') for o in ('forward', 'backward')))
                f.write('\t'.join({**r, **more}.get(h, '') for h in head) + '\n')
        print(kind, build, count)
    if not sets: raise SystemExit('no tables')
    if looks:                                                 # every look of both runners, also where they differ
        looks.sort(key=lambda r: (r['build'], r['sample'].split('-')[:3], r['runner'], int(r['number'])))
        with open(f'{out}/anytone-rdt-d578uv-tick-looks.tsv', 'w', encoding='utf-8', newline='\n') as f: f.write('\t'.join(looks[0]) + '\n' + ''.join('\t'.join(r.values()) + '\n' for r in looks))
    made = {k: {n: (r.get('forward') or r['backward'])['sha256'] for n, r in join(v).items()} for k, v in sets.items()}
    for kind in FILE:
        main = made.get((kind, 'main'), {}) or {r['sample']: r['sha256'] for f in [f'{HERE}/anytone-rdt-d578uv-hashes-{FILE[kind]}-main.tsv'] if os.path.exists(f) for r in rows(f)}
        for (k, build), own in made.items():                  # the same samples made in other jobs or by another build: is the file the same as that of the main build?
            both = [n for n in own if n in main] if k == kind and build != 'main' else []
            if both: other = [n for n in both if own[n] != main[n]]; print(kind, build, 'and main:', len(both), 'samples in both, not the same:', len(other), other[:40]); bad += len(other) if build.startswith('main') else 0
    sys.exit(1 if bad else 0)
if __name__ == '__main__': main()
