# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""How the samples of the fourth set, of its rehearsals and of nothing else are drawn, by plan 4: a random valid value in every field, lists that are edited after the file was opened again, and long lists.
Here is only how. The seeds and the lengths of the long lists are in a file of their own, anytone-rdt-d578uv-rehearsal4-<n>.py or anytone-rdt-d578uv-held-back-4.py, which has LONG, OTHERS, AGAIN and seed(kind, n).
fourth.py situations <rehearsal4-n|held-back-4>: plays the steps through and counts the situations and what else the plan wants of a set. fourth.py apart <the same>: whether a text or a number of an earlier sample comes up again. Both print what is wrong, without a value, and end with 0 only if nothing is.
Nobody who works out the format or writes a reader runs this for a set that is held back."""
import collections, importlib, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); Q = importlib.import_module('anytone-rdt-d578uv-third'); A = importlib.import_module('anytone-rdt-d578uv-asked4'); R = importlib.import_module('anytone-rdt-d578uv-replay'); P = importlib.import_module('anytone-rdt-d578uv-first-pictures')
S, G, K, L, M = Q.S, Q.G, Q.K, Q.L, Q.M; put, option, rows, keys, item, at, call, bring = A.put, A.option, A.rows, A.keys, A.item, A.at, A.call, A.bring; CH = G.HEAD['Channel']
CHANNEL, TALK, ZONE, SCAN, GROUP, ROCH, ROZONE, FM, AIR, SMS, STATE, PEOPLE = (next(n for n in R.NODES if n.startswith(t)) for t in ('Channel', 'Contact/', 'Zone', 'Scan', 'Receive G', 'Roaming C', 'Roaming Z', 'FM', 'AM Air', 'Prefab', 'State', 'Digital C'))
RANDOM, EDITED, LONGS = range(1, 25), range(1, 25), 8; OTHERS = dict(random=(2, 5, 8, 11, 14, 17, 20, 23), edited=tuple(range(2, 25, 2)), long=(1, 3, 4)); BUILDS = dict(main=(24, 24, 8), second=(8, 12, 3), control=(8, 12, 3))
ROUND = [6, 1, 15, 9, 24, 11, 2, 17, 13, 18, 7, 3, 20, 12, 19, 10, 4, 16, 14, 22, 8, 5, 21, 23]      # the 24 situations of the plan in the order in which they are shared out: sample n gets five in a row from place 5(n-1) on, so each comes up in five samples of the main build, and in two or three of the even ones
def given(n): return [ROUND[(5 * (n - 1) + i) % 24] for i in range(5)]
def nth(situation, n): return [k for k in EDITED if situation in given(k)].index(n)      # the how many-th sample with this situation it is, from 0: what the plan wants "in turn" goes by it
ALL_ZONES, ALL_ROZONES = 2, 22                                 # the samples of 17 and 18 in which every zone and every roaming zone is deleted
def first_lines(n): return bool((n - 1) // 2 % 2) if n % 2 == 0 or True else None      # whether the lists of an edited sample have a line 1. Two samples that follow each other have the same, so half of the even ones have it too
LINE_ONE = ('Zone', 'RoamingZone', 'FM', 'ContactTalkGroups', 'RadioIDList', 'ScanList', 'ReceiveGroupCallList')
WAYS = ('both by hand', 'digital by import', 'both by import')
def all_call(n):
    """(whether Contact/Talk Groups has an All Call with 16777215 on another line than the Digital Contact List has its own, which way): in half of the samples, also of the even ones"""
    e = (n - 1) // 2; return (True, WAYS[(e // 4 * 2 + e % 2) % 3]) if e // 2 % 2 else (False, ('the same line', 'another number')[(e // 4 * 2 + e % 2) % 2])
KEY_ONE = {n: 'digital' for n in EDITED if 5 in given(n)}; KEY_ONE.update(zip([n for n in EDITED if n not in KEY_ONE], ['menu', 'menu', 'analog', 'analog', 'off', 'off', 'digital', 'menu', 'menu', 'analog', 'analog', 'off', 'off', 'menu', 'menu', 'analog', 'off', 'off', 'analog']))      # with situation 5 the contact of key 1 is deleted, so it has one
INCH = dict(random=(2, 5, 8, 11, 14, 17), edited=(), long=())   # Distance Unit `Inch System`: as many samples that open GPS Roaming before Optional Setting as after it, also of the other builds
REVERSE = (2, 5, 11, 14, 20, 23)                                # random samples with Reverse ticked in VFO A and VFO B
def sets_vfo(kind, n): return kind == 'random' or kind == 'edited' and n % 8 in (0, 1, 2, 7)
class Again(Exception): """what was drawn doesn't fit together: drawn again, from the same seed"""
NAMED = {'Channel': 1, 'Zone': 1, 'ScanList': 1, 'ReceiveGroupCallList': 1, 'RadioIDList': 2}; LABELS = {'channel': 'Channel Name', 'zone': 'Zone Name', 'scan': 'Scan List Name', 'group': 'Receive Group Name', 'radioid': 'Radio ID Name'}      # where the names stand that a box of another window shows
def unbroken(what, t, named=True):
    """a name or message without a space where a picture would end in front of it and show no sign that it goes on. A cell of Hot Key breaks a text that is wider than itself at a space: a contact of more than seven letters has none, and a message of more than 32 none if a key can name it: one of the first three of a random sample, any one of the others, where edits take messages away. A box cuts at its edge, where a space can't be seen: the other names have none behind the seventh letter. No letter is wider than nine columns, and the narrowest of these boxes has room for 73, the cell for 75 and for 325"""
    if what in ('ContactTalkGroups', 'contact'): return t.replace(' ', '-') if len(t) > 7 else t
    if what in ('PrefabricatedSMS', 'sms'): return t.replace(' ', '-') if len(t) > 32 and named else t
    return t[:7] + t[7:].replace(' ', '-')
