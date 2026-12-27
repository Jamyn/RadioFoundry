#!/usr/bin/env python3
"""Decodes every sample of a bundle with the frozen decoder and compares it with what the CPS exported and showed (RULES.md).

    python3 -I check.py BUNDLE [WINDOWS.csv.gz]      the second file replaces the windows.csv of each group
"""
import collections
import csv
import glob
import gzip
import hashlib
import io
import multiprocessing
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FROZEN = '71f11531d35df0e923d21d564d786380df84f5257c20192dd0c84fe12ee49a05'
SIX = ['APRS.csv', 'Channels.csv', 'Contacts.csv', 'DTMF.csv', 'TG_Lists.csv', 'Zones.csv']
EDITS = ('Channels>', 'Contacts>', 'TG Lists>', 'Zones>', 'APRS>')
sys.path.insert(0, os.path.join(HERE, '..', 'layout'))
import decoder  # noqa: E402

csv.field_size_limit(10 ** 9)
ROOT = sys.argv[1]


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def load_windows():
    """{'GROUP/SAMPLE': {(window, row, field): (shown, result)}}"""
    out = collections.defaultdict(dict)
    if len(sys.argv) > 2:
        with gzip.open(sys.argv[2], 'rt', encoding='utf-8-sig', newline='') as f:
            texts = [(None, f.read())]
    else:
        texts = []
        for p in sorted(glob.glob(ROOT + '/*/windows.csv')):
            with open(p, encoding='utf-8-sig', newline='') as f:
                texts.append((os.path.basename(os.path.dirname(p)), f.read()))
    for group, text in texts:
        for r in csv.DictReader(io.StringIO(text)):
            out[(group or r['Group']) + '/' + r['File']][r['Window'], r['Row'], r['Field']] = r['Shown'], r['Result']
    return out


WINDOWS = load_windows()


def one(path):
    n = os.path.relpath(path, ROOT)[:-4]
    count, bad = collections.Counter(), []
    with open(path, 'rb') as f:
        data = f.read()
    try:
        files, windows, warnings = decoder.decode(data)
    except decoder.Refused as e:
        return n, collections.Counter(refused=1), [('refused', str(e))], []
    count['decoded'] += 1
    names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, n, '*.csv')))
    if names and names != SIX:
        raise ValueError('%s has other CSV files: %s' % (n, names))  # sys.exit would hang the pool
    count['without CSV files'] += not names
    numbers = []  # the channel numbers in the order of the CPS's own list
    if names:
        with open(os.path.join(ROOT, n, 'Channels.csv'), encoding='utf-8', newline='') as f:
            numbers = [x.split(',')[0] for x in f.read().split('\r\n')[1:] if x]
    for name in names:
        with open(os.path.join(ROOT, n, name), encoding='utf-8', newline='') as f:
            want = f.read()
        count['csv'] += 1
        count['cells'] += want.count(',') + want.count('\r\n')
        if files[name] == want:
            count['csv equal'] += 1
            continue
        a, b = want.split('\r\n'), files[name].split('\r\n')
        head = a[0].split(',')
        if len(a) != len(b):
            bad.append((name, 'lines: CPS %d, decoder %d' % (len(a), len(b))))
        for i, (x, y) in enumerate(zip(a, b)):
            x, y = x.split(','), y.split(',')
            if len(x) != len(y):
                bad.append((name, 'line %d: CPS %d cells, decoder %d' % (i + 1, len(x), len(y))))
            count['cells that differ only by a tab in front'] += sum(u != v and u.lstrip('\t') == v.lstrip('\t') for u, v in zip(x, y))
            bad += [(name, 'line %d, %s: CPS %r, decoder %r' % (i + 1, head[j] if j < len(head) else j, u, v))
                    for j, (u, v) in enumerate(zip(x, y)) if u != v]
    # Row is the place in the CPS's list. Only when the CPS left out a row without a name is it the channel's number (samples.ps1, EachChannel)
    rows = [int(row) for window, row, _ in WINDOWS.get(n, {}) if window == 'Channel window']
    by_place = numbers and max(rows, default=0) <= len(numbers)
    for (window, row, field), (shown, result) in WINDOWS.get(n, {}).items():
        if result == 'not offered':
            count['window values not offered'] += 1
        elif window == 'file':
            count['notes on equal files'] += 1
        elif window.startswith(EDITS):
            count['edits, seen in the CSV files'] += 1
        else:
            w = windows.get(window, {})
            if window == 'Channel window':
                w = w.get(numbers[int(row) - 1] if by_place else row, {})
            got = w.get(field)
            count['window values'] += 1
            count['  ' + window] += 1
            if got == shown:
                count['window values equal'] += 1
            else:
                bad.append((window, '%s%s: CPS shows %r, decoder %r' % ('row %s, ' % row if row else '', field, shown, got)))
    return n, count, bad, warnings


def main():
    if sha(decoder.__file__) != FROZEN:
        sys.exit('this is not the frozen decoder')
    with open(ROOT + '/SHA256SUMS', encoding='utf-8') as f:
        sums = [x.rstrip('\n').split('  ', 1) for x in f]
    for want, p in sums:
        if sha(os.path.join(ROOT, p)) != want:
            sys.exit('wrong hash: ' + p)
    paths = sorted(glob.glob(ROOT + '/*/*.g77'))
    if {os.path.relpath(p, ROOT) for p in paths} != {p for _, p in sums if p.endswith('.g77')}:
        sys.exit('the samples are not those of SHA256SUMS')
    with multiprocessing.Pool() as pool:
        res = pool.map(one, paths, chunksize=8)
    total = collections.Counter({'samples': len(res), 'refused': 0, 'csv': 0, 'csv equal': 0, 'window values': 0, 'window values equal': 0})
    groups = collections.defaultdict(collections.Counter)
    for n, c, _, _ in res:
        for k, v in c.items():
            total[k] += v
            groups[n.split('/')[0]][k] += v
    bad = [(n,) + b for n, _, bs, _ in res for b in bs]
    without = [d for d in sorted(glob.glob(ROOT + '/*/*/')) if not os.path.exists(d.rstrip('/') + '.g77')]
    print('Decoder %s\nBundle: %s of SHA256SUMS, %d hashes right' % (FROZEN, sha(ROOT + '/SHA256SUMS'), len(sums)))
    for k in ('samples', 'decoded', 'refused', 'without CSV files', 'csv', 'csv equal', 'cells', 'cells that differ only by a tab in front', 'window values', 'window values equal',
              'window values not offered', 'edits, seen in the CSV files', 'notes on equal files'):
        print('%-42s %d' % (k, total[k]))
    for k in sorted(k for k in total if k.startswith('  ')):
        print('%-42s %d' % (k, total[k]))
    if len(groups) < 5:
        for g, c in sorted(groups.items()):
            print('%s: %d decoded, %d of %d CSV files equal, %d of %d window values equal' % (
                g, c['decoded'], c['csv equal'], c['csv'], c['window values equal'], c['window values']))
    print('Folders without a .g77: %s' % (', '.join(os.path.relpath(d, ROOT) for d in without) or 'none'))
    print('\nDifferences: %d' % len(bad))
    for b in bad:
        print('  ' + ' | '.join(b))
    warn = [(n, w) for n, _, _, ws in res for w in ws]
    print('\nWarnings of the decoder: %d' % len(warn))
    for n, w in warn:
        print('  %s | %s' % (n, w))
    ok = not bad and total['decoded'] == len(res) and total['window values'] and total['csv'] == 6 * len(res)
    print('\n' + ('PASSED' if ok else 'NOT PASSED'))
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
