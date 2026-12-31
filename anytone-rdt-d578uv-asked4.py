# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The open samples `asked4-*`, the fourth list of samples that were asked for: what fields show whose record was moved, cut or deleted, and a few windows and numbers.
Here is only what they are: anytone-rdt-d578uv-asked4-make.py makes them. `asked4-a2-b-1` is the first of the two samples b of number A2. Every sample has a seed, names and numbers of its own.
Steps that only these samples have: `set`, a window filled in, with a picture of what a box offers where something is chosen; `rows`, lines of a table inside a window; `item` and `keys`, an item of the menu of a line, or keys pressed there; `then`, a window that is opened at once
when the finished file was opened again. In {'at': i, 'is': name} i is the place in the list of the box, counted from 0, and name the record that is meant.
More samples can be added as another function of GROUPS."""
import importlib, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); G = S.G; K = S.K
CONTACT, CHANNEL = 'Contact/Talk Groups', 'Channel'; DIGITAL, ANALOG, MIXED_A, MIXED_D = 'D-Digital', 'A-Analog', 'A+D TX A', 'D+A TX D'; BOTH = K.CHOICES['scan']['Priority Channel Select'][3]
def at(i, name=None): return {'at': i, **({'is': name} if name else {})}
def put(window, row, *values, tab=''): return ['set', window, tab, row, [list(v) for v in values]]
def option(tab, *values): return put('optional', 1, *values, tab=tab)
def rows(grid, *lines): return ['rows', grid, [[n, dict(cells)] for n, cells in lines]]
def keys(node, row, *k): return ['keys', node, row, *k]
def item(node, row, name): return ['item', node, row, name]
def then(window, row=1, tab='', **more): return ['then', window, tab, row, *([more] if more else [])]
def bring(**lists): return ['import', {k: v for k, v in lists.items()}]
AGAIN = ['reopen']
class List:
    """the lines of a list as the edits leave them: which record is on which line. An inserted line pushes every line from there on down by one, whether there is a gap or not"""
    def __init__(s, node, names): s.node, s.at, s.steps = node, dict(names), []
    def line(s, name): return next(n for n, t in s.at.items() if t == name)
    def do(s, *steps): s.steps += steps
    def insert(s, name, line):
        s.do(item(s.node, s.line(name), 'Copy'), item(s.node, line, 'Insert(Paste)')); s.at = {n + (n >= line): t for n, t in s.at.items()}; s.at[line] = f'a copy of {name}'
    def swap(s, a, b): u, v = s.at.pop(a, None), s.at.pop(b, None); s.at.update({n: t for n, t in ((a, v), (b, u)) if t})
    def down(s, line): s.do(item(s.node, line, 'Move Down')); s.swap(line, line + 1)
    def up(s, line): s.do(item(s.node, line, 'Move Up')); s.swap(line - 1, line)
    def move(s, name, line): s.do(keys(s.node, s.line(name), 'ctrl', 'x'), keys(s.node, line, 'ctrl', 'v')); s.at.pop(s.line(name)); s.at[line] = name
    def delete(s, name): s.do(keys(s.node, s.line(name), 'delete')); s.at.pop(s.line(name))
class Made:
    """the made-up records of one sample"""
    def __init__(s, id): s.id = id; s.r = random.Random(f'D578UV asked4, {id}'); s.used = set()
    def name(s, n=4):
        """a word that no other sample has: its last syllable is that of the sample, but for the shortest ones, which are only parts of a text"""
        own = ORDER.index(s.id[7:]); end = 'BCDFGHJKLMNPQRSTVWXZ'[own % 20] + 'AEIOUY'[own // 20]
        while True:
            t = ''.join(s.r.choice('BDFGKLMNPRSTVZ') + s.r.choice('AEIOU') for _ in range(n - (n > 2))) + end * (n > 2)
            if t not in s.used: s.used.add(t); return t
    def number(s, a=1000000, b=16000000):
        while True:
            n = str(s.r.randint(a, b))
            if n not in s.used: s.used.add(n); return n
    def mhz(s, low=400, high=480):
        while True:
            f = f'{s.r.randrange(low * 400 + 1, high * 400) / 400:.5f}'
            if f not in s.used: s.used.add(f); return f
    def lines(s, n, most, *there): return sorted(set(there) | set(s.r.sample([k for k in range(1, most + 1) if k not in there], n - len(there))))
    def until(s, make, right):
        """draws again until what is drawn has what the sample needs"""
        for _ in range(20000):
            x = make()
            if right(x): return x
        raise ValueError(f'{s.id}: nothing fits')
    def channel(s, line, **more): return G.channel(line, s.name(), s.mhz(), s.mhz(), **more)
    def channels(s, lines, kinds=(DIGITAL,), **more): return [s.channel(n, **{'Channel Type': s.r.choice(kinds), 'Color Code': s.r.randrange(15), **more}) for n in lines]
    def contact(s, line, kind='Group Call', alert='None'): return S.contact(line, s.number(), s.name(), kind, alert)
    def zone(s, line, m, a=None, b=None):
        a, b = a or m[0], b or m[-1]; return [str(line), s.name(), *('|'.join(c[i] for c in m) for i in (1, 2, 3)), *a[1:4], *b[1:4], '0']
    def scan(s, line, m): return [str(line), s.name(), *('|'.join(c[i] for c in m) for i in (1, 2, 3)), 'Off', 'Off', 'Off', '', '', 'Off', '', '', *S.TIMES]
    def group(s, line, m): return [str(line), s.name(), '|'.join(c[2] for c in m), '|'.join(c[1] for c in m)]
    def person(s, line, kind='Private Call', alert='None'): return [str(line), s.number(), f'QQ{s.r.randrange(10)}ZZ{s.r.choice("DEFGHK")}', s.name(), s.name(), s.name(), s.name(), s.name(), kind, alert]
def named(rows, i=1): return {int(x[0]): x[i] for x in rows}
# ---- A1: the windows of VFO A and VFO B
def vfo(m):
    x = m.id[-1]; looks = [then('channel', 4001), then('channel', 4002)]
    if x == 'a': return looks
    ids = [[str(n), m.number(), m.name(), ''] for n in m.lines(12, 24)]; tg = [m.contact(n, k) for n, k in zip(m.lines(14, 30), ['Group Call'] * 8 + ['Private Call'] * 5 + ['All Call'])]; pick = sorted(c[2] for c in tg); ch = m.channels(m.lines(16, 38), (DIGITAL, ANALOG)); d = dict(Channel=ch, RadioIDList=ids, ContactTalkGroups=tg)
    d['ScanList'] = [m.scan(n, m.r.sample(ch, 4)) for n in m.lines(10, 22)]; d['ReceiveGroupCallList'] = [m.group(n, m.r.sample(tg[:8], 3)) for n in m.lines(10, 22)]; d['5ToneEncode'] = [[str(n), str(m.r.choice((13579, 24680, 97531, 80642)) + 0), 'ZVEI1', '70', m.name(3)] for n in range(1, 7)]; d['2ToneEncode'] = [[str(n), f'{600 + 31 * n}.0', f'{1100 + 17 * n}.0', m.name(3)] for n in range(1, 7)]
    codes = put('dtmf', 1, *[(f'M{i}', f'{7 + i}{40 + i}A') for i in range(1, 6)]); choose = lambda label, values, i: (label, at(i, values[i])); own = lambda c: [(label, c[label]) for label in ('Receive Frequency', 'Transmit Frequency')]
    def freq(uhf, same=False): a = m.mhz(*((400, 480) if uhf else (136, 174))); return {'Receive Frequency': a, 'Transmit Frequency': a if same else m.mhz(*((400, 480) if uhf else (136, 174)))}
    def records(i): p = m.r.randrange(len(pick)); return [('Contact', {'contact': p, 'is': pick[p]}), choose('Radio ID', [q[2] for q in ids], i + 2), choose('Scan List', ['None'] + [q[1] for q in d['ScanList']], i + 3), choose('Receive Group List', ['None'] + [q[1] for q in d['ReceiveGroupCallList']], i + 4)]
    def digital(kind, uhf, i):
        """every field that a digital channel lets one set, with another value than that of a new codeplug"""
        return [('Channel Type', kind), *own(freq(uhf)), ('Correct Frequency[Hz]', str(130 + 210 * i)), ('Transmit Power', ('Low', 'Turbo')[i]), ('Busy Lock/TX Permit', at(1 + i)), *records(i), ('APRS Report Type', 'Digital'), ('Digital APRS PTT Mode', at(1)), ('Digital APRS Report Channel', at(3 + 2 * i)), ('Exclude Channel From Roaming', 'On'), ('DMR MODE', ('Repeater', 'DCDM/Double Slot')[i]), ('Color Code', ('9', '4')[i]), ('Slot', 'Slot2'),
            ('Random key', 'On'), ('Multiple key', 'On'), ('TX Interrupt', ('Low priority', 'High priority')[i]), ('SMS Forbid', 'On'), *[(t, True) for t in ('PTT Prohibit', 'APRS RX', 'Talk Around(Simplex)', 'Work Alone', 'Auto Scan', 'DataACK Disable', 'Send Talker Alias', 'TDMA Adaptive', 'Call Confirmation', 'SMS Confirmation', 'Ranging', 'BT Hands Free')]]
    def analog(kind, uhf, i):
        """the same for an analog one: tones, a signal, a squelch mode and the codes of three lists"""
        signal = ('5Tone', '2Tone')[i]; out = [('Channel Type', kind), *own(freq(uhf)), ('Correct Frequency[Hz]', str(170 + 330 * i)), ('Transmit Power', ('Mid', 'Low')[i]), ('Band Width', '25K'), ('Busy Lock/TX Permit', at(1 + i)), choose('Scan List', ['None'] + [q[1] for q in d['ScanList']], 6 - i), ('APRS Report Type', 'Analog'), ('Analog APRS PTT Mode', at(1 + i)), ('Analog APRS Report Freq', at(2 + 3 * i)),
            ('CTCSS/DCS Decode', ('CTCSS', 'DCS')[i]), ('CTCSS/DCS Encode', ('DCS', 'CTCSS')[i])]; out += [(('Encode Tone', 'Decode Tone')[i], ('D265N', 'D431I')[i])]
        for s in ('DTMF', '2Tone', '5Tone'): out += [('Optional Signal', s), *{'DTMF': [('DTMF ID', at(3 - i))], '2Tone': [('2Tone ID', at(4 - i))], '5Tone': [('5Tone ID', at(2 + i)), ('R5toneBot', at(1 + i)), ('R5ToneEot', at(3 + i))]}[s]]
        return out + [('Optional Signal', signal), ('Squelch Mode', at(3 + i)), ('PTT ID', ('Start', 'Start&End')[i]), ('Scrambler Set', ('2.9k', '4.095k')[i]), ('Custom CTCSS', ('77.7', '199.9')[i]), *[(t, True) for t in ('PTT Prohibit', 'APRS RX', 'Work Alone', 'Auto Scan', 'BT Hands Free', 'Compander')]]
    if x == 'b': a, b = digital(DIGITAL, 1, 0), analog(ANALOG, 0, 0)
    elif x == 'c': a, b = analog(ANALOG, 1, 1), digital(DIGITAL, 0, 1)
    else: a, b = ([*([('Channel Type', ANALOG), ('Reverse', True)] if i else []), ('Channel Type', kind), *own(freq(uhf)), *records(i)[:2], ('CTCSS/DCS Decode', 'CTCSS'), ('Color Code', str(6 + 5 * i)), ('Talk Around(Simplex)', True)] for i, (kind, uhf) in enumerate(((MIXED_A, 1), (MIXED_D, 0))))
    more = [int(c[0]) for c in m.r.sample(ch, 4)]; steps = [bring(**d), codes, put('channel', 4001, *a), put('channel', 4002, *b)]; other = lambda v, i: [(k, m.mhz() if k in ('Receive Frequency', 'Transmit Frequency') else w) for k, w in v]      # the ordinary channels have frequencies of their own
    return steps + [put('channel', n, *other(v, i)) for i, (n, v) in enumerate(zip(more, (a, b, a, b)))] + looks + [then('channel', n) for n in more]
# ---- A2 and A8: hot keys. A digital call offers five types: Off, the call of the kind of the contact, Hot Text, Call Tip, State Information
KIND = {'Off': 0, 'Group Call': 1, 'Person Call': 1, 'All Call': 1, 'Hot Text': 2, 'Call Tip': 3, 'State Information': 4}; OF = {'Group Call': 'Group Call', 'Person Call': 'Private Call', 'All Call': 'All Call'}
def call(pick, name, kind, content=None): return dict(mode=[0, 2], call=[2, 3], object={'contact': pick.index(name) + 1 if name else 0, 'is': name or 'Off'}, digi=at(KIND[kind], kind), **({} if content is None else dict(content=at(content[0] + 1, content[1]))))       # the list for Content has Off in front of the texts
def texts(m, n=8): return {'PrefabricatedSMS': [[str(k), f'MESSAGE {m.name()}'] for k in m.lines(n, 24)], 'HotKey_State': [[str(k), f'STATE {m.name()}'] for k in m.lines(n, 26)]}
def hot_keys(m):
    x = m.id.split('-')[2]; r = m.r; free = lambda at, n: n > 1 and n - 1 not in at; there = lambda at, n: n - 1 in at
    def draw():
        """thirty contacts: who is on which line, the line where one is inserted, and who loses the line to a gap or to another one"""
        lines = m.lines(30, 38); kinds = ['All Call'] + ['Private Call'] * 13 + ['Group Call'] * 16; r.shuffle(kinds); at = dict(zip(lines, kinds)); p = r.randint(9, 16); back = [n for n in lines if n > p]; gone = {k: [n for n in back if at[n] == OF[k] and free(at, n)] for k in OF}; kept = {k: [n for n in back if at[n] == OF[k] and there(at, n)] for k in OF}
        return lines, at, p, gone, kept, [n for n in lines if 1 < n < p]
    def fits(q):
        lines, at, p, gone, kept, front = q; full = lambda n: p in at and n > p
        if x == 'b': return len(gone['Group Call']) >= 2 and len(gone['Person Call']) >= 2 and gone['All Call'] and len(front) > 3
        if x in 'ci': return all(kept[k] for k in ('Group Call', 'Person Call')) and gone['Group Call' if x == 'i' else 'Person Call'] and len(front) > 3
        return len(front) > 5 and {'Private Call', 'Group Call'} <= {at[n] for n in front} and any(at[n] == 'All Call' for n in lines if n > 4) and sum(map(len, gone.values())) > 1
    lines, at_, p, gone, kept, front = m.until(draw, fits); con = [m.contact(n, at_[n]) for n in lines]; who = named(con, 2); pick = sorted(who.values()); t = texts(m); start = bring(ContactTalkGroups=con, **t); edits = List(CONTACT, who); every = next(who[n] for n in lines if at_[n] == 'All Call')
    some = lambda kind, ns, n: [who[k] for k in r.sample([k for k in ns if at_[k] == OF[kind]], n)]; any_of = lambda kind, n, but=(): r.sample([who[k] for k in lines if at_[k] == OF[kind] and who[k] not in but and k > 1], n); message = lambda i: (i, t['PrefabricatedSMS'][i][1]); state = lambda i: (i, t['HotKey_State'][i][1])
    if x == 'h':                                              # Off as Call Object: what Digi Call Type offers then isn't known, so its choices are named by their places
        cs = any_of('Group Call', 2) + any_of('Person Call', 2); table = [(1, dict(mode=[0, 2], call=[2, 3], object={'contact': 0, 'is': 'Off'})), *[(k, dict(mode=[0, 2], call=[2, 3], object={'contact': 0, 'is': 'Off'}, digi={'type': d})) for k, d in ((3, 'Group Call'), (6, 'Person Call'), (10, 'All Call'), (17, 'Call Tip'))]]
        table += [(8, call(pick, cs[0], 'Group Call')), (12, call(pick, cs[2], 'Person Call')), (14, call(pick, every, 'All Call')), (20, call(pick, cs[1], 'Hot Text', message(2))), (21, call(pick, cs[3], 'State Information', state(3))), (24, call(pick, cs[3], 'Off'))]
        return [start, rows('keys', *sorted(table)), AGAIN, then('hotkey', tab='keys')]
    back = [n for n in lines if n > p]; far = [n for n in range(46, 60)]
    if x == 'b':                                              # each type loses its contact on two keys. There is one All Call, so two keys have it
        g = some('Group Call', gone['Group Call'], 2); q = some('Person Call', gone['Person Call'], 2); types = [(g[0], 'Group Call'), (g[1], 'Group Call'), (q[0], 'Person Call'), (q[1], 'Person Call'), (every, 'All Call'), (every, 'All Call')]; r.shuffle(types); one = types.pop(0)
    elif x == 'a': one = (who[r.choice([n for n in front if at_[n] != 'All Call'])], None); types = []
    elif x == 'c': kind = r.choice(('Group Call', 'Person Call')); one = (who[r.choice(kept[kind])], kind); types = []
    elif x == 'i': one = None; types = [(who[r.choice(kept['Group Call'])], 'Group Call'), (who[r.choice(gone['Group Call'])], 'Group Call')]
    else: kind = r.choice(('Group Call', 'Person Call')); one = (any_of(kind, 1)[0], kind); types = []
    if one and one[1] is None: one = (one[0], next(k for k, v in OF.items() if v == at_[edits.line(one[0])]))
    but = [q[0] for q in types] + ([one[0]] if one else []); g, q = any_of('Group Call', 4, but), any_of('Person Call', 4, but); types += [(g[0], 'Group Call'), (q[0], 'Person Call'), *([] if x == 'b' else [(every, 'All Call')]), (g[1], 'Off'), (q[1], 'Call Tip'), (g[2], 'Hot Text'), (q[2], 'State Information'), (g[3], 'Call Tip'), (q[3], 'Hot Text')]
    lines_ = m.lines(len(types), 23); more = {'Hot Text': message, 'State Information': state}; cell = lambda n, d, i: call(pick, n, d, more[d](i % 7) if d in more else None); table = [(k + 1, cell(n, d, i)) for i, (k, (n, d)) in enumerate(zip(lines_, types))]
    calls = []
    if x == 'd': table.insert(0, (1, dict(mode=[1, 2], menu=[4, 14])))
    elif x == 'i': calls = [rows('quick', (1, dict(type=[2, 4], id=at(0))), (2, dict(type=[3, 4], id=at(1))))]; table.insert(0, (1, dict(mode=[0, 2], call=[1, 3], object=at(1))))
    else: table.insert(0, (1, cell(*one, 5)))
    if x == 'i': start[1].update({'2ToneEncode': [['1', '611.0', '1212.0', m.name(3)], ['2', '713.0', '1414.0', m.name(3)]], '5ToneEncode': [['1', '13579', 'ZVEI1', '70', m.name(3)], ['2', '24680', 'EEA', '50', m.name(3)]]})
    chosen = [c['object']['is'] for _, c in table if 'digi' in c]; idle = [who[n] for n in lines if who[n] not in chosen and at_[n] != 'All Call' and n > 1]
    if x in 'abci': edits.insert(r.choice([t for t in idle if edits.line(t) > 1]), p)
    elif x == 'd':
        for k in (p, r.choice([n for n in lines if n > p + 4])): edits.insert(r.choice(idle), k)
    elif x == 'e':
        names = list(dict.fromkeys(chosen)); edits.down(edits.line(names[1])); edits.up(edits.line(names[2])); near = [n for n in names[3:] if edits.line(n) > 2 and edits.line(n) - 1 not in edits.at]; edits.down(edits.line(near[0]) - 1); after = [n for n in names[3:] if n != near[0] and edits.line(n) + 1 not in edits.at]; edits.up(edits.line(after[0]) + 1); edits.down(edits.line(names[0]))      # Move Down on the empty line in front of a contact, and Move Up on the one behind another
    elif x == 'f':
        names = list(dict.fromkeys(chosen)); old = [edits.line(n) for n in names[:4]]
        for n, k in zip(names[:4], r.sample(far, 4)): edits.move(n, k)
        edits.move(idle[0], old[1])
    elif x == 'g':
        for n in dict.fromkeys([table[0][1]['object']['is'], every, *[t for t, d in types if d in ('Group Call', 'Person Call')], g[1]]): edits.delete(n)
    return [start, *calls, rows('keys', *table), AGAIN, *edits.steps, then('hotkey', tab='keys')]
# ---- A3 and A9: zones and other lists whose members go to another line or go away
def zones(m):
    x = m.id.split('-')[2]; r = m.r
    def draw():
        lines = m.lines(40, 56); z = []
        for k in range(6):
            q = sorted(r.sample(lines, r.randint(5, 20))); r.shuffle(q) if k in (1, 4) else None; z.append(q)
        a = [z[0][0], z[1][len(z[1]) // 2], z[2][-1], z[3][len(z[3]) // 2]]; b = [r.choice([n for n in q if n != c]) for q, c in zip(z, a)]
        if x == 'c': b = [min(z[0]), max(z[1]), sorted(z[2])[len(z[2]) // 2], b[3]]; a = [r.choice([n for n in q if n != c]) for q, c in zip(z, b)]
        return lines, z, a, b
    def fits(q):
        lines, z, a, b = q; gap = lambda n: n > 1 and n - 1 not in lines
        if any(z[k][0] == min(z[k]) for k in (1, 4)) or len(set(a + b)) < 8 or any(c == d for c, d in zip(a, b)): return False
        if x == 'b': return gap(a[0]) and gap(a[1])
        if x == 'c': return all(map(gap, b[:3]))
        return min(a + b) > 1
    lines, z, a, b = m.until(draw, fits); ch = m.channels(lines, (DIGITAL, ANALOG)); by = {int(c[0]): c for c in ch}; who = named(ch); where = m.lines(6, 24); out = [m.zone(n, [by[k] for k in q]) for n, q in zip(where, z)]; edits = List(CHANNEL, who); idle = r.choice([n for n in lines if n not in a + b and n > 1])
    chosen = [put('zone', n, ('A Channel', at(q.index(i), who[i])), ('B Channel', at(q.index(j), who[j]))) for n, q, i, j in zip(where, z, a, b)]; A, B = [who[n] for n in a], [who[n] for n in b]; looks = [then('zone', n) for n in where]
    if x in 'gh':                                             # a zone without members, on a line of its own
        empty = next(n for n in range(3, 40) if n not in where); name = m.name()
        if x == 'h': out.append([str(empty), name] + [''] * 9 + ['0']); out.sort(key=lambda q: int(q[0]))
        return [bring(Channel=ch, Zone=out), *([put('zone', empty, ('Zone Name', name))] if x == 'g' else []), *chosen, then('zone', empty), *looks]
    if x == 'a': [edits.insert(who[idle], edits.line(n)) for n in A[:2]]
    elif x == 'b': [edits.insert(who[idle], edits.line(n) - 1) for n in A[:2]]; edits.down(edits.line(A[0]) - 1)
    elif x == 'c': [edits.insert(who[idle], edits.line(n) - 1) for n in B[:3]]; [edits.down(edits.line(n) - 1) for n in B[:3]]
    elif x == 'd': edits.up(edits.line(A[0])); edits.down(edits.line(B[1])); edits.down(edits.line(A[2])); edits.up(edits.line(B[3]))
    elif x == 'e': edits.move(A[0], 71); edits.move(B[1], 84)
    elif x == 'f': [edits.delete(n) for n in (A[0], B[1], A[2], B[2])]
    return [bring(Channel=ch, Zone=out), *chosen, AGAIN, *edits.steps, *looks]
def scans(m):
    x = m.id.split('-')[2]; r = m.r
    def draw(): lines = m.lines(40, 56, *((1,) if x == 'b' else ())); return lines, [sorted(r.sample(lines, r.randint(6, 14))) for _ in range(5)]
    def pairs(q):
        lines, z = q; two = [r.sample(v, 2) for v in z]
        if x == 'b' and 1 in z[0] and lines[-1] in z[2]: two[0][0] = 1; two[2][1] = lines[-1]
        return lines, z, two
    def fits(q): lines, z, two = q; one = [n for v in two for n in v]; return len(set(one)) == 10 and (x != 'b' or two[0][0] == 1 and two[2][1] == lines[-1]) and (x != 'c' or two[0][0] > 2 and two[0][0] - 1 not in lines and two[1][1] > two[0][0]) and (x == 'b' or min(one) > 1)
    lines, z, two = m.until(lambda: pairs(draw()), fits); ch = m.channels(lines, (DIGITAL, ANALOG)); by = {int(c[0]): c for c in ch}; who = named(ch); where = m.lines(5, 22); edits = List(CHANNEL, who); P, Q = [who[a] for a, _ in two], [who[b] for _, b in two]
    chosen = [put('scan', n, ('Priority Channel Select', BOTH), ('Priority Channel 1', at(2 + v.index(a), who[a])), ('Priority Channel 2', at(2 + v.index(b), who[b]))) for n, v, (a, b) in zip(where, z, two)]; idle = r.choice([n for n in lines if n > 1 and all(n not in t for t in two)])
    if x in 'ab': [edits.delete(n) for n in (P[0], P[1], Q[2], Q[3])]
    elif x == 'c': edits.insert(who[idle], edits.line(P[0]) - 1); edits.down(edits.line(P[0]) - 1)
    else: edits.move(P[0], 73); edits.move(Q[1], 88)
    return [bring(Channel=ch, ScanList=[m.scan(n, [by[k] for k in v]) for n, v in zip(where, z)]), *chosen, AGAIN, *edits.steps, *[then('scan', n) for n in where]]
def only_member(m):
    """three records with one member, one with two and one without. The first one's member has an empty line in front of it, the second one's doesn't"""
    x = m.id.split('-')[2]; r = m.r; kind = {'a': 'group', 'b': 'group', 'c': 'zone', 'd': 'zone', 'e': 'scan', 'f': 'scan', 'g': 'roamzone', 'h': 'roamzone'}[x]
    def draw(): lines = m.lines(24, 36); return lines, r.sample(lines, 5)
    lines, (a, b, c, d, e) = m.until(draw, lambda q: q[1][0] > 2 and q[1][0] - 1 not in q[0] and q[1][1] > q[1][0] and q[1][1] - 1 in q[0] and min(q[1]) > 1)
    if kind == 'group': own = [m.contact(n) for n in lines]; node, i, make, names, table = CONTACT, 2, m.group, 'ContactTalkGroups', 'ReceiveGroupCallList'
    elif kind == 'roamzone': own = [[str(n), m.mhz(), m.mhz(), str(r.randrange(16)), 'Slot1', m.name()] for n in lines]; node, i, names, table = 'Roaming Channel', 5, 'RoamingChannel', 'RoamingZone'; make = lambda n, q: [str(n), m.name(), '|'.join(v[5] for v in q)]
    else: own = m.channels(lines, (DIGITAL, ANALOG)); node, i, names = CHANNEL, 1, 'Channel'; make, table = (m.zone, 'Zone') if kind == 'zone' else (m.scan, 'ScanList')
    by = {int(q[0]): q for q in own}; who = named(own, i); where = m.lines(5, 20); members = [[a], [b], [c], [d, e], []]; order = r.sample(range(5), 5); edits = List(node, who); idle = who[r.choice([n for n in lines if n > 1 and n not in (a, b, c, d, e)])]
    records = [([str(n), m.name()] + [''] * 9 + ['0'] if kind == 'zone' else make(n, [])) if not members[k] else make(n, [by[v] for v in members[k]]) for n, k in zip(where, order)]
    if x == 'a': edits.insert(idle, min(edits.line(who[a]) - 1, r.choice([n for n in lines if n < a] or [a])))
    elif x in 'ce': edits.insert(idle, edits.line(who[a]) - 1); edits.down(edits.line(who[a]) - 1)
    elif x in 'bdf': edits.delete(who[a]); edits.move(who[b], r.randint(60, 90))
    elif x == 'g': edits.delete(who[a])
    else: edits.delete(who[d]); edits.delete(who[e]); edits.move(who[b], r.randint(60, 90))
    return [bring(**{names: own, table: records}), AGAIN, *edits.steps, *[then(kind, n) for n in where]]
