#!/usr/bin/env python3
"""Decodes every sample with decoder.py and compares it with the CPS's exports, byte for byte, and with results.csv.

    python3 selftest.py [BUNDLE] > selftest.txt
"""
import collections
import csv
import glob
import json
import multiprocessing
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.environ.get('DECODER_DIR') or os.path.dirname(os.path.abspath(__file__)))
import decoder  # noqa: E402

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/bundle'
ONLY = sys.argv[2] if len(sys.argv) > 2 else ''  # a pattern for GROUP/NAME, to test on a part
csv.field_size_limit(10 ** 9)


def load():
    want = collections.defaultdict(list)
    with open(os.path.join(ROOT, 'results.csv'), newline='', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if not r['File'].endswith('.csv'):
                want[r['Group'] + '/' + r['Sample']].append(r)
    return want


WANT = load()


def one(path):
    """(sample, files compared, files equal, cells compared, window values compared, mismatches, warnings)"""
    n = os.path.relpath(path, ROOT)[:-4]
    with open(path, 'rb') as f:
        data = f.read()
    try:
        files, windows, warnings = decoder.decode(data)
    except decoder.Refused as e:
        return n, 0, 0, 0, 0, [('refused', str(e))], []
    bad, seen, equal, cells, vals = [], 0, 0, 0, 0
    d = os.path.join(ROOT, n)
    if os.path.isdir(d):
        for p in sorted(glob.glob(d + '/*.csv')):
            name = os.path.basename(p)
            with open(p, encoding='utf-8', newline='') as f:
                want = f.read()
            got = files.get(name)
            seen += 1
            cells += want.count(',') + want.count('\r\n')
            if got == want:
                equal += 1
                continue
            a, b = want.split('\r\n'), (got or '').split('\r\n')
            if len(a) != len(b):
                bad.append((name, 'lines: CPS %d, decoder %d' % (len(a), len(b))))
            for i, (x, y) in enumerate(zip(a, b)):
                if x != y:
                    for j, (u, v) in enumerate(zip(x.split(','), y.split(','))):
                        if u != v:
                            bad.append((name, 'line %d cell %d: CPS %r, decoder %r' % (i + 1, j + 1, u, v)))
    for r in WANT.get(n, []):
        w = windows.get(r['File'], {})
        if r['File'] == 'Channel window':
            w = w.get(r['Row'], {})
        got = w.get(r['Field'])
        vals += 1
        if got != r['Exported'] and not (got is None and r['Result'] == 'missing'):
            bad.append((r['File'], '%s: entered %r, CPS shows %r, decoder %r' % (r['Field'], r['Entered'], r['Exported'], got)))
    return n, seen, equal, cells, vals, bad, warnings


def refusals():
    """Damaged copies have to be refused by the program itself."""
    src = sorted(glob.glob(ROOT + '/*/*.g77'))[0]
    with open(src, 'rb') as f:
        good = f.read()
    y = decoder.LAYOUT
    ch = next(e for e in y['lists'] if e['number_column'])
    p = ch['blocks'][0]['position']
    typ = next(j for j in ch['fields'] if 'Frequency' in j['name'])
    c = y['constant'][0]['position']

    def put(at, x):
        return good[:at] + bytes([x]) + good[at + 1:]

    cases = [('unchanged', good, 0), ('one byte short', good[:-1], 2), ('one byte more', good + b'\0', 2), ('empty', b'', 2),
             ('a constant byte changed', put(c, good[c] ^ 1), 2), ('frequency with a digit above 9', put(p + typ['offset'], 0xfa), 2),
             ('a reference to an unused record', put(p + next(j for j in ch['fields'] if j['name'] == 'TG List')['offset'], 70), 2),
             ('random bytes', os.urandom(len(good)), 2)]
    here = os.path.dirname(os.path.abspath(__file__))
    with tempfile.TemporaryDirectory() as t:
        for name, data, want in cases:
            f, out = os.path.join(t, 'x.g77'), os.path.join(t, 'out')
            with open(f, 'wb') as h:
                h.write(data)
            subprocess.run(['rm', '-rf', out], check=True)
            r = subprocess.run([sys.executable, '-I', os.path.join(here, 'decoder.py'), f, out], capture_output=True, text=True)
            ok = r.returncode == want and os.path.isdir(out) == (want == 0)
            print('  %-34s exit %d %s %s' % (name, r.returncode, 'ok' if ok else 'WRONG', re.sub(r'\s+', ' ', r.stderr)[:110]))


def main():
    paths = sorted(glob.glob(ROOT + '/**/*.g77', recursive=True))
    paths = [p for p in paths if re.search(ONLY, os.path.relpath(p, ROOT)[:-4])]
    with multiprocessing.Pool() as pool:
        res = pool.map(one, paths, chunksize=40)
    print('Samples decoded: %d of %d, refused: %d' % (sum(1 for r in res if r[5][:1] == [] or r[5][0][0] != 'refused'), len(res),
                                                      sum(1 for r in res if r[5] and r[5][0][0] == 'refused')))
    print('CSV files compared byte for byte: %d, equal: %d (%d cells)' % (sum(r[1] for r in res), sum(r[2] for r in res), sum(r[3] for r in res)))
    print('Values of windows compared with results.csv: %d' % sum(r[4] for r in res))
    bad = [(r[0],) + b for r in res for b in r[5]]
    print('Mismatches: %d' % len(bad))
    print()
    print('Every mismatch:')
    for b in bad:
        print('  %s | %s | %s' % b)
    print()
    print('Warnings of the decoder: %d' % sum(len(r[6]) for r in res))
    for r in res:
        for w in r[6][:3]:
            print('  %s | %s' % (r[0], w))
    print()
    print('Refusals (exit 2 and no output wanted, apart from the first):')
    refusals()


if __name__ == '__main__':
    main()
