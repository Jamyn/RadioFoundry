# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Writes the made-up input for every sample in PLAN.md, and the steps the CPS is taken through.

make_samples.py <blank export> <destination> <group> [smoke]

For each group: <destination>/<set>/*.csv (CSV sets to import), steps.json (what samples.ps1 does) and manifest.csv.
The same command always writes the same bytes. Column names and defaults come from the CPS's own export of a blank codeplug.
"""
import csv, itertools, json, os, random, re, sys

MODES = {'D': 'Digital', 'A': 'Analog', 'F': 'FM Broadcast', 'M': 'AM'}
TYPE2 = 'MD-9600/RT-90,MD-UV380/RT-3S,DM-1701/RT-84,MD-2017/RT-82'
TYPES = ['GD77/GD77S/DM1801/RD5R', TYPE2, 'DM32/UV008']
FILES = ['APRS', 'Channels', 'Contacts', 'DTMF', 'TG_Lists', 'Zones']
CTCSS = '67.0 69.3 71.9 74.4 77.0 79.7 82.5 85.4 88.5 91.5 94.8 97.4 100.0 103.5 107.2 110.9 114.8 118.8 123.0 127.3 131.8 136.5 141.3 146.2 ' \
        '151.4 156.7 159.8 162.2 165.5 167.9 171.3 173.8 177.3 179.9 183.5 186.2 189.9 192.8 196.6 199.5 203.5 206.5 210.7 218.1 225.7 229.1 233.6 241.8 250.3 254.1'.split()
FLAGS = {'Rx Only': 'Yes', 'Zone Skip': 'Yes', 'All Skip': 'Yes', 'VOX': 'On', 'No Beep': 'Yes', 'No Eco': 'Yes', 'Use Location': 'Yes'}
TA = ['Off', 'APRS', 'Text', 'APRS+Text']
SQUELCH = ['Disabled', 'Open'] + [f'{n}%' for n in range(5, 100, 5)] + ['Closed']
POWER = ['Master'] + [f'P{n}' for n in range(1, 10)] + ['-W+']
TOT = [str(n) for n in range(0, 496, 15)]
CC = [str(n) for n in range(16)]
BANDS = [(80, 282), (380, 564)]      # what the CPS accepted in the pilot; it moves other values to the nearest edge
UNISSUED = ['T', 'T3', 'T3S', 'T3ST', 'T3STX', 'T3ST0X', 'T3ST00X', 'T3ST000X']


def tones_of(survey):
    """All 217 choices of the tone list, in the CPS's own order and words."""
    for line in open(survey, encoding='utf-8'):
        if ' 217 choices: ' in line: return line.split(' choices: ', 1)[1].strip().split(' | ')
    raise ValueError('no tone list in the survey')


def uniq(values): return list(dict.fromkeys(values))


def freqs():
    """145.00000 with every digit position taken through 0-9 where a band allows, both edges of each band, and 50 even steps."""
    out = []
    for p in range(8):
        for d in '0123456789':
            s = '14500000'; s = s[:p] + d + s[p + 1:]; v = int(s) / 1e5
            if any(a <= v <= b for a, b in BANDS): out.append(v)
    for a, b in BANDS: out += [a, a + 0.00001, b - 0.00001, b]
    span = (282 - 80) + (564 - 380)
    for i in range(50):
        x = 80 + span * i / 49
        out.append(round(x if x <= 282 else x - 282 + 380, 5))
    return uniq(f'{v:.5f}' for v in out)


def ids(top=9999999): return uniq(str(v) for v in [1, *(2 ** n for n in range(24)), *(10 ** n for n in range(8)), 9999999, 16777215, 99999999] if v <= max(top, 99999999))


def coords(limit):
    vals = ['0'] + [f'{s}{v}' for s in ('', '-') for v in (1, 10, limit // 2, limit)]
    vals += [f'{s}{limit}.0001' for s in ('', '-')]
    for place in range(1, 6): vals += [f'{d / 10 ** place:.{place}f}' for d in range(1, 10)]
    vals += [f'{-limit + 2 * limit * i / 49:.4f}' for i in range(50)]
    return uniq(vals)


def names(top=20):
    """Lengths, every printable ASCII character, a few others, and spaces at the ends."""
    v = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ'[:n] for n in range(0, top + 1)]
    v += [f'x{chr(c)}y{c}' for c in range(32, 127)]
    v += ['é1', 'ü2', 'ß3', 'Ж4', '中5', '€6', ' lead', 'trail ', '  two']
    return v


def pairs(factors, seed):
    """Rows in which every pair of values from two different factors appears at least once."""
    rng = random.Random(seed); keys = list(factors); idx = {k: range(len(factors[k])) for k in keys}
    left = {(a, i, b, j) for a, b in itertools.combinations(range(len(keys)), 2) for i in idx[keys[a]] for j in idx[keys[b]]}
    order = sorted(left); rng.shuffle(order); rows = []; at = 0
    while left:
        while order[at] not in left: at += 1
        a, i, b, j = order[at]; row = {a: i, b: j}
        rest = [k for k in range(len(keys)) if k not in row]; rng.shuffle(rest)
        for k in rest:
            best, n = [], -1
            for v in idx[keys[k]]:
                c = sum(((x, row[x], k, v) if x < k else (k, v, x, row[x])) in left for x in row)
                if c > n: best, n = [v], c
                elif c == n: best.append(v)
            row[k] = rng.choice(best)
        for x, y in itertools.combinations(range(len(keys)), 2): left.discard((x, row[x], y, row[y]))
        rows.append({keys[k]: factors[keys[k]][row[k]] for k in range(len(keys))})
    return rows


class Group:
    def __init__(self, blank, dst):
        self.dst = dst; self.steps = []; self.manifest = []; self.head = {}; self.blank = {}
        for f in FILES:
            with open(f'{blank}/{f}.csv', encoding='utf-8-sig', newline='') as h: rows = list(csv.reader(h))
            self.head[f] = rows[0]; self.blank[f] = [dict(zip(rows[0], [c.strip() for c in r])) for r in rows[1:]]

    # --- rows ---
    def digital(self, **c): return self.row('Digital', c)
    def analogue(self, **c): return self.row('Analogue', c)

    def row(self, kind, c):
        h = self.head['Channels']; r = dict.fromkeys(h, '')
        r.update({'Channel Type': kind, 'Rx Frequency': '145.00000', 'Tx Frequency': '145.00000', 'Power': 'Master', 'Rx Only': 'No', 'Zone Skip': 'No', 'All Skip': 'No',
                  'TOT': '0', 'VOX': 'Off', 'No Beep': 'No', 'No Eco': 'No', 'APRS': 'None', 'Latitude': '0', 'Longitude': '0', 'Use Location': 'No'})
        if kind == 'Digital': r.update({'Colour Code': '1', 'Timeslot': '1', 'Contact': 'None', 'TG List': 'None', 'DMR ID': 'None', 'TS1_TA_Tx': 'Off', 'TS2_TA_Tx ID': 'Off'})
        else: r.update({'Bandwidth (kHz)': '12.5', 'RX Tone': 'None', 'TX Tone': 'None', 'Squelch': 'Disabled'})
        r.update(c); return r

    def contacts(self, n): return [{'Contact Name': f'C{i:04}', 'ID': str(100000 + i), 'ID Type': 'Group', 'TS Override': 'Disabled'} for i in range(1, n + 1)]
    def members(self, file, name, items):
        h = self.head[file]; return dict(zip(h, [name] + list(items) + [''] * (len(h) - 1 - len(items))))
    def tglists(self, n, of=('C0001', 'C0002')): return [self.members('TG_Lists', f'G{i:03}', of) for i in range(1, n + 1)]
    def zones(self, n, of): return [self.members('Zones', f'Z{i:03}', of) for i in range(1, n + 1)]
    def dtmf(self, n): return [{'Contact Name': f'T{i:03}', 'Code': f'{i:04}'} for i in range(1, n + 1)]
    def aprs(self, n, **c):
        base = dict(zip(self.head['APRS'], ['', '7', 'WIDE1', '1', 'WIDE2', '1', '0', '15', '', '0', 'False', '0', '0', '', 'False', '0'])); base.update(c)
        return [dict(base, **{self.head['APRS'][0]: f'APRS{i}'}) for i in range(1, n + 1)]

    def channels(self, rows, numbers=None):
        for i, r in enumerate(rows): r['Channel Number'] = str(numbers[i] if numbers else i + 1)
        return rows

    # --- output ---
    def write(self, name, **files):
        """A CSV set; a file that isn't given is written with its header only."""
        os.makedirs(f'{self.dst}/in-{name}')
        for f in FILES:
            with open(f'{self.dst}/in-{name}/{f}.csv', 'w', encoding='utf-8', newline='') as h:
                w = csv.DictWriter(h, self.head[f], lineterminator='\r\n'); w.writeheader(); w.writerows(files.get(f, []))

    def tests(self, sample, file, rows, items):
        """items: (row index, test, field, baseline)"""
        for i, test, field, base in items: self.manifest.append([sample, file, i + 1, next(iter(rows[i].values())) if file != 'Channels.csv' else rows[i]['Channel Name'], test, field, base, rows[i][field]])

    def sample(self, name, steps, **more): self.steps.append(dict(sample=name, steps=steps, **more))
    def imported(self, name, extra=(), tail=()):
        self.sample(name, [['new'], ['import', name], *extra, ['save', name], ['export', name], *tail], compare=name)

    def finish(self, smoke=False):
        if smoke: self.smoke()
        for s in self.steps:       # every value typed into a window gets a line too
            now = {}
            for st in s['steps']:
                if st[0] in ('set', 'settree'):
                    *where, label, nth, v, file, test = st[1:]; key = (tuple(where), label, nth)
                    if test == 'base': now[key] = v
                    self.manifest.append([file, '>'.join(where), '', '', test, label + (f' ({nth})' if nth > 1 else ''), 'the first value', v])
        with open(f'{self.dst}/steps.json', 'w', encoding='utf-8', newline='\n') as h: json.dump(self.steps, h, ensure_ascii=True, indent=0)
        with open(f'{self.dst}/manifest.csv', 'w', encoding='utf-8', newline='') as h:
            w = csv.writer(h, lineterminator='\r\n'); w.writerow('Sample,File,Row,Name,Test,Field,Baseline,Entered'.split(',')); w.writerows(self.manifest)


    def smoke(self):
        """Keeps one sample of each kind and the first and last value of each field, to try the runner."""
        seen, keep = set(), []
        for s in self.steps:
            n = s['sample']; kind = n if n[0] in 'AHG' or n.startswith('C4-') else re.match(r'[A-Z]+\d*[a-z]*', n)[0] + ('type' if 'type' in n else '')
            if kind in seen or (n[0] == 'H' and 'all-but-one' in n) or re.match(r'B(6|13)?-\d-[FM]', n): continue
            seen.add(kind); count = {}; steps = []; last = None; total = {}
            for st in s['steps']:
                if st[0] in ('set', 'settree') and st[-1] != 'base': k = tuple(map(str, st[1:-3])); total[k] = total.get(k, 0) + 1
            for st in s['steps']:
                if st[0] in ('set', 'settree') and st[-1] != 'base':
                    k = tuple(map(str, st[1:-3])); count[k] = count.get(k, 0) + 1
                    if 1 < count[k] < total[k]: continue
                    last = st
                if st[0] == 'open' and last and st[1].startswith('E'): st = ['open', last[-2]]
                if st[0].startswith('readback') and last: st = [st[0], *last[1:-2]]
                steps.append(st)
            keep.append(dict(s, steps=steps))
        names = {s['sample'] for s in keep}; self.steps = keep; self.manifest = [m for m in self.manifest if m[0] in names]


def full(g, chans, nc=1024): return dict(Contacts=g.contacts(nc), TG_Lists=g.tglists(76), Zones=g.zones(1, chans), DTMF=g.dtmf(1), APRS=g.aprs(8))


# ---------------------------------------------------------------- A
def group_A(g, tones):
    g.sample('A1', [['new'], ['save', 'A1-1'], ['save', 'A1-2'], ['restart'], ['new'], ['save', 'A1-3'], ['same', 'A1-1', 'A1-2'], ['same', 'A1-1', 'A1-3']])
    for i, t in enumerate(TYPES): g.sample(f'A2-{i + 1}', [['radio', t], ['new'], ['save', f'A2-{i + 1}'], ['export', f'A2-{i + 1}']])
    g.sample('A2', [['radio', TYPE2]])
    ch = lambda n: g.channels([g.digital(**{'Channel Name': f'Ch{i:04}'}) for i in range(1, n + 1)])
    small, big = ch(3), ch(1024)
    g.write('A3-small', Channels=small, Contacts=g.contacts(3), TG_Lists=g.tglists(1), Zones=g.zones(1, ['Ch0001']))
    g.write('A3-full', Channels=big, Contacts=g.contacts(1024), TG_Lists=g.tglists(76), Zones=g.zones(68, ['Ch0001', 'Ch1024']), DTMF=g.dtmf(63), APRS=g.aprs(8))
    g.sample('A3', [['new'], ['import', 'A3-small'], ['save', 'A3-after-new'], ['export', 'A3-after-new'], ['new'], ['import', 'A3-full'], ['save', 'A3-full'], ['export', 'A3-full'], ['import', 'A3-small'], ['save', 'A3-over-full'], ['export', 'A3-over-full']])
    g.sample('A4', [['new'], ['import', 'A3-full'], ['save', 'A4-1'], ['new'], ['open', 'A4-1'], ['save', 'A4-2'], ['same', 'A4-1', 'A4-2']])
    g.write('A5-empty')
    g.sample('A5', [['new'], ['import', 'A3-full'], ['append', 'A5-empty'], ['save', 'A5'], ['export', 'A5']])


# ---------------------------------------------------------------- B
def channel_tests(g, kind, tones):
    """(test, {field: value}) for one kind of channel"""
    t = []; one = lambda test, f, vals: t.extend((test, {f: v}) for v in vals)
    one('B1', 'Rx Frequency', freqs()); one('B1', 'Tx Frequency', freqs())
    one('B2', 'Bandwidth (kHz)', ['12.5', '25']); one('B2', 'Timeslot', ['1', '2']); one('B2', 'Colour Code', CC)
    one('B3', 'Contact', ['C0001', 'C0002', 'C1024']); one('B3', 'TG List', ['G001', 'G002', 'G076']); one('B3', 'APRS', [f'APRS{i}' for i in range(1, 9)])
    one('B4', 'DMR ID', ids()); t += [('B5', {'TS1_TA_Tx': a, 'TS2_TA_Tx ID': b}) for a in TA for b in TA]
    one('B7', 'Squelch', SQUELCH); one('B7', 'Power', POWER); one('B8', 'TOT', TOT)
    t += [('B9', {k: FLAGS[k] for k in c}) for n in (1, 2) for c in itertools.combinations(FLAGS, n)]
    one('B10', 'Latitude', coords(90)); one('B10', 'Longitude', coords(180))
    return t


def pair_factors(g, kind, tones):
    f = {'Power': POWER, 'TOT': TOT, **{k: ['No' if v == 'Yes' else 'Off', v] for k, v in FLAGS.items()}}
    few = ['None', tones[1], '100.0', '151.4', '203.5', next(x for x in reversed(tones) if x[0] != 'D'), 'D023N', 'D023I', 'D365N', 'D365I', 'D754N', 'D754I']
    assert all(x in tones for x in few), few
    if kind == 'Digital': f.update({'Timeslot': ['1', '2'], 'Colour Code': CC, 'TS1_TA_Tx': TA, 'TS2_TA_Tx ID': TA})
    else: f.update({'Bandwidth (kHz)': ['12.5', '25'], 'Squelch': SQUELCH, 'RX Tone': few, 'TX Tone': few})
    return f


def b_files(g, m, tests, tag):
    """The tests as files of at most 1000 rows between two baseline rows, forwards and backwards."""
    kind = 'Digital' if m == 'D' else 'Analogue'; base = g.row(kind, {}); size = 1000
    for order in ('f', 'r'):
        seq = list(enumerate(tests)); seq = seq if order == 'f' else seq[::-1]
        for part in range(0, len(seq), size):
            name = f'{tag}{part // size + 1}-{m}-{order}'; rows = [g.row(kind, {'Channel Name': 'BASE-1'})]; items = []
            for i, (test, c) in seq[part:part + size]:
                r = g.row(kind, dict({'Channel Name': f'{test}-{i:04}'}, **c)); items += [(len(rows), test, k, base[k]) for k in c]; rows.append(r)
            rows.append(g.row(kind, {'Channel Name': 'BASE-2'})); g.channels(rows)
            g.write(name, Channels=rows, **full(g, ['BASE-1', 'BASE-2'])); g.tests(name, 'Channels.csv', rows, items)
            modes(g, name, m, len(rows))


def modes(g, name, m, n):
    if m in 'DA': g.imported(name); return
    for i in range(n): g.manifest.append([name, 'Channel window', i + 1, '', 'B2', 'Mode', 'Analog', MODES[m]])
    g.imported(name, extra=[['modes', [MODES[m]] * n]], tail=[['new'], ['open', name], ['readmodes', name, n]])


def group_B(g, m, tones):
    kind = 'Digital' if m == 'D' else 'Analogue'
    b_files(g, m, channel_tests(g, kind, tones), 'B-')
    b_files(g, m, [('B6', {f: t}) for f in ('RX Tone', 'TX Tone') for t in tones], 'B6-')
    b_files(g, m, [('B13', r) for r in pairs(pair_factors(g, kind, tones), 13)], 'B13-')
    # names go in a file of their own, with nothing referring to them
    for order in ('f', 'r'):
        v = names() if order == 'f' else names()[::-1]; rows = g.channels([g.row(kind, {'Channel Name': x}) for x in ['BASE-1', *v, 'BASE-2']]); name = f'B12-{m}-{order}'
        g.write(name, Channels=rows, Contacts=g.contacts(1)); g.tests(name, 'Channels.csv', rows, [(i, 'B12', 'Channel Name', 'BASE-1') for i in range(1, len(rows) - 1)]); modes(g, name, m, len(rows))
    few = g.channels([g.row(kind, {'Channel Name': f'W{i}'}) for i in range(1, 6)])
    if m == 'A':        # what the window itself does
        g.write('BW', Channels=few)
        g.sample('BW', [['new'], ['import', 'BW'], ['save', 'BW-untouched'], ['modes', [None] * 5], ['save', 'BW-opened'], ['modes', ['FM Broadcast'] * 5], ['modes', ['Analog'] * 5], ['save', 'BW-switched-back'], ['export', 'BW-switched-back']])
    # B11: Force DMO, offered only where the CPS enables it
    g.write(f'B11-{m}', Channels=few)
    g.sample(f'B11-{m}', [['new'], ['import', f'B11-{m}'], *([['modes', [MODES[m]] * 5]] if m in 'FM' else []), ['tree', 'Channels', 'W3', [['Force DMO', 1, 'off']]], ['save', f'B11-{m}-off'],
                          ['tree', 'Channels', 'W3', [['Force DMO', 1, 'on']]], ['save', f'B11-{m}-on'], ['tree', 'Channels', 'W3', [['Force DMO', 1, 'off']]], ['save', f'B11-{m}-off-again']], test='B11')


# ---------------------------------------------------------------- C
def group_C(g, tones):
    ch = lambda nums: g.channels([g.digital(**{'Channel Name': f'Ch{i:04}'}) for i in nums], nums)
    for name, nums in {'C1-1024': range(1, 1025), 'C1-1023': range(1, 1024), 'C2-first': [1], 'C2-1023': [1023], 'C2-1024': [1024], 'C2-powers': [2 ** n for n in range(11)]}.items():
        nums = list(nums); g.write(name, Channels=ch(nums), Zones=g.zones(1, [f'Ch{nums[0]:04}', f'Ch{nums[-1]:04}'] if len(nums) > 1 else [f'Ch{nums[0]:04}'])); g.imported(name)
    rows = ch([1, 2, 3, 4]); z = g.zones(1, ['Ch0002', 'Ch0003'])
    g.write('C3-base', Channels=rows, Zones=z); g.imported('C3-base')
    g.write('C3-lines-swapped', Channels=[rows[0], rows[2], rows[1], rows[3]], Zones=z); g.imported('C3-lines-swapped')
    swap = [dict(r) for r in rows]; swap[1]['Channel Number'], swap[2]['Channel Number'] = '3', '2'
    g.write('C3-numbers-swapped', Channels=swap, Zones=z); g.imported('C3-numbers-swapped')
    for what, make, top in (('Contacts', g.contacts, 1024), ('TG_Lists', g.tglists, 76), ('Zones', lambda n: g.zones(n, ['Ch0001']), 68), ('DTMF', g.dtmf, 63), ('APRS', g.aprs, 8)):
        for n in (0, 1, 2, top):
            s = dict(Channels=ch([1, 2]), Contacts=g.contacts(2)); s[what] = make(n); name = f'C4-{what}-{n}'; g.write(name, **s); g.imported(name)
    # an import can't empty a list that the default codeplug fills
    g.sample('C4-Contacts-empty', [['new'], ['button', KW, 'Clear'], ['save', 'C4-Contacts-empty'], ['export', 'C4-Contacts-empty']])
    g.sample('C4-TG_Lists-empty', [['new'], ['treemenu', 'TG Lists', '@1', 'Delete'], ['treemenu', 'TG Lists', '@1', 'Delete'], ['save', 'C4-TG_Lists-empty'], ['export', 'C4-TG_Lists-empty']])
    refs = [1, 2, 255, 256, 257, 1023, 1024]
    rows = g.channels([g.digital(**{'Channel Name': f'RC{n:04}', 'Contact': f'C{n:04}'}) for n in refs] + [g.digital(**{'Channel Name': f'RG{n:03}', 'TG List': f'G{n:03}'}) for n in range(1, 77)])
    g.write('C5-contacts', Channels=rows, Contacts=g.contacts(1024), TG_Lists=g.tglists(76)); g.tests('C5-contacts', 'Channels.csv', rows, [(i, 'C5', 'Contact' if i < len(refs) else 'TG List', 'None') for i in range(len(rows))]); g.imported('C5-contacts')
    g.write('C5-members', Channels=ch(list(range(1, 1025))), Contacts=g.contacts(1024), TG_Lists=[g.members('TG_Lists', f'G{n:04}', [f'C{n:04}']) for n in refs], Zones=[g.members('Zones', f'Z{n:04}', [f'Ch{n:04}']) for n in refs]); g.imported('C5-members')


# ---------------------------------------------------------------- D
def group_D(g, tones):
    ch = g.channels([g.digital(**{'Channel Name': f'Ch{i:04}'}) for i in range(1, 101)])
    cn = lambda n: f'C{n:04}'; hn = lambda n: f'Ch{n:04}'
    def both(tag, file, base, tests, size, **rest):
        """tests: (test, {field: value}); a baseline row first and last"""
        key = g.head[file][0]
        for order in ('f', 'r'):
            seq = list(enumerate(tests)); seq = seq if order == 'f' else seq[::-1]
            for part in range(0, len(seq), size):
                rows = [dict(base, **{key: 'BASE-1'})]; items = []; name = f'{tag}{part // size + 1}-{order}'
                for i, (test, c) in seq[part:part + size]: rows.append(dict(base, **{key: f'{test}-{i:04}'}, **{k: v for k, v in c.items() if k != key})); rows[-1].update(c); items += [(len(rows) - 1, test, k, base[k] if k != key else 'BASE-1') for k in c]
                rows.append(dict(base, **{key: 'BASE-2'})); g.write(name, **dict(rest, **{file: rows})); g.tests(name, file + '.csv', rows, items); g.imported(name)
    one = lambda test, f, vals: [(test, {f: v}) for v in vals]
    base = {'Contact Name': '', 'ID': '100', 'ID Type': 'Group', 'TS Override': 'Disabled'}
    both('D1-', 'Contacts', base, one('D1', 'ID', ids()) + one('D1', 'ID Type', ['Group', 'Private', 'AllCall']) + one('D1', 'TS Override', ['Disabled', '1', '2']) + [('D1', {'ID Type': a, 'TS Override': b}) for a in ('Group', 'Private', 'AllCall') for b in ('Disabled', '1', '2')], 1000, Channels=ch[:1])
    both('D1n-', 'Contacts', base, one('D1', 'Contact Name', names()), 1000, Channels=ch[:1])
    lists = [[], [1], [1, 2], list(range(1, 32)), list(range(1, 33)), [2, 1], list(range(32, 0, -1)), [1, 1], [1, 2, 1], [50], [3, 1, 2]]
    zl = [[], [1], [1, 2], list(range(1, 80)), list(range(1, 81)), [2, 1], list(range(80, 0, -1)), [1, 1], [1, 2, 1], [100], [3, 1, 2]]
    for file, fn, ls in (('TG_Lists', cn, lists), ('Zones', hn, zl)):
        t = 'D2' if file == 'TG_Lists' else 'D3'
        for order in ('f', 'r'):
            rows = [g.members(file, f'{t}-{i:02}', [fn(x) for x in l]) for i, l in enumerate(ls)]; rows = rows if order == 'f' else rows[::-1]
            name = f'{t}-{order}'; g.write(name, **{'Channels': ch, 'Contacts': g.contacts(50), file: rows}); g.imported(name)
        both(f'{t}n-', file, g.members(file, '', [fn(1)]), one(t, g.head[file][0], names()), 60, Channels=ch[:1], Contacts=g.contacts(1))
    dbase = {'Contact Name': '', 'Code': '1'}
    both('D4-', 'DTMF', dbase, one('D4', 'Code', list('0123456789ABCD*#') + ['1234567890ABCD*#1234'[:n] for n in range(2, 21)]), 60, Channels=ch[:1])
    both('D4n-', 'DTMF', dbase, one('D4', 'Contact Name', names()), 60, Channels=ch[:1])


def aprs_tests(g):
    h = g.head['APRS']; one = lambda f, vals: [('D5', {f: v}) for v in vals]; n16 = [str(i) for i in range(16)]
    t = one(h[0], names()) + one('SSID', n16)
    for v in ('Via1', 'Via2'): t += one(v, names(8)) + one(f'{v} SSID', n16)
    t += one('Icon table', ['0', '1']) + one('Icon', [str(i) for i in range(94)]) + one('Comment text', names(26)) + one('Ambiguity', [str(i) for i in range(8)]) + one('Use position', ['True', 'False'])
    t += one('Latitude', coords(90)) + one('Longitude', coords(180)) + one('TX Frequency', freqs()) + one('Baud rate setting', ['0', '1'])
    return t + [('D5', {'TX Frequency': '144.80000', 'Transmit QSY': q}) for q in ('False', 'True')]


def group_D5(g, tones, part, parts):
    key = g.head['APRS'][0]; base = g.aprs(1)[0]; tests = list(enumerate(aprs_tests(g))); sets = []
    for order in ('f', 'r'):
        seq = tests if order == 'f' else tests[::-1]
        for at in range(0, len(seq), 6): sets.append((f'D5-{at // 6 + 1:03}-{order}', seq[at:at + 6]))
    for name, chunk in sets[part::parts]:
        rows = [dict(base, **{key: 'BASE1'})]; items = []
        for i, (test, c) in chunk: rows.append(dict(base, **{key: f'V{i:04}'})); rows[-1].update(c); items += [(len(rows) - 1, test, k, base[k] if k != key else 'BASE1') for k in c]
        rows.append(dict(base, **{key: 'BASE2'})); g.write(name, APRS=rows, Channels=g.channels([g.digital(**{'Channel Name': 'Ch0001', 'APRS': 'BASE1'})])); g.tests(name, 'APRS.csv', rows, items); g.imported(name)


# ---------------------------------------------------------------- E
def walk(g, name, window, cases, first, tree=None, before=()):
    """One value at a time without New in between. The baseline is saved before, between fields and at the end, and must stay the same file."""
    st = [*before, ['touch', window] if not tree else ['touchtree', *tree], ['save', f'{name}-base']]; n = 0; b = 0
    for label, nth, base, values, test in cases:
        for v in values:
            n += 1; st += [['set', window, label, nth, v, f'{name}-{n:04}', test] if not tree else ['settree', *tree, label, nth, v, f'{name}-{n:04}', test]]
        b += 1; st += [['set', window, label, nth, '@first', f'{name}-base{b:02}', 'base'] if not tree else ['settree', *tree, label, nth, '@first', f'{name}-base{b:02}', 'base'], ['same', f'{name}-base', f'{name}-base{b:02}']]
    st += [['open', f'{name}-{n:04}'], ['readback', window, *cases[-1][:2], cases[-1][3][-1]] if not tree else ['readbacktree', *tree, *cases[-1][:2], cases[-1][3][-1]]]
    g.sample(name, [['new'], *st])


def group_E(g, tones):
    i, b, l, d = 'Setting>DMR ID and callsign', 'Setting>Boot screen', 'Setting>Band limits', 'Setting>DTMF Settings'
    text = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ'[:n] for n in range(1, 21)] + ['']
    walk(g, 'E1', i, [('DMR ID', 1, '1', [x for x in ids() if x != '1'], 'E1'), ('Callsign', 1, 'GD77', UNISSUED, 'E1')], 'DMR ID')
    walk(g, 'E2', b, [('Display mode', 1, 'Text', ['Picture'], 'E2'), ('Line 1', 1, 'Radioddity', text, 'E2'), ('Line 2', 1, 'GD-77', text, 'E2'), ('Power On Password Enable', 1, 'off', ['on'], 'E2')], 'Display mode')
    walk(g, 'E2p', b, [('Power On Password', 1, '000000', ['123456', '999999', '000001'], 'E2')], None, before=[['fill', b, [['Power On Password Enable', 1, 'on']]]])
    walk(g, 'E3', l, [('VHF band limits [MHz]', 1, '136', ['140', '144'], 'E3'), ('VHF band limits [MHz]', 2, '174', ['150', '148'], 'E3'), ('UHF band limits [MHz]', 1, '400', ['410', '430'], 'E3'), ('UHF band limits [MHz]', 2, '470', ['450', '440'], 'E3')], 'VHF')
    walk(g, 'E4', d, [('First Digit Delay [ms]', 1, '500', ['0', '600', '1000'], 'E4'), ('First Digit Duration [ms]', 1, '100', ['0', '200', '1000'], 'E4'), ('*# Duration [ms]', 1, '100', ['0', '200', '1000'], 'E4'), ('DTMF Tail [ms]', 1, '500', ['0', '600', '1000'], 'E4'), ('DTMF Rate', 1, '5', ['1', '7', '10'], 'E4')], 'DTMF Rate')
    g.write('E6', Channels=g.channels([g.digital(**{'Channel Name': 'Ch0001'})]), APRS=g.aprs(2))
    q = 'Beaconing Silently'; t = ['APRS', 'APRS1']; s = [['new'], ['import', 'E6'], ['touchtree', *t], ['save', 'E6-0']]; n = 0
    for f in ([], [['Tx Freq [MHz]', 1, '144.80000']], [['Transmit QSY', 1, 'on']]):
        if f: s += [['tree', *t, f]]
        for v in ('on', 'off'): n += 1; s += [['settree', *t, q, 1, v, f'E6-{n}-{v}', 'E6']]
    g.sample('E6', s)


def vfo_cases(m, tones):
    flags = ['Scan: Zone skip', 'Scan: All skip', 'Vox', 'Rx Only', 'No Beep', 'No Eco']; pos = lambda n, skip=(): [f'#{k}' for k in range(1, n + 1) if k not in skip]; f145 = [x for x in freqs() if x != '145.00000']
    c = [('Rx Freq [MHz]', 1, '145.00000', f145, 'E5'), ('Tx Freq [MHz]', 1, '145.00000', f145, 'E5'), ('Offset Step', 1, '#5', pos(8), 'E5'), ('TOT [s]', 1, '0', TOT[1:], 'E5'), ('APRS', 1, '#1', pos(9), 'E5')]
    c += [(x, 1, 'off', ['on'], 'E5') for x in flags]
    if m == 'A': c += [('Bandwidth [KHz]', 1, '#2', ['#1', '#2'], 'E5'), ('OpenGD77 Squelch Level', 1, '#1', pos(22), 'E5')]
    if m == 'D': c += [('TG List', 1, '#1', ['#1', '#2', '#3', '#77'], 'E5'), ('Color Code', 1, '1', [x for x in CC if x != '1'], 'E5'), ('Contact', 1, '#1', ['#1', '#2', '#3', '#255', '#256', '#257', '#258', '#500', '#1024', '#1025'], 'E5'), ('Repeater Slot', 1, '#1', ['#1', '#2'], 'E5'),
                       ('TS1 Talker Alias Tx', 1, '#1', pos(4), 'E5'), ('TS2 Talker Alias Tx', 1, '#1', pos(4), 'E5'), ('Force DMO', 1, 'off', ['on'], 'E5')]
    if m == 'D': c += [('Override master DMR ID', 1, '', ids(), 'E5')]       # last: clearing it doesn't bring back the first file
    return c


def group_E5(g, v, m, tones, part=None):
    name = f'E5-{v}-{m}' + (f'{part}' if part else ''); w = f'Setting>VFOs>VFO {v}'
    g.write(name, Channels=g.channels([g.digital(**{'Channel Name': 'Ch0001'})]), Contacts=g.contacts(1024), TG_Lists=g.tglists(76), APRS=g.aprs(8))
    tone = lambda f: [(f, 1, '#1', [f'#{k}' for k in range(1, 218)], 'E5')]
    cases = {None: vfo_cases(m, tones), 1: vfo_cases(m, tones), 2: tone('Tx Tone [Hz]'), 3: tone('Rx Tone [Hz]')}[part]
    walk(g, name, w, cases, None, before=[['import', name], ['fill', w, [['Mode', 1, MODES[m]]]]])


# ---------------------------------------------------------------- G
def group_G(g, tones):
    t = [x for k in ('Digital', 'Analogue') for x in [(k, 'BASE', {})] + [(k, a, c) for a, c in channel_tests(g, k, tones) if a in ('B2', 'B5', 'B7', 'B9')]] + [('Analogue', 'BASE-F', {}), ('Analogue', 'BASE-M', {})]
    rows = g.channels([g.row(k, dict({'Channel Name': f'{a}-{i:03}'}, **c)) for i, (k, a, c) in enumerate(t)])
    g.write('G', Channels=rows, Contacts=g.contacts(1024), TG_Lists=g.tglists(76), Zones=g.zones(68, [rows[0]['Channel Name']]), DTMF=g.dtmf(63), APRS=g.aprs(8))
    md = [None] * (len(rows) - 2) + ['FM Broadcast', 'AM']
    for i, r in enumerate(TYPES):
        g.sample(f'G-{i + 1}', [['radio', r], ['new'], ['import', 'G'], ['modes', md], ['save', f'G-{i + 1}'], ['export', f'G-{i + 1}']], compare=f'G-{i + 1}', input='G')
        g.tests(f'G-{i + 1}', 'Channels.csv', rows, [(n, a, f, g.row(k, {})[f]) for n, (k, a, c) in enumerate(t) for f in c])
    g.sample('G', [['radio', TYPE2], ['same', 'G-1', 'G-2'], ['same', 'G-1', 'G-3']], soft=True)


# ---------------------------------------------------------------- H
class Book:
    """What is in the edited codeplug, so that every step names something that exists."""
    def __init__(self, g, n=20):
        c = g.contacts(n); ch = g.channels([(g.digital if i % 2 else g.analogue)(**{'Channel Name': f'Ch{i:04}'}) for i in range(1, n + 1)])
        for i, r in enumerate(ch):
            if r['Channel Type'] == 'Digital': r.update({'Contact': c[i]['Contact Name'], 'TG List': f'G{i + 1:03}', 'APRS': f'APRS{i % 8 + 1}'})
        self.set = dict(Channels=ch, Contacts=c, TG_Lists=[g.members('TG_Lists', f'G{i:03}', [f'C{(i + k) % n + 1:04}' for k in range(3)]) for i in range(1, n + 1)],
                        Zones=[g.members('Zones', f'Z{i:03}', [f'Ch{(i + k) % n + 1:04}' for k in range(3)]) for i in range(1, n + 1)], DTMF=g.dtmf(n), APRS=g.aprs(8))
        self.ch = [r['Channel Name'] for r in ch]; self.co = [r['Contact Name'] for r in c]; self.tg = [f'G{i:03}' for i in range(1, n + 1)]; self.zo = [f'Z{i:03}' for i in range(1, n + 1)]; self.ap = [f'APRS{i}' for i in range(1, 9)]


CO = 'Contacts>Digital Contacts'; ZW, TW, ZB, AW, CW, KW = 'Setting>Zone>Zone List', 'Setting>TG Lists', 'Setting>Zone>Zone Basic', 'Setting>APRS Configuations', 'Setting>Channels', 'Setting>Contact>Digital Contacts'
def at(items, i): return f'@{i + 1}'
def del_channel(n): return ['toolon', 'Channels', n, 'Delete']
def del_zone(n): return ['toolon', 'Zones', n, 'Delete']
def del_tg(n): return ['treemenu', 'TG Lists', n, 'Delete']
def del_row(w, row, button): return ['rowbutton', w, row, button]


def group_H(g, tones):
    b = Book(g); g.write('H-base', **b.set)
    def case(name, steps, touch=()):
        g.sample(name, [['new'], ['import', 'H-base'], ['save', f'{name}-before'], *steps, ['save', name], ['export', name], ['new'], ['importout', name], *touch, ['save', f'{name}-fresh'], ['export', f'{name}-fresh']])
    g.sample('H0', [['new'], ['import', 'H-base'], ['save', 'H0'], ['export', 'H0'], ['new'], ['importout', 'H0'], ['save', 'H0-fresh'], ['same', 'H0', 'H0-fresh']])
    row = lambda r: del_row(CW, r, 'Delete selected rows'); con = lambda r: del_row(KW, r, 'Delete Selected'); ap = lambda r: del_row(AW, r, 'Delete')
    case('H1-first', [row(0)]); case('H1-middle', [row(9)]); case('H1-last', [row(19)]); case('H1-all-but-one', [row(1)] * 19)
    case('H2-contact-first', [con(0)]); case('H2-contact-middle', [con(9)]); case('H2-contact-last', [con(19)]); case('H2-contact-all-but-one', [con(1)] * 19)
    for t, n in (('first', 0), ('middle', 9), ('last', 19)): case(f'H2-tg-{t}', [del_tg(b.tg[n])])
    case('H2-zone-second', [del_zone(b.zo[1])]); case('H2-zone-middle', [del_zone(b.zo[9])]); case('H2-zone-last', [del_zone(b.zo[19])]); case('H2-zone-all-but-one', [del_zone(z) for z in b.zo[1:]])
    case('H2-aprs-first', [ap(0)]); case('H2-aprs-middle', [ap(4)]); case('H2-aprs-last', [ap(7)]); case('H2-aprs-all-but-one', [ap(1)] * 7)
    case('H3-zone-up', [['itembutton', ZB, 1, 9, 'Up']]); case('H3-zone-down', [['itembutton', ZB, 1, 0, 'Down']]); case('H3-zone-member', [['treeitembutton', 'Zones', 'Z005', 2, 2, 'Up']]); case('H3-tg-member', [['treeitembutton', 'TG Lists', 'G005', 2, 2, 'Up']])
    tch = [['touchtree', 'Channels', 'C']]
    case('H4-channel', [['tree', 'Channels', '@5', [['Name', 1, 'C']]]], tch); case('H4-contact', [['tree', CO, b.co[4], [['Name', 1, 'K']]]]); case('H4-tg', [['tree', 'TG Lists', b.tg[4], [['Name', 1, 'L']]]]); case('H4-zone', [['tree', 'Zones', b.zo[4], [['Name', 1, 'Z']]]])
    case('H5-channel', [row(9), ['button', CW, 'Add']]); case('H5-contact', [con(9), ['button', KW, 'Add']]); case('H5-aprs', [ap(4), ['button', AW, 'Add']]); case('H5-zone', [del_zone(b.zo[9]), ['toolon', 'Zones', b.zo[0], 'Add']])


def edits(g, seed):
    rng = random.Random(seed); b = Book(g); s = []; new = 0
    while len(s) < 50:
        k = rng.choice(['ren-ch', 'ren-co', 'ren-tg', 'ren-zo', 'del-ch', 'del-co', 'del-tg', 'del-zo', 'move-zo', 'field', 'field', 'field']); new += 1
        if k == 'ren-ch': i = rng.randrange(len(b.ch)); s.append(['tree', 'Channels', at(b.ch, i), [['Name', 1, f'H{new}']]]); b.ch[i] = f'H{new}'
        elif k == 'ren-co': i = rng.randrange(len(b.co)); s.append(['tree', CO, at(b.co, i), [['Name', 1, f'K{new}']]]); b.co[i] = f'K{new}'
        elif k == 'ren-tg': i = rng.randrange(len(b.tg)); s.append(['tree', 'TG Lists', at(b.tg, i), [['Name', 1, f'L{new}']]]); b.tg[i] = f'L{new}'
        elif k == 'ren-zo': i = rng.randrange(len(b.zo)); s.append(['tree', 'Zones', at(b.zo, i), [['Name', 1, f'Y{new}']]]); b.zo[i] = f'Y{new}'
        elif k == 'del-ch' and len(b.ch) > 8: i = rng.randrange(1, len(b.ch)); b.ch.pop(i); s.append(del_channel(at(b.ch, i)))
        elif k == 'del-co' and len(b.co) > 8: i = rng.randrange(len(b.co)); b.co.pop(i); s.append(del_row(KW, i, 'Delete Selected'))
        elif k == 'del-tg' and len(b.tg) > 8: i = rng.randrange(len(b.tg)); b.tg.pop(i); s.append(del_tg(at(b.tg, i)))
        elif k == 'del-zo' and len(b.zo) > 8: i = rng.randrange(1, len(b.zo)); b.zo.pop(i); s.append(del_zone(at(b.zo, i)))
        elif k == 'move-zo': i = rng.randrange(1, len(b.zo)); b.zo[i - 1], b.zo[i] = b.zo[i], b.zo[i - 1]; s.append(['itembutton', ZB, 1, i, 'Up'])
        elif k == 'field': s.append(['tree', 'Channels', at(b.ch, rng.randrange(len(b.ch))), [rng.choice([['TOT [s]', 1, rng.choice(TOT)], ['Vox', 1, rng.choice(['on', 'off'])], ['Rx Freq [MHz]', 1, f'{rng.uniform(136, 174):.5f}'], ['Latitude', 1, f'{rng.uniform(-89, 89):.3f}'], ['Power Level', 1, f'#{rng.randint(1, 11)}']])]])
    return b, s


# ---------------------------------------------------------------- F
def random_set(g, rng, tones, everything=False):
    word = lambda n: ''.join(rng.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 -./') for _ in range(rng.randint(1, n))).strip() or 'x'
    def distinct(n, top):
        s = []
        while len(s) < n:
            w = word(top)
            if w.lower() not in (x.lower() for x in s) and w not in ('None', 'N/A'): s.append(w)
        return s
    freq = lambda: f'{rng.uniform(*rng.choice(BANDS)):.5f}'; size = lambda top: rng.choice([1, 2, rng.randint(1, top), top])
    co = distinct(size(300), 16); tg = distinct(size(76), 15); ap = distinct(rng.randint(0, 8), 8); nums = sorted(rng.sample(range(1, 1025), size(400))); ch = distinct(len(nums), 16); zo = distinct(size(68), 15); dt = distinct(rng.randint(0, 63), 15)
    rows = []
    for n, name in zip(nums, ch):
        kind = rng.choice(['Digital', 'Analogue']); c = {'Channel Name': name, 'Rx Frequency': freq(), 'Tx Frequency': freq(), 'Power': rng.choice(POWER), 'TOT': rng.choice(TOT), 'APRS': rng.choice(ap + ['None']), 'Latitude': f'{rng.uniform(-90, 90):.4f}', 'Longitude': f'{rng.uniform(-180, 180):.4f}'}
        c.update({k: rng.choice([v, 'No' if v == 'Yes' else 'Off']) for k, v in FLAGS.items()})
        if kind == 'Digital': c.update({'Colour Code': rng.choice(CC), 'Timeslot': rng.choice('12'), 'Contact': rng.choice(co + ['None']), 'TG List': rng.choice(tg + ['None']), 'DMR ID': rng.choice(['None', str(rng.randint(1, 9999999))]), 'TS1_TA_Tx': rng.choice(TA), 'TS2_TA_Tx ID': rng.choice(TA)})
        else: c.update({'Bandwidth (kHz)': rng.choice(['12.5', '25']), 'RX Tone': rng.choice(tones), 'TX Tone': rng.choice(tones), 'Squelch': rng.choice(SQUELCH)})
        rows.append(g.row(kind, c))
    g.channels(rows, nums)
    some = lambda items, top: rng.sample(items, rng.randint(0, min(top, len(items))))
    return dict(Channels=rows, Contacts=[{'Contact Name': x, 'ID': str(rng.randint(1, 9999999)), 'ID Type': rng.choice(['Group', 'Private', 'AllCall']), 'TS Override': rng.choice(['Disabled', '1', '2'])} for x in co],
                TG_Lists=[g.members('TG_Lists', x, some(co, 32)) for x in tg], Zones=[g.members('Zones', x, some(ch, 80)) for x in zo], DTMF=[{'Contact Name': x, 'Code': ''.join(rng.choice('0123456789ABCD*#') for _ in range(rng.randint(1, 16)))} for x in dt],
                APRS=[dict(zip(g.head['APRS'], [x, str(rng.randint(0, 15)), word(6), str(rng.randint(0, 15)), word(6), str(rng.randint(0, 15)), rng.choice('01'), str(rng.randint(0, 93)), word(24), str(rng.randint(0, 7)), rng.choice(['True', 'False']), f'{rng.uniform(-90, 90):.4f}', f'{rng.uniform(-180, 180):.4f}', freq(), rng.choice(['True', 'False']), rng.choice('01')])) for x in ap])


def mode_list(rng, rows): return [rng.choice(['Analog', 'FM Broadcast', 'AM']) if r['Channel Type'] == 'Analogue' else None for r in rows]


def group_F(g, tones):
    for seed in range(1, 21):
        s = random_set(g, random.Random(seed), tones); name = f'F1-{seed:02}'; g.write(name, **s); g.imported(name)
        if seed <= 3:
            for i in (0, 2): g.sample(f'{name}-type{i + 1}', [['radio', TYPES[i]], ['new'], ['import', name], ['save', f'{name}-type{i + 1}'], ['export', f'{name}-type{i + 1}'], ['radio', TYPE2]], compare=f'{name}-type{i + 1}', input=name)
    for seed in [*range(21, 26), *range(41, 51)]:
        rng = random.Random(seed); s = random_set(g, rng, tones); name = f"{'F2' if seed < 30 else 'F3'}-{seed}"; g.write(name, **s); md = mode_list(rng, s['Channels']); n = len(md); extra = [['modes', md]]
        if seed < 30:
            pick = lambda f: rng.choice(f); fr = lambda: f'{rng.uniform(136, 174):.5f}'
            extra += [['fill', 'Setting>DMR ID and callsign', [['DMR ID', 1, str(rng.randint(1, 9999999))], ['Callsign', 1, pick(UNISSUED)]]], ['fill', 'Setting>Boot screen', [['Display mode', 1, pick(['Text', 'Picture'])], ['Line 1', 1, f'LINE {rng.randint(0, 999)}'], ['Line 2', 1, f'TWO {rng.randint(0, 999)}'], ['Power On Password', 1, f'{rng.randint(0, 999999):06}'], ['Power On Password Enable', 1, pick(['on', 'off'])]]],
                      ['fill', 'Setting>DTMF Settings', [['DTMF Rate', 1, str(rng.randint(1, 10))]]]]
            for v in 'AB': extra += [['fill', f'Setting>VFOs>VFO {v}', [['Mode', 1, pick(list(MODES.values()))], ['Rx Freq [MHz]', 1, fr()], ['Tx Freq [MHz]', 1, fr()], ['TOT [s]', 1, pick(TOT)], ['Offset Step', 1, f'#{rng.randint(1, 8)}'], ['Vox', 1, pick(['on', 'off'])]]]]
        g.imported(name, extra=extra, tail=[['new'], ['open', name], ['readmodes', name, n]])


def group_H6(g, tones):
    for seed in range(31, 36):
        b, s = edits(g, seed); name = f'H6-{seed}'; g.write(name, **b.set); g.sample(name, [['new'], ['import', name], *s, ['save', name], ['export', name]])


HELD = ['F', 'H6']
GROUPS = {'A': group_A, 'C': group_C, 'D': group_D, 'E': group_E, 'G': group_G, 'H': group_H, 'F': group_F, 'H6': group_H6}
GROUPS.update({f'B-{m}': (lambda g, t, m=m: group_B(g, m, t)) for m in MODES})
GROUPS.update({f'D5-{p + 1}': (lambda g, t, p=p: group_D5(g, t, p, 3)) for p in range(3)})
for _v in 'AB':
    for _m in MODES:
        for _p in ((1, 2, 3) if _m == 'A' else (None,)): GROUPS[f'E5-{_v}-{_m}' + (str(_p) if _p else '')] = (lambda g, t, v=_v, m=_m, p=_p: group_E5(g, v, m, t, p))


def make(blank, dst, group, survey, smoke=False):
    g = Group(blank, dst); GROUPS[group](g, tones_of(survey)); g.finish(smoke); return g


if __name__ == '__main__':
    blank, dst, group = sys.argv[1:4]; os.makedirs(dst, exist_ok=True)
    g = make(blank, dst, group, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'survey.txt'), 'smoke' in sys.argv[4:])
    print(group, len(g.steps), 'samples,', len(g.manifest), 'tested values')
