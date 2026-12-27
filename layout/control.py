#!/usr/bin/env python3
"""Step 2 of section 8: two plain runs must be equal, and in a run with random bytes in front every position must move by their number.

    python3 control.py PLAIN.json SECOND.json PADDED.json
"""
import json
import sys


def walk(a, b, by, path='', count=None):
    """Compares two layouts. Values under 'position' have to differ by `by`, everything else has to be equal."""
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            yield path, sorted(set(a) ^ set(b)), ''
            return
        for k in a:
            if k == 'position':
                count[0] += 1
                if b[k] - a[k] != by:
                    yield path + '/position', a[k], b[k]
            elif k == 'file_size':
                if b[k] - a[k] != by:
                    yield path + '/file_size', a[k], b[k]
            elif k in ('also_fits', 'fits_but_overlaps'):  # texts with a position at the end
                x = [int(t.rsplit(' ', 1)[1]) for t in a[k]]
                y = [int(t.rsplit(' ', 1)[1]) for t in b[k]]
                if [q - p for p, q in zip(x, y)] not in ([by] * len(x), [0] * len(x)):
                    yield path + '/' + k, a[k], b[k]
            else:
                yield from walk(a[k], b[k], by, path + '/' + str(k), count)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            yield path, len(a), len(b)
            return
        for i, (x, y) in enumerate(zip(a, b)):
            yield from walk(x, y, by, '%s[%d]' % (path, i), count)
    elif a != b:
        yield path, a, b


plain, again, padded = (json.load(open(p)) for p in sys.argv[1:4])
print('two plain runs equal:', plain == again)
by = padded['file_size'] - plain['file_size']
# the bytes in front are constant: they make the first constant run longer, or a run of their own
c0, c1 = plain.pop('constant'), padded.pop('constant')
plain.get('bytes', {}).pop('constant_outside_records'), padded.get('bytes', {}).pop('constant_outside_records')
n = [0]
bad = list(walk(plain, padded, by, count=n))
last = lambda c: [x['position'] + x['size'] for x in c]
tail = [(x['size'], x['sha256']) for x in c0[1:]] == [(x['size'], x['sha256']) for x in c1[1:]]
print('bytes in front: %d' % by)
print('positions compared: %d fields and marks, %d constant runs' % (n[0], len(c0)))
print('constant runs: ends move by the same number: %s, content of all but the first the same: %s' % (
    [q - p for p, q in zip(last(c0), last(c1))] == [by] * len(c0), tail))
print('mismatches: %d' % len(bad))
for x in bad[:50]:
    print(' ', x)
sys.exit(bool(bad) or not tail)