# ---- A5: codes that the lists don't have
def codes(m):
    x = m.id.split('-')[2]; r = m.r; signals = ('DTMF', '2Tone', '5Tone')
    if x in 'ab':
        there, ids = dict(a=((2, 3, 7), (1, 5, 9, 3)), b=((1, 4, 6, 10), (2, 5, 8, 12, 6)))[x]; where = iter(m.lines(len(ids) * 3, 34)); tone = {n: 5 * n for n in there}
        ch = [m.channel(next(where), **{'Channel Type': ANALOG, 'Optional Signal': s, 'DTMF ID': k, '2Tone ID': k, '5Tone ID': k, 'Busy Lock/TX Permit': 'Off'}) for k in ids for s in signals]
        lists = {'DTMFEncode': [[str(n), f'{n}{r.randint(100, 999)}'] for n in there], '2ToneEncode': [[str(n), f'{400 + 41 * n}.0', f'{900 + 23 * n}.0', m.name(3)] for n in there], '5ToneEncode': [[str(n), ''.join(r.sample('123456789', 5)), 'ZVEI1', '70', m.name(3)] for n in there]}
        return [bring(Channel=ch, **lists), *[then('channel', int(c[0])) for c in ch]]
    if x in 'cd':
        there, ids = dict(c=((2, 5, 9), (0, 1, 3, 5, 7, 10)), d=((1, 3, 4, 16), (0, 2, 4, 6, 12)))[x]; ch = [m.channel(n, **{'Channel Type': ANALOG, 'Optional Signal': '2Tone', '2TONE Decode': k, 'Busy Lock/TX Permit': 'Off'}) for n, k in zip(m.lines(len(ids), 34), ids)]
        return [bring(Channel=ch), rows('2tone-decode', *[(n, dict(first=f'{500 + 37 * n}.0', second=f'{1000 + 29 * n}.0', response=[n % 3, 3], name=m.name(3))) for n in there]), then('2tone', tab='2tone-decode', last=16), *[then('channel', int(c[0])) for c in ch]]
    if x in 'ef':
        ids = dict(e=(0, 1, 5, 99, 100), f=(2, 3, 50, 64, 98))[x]; ch = [m.channel(n, **{'Channel Type': ANALOG, 'Optional Signal': '5Tone', 'R5toneBot': a, 'R5ToneEot': b, 'Busy Lock/TX Permit': 'Off'}) for n, a, b in zip(m.lines(5, 34), ids, ids[2:] + ids[:2])]
        return [bring(Channel=ch), *[then('channel', int(c[0])) for c in ch]]
    there = dict(g=(1, 3, 8), h=(2, 3, 7))[x]; own = m.lines(6, 34); ch = m.channels(own); numbers = sorted(r.sample(range(10, 60), 3), reverse=True); arc = r.sample(range(1, 200), 3); digits = lambda n: ''.join(r.choice('0123456789ABCDEF') for _ in range(n))      # the highest number first: one that is in use is in the way of a higher one
    steps = [bring(Channel=ch), option('Other', ('Encryption Type', 'Extend Encryption')), *[put('aes', n, ('Encryption Id', str(k)), ('Encryption Key', digits(64))) for n, k in zip(there, numbers)], *[put('arc4', n, ('No.', str(k)), ('Encryption ID', digits(10))) for n, k in zip(there, arc)]]
    steps += [put('channel', n, ('Extend Encryption Type', t), (label, at(1 + i, f'line {there[i]}'))) for j, (t, label) in enumerate((('AES', 'AES Digital Encryption'), ('ARC4', 'ARC4 Encryption Code'))) for i, n in enumerate(own[3 * j:3 * j + 3])]
    return steps + [AGAIN, put('aes', 3, ('Encryption Id', {'first': 'Off'})), put('arc4', 3, ('No.', {'first': 'Off'})), *[then('channel', n) for n in own]]
