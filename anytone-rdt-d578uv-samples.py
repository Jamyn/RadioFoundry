# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Every sample as data: an id, its group, the baseline it starts from and its steps. make.py carries the steps out. Nothing here needs the CPS, so the tests check all of it."""
import importlib, os, random, re, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); G = importlib.import_module('anytone-rdt-d578uv-lists'); V = importlib.import_module('anytone-rdt-d578uv-values'); K = importlib.import_module('anytone-rdt-d578uv-choices'); T = V.T
def slug(t): return re.sub(r'[^A-Za-z0-9]+', '_', t).strip('_')
# ---- lists of a codeplug: channels, contacts and so on, with references that hold
def lists(channels, contacts, ids, zones, scans, groups, **more):
    """data: the lists for the import. channels: dicts with no, name, rx, tx and other columns; zones, scans and groups name their members"""
    ch = {c['no']: c for c in channels}; freq = lambda ns, k: '|'.join(ch[n][k] for n in ns); names = lambda ns: '|'.join(ch[n]['name'] for n in ns); tg = {c[2]: c for c in contacts}
    out = {'Channel': [], 'RadioIDList': [[str(i), d, n, ''] for i, (d, n) in enumerate(ids, 1)], 'ContactTalkGroups': contacts, 'Zone': [], 'ScanList': [], 'ReceiveGroupCallList': []}
    for c in channels:
        extra = {k: v for k, v in c.items() if k not in ('no', 'name', 'rx', 'tx')}
        if 'Contact' in extra: extra.update({'Contact Call Type': tg[extra['Contact']][3], 'Contact TG/DMR ID': tg[extra['Contact']][1]})
        extra.setdefault('Radio ID', ids[0][1] if ids else ''); out['Channel'].append(G.channel(c['no'], c['name'], c['rx'], c['tx'], **extra))
    for i, (name, members, a, hide) in enumerate(zones, 1): out['Zone'].append([str(i), name, names(members), freq(members, 'rx'), freq(members, 'tx'), ch[a]['name'], ch[a]['rx'], ch[a]['tx'], ch[members[-1]]['name'], ch[members[-1]]['rx'], ch[members[-1]]['tx'], hide])
    for i, (name, members, times) in enumerate(scans, 1): out['ScanList'].append([str(i), name, names(members), freq(members, 'rx'), freq(members, 'tx'), 'Off', 'Off', 'Off', '', '', 'Off', '', '', times[0], *times[1:]])
    for i, (name, members) in enumerate(groups, 1): out['ReceiveGroupCallList'].append([str(i), name, '|'.join(members), '|'.join(tg[m][1] for m in members)])
    return {**out, **more}
def contact(i, number, name, kind='Group Call', alert='None'): return [str(i), str(number), name, kind, alert]
'''the filled baseline: every list has at least three records'''
CONTACTS = [contact(1, 1, 'Contact 1'), contact(2, 4660, 'TG ALPHA', alert='Online Alert'), contact(3, 22136, 'TG BETA'), contact(4, 1234501, 'PERSON GAMMA', 'Private Call', 'Ring'), contact(5, 16777215, 'ALL DELTA', 'All Call'), contact(6, 987654, 'TG EPSILON')]
CHANNELS = [dict(no=1, name='DIGI ONE', rx='441.00000', tx='446.00000', Contact='TG ALPHA', **{'Color Code': 7, 'Slot': 2, 'Radio ID': 'ID BETA', 'Scan List': 'SCAN ALPHA', 'Receive Group List': 'GROUP ALPHA'}),
    dict(no=2, name='ANA TWO', rx='145.50000', tx='144.90000', **{'Channel Type': 'A-Analog', 'Transmit Power': 'Low', 'Band Width': '25K', 'CTCSS/DCS Decode': '88.5', 'CTCSS/DCS Encode': 'D023N', 'Squelch Mode': 'CTCSS/DCS', 'Busy Lock/TX Permit': 'Off', 'PTT Prohibit': 'On'}),
    dict(no=3, name='DIGI THREE', rx='433.12500', tx='433.12500', Contact='TG BETA', **{'Transmit Power': 'Turbo', 'DMR MODE': 1, 'Busy Lock/TX Permit': 'ChannelFree', 'Radio ID': 'ID GAMMA'}),
    dict(no=4, name='MIXED FOUR', rx='435.50000', tx='435.90000', Contact='TG EPSILON', **{'Channel Type': 'A+D TX A', 'Transmit Power': 'Mid', 'Color Code': 3, 'CTCSS/DCS Encode': '100.0'}),
    dict(no=5, name='ANA FIVE', rx='150.02500', tx='150.62500', **{'Channel Type': 'A-Analog', 'Band Width': '12.5K', 'Optional Signal': 'DTMF', 'DTMF ID': 2, 'Busy Lock/TX Permit': 'Off'}),
    dict(no=7, name='DIGI SEVEN', rx='434.00000', tx='434.00000', **{'Channel Type': 'D+A TX D', 'Color Code': 15}), dict(no=12, name='DIGI TWELVE', rx='470.00000', tx='465.00000', **{'Slot': 2})]