class Fourth(Q.Third):
    """the lists, windows and tables of the third set, with what the plan changes in them"""
    def __init__(s, seed, ranges, n, kind): super().__init__(seed, ranges, n); s.kind = kind; s.own = set()
    def title(s):
        """a name that is easy to read back from a picture: capital letters only. It begins with A, as no name of a syllable in an older sample does, and so it stands in front of all others where the CPS sorts by name"""
        while True:
            t = 'A' + ''.join(s.r.choice('BDFGKLMNPRSTVZ') + s.r.choice('AEIOU') for _ in range(3)) + s.r.choice('BDFGKLMNPRSTVZ')
            if t not in s.own: s.own.add(t); return t
    def digits(s, a=10000001, b=16000000):
        while True:
            t = str(s.r.randint(a, b))
            if t not in s.own: s.own.add(t); return t
    def lines(s):
        out = super().lines(); d = s.data; r = s.r; new = {c[2]: unbroken('contact', c[2]) for c in d['ContactTalkGroups']}; new.update({c[i]: unbroken(e, c[i]) for e, i in NAMED.items() for c in d[e]}); s.texts = sorted(int(c[0]) for c in d['PrefabricatedSMS'])[2] if s.kind == 'random' else 999; new.update({c[1]: unbroken('sms', c[1], int(c[0]) <= s.texts) for c in d['PrefabricatedSMS']}); new = {a: b for a, b in new.items() if a != b}
        for q in d.values():
            for c in q: c[:] = [new.get(t) or '|'.join(new.get(u, u) for u in t.split('|')) if isinstance(t, str) else t for t in c]
        one = s.n % 2 == 0 if s.kind == 'random' else first_lines(s.n)
        for c in d['ContactTalkGroups']:
            if int(c[1]) <= 10000: c[1] = s.digits()
        if s.kind != 'random':                                # where the CPS sorts contacts by name their order has to be known: four capital letters that no other contact has in front
            new = {c[2]: unbroken('contact', s.front() + c[2][:12]) for c in d['ContactTalkGroups']}
            for c in d['ContactTalkGroups']: c[2] = new[c[2]]
            for c in d['Channel']: c[CH.index('Contact')] = new[c[CH.index('Contact')]]
            for g in d['ReceiveGroupCallList']: g[2] = '|'.join(new[t] for t in g[2].split('|'))
        if s.kind == 'long': return out
        for g in [g for i, g in enumerate(d['GPSRoaming']) if i > 19 and g[10] == '0'][:2] if sum(g[10] != '0' for g in d['GPSRoaming'][20:]) < 2 else (): g[10], g[1] = str(r.randint(1, 30000)), str(int(r.choice(d['Zone'])[0]) - 1)      # two windows are filled in there
        for e in LINE_ONE:
            q = d[e]; have = {int(x[0]) for x in q}
            if one and 1 not in have: old, new = q[0][0], '1'
            elif not one and 1 in have: old, new = '1', str(min(set(range(2, 60)) - have))
            else: continue
            next(x for x in q if x[0] == old)[0] = new; q.sort(key=lambda x: int(x[0]))
            for g in d['GPSRoaming'] if e == 'Zone' else (): g[1] = str(int(new) - 1) if g[10] != '0' and g[1] == str(int(old) - 1) else g[1]
        return out
    def front(s):
        while True:
            t = s.r.choice('BCDEFGHIJKLMNOPQRSTUVWXYZ') + ''.join(s.r.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(3))
            if t not in s.own: s.own.add(t); return t
    def windows(s):
        out = super().windows()
        for st in out:
            for v in st[4]:
                if v[0] == 'TG/DMR ID' and int(v[1]) <= 10000: v[1] = s.digits()
                if isinstance(v[1], str) and (v[0] == LABELS.get(st[1]) or [st[1], v[0]] in (['contact', 'Name'], ['sms', 'Content'])): v[1] = unbroken(st[1], v[1], st[1] != 'sms' or st[3] <= s.texts)
                if st[1] == 'am' and v[0].startswith('Freq'): v[1] = f'{s.r.randrange(4328, 5478) / 40:.4f}'      # no fifth decimal
                if st[1] == 'contact' and s.kind == 'edited': v[1] = [1, 3] if v[0] == 'Call Type' and v[1] == [2, 3] else unbroken('contact', s.front() + v[1][:12]) if v[0] == 'Name' else v[1]      # its All Call is drawn by itself
        return out
    def vfo(s):
        """Channel VFO A and B filled in by hand: a digital and an analog one in turn, with Reverse in both of them in some samples"""
        r = s.r; n = s.n; out = []; both = s.kind == 'random' and n in REVERSE; c = K.CHOICES['channel']
        for i, row in enumerate(R.VFO):
            kind = ('A-Analog', 'A+D TX A')[(i + n // 3) % 2] if both else c['Channel Type'][(2 * i + n + i * (n // 4)) % 4]; digital = kind in ('D-Digital', 'D+A TX D'); f = s.mhz(r.randrange(2)); g = f if digital and (n + i) % 3 == 0 else s.mhz(0 if float(f) > 300 else 1); pick = lambda label, *no: (label, r.choice([v for v in c[label] if v not in no])); tick = lambda label: (label, r.random() < 0.6)
            v = [('Channel Type', kind), ('Receive Frequency', f), ('Transmit Frequency', g), ('Correct Frequency[Hz]', str(10 * r.randint(1, 127))), pick('Transmit Power'), ('Scan List', at(r.randrange(1, 3))), tick('PTT Prohibit'), tick('APRS RX'), tick('Work Alone'), tick('Auto Scan'), tick('BT Hands Free')]
            if digital: v += [('Radio ID', at(r.randrange(1, 3))), ('Receive Group List', at(r.randrange(1, 3))), ('DMR MODE', c['DMR MODE'][0 if f == g else r.randrange(1, 4)]), ('APRS Report Type', 'Digital'), ('Digital APRS PTT Mode', at(1)), ('Digital APRS Report Channel', at(r.randrange(8))), *(pick(l) for l in ('Color Code', 'Slot', 'Exclude Channel From Roaming', 'Random key', 'Multiple key', 'TX Interrupt', 'SMS Forbid')), *(tick(l) for l in ('Talk Around(Simplex)', 'DataACK Disable', 'Send Talker Alias', 'TDMA Adaptive', 'Call Confirmation', 'SMS Confirmation', 'Ranging'))]
            else:
                signal = c['Optional Signal'][1 + (n + i) % 3]; v += [pick('Band Width'), ('APRS Report Type', 'Analog'), ('Analog APRS PTT Mode', at(r.randrange(1, 3))), ('Analog APRS Report Freq', at(r.randrange(8))), *((f'CTCSS/DCS {w}', 'DCS') for w in ('Decode', 'Encode')), *((f'{w} Tone', f'D{r.randrange(512):03o}{r.choice("NI")}') for w in ('Decode', 'Encode')), ('Optional Signal', signal)]
                v += {'DTMF': [('DTMF ID', at(r.randrange(1, 4)))], '2Tone': [('2Tone ID', at(r.randrange(1, 4)))], '5Tone': [('5Tone ID', at(r.randrange(1, 4))), ('R5toneBot', at(r.randrange(4))), ('R5ToneEot', at(r.randrange(4)))]}[signal] + [pick('PTT ID'), pick('Scrambler Set', 'customize'), ('Custom CTCSS', f'{r.randint(620, 2600) / 10:.1f}'), tick('Compander'), ('Reverse', True) if both else tick('Reverse')]
            out.append(put('channel', row, *v))
        return out
    def by_hand(s):
        """four channels on empty lines, with a DMR MODE that is chosen in the window; in two of them Radio ID and the codes aren't touched"""
        r = s.r; there = {int(c[0]) for c in s.data['Channel']}; out = []; modes = K.CHOICES['channel']['DMR MODE']
        for i, n in enumerate(sorted(r.sample([n for n in range(4, 41) if n not in there], 4))):
            f = s.mhz(0); mode = modes[(s.n + i) % 4]; same = mode == modes[0] or mode == modes[1] and i % 2 == 0; analog = i % 2 and s.n % 2      # Simplex follows from the two frequencies; what the CPS doesn't keep isn't drawn
            v = [('Channel Type', ('D+A TX D', 'D-Digital')[(s.n + i) % 3 > 0]), ('Channel Name', s.title()), ('Receive Frequency', f), ('Transmit Frequency', f if same else s.mhz(0)), ('DMR MODE', mode), ('Color Code', str(r.randrange(16)))]
            if i in (1, 2): v += [('Radio ID', at(r.randrange(1, 3))), *([('Optional Signal', '2Tone'), ('2Tone ID', at(r.randrange(1, 4)))] if analog and v[0][1] != 'D-Digital' else [])]
            out.append(put('channel', n, *v))
        return out
    def unit(s): return [option('GPS/Ranging', ('Distance Unit', 'Inch System' if s.n in INCH[s.kind] else K.CHOICES['GPS/Ranging']['Distance Unit'][0]))]
def at_random(seed, n):
    band = Q.MODES.get(n); e = Fourth(seed, Q.RANGES[band], n, 'random'); steps = [] if band is None else [['band', 0, band]]; steps += e.lines() + e.windows() + e.tables()
    if n % 5 == 0: steps.append(['operation', 'talker_alias', 'All Checked'])
    return steps + e.by_hand() + e.vfo() + e.unit() + [['again', 'channel', seed, e.named]], {}
def long_lines(q, drawn=L.lines):
    """the lines of a long list as anytone-rdt-d578uv-long.py draws them. With `first` some of the first lines get another call and alert, and with `out` some are left out; then the All Call of `first` is the only one"""
    out = drawn(q); first = {n: v for n, *v in q.get('first', ())}
    if not first: return out
    return [[*r[:8], *first[int(r[0])]] if int(r[0]) in first else [*r[:8], 'Private Call', 'None'] if r[8] == 'All Call' else r for r in out if int(r[0]) not in q['out']]
def long(seed, n, lines, order, texts, empty, change):
    e = Fourth(seed, M.EUROPE, n, 'long'); e.part = 23 + n; r = random.Random(f'the first lines, {seed}'); data = e.lines()[0][1]; edits = Q.long_edits(seed, lines) if change else []; hand = {st[1] for st in edits}; free = [k for k in range(3, 41) if not {k - 1, k, k + 1} & hand]; c = r.choice([k for k in free if k - 1 in free or k == 3]); a, b = r.sample([k for k in range(1, 41) if k not in hand and abs(k - c) > 1], 2); alert = ('Ring', 'Online Alert')[n % 2]
    spec = dict(L.spec(seed, lines, order, texts, empty), first=[[c, 'All Call', alert], [a, 'Group Call', 'Ring'], [b, 'Group Call', 'Online Alert']], out=[c - 1]); steps = [['import', {k: v for k, v in data.items() if k != L.LIST}], ['long', spec], ['long-friend', dict(seed=seed, many=8, but=[*(st[1] for st in edits), a, b, c - 1, c, c + 1])]]
    pick = sorted(q[2] for q in data['ContactTalkGroups']); one = ('digital', 'menu', 'analog', 'off')[n % 4]; steps += [rows('quick', (1, dict(type=[2, 4], id=at(0)))), rows('keys', (1, key_one(one, r, pick, pick[0])))]
    return steps + ([['reopen'], *edits, ['long-friend', dict(out=[2])], ['long-line', dict(friend=4), 'delete']] if change else []) + [['again', 'channel', seed, e.named]], {}
def key_one(kind, r, pick, name): return {'digital': lambda: call(pick, name, 'Off'), 'menu': lambda: dict(mode=[1, 2], menu=[r.randrange(1, 14), 14]), 'analog': lambda: dict(mode=[0, 2], call=[1, 3], object=at(1)), 'off': lambda: dict(mode=[0, 2], call=[2, 3], object={'contact': 0, 'is': 'Off'})}[kind]()
# ---- edited samples
class Edit:
    """one way to do all the situations of a sample: the records that they need are added, the boxes are set by hand, and the edits follow one another. `b` is where everything is now"""
    KIND = {'Group Call': 'Group Call', 'Private Call': 'Person Call'}
    def __init__(s, e, board): s.e, s.r, s.b = e, e.r, board; s.extra = collections.defaultdict(list); s.before, s.after, s.hot, s.friends = [], [], [], []; s.keep = collections.defaultdict(set); s.situations = {}; s.tests = []; s.keep[CHANNEL] = {1, 2, 3}; s.names_it = []; s.signals = {}
    def need(s, ok):
        if not ok: raise Again
    def free(s, node, line): return line > 0 and line not in s.b.at[node] and line not in s.keep[node]
    def place(s, node, low=4, high=38, ok=lambda n: True):
        q = [n for n in range(low, high + 1) if s.free(node, n) and ok(n)]; s.need(q); return s.r.choice(q)
    def add(s, node, line, row, mine=True):
        """a record on a free line, which comes with the import"""
        s.need(s.free(node, line)); _, e, i = R.NODES[node]; row = [str(line), *map(str, row)]; s.extra[e].append(row); rec = s.b.new(name=row[i], kind=row[R.COLUMN[node]] if node in R.COLUMN else '', number=row[1] if node in R.NUMBER else '', row=row); s.b.at[node][line] = rec; return rec
    def channel(s, line, kind=None, **more):
        """a channel, with a contact that no edit touches"""
        r = s.r; v = dict(s.e.data['Channel'][3 + r.randrange(len(s.e.data['Channel']) - 3)][4:] and {}); v = {'Channel Type': kind or r.choice(('D-Digital', 'A-Analog')), 'Color Code': r.randrange(16), **more}; c = r.choice(s.e.data['ContactTalkGroups']); return s.add(CHANNEL, line, G.channel(line, s.e.title(), s.e.mhz(0), s.e.mhz(0), **{'Contact': c[2], 'Contact Call Type': c[3], 'Contact TG/DMR ID': c[1], 'Radio ID': s.e.data['RadioIDList'][0][2], **v})[1:])
    def contact(s, line, kind='Group Call', alert='None', number=None): return s.add(TALK, line, [number or s.e.digits(), s.e.title(), kind, alert])
    def gap(s, node, **k):
        """a free line with an empty one in front of it, which stays empty"""
        n = s.place(node, **{'low': 6, **k}, ok=lambda n: s.free(node, n - 1)); s.keep[node].add(n - 1); return n
    def behind(s, node, make):
        """a free line with a filled one in front of it: one that is there, or one that is made"""
        q = [n for n in range(6, 39) if s.free(node, n) and n - 1 in s.b.at[node] and not s.b.at[node][n - 1].hand and n - 1 > 3]
        if q: return s.r.choice(q)
        n = s.place(node, low=6, ok=lambda n: s.free(node, n - 1)); make(n - 1); return n
    def others(s, k, *no): q = [c for n, c in s.b.at[CHANNEL].items() if c.row and not c.hand and c not in no and not c.name.startswith('A') and int(c.row[0]) > 3]; return s.r.sample(q, k)
    def line(s, rec): return s.b.line(next(n for n, q in s.b.at.items() if any(x.id == rec.id for x in q.values())), rec.id)
    def zone(s, members, a=None, b=None):
        """a zone with these members, and A Channel and B Channel chosen by hand where they are named"""
        m = s.r.sample(members, len(members)); n = s.place(ZONE, low=2, high=32); first, last = m[0].row, m[-1].row; z = s.add(ZONE, n, [s.e.title(), *('|'.join(c.row[i] for c in m) for i in (1, 2, 3)), *first[1:4], *last[1:4], '0']); v = [(l, at([c.id for c in m].index(q.id), q.name)) for l, q in (('A Channel', a), ('B Channel', b)) if q]
        if v: s.before.append(put('zone', n, *v))
        return z
    def scan(s, members, one=None, two=None):
        m = s.r.sample(members, len(members)); n = s.place(SCAN, low=2, high=32); z = s.add(SCAN, n, [s.e.title(), *('|'.join(c.row[i] for c in m) for i in (1, 2, 3)), 'Off', 'Off', 'Off', '', '', 'Off', '', '', *S.TIMES]); v = [(f'Priority Channel {i}', at(2 + [c.id for c in m].index(q.id), q.name)) for i, q in ((1, one), (2, two)) if q]
        if v: s.before.append(put('scan', n, ('Priority Channel Select', A.BOTH if one and two else K.CHOICES['scan']['Priority Channel Select'][1 if one else 2]), *v))
        return z
    def group(s, members): n = s.place(GROUP, low=2, high=32); return s.add(GROUP, n, [s.e.title(), '|'.join(c.name for c in members), '|'.join(c.number for c in members)])
    def point(s, key, node, rec, follows): s.b.point(key, node, s.line(rec), follows)
    def key(s, rec, kind, content=None): s.hot.append((rec.name if rec else None, kind, content))
    # edits
    def do(s, st): s.b.step(st); s.after.append(st)
    def insert(s, rec, line): s.do(item(s.node(rec), s.line(rec), 'Copy')); s.do(item(s.node(rec), line, 'Insert(Paste)'))
    def node(s, rec): return next(n for n, q in s.b.at.items() if any(x.id == rec.id for x in q.values()))
    def down(s, node, line): s.do(item(node, line, 'Move Down'))
    def up(s, node, line): s.do(item(node, line, 'Move Up'))
    def cut(s, rec, line=None):
        node, old = s.node(rec), s.line(rec); s.do(keys(node, old, 'ctrl', 'x')); line = line or s.place(node, 61, 99)
        s.do(keys(node, line, 'ctrl', 'v')); return old
    def delete(s, rec): s.do(keys(s.node(rec), s.line(rec), 'delete'))
    def idle(s, node):
        """a record that no box names, for copies and inserted lines. It stands in front of all lines that are edited"""
        if node not in s.signals: n = s.place(node, 4, 38); s.signals[node] = s.channel(n) if node == CHANNEL else s.contact(n)
        return s.signals[node]
    def last_digital(s): return max(n for n, c in s.b.at[CHANNEL].items() if c.kind in ('D-Digital', 'D+A TX D') and n not in R.VFO)
    def final(s, key, want):
        """what has to be so after the last edit of the sample: want gets the record that the box names now, or none"""
        s.tests.append(lambda: want(s.b.who(key)))
def hot(s, i, rec):
    """a hot key that calls this contact, another kind of call each time"""
    s.key(rec, (s.KIND[rec.kind], 'Off', 'Call Tip')[i % 3] if i else s.KIND[rec.kind])
def talk_insert(s, k):                                         # 1: the old line is empty then. 2: another contact is on it
    def go(filled):
        xs = []
        for i in range(2): kind = ('Group Call', 'Private Call')[(i + k) % 2]; n = s.behind(TALK, lambda n: s.contact(n)) if filled else s.gap(TALK); x = s.contact(n, kind); xs.append(x); s.names_it.append(x); hot(s, i, x); s.point(('key', x.id), TALK, x, False); s.final(('key', x.id), lambda q, x=x: bool(q) == filled and (not q or q.id != x.id))
        s.group([x for x in xs if x.kind == 'Group Call'] + [s.idle(TALK)]); s.idle(TALK)
        def act(): first = min(map(s.line, xs)); s.insert(s.idle(TALK), s.r.randint(max(2, first - 3), first - (not filled)))
        return act
    return go
def s1(s, k): return talk_insert(s, k)(False)
def s2(s, k): return talk_insert(s, k)(True)
def s3(s, k):
    a, b, c, d = s.contact(s.gap(TALK), 'Group Call'), s.contact(s.behind(TALK, lambda n: s.contact(n)), 'Private Call'), s.contact(s.gap(TALK), 'Private Call'), s.contact(s.place(TALK, ok=lambda n: s.free(TALK, n + 1))); s.keep[TALK].add(s.line(d) + 1)
    for i, x in enumerate((a, b, c, d)): s.names_it.append(x); hot(s, i % 2, x); s.point(('key', x.id), TALK, x, False); s.final(('key', x.id), lambda q, x=x: not q or q.id != x.id)
    def act(): s.up(TALK, s.line(a)); s.up(TALK, s.line(b)); s.down(TALK, s.line(c) - 1); s.up(TALK, s.line(d) + 1)      # a onto the empty line in front, b changes places with the one in front, and the other two are moved by their empty neighbours
    return act
def s4(s, k):
    a, b = s.contact(s.place(TALK), 'Group Call'), s.contact(s.place(TALK), 'Private Call'); other = s.contact(s.place(TALK))
    for i, x in enumerate((a, b)): s.names_it.append(x); hot(s, i, x); s.point(('key', x.id), TALK, x, False); s.final(('key', x.id), lambda q: q is None)      # the key has lost its contact, also if another one is pasted onto the old line
    def act(): s.cut(a); old = s.cut(b); s.cut(other, old)
    return act
def s5(s, k):
    xs = [s.contact(s.place(TALK), kind) for kind in (('Group Call', 'Private Call', 'Group Call') if k % 2 else ('Private Call', 'Group Call', 'Private Call'))]; s.first_key = xs[0]
    for i, x in enumerate(xs): s.names_it.append(x); hot(s, i, x) if i else None; s.point(('key', x.id), TALK, x, False); s.final(('key', x.id), lambda q: q is None)
    s.group([x for x in xs if x.kind == 'Group Call'] + [s.idle(TALK)]); return lambda: [s.delete(x) for x in xs]
def box(s, key, rec, follows=True): s.point((key, rec.id), CHANNEL, rec, follows); return key, rec.id
def pair(s, a, b):
    """two zones with four other members each: a is the A Channel of one, b the B Channel of the other"""
    o = s.others(10); return [s.zone([a, *o[:4]], a, o[0]), s.zone([b, *o[5:9]], o[5], b)]
def s6(s, k):
    a, b = (s.channel(s.place(CHANNEL, low=6)) for _ in range(2)); pair(s, a, b); ks = [box(s, 'AB'[i], x) for i, x in enumerate((a, b))]; s.idle(CHANNEL); [s.final(q, lambda w, x=x: w and w.id == x.id) for q, x in zip(ks, (a, b))]
    return lambda: [s.insert(s.idle(CHANNEL), s.line(x)) for x in (a, b)]
def s7(s, k):
    a, b = (s.channel(s.gap(CHANNEL)) for _ in range(2)); pair(s, a, b); ks = [box(s, 'AB'[i], x) for i, x in enumerate((a, b))]; s.idle(CHANNEL); [s.final(q, lambda w, x=x: not w or w.id != x.id) for q, x in zip(ks, (a, b))]
    def act():
        for x in (a, b): s.insert(s.idle(CHANNEL), s.line(x) - 1); s.down(CHANNEL, s.line(x) - 1)
    return act
def s8(s, k):
    a, b, c = s.channel(s.gap(CHANNEL)), s.channel(s.behind(CHANNEL, s.channel)), s.channel(s.place(CHANNEL, ok=lambda n: n + 1 in s.b.at[CHANNEL])); pair(s, a, b); o = s.others(4); s.zone([c, *o], c, o[1]); [s.final(box(s, 'ABC'[i], x), lambda w, x=x: not w or w.id != x.id) for i, x in enumerate((a, b, c))]
    return lambda: (s.up(CHANNEL, s.line(a)), s.up(CHANNEL, s.line(b)), s.down(CHANNEL, s.line(c)))
def startup(s, zone, rec, side='A'):
    """Startup Zone and Startup Channel, chosen by hand. The list of the channels has `VFO` in front"""
    i = sorted(s.b.at[ZONE]).index(s.line(zone)); m = zone.row[2].split('|'); return lambda: s.before.append(option('Power-on', ('Default Startup Channel', 'On'), (f'Startup Zone {side}', at(sorted(s.b.at[ZONE]).index(s.line(zone)), zone.name)), (f'Startup Channel {side}', at(1 + m.index(rec.name), rec.name))))
def s9(s, k):
    a, b = (s.channel(s.place(CHANNEL)) for _ in range(2)); z, _ = pair(s, a, b); s.later.append(startup(s, z, a)); [s.final(box(s, 'AB'[i], x), lambda w: w is None) for i, x in enumerate((a, b))]; return lambda: (s.cut(a), s.cut(b))
def s10(s, k):
    a, b, c, d = (s.channel(s.place(CHANNEL)) for _ in range(4)); z, _ = pair(s, a, b); s.zone([c, d, *s.others(3)], c, d); s.later.append(startup(s, z, a)); [s.final(box(s, 'ABCD'[i], x), lambda w: w is None) for i, x in enumerate((a, b, c, d))]; return lambda: [s.delete(x) for x in (a, b, c, d)]
def s11(s, k):
    a, b, c, d = (s.channel(s.place(CHANNEL)) for _ in range(4)); o = s.others(12); s.scan([a, *o[:4]], a, o[0]); s.scan([b, *o[4:8]], o[4], b); s.scan([c, d, *o[8:]], c, d); [s.final(box(s, 'abcd'[i], x), lambda w: w is None) for i, x in enumerate((a, b, c, d))]; return lambda: [s.delete(x) for x in (a, b, c, d)]
def s12(s, k):
    same = k % 2 == 1; kind = s.r.choice(('D-Digital', 'A-Analog')); front = s.gap(CHANNEL) if not same else None
    if same: front = s.place(CHANNEL, low=6, ok=lambda n: s.free(CHANNEL, n + 1)); near = s.channel(front, kind); a = s.channel(front + 1, kind)
    else: near, a = None, s.channel(front, kind)
    b = s.channel(s.place(CHANNEL)); o = s.others(8); s.scan([a, *o[:4]], a, o[1]); s.scan([b, *o[4:]], o[5], b); s.idle(CHANNEL); s.final(box(s, 'P', a), lambda w: w and w.id == near.id if same else w is None); s.final(box(s, 'Q', b), lambda w: w is None); s.old_line[12] = same
    def act(): s.insert(s.idle(CHANNEL), s.line(near) if same else s.line(a) - 1); s.down(CHANNEL, s.line(near) if same else s.line(a) - 1); s.cut(b)      # with a neighbour of the same type it is the neighbour that goes down, onto the line of the channel that has the priority
    return act
def alarm(s, d, a): return lambda: s.before.append(put('alarm', 1, ('Analog Emergency ENI Send Select', 'Assigned Channel'), ('Analog Emergency Channel', at([c.id for c in s.of('A-Analog')].index(a.id), a.name)), ('Digital Emergency ENI Send Select', 'Assigned Channel'), ('Digital Emergency Channel', at([c.id for c in s.of('D-Digital')].index(d.id), d.name))))
def s13(s, k):
    down = k % 2 == 1; same = k % 4 == 1; near = {}; next_ = lambda kind: lambda n: s.free(CHANNEL, n + 1) or same and n + 1 in s.b.at[CHANNEL] and s.b.at[CHANNEL][n + 1].kind == kind      # a free line behind it, or a channel of its kind
    d = s.channel(s.place(CHANNEL, low=5, ok=next_('D-Digital') if down else lambda n: True), 'D-Digital'); there = next_('A-Analog') if down else lambda n: True
    a = s.channel(s.place(CHANNEL, low=5, ok=lambda n: abs(n - s.line(d)) > 2 and there(n)), 'A-Analog')
    for x, kind in ((d, 'D-Digital'), (a, 'A-Analog')):
        n = s.line(x) + 1
        if down and same: near[x.id] = s.channel(n, kind) if s.free(CHANNEL, n) else s.b.at[CHANNEL].get(n); s.need(near[x.id] and near[x.id].kind == kind)
        elif down: s.need(s.free(CHANNEL, n)); s.keep[CHANNEL].add(n)
    s.alarms = True; s.later.append(alarm(s, d, a)); s.idle(CHANNEL); s.old_line[13] = same if down else None
    for x in (d, a): s.final(box(s, 'alarm', x), (lambda w, x=x: w and w.id == x.id) if not down else (lambda w, x=x: w and w.id == near[x.id].id) if same else lambda w: w is None)
    return (lambda: [s.down(CHANNEL, s.line(x)) for x in (d, a)]) if down else lambda: s.insert(s.idle(CHANNEL), min(s.line(d), s.line(a)))
def s14(s, k):
    d, a = s.channel(s.place(CHANNEL, low=5), 'D-Digital'), s.channel(s.place(CHANNEL, low=5), 'A-Analog'); s.alarms = True; s.later.append(alarm(s, d, a)); ks = [box(s, 'alarm', x) for x in (d, a)]; way = (0, 1, 2, 0, 1)[k]; [s.final(q, (lambda w, x=x: w and w.id == x.id and w.kind != x.kind) if way == 0 else lambda w: w is None) for q, x in zip(ks, (d, a))]
    return [lambda: [s.do(put('channel', s.line(x), ('Channel Type', t))) for x, t in ((d, 'A-Analog'), (a, 'D-Digital'))], lambda: (s.delete(d), s.delete(a)), lambda: (s.cut(d), s.cut(a))][way]
def s15(s, k):
    q = [s.add(FM, s.place(FM, 2, 38), [f'{s.r.randrange(8805, 10795, 5) / 100:.3f}', 'Add']) for _ in range(2)]; x = q[0]; s.point('fm', FM, x, False); s.final('fm', lambda w: w is None)
    s.later.append(lambda: s.before.append(option('AM/FM', ('AM/FM Function', 'FM'), ('FM VFO/MEM', at(0, 'MEM')), ('FM Work Channel', at(sorted(s.b.at[FM]).index(s.line(x)), x.name))))); return (lambda: s.cut(x, max(s.b.at[FM]) + 1)) if k % 2 == 0 else lambda: s.delete(x)
def s16(s, k):
    q = s.b.at[AIR]; n = len(q); s.need(n > 4); x = q[s.r.randint(3, n - 1)]; one = q[1]; s.point('am', AIR, x, False); s.final('am', lambda w: w is None); line = s.line(x); s.later.append(lambda: s.before.append(option('AM/FM', ('AM/FM Function', 'AM(A)'), ('AM VFO/MEM', at(0, 'MEM')), ('AM Work Channel', at(line - 1, str(line))))))
    return lambda: [s.delete(y) for y in ((x, one) if k % 2 else (one, x))]
def s17(s, k):
    zs = [s.zone(s.others(3)) for _ in range(4)]; i = lambda z: at(sorted(s.b.at[ZONE]).index(s.line(z)), z.name); start = lambda z: z.row[2].split('|')
    def choose(): s.before.extend([option('Work Mode', ('Display mode', 'Frequency'), ('MEM Zone(A)', i(zs[0])), ('MEM Zone(B)', i(zs[3]))), option('Power-on', ('Default Startup Channel', 'On'), ('Startup Zone B', i(zs[1])), ('Startup Channel B', at(2, start(zs[1])[1]))), option('Other', ('Priority Zone A', i(zs[2])), ('Priority Zone B', i(zs[3])))])
    s.later.append(choose); every = s.e.n == ALL_ZONES; go = zs[:3] if every else [zs[j] for j in range(3) if j != k % 3]
    for z in go: s.point(('zone', z.id), ZONE, z, False); s.final(('zone', z.id), lambda w: w is None)
    def act():
        if every:
            for n in sorted(s.b.at[ZONE]): s.do(keys(ZONE, n, 'delete'))
        else: s.delete(go[0]); s.do(keys(ZONE, s.line(go[1]), 'ctrl', 'x'))
    return act
def s18(s, k):
    ro = [q for q in s.b.at[ROCH].values() if q.row and not q.hand]; s.need(len(ro) > 2); z = s.add(ROZONE, s.place(ROZONE, 2, 32), [s.e.title(), '|'.join(q.name for q in s.r.sample(ro, 3))]); s.point('roam', ROZONE, z, False); s.final('roam', lambda w: w is None)
    s.later.append(lambda: s.before.append(option('Auto repeater', ('Roaming Zone', at(sorted(s.b.at[ROZONE]).index(s.line(z)), z.name))))); every = s.e.n == ALL_ROZONES; return (lambda: [s.do(keys(ROZONE, n, 'delete')) for n in sorted(s.b.at[ROZONE])]) if every else lambda: s.delete(z)
def s19(s, k):
    d = [[str(n), f'{s.r.randrange(1, 380) / 40 + 0.025:.5f} MHz'] for n in sorted(s.r.sample(range(1, 20), 5))]; u, v = s.r.sample(range(1, 5), 2); pick = lambda i: at(1 + i, d[i][1]); list_ = 'AutoRepeaterOffsetFrequencys'
    def choose(): s.before.extend([bring(**{list_: d}), option('Auto repeater', ('Auto Repeater(UHF)', pick(u)), ('Auto Repeater(VHF)', pick(v)))]); s.b.step(s.before[-2])
    s.later.append(choose); return lambda: s.do(['back', list_, [int(d[u][0]), int(d[v][0])]])
def s20(s, k):
    sms = [s.add(SMS, s.place(SMS, 1, 38), [s.e.title()]) for _ in range(2)]; state = s.add(STATE, s.place(STATE, 1, 24), [s.e.title()]); s.final_sms = True
    for x in (*sms, state): s.point(('text', x.id), s.node(x), x, False); s.final(('text', x.id), lambda w: w is None); s.key(s.idle(TALK), 'State Information' if x is state else 'Hot Text', x)
    return lambda: (s.delete(sms[0]), s.cut(sms[1], max(s.b.at[SMS]) + 2), s.do(rows('state', (s.line(state), dict(text='')))))
def person(s, line, kind='Private Call', alert='None'): r = s.r; return s.add(PEOPLE, line, [s.e.digits(), f'QQ{r.randrange(10)}ZZ{r.choice("DEFGHK")}', *(s.e.title() for _ in range(5)), kind, alert])
def s21(s, k):
    q = [person(s, s.place(PEOPLE, 1, 38)) for _ in range(5)]; s.friends += [x.number for x in s.r.sample(q, 5)]
    s.keep[PEOPLE].update(s.line(x) for x in q)                 # what is imported later mustn't stand on a line that is deleted here
    for x in q[:2]: s.point(('friend', x.id), PEOPLE, x, False); s.final(('friend', x.id), lambda w: w is None)
    return lambda: (s.delete(q[0]), s.do(keys(PEOPLE, s.line(q[1]), 'ctrl', 'x')))
def s22(s, k):
    a, b, c = s.contact(s.gap(TALK) if k % 2 == 0 else s.behind(TALK, lambda n: s.contact(n))), s.contact(s.place(TALK)), s.contact(s.place(TALK)); [s.group([x]) for x in (a, b, c)]; s.names_it.append(a); s.idle(TALK)
    for x in (a, b, c): s.point(('only', x.id), TALK, x, False)
    s.final(('only', a.id), lambda w: not w or w.id != a.id); [s.final(('only', x.id), lambda w: w is None) for x in (b, c)]; return lambda: (s.delete(b), s.cut(c), s.insert(s.idle(TALK), s.line(a) - 1 if k % 2 == 0 else s.line(a)))
def s23(s, k):
    a, b, c = s.channel(s.gap(CHANNEL)), s.channel(s.place(CHANNEL)), s.channel(s.place(CHANNEL)); s.idle(CHANNEL)
    for x in (a, b, c): s.zone([x]); s.scan([x]); box(s, 'only', x)
    s.final(('only', a.id), lambda w: not w or w.id != a.id); [s.final(('only', x.id), lambda w: w is None) for x in (b, c)]; return lambda: (s.delete(b), s.cut(c), s.insert(s.idle(CHANNEL), s.line(a) - 1), s.down(CHANNEL, s.line(a) - 1))
def s24(s, k):
    a, b, c = (s.add(ROCH, s.place(ROCH), [s.e.mhz(0), s.e.mhz(0), s.r.randrange(16), 'Slot1', s.e.title()]) for _ in range(3))
    for m in ([a], [b, c]): s.add(ROZONE, s.place(ROZONE, 2, 32), [s.e.title(), '|'.join(q.name for q in m)])
    for x in (a, b, c): s.point(('roamch', x.id), ROCH, x, False); s.final(('roamch', x.id), lambda w: w is None)
    return lambda: [s.delete(x) for x in (a, b, c)]
SITUATION = {i: f for i, f in enumerate((s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22, s23, s24), 1)}
def of(s, kind): return [q for _, q in sorted(s.b.at[CHANNEL].items()) if q.kind == kind]
Edit.of = of
def only_two(steps, data):
    """in a sample about the emergency channels every channel is a digital or an analog one, so that the lists of both boxes are known"""
    i = CH.index('Channel Type'); plain = lambda t: {'A+D TX A': 'A-Analog', 'D+A TX D': 'D-Digital'}.get(t, t)
    for c in data['Channel']: c[i] = plain(c[i])
    return [[*st[:4], [[l, plain(v) if l == 'Channel Type' else v] for l, v in st[4]], *st[5:]] if st[:2] == ['window', 'channel'] else st for st in steps if st[:2] != ['window', 'alarm']]
def calls_of_all(s, x, other, way):
    """the All Calls of both lists, once it is known where the one of Contact/Talk Groups (x) is after all edits. The digital one stands behind a missing line, among the first 40"""
    last = s.line(x); q = s.b.at[PEOPLE]; fixed = {n for n, c in q.items() if c.hand or c.name.startswith('A')}; r = s.r; ok = lambda n: not {n - 1, n, n + 1} & fixed
    free = [last] if way == 'the same line' else [n for n in range(3, 40) if n != last and ok(n)]; s.need(free and all(3 <= n <= 39 and ok(n) for n in free)); c = r.choice(free); alert = ('Ring', 'Online Alert')[s.e.n // 2 % 2]
    for n in (c - 1, c):
        if n in q: q.pop(n); s.gone.append(n)
    by_hand = way == 'both by hand'; rec = person(s, c, *(('Private Call', 'None') if by_hand else ('All Call', alert))); s.keep[PEOPLE].add(c - 1); s.all_line = c
    for a in ('Ring', 'Online Alert'): person(s, s.place(PEOPLE, 1, 40), 'Group Call', a)
    return [put('digital', c, ('Name', s.e.title()), ('Call Type', 'All Call'))] if by_hand else []
def edited_once(e, base, start, windows):
    """one way to draw the situations of this sample. Gives the edited codeplug, or raises Again"""
    n = e.n; s = Edit(e, base.copy()); s.later = []; s.alarms = False; s.first_key = None; s.old_line = {}; s.gone = []; s.all_line = None; other, way = all_call(n); r = e.r
    x = s.contact(s.place(TALK, 5, 30), *{'both by hand': ('Group Call',), 'digital by import': ('Group Call',), 'both by import': ('All Call', 'None', R.ALL), 'the same line': ('All Call', 'None', R.ALL), 'another number': ('All Call', ('Ring', 'Online Alert')[n // 2 % 2])}[way]); s.idle(TALK)
    for a in ('Ring', 'Online Alert'): s.contact(s.place(TALK, 2, 38), 'Group Call', a)
    acts = [(i, SITUATION[i](s, nth(i, n))) for i in given(n)]; [f() for f in s.later]; plain = [c for c in s.b.at[TALK].values() if c.row and not c.hand and c.name.startswith('A') and c.id not in {q.id for q in s.names_it} and c.id != x.id and not any(p[1] and s.b.at[p[0]].get(p[1]) is c for p in s.b.pointers.values() if p[0] == TALK)]
    pick = sorted(c.name for c in s.b.at[TALK].values()); kind = KEY_ONE[n]; s.need(len([c for c in s.b.at[TALK].values() if c.name.startswith('A')]) < 30); one = key_one(kind, r, pick, (s.first_key or s.idle(TALK)).name)
    if s.first_key: one = call(pick, s.first_key.name, s.KIND[s.first_key.kind])
    lines = sorted(r.sample(range(2, 25), len(s.hot) + 4)); order = r.sample(lines, len(lines)); table = [(1, one)]
    for line, (name, k, content) in zip(order, s.hot): node = None if content is None else s.node(content); table.append((line, call(pick, name, k, None if content is None else (sorted(s.b.at[node]).index(s.line(content)), content.name))))
    table += [(line, dict(mode=[1, 2], menu=[r.randrange(14), 14])) for line in order[len(s.hot):]]; hand = [st for st in s.before]; first = len(s.b.pointers)
    s.before = []; before = [rows('quick', *[(i, dict(type=[2 + i % 2, 4], id=at(r.randrange(3)))) for i in range(1, 5)])]; by_hand = way in WAYS[:2]; old = s.b.at[TALK][s.line(x)]
    if by_hand: k = s.line(x); st = put('contact', k, ('Name', x.name), ('Call Type', 'All Call')); s.b.step(st); s.b.at[TALK][k] = s.b.at[TALK][k]._replace(id=x.id)
    r.shuffle(acts); spans = {}; last = s.last_digital()
    for i, act in acts: a = len(s.after); act(); spans[i] = (a, len(s.after))
    for t in s.tests: s.need(t())
    s.need(s.last_digital() >= last)                            # so that no report channel is behind every digital channel that is left: no open sample shows what the window has then
    s.need(not s.b.lost and any(c.kind == 'Group Call' for c in s.b.at[TALK].values())); s.need(s.b.at[TALK].get(s.line(x))); digital = calls_of_all(s, x, other, way)
    before += digital + ([st] if by_hand else []) + hand + [rows('keys', *sorted(table))] + ([['friend', s.friends, []]] if s.friends else []); return s, before, spans, x
def edited(seed, n):
    """an edited sample: lists and some windows as in the third set, the boxes that its five situations need, saved and opened again, and then the edits"""
    for base_turn in range(40):                               # a list that came out too short for a situation stays too short: then the lists are drawn again too
        e = Fourth(f'{seed} {base_turn}' if base_turn else seed, M.EUROPE, n, 'edited'); e.part, e.above = 5 * n, 60; r = e.r; start = e.lines(); data = e.data; w = e.windows(); w = [w[i] for i in sorted(r.sample(range(len(w)), 14))]
        if {13, 14} & set(given(n)): w = only_two(w, data)
        base = R.play([*start, *w])
        for turn in range(200):
            try: s, before, spans, x = edited_once(e, base, start, w); mix = contacts_of_channels(s, data); break
            except Again: continue
        else: continue
        break
    else: raise ValueError(f'edited, {n}: nothing fits')
    lists = {k: [list(c) for c in v] for k, v in data.items()}; lists['DigitalContactList'] = [c for c in lists['DigitalContactList'] if int(c[0]) not in s.gone]
    for k, v in s.extra.items(): lists[k] = sorted(lists.get(k, []) + v, key=lambda c: int(c[0]))
    i = CH.index('Contact')
    for c in lists['Channel']:
        if int(c[0]) in mix: t = mix[int(c[0])]; c[i:i + 3] = [t.name, t.kind, t.number]
    steps = [['import', lists], *start[1:], *w, *before, *(e.vfo() if sets_vfo('edited', n) else [])]; steps.append(AGAIN); at_ = len(steps); steps += s.after; free = [q for q in s.b.at[CHANNEL] if q > 60]
    if n % 3 == 0: idle = s.idle(CHANNEL); steps += [keys(CHANNEL, s.line(idle), 'ctrl', 'c'), ['far', CHANNEL, next(k for k in iter(lambda: r.randint(3, 30), None) if R.END[CHANNEL] - k not in free), 'ctrl', 'v']]
    steps += [S.soft('channel', 1, [('Channel Name', unbroken('channel', e.name(16))), ('Color Code', str(r.randint(0, 15)))]), ['again', 'channel', seed, e.named]]; return steps, {str(i): [at_ + k for k in range(a, b)] for i, (a, b) in sorted(spans.items())}
AGAIN = A.AGAIN
def contacts_of_channels(s, data):
    """{line of the import: contact}: a few channels name a contact that is edited or stands behind one, all others one in front of every edit. So their windows can all be opened again"""
    b = s.b; first = b.first.get(TALK); here = [int(c[0]) for c in data['Channel'] if int(c[0]) > 3]; r = s.r; out = {}
    if first is None: return {}
    still = [c for n, c in b.at[TALK].items() if n < first and c.row and not c.hand]; s.need(len(still) >= 2); seen = r.sample([n for n in here if n <= 38], min(8, len([n for n in here if n <= 38]))); touched = [c for c in s.names_it if c.row] or still
    for c in data['Channel']: n = int(c[0]); out[n] = r.choice(touched if n in seen[:5] else [q for k, q in b.at[TALK].items() if k >= first and q.row and q.kind != 'All Call' and not q.hand] or still) if n in seen else r.choice(still)
    for row in s.extra['Channel']: out[int(row[0])] = r.choice(still)
    return out
def one(kind, n, seed, longs): return at_random(seed, n) if kind == 'random' else edited(seed, n) if kind == 'edited' else long(seed, n, *longs[n - 1])
def set_of(front, seed, longs):
    """a whole set: seed gives the seed for a kind and a number; longs has the lines of each long list, their order, texts, columns with empty cells and whether the list is edited"""
    out = []
    for kind, ns in (('random', RANDOM), ('edited', EDITED), ('long', range(1, len(longs) + 1))):
        for n in ns: steps, situations = one(kind, n, seed(kind, n), longs); out.append(dict(S.sample(f'{front}-{kind}', f'{n:02}', 'new', *[S.ready(st) for st in steps]), situations=situations, number=n))
    return out
def seeds_of(name):
    """the file with the seeds of a round or of the set"""
    if not re.fullmatch(r'rehearsal4-[1-9]\d*|held-back-4', name): raise ValueError(name)
    return importlib.import_module('anytone-rdt-d578uv-' + name)
def samples(name): H = seeds_of(name); return set_of('fourth' if name == 'held-back-4' else name, H.seed, H.LONG)
def made_by(xs, build): return [x for x in xs if build == 'main' or x['number'] in OTHERS[x['id'].split('-')[-2]]]
# ---- what the plan wants of a set, by the steps alone
def exported(x):
    """the lists of a sample after its last step, as far as the steps tell them, in the columns of the exports: a stand-in for the export, for tests and for counting windows"""
    b = R.play(x['steps']); out = {}; i = CH.index('Contact'); first = next((c for _, c in sorted(b.at[TALK].items())), None); start = R.Board()
    for st in x['steps']:
        if st == AGAIN: break
        start.step(st)
    names = {c.name: n for n, c in start.at[TALK].items()}; b2 = start.copy(); [b2.point(n, TALK, n, False) for n in start.at[TALK]]; seen = False; lost = set()
    for st in x['steps']:
        if seen: b2.step(st)
        seen = seen or st == AGAIN
    who = lambda name: first if b2.pointers.get(names.get(name), [0, None])[1] is None else b2.at[TALK].get(b2.pointers[names[name]][1])
    for node, q in b.at.items():
        _, e, j = R.NODES[node]; rows_ = []
        for n, c in sorted(q.items()):
            row = list(c.row or [''] * len(G.HEAD.get(e, ('', '')))); row[0] = str(n); row[j] = c.name
            if node in R.COLUMN: row[R.COLUMN[node]] = c.kind
            if node in R.NUMBER: row[1] = c.number
            if node == CHANNEL and c.row: t = who(c.row[i]); row[i:i + 3] = [t.name, t.kind, t.number] if t else ['', '', '']
            rows_.append(row)
        if rows_: out[e] = [G.HEAD.get(e, ['No.']), *rows_]
    return out
def wrong(xs):
    """what isn't as the plan wants it, as sentences without a value"""
    bad = []; kind = lambda x: x['id'].split('-')[-2]; need = lambda ok, text: bad.append(text) if not ok else None
    for build, many in BUILDS.items():
        own = made_by(xs, build); need(tuple(sum(kind(x) == k for x in own) for k in ('random', 'edited', 'long')) == many, f'{build}: not {many} samples'); few = 4 if build == 'main' else 2; ed = [x for x in own if kind(x) == 'edited']
        for i in SITUATION: m = sum(bool(x['situations'].get(str(i))) for x in ed); need(m >= few, f'{build}: situation {i} in {m} samples only')
        inch = [x['number'] % 2 for x in own if any(v == ['Distance Unit', 'Inch System'] for st in x['steps'] if st[0] == 'set' for v in st[4])]; need(len(inch) >= 4 and abs(2 * sum(inch) - len(inch)) < 2, f'{build}: Inch System in {len(inch)} samples, {sum(inch)} of them with Optional Setting first')
        both = sum(all(any(st[:4] == ['set', 'channel', '', r] and ['Reverse', True] in st[4] for st in x['steps']) for r in R.VFO) for x in own); need(both >= 2, f'{build}: Reverse in both VFOs in {both} samples')
        for k in ('random', 'edited'): m = [any(int(r[0]) == 1 for r in x['steps'][[st[0] for st in x['steps']].index('import')][1]['Zone']) for x in own if kind(x) == k]; need(2 * sum(m) == len(m), f'{build}: {sum(m)} of {len(m)} {k} samples with a line 1')
        half = [shows_group(x) for x in ed]; need(2 * sum(half) == len(half), f'{build}: {sum(half)} of {len(half)} edited samples with an All Call that shows as a group call')
        for name, count in collections.Counter(KEY_ONE[x['number']] for x in ed).items(): need(count >= 2, f'{build}: hot key 1 {name} in {count} samples')
        need(len({KEY_ONE[x['number']] for x in ed}) == 4, f'{build}: a kind of hot key 1 is missing'); old = [x for x in ed if {'12', '13'} & set(x['situations'])]; need(old, build)
    for x in xs: bad += [f'{x["id"]}: {t}' for t in wrong_steps(x)]
    return bad
def shows_group(x):
    """whether the All Call of the Digital Contact List shows as a group call at the end: an All Call with 16777215 in Contact/Talk Groups, and none of these on its line"""
    b = R.play(x['steps']); mine = [n for n, c in b.at[PEOPLE].items() if c.kind == 'All Call']; other = [n for n, c in b.at[TALK].items() if c.kind == 'All Call' and c.number == R.ALL]; return bool(mine and other) and not set(mine) & set(other)
def broken(steps, kind):
    """how many names and messages have a space where a picture would end without a sign"""
    q = [(e, r[2] if e == 'ContactTalkGroups' else r[NAMED.get(e, 1)], int(r[0])) for st in steps if st[0] == 'import' for e in (*NAMED, 'ContactTalkGroups', 'PrefabricatedSMS') for r in st[1].get(e, ())]; q += [(st[1], v, st[3]) for st in steps if st[0] in ('set', 'window') for l, v in st[4] if isinstance(v, str) and (l == LABELS.get(st[1]) or [st[1], l] in (['contact', 'Name'], ['sms', 'Content']))]
    texts = sorted({n for e, _, n in q if e in ('PrefabricatedSMS', 'sms')})[:3] if kind == 'random' else []; return sum(unbroken(e, t, kind != 'random' or e not in ('PrefabricatedSMS', 'sms') or n in texts) != t for e, t, n in q)
LINES_ONLY = {'5Tone Encode', '2Tone Encode', 'DTMF Encode', 'Radio ID List'}      # a channel has a mere number of a line of these, or the list is one that no step edits
def wrong_steps(x):
    """what the drawing script has to see to in each sample"""
    out = []; kind = x['id'].split('-')[-2]; b = R.Board(); opened = False; zones = None; top = 0; digital = lambda q: max((n for n, c in q.at[CHANNEL].items() if c.kind in ('D-Digital', 'D+A TX D') and n not in R.VFO), default=0); last_far = False; channels = R.NODES[CHANNEL][0]; last = {'Zone': ZONE}
    for i, st in enumerate(x['steps']):
        what = st[0]; node = st[1] if what in ('edit', 'keys', 'item', 'menu', 'far') else R.EXPORT.get(st[1]) if what == 'back' else None; before = b.copy(); b.step(st)
        if opened and (node in LINES_ONLY or what == 'import' or what in ('set', 'window') and st[1] in ('5tone', '2tone', 'dtmf', 'aes', 'arc4', 'code', 'radioid')): out.append(f'step {i} edits a list of which a channel has a number')
        if what == 'import':
            if 'DTMFEncode' in st[1]: out.append('codes of DTMF are imported')
            if any(r[3] in R.CALLS and 0 < int(r[1]) <= 10000 for r in st[1].get('ContactTalkGroups', [])): out.append('a contact has a number from 1 to 10000')
            if any(r[1] == R.ALL and r[3] != 'All Call' for r in st[1].get('ContactTalkGroups', [])) or sum(r[1] == R.ALL for r in st[1].get('ContactTalkGroups', [])) > 1: out.append('16777215 isn\'t at one All Call only')
            if any(len(r[1].split('.')[1].rstrip('0')) > 4 for r in st[1].get('AMAir', [])): out.append('a fifth decimal in AM Air')
            for e in ('Zone', 'ScanList', 'ReceiveGroupCallList', 'RoamingZone'):
                if any(not r[2] for r in st[1].get(e, [])): out.append(f'a record without members in {e}')
            for e, rs in st[1].items():
                if e in R.EXPORT and R.EXPORT[e] in (CHANNEL, TALK) and len({r[R.NODES[R.EXPORT[e]][2]] for r in rs}) != len(rs): out.append(f'a name twice in {e}')
        if node and node in R.LAST and st[-1] in ('Insert(Paste)', 'i') and R.LAST[node] in before.at[node]: out.append(f'step {i} inserts into a list with a filled last line')
        if last_far and node == CHANNEL: out.append('an edit of channels after the copy onto a far line')
        last_far = last_far or what == 'far'
        if node == TALK and st[-1] in ('delete', 'x') and not any(c.kind == 'Group Call' for c in b.at[TALK].values()): out.append('the last group call is taken out')
        if node == ZONE and not b.at[ZONE] and not (x['number'] == ALL_ZONES and '17' in x['situations']): out.append('the last zone is taken out')
        if what == 'set' and st[1] in ('contact', 'digital') and ['Call Type', 'All Call'] in st[4]:
            own, other = before.at[R.WINDOW[st[1]]], before.at[TALK]
            if any(c.kind == 'All Call' for c in own.values()): out.append('a second All Call by hand')
            if st[1] == 'digital' and any(c.kind == 'All Call' and c.number == R.ALL for n, c in other.items() if n != st[3]): out.append('an All Call by hand that becomes a group call')
        if what in ('set', 'window') and st[1] == 'channel':
            v = dict((l, w if isinstance(w, (str, bool)) else None) for l, w in st[4]); t = v.get('Channel Type')
            if what == 'set' and v.get('Reverse') and (t in ('D+A TX D', 'D-Digital') or v.get('Talk Around(Simplex)')): out.append('Reverse with something that closes the CPS')
            if what == 'set' and 'DMR MODE' in v and v['DMR MODE'] != 'Repeater' and (v['DMR MODE'] == 'DMO/simplex') != (v['Receive Frequency'] == v['Transmit Frequency']): out.append('a DMR MODE that the frequencies take back')
        if what == 'set' and st[2] == 'Power-on':
            v = dict(map(tuple, st[4])); there = [c for _, c in sorted(before.at[ZONE].items())]
            for side in 'AB':
                z, c = v.get(f'Startup Zone {side}'), v.get(f'Startup Channel {side}')
                if z and c and ['VFO', *there[z['at']].row[2].split('|')][c['at']] != c['is']: out.append('another Startup Channel than the one that is named')
        top = max(top, digital(b)); opened = opened or st == AGAIN
    if n := broken(x['steps'], kind): out.append(f'{n} texts with a space where a picture would end without a sign')
    if b.lost: out.append(f'{len(b.lost)} records pushed behind the last line')
    if digital(b) < top: out.append('a report channel can stand behind every digital channel that is left')
    d = b.at[PEOPLE]; calls = [n for n, c in d.items() if c.kind == 'All Call']
    if kind == 'edited':
        if not calls or any(n > 40 or n - 1 in d for n in calls): out.append('no All Call behind a missing line in the Digital Contact List')
        if {(c.row[9]) for c in d.values() if c.row and c.kind == 'Group Call'} < {'Ring', 'Online Alert'}: out.append('an alert with a group call is missing')
        want = P.named(dict(steps=[dict(step=st) for st in x['steps']]), exported(x))
        if len(want) > 20: out.append(f'{len(want)} channels name an edited record')
    if kind == 'long':
        q = next(st[1] for st in x['steps'] if st[0] == 'long'); c = [n for n, t, _ in q['first'] if t == 'All Call']
        if len(c) != 1 or c[0] > 40 or c[0] - 1 not in q['out'] or any(st[0] == 'long-line' and st[1] in (c[0] - 1, c[0]) for st in x['steps']): out.append('no All Call behind a missing line among the first 40')
    if kind == 'random':
        new = [st for st in x['steps'] if st[0] == 'set' and st[1] == 'channel' and st[3] not in R.VFO]
        if len(new) < 4 or sum(any(l == 'Radio ID' for l, _ in st[4]) for st in new) > len(new) - 2 or any(not any(l == 'DMR MODE' for l, _ in st[4]) for st in new): out.append('not four channels by hand with a DMR MODE, two of them without Radio ID')
    if sets_vfo(kind, x['number']) != all(any(st[:4] == ['set', 'channel', '', r] for st in x['steps']) for r in R.VFO): out.append('VFO A and VFO B')
    return out
# ---- nothing of an earlier sample
def words(q):
    """every text and number in some steps, also the members of a list one by one"""
    out = set(); todo = [q]
    while todo:
        q = todo.pop()
        if isinstance(q, str): out.add(q); out.update(q.split('|') if '|' in q else ())
        elif isinstance(q, dict): todo += q.values()
        elif isinstance(q, (list, tuple)): todo += q
    return out
OLDER = ('open', 'held', 'held2', 'tick', 'trial', 'long', 'longtry', 'held3', 'rehearsal3', 'thirdtry', 'wanted3', 'wanted3try'); LISTS = ('asked4', 'asked5', 'allcall', 'zonebox')
def earlier(name):
    """every sample that there was before this round or set, the rounds before it among them"""
    out = [x for k in OLDER for x in S.samples(k)] + [x for m in LISTS for x in importlib.import_module('anytone-rdt-d578uv-' + m).samples()]; rounds = sorted(int(m[1]) for f in os.listdir(HERE) if (m := re.fullmatch(r'anytone-rdt-d578uv-rehearsal4-(\d+)\.py', f)))
    for k in rounds: out += samples(f'rehearsal4-{k}') if name == 'held-back-4' or k < int(name.split('-')[-1]) else []
    if os.path.exists(f'{HERE}/anytone-rdt-d578uv-reserve-4.py'): out += importlib.import_module('anytone-rdt-d578uv-reserve-4').samples()
    return out
def marks(steps): return {t for t in words([st[1:] for st in steps if st[0] not in ('long', 'again')]) if re.search('[A-Za-z]', t) and len(t) > 3 or re.fullmatch(r'\d{6,}', t)}
def constants(): return words([K.CHOICES, S.COLUMNS, G.HEAD, list(map(list, S.V.fields())), list(R.NODES), list(R.NODES.values()), A.K.CHOICES, ['Insert(Paste)', 'Move Up', 'Move Down', 'Copy', 'delete', 'ctrl', 'DMR ID', R.ALL, 'Extend Encryption', 'None'], list(S.BASES.values()), G.aprs(), ['hotkey', 'talker_alias', 'All Checked', 'soft', 'keys', 'quick', '2tone-decode', 'Person Call', 'Hot Text', 'Call Tip', 'Normal Encryption']])
def rows_of(spec): return {hash(tuple(r[1:])) for r in long_lines(spec)}
FORM = re.compile(r'(ZZ|Q[A-Z])\dZZ[A-Z]|D[0-7]{3}[NI]|\d{1,3}\.\d+( MHz)?')
def taken(x, there): return {t for t in marks(x['steps']) & there if not FORM.fullmatch(t)}
def shared(xs, older):
    """how many texts and numbers of these samples an earlier one has, by sample; a callsign of the made-up form can come twice"""
    there = set().union(*(marks(x['steps']) for x in older)) - constants(); return {x['id']: len(q) for x in xs if (q := taken(x, there))}
def shared_long(xs, older):
    """the same for the lines of the long lists: a whole line, and a number entered by hand that its own list has already"""
    specs = lambda ys: [(x, st[1]) for x in ys for st in x['steps'] if st[0] == 'long']; there = set(); out = {}
    for _, q in specs(older): there |= rows_of(q)
    for x, q in specs(xs):
        own = rows_of(q); n = len(own & there); there |= own; have = {r[1] for r in long_lines(q)}; n += sum(v in have for st in x['steps'] if st[0] == 'long-line' and st[2] != 'delete' for l, v in st[2] if l == 'TG/DMR ID')
        if n: out[x['id']] = n
    return out
def later(seed, longs, older):
    """{(kind, number): which seed}, for the file with the seeds: each sample that has a text or number of an older one, or something that the plan doesn't want, takes a later seed. seed(kind, number, which) gives the seed"""
    no = constants(); there = set().union(*(marks(x['steps']) for x in older)) - no; out = {}
    for kind, ns in (('random', RANDOM), ('edited', EDITED), ('long', range(1, len(longs) + 1))):
        for n in ns:
            for k in range(1, 100):
                steps, situations = one(kind, n, seed(kind, n, k), longs); x = dict(id=f'later-{kind}-{n:02}', steps=[S.ready(st) for st in steps], situations=situations, number=n)
                if not taken(x, there) and not wrong_steps(x): break
            else: raise ValueError(f'{kind}, {n}: no seed')
            if k > 1: out[kind, n] = k
    return out
def main(argv):
    if len(argv) != 3 or argv[1] not in ('situations', 'apart'): print(__doc__); return 2
    try: xs = samples(argv[2])
    except (ValueError, ImportError) as e: print(f'stopped: {type(e).__name__}: {e}'); return 2
    bad = wrong(xs) if argv[1] == 'situations' else [f'{k}: {n} texts or numbers of an earlier sample' for f in (shared, shared_long) for k, n in f(xs, earlier(argv[2])).items()]
    print('\n'.join(bad) or f'{len(xs)} samples: nothing is wrong'); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main(sys.argv))