# ---- A6: the emergency channels
def alarms(m):
    x = m.id[-1]; r = m.r
    if x == 'i': return [put('alarm', 1, ('Analog Emergency Alarm', 'Both'), ('Analog ENI Type Select', '5Tone'), ('Analog Emergency ID', at(0))), then('alarm')]
    if x == 'k': codes = {i: f'{r.randint(100, 999)}{"ABCD"[i % 4]}{i}' for i in range(1, 7)}; return [put('dtmf', 1, *[(f'M{i}', t) for i, t in codes.items()]), put('alarm', 1, ('Analog Emergency Alarm', 'Both'), ('Analog ENI Type Select', 'DTMF'), ('Analog Emergency ID', at(3, '4'))), AGAIN, bring(DTMFEncode=[[str(i), t] for i, t in codes.items() if i != 4]), then('alarm')]
    def draw(): lines = m.lines(12 if x in 'gh' else 20, 36); return lines, [r.choice((DIGITAL, ANALOG)) for _ in lines]
    def of(q, kind): return [n for n, k in zip(*q) if k == kind]
    def pick(q): d, a = of(q, DIGITAL), of(q, ANALOG); return (*q, *((d[0], a[0]) if x == 'd' else (r.choice(d[1:-1]), r.choice(a[1:-1])))) if min(len(d), len(a)) > 4 else None
    lines, kinds, d, a = m.until(lambda: pick(draw()), lambda q: q and min(q[2:]) > 2 and abs(q[2] - q[3]) > 2); ch = [m.channel(n, **{'Channel Type': k}) for n, k in zip(lines, kinds)]; who = named(ch); edits = List(CHANNEL, who); D, A = of((lines, kinds), DIGITAL), of((lines, kinds), ANALOG); looks = []
    chosen = put('alarm', 1, ('Analog Emergency ENI Send Select', 'Assigned Channel'), ('Analog Emergency Channel', at(A.index(a), who[a])), ('Digital Emergency ENI Send Select', 'Assigned Channel'), ('Digital Emergency Channel', at(D.index(d), who[d]))); turn = lambda n, k: put('channel', n, ('Channel Type', k))
    if x == 'a': edits.insert(who[r.choice([n for n in lines if n not in (a, d) and n > 1])], min(a, d))
    elif x == 'b': edits.down(edits.line(who[d])); edits.down(edits.line(who[a]))
    elif x in 'cd': edits.do(turn(d, ANALOG), turn(a, DIGITAL))
    elif x == 'e': edits.move(who[d], 64); edits.move(who[a], 79)
    elif x == 'f': edits.delete(who[d]); edits.delete(who[a])
    elif x == 'g': edits.do(*[turn(n, ANALOG) for n in D])
    else: edits.do(*[turn(n, DIGITAL) for n in A])
    return [bring(Channel=ch), chosen, AGAIN, *edits.steps, then('alarm')]
