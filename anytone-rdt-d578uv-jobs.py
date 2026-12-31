# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""jobs.py <request file>: turns the request for a run into the list of its jobs, as JSON for the workflow. Every line of the request is a set of samples:
kind (open, held or held2, the second set that is held back, tick, those about one box of a window, long, those with a long list of digital contacts, held3, the third set that is held back, rehearsal3, its rehearsal, or wanted3, the last ones that were asked for), groups (all, or names with commas, or ids= and names of samples), how many of each group (all or a number), jobs, build, and the build that opens the files afterwards, or none. Every set is made twice, on two runners, in opposite order; a seventh word, forward or backward, asks for that one only, for samples that the other runner has made in an earlier run. The line `titles all all 1 main none` makes no samples, only pictures of two title bars."""
import json, sys
def jobs(text):
    out = []
    for line in text.splitlines():
        if not line.strip() or line.startswith('#'): continue
        if line.split()[0] == 'titles':                       # no samples: pictures of two title bars, on one runner
            if line.split() != ['titles', 'all', 'all', '1', 'main', 'none']: raise ValueError(line)
            out.append(dict(name='titles', kind='titles', groups='all', few='all', part='0/1', order='forward', build='main', then='none', samples='none')); continue
        kind, groups, few, n, build, then, *one = line.split(); named = groups.startswith('ids=')
        if kind not in ('open', 'held', 'held2', 'tick', 'long', 'held3', 'rehearsal3', 'wanted3') or build not in ('main', 'second', 'control') or then not in ('none', 'second', 'control') or not (few == 'all' or few.isdigit()): raise ValueError(line)
        if one and (one not in (['forward'], ['backward']) or not named): raise ValueError(line)
        for i in range(int(n)):
            for order in one or ('forward', 'backward'):
                name = f'{kind}-{build}{"" if then == "none" else "_" + then}-{"again" if one else "named" if named else groups.replace(",", "_")}-{i + 1}of{n}-{order}'
                out.append(dict(name=name, kind=kind, groups=groups, few=few, part=f'{i}/{n}', order=order, build=build, then=then, samples='samples-held-back-3-' + name[6:] if kind == 'held3' else 'samples-held-back-' + name if kind.startswith('held') else 'samples-' + name))
    if len({j['name'] for j in out}) != len(out) or not 0 < len(out) <= 250: raise ValueError(f'{len(out)} jobs')
    return out
if __name__ == '__main__': print('matrix=' + json.dumps(dict(include=jobs(open(sys.argv[1], encoding='utf-8').read()))))