TIMES = ['Selected', '2.0', '3.0', '2.9', '2.8']
def gps(*first): return [list(map(str, r)) for r in first] + [['0'] * 6 + ['00.00'] * 4 + ['0'] for _ in range(32 - len(first))]
FILLED = lists(CHANNELS, CONTACTS, [('1234561', 'ID ALPHA'), ('1234562', 'ID BETA'), ('1234563', 'ID GAMMA')], [('ZONE ALPHA', [1, 2, 3], 1, '0'), ('ZONE BETA', [4, 3, 1], 4, '1'), ('ZONE GAMMA', [12, 7], 12, '0')],
    [('SCAN ALPHA', [1, 2, 3], TIMES), ('SCAN BETA', [7, 5, 4], TIMES), ('SCAN GAMMA', [12, 1], TIMES)], [('GROUP ALPHA', ['TG ALPHA', 'TG BETA']), ('GROUP BETA', ['TG EPSILON', 'Contact 1']), ('GROUP GAMMA', ['TG BETA'])],
    AnalogAddressBook=[['1', '5551', 'BOOK ALPHA'], ['2', '5552', 'BOOK BETA'], ['3', '12345678901234', 'BOOK GAMMA']], PrefabricatedSMS=[['1', 'Made up message one'], ['2', 'Made up message two, longer'], ['3', 'Three']], FM=[['1', '88.000', 'Add'], ['2', '99.500', 'Del'], ['3', '107.900', 'Add']],
    **{'5ToneEncode': [['1', '12345', 'ZVEI1', '70', 'FIVE A'], ['2', '67890', 'CCIR1', '100', 'FIVE B'], ['3', '24680', 'EEA', '40', 'FIVE C']], '2ToneEncode': [['1', '600.0', '700.0', 'TWO A'], ['2', '1000.5', '0', 'TWO B'], ['3', '2500.0', '330.5', 'TWO C']]}, DTMFEncode=[['1', '123A'], ['2', '456B'], ['3', '789#']],
    HotKey_State=[['1', 'STATE ALPHA'], ['2', 'STATE BETA'], ['3', 'STATE GAMMA']], DigitalContactList=[['1', '1234567', 'ZZ0ZZA', 'PERSON ALPHA', 'Nowhere', 'NoState', 'NoLand', 'none', 'Private Call', 'None'], ['2', '1234568', 'ZZ0ZZB', 'PERSON BETA', 'Elsewhere', 'NoState', 'NoLand', '', 'Private Call', 'Ring'], ['3', '7654321', 'ZZ0ZZC', 'PERSON GAMMA', 'Anywhere', 'State C', 'Land C', 'third', 'Private Call', 'Online Alert']],
    RoamingChannel=[['1', '441.00000', '446.00000', '3', 'Slot1', 'ROAM ALPHA'], ['2', '442.00000', '447.00000', '4', 'Slot2', 'ROAM BETA'], ['3', '443.00000', '448.00000', '15', 'Slot1', 'ROAM GAMMA']], RoamingZone=[['1', 'RZONE ALPHA', 'ROAM ALPHA|ROAM BETA'], ['2', 'RZONE BETA', 'ROAM GAMMA|ROAM ALPHA'], ['3', 'RZONE GAMMA', 'ROAM BETA']],
    AMAir=[['1', '118.0000', '1', 'AIR ALPHA'], ['2', '120.5000', '0', 'AIR BETA'], ['3', '127.9750', '1', 'AIR GAMMA']], GPSRoaming=gps([1, 0, 12, 0, 34, 1, '12.00', '34.00', '45.00', '56.00', 1000], [1, 1, 45, 1, 100, 0, '01.00', '02.00', '03.00', '04.00', 2000]))
