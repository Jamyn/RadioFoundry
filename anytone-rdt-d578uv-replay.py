# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The steps of a sample, played through on lists of lines: which record is on which line afterwards. It knows nothing of the CPS but what the notes and the tables of plan 4 say of its lists.
fourth.py counts the situations with it, and first-pictures.py finds the records that were entered or changed by hand. It loads nothing besides itself."""
import collections
NODES = {'Channel': ('channel', 'Channel', 1), 'Contact/Talk Groups': ('contact', 'ContactTalkGroups', 2), 'Zone': ('zone', 'Zone', 1), 'Scan List': ('scan', 'ScanList', 1), 'Receive Group Call List': ('group', 'ReceiveGroupCallList', 1), 'Roaming Channel': ('roamch', 'RoamingChannel', 5), 'Roaming Zone': ('roamzone', 'RoamingZone', 1),
    'FM': ('fm', 'FM', 1), 'AM Air': ('am', 'AMAir', 3), 'Prefabricated SMS': ('sms', 'PrefabricatedSMS', 1), 'State Information': ('state', 'HotKey_State', 1), 'Digital Contact List 1': ('digital', 'DigitalContactList', 3), 'Radio ID List': ('radioid', 'RadioIDList', 2), 'Analog Address Book': ('book', 'AnalogAddressBook', 2), 'Auto Repeater Offset Frequencys': ('offset', 'AutoRepeaterOffsetFrequencys', 1),
    '5Tone Encode': ('5tone', '5ToneEncode', 4), '2Tone Encode': ('2tone', '2ToneEncode', 3), 'DTMF Encode': ('dtmf', 'DTMFEncode', 1)}      # how the tree of the CPS calls a list: its window, its export, and the column of the name there. The last three and the texts of State Information are tables inside windows
WINDOW = {w: n for n, (w, _, _) in NODES.items() if w not in ('5tone', '2tone', 'dtmf', 'state')}; EXPORT = {e: n for n, (_, e, _) in NODES.items()}; LAST = {'Channel': 4000, 'Contact/Talk Groups': 10000}; END = {'Channel': 4002}; VFO = (4001, 4002)
NAME = {'channel': 'Channel Name', 'contact': 'Name', 'digital': 'Name', 'zone': 'Zone Name', 'scan': 'Scan List Name', 'group': 'Receive Group Name', 'roamzone': 'Roaming Zone Name', 'roamch': 'Name', 'am': 'Name', 'radioid': 'Radio ID Name', 'sms': 'Content', 'book': 'Name'}
CALLS = ('Private Call', 'Group Call', 'All Call'); ALL = '16777215'                       # the choices of Call Type by their places, and the number that an All Call gets in its window
KIND = {'Channel': 'Channel Type', 'Contact/Talk Groups': 'Call Type', 'Digital Contact List 1': 'Call Type'}; COLUMN = {'Channel': 4, 'Contact/Talk Groups': 3, 'Digital Contact List 1': 8}; NUMBER = {'Contact/Talk Groups': 1, 'Digital Contact List 1': 1}
Rec = collections.namedtuple('Rec', 'id name kind number hand row')      # hand: entered or changed by hand; row: the line of the import that it came from, or none
class Board:
    def __init__(s): s.at = {n: {} for n in NODES}; s.clip = {}; s.n = 0; s.first = {}; s.pointers = {}; s.lost = []; s.long = False
    def copy(s): b = Board.__new__(Board); b.at = {n: dict(q) for n, q in s.at.items()}; b.clip, b.n, b.first, b.pointers, b.lost, b.long = dict(s.clip), s.n, dict(s.first), {k: list(v) for k, v in s.pointers.items()}, list(s.lost), s.long; return b
    def new(s, **k): s.n += 1; return Rec(**{**dict(id=s.n, name='', kind='', number='', hand=False, row=None), **k})
    def line(s, node, id): return next((n for n, r in s.at[node].items() if r.id == id), None)
    def named(s, node, name): return sorted(n for n, r in s.at[node].items() if r.name == name)
    def point(s, key, node, line, follows):
        """a box that names a line of a list: when a line is inserted, one that follows stays with its record, another one with the number of the line. Neither goes along with a record that is moved by one"""
        s.pointers[key] = [node, line, follows]
    def who(s, key): node, line, _ = s.pointers[key]; return s.at[node].get(line) if line else None      # the record that the box names now, or none
    def copied(s, node, r):
        """a copy of a channel gets a number behind its name, the first one that no other channel has"""
        there = {q.name for q in s.at[node].values()}; return r.name if node != 'Channel' else next(t for t in (f'{r.name}{i}' for i in range(1, 9999)) if t not in there)
    def edited(s, node, line): s.first[node] = min(line, s.first.get(node, line))
    def gone(s, node, line):
        r = s.at[node].pop(line, None); s.edited(node, line)
        for p in s.pointers.values():
            if p[0] == node and p[1] == line: p[1] = None
        return r
    def insert(s, node, line):
        q = s.at[node]; r = s.clip.get(node)
        if r is None: return
        s.at[node] = {n + (n >= line): v for n, v in q.items()}; over = [n for n in s.at[node] if n > LAST[node]]; s.lost += [(node, s.at[node].pop(n)) for n in over]; s.n += 1; s.at[node][line] = r._replace(id=s.n, hand=True, name=s.copied(node, r)); s.edited(node, line)
        for p in s.pointers.values():
            if p[0] == node and p[1] and p[2] and p[1] >= line: p[1] += 1
    def swap(s, node, a, b):
        q = s.at[node]; u, v = q.pop(a, None), q.pop(b, None); s.edited(node, min(a, b)); q.update({n: t._replace(hand=True) if t is u or u is None else t for n, t in ((a, v), (b, u)) if t})
    def paste(s, node, line):
        r = s.clip.get(node)
        if r is None: return
        if line > LAST.get(node, 10 ** 6): s.lost.append((node, r))
        elif line in s.at[node]: s.gone(node, line)
        s.n += r.hand != 'cut'; number = str(line) if node in NUMBER and r.hand != 'cut' else r.number; s.at[node][line] = r._replace(id=r.id if r.hand == 'cut' else s.n, hand=True, number=number, name=r.name if r.hand == 'cut' else s.copied(node, r)); s.edited(node, line)
    def key(s, node, line, *k):
        k = tuple(k)
        if k == ('delete',): s.gone(node, line)
        elif k in (('ctrl', 'c'), ('ctrl', 'x')):
            r = s.at[node].get(line)
            if r: s.clip[node] = r._replace(hand='cut' if k[1] == 'x' else True)
            if r and k[1] == 'x': s.gone(node, line)
        elif k == ('ctrl', 'v'): s.paste(node, line)
        elif k == ('ctrl', 'i'): s.insert(node, line)
        elif k == ('ctrl', 'u'): s.swap(node, line, line - 1) if line > 1 else None
        elif k == ('ctrl', 'd'): s.swap(node, line, line + 1) if line in s.at[node] else s.swap(node, line + 1, line)
        else: raise ValueError(f'nobody has seen {k}')
    def window(s, name, tab, row, values):
        node = WINDOW.get(name)
        if not node or name == 'channel' and row in VFO: return
        r = s.at[node].get(row) or s.new(); v = {q[0]: q[1] for q in values if isinstance(q[1], (str, list))}; kind = v.get(KIND.get(node)); kind = CALLS[kind[0]] if isinstance(kind, list) and name in ('contact', 'digital') else kind if isinstance(kind, str) else r.kind
        number = ALL if kind == 'All Call' and r.kind != 'All Call' else v.get('TG/DMR ID', r.number); title = v.get(NAME.get(name)); s.at[node][row] = r._replace(name=title if isinstance(title, str) else r.name, kind=kind, number=number, hand=True)
    def lists(s, data):
        for e, rows in data.items():
            if e in EXPORT: node = EXPORT[e]; i = NODES[node][2]; s.at[node] = {int(r[0]): s.new(name=r[i], kind=r[COLUMN[node]] if node in COLUMN else '', number=r[1] if node in NUMBER else '', row=r) for r in ([[str(i), *r[1:]] for i, r in enumerate(rows, 1)] if e == 'AMAir' else rows)}      # the import closes up the lines of AM Air
    def step(s, st):
        what, *a = st
        if what == 'import': s.lists(a[0])
        elif what in ('window', 'set'): s.window(*a[:4])
        elif what in ('edit', 'keys'): s.key(*a)
        elif what in ('item', 'menu'): node, line, name = a; s.key(node, line, *{'Copy': ('ctrl', 'c'), 'Insert(Paste)': ('ctrl', 'i'), 'Move Up': ('ctrl', 'u'), 'Move Down': ('ctrl', 'd')}[name])
        elif what == 'far': node, up, *k = a; s.key(node, END.get(node, LAST[node]) - up, *k)
        elif what == 'back': node = EXPORT[a[0]]; [s.gone(node, n) for n in a[1]]
        elif what == 'rows' and a[0] == 'state':
            for line, cells in a[1]: node = 'State Information'; s.edited(node, line); s.at[node].pop(line, None) if not cells['text'] else s.at[node].__setitem__(line, s.new(name=cells['text'], hand=True))
        elif what == 'long': s.long = True; s.at['Digital Contact List 1'] = {}
        return s
def play(steps, taken=None):
    """the lists after these steps; taken: whether the CPS took each of them"""
    b = Board()
    for i, st in enumerate(steps):
        if taken is None or taken[i]: b.step(st)
    return b
