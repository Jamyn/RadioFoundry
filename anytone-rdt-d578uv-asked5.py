# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The open samples `asked5-*`, the fifth list of samples that were asked for: what a window shows if a box names a line of another list and there is no record on that line any more, and a few more questions about windows.
Here is only what they are: anytone-rdt-d578uv-asked5-make.py makes them. `asked5-1-a1` is sample a1 of number 1 of that list, `asked5-11-3a` the first one of rule 3 of number 11. Every sample has a seed, names and numbers of its own.
The steps are those of anytone-rdt-d578uv-asked4.py, and two more: `lines`, a list that is exported and imported again with records on other lines, [line, [the lines where it is afterwards]]; and `once-more`, between the windows that are looked at: the CPS is started anew and the same file is opened a second time.
More samples can be added as another function of GROUPS."""
import importlib, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); B = importlib.import_module('anytone-rdt-d578uv-asked4'); S, G, K = B.S, B.G, B.K
CONTACT, CHANNEL, DIGITAL, ANALOG, MIXED_A, MIXED_D, BOTH, AGAIN = B.CONTACT, B.CHANNEL, B.DIGITAL, B.ANALOG, B.MIXED_A, B.MIXED_D, B.BOTH, B.AGAIN; at, put, option, rows, keys, item, then, bring, named, call, texts, OF = B.at, B.put, B.option, B.rows, B.keys, B.item, B.then, B.bring, B.named, B.call, B.texts, B.OF
ONCE_MORE = ['once-more']
NODES = {'Channel': CHANNEL, 'ContactTalkGroups': CONTACT, 'Zone': 'Zone', 'ScanList': 'Scan List', 'ReceiveGroupCallList': 'Receive Group Call List', 'RoamingZone': 'Roaming Zone', 'RoamingChannel': 'Roaming Channel', 'RadioIDList': 'Radio ID List', 'FM': 'FM', 'AMAir': 'AM Air', 'PrefabricatedSMS': 'Prefabricated SMS'}      # the lists of the main window whose lines have keys: copy, cut, paste and delete
NAME = {'ContactTalkGroups': 2, 'RadioIDList': 2, 'RoamingChannel': 5, 'AMAir': 3}      # the column with the name, if it isn't the second one
def lines(kind, *moves): return ['lines', kind, [[n, list(to)] for n, to in moves]]
class List(B.List):
    """the same, and what `lines`, a paste over another record and a delete of a far line do"""
    def __init__(s, kind, names): super().__init__(NODES.get(kind), names); s.kind = kind
    def put(s, *moves): s.do(lines(s.kind, *moves)); s.at = moved(s.at, moves)
    def over(s, a, b): s.do(keys(s.node, a, 'ctrl', 'c'), keys(s.node, b, 'ctrl', 'v')); s.at[b] = s.at[a]
def moved(there, moves):
    """which record is on which line after that"""
    go = dict((n, to) for n, to in moves); new = {k: t for n, t in there.items() for k in go.get(n, ())}; return {**{n: t for n, t in there.items() if n not in go}, **new}
class Made(B.Made):
    """the made-up records of one sample. Names end in a vowel and a consonant that only this sample has; those of asked4 end in a vowel"""
    def __init__(s, id): super().__init__(id); s.x = id.split('-', 2)[2]; s.r = random.Random(f'D578UV asked5, {id}')
    def name(s, n=4):
        own = ORDER.index(s.id[7:]); end = 'AEIOU'[own // 20] + 'BCDFGHJKLMNPQRSTVWXZ'[own % 20]
        while True:
            t = ''.join(s.r.choice('BDFGKLMNPRSTVZ') + s.r.choice('AEIOU') for _ in range(n - (n > 2))) + end * (n > 2)
            if t not in s.used: s.used.add(t); return t
    def apart(s, n, most, first=3, empty=2):
        """n lines with at least two empty ones between them; the lowest isn't line 1"""
        room = most - first - (n - 1) * (empty + 1); cut = sorted(s.r.randint(0, room) for _ in range(n)); return [first + i * (empty + 1) + c for i, c in enumerate(cut)]
    def fm(s, at_): return [[str(n), f'{k / 10:.3f}', s.r.choice(('Add', 'Del'))] for n, k in zip(at_, s.r.sample(range(881, 1079), len(at_)))]
    def roam(s, at_): return [[str(n), s.mhz(), s.mhz(), str(s.r.randrange(16)), 'Slot1', s.name()] for n in at_]
    def roamzone(s, line, q): return [str(line), s.name(), '|'.join(v[5] for v in q)]
