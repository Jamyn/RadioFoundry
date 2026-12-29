# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The samples that are held back: codeplugs with random valid values in every field, from fixed seeds, and some of them edited afterwards.
Whoever works out the format, or writes a reader, neither reads nor runs this file and doesn't see its samples or their values before the check.
There are two sets, made in the same way from seeds of their own. The first one has been opened and counts as open; the second one is held back."""
import importlib, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); G = S.G; V = S.V; K = S.K; T = S.T
ON = ['Off', 'On']
def frequency(r): return f'{r.choice((r.randrange(136 * 160, 174 * 160), r.randrange(400 * 160, 480 * 160))) / 160:.5f}'
def lines(r):
    """all lists at random: numbers, places, names and references"""
    seen = set()
    def name(most, low=2):
        while True:
            t = V.word(r, low, most)
            if t and t == t.strip() and t not in seen: seen.add(t); return t
    ids = [(str(r.randint(1, 16776415)), name(16)) for _ in range(r.randint(3, 20))]; contacts = [S.contact(1, r.randint(1, 16776415), name(16))]
    for i in range(2, r.randint(20, 150)): k = r.choice(('Group Call', 'Group Call', 'Private Call')); contacts.append(S.contact(i, r.randint(1, 16776415), name(16), k, r.choice(('None', 'Online Alert') if k == 'Group Call' else ('None', 'Ring', 'Online Alert'))))
    if len({c[1] for c in contacts}) != len(contacts): raise ValueError('two contacts with the same number')
    groups = [(name(16), r.sample([c[2] for c in contacts if c[3] == 'Group Call'], r.randint(1, 8))) for _ in range(r.randint(3, 20))]
    places = sorted(r.sample(range(2, 400), r.randint(30, 200)) + r.sample(range(400, 4001), 10)); scans = [name(16) for _ in range(r.randint(3, 12))]; channels = []
    for no in [1] + places:
        v = {c: r.choice(list(vs)) for c, vs in S.COLUMNS.items() if c not in ('Contact', 'Radio ID', 'Scan List', 'Receive Group List')}
        v.update({'Contact': r.choice(contacts)[2], 'Radio ID': r.choice(ids)[1], 'Scan List': r.choice(['None'] + scans), 'Receive Group List': r.choice(['None'] + [g[0] for g in groups])}); f = frequency(r)
        channels.append(dict(no=no, name=name(16), rx=f, tx=r.choice((f, frequency(r))), **v))
    ns = [c['no'] for c in channels]; pick = lambda most: r.sample(ns, r.randint(2, most)); zones = [(n, m, r.choice(m), r.choice('01')) for n, m in ((name(16), pick(25)) for _ in range(r.randint(3, 25)))]
    ro = [[str(i), frequency(r), frequency(r), r.choice([str(c) for c in range(16)] + ['No Use']), r.choice(('Slot1', 'Slot2', 'No Use')), name(16)] for i in range(1, r.randint(5, 40))]
    more = dict(AnalogAddressBook=[[str(i), V.word(r, 1, 14, '0123456789'), name(15)] for i in range(1, r.randint(5, 40))], PrefabricatedSMS=[[str(i), name(40)] for i in range(1, r.randint(5, 40))], FM=[[str(i), f'{r.randrange(1760, 2161) / 20:.3f}', r.choice(('Add', 'Del'))] for i in range(1, r.randint(5, 60))],
        RoamingChannel=ro, RoamingZone=[[str(i), name(16), '|'.join(r.sample([x[5] for x in ro], r.randint(1, 4)))] for i in range(1, r.randint(4, 12))], AMAir=[[str(i), f'{r.randrange(4320, 5479) / 40:.4f}', r.choice('01'), name(16, 16)] for i in range(1, r.randint(4, 40))],
        HotKey_State=[[str(i), name(16)] for i in range(1, r.randint(4, 30))], 
        DigitalContactList=[[str(i), str(r.randint(1, 16776415)), f'ZZ{r.randint(0, 9)}ZZ{r.choice("ABCXYZ")}', name(16), name(15), name(16), name(16), name(16), 'Private Call', r.choice(('None', 'Ring', 'Online Alert'))] for i in range(1, r.randint(5, 60))],
        GPSRoaming=S.gps(*[[r.randint(0, 1), r.randrange(len(zones)), r.randint(0, 89), r.randint(0, 1), r.randint(0, 179), r.randint(0, 1), *[f'{r.randint(0, 59):02}.{r.randint(0, 99):02}' for _ in range(4)], r.randint(1, 32000)] for _ in range(16)]),
        **{'5ToneEncode': [[str(i), V.word(r, 5, 5, '0123456789'), r.choice(K.FIVE), str(r.randint(30, 100)), name(7)] for i in range(1, r.randint(4, 40))], '2ToneEncode': [[str(i), f'{r.randint(3000, 30000) / 10:.1f}', f'{r.randint(3000, 30000) / 10:.1f}', name(7)] for i in range(1, r.randint(4, 24))]})
    d = S.lists(channels, contacts, ids, zones, [(n, pick(20), S.TIMES) for n in scans], groups, **more); tg = {c[2]: c for c in contacts}
    for x in d['Channel']: c = tg[x[9]]; x[10], x[11] = c[3], c[1]
    return d
def value(r, name, label, k):
    if k == 'list': n = len(K.CHOICES[name][label]); return {'any': round(r.random(), 4)} if label in ('Busy Lock/TX Permit', 'Squelch Mode', 'PTT ID Pause Time[s]') else [r.randrange(n), n]
    if k == 'text': return V.TEXTS[name][label]['random'](r)
    return r.random() < 0.5 if k == 'tick' else {'any': round(r.random(), 4)}
def windows(r):
    """a random value for every field of every window. Settings that others need come first, and half of the time they get the value that the others need"""
    places = {}; places_all = set()
    for w, tab, t in V.fields():
        if V.kind(w, tab, t) != 'shown' and w not in ('device', 'friend', 'hotkey'): places.setdefault((w, tab), []).append((t, V.kind(w, tab, t)))
    out = []; places = dict(sorted(places.items(), key=lambda x: x[0][0] not in ('offset', 'aes', 'arc4', 'code', 'dtmf')))      # what other windows choose from comes first
    for (w, tab), fs in places.items():
        name = tab or w; many = w in S.RECORDS
        for row in (4, 5, 6) if w == 'gpsdeg' else (1, 2, 3) if many else (1,):
            got = {t: value(r, name, t, k) for t, k in fs if t not in T.EDITABLE or w == 'code'}
            if w == 'aes': got = {'Encryption Id': str((1, r.randint(2, 6), r.randint(8, 255))[row - 1]), **got}
            if w == 'arc4': got = {'No.': str(r.randint(2 + 80 * (row - 1), 80 * row)), **got}
            if w == 'channel': got = {t: v for t, v in got.items() if t not in ('Channel Name', 'Receive Frequency', 'Transmit Frequency')}
            first = {}
            for needs in S.NEEDS.get(name, {}).values():
                for t, v in needs:
                    if r.random() < 0.5 and t not in first: first[t] = v
            if w == 'channel' and row == 2: first['Channel Type'] = 'A-Analog'
            if w == '5tone' and (first if 'Information Function Option' in first else got).get('Information Function Option') in ('Squelch Off', [0, 7]): got.pop('Information Function Name')      # there is no name then
            if w in ('contact', 'digital') and got['Call Type'] == [2, 3]: got['Call Type'] = [2, 3] if (w, 'all') not in places_all else [r.randrange(2), 3]; places_all.add((w, 'all'))      # only one All Call in a list
            head = {t for needs in S.NEEDS.get(name, {}).values() for t, _ in needs} | ({'Channel Type'} if w == 'channel' else set())
            order = [t for t in got if t in head] + [t for t in got if t not in head]; order.sort(key=lambda t: t != 'Channel Type')
            if r.random() < 0.5 or w == 'channel' and row == 2:
                for t in ('Decode Tone', 'Encode Tone'):
                    if w == 'channel' and row == 2: got[t] = f'D{r.randrange(512):03o}{r.choice("NI")}'; first['CTCSS/DCS ' + t[:6]] = 'DCS'; order.append(t)
            out.append(S.soft(w, row, [(t, first.get(t, got[t])) for t in order], tab))
    return out
def cells(r):
    out = [['cells', 'hotkey', [661, 43], [[118, 103 + 19 * i, [1, 2]], [194, 103 + 19 * i, [r.randrange(13), 13]]]] for i in sorted(r.sample(range(24), 6))]
    out.append(['cells', 'hotkey', [140, 43], [c for i in range(4) for c in ([98, 103 + 19 * i, [r.randrange(4), 4]],)]])
    for i in sorted(r.sample(range(24), 4)): out.append(['cells', 'hotkey', [661, 43], [[118, 103 + 19 * i, [0, 2]], [270, 103 + 19 * i, [2, 3]], [345, 103 + 19 * i, {'contact': r.randint(1, 18)}], [420, 103 + 19 * i, [r.randrange(5), 5]]]])
    out.append(['cells', '2tone', [320, 44], [c for i in range(r.randint(2, 6)) for y in (103 + 19 * i,) for c in ([97, y, f'{r.randint(3000, 30000) / 10:.1f}'], [180, y, f'{r.randint(3000, 30000) / 10:.1f}'], [295, y, [r.randrange(3), 3]], [480, y, V.word(r, 2, 7, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')])]])
    a, b = (V.word(r, 14, 14, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') for _ in range(2)); return out + [['press', 'optional', 'Power-on', 1, [331, 163], {'type': a}, [331, 180], {'type': b}]]
def aprs(r):
    v = {}
    for k in range(1, 33):
        if r.random() < 0.5: v.update({f'Receive Filter{k}': 1, f'Call Sign{k}': f'ZZ{r.randint(0, 9)}ZZ{r.choice("ABCXYZ")}', f'SSID{k}': r.randint(0, 16)})
    return ['import', {'APRS': [G.aprs(**v)]}]
EDITS = [('Channel', 'delete'), ('Channel', 'ctrl', 'u'), ('Channel', 'ctrl', 'i'), ('Channel', 'ctrl', 'x'), ('Zone', 'delete'), ('Scan List', 'delete'), ('Scan List', 'ctrl', 'd'), ('Contact/Talk Groups', 'delete'), ('Contact/Talk Groups', 'ctrl', 'u'), ('Radio ID List', 'delete'), ('Receive Group Call List', 'delete'), ('Receive Group Call List', 'ctrl', 'd'),
    ('Roaming Channel', 'delete'), ('Roaming Zone', 'delete'), ('FM', 'delete'), ('AM Air', 'delete'), ('Prefabricated SMS', 'delete'), ('Prefabricated SMS', 'ctrl', 'u'), ('Analog Address Book', 'delete'), ('Digital Contact List 1', 'delete')]
FIRST = ('', lambda n: f'D578UV held back {n}', lambda n: f'D578UV edited {n}')
AGAIN = {('random', 2): 2, ('random', 4): 2, ('random', 5): 3, ('random', 8): 2, ('random', 9): 2, ('random', 10): 2, ('random', 20): 2, ('random', 21): 2, ('random', 22): 2, ('edited', 1): 3, ('edited', 11): 2}      # samples of the second set that take a later seed, since a long number or a text of the one before also comes up in the first set or in an open sample. That is the only reason to pass over a seed; a test looks for it
SECOND = ('fresh-', lambda n: f'D578UV held back, second set, {n}, {AGAIN.get(("random", n), 1)}', lambda n: f'D578UV edited, second set, {n}, {AGAIN.get(("edited", n), 1)}')
def allowed(steps, seed):
    """the window of the analog address book refuses a number that another line of the list has already. Such a number is drawn again, by itself, so that all other values of the sample stay as they were drawn"""
    r = random.Random(seed + ', number again'); have = {int(x[0]): int(x[1]) for st in steps if st[0] == 'import' for x in st[1].get('AnalogAddressBook', [])}
    for st in steps:
        if st[0] == 'window' and st[1] == 'book':
            for i, (label, v) in enumerate(st[4]):
                if label != 'Number': continue
                while int(v) in {n for row, n in have.items() if row != st[3]}: v = V.TEXTS['book']['Number']['random'](r)
                have[st[3]] = int(v); st[4][i] = type(st[4][i])((label, v))
    return steps
def samples(which=FIRST):
    out = []; front, plain, changed = which
    for n in range(1, 25):
        r = random.Random(plain(n)); steps = ([['band', 0, 13]] if n % 6 == 0 else []) + [['import', lines(r)], aprs(r)] + windows(r) + cells(r); steps.append(['friend', [x[1] for x in r.sample(next(s[1] for s in steps if s[0] == 'import')['DigitalContactList'][3:], 1)], []])
        if n % 5 == 0: steps.append(['operation', 'talker_alias', 'All Checked'])
        out.append(S.sample(front + 'random', f'{n:02}', 'new', *allowed(steps, plain(n))))
    for n in range(1, 13):
        r = random.Random(changed(n)); steps = [['import', lines(r)], aprs(r)] + r.sample(windows(r), 12)
        for node, *keys in r.sample(EDITS, 8): steps.append(['edit', node, r.randint(1, 5), *keys])
        node = r.choice(('Channel', 'Contact/Talk Groups', 'Roaming Channel')); steps += [['edit', node, 1, 'ctrl', 'c'], ['edit', node, 40, 'ctrl', 'v'], ['reopen'], S.soft('channel', 1, [('Channel Name', V.word(r, 3, 16)), ('Color Code', str(r.randint(0, 15)))])]
        out.append(S.sample(front + 'edited', f'{n:02}', 'new', *allowed(steps, changed(n))))
    return out
