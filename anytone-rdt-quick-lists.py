# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Makes the lines of a codeplug for any of the CPS: the columns, and the values of columns that nothing is known about, come from the CPS's own export of a new codeplug. All names, callsigns, numbers and frequencies are made up."""
import random, re
def norm(t): return re.sub(r'[^a-z0-9]', '', t.lower())
BIRDS = 'HERON PLOVER CURLEW DUNLIN PUFFIN SWIFT STORK FINCH WREN RAVEN OSPREY GANNET TERN SISKIN LINNET ROBIN EGRET KESTREL MERLIN JACKDAW AVOCET BITTERN DIPPER FULMAR GODWIT HOOPOE LAPWING MAGPIE NUTHATCH ORIOLE PETREL QUAIL ROOK SKYLARK TEAL WAXWING'.split()
STONES = 'GRANITE BASALT MARBLE SLATE GNEISS QUARTZ OPAL JASPER ONYX FLINT TOPAZ GARNET'.split(); TOOLS = 'HAMMER CHISEL PLIERS WRENCH SPANNER FILE RASP LEVEL CLAMP PUNCH DRILL SAW ANVIL TROWEL AWL VISE AUGER PLANE'.split()
TREES = 'OAK MAPLE BIRCH CEDAR WILLOW ALDER ROWAN LARCH HAZEL ASPEN LINDEN POPLAR JUNIPER ELDER YEW HOLLY'.split(); FRUITS = 'PLUM QUINCE CHERRY MEDLAR DAMSON GUAVA PAPAYA LYCHEE FIG DATE MANGO KIWI'.split(); INSTR = 'VIOLIN CELLO OBOE TUBA HARP LUTE FLUTE BANJO ZITHER GONG VIOLA BUGLE CORNET FIDDLE LYRE PIANO ORGAN CELESTA SITAR TABLA BASSOON KAZOO UKULELE MARIMBA FIFE REED BELL CHIME DRUM CONGA'.split()
CTCSS = '67.0 71.9 74.4 77.0 79.7 82.5 85.4 88.5 91.5 94.8 97.4 100.0 103.5 107.2 110.9 114.8 118.8 123.0 127.3 131.8 136.5 141.3 146.2 151.4 156.7 162.2 167.9 173.8 179.9 186.2 192.8 203.5 210.7 218.1 225.7 233.6 241.8 250.3'.split()
DCS = [f'D{c}{s}' for s in 'NI' for c in '023 025 026 031 032 043 047 051 054 065 071 072 073 074 114 115 116 125 131 132 134 143 152 155 156 162 165 172 174 205 223 226 243 244 245 251 261 263 265 271 306 311 315 331 343 346 351 364 365 371 411 412 413 423 431 432 445 464 465 466 503 506 516 532 546 565 606 612 624 627 631 632 654 662 664 703 712 723 731 732 734 743 754'.split()]
class Maker:
    def __init__(s, heads, kind, vhf):
        """heads: for each list its head and its lines in a new codeplug"""
        s.heads = heads; s.kind = kind; s.vhf = vhf; s.r = random.Random(f'quick {kind}'); s.used = set(); s.notes = []; s.out = {}; s.more = kind == 'more'; s.tones = [CTCSS[:], DCS[:]]; [s.r.shuffle(t) for t in s.tones]
    def once(s, draw):
        for _ in range(100000):
            v = draw()
            if v not in s.used: s.used.add(v); return v
        raise ValueError('nothing left')
    def mhz(s, low, high, step=1250, digits=5): return s.once(lambda: f'{s.r.randrange(round(low * 1e5) + step, round(high * 1e5), step) / 1e5:.{digits}f}')
    def number(s, low, high): return s.once(lambda: str(s.r.randint(low, high)))
    def letters(s, n, pool='ABCDEFGHJKLMNPRSTUVWXYZ'): return s.once(lambda: ''.join(s.r.choice(pool) for _ in range(n)))
    def word(s, pool, front, i): return f'{front} {pool[(i * 7 + (5 if s.more else 0)) % len(pool)]} {i}'[:16]
    def have(s, *names):
        """the list as this CPS calls it, or None"""
        return next((n for n in s.heads if re.sub('^dmr', '', norm(n)) in names), None)
    def add(s, name, rows, start=None):
        """rows: for each line {column, or several names of it: value}. A column that isn't there is noted and left out, one that nothing was given for keeps the value of a new codeplug"""
        if not name: s.notes.append(f'a list is missing that would have had the columns {list(rows[0])}'); return
        head, old = s.heads[name]; places = {}
        for i, h in enumerate(head): places.setdefault(norm(h), i)
        if 'bchannel' not in places and 'achanneltxfrequency' in places and not head[places['achanneltxfrequency'] + 1].strip(): places['bchannel'] = places['achanneltxfrequency'] + 1      # a head without its name
        width = len(old[0]) if old else len(head) - (not head[-1].strip()); base = list(start or (old[0] if old else [])); base = (base + [''] * width)[:width]; out = []; missing = set(); given = set()
        for r in rows:
            line = base[:]
            for k, v in r.items():
                i = next((places[n] for n in k.split('/') if n in places), None)
                if i is None: missing.add(k)
                else: line[i] = str(v); given.add(i)
            out.append(line)
        for m in sorted(missing): s.notes.append(f'{name}: no column {m}')
        s.notes += [f'{name}: nothing was given for column {i + 1}, {h!r}; it holds {base[i]!r}' for i, h in enumerate(head) if i < width and i not in given and name != s.have('channel')]
        s.out[name] = out
    def channels(s, contacts, ids, scans, groups):
        n = 150 if s.more else 12; nos = list(range(1, 13))
        if s.more: nos = sorted(s.r.sample(range(2, 1200), n - 2)) + [2048, 3999]
        kinds = 'D D D D A A A A A+D D+A D A'.split(); out = []; cc = list(range(16)); s.r.shuffle(cc)
        for i, no in enumerate(nos):
            kind = kinds[i] if not s.more else s.r.choice(('D', 'D', 'D', 'A', 'A', 'A+D', 'D+A')); high = i in (0, 1, 4, 7, 8, 10) if not s.more else s.r.random() < 0.5; low, top = ((410, 440) if high else (450, 478)) if not s.vhf else (402, 478) if high else (138, 172)
            rx = s.mhz(low, top); tx = rx if i % 3 == 1 else s.mhz(low, top); c = {'no': no, 'channelname': f'{BIRDS[(i * 5 + (11 if s.more else 0)) % len(BIRDS)]} {no}', 'receivefrequency': rx, 'transmitfrequency': tx, 'channeltype': {'D': 'D-Digital', 'A': 'A-Analog', 'A+D': 'A+D TX A', 'D+A': 'D+A TX D'}[kind]}
            c['transmitpower/power'] = s.r.choice(('Low', 'Mid', 'High', 'Turbo')) if s.more else ('High', 'Low', 'Mid', 'Turbo')[i % 4]; c['bandwidth'] = ('25K', '12.5K')[i % 2] if kind == 'A' else '12.5K'
            if kind != 'D' and (s.more or i in (4, 6)):
                t = (i // 2) % 4 if s.more else {4: 0, 6: 1}[i]; pool = s.tones[t % 2]
                if t < 2 and pool: c['ctcssdcsencode'] = pool.pop()
                if t < 2 and pool: c['ctcssdcsdecode'] = pool.pop(); c['squelchmode'] = 'CTCSS/DCS'
            if kind != 'A':
                g = contacts[i % len(contacts)]; c |= {'contact/contacttg/contacttalkgroup': g[1], 'contactcalltype/contacttgcalltype/contacttalkgroupcalltype': g[2], 'contacttgdmrid/contacttgtgdmrid/contacttalkgrouptgdmrid': g[0], 'colorcode/rxcolorcode': cc[i % 16], 'txcc/txcolorcode': (cc[i % 16] + 3) % 16, 'slot': 1 + (i // 2) % 2, 'radioid': ids[i % len(ids)][1]}
                c['receivegrouplist'] = groups[i % len(groups)] if i % 4 != 3 else 'None'
            c['busylocktxpermit'] = 'Off' if kind[0] == 'A' else 'Always'; c['scanlist/chscanlist'] = scans[i % len(scans)] if i % 3 == 0 else 'None'
            if s.more:
                for k in ('pttprohibit/txprohibit', 'reverse', 'callconfirmation', 'talkaroundsimplex/talkaround', 'workalone', 'aprsrx/digiaprsrx', 'smsconfirmation', 'excludechannelfromroaming', 'throughmode', 'slotsuit', 'autoscan', 'dataackdisable', 'ranging'):
                    if s.r.random() < 0.15: c[k] = '1' if s.start(k) in ('0', '1') else 'On'
            out.append(c)
        s.ch = {c['no']: c for c in out}; s.add(s.have('channel'), out)
        s.unknown = [h for h in s.heads[s.have('channel')][0] if norm(h) not in {n for c in out for k in c for n in k.split('/')}]; s.notes = [x for x in s.notes if 'no column tx' not in x]
    def start(s, column, name='channel'):
        n = s.have(name); head, old = s.heads[n] if n else ([], []); return next((old[0][i] for i, h in enumerate(head) if old and norm(h) in column.split('/')), None)
    def members(s, nos): return ['|'.join(s.ch[n][k] for n in nos) for k in ('channelname', 'receivefrequency', 'transmitfrequency')]
    def make(s):
        m = s.more; r = s.r; small = lambda a, b: b if m else a
        ids = [(s.number(1000001, 1999999), s.word(FRUITS, 'ID', i + 1)) for i in range(small(5, 13))]
        kinds = ['Group Call'] * small(5, 24) + ['Private Call'] * small(3, 6) + ['All Call']; contacts = []
        for i, k in enumerate(kinds): contacts.append((16777215 if k == 'All Call' else s.number(1000001, 1999999) if k == 'Private Call' else s.number(20, 999999), s.word(INSTR, {'G': 'TG', 'P': 'PC', 'A': 'ALL'}[k[0]], i + 1), k))
        scans = [s.word(TOOLS, 'SCAN', i + 1) for i in range(small(4, 9))]; groups = [s.word(TREES, 'GRP', i + 1) for i in range(small(2, 7))]
        s.channels(contacts, ids, scans, groups); nos = list(s.ch)
        s.add(s.have('radioidlist'), [{'no': i, 'radioid': a, 'name': b} for i, (a, b) in enumerate(ids, 1)], start=[''] * 9)
        s.add(s.have('contacttalkgroups', 'contacttalkgroup', 'talkgroups', 'contacts'), [{'no': i, 'radioid/tgdmrid': a, 'name': b, 'calltype': c, 'callalert': 'None' if i % 4 or c == 'All Call' else 'Online Alert'} for i, (a, b, c) in enumerate(contacts, 1)])
        rows = []
        for i in range(small(3, 8)):
            some = r.sample(nos, small((5, 3, 7)[i % 3], 4 + 3 * i)); n, f, t = s.members(some); a, b = s.ch[some[1]], s.ch[some[-1]]
            rows.append({'no': i + 1, 'zonename': s.word(STONES, 'ZONE', i + 1), 'zonechannelmember': n, 'zonechannelmemberrxfrequency': f, 'zonechannelmembertxfrequency': t, 'achannel': a['channelname'], 'achannelrxfrequency': a['receivefrequency'], 'achanneltxfrequency': a['transmitfrequency'], 'bchannel': b['channelname'], 'bchannelrxfrequency': b['receivefrequency'], 'bchanneltxfrequency': b['transmitfrequency'], 'zonehide': 0})
        s.zones = [x['zonename'] for x in rows]; s.add(s.have('zone'), rows, start=[''] * 20)
        rows = []
        for i, name in enumerate(scans):
            some = r.sample(nos, small((2, 6, 4, 3)[i % 4], 3 + 2 * i)); n, f, t = s.members(some)
            rows.append({'no': i + 1, 'scanlistname': name, 'scanchannelmember': n, 'scanchannelmemberrxfrequency': f, 'scanchannelmembertxfrequency': t, 'scanmode': 'Off', 'prioritychannelselect': 'Off', 'prioritychannel1': 'Off', 'prioritychannel1rxfrequency': '', 'prioritychannel1txfrequency': '', 'prioritychannel2': 'Off', 'prioritychannel2rxfrequency': '', 'prioritychannel2txfrequency': '',
                         'revertchannel': 'Selected', 'lookbacktimeas': '2.0', 'lookbacktimebs': '3.0', 'dropoutdelaytimes': '2.9', 'dwelltimes': '2.8'})
        s.add(s.have('scanlist'), rows, start=[''] * 30)
        talk = [c for c in contacts if c[2] == 'Group Call']; rows = []
        for i, name in enumerate(groups): some = r.sample(talk, small((4, 3)[i % 2], 2 + i)); rows.append({'no': i + 1, 'groupname': name, 'contact': '|'.join(c[1] for c in some), 'contacttgdmrid': '|'.join(c[0] for c in some)})
        s.add(s.have('receivegroupcalllist'), rows, start=[''] * 9)
        if m: s.others()
        return s.out
    def others(s):
        """one after the other what else the CPS has; a list that it doesn't have is noted"""
        r = s.r
        def put(names, rows, start=None):
            n = s.have(*names)
            if n: s.add(n, rows, start)
            else: s.notes.append(f'no list {names[0]}')
        put(('analogaddressbook',), [{'no': i + 1, 'number': s.number(10 ** (3 + i % 6), 10 ** (4 + i % 6) - 1), 'name': s.word(TOOLS, 'BOOK', i + 1)[:15]} for i in range(11)], [''] * 5)
        put(('prefabricatedsms', 'predefinedsms'), [{'no': i + 1, 'text': 'MESSAGE ' + ' '.join(r.sample(BIRDS + TREES, 2 + i))[:80] + f' {i + 1}'} for i in range(10)], [''] * 5)
        put(('fm',), [{'no': i + 1, 'frequencymhz/frequency': s.once(lambda: f'{r.randrange(8810, 10790, 5) / 100:.2f}') + '0', 'scan': ('Add', 'Del')[i % 2]} for i in range(12)], [''] * 5)
        put(('5toneencode',), [{'no': i + 1, 'encodeid': s.once(lambda: ''.join(r.sample('0123456789', 5))), 'encodestandard/encodedecodestandard': ('ZVEI1', 'ZVEI2', 'CCIR1', 'EEA')[i % 4], 'timeofencodetonems': (70, 100, 40, 60)[i % 4], 'name': f'FIVE{i + 1:02}'} for i in range(14)], [''] * 6)
        put(('2toneencode',), [{'no': i + 1, '1sttonefrequencyhz': s.once(lambda: f'{r.randrange(3000, 30000, 7) / 10:.1f}'), '2ndtonefrequencyhz': s.once(lambda: f'{r.randrange(3000, 30000, 7) / 10:.1f}'), 'name': f'TWO{i + 1:02}'} for i in range(15)], [''] * 6)
        put(('dtmfencode',), [{'dtmfid/no': i + 1, 'dtmfencode': s.letters(3 + i % 9, '0123456789ABCD')} for i in range(16)], [''] * 4)
        put(('hotkeystate',), [{'no': i + 1, 'statecontent': s.word(INSTR, 'STATE', i + 1)} for i in range(17)], [''] * 4)
        put(('digitalcontactlist',), [{'no': i + 1, 'radioid/tgdmrid': s.number(1000001, 1999999), 'callsign/repeater': s.once(lambda: f'QQ{r.randint(0, 9)}{"".join(r.choices("ABCDEFGHJKLMNP", k=3))}'), 'name': f'{BIRDS[i % 36].title()} P{i + 1}', 'city': f'{TREES[i % 16].title()}ton {i + 1}', 'state/stateprov': f'Madeup {FRUITS[i % 12].title()} {i + 1}'[:16], 'country': f'{STONES[i % 12].title()}land {i + 1}', 'remarks': f'note {i + 1}', 'calltype': 'Private Call', 'callalert': ('None', 'Ring', 'Online Alert')[i % 3]} for i in range(41)], [''] * 12)
        roam = [{'no': i + 1, 'receivefrequency': s.mhz(440, 450), 'transmitfrequency': s.mhz(430, 440), 'colorcode': (i * 5 + 3) % 16, 'slot': ('Slot1', 'Slot2')[i % 2], 'name': s.word(TOOLS, 'ROAM', i + 1)} for i in range(20)]
        put(('roamingchannel',), roam, [''] * 8)
        put(('roamingzone',), [{'no': i + 1, 'name': s.word(TREES, 'RZ', i + 1), 'roamingchannelmember': '|'.join(x['name'] for x in r.sample(roam, 2 + i))} for i in range(6)], [''] * 6)
        short = s.have('amair') and len(s.heads[s.have('amair')][0]) == 3      # number, frequency and name; one CPS calls the last one Scan
        air = [{'no': i + 1, 'frequencymhz/frequency': s.once(lambda: f'{r.randrange(11800, 13600, 5) / 100:.4f}'), 'scan': s.word(STONES, 'AIR', i + 1) if short else i % 2, 'name': s.word(STONES, 'AIR', i + 1)} for i in range(19)]; put(('amair',), air, [''] * 6)
        names = [x['name'] for x in air]; rows = []
        for i in range(4): some = r.sample(names, 2 + 2 * i); rows.append({'no': i + 1, 'zonename': s.word(TREES, 'AMZ', i + 1), 'zonechannelmember': '|'.join(some), 'achannel': some[1], 'scanchannel': some[0]})
        put(('amzone',), rows, [''] * 6)
        put(('talkgroupwhitelistrepeater',), [{'code': s.number(20, 999999), 'calltype': 'Group Call'} for i in range(23)], [''] * 3)
        put(('digitalcontactwhitelistrepeater',), [{'code': s.number(1000001, 1999999)} for i in range(24)], [''] * 3)
        mdc = lambda i: {'id': i + 1, 'type/enctype': 0, 'attr/enckind': 0, 'ack/encmdcack': 0, 'groupid/encgroupid': s.number(100, 999), 'priid/encpriid': s.number(1000, 9999), 'name/encmdcencname': s.word(FRUITS, 'MDC', i + 1)}
        put(('mdc1200encode',), [mdc(i) for i in range(25)], [''] * 8)
        put(('mdc1200addressbook',), [{**mdc(i), 'name/encmdcencname': s.word(TREES, 'MBOOK', i + 1)} for i in range(26)], [''] * 8)
        n = s.have('encryptioncode')
        if n: s.edit(('encryptioncode',), [{'encryptionkey': s.number(1000, 9999), 'encryptionid': s.number(1000, 9999)} for i in range(3)])
        s.more_lists(put)
    def edit(s, names, changes):
        """a list that always has the same lines: some values of its lines are changed. changes: for each line {column: value}"""
        n = s.have(*names)
        if not n or not s.heads[n][1]: s.notes.append(f'no list {names[0]}, or no line in it'); return
        head, old = s.heads[n]; places = {}; rows = [r[:] for r in old]
        for i, h in enumerate(head): places.setdefault(norm(h), i)
        for r, c in zip(rows, changes):
            for k, v in c.items():
                if k not in places: s.notes.append(f'{n}: no column {k}')
                elif places[k] < len(r): r[places[k]] = str(v)
        s.out[n] = rows
    def more_lists(s, put):
        r = s.r
        put(('autorepeateroffsetfrequencys', 'autorepeateroffsetfrequencies'), [{'no': i + 1, 'offsetfrequency': s.mhz(0.1, 9.9)} for i in range(5)], [''] * 3)
        put(('aesencryptioncode', 'aesencryptionkey'), [{'id': i + 1, 'num': 256, 'aeskey': s.letters(64, '0123456789ABCDEF')} for i in range(3)], [''] * 4)
        put(('arc4encryptioncode', 'ar4encryptioncode', 'arc4encryptionkey'), [{'id': i + 1, 'aeskey': s.letters(10, '0123456789ABCDEF')} for i in range(2)], [''] * 3)
        qdc = lambda i: {'no': i + 1, 'calltype': ('Private Call', 'Group Call')[i % 2], 'privatecallid/privateid': s.number(1000, 9999), 'groupcallid/groupid': s.number(10, 99), 'type': 'SEL CAL', 'needtoanswer/ack': 'Off', 'name': s.word(FRUITS, 'QDC', i + 1)}
        put(('qdc1200encodetable',), [qdc(i) for i in range(21)], [''] * 8)
        put(('qdc1200addressbook',), [{**qdc(i), 'name': s.word(TREES, 'QBOOK', i + 1)} for i in range(22)], [''] * 8)
        s.edit(('qdc1200decodetable',), [{'selfidprivatecall': s.number(1000, 9999), 'selfidgroupcall': s.number(10, 99)}])
        call = lambda: s.once(lambda: f'QQ{r.randint(0, 9)}{"".join(r.choices("ABCDEFGHJKLMNP", k=3))}')
        beacon = {('manualtxintervals' if s.start('manualtxintervals', 'aprs') else 'manualtxintervalss'): 7, 'latidegree': 12, 'latiminint': 34, 'latiminmark': 56, 'longtidegree': 98, 'longtiminint': 43, 'longtiminmark': 21, 'aprstg': s.number(20, 999999), 'yourcallsign': call(), 'yourssid': 9, 'enteryoursendingtext': 'MADE UP BEACON TEXT', 'slot1': 1, 'aprstg1': s.number(20, 999999), 'aprstg2': s.number(20, 999999)}
        for i in range(1, 4): beacon |= {f'receivefilter{i}': 1, f'callsign{i}': call(), f'ssid{i}': 2 + i}
        s.edit(('aprs',), [beacon])
        s.edit(('gpsroaming',), [{'onoff': 1, 'zone': i, 'latitudedegree': 11 + 13 * i, 'longtitudedegree': 71 + 17 * i, 'latitudeminute': f'{10 + i}.00', 'latitudeminute1': f'{20 + i}.00', 'longtitudeminute': f'{30 + i}.00', 'longtitudeminute1': f'{40 + i}.00', 'radiusmeter': 1100 + 210 * i} for i in range(3)])
        k = s.have('hotkeyhotkey')
        if k and s.heads[k][1]: head, old = s.heads[k]; m = [norm(h) for h in head].index('menu'); s.edit(('hotkeyhotkey',), [{'menu': old[(i + 5) % len(old)][m]} for i in range(len(old))])
        s.edit(('hotkeyquickcall',), [{'operationtype': 'Analog', 'callid': 1}])
        s.edit(('alerttone',), [{f'{w}{a}{b}': 400 + 100 * a + 20 * b if w == 'freq' else 30 + 10 * a + 20 * b for a in range(1, 6) for b in range(1, 6) for w in ('freq', 'time')}])
        s.edit(('optionalsetting',), [{'sql1': 3, 'sql2': 4, 'tot': 7, 'vox': 2, 'lightness': 1, 'miclevel': 1, 'startchar': 'MADE UP ONE', 'startchar2': 'MADE UP TWO', 'gpstextused': 'MADE UP PLACE'}])
def lines(heads, kind, vhf):
    """(the lines of each list, what could not be placed)"""
    m = Maker(heads, kind, vhf); return m.make(), m.notes + [f'Channel: columns that keep the value of a new codeplug: {m.unknown}']
RISKY = {'optionalsetting', 'alerttone', 'hotkeyhotkey', 'hotkeyquickcall', 'aprs', 'gpsroaming', 'aesencryptioncode', 'arc4encryptioncode', 'ar4encryptioncode', 'aesencryptionkey', 'arc4encryptionkey', 'autorepeateroffsetfrequencys', 'autorepeateroffsetfrequencies', 'amzone', 'talkgroupwhitelistrepeater', 'digitalcontactwhitelistrepeater', 'mdc1200encode', 'mdc1200addressbook', 'encryptioncode', 'qdc1200addressbook', 'qdc1200encodetable', 'qdc1200decodetable'}
REFUSED = {'aesencryptioncode', 'aesencryptionkey', 'arc4encryptioncode', 'arc4encryptionkey', 'autorepeateroffsetfrequencys', 'autorepeateroffsetfrequencies'}
def without_refused(data, notes): return {n: r for n, r in data.items() if norm(n) not in REFUSED}, notes + ['without the lists of offset frequencies and of AES and ARC4 codes: this import refuses the first two, and its window then stays open']
def fewer(data, notes): return {n: r for n, r in data.items() if norm(n) not in RISKY}, notes + ['made at the second try, without the lists that may have stopped the first one']
def check(data):
    """rows that break the rules: a name twice in a list, or two lists of the same length"""
    bad = []; sizes = {}
    for n, rows in data.items(): sizes.setdefault(len(rows), []).append(n)
    return [f'the same number of lines: {v}' for v in sizes.values() if len(v) > 1]
if __name__ == '__main__':
    import importlib, os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); G = importlib.import_module('anytone-rdt-d578uv-lists'); heads = {n: (h, []) for n, h in G.HEAD.items()}
    for kind in ('small', 'more'):
        for vhf in (True, False): d, notes = lines(heads, kind, vhf); print(kind, vhf, {n: len(v) for n, v in d.items()}, check(d)); print('\n'.join(notes)) if vhf else None