# ---- number 1: a chosen line is empty, for every box. Also rule 3 of number 11: another record is on it
ORDERED = ('ScanList', 'Zone', 'ReceiveGroupCallList', 'RoamingZone', 'RadioIDList', 'RoamingChannel', 'FM', 'AutoRepeaterOffsetFrequencys', 'DTMFEncode', '2ToneEncode', '5ToneEncode', 'AMAir')      # the lists with members before those that the members are in, so that each is exported while all its members are there
class Big:
    """a codeplug with records on seven lines of each list, and one of them, the target, that is chosen in every box. where: whether the target is the lowest line, the highest one or one between. second: whether this is the second sample of its pair. near: the line in front of the target has a record too"""
    def __init__(s, m, where, second=False, near=False):
        r = m.r; s.m, s.second = m, second; s.where, s.near = where, near; d = s.d = {}; s.t = {}
        def place(kind, n, most):
            """lines, and which of them is the target"""
            q = m.apart(n, most); i = {'front': 0, 'behind': n - 1}.get(where, r.randrange(2, n - 1) if n > 3 else 1)
            if near: q[i - 1] = q[i] - 1
            s.t[kind] = q[i]; return q
        q = place('Channel', 22, 78); t = [q.index(s.t['Channel'])]; t = {'front': [0, 1], 'behind': [21, 20]}.get(where) or m.until(lambda: r.sample(range(6, 16), 2), lambda v: abs(v[0] - v[1]) > 2)
        if near: q = m.apart(22, 78); q[t[0] - 1], q[t[1] - 1] = q[t[0]] - 1, q[t[1]] - 1
        kinds = [None] * 22; s.D, s.A = (q[i] for i in (t[::-1] if second else t)); fixed = {t[0]: 'DA'[second], t[1]: 'AD'[second]}
        if near: fixed.update({i - 1: k for i, k in list(fixed.items())})      # the record that comes onto the line is of the same type, so that the box still offers it
        left = list('D' * 11 + 'A' * 11); [left.remove(k) for k in fixed.values()]; r.shuffle(left); kinds = [fixed.get(i) or left.pop() for i in range(22)]
        ch = d['Channel'] = [m.channel(n, **{'Channel Type': {'D': DIGITAL, 'A': ANALOG}[k], 'Color Code': r.randrange(15), **({'Busy Lock/TX Permit': 'Off'} if k == 'A' else {})}) for n, k in zip(q, kinds)]; by = {int(c[0]): c for c in ch}; s.digital, s.analog = ([n for n, k in zip(q, kinds) if k == w] for w in 'DA'); close = {n - 1 for n in (s.D, s.A)}
        idle = {'D': [n for n in s.digital if n != s.D and n not in close], 'A': [n for n in s.analog if n != s.A and n not in close]}; own = r.sample(idle['D'], 2) + r.sample(idle['A'], 3); s.boxes = [by[n][1] for n in own]; spare = r.sample([n for n in q if n not in own + [s.D, s.A] and n not in close], 3)      # these are for the boxes of the window Channel. With three more they are the eight that nothing chooses
        free = [n for n in q if n not in own + spare + [s.D, s.A]]; s.other = r.choice([n for n in free if n in s.digital]); members = lambda n, *must: (lambda v: v[:2] + list(must) + v[2:])(r.sample([k for k in free if k not in must], n - len(must)))      # the third one is the target
        def named_list(kind, n, most, make): d[kind] = [make(k, k == s.t[kind]) for k in place(kind, n, most)]
        def with_members(kind, make, five):
            """the record whose third member is the target isn't the chosen one"""
            q = place(kind, 7, 30); s.own = getattr(s, 'own', {}); s.own[kind] = r.choice([n for n in q if n != s.t[kind] and n != s.t[kind] - 1]); d[kind] = [make(n, five() if n == s.own[kind] else None) for n in q]
        for kind, make, target in (('Zone', m.zone, s.D), ('ScanList', m.scan, s.A)): with_members(kind, lambda n, v: make(n, [by[k] for k in v or members(r.randint(3, 6))]), lambda: members(5, target))
        kind_of = lambda n: 'Group Call'; c = place('ContactTalkGroups', 7, 32); rest = [n for n in c if n != s.t['ContactTalkGroups']]; one, all_ = r.sample(rest, 2); d['ContactTalkGroups'] = [m.contact(n, {one: 'Private Call', all_: 'All Call'}.get(n, 'Group Call')) for n in c]; tg = {int(v[0]): v for v in d['ContactTalkGroups']}; group = [n for n in rest if n not in (one, all_)]
        with_members('ReceiveGroupCallList', lambda n, v: m.group(n, [tg[k] for k in v or r.sample(group, 3)]), lambda: group[:2] + [s.t['ContactTalkGroups']] + group[2:])
        d['RoamingChannel'] = m.roam(place('RoamingChannel', 7, 32)); ro = {int(v[0]): v for v in d['RoamingChannel']}; rest_ = [n for n in ro if n != s.t['RoamingChannel']]
        with_members('RoamingZone', lambda n, v: m.roamzone(n, [ro[k] for k in v or r.sample(rest_, 3)]), lambda: (lambda v: v[:2] + [s.t['RoamingChannel']] + v[2:])(r.sample(rest_, 4)))
        named_list('RadioIDList', 7, 30, lambda n, _: [str(n), m.number(), m.name(), '']); d['FM'] = m.fm(place('FM', 7, 34)); d['PrefabricatedSMS'] = [[str(n), f'MESSAGE {m.name()}'] for n in place('PrefabricatedSMS', 7, 30)]; d['HotKey_State'] = [[str(n), f'STATE {m.name()}'] for n in place('HotKey_State', 3, 20)]
        f = r.sample(range(3, 380), 7); d['AutoRepeaterOffsetFrequencys'] = [[str(n), f'{k / 40:.5f} MHz'] for n, k in zip(place('AutoRepeaterOffsetFrequencys', 7, 30), f)]
        d['2ToneEncode'] = [[str(n), f'{r.randint(400, 900)}.0', f'{r.randint(901, 1900)}.0', m.name(3)] for n in place('2ToneEncode', 7, 23)]; d['5ToneEncode'] = [[str(n), ''.join(r.sample('123456789', 5)), 'ZVEI1', '70', m.name(3)] for n in place('5ToneEncode', 7, 34)]
        s.dtmf = {n: f'{r.randint(100, 999)}{"ABCD"[n % 4]}{n}' for n in place('DTMFEncode', 5, 15)}; s.air = {n: (f'{r.randrange(4728, 5478) / 40:.5f}', m.name()) for n in place('AMAir', 7, 30)}; s.decode = {n: dict(first=f'{r.randint(400, 900)}.0', second=f'{r.randint(901, 1900)}.0', response=[r.randrange(3), 3], name=m.name(3)) for n in place('2tone-decode', 3, 12)}
        s.aes = dict(zip(place('aes', 3, 14), sorted(r.sample(range(20, 60), 3), reverse=True))); s.arc4 = dict(zip(place('arc4', 3, 14), r.sample(range(1, 200), 3))); s.key = lambda n: ''.join(r.choice('0123456789ABCDEF') for _ in range(n))
        names = {k: named(v, NAME.get(k, 1)) for k, v in d.items()}; names['AMAir'] = {n: v[1] for n, v in s.air.items()}; names['DTMFEncode'] = {n: str(n) for n in s.dtmf}; s.lists = {k: List(k, v) for k, v in names.items()}
    def name(s, kind): return s.names[kind]
    def rank(s, kind, line=None):
        """the place of the target in a box that offers the records of this list in the order of their lines"""
        q = sorted({'2tone-decode': s.decode, 'aes': s.aes, 'arc4': s.arc4}.get(kind) or s.lists[kind].at); return q.index(line or s.t[kind])
    def pick(s, kind, first=0): return at(first + s.rank(kind), s.lists[kind].at[s.t[kind]] if kind in s.lists else None)
    def codes(s, extend=True):
        """what is filled in by hand: the lists that aren't imported, and those whose lines the import doesn't keep"""
        out = [put('dtmf', 1, *[(f'M{n}', t) for n, t in s.dtmf.items()]), *[put('am', n, ('Frequency[MHz]', f), ('Name', t)) for n, (f, t) in s.air.items()], rows('2tone-decode', *s.decode.items())]
        return out + ([*[put('aes', n, ('Encryption Id', str(k)), ('Encryption Key', s.key(64))) for n, k in s.aes.items()], *[put('arc4', n, ('No.', str(k)), ('Encryption ID', s.key(10))) for n, k in s.arc4.items()]] if extend else [])
    def channels(s, extend=True):
        """the boxes of the window Channel, on two digital and three analog channels: one signal at a time has its boxes"""
        L = s.lists; line = L['Channel'].line; con = sorted(L['ContactTalkGroups'].at.values()); who = L['ContactTalkGroups'].at[s.t['ContactTalkGroups']]; scan = ('Scan List', s.pick('ScanList', 1)); common = [('Contact', {'contact': con.index(who), 'is': who}), ('Radio ID', s.pick('RadioIDList')), scan, ('Receive Group List', s.pick('ReceiveGroupCallList', 1))]; a, b, c, e, f = s.boxes
        return [put('channel', line(a), *common, *([('Extend Encryption Type', 'AES'), ('AES Digital Encryption', s.pick('aes', 1))] if extend else [])), put('channel', line(b), *common, *([('Extend Encryption Type', 'ARC4'), ('ARC4 Encryption Code', s.pick('arc4', 1))] if extend else [])),
            put('channel', line(c), scan, ('Optional Signal', 'DTMF'), ('DTMF ID', s.pick('DTMFEncode'))), put('channel', line(e), ('Optional Signal', '2Tone'), ('2Tone ID', s.pick('2ToneEncode')), ('2TONE Decode', s.pick('2tone-decode'))), put('channel', line(f), ('Optional Signal', '5Tone'), ('5Tone ID', s.pick('5ToneEncode')), ('R5toneBot', s.pick('5ToneEncode')), ('R5ToneEot', s.pick('5ToneEncode')))]
    def settings(s):
        """every box of the windows that the CPS has once, chosen by hand"""
        L = s.lists; ch = L['Channel'].at; z = s.pick('Zone'); own = next(q for q in s.d['Zone'] if int(q[0]) == s.t['Zone'])[2].split('|'); second = at(2, own[1]); FM, AM = [('AM/FM Function', 'FM'), ('FM VFO/MEM', at(0, 'MEM')), ('FM Work Channel', s.pick('FM'))], [('AM/FM Function', 'AM(A)'), ('AM VFO/MEM', at(0, 'MEM')), ('AM Work Channel', s.pick('AMAir', 1))]      # line 1 of AM Air is always there, also if it was deleted
        report = lambda n: at(1 + s.digital.index(n), ch[n]); eni = '5Tone' if s.second else 'DTMF'; away = max(n for n in s.lists['Zone'].at if n != s.t['Zone'])
        return [option('Work Mode', ('Display mode', 'Frequency'), ('MEM Zone(A)', z), ('MEM Zone(B)', z)), option('Other', ('Priority Zone A', z), ('Priority Zone B', z)), option('Power-on', ('Default Startup Channel', 'On'), ('Startup Zone A', z), ('Startup Channel A', second), ('Startup Zone B', z), ('Startup Channel B', second)),
            option('Auto repeater', ('Roaming Zone', s.pick('RoamingZone')), ('Auto Repeater(UHF)', s.pick('AutoRepeaterOffsetFrequencys', 1)), ('Auto Repeater(VHF)', s.pick('AutoRepeaterOffsetFrequencys', 1))), option('AM/FM', *(FM + AM if s.second else AM + FM)), put('aprs', 1, *[(f'Report Channel {i}', report(s.D if i < 7 else s.other)) for i in range(1, 9)]),
            put('alarm', 1, ('Analog Emergency Alarm', 'Both'), ('Analog ENI Type Select', eni), ('Analog Emergency ID', s.pick(eni + 'Encode')), ('Analog Emergency ENI Send Select', 'Assigned Channel'), ('Analog Emergency Channel', at(s.analog.index(s.A), ch[s.A])), ('Digital Emergency ENI Send Select', 'Assigned Channel'), ('Digital Emergency Channel', at(s.digital.index(s.D), ch[s.D]))),
            put('gpsroam', 2, ('OnOff', 'On'), ('Zone', at(s.rank('Zone', away), L['Zone'].at[away])), ('Radius', '1411'))]
    def fill(s, extend=True):
        """GPS Roaming: the lines 1 and 3 get their zone by the import. In its window the choice of a zone counts only the zones that there are, and after that the box names another line if the list has gaps, as the second trial showed: line 2 is chosen so"""
        gps = lambda k: [1, s.t['Zone'] - 1, 10 * k, 0, 20 * k, 0, '01.00', '02.00', '03.00', '04.00', 700 * k + 11]; return [bring(**s.d, GPSRoaming=S.gps(gps(1), [0] * 6 + ['00.00'] * 4 + [0], gps(3))), *([option('Other', ('Encryption Type', 'Extend Encryption'))] if extend else []), *s.codes(extend)]
    def edits(s, how, kinds=None):
        """the target's line of each list becomes empty, or gets another record. down, up: it goes one line further; insert: so do all records behind it; gone: it isn't there any more; far: it is cut and pasted on a far line; over, swap: another record is there afterwards; all: the list is emptied, the target first"""
        out = []; kinds = kinds or [*ORDERED, 'tables', 'ContactTalkGroups', 'Channel']; step = {'up': -1}.get(how, 1)
        for kind in kinds:
            if kind == 'tables': out += s.tables(how); continue
            L = s.lists[kind]; L.steps = []; hand = L.node is not None; by_menu = kind in ('Channel', 'ContactTalkGroups')
            for t in ([s.D, s.A] if kind == 'Channel' and how != 'insert' else [s.t[kind]] if kind != 'Channel' else [min(s.D, s.A)]):
                front = min(L.at, default=0); idle = next((n for n in sorted(L.at) if n not in (t, t - 1, s.D, s.A) and (kind != 'ContactTalkGroups' or s.kind(n) == 'Group Call')), None)
                if how == 'insert' and by_menu: L.insert(L.at[idle], front + 1)
                elif how in ('down', 'up') and by_menu: L.down(t) if how == 'down' else L.up(t)
                elif how == 'swap' and by_menu: L.down(t - 1)
                elif how == 'gone': None if t == s.A and kind == 'Channel' else L.put(*((n, []) for n in ((s.D, s.A) if kind == 'Channel' else (t,))))
                elif how == 'all' and hand:
                    for n in [t] + sorted((n for n in L.at if n != t), key=lambda n: (kind == 'ContactTalkGroups' and s.kind(n) == 'Group Call', n)) if t in L.at else []: L.delete(L.at[n])
                elif how == 'all': L.put(*((n, []) for n in sorted(L.at)))
                elif how == 'far' and kind == 'RadioIDList': L.do(keys(L.node, t, 'ctrl', 'x')); L.at.pop(t)      # a cut line can't be pasted there
                elif how == 'far' and hand: L.move(L.at[t], max(L.at) + 5)
                elif how == 'far': L.put((t, [max(L.at) + (1 if kind in ('DTMFEncode', '2ToneEncode') else 5)]))
                elif how == 'over' and hand and kind != 'RadioIDList' or how == 'swap' and kind in ('Zone', 'ScanList', 'AMAir'): L.over(t - 1 if how == 'swap' else idle, t)      # a scan list with priority channels isn't imported, and an imported zone loses its B Channel
                elif how == 'over': L.put((idle, [t]))      # by import, and not as a copy: the import asks about two records with the same name
                elif how == 'swap': L.put((t - 1, [t]), (t, [t - 1]))
                elif kind == 'AMAir': L.move(L.at[t], t + step)      # the import doesn't keep its lines
                elif how == 'insert': L.put(*((n, [n + 1]) for n in sorted(L.at) if n >= t))
                else: L.put((t, [t + step]))
            out += L.steps
        return out
    def kind(s, line): return next(c[3] for c in s.d['ContactTalkGroups'] if int(c[0]) == line)
    def tables(s, how):
        """the same for the tab Decode of 2Tone and for the two lists of codes, whose windows are filled in again"""
        t = s.t['2tone-decode']; bare = dict(first='', second='', name=''); step = {'up': -1, 'far': 4}.get(how, 1); out = []; full = s.decode[t]
        if how == 'all': out.append(rows('2tone-decode', *[(n, bare) for n in s.decode]))
        elif how in ('over', 'swap'): out.append(rows('2tone-decode', (t, next(v for n, v in s.decode.items() if n != t))))
        else: out.append(rows('2tone-decode', *sorted([(t, bare)] + ([(t + step, full)] if how != 'gone' else []), key=lambda q: q[0])))
        off = {'first': 'Off'}; new = s.m.r.sample(range(2, 9), 2)
        for (kind, label, key, size), box, no in zip((('aes', 'Encryption Id', 'Encryption Key', 64), ('arc4', 'No.', 'Encryption ID', 10)), (s.aes, s.arc4), new):
            t = s.t[kind]; out += [put(kind, n, (label, off)) for n in ([t] + [n for n in box if n != t] if how == 'all' else [t])]
            if how not in ('all', 'gone'): out.append(put(kind, t if how in ('over', 'swap') else t + step, (label, str(no)), (key, s.key(size))))
        return out
    def looks(s, more=()):
        """every window of the list, and all of them once more in the opposite order, after the file was opened a second time"""
        L = s.lists; tabs = ['AM/FM', 'Work Mode', 'Other', 'Power-on', 'Auto repeater']; tabs = [tabs[1], tabs[0], *tabs[2:]] if s.second else tabs; line = lambda kind, n: next((k for k, t in L[kind].at.items() if t == s.first[kind][n]), n)
        out = [*[then('optional', tab=t) for t in tabs], then('aprs'), then('alarm'), *[then('gpsroam', n) for n in (1, 2, 3)], *[then('channel', next((k for k, t in L['Channel'].at.items() if t == n), s.was[n])) for n in s.boxes], *[then(w, line(kind, s.own[kind])) for w, kind in (('zone', 'Zone'), ('scan', 'ScanList'), ('group', 'ReceiveGroupCallList'), ('roamzone', 'RoamingZone'))], *more]
        return out + [ONCE_MORE] + out[::-1]
    def remember(s): s.first = {k: dict(v.at) for k, v in s.lists.items()}; s.was = {t: n for n, t in s.lists['Channel'].at.items()}