# ---- A7: Optional Setting, and lines that aren't there
def optional(m):
    x = m.id[-1]; r = m.r; fm = lambda lines: [[str(n), f, r.choice(('Add', 'Del'))] for n, f in zip(lines, (f'{k / 10:.3f}' for k in r.sample(range(881, 1079), len(lines))))]; am = lambda n: [[str(i), f'{r.randrange(4328, 5478) / 40:.4f}', '1', m.name()] for i in range(1, n + 1)]; tune = ('AM/FM Function', 'FM'); look = then('optional', tab='AM/FM')
    zone = lambda lines: (lambda ch: (ch, [m.zone(n, r.sample(ch, 4)) for n in lines]))(m.channels(m.lines(14, 30))); place = lambda rows, line: at([int(q[0]) for q in rows].index(line), next(q[1] for q in rows if int(q[0]) == line)); work = lambda label, rows, line: (label, place(rows, line))
    if x == 'a': return [bring(FM=fm((5, 9, 14))), look]
    if x == 'b': return [option('AM/FM', tune), bring(FM=fm((3, 40, 77))), look]
    if x == 'c': return [keys('FM', 1, 'delete'), option('AM/FM', tune), look]
    if x == 'd': d = fm(m.lines(14, 34)); n = int(d[6][0]); return [bring(FM=d), option('AM/FM', tune, ('FM VFO/MEM', at(0, 'MEM')), work('FM Work Channel', d, n)), AGAIN, keys('FM', n, 'ctrl', 'x'), keys('FM', int(d[-1][0]) + 1, 'ctrl', 'v'), look]
    if x == 'e': d = am(13); return [bring(AMAir=d), option('AM/FM', ('AM/FM Function', 'AM(A)'), ('AM VFO/MEM', at(0, 'MEM')), work('AM Work Channel', d, 7)), AGAIN, keys('AM Air', 7, 'delete'), look]
    if x in 'fg': d = am(11 if x == 'f' else 15); return [bring(AMAir=d), AGAIN, *([keys('AM Air', 1, 'delete')] if x == 'f' else [keys('AM Air', 1, 'ctrl', 'x'), keys('AM Air', 16, 'ctrl', 'v')]), then('am', 1), then('am', 2), look]
    if x in 'hi': ch, z = zone((2, 5, 9, 12)); b = 9 if x == 'h' else 12; return [bring(Channel=ch, Zone=z), option('Work Mode', ('Display mode', 'Frequency'), work('MEM Zone(A)', z, 5), work('MEM Zone(B)', z, b)), AGAIN, keys('Zone', b, 'ctrl', 'x'), then('optional', tab='Work Mode')]
    if x == 'k': return [keys('Zone', 1, 'delete'), option('Power-on', ('Default Startup Channel', 'On')), then('optional', tab='Power-on')]
    if x == 'l': ch, z = zone((4,)); own = z[0][2].split('|'); return [bring(Channel=ch, Zone=z), option('Power-on', ('Default Startup Channel', 'On'), work('Startup Zone A', z, 4), ('Startup Channel A', at(3, own[2])), work('Startup Zone B', z, 4), ('Startup Channel B', at(2, own[1]))), AGAIN, keys('Zone', 4, 'delete'), then('optional', tab='Power-on')]
    look = then('optional', tab='Auto repeater')
    if x in 'mn':                                             # the CPS takes this list only with the unit behind the number, as it exports it
        d = [[str(n), f'{r.randrange(1, 380) / 40 + 0.025:.5f}'] for n in ((1, 2, 4, 6, 9) if x == 'm' else (1, 3, 5, 8))]; u, v = 2, 3; pick = lambda i: at(1 + i, d[i][1]); gone = [int(d[u][0]), int(d[v][0])] if x == 'm' else [int(q[0]) for q in d]
        return [bring(AutoRepeaterOffsetFrequencys=[[n, f + ' MHz'] for n, f in d]), option('Auto repeater', ('Auto Repeater(UHF)', pick(u)), ('Auto Repeater(VHF)', pick(v))), ['back', 'AutoRepeaterOffsetFrequencys', gone], look]
    if x == 'o': return [keys('Roaming Zone', 1, 'delete'), look]
    ro = [[str(n), m.mhz(), m.mhz(), str(r.randrange(16)), 'Slot2', m.name()] for n in m.lines(10, 24)]; z = [[str(n), m.name(), '|'.join(q[5] for q in r.sample(ro, 3))] for n in m.lines(3, 16)]
    return [bring(RoamingChannel=ro, RoamingZone=z), option('Auto repeater', work('Roaming Zone', z, int(z[1][0]))), AGAIN, *[keys('Roaming Zone', int(q[0]), 'delete') for q in z], look]
