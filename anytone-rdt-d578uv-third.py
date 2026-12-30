# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""How the samples of the third set are drawn: a random valid value in every field, on codeplugs with gaps in their lists, some of them edited afterwards, and some with a long Digital Contact List.
Here is only how. The seeds of the rehearsal are here too; those of the set itself are in anytone-rdt-d578uv-held-back-3.py."""
import importlib, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); M = importlib.import_module('anytone-rdt-d578uv-more'); L = importlib.import_module('anytone-rdt-d578uv-long'); W = importlib.import_module('anytone-rdt-d578uv-wanted3'); S = M.S; G = S.G; K = S.K; T = S.T; at = M.at; soft = S.soft
BOX = 'Talk Around(Simplex)'; RANGES = {None: M.EUROPE, 3: M.AMATEUR, 7: M.LESS, 13: M.EUROPE}      # the frequency modes, by their place in the list, None for the one of a new codeplug, with frequencies that they take
MODES = {n: b for b, ns in {3: (2, 10, 15, 21), 7: (5, 12, 18, 23), 13: (7, 13, 17, 24)}.items() for n in ns}      # the samples with another mode than that
ORDER = random.Random('the order of the combinations').sample(W.COMBINATIONS, len(W.COMBINATIONS)); PARTS = 32
def part(i): return ORDER[i % PARTS::PARTS]      # ten of the 320 combinations of channel type, band width, optional signal, squelch mode and tone. The random and the long samples of the set together have all of them
def around(n, xs): return xs[(n + n // len(xs) + n // 4) % len(xs)]      # goes through the values for samples that follow each other, and also for every fourth one, which is what the other builds make
class Third(M.Everything):
    """every field at random, and for the fields that depend on others the setting that they need: in the second set some of them were greyed out in nearly every sample"""
    def __init__(s, seed, ranges, n): super().__init__(seed, ranges); s.n = n; s.part = n - 1; s.above = 3; s.far_channels = (20, 60, 150)[n % 3]; s.far_contacts = (6, 90, 30)[n % 3]
    def lines(s):
        out = super().lines(); s.data['AMAir'][:] = [[str(i), *x[1:]] for i, x in enumerate(s.data['AMAir'], 1)]; s.combinations(s.data['Channel']); return out      # the import closes up the lines of AM Air. With other numbers the windows would open lines that aren't there, and behind such a gap the CPS keeps no name
    def combinations(s, rows):
        """ten channels get one of the combinations each. They are opened again at the end, and found by their names then, since edits move lines"""
        h = G.HEAD['Channel']; r = random.Random(f'combinations, {s.part}, {rows[0][1]}, {rows[-1][1]}'); names = [c[1] for c in rows]; free = [c for c in rows if int(c[0]) > s.above and names.count(c[1]) == 1]; s.named = []
        for c, q in zip(r.sample(free, len(ORDER) // PARTS), part(s.part)):
            for k, v in W.settings(q, r.choice([t for t in S.TONES if t != 'Off'])).items(): c[h.index(k)] = v
            if r.random() < 0.5: c[h.index('CTCSS/DCS Encode')] = 'Off'      # otherwise a tone, as nearly every value of the list is one. What the window shows depends on it if Reverse is on
            s.named.append(c[1])
    def windows(s):
        out = [st for st in super().windows() if st[2] != 'AM/FM']
        for st in out:                                        # these values are the same in all open samples of this kind, since other fields need one that isn't Off
            if st[1] in ('5tone', 'dtmf'): st[4] = [[l, s.instead(st[1], l) if v == s.NEEDED.get(l) else v] for l, v in st[4]]
        return out + s.depend()
    NEEDED = {'Auto Reset Time[s]': '250', 'Stop Code': 'B', 'BOT Encode ID': '34567', 'EOT Encode ID': '45678', 'Information ID': '23456', 'Information Function Option': 'Call All'}
    def instead(s, name, label):
        r = s.r
        if label == 'Auto Reset Time[s]': return str(r.randint(76, 250))      # PTT ID Pause Time is only as long as this
        if label == 'Stop Code': return r.choice('BCDF')
        if label == 'Information Function Option': return r.choice(('Call All', 'Emergency Alarm', 'Remotely Wake Up', 'Msg Group'))
        out = r.choice('0123456789')
        for _ in range(r.randint(3, 7 if label == 'Information ID' else 10) - 1): out += r.choice([d for d in '0123456789' if d != out[-1]])      # no digit twice in a row: the CPS writes E for the second one
        return out
    def depend(s):
        """the fields that only one setting of another field lets be used. That setting is the last one that is made"""
        r = s.r; n = s.n; lists = K.CHOICES; other = lambda name, label, *no: r.choice([v for v in lists[name][label] if v not in no]); out = []
        am, fm = (len(s.data[k]) for k in ('AMAir', 'FM')); kind = around(n, ('AM(A)', 'AM(B)', 'AM(A)', 'FM', 'AM(B)', 'Off'))
        out.append(soft('optional', 1, [('AM/FM Function', 'FM'), ('FM VFO/MEM', at(0)), ('FM Work Channel', at(r.randrange(fm))), ('FM Monitor', {'any': round(r.random(), 4)}), ('FM VFO/MEM', at(n // 2 % 2)), ('AM/FM Function', 'AM(B)' if kind == 'AM(B)' else 'AM(A)'), ('AM VFO/MEM', at(0)), ('AM Work Channel', at(r.randrange(am))), ('AmOffset', at(around(n, (0, 1)))), ('Am SqLevel', at(r.randrange(6))), ('AM VFO/MEM', at(around(n + 1, (0, 0, 1)))), ('AM/FM Function', kind)], 'AM/FM'))
        out.append(soft('optional', 1, [('Auto Shutdown', other('Power Save', 'Auto Shutdown', *(() if n % 5 == 0 else ('Off',)))), ('Auto Shutdown Type', {'any': round(r.random(), 4)})], 'Power Save'))
        for no in r.sample(range(1, 15), 2): out.append(soft('5tone', 1, [('Information ID NO.', str(no)), *[(l, s.instead('5tone', l)) for l in ('Information ID', 'Information Function Option')], ('Information Decoding Response', {'any': round(r.random(), 4)}), ('Information Function Name', s.name(7))]))
        if n % 3 and n not in (5, 14, 20): out.append(soft('alarm', 1, [('Analog Emergency Alarm', 'Alarm'), ('Analog Alarm Time[s]', [r.randrange(255), 255])]))      # with "Both" and "Transpond+Background" it is greyed out
        else: out.append(soft('alarm', 1, [('Analog Emergency Alarm', other('alarm', 'Analog Emergency Alarm', 'Alarm'))]))
        return out
    def tables(s):
        """the tables inside windows. Half of the keys of Hot Key make a digital call with a text, since Content was the least seen of all"""
        r = s.r; out = super().tables(); i = next(i for i, st in enumerate(out) if st[:2] == ['table', 'keys']); pick = min(sum(1 for _ in s.contacts), 24); free = [n for n in range(1, 25) if n not in {line for line, _ in out[i][2]}]
        keys = {n: {k: v for k, v in q.items() if not (q.get('call') == [1, 3] and k == 'object' and v == at(0))} for n, q in out[i][2]}      # an analog call without a quick call: Off is there already. Where it is chosen by hand, the next contact that is chosen for a key isn't taken
        keys.update({n: M.digital(r.randrange(1, pick), k, r.randrange(4)) for n, k in zip(r.sample(free, 8), [2, 4] * 4)}); out[i] = M.table('keys', *sorted(keys.items())); return out
    def insert(s):
        """records that are copied and inserted before another one. Only these two lists offer it"""
        r = s.r; near = lambda k: [int(x[0]) for x in s.data[k] if int(x[0]) <= 38]; a, b = near('Channel'), near('ContactTalkGroups')
        return [['menu', 'Channel', r.choice(a), 'Copy'], ['menu', 'Channel', r.choice(a[2:]), 'Insert(Paste)'], ['menu', 'Contact/Talk Groups', r.choice(b[1:]), 'Copy'], ['menu', 'Contact/Talk Groups', r.choice(b[2:]), 'Insert(Paste)']]
def air(rows, known=()):
    """the lines of AM Air whose window is opened again: all that the export has. The window is the judge of their names"""
    return [int(c[0]) for c in rows if c[0].isdigit() and int(c[0]) not in known]
def channels(rows, seed, known=()):
    """the channels whose window is opened again besides those of the steps, drawn from the export of the sample after it was opened: all four combinations of Talk Around(Simplex) and Reverse, wherever they are in the list"""
    r = random.Random(f'channels to open, {seed}'); h = G.HEAD['Channel']; b, v = h.index(BOX), h.index('Reverse'); rows = [c for c in rows if c[0].isdigit() and int(c[0]) not in known]; out = []
    for want, many in ((('On', 'On'), 4), (('On', 'Off'), 3), (('Off', 'On'), 2), (('Off', 'Off'), 1)): q = [int(c[0]) for c in rows if (c[b], c[v]) == want]; out += r.sample(q, min(many, len(q)))
    return sorted(out)
def at_random(seed, n):
    band = MODES.get(n); e = Third(seed, RANGES[band], n); steps = [] if band is None else [['band', 0, band]]; steps += e.lines() + e.windows() + e.tables()
    if n % 5 == 0: steps.append(['operation', 'talker_alias', 'All Checked'])
    return steps + [['again', 'channel', seed, e.named]]
def edited(seed, n):
    """lists at random, some of the windows, saved and opened; then edits, a record inserted in both lists that offer it, and a channel changed"""
    e = Third(seed, M.EUROPE, n); e.part, e.above = 5 * n, 60; r = e.r; steps = e.lines(); w = e.windows(); steps += [w[i] for i in sorted(r.sample(range(len(w)), 14))]; tables = e.tables()[:3]; one = r.sample(tables, 1)[0]
    calls = M.table('quick', *[(line, dict(q, type=[2 + line % 2, 4]) if q['type'] == [1, 4] else q) for line, q in tables[0][2]])      # 2Tone or 5Tone, which are imported, instead of DTMF, whose codes only the window has
    steps += [calls] if one[1] == 'quick' else [calls, one] if one[1] == 'keys' else [one]      # an analog key has nothing to choose without a quick call
    edits = e.edits(r.randint(1, 30)); return steps + [['reopen'], *edits[:-1], *e.insert(), edits[-1], soft('channel', 1, [('Channel Name', e.name(16)), ('Color Code', str(r.randint(0, 15)))]), ['again', 'channel', seed, e.named]]
def long_edits(seed, n):
    """edits of a long list after it was saved and opened: six lines taken out, one near the end, two on both sides of a part of the tree, one near the beginning and two anywhere; four changed, one of them in its name only; one entered where a line was taken out, and one added at the end"""
    r = random.Random(f'edits of the long list, {seed}'); page = r.randrange(1, (n - 100) // L.PAGE + 1) * L.PAGE; person = lambda k: L.person(f'third, {seed}', k); gone = sorted({n - r.randint(3, 40), page, page + 1, r.randint(1, 30), *(r.randrange(50, n - 50) for _ in range(2))}, reverse=True); there = lambda a, b: next(k for k in iter(lambda: r.randint(a, b), None) if k not in gone)
    named = there(50, n - 50); return [['long-line', k, 'delete'] for k in gone] + [['long-line', k, [['Name', M.word(r, 3, 16)]] if k == named else person(i)] for i, k in enumerate(sorted({named, there(1, 40), page, n, there(50, page - 50)}))] + [['long-line', n + 1, person(9)]]      # never only a name for the line that was taken out: without a DMR ID the CPS doesn't keep it
def long(seed, n, lines, order, texts, empty, change):
    e = Third(seed, M.EUROPE, n); e.part = 23 + n; data = e.lines()[0][1]; steps = [['import', {k: v for k, v in data.items() if k != L.LIST}], ['long', L.spec(seed, lines, order, texts, empty)]]
    edits = long_edits(seed, lines) if change else []; steps.append(['long-friend', dict(seed=seed, many=8, but=[st[1] for st in edits])])
    return steps + ([['reopen'], *edits, ['long-friend', dict(out=[2])], ['long-line', dict(friend=4), 'delete']] if change else []) + [['again', 'channel', seed, e.named]]      # at the end one friend is taken out, and the contact of another one deleted
def set_of(front, seed, randoms, editeds, longs):
    """a whole set: seed gives the seed for a kind and a number; longs has the lines, their order, texts, columns with empty cells and whether the list is edited"""
    out = [S.sample(f'{front}-random', f'{i:02}', 'new', *at_random(seed('random', n), n)) for i, n in enumerate(randoms, 1)] + [S.sample(f'{front}-edited', f'{n:02}', 'new', *edited(seed('edited', n), n)) for n in editeds]
    out += [S.sample(f'{front}-long', f'{i:02}', 'new', *long(seed('long', i), i, *q)) for i, q in enumerate(longs, 1)]; return [dict(x, steps=[S.ready(st) for st in x['steps']]) for x in out]
def rehearsal():
    """two of each kind, open samples"""
    return set_of('rehearsal3', lambda kind, n: f'D578UV third set, rehearsal, {kind}, {n}', (2, 9), (1, 2), [(110021, 'up', 'short', (), False), (36007, 'none', 'mixed', L.ALL_EMPTY, True)])
def trial():
    """tries, not samples: of each kind one, eight more that are edited, since these differ most, and one in another frequency mode"""
    q = lambda id, *s: S.sample('thirdtry', id, 'new', *s)
    return [*(q(f'edited_{n}', *edited(f'D578UV third set, a try, edited, {n}', n)) for n in range(1, 9)), q('random_5', *at_random('D578UV third set, a try, mode', 5)), q('random', *at_random('D578UV third set, a try, random', 7)), q('edited', *edited('D578UV third set, a try, edited', 3)), q('long', *long('D578UV third set, a try, long', 1, 24007, 'none', 'mixed', L.ALL_EMPTY, True))]