# ---- one changed field: which field needs which other setting first, and how many choices the lists have that depend on the codeplug
def need(labels, *settings): return {t: [list(x) for x in settings] for t in labels}
NEEDS = {
    'Work Mode': need(['VF/MR(A)', 'VF/MR(B)', 'MEM Zone(A)', 'MEM Zone(B)'], ('Display mode', 'Frequency')), 'Power Save': need(['Auto Shutdown Type'], ('Auto Shutdown', '30m')), 'GPS/Ranging': need(['GPS Roaming'], ('GPS', 'On')),
    'AM/FM': {**need(['FM VFO/MEM', 'FM Work Channel', 'FM Monitor'], ('AM/FM Function', 'FM')), **need(['AM VFO/MEM', 'AM Work Channel', 'AmOffset', 'Am SqLevel'], ('AM/FM Function', 'AM(A)'))},
    'Power-on': need(['Startup Zone A', 'Startup Channel A', 'Startup Zone B', 'Startup Channel B'], ('Default Startup Channel', 'On')),
    'alarm': {**need(['Analog Duration of TX[s]', 'Analog Duration of RX[s]', 'Analog ENI Type Select'], ('Analog Emergency Alarm', 'Both')), **need(['Analog Emergency ID'], ('Analog Emergency Alarm', 'Both'), ('Analog ENI Type Select', 'DTMF')), **need(['Analog Emergency Channel'], ('Analog Emergency ENI Send Select', 'Assigned Channel')), **need(['Digital Emergency Channel'], ('Digital Emergency ENI Send Select', 'Assigned Channel'))},
    '5tone': need(['Stop Time Length[ms]'], ('Stop Code', 'B')), 'scan': {**need(['Priority Channel 1'], ('Priority Channel Select', K.CHOICES['scan']['Priority Channel Select'][1])), **need(['Priority Channel 2'], ('Priority Channel Select', K.CHOICES['scan']['Priority Channel Select'][2]))},
    'channel': {**need(['Analog APRS PTT Mode', 'Analog APRS Report Freq'], ('APRS Report Type', 'Analog')), **need(['Digital APRS PTT Mode', 'Digital APRS Report Channel'], ('APRS Report Type', 'Digital')), **need(['ARC4 Encryption Code'], ('Extend Encryption Type', 'ARC4')), **need(['DTMF ID'], ('Optional Signal', 'DTMF')), **need(['2Tone ID', '2TONE Decode'], ('Optional Signal', '2Tone')),
                **need(['5Tone ID', 'R5toneBot', 'R5ToneEot'], ('Optional Signal', '5Tone')), **need(['PTT ID'], ('Optional Signal', 'DTMF')), **need(['Custom Scrambler'], ('Scrambler Set', 'customize')), **need(['Decode Tone'], ('CTCSS/DCS Decode', 'DCS')), **need(['Encode Tone'], ('CTCSS/DCS Encode', 'DCS'))},
}
ANALOG = {'Band Width', 'CTCSS/DCS Decode', 'CTCSS/DCS Encode', 'Decode Tone', 'Encode Tone', 'Squelch Mode', 'Optional Signal', 'DTMF ID', '2Tone ID', '5Tone ID', 'PTT ID', 'Scrambler Set', 'Custom Scrambler', 'Compander', 'Reverse', '2TONE Decode', 'Custom CTCSS', 'R5toneBot', 'R5ToneEot'}
def filled_counts():
    """how many choices the lists have that depend on other lists, on the filled baseline"""
    n = {k: len(v) for k, v in FILLED.items()}; z = n['Zone']
    return {('Work Mode', 'VF/MR(A)'): 2, ('Work Mode', 'VF/MR(B)'): 2, ('Work Mode', 'MEM Zone(A)'): z, ('Work Mode', 'MEM Zone(B)'): z, ('AM/FM', 'FM VFO/MEM'): 2, ('AM/FM', 'FM Work Channel'): n['FM'], ('AM/FM', 'FM Monitor'): 2, ('AM/FM', 'AM VFO/MEM'): 2, ('AM/FM', 'AM Work Channel'): n['AMAir'], ('AM/FM', 'AmOffset'): 2, ('AM/FM', 'Am SqLevel'): 6,
        ('Power Save', 'Auto Shutdown Type'): 2, ('Other', 'Priority Zone A'): z, ('Other', 'Priority Zone B'): z, ('Power-on', 'Startup Zone A'): z, ('Power-on', 'Startup Zone B'): z, ('Power-on', 'Startup Channel A'): 4, ('Power-on', 'Startup Channel B'): 4, ('GPS/Ranging', 'GPS Roaming'): 2, ('Auto repeater', 'Roaming Zone'): n['RoamingZone'],
        ('channel', 'Radio ID'): n['RadioIDList'], ('channel', 'Scan List'): 1 + n['ScanList'], ('channel', 'Receive Group List'): 1 + n['ReceiveGroupCallList'], ('channel', 'Analog APRS PTT Mode'): 3, ('channel', 'Digital APRS PTT Mode'): 2, ('channel', 'Digital APRS Report Channel'): 8, ('channel', 'Analog APRS Report Freq'): 8, ('channel', 'DTMF ID'): n['DTMFEncode'],
        ('channel', '2Tone ID'): n['2ToneEncode'], ('channel', '5Tone ID'): n['5ToneEncode'], ('channel', 'R5toneBot'): 1 + n['5ToneEncode'], ('channel', 'R5ToneEot'): 1 + n['5ToneEncode'], ('gpsroam', 'Zone'): 1 + z, ('contact', 'Call Alert'): 2, ('5tone', 'Information Decoding Response'): 3, ('alarm', 'Analog ENI Type Select'): 3, ('alarm', 'Analog Emergency Channel'): 2, ('alarm', 'Digital Emergency Channel'): 5}