# ---- A8: texts of hot keys, and friends
def go_away(m):
    x = m.id[-1]; r = m.r
    if x in 'ab':
        con = [m.contact(n, k) for n, k in zip(m.lines(12, 26), ['Group Call'] * 7 + ['Private Call'] * 5)]; pick = sorted(c[2] for c in con); t = texts(m, 10); sms, state = t['PrefabricatedSMS'], t['HotKey_State']; i, j = r.sample(range(1, 9), 4), r.sample(range(1, 9), 4); where = m.lines(8, 24); r.shuffle(where)
        table = [(n, call(pick, r.choice(pick), k, (v, src[v][1]))) for n, (k, v, src) in zip(where, [('Hot Text', v, sms) for v in i] + [('State Information', v, state) for v in j])]; at_ = [int(sms[v][0]) for v in i]; last = int(sms[-1][0])
        edits = [keys('Prefabricated SMS', at_[0], 'delete'), keys('Prefabricated SMS', at_[1], 'delete'), keys('Prefabricated SMS', at_[2], 'ctrl', 'x'), keys('Prefabricated SMS', last + 3, 'ctrl', 'v')]
        return [bring(ContactTalkGroups=con, **t), rows('keys', *sorted(table)), AGAIN, *edits, *([rows('state', *sorted((int(state[v][0]), dict(text='')) for v in j[:2]))] if x == 'b' else []), then('hotkey', tab='keys')]
    lines = m.lines(20, 34) if x == 'c' else m.lines(200, 230); people = [m.person(n) for n in lines]; n = len(people); i = r.sample(range(1, n), 8) if x == 'c' else sorted((1, 4, 60, 98, 103, 150, 194, 199)); r.shuffle(i); by = lambda k: int(people[k][0])
    return [bring(DigitalContactList=people), ['friend', [people[k][1] for k in i], []], AGAIN, keys('Digital Contact List 1', by(i[1]), 'delete'), keys('Digital Contact List 1', by(i[4]), 'delete'), keys('Digital Contact List 1', by(i[6]), 'ctrl', 'x'), then('friend')]
