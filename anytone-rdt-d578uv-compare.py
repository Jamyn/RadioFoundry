# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""compare.py <folder with the tables of all jobs> <output folder>: puts the tables of the two runners side by side. A sample is accepted only if both made it with the same SHA-256.
Tables of samples that are held back hold only names and hashes. Ends with an error if a sample failed, is missing on one runner or differs, also from the table of an earlier run that is on the branch, or from the same sample made by the main build in other jobs. Whether another build makes the same file is only told."""
import csv, os, sys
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
def main():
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