def moved_codes(m):
    """the DTMF codes of number 1 and of rule 3 of number 11 once more, moved in their window: the CPS exports these codes empty, so the list is empty after it was imported again. f1: the lowest, a middle and the highest one go one line down; f2: one line up, and another code comes onto the line of a fourth one"""
    r = m.r; f2 = m.x == 'f2'; at_ = m.apart(5, 15 + f2, first=2 + f2); code = {n: f'{r.randint(100, 999)}{"ABCD"[n % 4]}{n}' for n in at_}; ch = m.channels(m.apart(8, 40), (ANALOG,)); used = sorted(r.sample([int(c[0]) for c in ch], 5)); r.shuffle(used); go = [at_[0], at_[2], at_[4]]; step = -1 if f2 else 1
    sets = [put('channel', n, ('Optional Signal', 'DTMF'), ('DTMF ID', at(i, str(at_[i])))) for i, n in enumerate(used)]; eni = 4 if f2 else 0; edit = [(f'M{n}', '') for n in go] + [(f'M{n + step}', code[n]) for n in go] + ([(f'M{at_[1]}', code[at_[3]])] if f2 else []); looks = [*[then('channel', n) for n in used], then('alarm'), then('dtmf')]
    return [bring(Channel=ch), put('dtmf', 1, *[(f'M{n}', t) for n, t in code.items()]), *sets, put('alarm', 1, ('Analog Emergency Alarm', 'Both'), ('Analog ENI Type Select', 'DTMF'), ('Analog Emergency ID', at(eni, str(at_[eni])))), AGAIN, put('dtmf', 1, *edit), *looks, ONCE_MORE, *looks[::-1]]
def empty_lines(m):
    if m.x[0] == 'f': return moved_codes(m)
    x = m.x; rest = [k for k in (*ORDERED, 'tables', 'ContactTalkGroups')]
    if x[0] == 'a':                                           # nothing is chosen: the boxes have line 1 by themselves. In a3 the four settings that a box needs are made in the new codeplug, before the lists come
        b = Big(m, 'front', x == 'a2'); b.remember(); more = x == 'a3'; start = [option('Work Mode', ('Display mode', 'Frequency')), option('Power-on', ('Default Startup Channel', 'On')), option('AM/FM', ('AM/FM Function', 'FM')), option('Other', ('Encryption Type', 'Extend Encryption')), put('alarm', 1, ('Analog Emergency Alarm', 'Both'), ('Analog ENI Type Select', 'DTMF'))] if more else []
        return [*start, bring(**b.d), *b.codes(more), *b.channels(more), AGAIN, *b.edits('down', ['ScanList', 'ReceiveGroupCallList', 'RadioIDList', 'RoamingChannel', 'DTMFEncode', '2ToneEncode', '5ToneEncode', *(['tables'] if more else []), 'ContactTalkGroups', 'Channel']), *b.looks()]
    if x == 'd1':
        ch = m.channels(m.apart(6, 30), (DIGITAL,)) + [m.channel(40 + 3 * i, **{'Channel Type': ANALOG, 'Optional Signal': t, 'Busy Lock/TX Permit': 'Off'}) for i, t in enumerate(('DTMF', '2Tone', '5Tone'))]; out = [then('optional', tab=t) for t in ('AM/FM', 'Work Mode', 'Other', 'Power-on', 'Auto repeater')] + [then('aprs'), then('alarm'), *[then('gpsroam', n) for n in (1, 2, 3)], *[then('channel', int(c[0])) for c in ch[:2] + ch[6:]]]
        return [*[keys(n, 1, 'delete') for n in ('Zone', 'Roaming Zone', 'Roaming Channel', 'FM', 'AM Air', 'Radio ID List', CONTACT)], bring(Channel=ch), *out, ONCE_MORE, *out[::-1]]
    b = Big(m, {'b': 'between', 'c': 'behind', 'd': 'between', 'e': 'between'}[x[0]], x[1] == '2'); b.remember(); how, kinds = {'b1': ('insert', None), 'b2': ('down', None), 'c1': ('up', None), 'c2-1': ('gone', ['Channel']), 'c2-2': ('gone', rest), 'd2-1': ('all', ['Channel']), 'd2-2': ('all', rest), 'e1-1': ('gone', ['Channel']), 'e1-2': ('gone', rest), 'e2': ('far', None)}[x]
    return [*b.fill(), *b.channels(), *b.settings(), AGAIN, *b.edits(how, kinds), *b.looks()]
def taken_lines(m, x):
    """rule 3 of number 11: another record is on the chosen line. Also the hot keys, and a zone and a scan list whose channels are chosen"""
    b = Big(m, 'between', x == '3b', near=x == '3b'); b.remember(); L = b.lists; con = sorted(L['ContactTalkGroups'].at.values()); who = L['ContactTalkGroups'].at[b.t['ContactTalkGroups']]; text = lambda kind: (b.rank(kind), L[kind].at[b.t[kind]])
    table = rows('keys', (3, call(con, who, 'Group Call')), (8, call(con, who, 'Hot Text', text('PrefabricatedSMS'))), (14, call(con, who, 'State Information', text('HotKey_State'))), (20, call(con, who, 'Call Tip')))
    pair = [put('zone', b.own['Zone'], ('A Channel', at(2, L['Channel'].at[b.D])), ('B Channel', at(2, L['Channel'].at[b.D]))), put('scan', b.own['ScanList'], ('Priority Channel Select', BOTH), ('Priority Channel 1', at(4, L['Channel'].at[b.A])), ('Priority Channel 2', at(4, L['Channel'].at[b.A])))]
    n = b.t['HotKey_State']; other = next(k for k in L['HotKey_State'].at if k != n); state = lines('HotKey_State', (other, [other, n]))      # by import: OK in the window Hot Key after an edit would write what it shows then
    return [*b.fill(), *b.channels(), *b.settings(), table, *pair, AGAIN, state, *b.edits('over' if x == '3a' else 'swap', [*ORDERED, 'PrefabricatedSMS', 'tables', 'ContactTalkGroups', 'Channel']), *b.looks([then('hotkey', tab='keys')])]
def many_zones(m, x):
    """rule 4: forty zones and forty roaming zones, of which the list takes 64"""
    r = m.r; ch = m.channels(m.apart(14, 50)); ro = m.roam(m.apart(12, 44)); z = [m.zone(n, r.sample(ch, 3)) for n in m.apart(40, 122)]; rl = m.until(lambda: (m.lines(40, 62), r.randrange(8, 32)), lambda v: v[0][0] > 1 and not {v[0][v[1]] + 1, v[0][v[1]] - 1} & set(v[0])); q = [m.roamzone(n, r.sample(ro, 3)) for n in rl[0]]; i, j = r.randrange(8, 32), rl[1]; Z, Q = at(i, z[i][1]), at(j, q[j][1]); second = at(2, z[i][2].split('|')[1]); out = []
    for kind, d, k in (('Zone', z, i), ('RoamingZone', q, j)): n = int(d[k][0]); L = List(kind, named(d)); L.put(*((v, [v + 1]) for v in sorted(L.at) if v >= n)) if x == '4a' else L.put((n, [n + 1])); out += L.steps
    looks = [then('optional', tab=t) for t in ('Power-on', 'Other', 'Work Mode', 'Auto repeater')] + [then('gpsroam', 1), then('gpsroam', 2)]; looks = looks if x == '4a' else looks[1:4] + looks[:1] + looks[4:]
    return [bring(Channel=ch, RoamingChannel=ro, Zone=z, RoamingZone=q, GPSRoaming=S.gps([1, int(z[i][0]) - 1, 12, 0, 34, 0, '01.00', '02.00', '03.00', '04.00', 1234])), option('Work Mode', ('Display mode', 'Frequency'), ('MEM Zone(A)', Z), ('MEM Zone(B)', Z)), option('Other', ('Priority Zone A', Z), ('Priority Zone B', Z)), option('Power-on', ('Default Startup Channel', 'On'), ('Startup Zone A', Z), ('Startup Channel A', second), ('Startup Zone B', Z), ('Startup Channel B', second)), option('Auto repeater', ('Roaming Zone', Q)),
        put('gpsroam', 2, ('OnOff', 'On'), ('Zone', Z), ('Radius', '4321')), AGAIN, *out, *looks, ONCE_MORE, *looks[::-1]]