# ---- A10: channels entered by hand
MODES = K.CHOICES['channel']['DMR MODE']
def by_hand(m):
    x = m.id[-1]; r = m.r; kinds = K.CHOICES['channel']['Channel Type']
    def new(line, kind, same, *values): f = m.mhz(); return put('channel', line, ('Channel Type', kind), ('Channel Name', m.name()), ('Receive Frequency', f), ('Transmit Frequency', f if same else m.mhz()), *values)
    if x in 'ab': where = [n + 2 for n in m.lines(10, 34)]; return [new(n, DIGITAL if x == 'a' else (MIXED_A, MIXED_D)[i % 2], i % 4 > 1, ('DMR MODE', 'Repeater'), ('Color Code', c)) for i, (n, c) in enumerate(zip(where, '0 2 4 5 7 8 10 12 13 15'.split()))] + [then('channel', n) for n in where]
    if x in 'cd':
        where = [n + 2 for n in m.lines(16, 36)]; ticks = [(k, t, v) for k in kinds for t in (False, True) for v in (False, True)]; r.shuffle(ticks) if x == 'd' else None
        return [new(n, k, (i + i // 4) % 2 == 1, ('DMR MODE', 'Repeater'), ('Color Code', str(1 if x == 'c' else r.randrange(15))), *((('Talk Around(Simplex)', t), ('Reverse', v)) if x == 'c' else (('Reverse', v), ('Talk Around(Simplex)', t)))) for i, (n, (k, t, v)) in enumerate(zip(where, ticks))] + [then('channel', n) for n in where]
    where = [n + 2 for n in m.lines(12, 34)]
    if x == 'e': pairs = [(a, b) for a in MODES for b in MODES if a != b]; return [st for i, (n, (a, b)) in enumerate(zip(where, pairs)) for st in (new(n, DIGITAL, i % 2 == 1, ('DMR MODE', a)), put('channel', n, ('DMR MODE', b)))] + [then('channel', n) for n in where]
    ch = []
    for i, n in enumerate(where): f = m.mhz(); ch.append(G.channel(n, m.name(), f, f if i % 2 else m.mhz(), **{'DMR MODE': (1, 2, 3)[i % 3], 'Simplex': ('On', 'Off', 'Off')[i % 3], 'Channel Type': (DIGITAL, DIGITAL, MIXED_A, MIXED_D)[i // 3]}))
    return [bring(Channel=ch), *[then('channel', n) for n in where]]
# ---- A11 and A12: Call Alert and All Call
def alerts(m):
    x = m.id[-1]
    if x in 'ab':
        pairs = [('Online Alert', 'All Call'), ('Ring', 'Group Call'), ('Ring', 'All Call')] * 2; where = [n + 1 for n in m.lines(6, 28)]; first = [m.contact(1), m.contact(where[-1] + 3, 'Private Call')]; looks = [then('contact', n) for n in where]
        if x == 'b': return [bring(ContactTalkGroups=sorted(first + [m.contact(n, k, a) for n, (a, k) in zip(where, pairs)], key=lambda q: int(q[0])))] + looks
        return [bring(ContactTalkGroups=sorted(first + [m.contact(n, 'Private Call') for n in where], key=lambda q: int(q[0]))), *[put('contact', n, ('Call Alert', {'text': a}), ('Call Type', k)) for n, (a, k) in zip(where, pairs)], *looks]
    pairs = [(a, k) for a in ('Ring', 'Online Alert') for k in ('Group Call', 'All Call')] * 2; where = m.lines(8, 30); looks = [then('digital', n) for n in where]
    if x == 'd': return [bring(DigitalContactList=[m.person(n, k, a) for n, (a, k) in zip(where, pairs)]), *looks]
    return [bring(DigitalContactList=[m.person(n) for n in where]), *[put('digital', n, ('Call Alert', a), ('Call Type', k)) for n, (a, k) in zip(where, pairs)], *looks]
def all_calls(m):
    x = m.id[-1]; node = 'Digital Contact List 1'; more = lambda lines, *calls: [m.person(n, 'All Call' if n in calls else 'Private Call') for n in lines]
    if x in 'ab': d = more(range(1, 13), 6); again = m.person(3); return [bring(DigitalContactList=d), AGAIN, keys(node, 3, 'delete'), *([put('digital', 3, ('Name', again[3]), ('TG/DMR ID', again[1]), ('City', again[4]))] if x == 'b' else []), *[then('digital', n) for n in (6, 5, 7)]]
    if x == 'c': return [bring(DigitalContactList=more((1, 2, 4, 5, 9, 10, 11, 13, 15, 16, 20), 9)), *[then('digital', n) for n in (9, 5, 10)]]
    if x == 'd': return [bring(DigitalContactList=more(range(1, 16), 4, 11)), AGAIN, keys(node, 7, 'delete'), *[then('digital', n) for n in (4, 3, 5, 11, 10, 12)]]
    return [bring(DigitalContactList=more(range(1, 3001), 2741)), AGAIN, keys(node, 1203, 'delete'), *[then('digital', n) for n in (2741, 2740, 2742)]]
# ---- A13 and A14: 5Tone, and numbers
def function_names(m):
    x = m.id[-1]; one = lambda no, *values: put('5tone', 1, ('Information ID NO.', str(no)), *values); numbers = (2, 5, 9) if x == 'a' else (3, 7, 12); steps = []; digits = lambda: ''.join(m.r.sample('123456789', 5))
    if x == 'b': steps.append(one(16, ('Information ID', digits()), ('Information Function Option', 'Remotely Wake Up')))      # without such a record the CPS doesn't take Remotely Kill
    for no in numbers: steps += [one(no, ('Information ID', digits()), ('Information Function Option', 'Call All'), ('Information Function Name', m.name(3))), *([one(no, ('Information Function Option', 'Remotely Kill'))] if x == 'b' else []), one(no, ('Information Function Option', 'Squelch Off'))]
    return steps + [then('5tone', no=no) for no in numbers]
def numbers(m):
    x = m.id[-1]; r = m.r
    if x in 'ab':
        radius = (12500, 12881, 13643, 14170, 29264, 29791) if x == 'a' else (13262, 14024, 14551, 14932, 15313, 29645); rows_ = [[1, 0, r.randrange(90), r.randrange(2), r.randrange(180), r.randrange(2), *[f'{r.randrange(60):02}.00' for _ in range(4)], k] for k in radius]
        return [bring(GPSRoaming=S.gps(*rows_)), option('GPS/Ranging', ('Distance Unit', 'Inch System')), then('optional', tab='GPS/Ranging'), *[then('gpsroam', n) for n in range(1, 7)]]
    if x in 'cdef': return [put('aprs', 1, ('Aprs Alt Data unit', 'Feet'), ('Aprs Alt Data', dict(c='625', d='812', e='1875', f='9995')[x])), put('aprs', 1, ('Aprs Alt Data unit', 'Meter')), then('aprs')]
    if x in 'gh': return [option('VFO Scan', *zip([f'VFO Scan {a} Freq({b})' for b in ('UHF', 'VHF') for a in ('Start', 'End')], ('411.12343 462.98767 141.33332 167.77778' if x == 'g' else '402.71831 477.64219 137.90904 172.05056').split())), then('optional', tab='VFO Scan')]
    air = ('118.12345', '121.00001', '133.99999')
    if x == 'i': return [*[put('am', n, ('Frequency[MHz]', f), ('Name', m.name())) for n, f in enumerate(air, 1)], *[then('am', n) for n in (1, 2, 3)]]
    if x == 'k': return [bring(AMAir=[[str(n), f, '1', m.name()] for n, f in enumerate(air, 1)]), *[then('am', n) for n in (1, 2, 3)]]
    tg, f = ('70000', '700.5') if x == 'l' else ('16777215', '1299.975'); return [bring(APRS=[G.aprs(**{'APRS TG': tg, 'Transmission Frequency [MHz]': f, 'Your Call Sign': f'QQ{r.randrange(10)}ZZ{r.choice("DEF")}', 'Enter Your Sending Text': f'MADE UP {m.name()}'})]), then('aprs')]
# ---- A15: letters
def letters(m):
    x = m.id.split('-')[2]; sign = lambda t: put('aprs', 1, ('APRS Map Icon', t))
    if x in 'cd': one, two = ('.', ',') if x == 'c' else ('|', ';'); return [sign(one), ['look', 'aprs', '', 1], sign(two), then('aprs', mark=['APRS Map Icon'])]
    if x == 'e': return [bring(APRS=[G.aprs(**({'Your Call Sign': 'ZZ\t1QQ'} if m.id.endswith('1') else {'APRS Map Icon': '\t'}))]), then('aprs', mark=['Your Call Sign', 'APRS Map Icon'])]
    w = lambda: m.name(2); forms = [lambda: f'{w()}_{w()}', lambda: f'_{w()}', lambda: f'{w()}_', lambda: f'{w()}__{w()}', lambda: f'__{w()}', lambda: f'{w()}__', lambda: f'_{w()}_{w()}_']; m.r.shuffle(forms); text = iter([f() for _ in range(9) for f in forms]); where = m.lines(5, 30); named_ = lambda q, i: [[*c[:i], next(text), *c[i + 1:]] for c in q]
    ch = named_(m.channels(where), 1); con = named_([m.contact(n) for n in where], 2); z = named_([m.zone(n, m.r.sample(ch, 3)) for n in where], 1); ids = [[str(n), m.number(), next(text), ''] for n in where]; sms = [[str(n), next(text)] for n in where]; state = [[str(n), next(text)] for n in where]
    return [bring(Channel=ch, ContactTalkGroups=con, Zone=z, RadioIDList=ids, PrefabricatedSMS=sms, HotKey_State=state), put('aprs', 1, ('APRS Map Icon', '_'), ('APRS Symbol Table', '_')), then('aprs', mark=['APRS Map Icon', 'APRS Symbol Table']),
        *[then(k, n, mark=[label]) for k, label in (('channel', 'Channel Name'), ('zone', 'Zone Name'), ('contact', 'Name'), ('radioid', 'Radio ID Name'), ('sms', 'Content')) for n in where], then('hotkey', tab='state', last=32, cells=[['text', n] for n in where])]
GROUPS = {'a1': (vfo, 'a b c d'), 'a2': (hot_keys, 'a b-1 b-2 c d e f g-1 g-2 h i'), 'a3': (zones, 'a b-1 b-2 c-1 c-2 d e f g h'), 'a4': (scans, 'a b c d'), 'a5': (codes, 'a b c d e f g h'), 'a6': (alarms, 'a b c d e f g h i k'), 'a7': (optional, 'a b c d e f g h i k l m n o p'), 'a8': (go_away, 'a b c d'), 'a9': (only_member, 'a b c d e f g h'),
    'a10': (by_hand, 'a b c d e f'), 'a11': (alerts, 'a b c d'), 'a12': (all_calls, 'a b c d e'), 'a13': (function_names, 'a b'), 'a14': (numbers, 'a b c d e f g h i k l m'), 'a15': (letters, 'a b c d e-1 e-2')}
ORDER = [f'{g}-{x}' for g, (_, xs) in GROUPS.items() for x in xs.split()]      # new samples go behind the others, so that these keep their words
def samples(only=None):
    """all of them, or those of some groups or with some names"""
    return [S.sample('asked4', f'{g}-{x}', 'new', *make(Made(f'asked4-{g}-{x}'))) for g, (make, xs) in GROUPS.items() for x in xs.split() if only is None or g in only or f'{g}-{x}' in only or f'asked4-{g}-{x}' in only]
