# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The open samples that were added after the first round of the derivation: anytone-rdt-d578uv-samples-wanted.md asks for them, and their names begin with its numbers.
They are open samples like the others. Their values and seeds are their own. {'at': n} is choice n of a list whose length only the CPS knows, counted from 0, or from the end if it is negative; the records say how long the list was.
An import replaces the whole list, so the lines of the baseline are imported again together with the new ones."""
import importlib, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); G = S.G; V = S.V; K = S.K; T = S.T
win, soft, FILLED, SELECT = S.win, S.soft, S.FILLED, S.SELECT
def wanted(no, id, base, *steps): return S.sample('wanted', f'{no:02}-{id}', base, *steps)
def table(grid, *rows): return ['table', grid, [[line, dict(cells)] for line, cells in rows]]
def edit(node, row, *keys): return ['edit', node, row, *(keys or ('delete',))]
def tab(name, *values): return win('optional', 1, *values, tab=name)
def at(i): return {'at': i}
IDS = [(r[1], r[2]) for r in FILLED['RadioIDList']]
# ---- numbers 1 to 3: lists in which lines are missing
WORDS = ['NORTH', 'EAST', 'SOUTH', 'WEST', 'RIVER', 'FOREST', 'HARBOR', 'DESERT', 'GLACIER']; FOUR = ['Zone', 'Scan List', 'Receive Group Call List', 'Roaming Zone']
def nine():
    """nine lines each of Zone, Scan List, Receive Group Call List and Roaming Zone, with members that no other line has"""
    ch = [dict(no=n, name=f'CHAN {n}', rx=f'{402.0125 + (n - 13) * 1.2375:.5f}', tx=f'{407.0125 + (n - 13) * 1.2375:.5f}', **({'Channel Type': 'A-Analog'} if n % 3 == 2 else {'Color Code': n % 16})) for n in range(13, 40)]; tg = [S.contact(7 + i, 70101 + 111 * i, f'TG {w}') for i, w in enumerate(WORDS)]
    d = S.lists(S.CHANNELS + ch, S.CONTACTS + tg, IDS, [(f'ZONE {w}', [13 + 3 * i + k for k in range(3)], 13 + 3 * i, '0') for i, w in enumerate(WORDS)], [(f'SCAN {w}', [13 + 3 * i + k for k in range(3)], S.TIMES) for i, w in enumerate(WORDS)], [(f'GROUP {w}', [f'TG {w}', f'TG {WORDS[(i + 1) % 9]}']) for i, w in enumerate(WORDS)])
    ro = [[str(4 + i), f'{451.0125 + i:.5f}', f'{456.0125 + i:.5f}', str(i + 1), 'Slot2', f'ROAM {w}'] for i, w in enumerate(WORDS)]
    return ['import', {'Channel': d['Channel'], 'ContactTalkGroups': d['ContactTalkGroups'], **{k: d[k] for k in ('Zone', 'ScanList', 'ReceiveGroupCallList')}, 'RoamingChannel': FILLED['RoamingChannel'] + ro, 'RoamingZone': [[str(i + 1), f'RZONE {w}', f'ROAM {w}|ROAM {WORDS[(i + 1) % 9]}'] for i, w in enumerate(WORDS)]}]
def choices(a, b, there, starts):
    """the fields of number 1: the A fields, Roaming Zone and two channels on line a, the B fields and two channels on line b, out of the lines that are there"""
    i, j = there.index(a), there.index(b); lists = lambda row, k: win('channel', row, ('Scan List', at(k + 1)), ('Receive Group List', at(k + 1)))
    return [lists(1, i), win('channel', 2, ('Scan List', at(i + 1))), lists(4, i), lists(3, j), lists(7, j), tab('Other', ('Priority Zone A', at(i)), ('Priority Zone B', at(j))),
        tab('Power-on', ('Default Startup Channel', 'On'), ('Startup Zone A', at(i)), ('Startup Channel A', at(starts[0])), ('Startup Zone B', at(j)), ('Startup Channel B', at(starts[1]))), tab('Work Mode', ('Display mode', 'Frequency'), ('MEM Zone(A)', at(i)), ('MEM Zone(B)', at(j))), tab('Auto repeater', ('Roaming Zone', at(i)))]
def missing():
    left = [3, 4, 6, 7, 8, 9]; gone = [edit(n, row) for n in FOUR for row in (5, 2, 1)]      # Startup Channel offers VFO first, then the three channels of the zone
    return [wanted(1, x, 'filled', nine(), *gone, *choices(a, b, left, starts)) for x, a, b, starts in (('a', 3, 9, (1, 3)), ('b', 4, 6, (2, 0)), ('c', 8, 7, (3, 2)))]
def moved():
    looks = [['look', 'channel', '', row] for row in (1, 2, 3)] + [['look', 'optional', t, 1] for t in ('Other', 'Power-on', 'Work Mode', 'Auto repeater')]; cut, copy, paste = ('ctrl', 'x'), ('ctrl', 'c'), ('ctrl', 'v')
    how = dict(a=[(2,), (1,)], b=[(4,)], c=[(7,), (4,)], d=[(4, *cut), (40, *paste)], e=[(4, *copy), (40, *paste), (4,)])
    return [wanted(2, x, 'filled', nine(), *choices(4, 7, list(range(1, 10)), (2, 3)), ['reopen'], *[edit(n, *q) for n in FOUR for q in qs], *(looks if x in 'bc' else [])) for x, qs in how.items()]
def deleted():
    """for each list a record that other fields use: (a) it is deleted, (b) only the line above it"""
    out = []; both = ('Priority Channel Select', SELECT[3])
    def pair(name, node, lines, above, *steps):
        for x, rows in (('a', lines), ('b', above)): out.append(wanted(3, f'{name}-{x}', 'filled', *steps, ['reopen'], *[edit(node, r) for r in rows]))
    ch = [dict(no=n, name=f'CHAN {n}', rx=f'{411.5125 + (n - 13) * 2.0125:.5f}', tx=f'{416.5125 + (n - 13) * 2.0125:.5f}', **({'Channel Type': 'A-Analog'} if n in (14, 15, 18) else {'Color Code': n - 10})) for n in range(13, 21)]
    d = S.lists(S.CHANNELS + ch, S.CONTACTS, IDS, [('ZONE EDGE', [14, 17, 20], 20, '0')], [(f'SCAN {w}', [14, 17, 20], S.TIMES) for w in ('EDGE', 'CORNER')], []); d['Zone'][0][0] = '4'; d['ScanList'][0][0], d['ScanList'][1][0] = '4', '5'
    # channel 14 is analog and 17 digital; the lists offer Current Channel or Off first, the alarm only channels that transmit in its way, and APRS only digital ones
    pair('channel', 'Channel', (17, 14), (16, 13), ['import', {'Channel': d['Channel'], 'Zone': FILLED['Zone'] + d['Zone'], 'ScanList': FILLED['ScanList'] + d['ScanList']}], win('scan', 4, both, ('Priority Channel 1', at(2)), ('Priority Channel 2', at(4))), win('scan', 5, both, ('Priority Channel 1', at(4)), ('Priority Channel 2', at(3))),
        win('zone', 4, ('A Channel', at(0)), ('B Channel', at(1))), tab('Power-on', ('Default Startup Channel', 'On'), ('Startup Zone A', at(3)), ('Startup Channel A', at(1))), win('alarm', 1, ('Analog Emergency ENI Send Select', 'Assigned Channel'), ('Analog Emergency Channel', at(3)), ('Digital Emergency ENI Send Select', 'Assigned Channel'), ('Digital Emergency Channel', at(6))),
        win('aprs', 1, ('Report Channel 1', at(7)), ('Report Channel 5', at(7))))
    tg = [S.contact(7 + i, 80203 + 97 * i, f'TG {w}') for i, w in enumerate(('PINE', 'OAK', 'ROSE', 'FERN', 'MOSS', 'REED'))]; con = {c[2]: c for c in S.CONTACTS + tg}; pick = sorted(con)
    ch = [dict(no=n, name=f'CHAN {n}', rx=f'{421.0125 + (n - 13) * 3.0125:.5f}', tx=f'{421.0125 + (n - 13) * 3.0125:.5f}', Contact=f'TG {w}') for n, w in ((13, 'ROSE'), (14, 'PINE'), (15, 'ROSE'), (16, 'FERN'))]; d = S.lists(S.CHANNELS + ch, S.CONTACTS + tg, IDS, [], [], [('GROUP EDGE', ['TG PINE', 'TG ROSE', 'TG FERN'])]); d['ReceiveGroupCallList'][0][0] = '4'
    pair('contact', 'Contact/Talk Groups', (9,), (8,), ['import', {'ContactTalkGroups': d['ContactTalkGroups'], 'Channel': d['Channel'], 'ReceiveGroupCallList': FILLED['ReceiveGroupCallList'] + d['ReceiveGroupCallList']}], table('keys', *[(k, digital(pick.index(f'TG {w}') + 1, 1)) for k, w in ((2, 'ROSE'), (5, 'ROSE'), (6, 'FERN'))]), ['look', 'channel', '', 13], ['look', 'channel', '', 16], ['look', 'group', '', 4])
    pair('radioid', 'Radio ID List', (5,), (4,), ['import', {'RadioIDList': FILLED['RadioIDList'] + [[str(4 + i), str(2345604 + i), f'ID {w}', ''] for i, w in enumerate(('DELTA', 'ECHO', 'FOX', 'GOLF'))]}], win('channel', 1, ('Radio ID', at(4))), win('channel', 3, ('Radio ID', at(5))), win('channel', 7, ('Radio ID', at(4))))
    pair('roamch', 'Roaming Channel', (6,), (5,), ['import', {'RoamingChannel': FILLED['RoamingChannel'] + [[str(4 + i), f'{461.0125 + i:.5f}', f'{466.0125 + i:.5f}', str(5 + i), 'Slot1', f'ROAM {w}'] for i, w in enumerate(('DELTA', 'ECHO', 'FOX', 'GOLF', 'HOTEL'))], 'RoamingZone': FILLED['RoamingZone'] + [['4', 'RZONE EDGE', 'ROAM DELTA|ROAM FOX|ROAM GOLF'], ['5', 'RZONE CORNER', 'ROAM HOTEL|ROAM FOX|ROAM DELTA']]}], ['look', 'roamzone', '', 4], ['look', 'roamzone', '', 5])
    pair('digital', 'Digital Contact List 1', (5,), (4,), ['import', {'DigitalContactList': FILLED['DigitalContactList'] + [[str(4 + i), str(3456701 + 11 * i), f'QZ1ZZ{"ABCDE"[i]}', f'PERSON {w}', 'Nowhere', 'NoState', 'NoLand', '', 'Private Call', a] for i, (w, a) in enumerate((('DELTA', 'None'), ('ECHO', 'Ring'), ('FOX', 'Online Alert'), ('GOLF', 'None'), ('HOTEL', 'Ring')))]}], ['friend', ['7654321', '3456712', '3456723', '3456745'], []])
    pair('fm', 'FM', (5,), (4,), ['import', {'FM': FILLED['FM'] + [[str(4 + i), f, 'Add'] for i, f in enumerate(('90.100', '92.300', '94.700', '96.900'))]}], tab('AM/FM', ('AM/FM Function', 'FM'), ('FM VFO/MEM', at(0)), ('FM Work Channel', at(4))))
    pair('am', 'AM Air', (5,), (4,), ['import', {'AMAir': FILLED['AMAir'] + [[str(4 + i), f, '1', f'AIR {w}'] for i, (f, w) in enumerate((('119.1000', 'DELTA'), ('121.2250', 'ECHO'), ('124.3500', 'FOX'), ('126.4750', 'GOLF')))]}], tab('AM/FM', ('AM/FM Function', 'AM(A)'), ('AM VFO/MEM', at(0)), ('AM Work Channel', at(4))))
    return out
# ---- numbers 4 and 14: hot keys and analog quick calls
def menu(i): return dict(mode=[1, 2], menu=[i, 14])      # Off, then 13 menus
def analog(i): return dict(mode=[0, 2], call=[1, 3], object=at(i))
def digital(contact, kind, content=None): return dict(mode=[0, 2], call=[2, 3], object={'contact': contact}, digi=at(kind), **({} if content is None else dict(content=at(content))))
def quick(*lines): return table('quick', *[(n, dict(type=[k, 4], id=at(j))) for n, k, j in lines])      # Operation Type: Off, DTMF, 2Tone, 5Tone
def hot_keys():
    con = S.CONTACTS + [S.contact(7, 3401207, 'PERSON IOTA', 'Private Call', 'Online Alert'), S.contact(8, 90308, 'TG KAPPA'), S.contact(9, 3401209, 'PERSON LAMBDA', 'Private Call'), S.contact(10, 90310, 'TG MU', alert='Online Alert'), S.contact(300, 3401300, 'PERSON OMEGA', 'Private Call', 'Ring')]; pick = sorted(c[2] for c in con); no = lambda name: pick.index(name) + 1      # the window to choose a contact shows them by their names
    texts = {'PrefabricatedSMS': [[str(i), f'Hot text number {i}'] for i in range(1, 6)], 'HotKey_State': [[str(i), f'STATE NO {i}'] for i in range(1, 7)]}; more = [n for n in range(1, 25) if n not in {c['no'] for c in S.CHANNELS}]; names = [c[2] for c in con]
    rows = [dict(no=n, name=f'KEY CHAN {n}', rx=f'{431.0125 + n * 0.5125:.5f}', tx=f'{431.0125 + n * 0.5125:.5f}', Contact=names[n % len(names)]) for n in more]; channels = S.lists(S.CHANNELS + rows, con, IDS, [], [], [])['Channel']
    only = ['import', {'ContactTalkGroups': con, **texts}]; full = ['import', {'Channel': channels, 'ContactTalkGroups': con, **texts}]; calls = quick((1, 1, 1), (2, 2, 2), (4, 3, 1))
    def many(shift):
        """24 keys: a menu on every second one, calls between them. Shifted by one key, the last of them comes first"""
        people = ['TG KAPPA', 'PERSON IOTA', 'ALL DELTA', 'TG ALPHA', 'PERSON OMEGA', 'TG MU']; keys = []; m = d = a = 0
        for k in range(24):
            if k % 2 or k in (20, 22): keys.append(menu((m + 5 * shift) % 14)); m += 1
            elif k % 4 == 0: keys.append(digital(no(people[(d + shift) % 6]), 1 + 2 * ((d + shift) % 2), None)); d += 1
            else: keys.append(analog(1 + a % 3)); a += 1
        if shift: keys = keys[-1:] + keys[:-1]; keys[0] = analog(2)
        return table('keys', *enumerate(keys, 1))
    tries = [(p, k) for p in ('PERSON IOTA', 'TG KAPPA', 'ALL DELTA') for k in range(5)]
    return [wanted(4, 'a', 'filled', full, calls, many(0)), wanted(4, 'b', 'filled', full, calls, many(1)), wanted(4, 'c', 'filled', only, table('keys', (2, digital(no('TG BETA'), 1)), (5, digital(no('PERSON OMEGA'), 1)), (6, digital(no('TG MU'), 3)), (24, digital(no('PERSON LAMBDA'), 1)))),
        wanted(4, 'd', 'filled', only, table('keys', *[(i, digital(no(p), k, {2: 3, 4: 4}.get(k))) for i, (p, k) in enumerate(tries, 1)])), wanted(4, 'e', 'filled', table('keys', *[(k, menu(13)) for k in (1, 2, 24)]))]
def quick_calls(): return [wanted(14, x, 'filled', quick(*lines)) for x, lines in (('dtmf', [(3, 1, 3)]), ('2tone', [(3, 2, 2)]), ('5tone', [(3, 3, 3)]), ('all', [(1, 3, 1), (2, 1, 1), (3, 2, 2), (4, 1, 2)]))]
# ---- numbers 5 and 6: codes, offsets and channels with gaps between them
def key(n, digits): return ''.join('0123456789ABCDEF'[(n * 7 + i * (2 * n + 1)) % 16] for i in range(digits))
def codes():
    out = []; six = ['import', {'Channel': [G.channel(n, f'CRYPT {n}', f'{438.0125 + n:.5f}', f'{433.0125 + n:.5f}', **{'Color Code': n}) for n in range(1, 7)]}]; extend = tab('Other', ('Encryption Type', 'Extend Encryption'))
    for x, lines in (('a', ((1, 20), (2, 10), (3, 30))), ('b', ((1, 3), (2, 1), (3, 2))), ('c', ((2, 200), (5, 7), (9, 5))), ('d', ((1, 20), (2, 10), (3, 30)))):
        steps = [six, extend] + [win('aes', row, ('Encryption Id', str(n)), ('Encryption Key', key(n, 64))) for row, n in sorted(lines, key=lambda q: -q[1])] + [win('arc4', row, ('No.', str(n)), ('Encryption ID', key(n + 1, 10))) for row, n in lines]
        steps += [win('channel', 1 + i, ('Extend Encryption Type', 'AES'), ('AES Digital Encryption', at(1 + i))) for i in range(3)] + [win('channel', 4 + i, ('Extend Encryption Type', 'ARC4'), ('ARC4 Encryption Code', at(1 + i))) for i in range(3)]
        out.append(wanted(5, x, 'new', *steps, *([['reopen'], win('aes', 1, ('Encryption Id', '77')), win('arc4', 1, ('No.', '77'))] if x == 'd' else [])))
    return out + [wanted(5, 'common', 'filled', tab('Other', ('Encryption Type', 'Common')), *[win('channel', row, ('Digital Encryption', [n, 33])) for row, n in ((1, 1), (3, 17), (7, 32))], ['reopen'], tab('Other', ('Encryption Type', 'Extend Encryption')))]
def gaps():
    ch = [G.channel(n, f'FAR {n}', f'{f:.5f}', f'{f:.5f}', **({'Channel Type': 'A-Analog'} if a else {'Color Code': i + 1})) for i, (n, f, a) in enumerate(((2, 440.0125, 1), (3, 441.0125, 0), (7, 442.0125, 1), (12, 443.0125, 0), (300, 444.0125, 1), (1000, 445.0125, 0), (4000, 446.0125, 0)))]; out = []
    start = [['import', {'Channel': ch}], win('dtmf', 1, ('M2', '20B'), ('M5', '5555D'), ('M16', '16*16#')), *[win('offset', row, ('Offset Frequency[MHz]', f)) for row, f in ((2, '0.60000'), (3, '5.00000'), (5, '1.60000'), (9, '7.60000'))]]
    # Report Channel offers Current Channel, the four digital channels, Channel VFO A and B
    for x, dtmf, (u, v), reports, (a, d) in (('a', 0, (1, 2), 0, (0, 1)), ('b', 1, (3, 4), 2, (1, 3)), ('c', 2, (4, 1), 5, (2, 2))):
        out.append(wanted(6, x, 'new', *start, win('alarm', 1, ('Analog Emergency Alarm', 'Both'), ('Analog ENI Type Select', 'DTMF'), ('Analog Emergency ID', at(dtmf)), ('Analog Emergency ENI Send Select', 'Assigned Channel'), ('Analog Emergency Channel', at(a)), ('Digital Emergency ENI Send Select', 'Assigned Channel'), ('Digital Emergency Channel', at(d))),
            tab('Auto repeater', ('Auto Repeater(UHF)', at(u)), ('Auto Repeater(VHF)', at(v))), win('aprs', 1, *[(f'Report Channel {i}', at((i + reports - 1) % 7)) for i in range(1, 9)])))
    return out
# ---- numbers 7, 9, 10, 11 and 17: windows that change or grey out what was entered
def scans():
    f = ['VFO Scan Start Freq(UHF)', 'VFO Scan End Freq(UHF)', 'VFO Scan Start Freq(VHF)', 'VFO Scan End Freq(VHF)']; rows = dict(a='410.01255 459.99995 136.00625 152.00005', b='425.12345 471.38751 145.98765 173.99995', c='400.00001 440.00006 149.99999 160.01875', d='434.99999 479.99994 140.00004 169.98754')
    return [wanted(7, x, 'new', tab('VFO Scan', *zip(f, v.split()))) for x, v in rows.items()]
def altitudes():
    unit = lambda u: ('Aprs Alt Data unit', u); alt = lambda u, n: win('aprs', 1, unit(u), ('Aprs Alt Data', n))
    return [wanted(9, f'meter-{n}', 'new', alt('Meter', n)) for n in ('1', '2', '5', '100', '1000', '3047', '9999')] + [wanted(9, 'feet-then-meter', 'new', alt('Feet', '1000'), ['reopen'], win('aprs', 1, unit('Meter'))), wanted(9, 'meter-then-feet', 'new', alt('Meter', '1000'), ['reopen'], win('aprs', 1, unit('Feet')))]
def long_keys():
    short = {t: [l for l in K.CHOICES[t] if 'Short Key' in l] for t in ('Key Function', 'BT')}; long = {t: [l for l in K.CHOICES[t] if 'Long Key' in l and '[s]' not in l] for t in short}
    chosen = [tab(t, *[(l, 'Off') for l in short[t]], *[(l, [2 + (3 * i + 5 * j) % 52, len(K.CHOICES[t][l])]) for i, l in enumerate(long[t])]) for j, t in enumerate(short)]; second = [tab(t, *[(l, ('Alarm', 'Monitor')[i % 2]) for i, l in enumerate(short[t])]) for t in short]; off = [tab(t, *[(l, 'Off') for l in short[t]]) for t in short]
    return [wanted(10, 'a', 'filled', *chosen, ['reopen'], *second), wanted(10, 'b', 'filled', *chosen, ['reopen'], *second, ['reopen'], *off), wanted(10, 'c', 'new', *[tab(t, *[(l, 'Alarm') for l in short[t]]) for t in short])]
def busy():
    kinds = K.CHOICES['channel']['Channel Type']; rows = [(4 * i + k + 1, kind, k) for i, kind in enumerate(kinds) for k in range(4)]; ch = ['import', {'Channel': [G.channel(n, f'BUSY {n}', f'{430.0125 + n:.5f}', f'{430.0125 + n:.5f}') for n, _, _ in rows]}]
    first = [ch] + [soft('channel', n, [('Channel Type', kind), ('Busy Lock/TX Permit', [k, 5])]) for n, kind, k in rows]; other = dict(zip(kinds, [kinds[1], kinds[0], kinds[3], kinds[2]]))      # four channels for each type: where the list is shorter, its choices come again
    return [wanted(11, 'a', 'new', *first), wanted(11, 'b', 'new', *first, ['reopen'], *[win('channel', n, ('Channel Type', other[kind])) for n, kind, _ in rows])]
def all_call():
    row = lambda i, kind, alert, x: [str(i), str(4100000 + 1111 * i + x), f'QZ2ZZ{"ABC"[i - 1]}', f'EVERY {"XY"[x]}{i}', 'Nowhere', 'NoState', 'NoLand', '', kind, alert]
    return [wanted(17, 'window', 'new', ['import', {'DigitalContactList': [row(1, 'Private Call', 'Ring', 0), row(2, 'Private Call', 'Online Alert', 0), row(3, 'Private Call', 'None', 0)]}], win('digital', 2, ('Call Type', 'All Call')), win('digital', 3, ('Call Type', 'Group Call'), ('Call Alert', at(-1)))),
        wanted(17, 'import', 'new', ['import', {'DigitalContactList': [row(1, 'Private Call', 'Online Alert', 1), row(2, 'All Call', 'Ring', 1), row(3, 'Private Call', 'Ring', 1)]}])]
# ---- numbers 12, 13, 15 and 16: tables and texts
def tone_id(n, digits): return ''.join('1357924680'[(n + i * (3 if n % 2 else 7)) % 10] for i in range(digits))      # no digit twice in a row
def letters(n, k): return ''.join(chr(65 + (n * 5 + i * 3) % 26) if i % 4 else str((n + i) % 10) for i in range(k))
FULL = dict(five_id=40, five_name=7, two_name=7, decode_name=7, state=32, kill=14, info_id=7, info_name=7)
def standards():
    n = len(K.FIVE); rows = [(i + 1, 41000 + 1213 * i, (4 * i + 3) % n, 33 + 4 * i) for i in range(n)]
    return [wanted(12, 'window', 'new', table('5tone', *[(line, dict(id=str(d), standard=[k, n], time=[t - 30, 71], name=f'W{line}')) for line, d, k, t in rows])), wanted(12, 'import', 'new', ['import', {'5ToneEncode': [[str(line), str(d + 7), K.FIVE[(k * 2 + 1) % n], str(130 - t), f'I{line}'] for line, d, k, t in rows]}])]
def decodes():
    line = lambda n, a, b, k, name: (n, {q: v for q, v in dict(first=a, second=b, response=k if k is None else [k, 3], name=name).items() if v is not None}); LAST = S_LINES['2tone-decode']
    full = [line(n, f'{288 + (n - 1) * 2818 // (LAST - 1)}.{5 if n == 2 else 0}', f'{3106 - (n - 1) * 2818 // (LAST - 1)}.0', n % 3, f'DE{n}') for n in range(1, LAST + 1)]
    return [wanted(13, 'a', 'new', table('2tone-decode', *full)), wanted(13, 'b', 'new', table('2tone-decode', line(2, '612.5', '1212.0', 1, 'SECOND'), line(5, '815.0', None, 2, 'FIFTH'), line(LAST, '1414.0', '414.5', 0, None))), wanted(13, 'c', 'new', table('2tone-decode', *full), ['reopen'], table('2tone-decode', *[(n, dict(name='', second='', first='')) for n in (1, 3)]))]
def full_texts():
    out = []
    def steps(q, less):
        """less: how many letters each text is shorter than its box"""
        k = iter(range(99)); f = lambda t: letters(q + next(k), FULL[t] - less(t, 0)); g = lambda t, j: letters(q + 20 + next(k), FULL[t] - less(t, j)); n = lambda t, j: tone_id(q + next(k), FULL[t] - less(t, j))
        return [win('dtmf', 1, ('Remotely Kill', n('kill', 0)), ('Remotely Stun', n('kill', 1))), table('5tone', *[(j + 1, dict(id=n('five_id', j), name=g('five_name', j))) for j in range(3)]), table('2tone', *[(j + 1, dict(first=f'{500 + 10 * j + q}.0', second=f'{900 + 10 * j + q}.0', name=g('two_name', j))) for j in range(3)]),
            table('2tone-decode', *[(j + 1, dict(first=f'{550 + 10 * j + q}.0', second=f'{950 + 10 * j + q}.0', name=g('decode_name', j))) for j in range(3)]), table('state', *[(line, dict(text=g('state', j))) for j, line in enumerate((1, 2, 3, 31, 32))]), *[win('5tone', 1, ('Information ID NO.', str(no)), ('Information ID', n('info_id', j)), ('Information Function Option', 'Call All'), ('Information Function Name', g('info_name', j))) for j, no in enumerate((1, 2))]]
    for x, q, less in (('full', 1, lambda t, j: 0), ('less', 7, lambda t, j: 1), ('mixed', 13, lambda t, j: 3 * (j % 2))): out.append(wanted(15, x, 'new', *steps(q, less)))
    long = {'5ToneEncode': [[str(j), tone_id(j, 60), 'ZVEI1', '70', letters(j, 20)] for j in (1, 2, 3)], '2ToneEncode': [[str(j), f'{700 + j}.0', f'{800 + j}.0', letters(j + 3, 20)] for j in (1, 2, 3)], 'HotKey_State': [[str(j), letters(j + 6, 40)] for j in (1, 2, 3, 31, 32)]}
    return out + [wanted(15, 'import', 'new', ['import', long])]
def other_texts():
    """number 16: many short texts together, at four lengths. Every second one is empty in the last sample"""
    out = []; turns = ['Call All', 'Emergency Alarm', 'Msg Group']
    for q, (x, size) in enumerate((('one', lambda m, i: 1), ('half', lambda m, i: (m + 1) // 2), ('less', lambda m, i: max(m - 1, 1)), ('every-second', lambda m, i: m if i % 2 == 0 else 0))):
        k = iter(range(200)); r = random.Random(f'D578UV wanted, other texts, {x}'); used = set(); special = (); t = lambda m: (lambda i: letters(i + 9 * q, size(m, i)))(next(k))
        def d(n):
            """n digits, none twice in a row. No ID comes twice, but for those of one digit, of which there are ten only"""
            while n:
                v = ''
                while len(v) < n: v += r.choice([c for c in '1234567890' if c != v[-1:]])
                if v not in used or n == 1 and len(used) > 9 and v not in special: used.add(v); return v
            return ''
        n7 = size(7, 0); own, wake, kill, stun = special = [d(n7) for _ in range(4)]      # the CPS wants the own ID and those of Wake Up, Kill and Stun to differ from each other and from all others
        steps = [win('5tone', 1, ('Information ID NO.', '16'), ('Information ID', wake), ('Information Function Option', 'Remotely Wake Up'), ('Information Function Name', letters(40 + q, n7))),
            win('5tone', 1, ('Self ID', own), ('BOT Encode ID', d(size(12, 0))), ('EOT Encode ID', '1223' if q == 1 else d(size(12, 1))))]      # one ID with a digit twice in a row
        for no in range(1, 16):
            option = {1 + q: 'Remotely Kill', 7 + q: 'Remotely Stun'}.get(no, turns[no % 3]); i = kill if no == 1 + q else stun if no == 7 + q else None; name = t(7)
            if q == 3: i = i or (d(7) if no % 2 else ''); name = letters(no, 7) if i and no % 4 != 1 else ''      # there is no name without an ID
            else: i = i or d(n7)
            steps.append(['window', '5tone', '', 1, [['Information ID NO.', str(no)], ['Information ID', i]] + ([['Information Function Option', option], ['Information Decoding Response', {'any': round(r.random() * 0.99, 4)}], ['Information Function Name', name]] if i else []), 'soft'])      # some options grey the response out, others offer two or three
        steps += [win('dtmf', 1, ('DTMF Self ID', '123'[:size(3, 0)]), ('PTT ID Starting(BOT)', d(size(16, 0))), ('PTT ID Ending(EOT)', d(size(16, 1)))), win('aprs', 1, ('TOCALL', ('Q', 'QZ0', 'QZ01Q', 'QZ012Z')[q]), ('Your Call Sign', ('Z', 'ZZ3', 'ZZ3ZZ', '')[q]), ('APRS Symbol Table', '\\/AB'[q]), ('APRS Map Icon', '->[&'[q])),
            tab('Power-on', ('Power-on Interface', 'Custom Char'), ('Power-on Password', 'On'), ('Power-on Password Char', d(size(8, 0))))]; a, b = t(14), t(14); steps.append(['press', 'optional', 'Power-on', 1, *[y for text, h in ((a, 163), (b, 180)) if text for y in ([331, h], {'type': text})]]); out.append(wanted(16, x, 'new', *steps))
    return out
# ---- numbers 18 and 19: the friend list, and columns of the APRS import that no window shows
def friends():
    rows = [(2, 'None'), (3, 'Ring'), (5, 'Online Alert'), (8, 'None'), (9, 'Ring'), (14, 'Online Alert'), (15, 'None'), (21, 'Ring'), (30, 'Online Alert'), (33, 'None')]; d = {n: str(5200000 + 1013 * n) for n, _ in rows}; people = ['import', {'DigitalContactList': [[str(n), d[n], f'QZ3ZZ{chr(65 + i)}', f'FRIEND {n}', 'Nowhere', 'NoState', 'NoLand', '', 'Private Call', a] for i, (n, a) in enumerate(rows)]}]; six = [d[n] for n in (14, 3, 30, 8, 33, 5)]
    return [wanted(18, 'a', 'new', people, ['friend', six, []]), wanted(18, 'b', 'new', people, ['friend', six, []], ['reopen'], ['friend', [], [5, 1]]), wanted(18, 'c', 'new', people, ['friend', six, []], ['reopen'], win('digital', 3, ('Call Alert', 'Online Alert')), win('digital', 14, ('Call Alert', 'None')))]
def aprs_columns(): return [wanted(19, x, 'filled', ['exchange', 'APRS', *change], ['look', 'aprs', '', 1]) for x, change in (('a', []), ('b', ['APRS TG', '12345']), ('c-1', ['Call Type', '1']), ('c-2', ['Call Type', '2']), ('d', ['Transmission Frequency [MHz]', '144.8']), ('e', ['', '1']))]
# ---- number 8: everything at once
LETTERS = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789 -./'
def word(r, low, most):
    while True:
        t = ''.join(r.choice(LETTERS) for _ in range(r.randint(low, most)))
        if t == t.strip() and '  ' not in t: return t
class Everything:
    """a random valid value in every field of every window, and in the tables inside windows; lists with random numbers of records on random lines"""
    far_contacts, far_channels = 6, 20                      # how many records lie beyond the lines that are in view
    def __init__(s, seed, ranges): s.r = random.Random(seed); s.ranges = ranges; s.names = set()
    def name(s, most, low=3):
        while True:
            t = word(s.r, low, most)
            if t not in s.names: s.names.add(t); return t
    def mhz(s, which=None):
        """a frequency of the 2.5 kHz steps, so that it needs all its decimals"""
        a, b = s.ranges[s.r.randrange(2) if which is None else which]
        while True:
            k = s.r.randrange(a * 400, b * 400)
            if k % 5: return f'{k / 400:.5f}'
    def places(s, most, low, high): return sorted(s.r.sample(range(1, most + 1), s.r.randint(low, high)))
    def number(s, a, b): return str(s.r.randint(a, b))
    def lines(s):
        r = s.r; ids = [[str(n), s.number(1000000, 9999999), s.name(16), ''] for n in s.places(38, 4, 12)]; numbers = r.sample(range(10000, 16000000), 194 + s.far_contacts); contacts = []; groups = 0
        for i, n in enumerate(s.places(38, 12, 25) + sorted(r.sample(range(60, 9999), s.far_contacts))): kind = 'Group Call' if i < 3 else r.choice(('Group Call', 'Private Call')); contacts.append([str(n), str(numbers[i]), s.name(16), kind, r.choice(('None', 'Online Alert') if kind == 'Group Call' else ('None', 'Ring', 'Online Alert'))])
        s.contacts = contacts; tg = [c for c in contacts if c[3] == 'Group Call']; scan = [(n, s.name(16)) for n in s.places(30, 3, 8)]; group = [(n, s.name(16)) for n in s.places(30, 3, 8)]; channels = {}
        for n in [1, 2, 3] + s.places(39, 12, 25) + sorted(r.sample(range(60, 3900), s.far_channels)):
            v = {c: r.choice(list(vs)) for c, vs in S.COLUMNS.items() if c not in ('Contact', 'Radio ID', 'Scan List', 'Receive Group List')}; c = r.choice(contacts); v.update({'Contact': c[2], 'Contact Call Type': c[3], 'Contact TG/DMR ID': c[1], 'Radio ID': r.choice(ids)[2], 'Scan List': r.choice(['None'] + [x[1] for x in scan]), 'Receive Group List': r.choice(['None'] + [x[1] for x in group])})
            channels[n] = G.channel(n, s.name(16), s.mhz(), s.mhz(), **v)
        ch = list(channels.values()); s.channels = [int(c[0]) for c in ch]; j = lambda m, k: '|'.join(c[k] for c in m); two = lambda c: [c[1], c[2], c[3]]; zones = []; scans = []
        for n in s.places(30, 4, 12): m = r.sample(ch, r.randint(2, 20)); zones.append([str(n), s.name(16), j(m, 1), j(m, 2), j(m, 3), *two(r.choice(m)), *two(r.choice(m)), r.choice('01')])
        for n, name in scan: m = r.sample(ch, r.randint(2, 18)); scans.append([str(n), name, j(m, 1), j(m, 2), j(m, 3), 'Off', 'Off', 'Off', '', '', 'Off', '', '', *S.TIMES])
        ro = [[str(n), s.mhz(0), s.mhz(0), r.choice([*map(str, range(16)), 'No Use']), r.choice(('Slot1', 'Slot2', 'No Use')), s.name(16)] for n in s.places(38, 5, 20)]
        d = {'Channel': ch, 'RadioIDList': ids, 'ContactTalkGroups': contacts, 'Zone': zones, 'ScanList': scans, 'ReceiveGroupCallList': [(lambda m: [str(n), name, j(m, 2), j(m, 1)])(r.sample(tg, r.randint(1, len(tg)))) for n, name in group],
            'AnalogAddressBook': [[str(n), s.number(10000, 99999999), s.name(15)] for n in s.places(38, 4, 20)], 'PrefabricatedSMS': [[str(n), s.name(60)] for n in s.places(38, 4, 20)], 'FM': [[str(n), f'{r.randrange(8805, 10795, 5) / 100:.3f}', r.choice(('Add', 'Del'))] for n in s.places(38, 4, 20)], 'RoamingChannel': ro,
            'RoamingZone': [[str(n), s.name(16), j(r.sample(ro, r.randint(1, len(ro))), 5)] for n in s.places(30, 3, 10)], 'AMAir': [[str(n), f'{r.randrange(4328, 5478) / 40:.4f}', r.choice('01'), s.name(16)] for n in s.places(38, 4, 20)], 'HotKey_State': [[str(n), s.name(16)] for n in s.places(32, 4, 20)],
            'DigitalContactList': [[str(n), str(7000000 + 991 * n + r.randrange(900)), f'QQ{r.randint(0, 9)}ZZ{r.choice("DEFGHK")}', s.name(16), s.name(15), s.name(16), s.name(16), s.name(16), 'Private Call', r.choice(('None', 'Ring', 'Online Alert'))] for n in s.places(38, 6, 20)],
            '5ToneEncode': [[str(n), tone_id(r.randrange(10), 5), r.choice(K.FIVE), s.number(30, 100), s.name(7)] for n in s.places(60, 4, 20)], '2ToneEncode': [[str(n), f'{r.randint(3000, 30000) / 10:.1f}', f'{r.randint(3000, 30000) / 10:.1f}', s.name(7)] for n in s.places(24, 4, 12)]}
        used = [int(r.choice(zones)[0]) - 1 for _ in range(32)]; d['GPSRoaming'] = [[str(x) for x in (r.randint(0, 1), used[i], r.randint(0, 89), r.randint(0, 1), r.randint(0, 179), r.randint(0, 1), *[f'{r.randint(0, 59):02}.{r.randint(0, 99):02}' for _ in range(4)], r.randint(1, 30000))] if r.random() < 0.6 else ['0'] * 6 + ['00.00'] * 4 + ['0'] for i in range(32)]; s.data = d
        v = {}
        for k in range(1, 33):
            if r.random() < 0.6: v.update({f'Receive Filter{k}': 1, f'Call Sign{k}': f'QQ{r.randint(0, 9)}ZZ{r.choice("DEFGHK")}', f'SSID{k}': r.randint(0, 16)})
        return [['import', d], ['import', {'APRS': [G.aprs(**v)]}]]
    def value(s, w, name, label, kind):
        r = s.r
        if kind == 'list': n = len(K.CHOICES[name][label]); return {'any': round(r.random(), 4)} if label in ('Busy Lock/TX Permit', 'Squelch Mode', 'PTT ID Pause Time[s]', 'Revert Channel') else [r.randrange(n), n]
        if kind == 'tick': return r.random() < 0.5
        if kind == 'other': return {'any': round(r.random(), 4)}
        t = V.TEXTS[name][label]
        if t.get('free'): return s.name(t['most'], 1)
        uhf = 'UHF' in label or name in ('channel', 'roamch'); freq = 'Freq' in label and 'Hz]' not in label or label in ('Receive Frequency', 'Transmit Frequency')
        if name == 'aprs' and label.startswith('Transmission Frequency'): return s.mhz(1)
        if name in ('VFO Scan', 'Auto repeater') and freq: a, b = s.ranges[0 if uhf else 1]; m = (a + b) // 2; return f'{(r.randrange(a * 400, m * 400) if "Start" in label or "Min" in label else r.randrange(m * 400 + 1, b * 400)) / 400:.5f}'
        return s.mhz(0) if freq and name in ('channel', 'roamch') else t['random'](r)
    def windows(s):
        r = s.r; places = {}; d = s.data; ROWS = dict(channel='Channel', zone='Zone', scan='ScanList', roamch='RoamingChannel', roamzone='RoamingZone', am='AMAir', fm='FM', radioid='RadioIDList', contact='ContactTalkGroups', sms='PrefabricatedSMS', group='ReceiveGroupCallList', digital='DigitalContactList', book='AnalogAddressBook'); steps = []
        for w, t, l in V.fields():
            if V.kind(w, t, l) != 'shown' and w not in ('device', 'friend', 'hotkey'): places.setdefault((w, t), []).append((l, V.kind(w, t, l)))
        for (w, t), fs in sorted(places.items(), key=lambda x: x[0][0] not in ('offset', 'aes', 'arc4', 'code', 'dtmf')):      # what other windows choose from comes first
            name = t or w; needs = S.NEEDS.get(name, {})
            if w in ROWS: rows = sorted(r.sample([int(x[0]) for x in d[ROWS[w]] if int(x[0]) <= 39], 3)); rows = [1, 2, 3] if w == 'channel' else rows
            else: rows = dict(offset=s.places(9, 4, 4), aes=s.places(9, 4, 4), arc4=s.places(9, 4, 4), code=s.places(20, 5, 5), gpsroam=[r.randint(1, 10), r.randint(11, 20)], gpsdeg=r.sample([i for i, x in enumerate(d['GPSRoaming'], 1) if x[10] != '0' and i > 20], 2)).get(w, [1])      # the CPS closes itself if the window with degrees is confirmed without a zone
            ids = r.sample(range(2, 60), 4) if w == 'aes' else r.sample(range(1, 256), 4) if w == 'arc4' else []
            if w == 'aes': ids.sort(reverse=True); r.shuffle(rows)      # a number that is in use is in the way of a higher one
            for i, row in enumerate(rows):
                got = {l: s.value(w, name, l, k) for l, k in fs if l not in T.EDITABLE or w == 'code'}
                if w == 'aes': got = {'Encryption Id': str(ids[i]), **got}
                if w == 'arc4': got = {'No.': str(ids[i]), **got}
                if w == 'contact': got['Call Type'] = [0 if d['ContactTalkGroups'][[int(x[0]) for x in d['ContactTalkGroups']].index(row)][3] == 'Private Call' else 1, 3] if i else [2, 3]      # one All Call at most, and at least one group stays
                if w == 'digital': got['Call Type'] = [r.randrange(2), 3]
                kinds = K.CHOICES['channel']['Channel Type']; heads = {}
                for l in r.sample(sorted(needs), len(needs)):
                    for q, v in needs[l]: heads.setdefault(q, v)
                if w == 'channel': heads['Channel Type'] = kinds[(row + r.randrange(2)) % 4] if row != 2 else 'A-Analog'
                if w == 'channel':
                    for q in ('Decode Tone', 'Encode Tone'):
                        if row == 2: got[q] = f'D{r.randrange(512):03o}{r.choice("NI")}'
                        else: heads.pop('CTCSS/DCS ' + q[:6], None)
                order = sorted(heads, key=lambda q: q != 'Channel Type'); values = [(q, heads[q]) for q in order] + [(l, v) for l, v in got.items() if l not in heads]; again = []
                for q in order:                               # in half of the cases the setting is changed afterwards, so that the fields that need it are greyed out
                    c = [v for v in K.CHOICES[name].get(q, []) if v != heads[q]] if q in got and q not in ('Channel Type', 'Information Function Option', 'Auto Reset Time[s]') and not (row == 2 and q.startswith('CTCSS')) else []
                    if c and r.random() < 0.5: again.append((q, 'Off' if 'Off' in c else r.choice(c)))
                if w == '5tone': values = [('Information ID NO.', str(r.randint(1, 14))), *[v for v in values if v[0] != 'Information ID NO.']]
                if name == 'AM/FM':                           # a Work Channel can only be chosen with MEM, the first choice, so that comes first and the drawn one afterwards
                    again = [v for v in values if v[0].endswith('VFO/MEM')] + again; values = [(q, at(0) if q.endswith('VFO/MEM') else v) for q, v in values]
                steps.append(soft(w, row, values, t)); steps += [soft(w, row, again, t)] if again else []
        return steps
    def tables(s):
        r = s.r; pick = sorted(c[2] for c in s.contacts); keys = []; out = [quick(*[(n, *r.choice(((1, r.randrange(3)), (2, r.randrange(3)), (3, r.randrange(3))))) for n in range(1, 5)])]
        for n in sorted(r.sample(range(1, 25), 14)): keys.append((n, r.choice((lambda: menu(r.randrange(14)), lambda: analog(r.randrange(5)), lambda: digital(r.randrange(1, min(len(pick), 24)), r.randrange(4))))()))
        out.append(table('keys', *keys)); out.append(table('2tone-decode', *[(n, dict(first=f'{r.randint(3000, 30000) / 10:.1f}', second=f'{r.randint(3000, 30000) / 10:.1f}', response=[r.randrange(3), 3], name=s.name(7))) for n in s.places(S_LINES['2tone-decode'], 4, 9)]))
        out.append(['press', 'optional', 'Power-on', 1, [331, 163], {'type': s.name(14, 5)}, [331, 180], {'type': s.name(14, 5)}]); return out + [['friend', [x[1] for x in r.sample(s.data['DigitalContactList'], 4)], []]]
    def edits(s, up):
        """eight edits: records deleted, cut and pasted, inserted, moved, and one copied to a far line, so many above the last one of the list"""
        r = s.r; near = lambda k: [int(x[0]) for x in s.data[k] if int(x[0]) <= 38]; row = lambda k: r.choice(near(k)[3:] or near(k)); names = {'Zone': 'Zone', 'ScanList': 'Scan List', 'RoamingChannel': 'Roaming Channel', 'FM': 'FM', 'AMAir': 'AM Air', 'PrefabricatedSMS': 'Prefabricated SMS', 'ReceiveGroupCallList': 'Receive Group Call List', 'DigitalContactList': 'Digital Contact List 1', 'RadioIDList': 'Radio ID List'}
        a, b, e = r.sample(near('Channel')[3:], 3); c = row('ContactTalkGroups'); gone = r.sample(sorted(names), 2); cut = r.choice([k for k in ('Zone', 'ScanList', 'FM', 'AMAir', 'PrefabricatedSMS', 'RoamingChannel') if k not in gone])
        return [edit(names[gone[0]], row(gone[0])), edit(names[gone[1]], row(gone[1])), edit('Channel', a), ['menu', 'Channel', b, 'Copy'], ['menu', 'Channel', r.choice((4, 5, 6)), 'Insert(Paste)'], edit('Contact/Talk Groups', c, 'ctrl', 'u'), edit('Channel', e, 'ctrl', 'd'), edit(names[cut], row(cut), 'ctrl', 'x'), edit(names[cut], 40, 'ctrl', 'v'), edit('Channel', 2, 'ctrl', 'c'), ['far', 'Channel', up, 'ctrl', 'v']]
EUROPE = ((400, 480), (136, 174)); AMATEUR = ((430, 440), (144, 146)); LESS = ((405, 470), (136, 174))
def everything():
    # the list of channels ends with 4000, VFO A and VFO B, so that the copies go to 4000, 3987 and VFO B
    out = []
    for n, (x, band, ranges, last) in enumerate((('a', None, EUROPE, []), ('b', None, EUROPE, []), ('c', None, EUROPE, []), ('d', None, EUROPE, []), ('e', None, EUROPE, []), ('amateur', 3, AMATEUR, []), ('commercial-8', 7, LESS, []), ('alias', None, EUROPE, [['operation', 'talker_alias', 'All Checked']]))):
        e = Everything(f'D578UV wanted, everything, {x}', ranges); steps = ([] if band is None else [['band', 0, band]]) + e.lines() + e.windows() + e.tables(); out.append(wanted(8, x, 'new', *steps, *last, *([['reopen'], *e.edits(dict(c=2, d=15, e=0)[x])] if x in 'cde' else [])))
    return out
S_LINES = {'2tone-decode': 16}                              # how many lines the decode table of 2Tone has; it takes tones from 288.0 to 3106.0 Hz
def samples():
    """in the order of the text that asks for them"""
    return sorted([x for f in (missing, moved, deleted, hot_keys, codes, gaps, scans, everything, altitudes, long_keys, busy, standards, decodes, quick_calls, full_texts, other_texts, all_call, friends, aprs_columns) for x in f()], key=lambda x: x['id'][:9])