def two(name, label, start=None):
    """two test values of a field: neither is what a new codeplug holds, and they differ when the list is long enough"""
    if isinstance(K.CHOICES.get(name, {}).get(label), list):
        c = K.CHOICES[name][label]; d = K.DEFAULTS.get(name, {}).get(label, c[0]); rest = [x for x in c if x != d] or c; return rest[len(rest) // 3], rest[-1]
    t = V.TEXTS.get(name, {}).get(label)
    return (t['a'], t['b']) if t else (True, True)
FIRST = {'zone', 'scan', 'group', 'radioid', 'sms', 'digital', 'book', 'offset', 'code', 'aes', 'arc4'}      # lists that a new codeplug has no line of
RECORDS = {n for n, p in T.PLACES.items() if p[1]}
def fields_of(name): return [(w, tab, t) for w, tab, t in V.fields() if (tab or w) == name]
def single():
    """one changed field: value a in a new codeplug, value b in the filled one. Lists with lines are changed in line 1 and in line 3"""
    out = []; counts = filled_counts(); wants = {}
    for window, tab, label in V.fields():
        name = tab or window; k = V.kind(window, tab, label)
        if k == 'shown': continue
        needs = NEEDS.get(name, {}).get(label, []); a, b = two(name, label)
        if k == 'other':
            n = counts.get((name, label))
            if name == 'aprs' and label.startswith('Report Channel'): n = 1 + len(CHANNELS) + 2
            if label in ('Decode Tone', 'Encode Tone'): places = [('new', 1, 'D131N'), ('filled', 5, 'D754I')]
            elif n is None or n < 2: continue
            else: places = [('filled', 1, [1, n]), ('filled', 3 if name in RECORDS else 1, [n - 1, n])]
        else: places = [('filled', 1, a), ('filled', 3, b)] if window in FIRST | {'gpsroam'} else [('new', 1, a), ('filled', 3 if window in RECORDS else 1, b)]
        for i, (base, row, v) in enumerate(places):
            pre = [list(x) for x in needs]
            if window == 'channel':
                if label in ANALOG:
                    row = {('new', 1): 1, ('filled', 1): 2, ('filled', 3): 5}.get((base, row), row); pre = ([['Channel Type', 'A-Analog']] if base == 'new' else []) + pre
            if window == 'optional' and window not in RECORDS: row = 1
            if pre: wants[(base, window, tab, row, tuple(map(tuple, pre)))] = 1
            out.append(dict(id=f"single-{slug(name)}-{slug(label)}-{'ab'[i]}", group='single', base=base, steps=[['window', window, tab, row, pre + [[label, v]]]], field=(name, label), needs=len(pre)))
    seen = {}
    for x in out:                                          # labels that differ in signs only get a number
        n = seen.get(x['id'], 0); seen[x['id']] = n + 1
        if n: x['id'] += f'-{n + 1}'
    for j, (base, window, tab, row, pre) in enumerate(wants): out.append(dict(id=f'needed-{slug(tab or window)}-{j + 1:02}', group='single', base=base, steps=[['window', window, tab, row, [list(p) for p in pre]]], field=None, needs=0))
    return out
def win(name, row, *values, tab=''): return ['window', name, tab, row, [list(v) for v in values]]
SELECT = K.CHOICES['scan']['Priority Channel Select']
BASES = {'new': [], 'filled': [['import', FILLED],      # the CPS doesn't take these lists from a CSV file, so they are filled in by window
    *[win('offset', i, ('Offset Frequency[MHz]', v)) for i, v in enumerate(('0.60000', '5.00000', '7.60000'), 1)],
    win('aes', 1, ('Encryption Key', '0123456789ABCDEF' * 4)), win('aes', 2, ('Encryption Id', '7'), ('Encryption Key', 'FEDCBA9876543210' * 4)), win('aes', 3, ('Encryption Id', '12'), ('Encryption Key', '00112233445566778899AABBCCDDEEFF' * 2)),
    win('arc4', 1, ('Encryption ID', '0123456789')), win('arc4', 2, ('No.', '7'), ('Encryption ID', 'FEDCBA9876')), win('arc4', 3, ('No.', '12'), ('Encryption ID', '1122334455')),
    *[win('code', i, ('Encryption Id', a), ('Encryption Key', b)) for i, (a, b) in enumerate((('1A2B', '3C4D'), ('5E6F', '7081'), ('92A3', 'B4C5')), 1)],
    win('scan', 1, ('Priority Channel Select', SELECT[3]), ('Priority Channel 1', [2, 5]), ('Priority Channel 2', [3, 5]), ('Look Back Time A[s]', '2.2'), ('Look Back Time B[s]', '3.3'), ('Dropout Delay Time[s]', '0.7'), ('Dwell Time[s]', '4.9')),
    *[win('scan', i, ('Look Back Time A[s]', '1.1'), ('Look Back Time B[s]', '2.4'), ('Dropout Delay Time[s]', '3.1'), ('Dwell Time[s]', '3.1')) for i in (2, 3)],
    win('zone', 1, ('B Channel', [1, 3])), win('zone', 2, ('B Channel', [2, 3]))]}
def samples(what):
    """every sample of a kind, in a fixed order"""
    if what != 'open': raise ValueError(what)
    return single()
