# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The open samples that were added a second time: anytone-rdt-d578uv-samples-wanted-2.md asks for them, and their names begin with its numbers.
They are open samples like the others. Their values and seeds are their own. All of them start from one codeplug, in which lines 1 and 2 of every list are empty, choose records in the windows, are saved and opened again, and are edited then.
{'at': n} is choice n of a list whose length only the CPS knows, counted from 0. A step `after` names a window that is opened once the sample is saved and opened again, without OK."""
import importlib, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); G = S.G
win = S.win
def wanted(no, id, *steps): return S.sample('wanted2', f'{no:02}-{id}', 'new', *steps)
def edit(node, row, *keys): return ['edit', node, row, *(keys or ('delete',))]
def move(node, row, to): return [edit(node, row, 'ctrl', 'x'), edit(node, to, 'ctrl', 'v')]
def tab(name, *values): return win('optional', 1, *values, tab=name)
def at(i): return {'at': i}
def after(*windows): return [['after', *(w if isinstance(w, tuple) else ('optional', w, 1))] for w in windows]
LINES = (3, 5, 8, 12); BIRDS = dict(zip(range(11, 31), 'HERON CRANE STORK FINCH ROBIN SWIFT EGRET FALCON OSPREY RAVEN MAGPIE PLOVER CURLEW DUNLIN GANNET PUFFIN AVOCET BITTERN LINNET SISKIN'.split()))
ZONES = {3: (13, 14, 15, 16), 5: (17, 18, 19, 22), 8: (23, 24, 25, 26), 12: (27, 28, 29, 30)}; ROAMING = {3: (21, 22, 23), 5: (24, 25, 26), 8: (27, 28, 29), 12: (30, 31, 32)}
STONES = dict(zip(LINES, ('MARBLE', 'GRANITE', 'BASALT', 'SLATE'))); METALS = dict(zip(LINES, ('COPPER', 'NICKEL', 'COBALT', 'SILVER'))); FRUITS = dict(zip(LINES, ('PLUM', 'QUINCE', 'CHERRY', 'MEDLAR'))); MUSIC = dict(zip(LINES + (14,), ('VIOLIN', 'CELLO', 'OBOE', 'TUBA', 'HARP')))
RADIO = dict(zip(LINES, ('89.100', '93.300', '98.700', '104.500')))
def codeplug(zones=ZONES, roaming=ROAMING, scans={4: (12, 20, 21)}, group=(3, 14), am=False):
    """the import that every sample begins with. Zones have no member in common, and neither have roaming zones"""
    ch = {n: dict(no=n, name=f'{b} {n}', rx=f'{403.0125 + (n - 11) * 1.8625:.5f}', tx=f'{408.0125 + (n - 11) * 1.8625:.5f}', Contact='TG HARP', **{'Color Code': n % 16}) for n, b in BIRDS.items()}
    tg = [S.contact(n, 61000 + 137 * n, f'TG {w}') for n, w in MUSIC.items()]; ids = [(str(2620000 + 1009 * n), f'ID {w}') for n, w in FRUITS.items()]
    d = S.lists(list(ch.values()), tg, ids, [(f'Z {STONES[n]}', m, m[0], '0') for n, m in zones.items()], [(f'SL {w}', m, S.TIMES) for w, m in zip(('ORCHID', 'CLOVER', 'THISTLE'), scans.values())], [('RG TULIP', [f'TG {MUSIC[n]}' for n in group])])
    for kind, lines in (('Zone', zones), ('RadioIDList', FRUITS), ('ScanList', scans), ('ReceiveGroupCallList', (4,))):
        for row, n in zip(d[kind], lines, strict=True): row[0] = str(n)
    d['RoamingChannel'] = [[str(n), f'{452.0125 + (n - 21) * 0.7625:.5f}', f'{457.0125 + (n - 21) * 0.7625:.5f}', str(n % 16), 'Slot1', f'RC {n}'] for n in range(21, 33)]; d['RoamingZone'] = [[str(n), f'RZ {METALS[n]}', '|'.join(f'RC {k}' for k in m)] for n, m in roaming.items()]
    d['FM'] = [[str(n), f, 'Add'] for n, f in RADIO.items()]
    if am: d['AMAir'] = [[str(i), f, '1', f'TOWER {w}'] for i, (f, w) in enumerate((('119.7250', 'AMBER'), ('121.3500', 'IVORY'), ('124.9000', 'JADE'), ('128.4750', 'CORAL'), ('131.2000', 'ONYX')), 1)]
    return ['import', d]
def nth(line, there=LINES): return at(there.index(line))
def startup(a, i, b, j):
    """Startup Zone A and B by their lines, and a channel of each by its place in the zone, from 1: the list begins with VFO"""
    return tab('Power-on', ('Default Startup Channel', 'On'), ('Startup Zone A', nth(a)), ('Startup Channel A', at(i)), ('Startup Zone B', nth(b)), ('Startup Channel B', at(j)))
def records(row, line):
    """Contact and Radio ID of a channel by their lines. The window for the contact shows them by name, and no "Off" before them"""
    return [['contact', row, sorted(MUSIC.values()).index(MUSIC[line])], win('channel', row, ('Radio ID', nth(line)))]
def lists_of(row, scan=0): return win('channel', row, ('Scan List', at(1 + scan)), ('Receive Group List', at(1)))
def work(a, b=None): return tab('Work Mode', ('Display mode', 'Frequency'), ('MEM Zone(A)', nth(a)), *([('MEM Zone(B)', nth(b))] if b else []))
def priority(a, b=None): return tab('Other', ('Priority Zone A', nth(a)), *([('Priority Zone B', nth(b))] if b else []))
def roams(line): return tab('Auto repeater', ('Roaming Zone', nth(line)))
def fm(line): return tab('AM/FM', ('AM/FM Function', 'FM'), ('FM VFO/MEM', at(0)), ('FM Work Channel', nth(line)))
FIVE = ('Work Mode', 'Other', 'Power-on', 'Auto repeater', 'AM/FM'); LISTS = ('Zone', 'Roaming Zone', 'FM', 'Radio ID List', 'Contact/Talk Groups')
# ---- 1: the chosen record is deleted, or cut and pasted, in five lists at once
def chosen():
    fields = [work(8, 12), priority(8, 12), startup(8, 2, 12, 4), roams(8), fm(8), *records(11, 8), *records(12, 12)]; how = dict(a=lambda n: [edit(n, 8)], b=lambda n: move(n, 8, 40), c=lambda n: [edit(n, 8), edit(n, 12)], d=lambda n: [edit(n, 3), edit(n, 8)])
    return [wanted(1, x, codeplug(), *fields, ['reopen'], *[st for n in LISTS for st in f(n)], *after(*FIVE, ('channel', '', 11), ('channel', '', 12))) for x, f in how.items()]
# ---- 2: a zone loses channels
def taken(line, *places): return ['members', 'zone', line, list(places)]
def shorter():
    out = []; A, B = ZONES[5], ZONES[8]; gone = lambda *ns: [edit('Channel', n) for n in ns]
    for x, i, j, how in (('a', 4, 3, gone(A[0], B[0])), ('b', 4, 3, gone(A[3], B[2])), ('c', 4, 2, gone(*A[:2], *B[:2])), ('d', 3, 1, gone(A[1], B[3])), ('e', 4, 3, [taken(5, 1), taken(8, 1)]), ('f', 4, 3, [taken(3, 2, 2, 2), edit('Zone', 5), edit('Zone', 8)])):
        out.append(wanted(2, x, codeplug(), win('zone', 5, ('A Channel', at(i - 1))), win('zone', 8, ('B Channel', at(j - 1))), startup(5, i, 8, j), ['reopen'], *how, *after('Power-on', *[('zone', '', n) for n in (3, 5, 8)])))
    return out
# ---- 3: the only member of a list is deleted
def only():
    start = codeplug({**ZONES, 5: (17,)}, {**ROAMING, 5: (24,)}, {4: (17,)}, (14,)); fields = [startup(5, 1, 12, 1), priority(5), work(5), roams(5), lists_of(20), lists_of(21)]; a = [edit('Channel', 17)]; b = [edit('Contact/Talk Groups', 14), edit('Roaming Channel', 24)]
    return [wanted(3, x, start, *fields, ['reopen'], *how, *after(('zone', '', 5), ('scan', '', 4), ('group', '', 4), ('roamzone', '', 5), 'Power-on', 'Other', 'Work Mode', 'Auto repeater', ('channel', '', 20), ('channel', '', 21))) for x, how in (('a', a), ('b', b), ('c', a + b))]
# ---- 4: ten edits at random
def at_random():
    """every field of numbers 1 and 2, then ten edits. AM Air has lines too, and there are three scan lists, so that three can be looked at"""
    scans = {4: (12, 20, 21), 6: (11, 14, 18), 9: (20, 24, 28)}; nodes = {'Zone': LINES, 'Scan List': tuple(scans), 'Receive Group Call List': (4,), 'Roaming Channel': range(21, 33), 'Roaming Zone': LINES, 'FM': LINES, 'AM Air': range(1, 6), 'Radio ID List': LINES, 'Contact/Talk Groups': tuple(MUSIC)}; out = []
    for x in 'abcd':
        r = random.Random(f'D578UV wanted a second time, edits at random, {x}'); two = lambda: r.sample(LINES[1:], 2); (a, b), (c, d), (e, f), (g, h) = two(), two(), two(), two(); i, j = r.randint(1, 4), r.randint(1, 4); rz, tuned = r.choice(LINES[1:]), r.choice(LINES[1:])
        fields = [win('zone', a, ('A Channel', at(i - 1))), win('zone', b, ('B Channel', at(j - 1))), startup(a, i, b, j), work(c, d), priority(e, f), roams(rz), fm(tuned), *records(11, g), *records(12, h), lists_of(20, r.randrange(3)), lists_of(21, r.randrange(3))]
        there = {n: list(ls) for n, ls in nodes.items()}; there['Channel'] = list(BIRDS); used = {'Zone': {a, b, c, d, e, f}, 'Roaming Zone': {rz}, 'FM': {tuned}, 'Radio ID List': {g, h}, 'Contact/Talk Groups': {g, h}, 'Channel': {n for z in (a, b) for n in ZONES[z]}}; steps = []; free = iter(r.sample(range(33, 40), 4))
        def drop(node, lines): n = r.choice(sorted(lines)); there[node].remove(n); steps.append([edit(node, n)])
        kinds = [('chosen', n) for n in r.sample(sorted(set(used) - {'Channel'}), 3)] + [('chosen', 'Channel')] * 2 + [('moved', r.choice(['Zone', 'Roaming Zone', 'FM', 'Contact/Talk Groups', 'Scan List']))] + [('any', n) for n in r.sample(sorted(nodes), 3)]; r.shuffle(kinds); kinds.sort(key=lambda k: k[0] == 'any')
        for kind, node in kinds:                              # drawn in the order in which they are made: first records that a field has chosen and members of the zones with the Startup Channels, and one that goes behind all others; then any
            if kind == 'moved': n = r.choice(there[node]); there[node].remove(n); to = next(free); there[node].append(to); steps.append(move(node, n, to))
            else: drop(node, used[node] & set(there[node]) or there[node] if kind == 'chosen' else there[node])
        n = r.choice([n for n in there['Channel'] if n > 12]); to = r.randint(4, 10); steps.append([['menu', 'Channel', n, 'Copy'], ['menu', 'Channel', to, 'Insert(Paste)']])      # last, since it moves every channel behind it one line down
        rest = sorted(there['Zone'], key=lambda n: (n not in (a, b), n in LINES, n)); looks = [('zone', '', n) for n in sorted((rest + [n for n in LINES if n not in rest])[:3])] + [('scan', '', n) for n in sorted((there['Scan List'] + [n for n in scans if n not in there['Scan List']])[:3])]
        out.append(wanted(4, x, codeplug(scans=scans, am=True), *fields, ['reopen'], *[st for q in steps for st in q], *after(*FIVE, *[('channel', '', n + 1) for n in (11, 12, 20)], *looks)))
    return out
def samples():
    """in the order of the text that asks for them"""
    return [x for f in (chosen, shorter, only, at_random) for x in f()]