# ---- number 4 and rules 1 and 2 of number 11: hot keys whose contact isn't on its line any more
def lost_contacts(m):
    x = m.x; r = m.r; at_ = m.apart(14, 46, first=2); turn = ('Private Call', 'Group Call', 'All Call'); con = [m.contact(n, turn[i % 3]) for i, n in enumerate(at_)]; who = named(con, 2); pick = sorted(who.values()); kind = {c[2]: c[3] for c in con}; t = texts(m); L = List('ContactTalkGroups', who); first = {'c': 0, 'd': 5}.get(x, 4); nine = [who[n] for n in at_[first:first + 9]]; stay = [n for n in who.values() if n not in nine]
    if x == 'e': e = nine[0]                                  # its line stays: the other eight are behind the line that is inserted
    types = ['Group Call', 'Person Call', 'All Call'] * 3; own = {k: r.sample([n for n in nine if kind[n] == OF[k]], 3) for k in OF}
    if x == 'e': k = next(k for k in OF if OF[k] == kind[e]); own[k].remove(e); own[k].insert(0, e); types = [k] + [q for q in OF if q != k]; types *= 3
    chosen = [own[k][i // 3] for i, k in enumerate(types)]; near = {k: [n for n in (stay if x in 'cd' else stay[:4]) if kind[n] == OF[k]] for k in OF}; fixed = [near[k][i % len(near[k])] for i in range(2) for k in OF]; sms, state = r.sample(range(2, 7), 2), r.sample(range(2, 7), 2); word = lambda kind, i: (i, t[kind][i][1])
    table = [call(pick, n, k) for n, k in zip(chosen, types)] + [call(pick, r.choice(near[k]), k) for k in OF] + [call(pick, n, k) for n, k in zip(fixed, [*OF] * 2)]; away = r.sample(chosen, 4); table += [call(pick, away[0], 'Off'), call(pick, away[1], 'Hot Text', word('PrefabricatedSMS', sms[0])), call(pick, away[2], 'Call Tip'), call(pick, away[3], 'State Information', word('HotKey_State', state[0]))]
    table += [call(pick, fixed[0], 'Hot Text', word('PrefabricatedSMS', sms[1])), call(pick, fixed[1], 'State Information', word('HotKey_State', state[1]))]; idle = stay[0]; line = lambda n: L.line(n); old = {n: line(n) for n in nine}
    if x in 'aef': L.insert(idle, line(nine[1] if x == 'e' else nine[0]) - 1)
    elif x == 'd': [L.up(line(n)) for n in nine]
    else: [L.down(line(n)) for n in nine[::-1]]
    if x == 'f':
        for i in (0, 3, 6): other = next(n for n in stay if kind[n] != kind[chosen[i]] and kind[n] != 'All Call'); L.over(line(other), old[chosen[i]])
    free = lambda kind, n: next(k for k in range(n + 1, 33) if str(k) not in [q[0] for q in t[kind]]); a, b = (int(t[kind][i][0]) for kind, i in (('PrefabricatedSMS', sms[1]), ('HotKey_State', state[1]))); look = [then('hotkey', tab='keys'), then('hotkey', tab='state')]
    return [bring(ContactTalkGroups=con, **t), rows('keys', *[(i, c) for i, c in enumerate(table, 1)]), rows('keys', *[(i, dict(object={'contact': 0, 'is': 'Off'})) for i in (10, 11, 12)]), AGAIN, lines('PrefabricatedSMS', (a, [free('PrefabricatedSMS', a)])), lines('HotKey_State', (b, [free('HotKey_State', b)])), *L.steps, *look, ONCE_MORE, *look[::-1]]
def two_keys(m, x):
    """rule 1: only the keys 7 and 12 are used, and both contacts were made in the window"""
    r = m.r; at_ = m.apart(2, 30, first=6); q = [(n, m.name(), k, m.number()) for n, k in zip(at_, r.sample(['Group Call', 'Private Call'], 2))]; pick = sorted(['Contact 1'] + [v[1] for v in q]); L = List('ContactTalkGroups', {1: 'Contact 1', **{v[0]: v[1] for v in q}}); say = {v: k for k, v in OF.items()}
    if x == '1a': [L.down(n) for n in at_]
    else: L.put(*((n, [n + d]) for n, d in zip(at_, (2, 1))))
    return [*[put('contact', n, ('Call Type', k), ('Name', t), ('TG/DMR ID', no)) for n, t, k, no in q], rows('keys', *[(i, call(pick, t, say[k])) for i, (_, t, k, _) in zip((7, 12), q)]), AGAIN, *L.steps, then('hotkey', tab='keys')]
def first_key(m, x):
    """rule 2: what the export has behind Call Object"""
    r = m.r; at_ = m.apart(8, 38); kinds = ['Group Call', 'Private Call'] * 4; con = [m.contact(n, k) for n, k in zip(at_, kinds)]; who = named(con, 2); pick = sorted(who.values()); say = {v: k for k, v in OF.items()}; kind = {c[2]: c[3] for c in con}; L = List('ContactTalkGroups', who); names = r.sample(sorted(who.values()), 7); where = [1] + sorted(r.sample(range(2, 25), 6)); table = [(n, call(pick, t, say[kind[t]])) for n, t in zip(where, names)]; more = []
    if x == '2a': L.down(L.line(names[0]))
    elif x == '2b': [L.down(L.line(t)) for t in names[1:]]
    else: more = [rows('quick', (3, dict(type=[2, 4], id=at(1))))]; table[0] = (1, dict(mode=[0, 2], call=[1, 3], object=at(1, 'the quick call on line 3'))); [L.down(L.line(t)) for t in names[1:4]]
    lists = {'2ToneEncode': [[str(n), f'{600 + 7 * n}.0', f'{1200 + 11 * n}.0', m.name(3)] for n in (1, 2)]} if x == '2d' else {}
    return [bring(ContactTalkGroups=con, **lists), *more, rows('keys', *table), AGAIN, *L.steps, then('hotkey', tab='keys')]
# ---- numbers 5 and 6: zones and scan lists whose chosen channels are on empty lines
def chosen_members(m):
    x = m.x; r = m.r; edge = {'c': 0, 'd': 19}.get(x)
    def draw():
        """six times five of twenty channels, and which of them are chosen: one in the first three, two in the others"""
        z = [sorted(r.sample(range(20), 5)) for _ in range(6)]; [r.shuffle(z[k]) for k in (1, 4)]; a = [r.choice(q) for q in z]; b = a[:3] + [r.choice(q) for q in z[3:]]
        if edge is not None: a[0] = b[0] = a[3] = edge
        return z, a, b
    def fits(q): z, a, b = q; ends = {0, 1, 18, 19}; some = [n for n in a[:3] + a[3:] + b[3:] if n != edge]; return all(i in v and j in v for v, i, j in zip(z, a, b)) and len(set(some)) == len(some) and not ends & set(some) and all(i != j for i, j in zip(a[3:], b[3:])) and all(z[k][0] != min(z[k]) for k in (1, 4))
    z, a, b = m.until(draw, fits); at_ = m.apart(20, 66); ch = m.channels(at_, (DIGITAL, ANALOG)); who = named(ch); name = [c[1] for c in ch]; where, scan = m.lines(6, 26), m.lines(6, 26); L = List('Channel', who)
    sets = [put('zone', n, ('A Channel', at(q.index(i), name[i])), ('B Channel', at(q.index(j), name[j]))) for n, q, i, j in zip(where, z, a, b)] + [put('scan', n, ('Priority Channel Select', BOTH), ('Priority Channel 1', at(2 + q.index(i), name[i])), ('Priority Channel 2', at(2 + q.index(j), name[j]))) for n, q, i, j in zip(scan, z, a, b)]
    gone = sorted(set(a + b)); L.insert(name[1], at_[0] + 1); [L.down(L.line(name[i]) - 1) for i in gone]; turn = -1 if x in 'bd' else 1; Z, Y = [then('zone', n) for n in where][::turn], [then('scan', n) for n in scan][::turn]
    return [bring(Channel=ch, Zone=[m.zone(n, [ch[k] for k in q]) for n, q in zip(where, z)], ScanList=[m.scan(n, [ch[k] for k in q]) for n, q in zip(scan, z)]), *sets, AGAIN, *L.steps, *Z, *Y, ONCE_MORE, *Y, *Z]
# ---- number 7: settings of a channel that didn't come together yet, and rule 6
def boxes_together(m, x):
    r = m.r; combos = [(k, v, s) for k in K.CHOICES['channel']['Channel Type'] for v in ('Off', 'On') for s in K.CHOICES['channel']['Optional Signal']]; r.shuffle(combos); where = m.lines(32, 40); tone, squelch = ('Off', '88.5', 'D023N'), K.CHOICES['channel']['Squelch Mode']; ch = []; count = {}
    for n, (k, v, s) in zip(where, combos):
        i = count[k, v] = count.get((k, v), -1) + 1; j = (i + 4 * (v == 'On') + (2 if x == '6b' else 0)); f = m.mhz(); ch.append(G.channel(n, m.name(), f, f if n % 2 else m.mhz(), **{'Channel Type': k, 'Reverse': v, 'Optional Signal': s, 'CTCSS/DCS Decode': tone[j % 3], 'CTCSS/DCS Encode': tone[(j + 1 + i // 3) % 3], 'Squelch Mode': squelch[(j + K.CHOICES['channel']['Channel Type'].index(k)) % 5], 'Band Width': ('12.5K', '25K')[j % 2], 'Busy Lock/TX Permit': 'Off' if k == ANALOG else 'Always'}))
    codes = {'5ToneEncode': [[str(n), ''.join(r.sample('123456789', 5)), 'ZVEI1', '70', m.name(3)] for n in (1, 2)], '2ToneEncode': [[str(n), f'{500 + 31 * n}.0', f'{1000 + 17 * n}.0', m.name(3)] for n in (1, 2)]}
    return [bring(Channel=ch, **codes), *[then('channel', n) for n in (where if x == '6a' else where[::-1])]]
def startup_zones(m, x):
    """asked for later: Startup Zone A and B with no zone on line 1. 7a: five zones are imported and no window is confirmed at all; 7b: four zones, and Power-on is confirmed after the import, with Default Startup Channel On and no zone chosen"""
    r = m.r; ch = m.channels(m.apart(10, 40)); z = [m.zone(n, r.sample(ch, 3)) for n in m.apart(5 if x == '7a' else 4, 60)]; looks = [then('optional', tab=t) for t in ('Power-on', 'Work Mode', 'Other')]
    return [bring(Channel=ch, Zone=z), *([option('Power-on', ('Default Startup Channel', 'On'))] if x == '7b' else []), *looks, ONCE_MORE, *looks[::-1]]
RULES = {'1': two_keys, '2': first_key, '3': taken_lines, '4': many_zones, '6': boxes_together, '7': startup_zones}
def rules(m): return RULES[m.x[0]](m, m.x)
# ---- three gaps of the plan for a fourth set
def gaps(m):
    x = m.x; r = m.r
    if x in 'ab':
        n0 = r.randint(4, 6); block = list(range(n0, n0 + 14)); far = [block[-1] + 6, block[-1] + 12]; con = [m.contact(n, 'Private Call' if i % 4 == 2 else 'Group Call') for i, n in enumerate(block + far)]; who = named(con, 2); pick = sorted(who.values()); L = List('ContactTalkGroups', who); picks = [block[0], block[1], *r.sample(block[2:-2], 4), block[-2], block[-1], *far]; ch = m.channels(m.lines(12, 34)); used = r.sample([int(c[0]) for c in ch], 10)
        sets = [put('channel', n, ('Contact', {'contact': pick.index(who[k]), 'is': who[k]})) for n, k in zip(used, picks)]; group = [c for c in con if c[3] == 'Group Call']; lists = [m.group(n, r.sample(group, 4)) for n in m.lines(3, 20)]
        if x == 'a': L.insert(who[block[3]], block[0])
        else: L.up(block[0]); L.down(block[-1]); L.down(far[0] - 1); L.up(far[1] + 1)
        return [bring(Channel=ch, ContactTalkGroups=con, ReceiveGroupCallList=lists), *sets, AGAIN, *L.steps, *[then('channel', n) for n in used], *[then('group', int(q[0])) for q in lists]]
    at_ = [n for q in m.apart(10, 46, empty=3) for n in (q, q + 1)]; kinds = [k for i in range(10) for k in [(DIGITAL, ANALOG)[i % 2]] * 2]; ch = [m.channel(n, **{'Channel Type': k, 'Color Code': r.randrange(15)}) for n, k in zip(at_, kinds)]; who = named(ch); by = {int(c[0]): c for c in ch}; L = List('Channel', who); digital, analog = [n for n, k in zip(at_, kinds) if k == DIGITAL], [n for n, k in zip(at_, kinds) if k == ANALOG]
    d, a = digital[4], analog[5]; p = [at_[4], at_[7], at_[12], at_[15]]; members = [sorted({n, *([n + 1 - 2 * (i % 2)] if i < 2 else []), *r.sample([k for k in at_ if k not in (n, n + 1, n - 1)], 4)}) for i, n in enumerate(p)]; where = m.lines(4, 20)      # d and the first and third of p are the upper one of two, a and the others the lower one. In the first two scan lists the other one of the two is a member too
    sets = [put('scan', n, ('Priority Channel Select', BOTH), ('Priority Channel 1', at(2 + q.index(k), who[k])), ('Priority Channel 2', at(2 + q.index(q[0] if q[0] != k else q[1]), who[q[0] if q[0] != k else q[1]]))) for n, q, k in zip(where, members, p)]
    sets += [put('alarm', 1, ('Analog Emergency ENI Send Select', 'Assigned Channel'), ('Analog Emergency Channel', at(analog.index(a), who[a])), ('Digital Emergency ENI Send Select', 'Assigned Channel'), ('Digital Emergency Channel', at(digital.index(d), who[d]))), put('aprs', 1, ('Report Channel 1', at(1 + digital.index(d), who[d])), ('Report Channel 2', at(1 + digital.index(d) + 1, who[digital[5]])))]
    [L.down(n) if n + 1 in who and at_.index(n) % 2 == 0 else L.up(n) for n in [d, a, *[k for k in p if k not in (d, d + 1, a, a - 1)]]]; looks = [then('alarm'), *[then('scan', n) for n in where], then('aprs')]; return [bring(Channel=ch, ScanList=[m.scan(n, [by[k] for k in q]) for n, q in zip(where, members)]), *sets, AGAIN, *L.steps, *looks, ONCE_MORE, *looks[::-1]]
# ---- number 2: the chosen channel is there, but its type isn't offered any more
def other_type(m):
    x = m.x; at_ = m.apart(12, 41); kinds = [(DIGITAL, ANALOG)[(i + (x in 'bdf')) % 2] for i in range(12)]; ch = [m.channel(n, **{'Channel Type': k, 'Color Code': m.r.randrange(15), **({'Busy Lock/TX Permit': 'Off'} if k == ANALOG else {})}) for n, k in zip(at_, kinds)]; who = named(ch); D, A = ([n for n, k in zip(at_, kinds) if k == w] for w in (DIGITAL, ANALOG)); i, j = {'a': (0, 0), 'b': (0, 0), 'c': (2, 3), 'd': (3, 2), 'e': (5, 5), 'f': (5, 5)}.get(x, (1, 4))
    report = [i] * 5 + [j] * 3 if x not in 'gh' else [k % 6 for k in range(8)]; a = A[{'a': 0, 'b': 0, 'c': 2, 'd': 3, 'e': 5, 'f': 5}.get(x, 2)]; turn = lambda n, k: put('channel', n, ('Channel Type', k)); away = [*dict.fromkeys(D[k] for k in report)]
    sets = [put('aprs', 1, *[(f'Report Channel {n}', at(1 + k, who[D[k]])) for n, k in enumerate(report, 1)]), put('alarm', 1, ('Analog Emergency ENI Send Select', 'Assigned Channel'), ('Analog Emergency Channel', at(A.index(a), who[a])), ('Digital Emergency ENI Send Select', 'Assigned Channel'), ('Digital Emergency Channel', at(i, who[D[i]])))]
    edits = [turn(n, ANALOG) for n in D] if x == 'g' else [turn(n, DIGITAL) for n in A] if x == 'h' else [*[turn(n, ANALOG) for n in away], turn(a, DIGITAL)]; looks = [then('aprs'), then('alarm')][::1 if x in 'aceg' else -1]; return [bring(Channel=ch), *sets, AGAIN, *edits, *looks, ONCE_MORE, *looks[::-1]]
# ---- number 3: the windows of Channel VFO A and Channel VFO B
TICKS = ['PTT Prohibit', 'APRS RX', 'Talk Around(Simplex)', 'Work Alone', 'Auto Scan', 'DataACK Disable', 'Send Talker Alias', 'TDMA Adaptive', 'Call Confirmation', 'SMS Confirmation', 'Ranging', 'BT Hands Free']
CHANNEL_1 = ['1', 'Channel 1', '440.00000', '440.00000']                   # the only channel here. The scan lists have it as their member, since nothing is imported into Channel
def vfo(m):
    x = m.x; r = m.r; far = x in 'ghi'; place = (lambda n, most: [3, 6, 9]) if far else lambda n, most: m.apart(n, most); tg = [m.contact(n, k) for n, k in zip(place(8, 34), ['Group Call'] * 5 + ['Private Call'] * 2 + ['All Call'])]; pick = sorted(c[2] for c in tg); ids = [[str(n), m.number(), m.name(), ''] for n in place(5, 24)]; d = dict(ContactTalkGroups=tg, RadioIDList=ids)
    d['5ToneEncode'] = [[str(n), ''.join(r.sample('123456789', 5)), 'ZVEI1', '70', m.name(3)] for n in ([3, 6, 9] if far else range(1, 6))]; d['2ToneEncode'] = [[str(n), f'{r.randint(400, 900)}.0', f'{r.randint(901, 1900)}.0', m.name(3)] for n in ([3, 6, 9] if far else range(1, 6))]; dtmf = {n: f'{r.randint(100, 999)}B{n}' for n in ([3, 6, 9] if far else range(1, 6))}; decode = {n: dict(first=f'{r.randint(400, 900)}.0', second=f'{r.randint(901, 1900)}.0', response=[1, 3], name=m.name(3)) for n in (3, 6, 9)}
    if not far: d['ScanList'] = [m.scan(n, [CHANNEL_1]) for n in m.apart(4, 20)]; d['ReceiveGroupCallList'] = [m.group(n, r.sample(tg[:5], 3)) for n in m.apart(4, 20)]
    pickup = lambda label, values, i: (label, at(i, values[i])); aes = [put('aes', n, ('Encryption Id', str(k)), ('Encryption Key', ''.join(r.choice('0123456789ABCDEF') for _ in range(64)))) for n, k in ((2, 31), (5, 23), (8, 14))] if x in 'ab' else []
    def freq(uhf): return [(f'{w} Frequency', m.mhz(*((400, 480) if uhf else (136, 174)))) for w in ('Receive', 'Transmit')]
    contact = lambda i: ('Contact', {'contact': i, 'is': pick[i]}); lists = lambda i: [pickup('Scan List', ['None'] + [q[1] for q in d['ScanList']], 1 + i), pickup('Receive Group List', ['None'] + [q[1] for q in d['ReceiveGroupCallList']], 2 + i)]
    def digital(i, mode, color): return [('Channel Type', DIGITAL), *freq(not i), ('Correct Frequency[Hz]', str(150 + 310 * i)), ('Transmit Power', ('Low', 'Turbo', 'Mid', 'Low')[i + 2 * (x == 'b')]), ('Busy Lock/TX Permit', at((1, 2, 3, 1)[i + 2 * (x == 'b')])), contact(1 + 3 * i), pickup('Radio ID', [q[2] for q in ids], 1 + 2 * i), *lists(i), ('APRS Report Type', 'Digital'), ('Digital APRS PTT Mode', at(1)), ('Digital APRS Report Channel', at(2 + 4 * i)), ('Exclude Channel From Roaming', 'On'), ('DMR MODE', mode), ('Color Code', color), ('Slot', 'Slot2'), ('Extend Encryption Type', 'AES'), ('AES Digital Encryption', at(1 + i)), ('Random key', 'On'), ('Multiple key', 'On'), ('TX Interrupt', ('Low priority', 'High priority')[i]), ('SMS Forbid', 'On'), *[(t, x == 'a' or k % 2 == i) for k, t in enumerate(TICKS)]]
    def signals(which): return [v for s in [*[t for t in ('DTMF', '2Tone', '5Tone') if t != which], which] for v in [('Optional Signal', s), *{'DTMF': [('DTMF ID', at(3))], '2Tone': [('2Tone ID', at(2)), ('2TONE Decode', at(1))], '5Tone': [('5Tone ID', at(4)), ('R5toneBot', at(2)), ('R5ToneEot', at(1))]}[s]]]
    def analog(i, kind, signal, squelch): dcs = f'D{r.randrange(8)}{r.randrange(8)}{r.randrange(8)}{"NI"[i]}'; return [('Channel Type', kind), *freq(i), ('Transmit Power', ('Mid', 'Low')[i]), *([('Busy Lock/TX Permit', at(1 + i))] if kind == ANALOG else [contact(2 + 3 * i), ('Color Code', str(5 + 6 * i))]), ('Band Width', '25K'), ('CTCSS/DCS Decode', ('DCS', 'CTCSS')[i]), ('CTCSS/DCS Encode', ('CTCSS', 'DCS')[i]), (('Decode Tone', 'Encode Tone')[i], dcs), *signals(signal), ('Squelch Mode', at(squelch)), ('PTT ID', ('Start', 'End')[i] if x in 'ce' else ('Start&End', 'Start')[i]), ('Scrambler Set', 'customize'), ('Custom Scrambler', ('1.7k', '2.6k')[i]), ('Custom CTCSS', ('88.8', '177.7')[i]), *([('Reverse', True), ('Compander', True), ('APRS RX', True)] if kind == ANALOG else [])]
    if x == 'a': two = digital(0, 'Repeater', '3'), digital(1, 'DCDM/Double Slot', '15')
    elif x == 'b': two = digital(0, 'DCDM TS split', '3'), digital(1, 'DMO/simplex', '15')
    elif x in 'cd': two = analog(0, ANALOG, *(('5Tone', 3) if x == 'c' else ('DTMF', 1))), analog(1, ANALOG, *(('2Tone', 4) if x == 'c' else ('5Tone', 2)))
    elif x in 'ef': k = (MIXED_D, MIXED_A) if x == 'e' else (MIXED_A, MIXED_D); two = analog(0, k[0], '2Tone', 2 + (x == 'f')), analog(1, k[1], '5Tone', 1 + 3 * (x == 'f'))
    elif x in 'hi':                                           # a digital channel has the boxes Contact and Radio ID, an analog one those of one signal. With both in one channel the signals are greyed out
        def chosen(i, which): return [('Channel Type', ANALOG if which else DIGITAL), *freq(1), *([contact(i), pickup('Radio ID', [q[2] for q in ids], i)] if not which else [('Optional Signal', which), *{'DTMF': [('DTMF ID', at(i))], '2Tone': [('2Tone ID', at(i)), ('2TONE Decode', at(i))], '5Tone': [('5Tone ID', at(i)), ('R5toneBot', at(i)), ('R5ToneEot', at(i))]}[which]])]
        two = (chosen(1, None), chosen(0, '5Tone')) if x == 'h' else (chosen(1, 'DTMF'), chosen(1, '2Tone'))
    own = r.sample(range(5, 36), 2); looks = [then('channel', 4001), then('channel', 4002)]; looks = looks if x in 'acegi' else looks[::-1]; more = [then('channel', n) for n in own]; start = [bring(**d), *([option('Other', ('Encryption Type', 'Extend Encryption')), *aes] if aes else []), put('dtmf', 1, *[(f'M{n}', t) for n, t in dtmf.items()]), rows('2tone-decode', *decode.items())]
    if x == 'g': return [*start, *[put('channel', n, ('Channel Name', m.name()), *freq(1)) for n in own], *looks, *more, ONCE_MORE, *more, *looks[::-1]]
    fill = [put('channel', 4001 + i, *v) for i, v in enumerate(two)] + [put('channel', n, ('Channel Name', m.name()), *[(k, m.mhz(*((400, 480) if float(w) > 300 else (136, 174)))) if k in ('Receive Frequency', 'Transmit Frequency') else (k, w) for k, w in v]) for n, v in zip(own, two)]; edits = []
    if x in 'hi':
        down = [(3, [4]), (6, [7])]; con = List('ContactTalkGroups', named(tg, 2)); [con.down(n) for n in (9, 6, 3) if con.at[n] in pick[:2]]; bare = dict(first='', second='', name=''); edits = [AGAIN, *[lines(k, *down) for k in ('RadioIDList', *(['DTMFEncode'] if x == 'h' else []), '2ToneEncode', '5ToneEncode')], *([put('dtmf', 1, ('M3', ''), ('M6', ''), ('M4', dtmf[3]), ('M7', dtmf[6]))] if x == 'i' else []), rows('2tone-decode', (3, bare), (4, decode[3]), (6, bare), (7, decode[6])), *con.steps]
    return [*start, *fill, *edits, *looks, *more, ONCE_MORE, *more, *looks[::-1]]
# ---- number 7: 200 channels with every combination
def combinations(m):
    x = m.x; r = m.r; C = K.CHOICES['channel']; kinds = C['Channel Type']; combos = [(k, v, s, a, b) for k in kinds for v in range(4) for s in ('Off', 'On') for a in ('Off', 'On') for b in ('Off', 'On')]; count = {}; todo = combos + [(kinds[(i + j) % 4], v, s, *r.choice((('Off', 'Off'), ('Off', 'On'), ('On', 'Off'), ('On', 'On')))) for v in range(4) for j, s in enumerate(('Off', 'On')) for i in range(9)]; r.shuffle(todo); where = m.lines(200, 230); ch = {}; start = {(v, s): r.randrange(16) for v in range(4) for s in ('Off', 'On')}
    for i, (n, (k, v, s, a, b)) in enumerate(zip(where, todo)): c = count[v, s] = count.get((v, s), -1) + 1; f = m.mhz(); ch[n] = dict(name=m.name(), rx=f, tx=f if i % 2 else m.mhz(), **{'Channel Type': k, 'DMR MODE': v, 'Simplex': s, 'Reverse': a, 'Talk Around(Simplex)': b, 'Color Code': (start[v, s] + c) % 16})
    seen, look = set(), []; key = lambda c: (c['Channel Type'], c['DMR MODE'], c['Simplex'], c['Reverse']); first = r.sample(where, 200)
    for n in first:
        if key(ch[n]) not in seen: seen.add(key(ch[n])); look.append(n)
    plain = {ch[n]['Color Code'] for n in look if (ch[n]['DMR MODE'], ch[n]['Simplex']) == (0, 'Off')}
    for n in first:
        c = ch[n]
        if (c['DMR MODE'], c['Simplex']) == (0, 'Off') and c['Color Code'] in (0, 2, 4, 5, 7, 8, 10, 12, 15) and c['Color Code'] not in plain: plain.add(c['Color Code']); look.append(n)
    sets = []
    if x == 'c':
        near = r.sample([n for n in where if n < 42], 16); MODES = C['DMR MODE']; sets = [put('channel', n, ('Channel Type', kinds[i // 4]), ('DMR MODE', MODES[(i + i // 4) % 4]), ('Reverse', bool((i + i // 4) % 2))) for i, n in enumerate(near)]; look = near + [n for n in look if n not in near and ch[n]['DMR MODE'] == 0 and ch[n]['Simplex'] == 'Off']
    return [bring(Channel=[G.channel(n, c['name'], c['rx'], c['tx'], **{k: v for k, v in c.items() if k not in ('name', 'rx', 'tx')}, **({'Busy Lock/TX Permit': 'Off'} if c['Channel Type'] == ANALOG else {})) for n, c in ch.items()]), *sets, *[then('channel', n) for n in (look if x == 'c' else sorted(look, reverse=x == 'b'))]]
# ---- numbers 8 and 9: contacts. A contact that was cut can't be pasted in the Digital Contact List: a and b show that, in c and d the import brings it to line 20
def call_alerts(m):
    x = m.x; r = m.r; kinds = ('Private Call', 'Group Call', 'All Call')
    if x == 'c':                                              # one All Call to a list is what the windows take
        pairs = [('Group Call', a) for a in ('None', 'Ring', 'Online Alert')] * 2 + [('All Call', 'Online Alert')]; r.shuffle(pairs); two = [m.lines(7, 24), m.lines(7, 24)]; first = m.contact(30); out = [bring(ContactTalkGroups=[*[m.contact(n, 'Private Call') for n in two[0]], first], DigitalContactList=[m.person(n) for n in two[1]])]
        for w, at_ in zip(('contact', 'digital'), two): out += [put(w, n, ('Call Alert', {'text': a} if w == 'contact' else a)) for n, (_, a) in zip(at_, pairs) if a != 'None'] + [put(w, n, ('Call Type', k)) for n, (k, _) in zip(at_, pairs)]
        return out + [then(w, n) for w, at_ in zip(('contact', 'digital'), two) for n in at_]
    a = [(k, t) for k in kinds for t in ('None', 'Ring', 'Online Alert')] * 3; b = [(k, t) for k in kinds for t in ('None', 'Ring', 'Online Alert', 'Online Reminder')] * 3; r.shuffle(a); r.shuffle(b); con = [m.contact(n, k, t) for n, (k, t) in zip(m.lines(27, 36), a)]; people = [m.person(n, k, t) for n, (k, t) in zip(m.lines(36, 41), b)]; looks = [[then('contact', int(c[0])) for c in con], [then('digital', int(c[0])) for c in people]]; looks = looks if x == 'a' else looks[::-1]
    return [bring(ContactTalkGroups=con, DigitalContactList=people), *looks[0], *looks[1]]
def all_calls(m):
    x = m.x; node = 'Digital Contact List 1'; people = [m.person(n, 'All Call' if n % 3 == 2 else 'Private Call') for n in range(1, 13) if x != 'd' or n != 6]; gone = {'a': 1, 'b': 7, 'c': 12}.get(x); far = {'a': 8, 'b': 5, 'c': 11, 'd': 2}[x]; there = [int(p[0]) for p in people if int(p[0]) not in (gone, far)] + [20]; calls = [n for n in (2, 5, 8, 11) if n != far] + [20]; look = calls + sorted({k for n in calls + [far] for k in (n - 1, n + 1) if k in there} - set(calls))
    return [bring(DigitalContactList=people), AGAIN, *([keys(node, gone, 'delete')] if gone else []), *([keys(node, far, 'ctrl', 'x'), keys(node, 20, 'ctrl', 'v')] if x in 'ab' else [lines('DigitalContactList', (far, [20]))]), *[then('digital', n) for n in look]]
# ---- number 10: single lines and boxes
def single(m):
    x = m.x; r = m.r; f = lambda: f'{r.randrange(4728, 5478) / 40:.5f}'
    if x == '1a': return [*[put('am', n, ('Frequency[MHz]', f()), ('Name', m.name())) for n in (1, 4, 9)], AGAIN, keys('AM Air', 1, 'delete'), *[then('am', n) for n in (1, 4, 9)]]
    if x == '1b': return [bring(AMAir=[[str(n), f()[:-1], '1', m.name()] for n in range(1, 7)]), AGAIN, keys('AM Air', 1, 'delete'), keys('AM Air', 3, 'delete'), *[then('am', n) for n in range(1, 7)]]
    if x[0] == '2':
        options = K.CHOICES['5tone']['Information Function Option'][1:]; r.shuffle(options); numbers = r.sample(range(1, 16), 8); digits = lambda: ''.join(r.sample('123456789', 5)); one = lambda no, *v: put('5tone', 1, ('Information ID NO.', str(no)), *v)      # number 16 stays on Remotely Wake Up, without which the CPS doesn't take two of the others
        out = [one(16, ('Information ID', digits()), ('Information Function Option', 'Remotely Wake Up'))] + [one(n, ('Information ID', digits()), ('Information Function Option', o), ('Information Function Name', m.name(3))) for n, o in zip(numbers, options)] + [one(n, ('Information Function Option', 'Squelch Off')) for n in numbers[:6]] + [one(n, ('Information ID', digits()), ('Information Function Option', 'Squelch Off')) for n in numbers[6:]]
        return out + [then('5tone', no=n) for n in numbers]
    if x[0] == '3':
        con = [m.contact(n, k) for n, k in zip(m.lines(8, 24), ['Group Call'] * 4 + ['Private Call'] * 4)]; pick = sorted(c[2] for c in con); kind = {c[2]: {v: k for k, v in OF.items()}[c[3]] for c in con}; t = texts(m); word = lambda k, i: (i, t[{'Hot Text': 'PrefabricatedSMS', 'State Information': 'HotKey_State'}[k]][i][1]); H, T = 'Hot Text', 'State Information'; where = m.lines(6, 24); own = r.sample(pick, 6); idx = r.sample(range(1, 7), 6)
        turn = {'3a': [(H, 'Off'), (H, 'call'), (H, 'Call Tip'), (T, 'Off'), (T, 'call'), (T, 'Call Tip')], '3b': [(H, T), (T, H), (H, 'call'), (T, 'call'), (T, 'Off'), (H, 'Call Tip')]}[x]
        return [bring(ContactTalkGroups=con, **t), rows('keys', *[(n, call(pick, c, a, word(a, i))) for n, c, (a, _), i in zip(where, own, turn, idx)]), rows('keys', *[(n, dict(digi=at(B.KIND[kind[c] if b == 'call' else b], kind[c] if b == 'call' else b))) for n, c, (_, b) in zip(where, own, turn)]), then('hotkey', tab='keys')]
    radius = [*range(1, 11), *[10 + 97 * i for i in range(1, 23)]] if x == '4a' else [30000 - 97 * i for i in range(32)]; two = lambda: f'{r.randrange(60):02}.{r.randrange(100):02}'
    return [bring(GPSRoaming=S.gps(*[[1, 0, r.randrange(90), r.randrange(2), r.randrange(180), r.randrange(2), two(), two(), two(), two(), k] for k in radius])), option('GPS/Ranging', ('Distance Unit', 'Inch System')), *[then('gpsroam', n) for n in range(1, 33)]]
# ---- asked for after the others: VFO A and B with Reverse, and sixteen DTMF codes
def vfo_reverse(m):
    """Reverse in both VFO windows, in the two channel types that take it by hand: A-Analog in VFO A and A+D TX A in VFO B in a, the other way round in b. The other boxes have values that asked5-3-* don't have there: APRS Report Type Analog with its two boxes, a fixed Scrambler Set, Auto Scan, Band Width 25K for the mixed type, and an ARC4 code if the mixed type takes one. Talk Around(Simplex) isn't touched"""
    x = m.x; r = m.r; b = x == 'b'; tg = [m.contact(n, 'Group Call') for n in m.apart(4, 30)]; pick = sorted(c[2] for c in tg); scan = [m.scan(n, [CHANNEL_1]) for n in m.apart(4, 20)]; group = [m.group(n, r.sample(tg, 2)) for n in m.apart(3, 20)]; five = [[str(n), ''.join(r.sample('123456789', 5)), 'ZVEI1', '70', m.name(3)] for n in range(1, 6)]; two = [[str(n), f'{r.randint(400, 900)}.0', f'{r.randint(901, 1900)}.0', m.name(3)] for n in range(1, 6)]
    dcs = lambda way: f'D{r.randrange(8)}{r.randrange(8)}{r.randrange(8)}{way}'; code = {n: f'{r.randint(100, 999)}C{n}' for n in range(1, 6)}; keys_ = [put('arc4', n, ('No.', str(k)), ('Encryption ID', ''.join(r.choice('0123456789ABCDEF') for _ in range(10)))) for n, k in ((2, 12 + b), (5, 21 + b))]
    def values(i, kind):
        j = (i + 2 * b) % 4; f = [(f'{w} Frequency', m.mhz(*((400, 480) if (i + b) % 2 else (136, 174)))) for w in ('Receive', 'Transmit')]; mixed = kind == MIXED_A
        out = [('Channel Type', kind), *f, ('Correct Frequency[Hz]', str(210 + 170 * j)), ('Transmit Power', ('High', 'Turbo', 'Turbo', 'Mid')[j]), ('Scan List', at(3 - i, scan[2 - i][1])), ('APRS Report Type', 'Analog'), ('Analog APRS PTT Mode', at(1 + (i + b) % 2)), ('Analog APRS Report Freq', at((2, 5, 6, 3)[j])), ('Exclude Channel From Roaming', 'On'), ('Band Width', '25K'), ('CTCSS/DCS Decode', ('CTCSS', 'DCS')[(i + b) % 2]), ('CTCSS/DCS Encode', ('DCS', 'CTCSS')[(i + b) % 2])]
        out += [(('Encode Tone', 'Decode Tone')[(i + b) % 2], dcs('NI'[b])), ('Scrambler Set', ('3.3k', '3k', '2.5k', '4.095k')[j]), ('Custom CTCSS', ('101.3', '144.4', '202.9', '255.1')[j])]
        out += [('Contact', {'contact': 3 - i, 'is': pick[3 - i]}), ('Receive Group List', at(1 + 2 * (not i), group[2 * (not i)][1])), ('Color Code', str((0, 7, 12, 9)[j])), ('Slot', 'Slot2'), ('Extend Encryption Type', 'ARC4'), ('ARC4 Encryption Code', at(1 + i)), ('Random key', 'On'), ('SMS Forbid', 'On')] if mixed else [('Busy Lock/TX Permit', at(2 - i)), ('Optional Signal', ('5Tone', 'DTMF')[b]), (('5Tone ID', 'DTMF ID')[b], at(1 + b)), ('Squelch Mode', at(4 - b)), ('PTT ID', ('End', 'Start&End')[b])]
        return out + [('PTT Prohibit', i == 0), ('APRS RX', i == 1), ('Auto Scan', True), ('Compander', b == (i == 0)), ('Reverse', True)]
    kinds = (ANALOG, MIXED_A)[::-1 if b else 1]; looks = [then('channel', 4001), then('channel', 4002)][::-1 if b else 1]
    return [bring(ContactTalkGroups=tg, ScanList=scan, ReceiveGroupCallList=group, **{'5ToneEncode': five, '2ToneEncode': two}), option('Other', ('Encryption Type', 'Extend Encryption')), *keys_, put('dtmf', 1, *[(f'M{n}', t) for n, t in code.items()]), *[put('channel', 4001 + i, *values(i, k)) for i, k in enumerate(kinds)], *looks, ONCE_MORE, *looks[::-1]]
def sixteen_codes(m):
    """another number in each of M1 to M16: a imports them as the list DTMF Encode, b types them in the window DTMF"""
    r = m.r; code = [''.join(r.choice('0123456789') for _ in range(r.randint(3, 9))) + 'ABCD'[n % 4] + str(n) for n in range(1, 17)]
    return [bring(DTMFEncode=[[str(n), t] for n, t in enumerate(code, 1)]) if m.x == 'a' else put('dtmf', 1, *[(f'M{n}', t) for n, t in enumerate(code, 1)]), then('dtmf'), ONCE_MORE, then('dtmf')]
def own_channels(m):
    """channels that are entered in the window, with a name, a type, frequencies and the Optional Signal and nothing else, in a codeplug whose radio IDs and codes of 2Tone, 5Tone and DTMF aren't on line 1. What do Radio ID and the boxes of the codes show, and what is exported? a: the lists are there before the channels, b: they come after them. asked5-3-g is the only sample that had this"""
    x = m.x; r = m.r; tg = [m.contact(n, 'Group Call') for n in m.apart(3, 30)]; ids = [[str(n), m.number(), m.name(), ''] for n in m.apart(3, 20)]; two = [[str(n), f'{r.randint(400, 900)}.0', f'{r.randint(901, 1900)}.0', m.name(3)] for n in m.apart(3, 14, first=4)]; five = [[str(n), ''.join(r.sample('123456789', 5)), 'ZVEI1', '70', m.name(3)] for n in m.apart(3, 24, first=5)]
    code = put('dtmf', 1, *[(f'M{n}', f'{r.randint(100, 999)}D{n}') for n in m.apart(3, 15, first=2)]); decode = rows('2tone-decode', *[(n, dict(first=f'{r.randint(400, 900)}.0', second=f'{r.randint(901, 1900)}.0', response=[1, 3], name=m.name(3))) for n in m.apart(3, 15, first=2)]); lists = [bring(ContactTalkGroups=tg, RadioIDList=ids, **{'2ToneEncode': two, '5ToneEncode': five}), code, decode]
    kinds = [(ANALOG, 'Off'), (ANALOG, 'DTMF'), (ANALOG, '2Tone'), (ANALOG, '5Tone'), (DIGITAL, None), (MIXED_A, None), (MIXED_D, None)]; r.shuffle(kinds); where = m.apart(len(kinds), 38)
    ch = [put('channel', n, ('Channel Name', m.name()), ('Channel Type', k), ('Receive Frequency', m.mhz()), ('Transmit Frequency', m.mhz()), *([('Optional Signal', s)] if s else [])) for n, (k, s) in zip(where, kinds)]; looks = [then('channel', n) for n in where]
    return [*(lists + ch if x == 'a' else ch + lists), *looks, ONCE_MORE, *looks[::-1]]
def distance_unit(m):
    """GPS Roaming with Distance Unit at Inch System: does the box Radius show metres or feet, and does that depend on the windows that were opened before it since the start, or on the number? Six numbers each: three of those that asked4-a14-* has, which it shows in feet, and three of those that asked5-10-4* has, which it shows in metres. a: GPS Roaming, the tab GPS/Ranging, GPS Roaming; after a new start the tab first. b: GPS Roaming, another tab, GPS Roaming, the tab GPS/Ranging, GPS Roaming; after a new start the other tab first"""
    r = m.r; two = lambda: f'{r.randrange(60):02}.00'; radius = {'a': [12500, 107, 14170, 1950, 29264, 27769], 'b': [883, 13262, 29903, 15313, 2047, 29645]}[m.x]
    gps = [then('gpsroam', n) for n in range(1, 7)]; unit = then('optional', tab='GPS/Ranging'); other = then('optional', tab='Work Mode')
    return [bring(GPSRoaming=S.gps(*[[1, 0, r.randrange(90), r.randrange(2), r.randrange(180), r.randrange(2), two(), two(), two(), two(), k] for k in radius])), option('GPS/Ranging', ('Distance Unit', 'Inch System')), *([*gps, unit, *gps, ONCE_MORE, unit, *gps] if m.x == 'a' else [*gps, other, *gps, unit, *gps, ONCE_MORE, other, *gps])]
def ends(m):
    """the questions of the format's author that a set comes to and that no list of unknown conditions can take, all in two samples: what does a box show whose record disappeared, if what is left is all on one side of it?
    Five zones and five scan lists; the first, the third and the last of each have a single channel, and these three channels are deleted. MEM Zone(A) has the last zone, MEM Zone(B) the third one in a and the last one in b, Startup Zone A and B the first one with its channel. In b the first zone is deleted itself. Two channels name each of the three scan lists, and one of the two VFO windows too.
    Four texts of each kind, each on a hot key: in a the first and the last message are deleted and all states emptied, in b it is the other way round.
    A digital and an analog channel stand side by side, and both are emergency channels. Move Down changes their places, so each box has a channel of the other type on its line. All other digital channels stand behind the two in a and in front of them in b.
    The VFO windows have Band Width 25K and an Optional Signal with type A+D TX A, and Color Code 15, High priority and a DMR MODE for two frequencies with a digital type"""
    x = m.x; r = m.r; b = x == 'b'; at_ = m.apart(18, 74, first=3, empty=2); n0 = at_[8 if b else 9]; other = [n for n in at_ if n != n0]; digital = [n for n in other if (n < n0) == b and n not in at_[:1]]; kinds = {n: DIGITAL if n in digital and i % 3 else ANALOG for i, n in enumerate(other)}; kinds.update({n0: ANALOG if b else DIGITAL, n0 + 1: DIGITAL if b else ANALOG})
    plain = [n for n, k in kinds.items() if k == ANALOG and n not in (n0, n0 + 1)]; gone = sorted(r.sample(plain, 3)); rest = [n for n in other if n not in gone]; ch = {n: m.channel(n, **{'Channel Type': k, 'Color Code': r.randrange(15)}) for n, k in sorted(kinds.items())}; who = {n: c[1] for n, c in ch.items()}
    zl, sl = m.apart(5, 40), m.apart(5, 40); one = {0: gone[0], 2: gone[1], 4: gone[2]}; members = lambda i: [ch[one[i]]] if i in one else [ch[n] for n in r.sample(rest, 4)]; zone = [m.zone(n, members(i)) for i, n in enumerate(zl)]; scan = [m.scan(n, members(i)) for i, n in enumerate(sl)]
    names_it = dict(zip(r.sample(rest, 6), (0, 0, 2, 2, 4, 4)))
    for n, i in names_it.items(): ch[n][G.HEAD['Channel'].index('Scan List')] = scan[i][1]
    tg = [m.contact(n, 'Group Call') for n in m.apart(4, 30)]; pick = sorted(c[2] for c in tg); text = texts(m, 4); key = [(k, i) for k in ('Hot Text', 'State Information') for i in range(4)]; lines_ = m.lines(8, 24); word = lambda k, i: (i, text['PrefabricatedSMS' if k == 'Hot Text' else 'HotKey_State'][i][1])
    z = lambda i: at(i, zone[i][1]); start = at(1, who[one[0]]); D, A = (sorted(n for n, k in kinds.items() if k == w) for w in (DIGITAL, ANALOG)); d, a = (n0 + 1, n0) if b else (n0, n0 + 1); freq = lambda uhf: [(f'{w} Frequency', m.mhz(*((400, 480) if uhf else (136, 174)))) for w in ('Receive', 'Transmit')]
    mixed = lambda uhf, signal: [('Channel Type', MIXED_A), *freq(uhf), ('Scan List', at(1 + (4 if b else 2), scan[4 if b else 2][1])), ('Band Width', '25K'), *signal]; digi = lambda uhf, kind, mode: [('Channel Type', kind), *freq(uhf), ('DMR MODE', mode), ('Color Code', '15'), ('TX Interrupt', 'High priority')]
    two = [digi(1, DIGITAL, 'DCDM TS split'), mixed(0, [('Optional Signal', '2Tone'), ('2Tone ID', at(1))])] if b else [mixed(1, [('Optional Signal', 'DTMF'), ('DTMF ID', at(1))]), digi(0, MIXED_D, 'DCDM/Double Slot')]
    chosen = [option('Work Mode', ('Display mode', 'Frequency'), ('MEM Zone(A)', z(4)), ('MEM Zone(B)', z(4 if b else 2))), option('Power-on', ('Default Startup Channel', 'On'), ('Startup Zone A', z(0)), ('Startup Channel A', start), ('Startup Zone B', z(0)), ('Startup Channel B', start)),
        put('alarm', 1, ('Analog Emergency ENI Send Select', 'Assigned Channel'), ('Analog Emergency Channel', at(A.index(a), who[a])), ('Digital Emergency ENI Send Select', 'Assigned Channel'), ('Digital Emergency Channel', at(D.index(d), who[d]))), rows('keys', *[(n, call(pick, r.choice(pick), k, word(k, i))) for n, (k, i) in zip(lines_, key)])]
    L = List('Channel', who); L.down(n0); turn = [0, 1, 2] if not b else [0, 2, 1]; [L.delete(who[gone[i]]) for i in turn]; sms, state = ([int(c[0]) for c in text[k]] for k in ('PrefabricatedSMS', 'HotKey_State')); less, every = (state, sms) if b else (sms, state); away = {'sms': [], 'state': []}; away['state' if b else 'sms'] = [less[0], less[-1]]; away['sms' if b else 'state'] = every
    edits = [*([keys('Zone', zl[0], 'delete')] if b else []), *L.steps, *[keys('Prefabricated SMS', n, 'delete') for n in away['sms']], rows('state', *[(n, dict(text='')) for n in away['state']])]
    looks = [then('optional', tab='Work Mode'), then('optional', tab='Power-on'), then('alarm'), then('hotkey', tab='keys'), then('channel', 4001), then('channel', 4002), *[then('channel', n) for n in sorted(names_it)]]; codes = [[str(n), f'{r.randint(400, 900)}.0', f'{r.randint(901, 1900)}.0', m.name(3)] for n in range(1, 4)]
    return [bring(Channel=list(ch.values()), Zone=zone, ScanList=scan, ContactTalkGroups=tg, **text, **{'2ToneEncode': codes}), put('dtmf', 1, *[(f'M{n}', f'{r.randint(100, 999)}E{n}') for n in range(1, 4)]), *chosen, *[put('channel', 4001 + i, *v) for i, v in enumerate(two)], AGAIN, *edits, *looks, ONCE_MORE, *looks[::-1]]
def first_lines(m):
    """the step `long` with both of its further keys: a long Digital Contact List in which three of the first 40 lines get another Call Type and Call Alert (`first`: [line, Call Type, Call Alert]) and the line in front of one of them is left out (`out`). That one is the only All Call of the list. Then eight friends from its whole length. The windows of the three lines and of the one behind the All Call are looked at"""
    r = m.r; L = importlib.import_module('anytone-rdt-d578uv-long'); c = r.randrange(12, 30); a = r.randrange(3, c - 4); b = r.randrange(c + 4, 40); seed = m.id; own = [a, b, c - 1, c, c + 1]
    return [['long', dict(L.spec(seed, 22873, 'none', 'mixed', L.ALL_EMPTY), first=[[c, 'All Call', 'Ring'], [a, 'Group Call', 'Ring'], [b, 'Group Call', 'Online Alert']], out=[c - 1])], ['long-friend', dict(seed=seed, many=8, but=own)], *[then('digital', n) for n in (c, a, b, c + 1)]]
def reports(m):
    """what does Report Channel show if no digital channel stands behind the line that it names (a to d: three are left, all in front), or if none is left at all (e to h)? The eight boxes name eight digital channels, and each loses its channel. With an odd number the type is changed in a, c, e and g and the line is emptied in the others, with an even number it is the other way round. The new type is A-Analog in a, b, e, f and A+D TX A in the others. The VFO windows are A-Analog from the beginning, so that neither of them is a digital channel"""
    r = m.r; i = 'abcdefgh'.index(m.x); at_ = m.apart(22, 74); front, back = at_[:6], at_[6:]; left = [] if i > 3 else sorted(r.sample(front, 3)); eight = r.sample(at_ if i > 3 else back, 8); more = r.sample([n for n in at_ if n not in eight], 2) if i > 3 else []; D = sorted([*left, *eight, *more]); kind = MIXED_A if i % 4 > 1 else ANALOG
    ch = [m.channel(n, **{'Channel Type': DIGITAL if n in D else ANALOG, 'Color Code': r.randrange(15), **({} if n in D else {'Busy Lock/TX Permit': 'Off'})}) for n in at_]; who = named(ch); L = List('Channel', who); edits = []
    for k in r.sample(range(10 if more else 8), 10 if more else 8):
        n = [*eight, *more][k]
        if k % 2 == i % 2: edits.append(put('channel', n, ('Channel Type', kind)))
        else: L.steps = []; L.delete(who[n]); edits += L.steps
    return [bring(Channel=ch), *[put('channel', n, ('Channel Type', ANALOG)) for n in (4001, 4002)], put('aprs', 1, *[(f'Report Channel {k}', at(1 + D.index(n), who[n])) for k, n in enumerate(eight, 1)]), AGAIN, *edits, then('aprs'), then('channel', 4001), then('channel', 4002), ONCE_MORE, then('aprs')]
def vfo_keys(m):
    """the three boxes of encryption in the windows of Channel VFO A and B, each with two values in each window: AES in a and b, ARC4 in c and d, and the number of Encryption Type Common in e and f"""
    r = m.r; i = 'abcdef'.index(m.x); kind, second = ('aes', 'arc4', 'code')[i // 2], i % 2; digits = lambda n: ''.join(r.choice('0123456789ABCDEF') for _ in range(n)); where = m.apart(3, 14, first=2)
    if kind == 'code': no = r.sample(range(2, 33), 2); made = []; label = 'Digital Encryption'; two = [at(n) for n in no]; extend = []
    else:
        name, key, size = {'aes': ('Encryption Id', 'Encryption Key', 64), 'arc4': ('No.', 'Encryption ID', 10)}[kind]; numbers = sorted(r.sample(range(17 + 20 * second, 34 + 20 * second), 3), reverse=True)      # the highest number first: one that is in use is in the way of a higher one
        made = [put(kind, n, (name, str(k)), (key, digits(size))) for n, k in zip(where, numbers)]; label = {'aes': 'AES Digital Encryption', 'arc4': 'ARC4 Encryption Code'}[kind]; two = [at(k) for k in ((1, 3) if not second else (3, 2))]; extend = [('Extend Encryption Type', kind.upper())]
    freq = lambda uhf: [(f'{w} Frequency', m.mhz(*((400, 480) if uhf else (136, 174)))) for w in ('Receive', 'Transmit')]; looks = [then('channel', 4001), then('channel', 4002), then('optional', tab='Other'), *[then(kind, n) for n in where if kind != 'code']]
    return [option('Other', ('Encryption Type', 'Extend Encryption' if extend else 'Common')), *made, *[put('channel', 4001 + k, ('Channel Type', DIGITAL), *freq(k != second), *extend, (label, two[k])) for k in range(2)], *looks, ONCE_MORE, *looks[::-1]]
GROUPS = {'1': (empty_lines, 'a1 a2 a3 b1 b2 c1 c2-1 c2-2 d1 d2-1 d2-2 e1-1 e1-2 e2'), '4': (lost_contacts, 'a b c d e f'), '5': (chosen_members, 'a b c d'), '11': (rules, '1a 1b 2a 2b 2d 3a 3b 4a 4b 6a 6b'), 'gap': (gaps, 'a b c'),
    '2': (other_type, 'a b c d e f g h'), '3': (vfo, 'a b c d e f g h i'), '7': (combinations, 'a b c'), '8': (call_alerts, 'a b c'), '9': (all_calls, 'a b c d'), '10': (single, '1a 1b 2a 2b 3a 3b 4a 4b'), 'vfo': (vfo_reverse, ''), 'dtmf': (sixteen_codes, ''), 'own': (own_channels, ''), 'unit': (distance_unit, ''), '12': (ends, ''), 'long': (first_lines, ''), 'rc': (reports, ''), 'key': (vfo_keys, '')}
ORDER = [f'{g}-{x}' for g, (_, xs) in GROUPS.items() for x in xs.split()] + ['1-f1', '1-f2', '11-7a', '11-7b', 'vfo-a', 'vfo-b', 'dtmf-a', 'dtmf-b', 'own-a', 'own-b', 'unit-a', 'unit-b', '12-a', '12-b', 'long-a', *(f'rc-{x}' for x in 'abcdefgh'), *(f'key-{x}' for x in 'abcdef')]      # new samples go behind the others, so that these keep their words. From the 101st on a sample can't have words of its own
def samples(only=None):
    """all of them, or those of some groups or with some names"""
    return [S.sample('asked5', k, 'new', *GROUPS[k.split('-')[0]][0](Made(f'asked5-{k}'))) for k in ORDER if only is None or k.split('-')[0] in only or k in only or f'asked5-{k}' in only]
