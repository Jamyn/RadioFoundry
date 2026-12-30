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
    **{'5ToneEncode': [['1', '12345', 'ZVEI1', '70', 'FIVE A'], ['2', '67890', 'CCIR1', '100', 'FIVE B'], ['3', '24680', 'EEA', '40', 'FIVE C']], '2ToneEncode': [['1', '600.0', '700.0', 'TWO A'], ['2', '1000.5', '0', 'TWO B'], ['3', '2500.0', '330.5', 'TWO C']]},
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
    '5tone': {**need(['Stop Time Length[ms]'], ('Stop Code', 'B')), **need(['PTT ID Pause Time[s]'], ('Auto Reset Time[s]', '250')), **need(['BOT Standard', 'BOT Time Of Tone[ms]'], ('BOT Encode ID', '34567')), **need(['EOT Standard', 'EOT Time Of Tone[ms]'], ('EOT Encode ID', '45678')),
              **need(['Information Function Option', 'Information Decoding Response'], ('Information ID', '23456')), **need(['Information Function Name'], ('Information ID', '23456'), ('Information Function Option', 'Call All'))}, 'dtmf': need(['PTT ID Pause Time[s]'], ('Auto Reset Time[s]', '250')),
    'aprs': need(['Latitude', 'North or South', 'Longitude', 'East or West Hemisphere'], ('Fixed Location Beacon', 'On')),
    'scan': {**need(['Priority Channel 1'], ('Priority Channel Select', K.CHOICES['scan']['Priority Channel Select'][1])), **need(['Priority Channel 2'], ('Priority Channel Select', K.CHOICES['scan']['Priority Channel Select'][2]))},
    'channel': {**need(['Analog APRS PTT Mode', 'Analog APRS Report Freq'], ('APRS Report Type', 'Analog')), **need(['Digital APRS PTT Mode', 'Digital APRS Report Channel'], ('APRS Report Type', 'Digital')), **need(['ARC4 Encryption Code'], ('Extend Encryption Type', 'ARC4')), **need(['DTMF ID'], ('Optional Signal', 'DTMF')), **need(['2Tone ID', '2TONE Decode'], ('Optional Signal', '2Tone')),
                **need(['5Tone ID', 'R5toneBot', 'R5ToneEot'], ('Optional Signal', '5Tone')), **need(['PTT ID', 'Squelch Mode'], ('Optional Signal', 'DTMF')), **need(['Custom Scrambler'], ('Scrambler Set', 'customize')), **need(['Decode Tone'], ('CTCSS/DCS Decode', 'DCS')), **need(['Encode Tone'], ('CTCSS/DCS Encode', 'DCS'))},
}
ANALOG = {'Band Width', 'CTCSS/DCS Decode', 'CTCSS/DCS Encode', 'Decode Tone', 'Encode Tone', 'Squelch Mode', 'Optional Signal', 'DTMF ID', '2Tone ID', '5Tone ID', 'PTT ID', 'Scrambler Set', 'Custom Scrambler', 'Compander', 'Reverse', '2TONE Decode', 'Custom CTCSS', 'R5toneBot', 'R5ToneEot'}
def filled_counts():
    """how many choices the lists have that depend on other lists, on the filled baseline"""
    n = {k: len(v) for k, v in FILLED.items()}; z = n['Zone']
    return {('Work Mode', 'VF/MR(A)'): 2, ('Work Mode', 'VF/MR(B)'): 2, ('Work Mode', 'MEM Zone(A)'): z, ('Work Mode', 'MEM Zone(B)'): z, ('AM/FM', 'FM VFO/MEM'): 2, ('AM/FM', 'FM Work Channel'): n['FM'], ('AM/FM', 'FM Monitor'): 2, ('AM/FM', 'AM VFO/MEM'): 2, ('AM/FM', 'AM Work Channel'): n['AMAir'], ('AM/FM', 'AmOffset'): 2, ('AM/FM', 'Am SqLevel'): 6,
        ('Other', 'Priority Zone A'): z, ('Other', 'Priority Zone B'): z, ('Power-on', 'Startup Zone A'): z, ('Power-on', 'Startup Zone B'): z, ('Power-on', 'Startup Channel A'): 4, ('Power-on', 'Startup Channel B'): 4, ('GPS/Ranging', 'GPS Roaming'): 2, ('Auto repeater', 'Roaming Zone'): n['RoamingZone'],
        ('channel', 'Radio ID'): n['RadioIDList'], ('channel', 'Scan List'): 1 + n['ScanList'], ('channel', 'Receive Group List'): 1 + n['ReceiveGroupCallList'], ('channel', 'Analog APRS PTT Mode'): 3, ('channel', 'Digital APRS PTT Mode'): 2, ('channel', 'Digital APRS Report Channel'): 8, ('channel', 'Analog APRS Report Freq'): 8, ('channel', 'DTMF ID'): 3, ('channel', '2TONE Decode'): 3, ('Auto repeater', 'Auto Repeater(UHF)'): 4, ('Auto repeater', 'Auto Repeater(VHF)'): 4, ('channel', 'AES Digital Encryption'): 4, ('channel', 'ARC4 Encryption Code'): 4, ('zone', 'A Channel'): 3, ('zone', 'B Channel'): 3, ('scan', 'Priority Channel 1'): 5, ('scan', 'Priority Channel 2'): 5, ('alarm', 'Analog Emergency ID'): 3,
        
        ('channel', '2Tone ID'): n['2ToneEncode'], ('channel', '5Tone ID'): n['5ToneEncode'], ('channel', 'R5toneBot'): 1 + n['5ToneEncode'], ('channel', 'R5ToneEot'): 1 + n['5ToneEncode'], ('gpsroam', 'Zone'): 1 + z, ('contact', 'Call Alert'): 2, ('5tone', 'Information Decoding Response'): 3, ('alarm', 'Analog Emergency Channel'): 2, ('alarm', 'Digital Emergency Channel'): 5}
DEPENDENT = {**{('Work Mode', f'VF/MR({x})'): 'MEM, VFO' for x in 'AB'}, **{('Work Mode', f'MEM Zone({x})'): 'the zones' for x in 'AB'}, **{('Other', f'Priority Zone {x}'): 'the zones' for x in 'AB'}, **{('Power-on', f'Startup Zone {x}'): 'the zones' for x in 'AB'}, **{('Power-on', f'Startup Channel {x}'): 'VFO and the channels of the zone' for x in 'AB'},
    ('AM/FM', 'FM VFO/MEM'): 'VFO, MEM', ('AM/FM', 'FM Work Channel'): 'the FM channels', ('AM/FM', 'FM Monitor'): 'Off, On', ('AM/FM', 'AM VFO/MEM'): 'VFO, MEM', ('AM/FM', 'AM Work Channel'): 'the AM channels', ('AM/FM', 'AmOffset'): 'Positive, Negative', ('AM/FM', 'Am SqLevel'): 'Off, 1 to 5', ('GPS/Ranging', 'GPS Roaming'): 'Off, On', ('Auto repeater', 'Roaming Zone'): 'the roaming zones',
    ('Power Save', 'Auto Shutdown Type'): 'is affected by call, is not affected by call', ('channel', 'Radio ID'): 'the radio IDs', ('channel', 'Scan List'): 'None and the scan lists', ('channel', 'Receive Group List'): 'None and the receive groups', ('channel', 'Analog APRS PTT Mode'): 'Off, Start Of Transmission, End Of Transmission', ('channel', 'Digital APRS PTT Mode'): 'Off, On',
    ('channel', 'Digital APRS Report Channel'): '1 to 8', ('channel', 'Analog APRS Report Freq'): '1 to 8', ('channel', 'DTMF ID'): 'the DTMF codes', ('channel', '2Tone ID'): 'the 2Tone codes', ('channel', '5Tone ID'): 'the 5Tone codes', ('channel', 'R5toneBot'): 'the 5Tone codes and customize', ('channel', 'R5ToneEot'): 'the 5Tone codes and customize',
    ('gpsroam', 'Zone'): 'the zones and Off', ('contact', 'Call Alert'): 'None and Online Alert for a group; None, Ring and Online Alert for a person', ('alarm', 'Analog ENI Type Select'): 'None, DTMF, 5Tone', ('alarm', 'Analog Emergency Channel'): 'the analog channels', ('alarm', 'Digital Emergency Channel'): 'the digital channels', ('5tone', 'Information Decoding Response'): 'None, Beep Tone, Beep Tone & Respond',
    ('scan', 'Priority Channel 1'): 'Off, Current Channel and the members', ('scan', 'Priority Channel 2'): 'Off, Current Channel and the members', ('zone', 'A Channel'): 'the members', ('zone', 'B Channel'): 'the members', ('channel', 'AES Digital Encryption'): 'Off and the AES codes', ('channel', 'ARC4 Encryption Code'): 'Off and the ARC4 codes',
    ('channel', 'Digital Encryption'): 'Off, 1, 2 and so on; only when Encryption Type in Optional Setting, Other is Common', ('Auto repeater', 'Auto Repeater(UHF)'): 'Off and the offset frequencies', ('Auto repeater', 'Auto Repeater(VHF)'): 'Off and the offset frequencies', **{('aprs', f'Report Channel {i}'): 'Current Channel, the channels, Channel VFO A and B' for i in range(1, 9)}}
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
            if label == 'Digital Encryption': continue
            if label in ('Decode Tone', 'Encode Tone'): places = [('new', 1, 'D131N'), ('filled', 5, 'D754I')]
            elif n is None or n < 2: continue
            elif name in ('zone', 'scan'): places = [('filled', 1, [n - 1, n] if label == 'B Channel' else [1, n]), ('filled', 3, [n - 2, n - 1])]      # the third zone and scan list have one member less; zone 1 has its B channel in the middle
            else: places = [('filled', 1, [1, n]), ('filled', 3 if name in RECORDS else 1, [n - 1, n])]
        elif (window, label) == ('contact', 'Call Type'): places = [('filled', 1, 'Private Call'), ('filled', 5, 'Group Call')]      # there has to be one group call, and there can be one All Call only, which is contact 5
        else: places = [('filled', 1, a), ('filled', 3, b)] if window in FIRST | {'gpsroam', 'gpsdeg'} else [('new', 1, a), ('filled', 3 if window in RECORDS else 1, b)]
        for i, (base, row, v) in enumerate(places):
            v = {('gpsroam', 'East or West', 1): 'E', ('gpsdeg', 'East or West', 1): 'E', ('digital', 'Call Alert', 3): 'None'}.get((window, label, row), v) if base == 'filled' else v      # what the baseline has already would change nothing
            pre = [list(x) for x in needs]
            if window == 'channel':
                if label in ANALOG:
                    row = {('new', 1): 1, ('filled', 1): 2, ('filled', 3): 5}.get((base, row), row); pre = ([['Channel Type', 'A-Analog']] if base == 'new' else []) + pre
            if window == 'optional' and window not in RECORDS: row = 1
            if pre: wants[(base, window, tab, row, tuple(map(tuple, pre)))] = 1
            out.append(dict(id=f"single-{slug(name)}-{slug(label)}-{'ab'[i]}", group='single', base=base, steps=[['window', window, tab, row, pre + [[label, v]]]], field=(name, label), needs=len(pre)))
    common = win('optional', 1, ('Encryption Type', 'Common'), tab='Other')
    for i, (base, row, v) in enumerate((('new', 1, [11, 33]), ('filled', 3, [32, 33]))): out.append(dict(id=f"single-channel-Digital_Encryption-{'ab'[i]}", group='single', base=base, steps=[common, win('channel', row, ('Digital Encryption', v))], field=('channel', 'Digital Encryption'), needs=1))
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
    win('aes', 1, ('Encryption Id', '1'), ('Encryption Key', '0123456789ABCDEF' * 4)), win('aes', 2, ('Encryption Id', '2'), ('Encryption Key', 'FEDCBA9876543210' * 4)), win('aes', 3, ('Encryption Id', '3'), ('Encryption Key', '00112233445566778899AABBCCDDEEFF' * 2)),
    win('arc4', 1, ('Encryption ID', '0123456789')), win('arc4', 2, ('No.', '7'), ('Encryption ID', 'FEDCBA9876')), win('arc4', 3, ('No.', '12'), ('Encryption ID', '1122334455')),
    *[win('code', i, ('Encryption Id', a), ('Encryption Key', b)) for i, (a, b) in enumerate((('1A2B', '3C4D'), ('5E6F', '7081'), ('92A3', 'B4C5')), 1)],
    win('scan', 1, ('Priority Channel Select', SELECT[3]), ('Priority Channel 1', [2, 5]), ('Priority Channel 2', [3, 5]), ('Look Back Time A[s]', '2.2'), ('Look Back Time B[s]', '3.3'), ('Dropout Delay Time[s]', '0.7'), ('Dwell Time[s]', '4.9')),
    *[win('scan', i, ('Look Back Time A[s]', '1.1'), ('Look Back Time B[s]', '2.4'), ('Dropout Delay Time[s]', '3.1'), ('Dwell Time[s]', '3.1')) for i in (2, 3)],
    win('dtmf', 1, ('M1', '123A'), ('M2', '456B'), ('M3', '789C')), ['cells', '2tone', [320, 44], [[x, 103 + 19 * i, v] for i in range(3) for x, v in ((97, f'{700 + i}.5'), (180, f'{1000 + i}.0'), (295, [i, 3]), (480, 'DEC ' + 'ABC'[i]))]],
    win('zone', 1, ('B Channel', [1, 3])), win('zone', 2, ('B Channel', [2, 3]))]}
def sample(group, id, base, *steps, **more): return dict(id=f'{group}-{id}', group=group, base=base, steps=[list(s) for s in steps], field=None, needs=0, **more)
def ready(st):
    """a step with the 5Tone window: the number of the information record comes first, and with "Remotely Kill" or "Remotely Stun" the CPS wants a record with "Remotely Wake Up" too, which goes into record 16 or 15"""
    if st[0] == 'window' and st[1] == 'scan': return [*st[:4], sorted(st[4], key=lambda v: v[0] != 'Scan List Name'), *st[5:]]      # typing the name puts Priority Channel Select back to Off
    if st[0] == 'window' and st[1] == 'gpsroam': return [*st[:4], sorted(st[4], key=lambda v: v[0] == 'Latitude Degree'), *st[5:]]      # choosing Longtitude Degree puts Latitude Degree back to what it was
    if st[0] == 'window' and st[1] == 'channel' and any(l in ('Decode Tone', 'Encode Tone') for l, _ in st[4]):      # the list of tones comes up when DCS is chosen, and is used at once
        tones = {l: v for l, v in st[4] if l in ('Decode Tone', 'Encode Tone')}; vs = []
        for l, v in st[4]:
            if l in tones: continue
            vs.append([l, v]); t = l[-6:] + ' Tone'
            if l.startswith('CTCSS/DCS') and t in tones: vs.append([t, tones.pop(t)])
        return [*st[:4], vs + [[l, v] for l, v in tones.items()], *st[5:]]
    if st[0] != 'window' or st[1] != '5tone': return st
    vs = st[4]; no = [v for v in vs if v[0] == 'Information ID NO.']; rest = [v for v in vs if v not in no]; o = next((v for l, v in vs if l == 'Information Function Option'), None); n = no[0][1] if no else [0, 16]; n = n[0] if isinstance(n, list) else int(n) - 1
    if o in ('Remotely Kill', 'Remotely Stun', [3, 7], [4, 7]): no = [['Information ID NO.', [14 if n == 15 else 15, 16]], ['Information ID', '99001'], ['Information Function Option', 'Remotely Wake Up'], ['Information ID NO.', [n, 16]]]
    order = ['Information ID', 'Information Function Option', 'Information Decoding Response', 'Information Function Name']; rest.sort(key=lambda v: order.index(v[0]) if v[0] in order else 9)
    return [*st[:4], no + rest, *st[5:]]
def soft(name, row, values, tab=''): return ['window', name, tab, row, [list(v) for v in values], 'soft']      # a field that is greyed out or not there is passed over, and the record says so
# ---- every choice of every list
def list_boxes():
    """every list box with a known number of choices, on the filled baseline: (window, tab, line, settings that it needs, label, number of choices)"""
    out = []; counts = filled_counts()
    for w, tab, t in V.fields():
        name = tab or w; k = V.kind(w, tab, t); needs = NEEDS.get(name, {}).get(t, [])
        if k == 'list' and t not in T.EDITABLE: n = len(K.CHOICES[name][t])
        elif k == 'other' and (name, t) in counts: n = counts[(name, t)]
        elif k == 'other' and isinstance(K.CHOICES.get(name, {}).get(t), int): n = K.CHOICES[name][t]
        else: continue
        if n > 1: out.append((w, tab, 2 if w == 'gpsdeg' or w == 'channel' and t in ANALOG else 1, needs, t, n))
    return out
def rounds(group, name, boxes, first, last, start='filled'):
    """sample k gives every list its choice number k, moved on by another amount for every list, so that no two lists go in step"""
    out = []
    for k in range(first, last):
        steps = {}
        for j, (w, tab, row, needs, t, n) in enumerate(boxes):
            s = steps.setdefault((w, tab, row), ([], [])); s[0].extend(list(x) for x in needs if list(x) not in s[0]); s[1].append([t, [(k + j * 7) % n, n]])
        out.append(sample(group, f'{name}-{k + 1:03}', start, *[soft(w, row, a + b, tab) for (w, tab, row), (a, b) in steps.items()]))
    return out
def sweep():
    boxes = list_boxes(); LONG = 60; kinds = [b for b in boxes if b[4] == 'Channel Type']; out = rounds('sweep', 'channel-type', kinds, 0, 4); crypt = [b for b in boxes if b[4] == 'Extend Encryption Type']; out += rounds('sweep', 'encryption-type', crypt, 0, 2); kinds = kinds + crypt;      # in step with the keys it would always grey out the same ones
    pauses = [b for b in boxes if b[4] == 'PTT ID Pause Time[s]']; out += rounds('sweep', 'pause', pauses, 0, max(b[5] for b in pauses)); boxes = [b for b in boxes if b not in kinds + pauses]; plain = [b for b in boxes if not b[3]]; needy = [b for b in boxes if b[3]]
    short = lambda xs, f: [b for b in xs if b[5] <= LONG and f(b)]; longest = lambda xs: max(b[5] for b in xs)
    tabs = short(plain, lambda b: b[0] == 'optional'); rest = short(plain, lambda b: b[0] != 'optional')
    for name, xs in (('tabs', tabs), ('windows', rest)): out += rounds('sweep', name, xs, 0, longest(xs))
    lost = {}                                               # a short key that the long keys don't have, such as Alarm or Monitor, can make the CPS grey out its long key: those choices of the long keys come again
    for x in out:
        for _, w, tab, row, vs, *_ in x['steps']:
            if tab in ('Key Function', 'BT'):
                got = dict(map(tuple, vs)); c = K.CHOICES[tab]
                for l, v in got.items():
                    for m in ([m for m in got if m == l.replace('Short', 'Long') or l.startswith('Handset') and m[:16] in ('Handset Long Key', ) and m[-2:] == l[-2:]] if 'Short Key' in l else []):
                        if c[l][v[0]] not in c[m]: lost.setdefault((tab, l, m), []).append(got[m])
    for k in range(max(map(len, lost.values()))):
        steps = {}
        for (tab, l, m), vs in lost.items():
            s = steps.setdefault(tab, ({}, {})); s[0][l] = [0, len(K.CHOICES[tab][l])]
            if k < len(vs): s[1][m] = vs[k]
        out.append(sample('sweep', f'keys-{k + 1:02}', 'filled', *[win('optional', 1, *a.items(), *b.items(), tab=tab) for tab, (a, b) in steps.items()]))
    long = [b for b in boxes if b[5] > LONG]; most = longest(b for b in long if b[5] <= 256); out += rounds('sweep', 'long', [b for b in long if b[5] <= 256], 0, most)
    big = [b for b in long if b[5] > 256]; out += rounds('sweep', 'longest', big, 0, longest(big))
    groups = {}                                             # lists that need another setting: one row of samples for each set of settings, as some of them exclude each other
    for b in needy:
        if b[5] <= LONG: groups.setdefault((b[0], b[1], b[2], str(b[3])), []).append(b)
    turns = [[] for _ in range(6)]                          # settings of the same window go to different rows
    for (w, tab, row, _), xs in groups.items(): next(t for t in turns if not any(b[:3] == (w, tab, row) for b in t)).extend(xs)
    for i, xs in enumerate(t for t in turns if t): out += rounds('sweep', f'needed-{i + 1}', xs, 0, longest(xs))
    out += [sample('sweep', f'common-{k + 1:02}', 'filled', win('optional', 1, ('Encryption Type', 'Common'), tab='Other'), win('channel', 1, ('Digital Encryption', [k, 33]))) for k in range(33)]
    return out
ON = ['Off', 'On']; TONES = ['Off'] + K.CTCSS + [f'D{n:03o}{x}' for x in 'NI' for n in range(512)]
COLUMNS = {'Channel Type': K.CHOICES['channel']['Channel Type'], 'Transmit Power': K.POWER, 'Band Width': ['12.5K', '25K'], 'CTCSS/DCS Decode': TONES, 'CTCSS/DCS Encode': TONES[::-1], 'Contact': [c[2] for c in CONTACTS], 'Radio ID': ['ID ALPHA', 'ID BETA', 'ID GAMMA'],
    'Busy Lock/TX Permit': K.CHOICES['channel']['Busy Lock/TX Permit'], 'Squelch Mode': K.CHOICES['channel']['Squelch Mode'], 'Optional Signal': K.CHOICES['channel']['Optional Signal'], 'DTMF ID': [1, 2, 3], '2Tone ID': [1, 2, 3], '5Tone ID': [1, 2, 3], 'PTT ID': K.CHOICES['channel']['PTT ID'], 'Color Code': range(16),
    'Slot': [1, 2], 'Scan List': ['None', 'SCAN ALPHA', 'SCAN BETA', 'SCAN GAMMA'], 'Receive Group List': ['None', 'GROUP ALPHA', 'GROUP BETA', 'GROUP GAMMA'], **{t: ON for t in ('PTT Prohibit', 'Reverse', 'TDMA', 'TDMA Adaptive', 'Call Confirmation', 'Talk Around(Simplex)', 'Work Alone', 'Ranging', 'Simplex', 'APRS RX', 'SMS Confirmation')},
    'Custom CTCSS': [f'{v / 10:.1f}' for v in range(620, 2601, 7)], 'Analog APRS PTT Mode': [0, 1, 2], 'Digital APRS PTT Mode': ON, 'APRS Report Type': ['Off', 'Analog', 'Digital'], 'Digital APRS Report Channel': range(1, 9), 'Correct Frequency[Hz]': range(0, 1271, 10), 'Exclude Channel From Roaming': [0, 1], 'DMR MODE': range(4),
    'DataACK Disable': [0, 1], 'R5toneBot': range(4), 'R5ToneEot': range(4), 'Auto Scan': [0, 1], 'Send Talker Alias': [0, 1]}
def member(c): return {'Contact': c, 'Contact Call Type': next(x[3] for x in CONTACTS if x[2] == c), 'Contact TG/DMR ID': next(x[1] for x in CONTACTS if x[2] == c)}
def with_channels(rows): return {**FILLED, 'Channel': rows}
def columns():
    """channels by import, that go through the values of each column. The first samples change one column only, the last two all of them at once"""
    out = []; mhz = lambda i: f'{400 + (i * 137 % 6400) / 80:.5f}'; base = FILLED['Channel']; free = [n for n in range(13, 4001)]
    def rows(cols, many, kind): return base + [G.channel(free[i], f'CH {i + 1}', mhz(i), mhz(i + 1), **{**kind, **{k: v for c, f in cols.items() for k, v in (member(f(i)) if c == 'Contact' else {c: f(i)}).items()}}) for i in range(many)]
    for c, vs in COLUMNS.items():
        for kind in ('D-Digital', 'A-Analog'): vs = ['Off', 'Different CDT', 'Channel Free'] if c.startswith('Busy') and kind[0] == 'A' else list(vs); out.append(sample('column', f'{slug(c)}-{kind[0]}', 'new', ['import', with_channels(rows({c: lambda i, vs=vs: vs[i % len(vs)]}, min(len(vs) + 3, 1100), {'Channel Type': kind}))]))
    for z in (0, 1): out.append(sample('column', f'all-{z + 1}', 'new', ['import', with_channels(rows({c: lambda i, vs=list(vs), j=j: vs[(i * (1 + 2 * z) + j) % len(vs)] for j, (c, vs) in enumerate(COLUMNS.items())}, 1100, {}))]))
    f = [f'{136 + k * 38 / 200:.5f}' for k in range(200)] + [f'{400 + k * 80 / 200:.5f}' for k in range(200)] + ['136.00000', '173.99375', '174.00000', '400.00000', '479.99375', '480.00000', '145.00625', '433.33125', '446.00625', '400.00125', '440.00250', '441.00500']
    for i, step in enumerate((1, 7)): out.append(sample('column', f'frequencies-{i + 1}', 'new', ['import', with_channels(base + [G.channel(13 + k, f'F {k + 1}', f[k], f[k * step % len(f)]) for k in range(len(f))])]))
    gp = [[1, k % 4, k * 3 % 91, k % 2, k * 5 % 181, k // 2 % 2, f'{k * 7 % 60:02}.{k * 13 % 100:02}', '00.00', f'{k * 11 % 60:02}.{k * 17 % 100:02}', '00.00', 1 + k * 173] for k in range(192)]
    for i in range(6): out.append(sample('column', f'gpsroaming-{i + 1}', 'new', ['import', {**FILLED, 'GPSRoaming': gps(*gp[32 * i:32 * i + 32])}]))
    for i, (no, name) in enumerate(((4001, 'Channel VFO A'), (4002, 'Channel VFO B'))):
        for j, (f, c) in enumerate(((('145.12500', '145.72500'), {}), (('435.50000', '431.50000'), {'Color Code': 9, 'Slot': 2, 'Transmit Power': 'Low'}), (('441.00000', '446.00000'), {'Channel Type': 'A-Analog', 'CTCSS/DCS Encode': '88.5'}))): out.append(sample('column', f'vfo-{"ab"[i]}-{j + 1}', 'new', ['import', {'Channel': FILLED['Channel'][:1] + [G.channel(no, name, *f, **c)]}]))
    fil = {}
    for k in range(1, 33): fil.update({f'Receive Filter{k}': k % 2, f'Call Sign{k}': f'ZZ{k % 10}ZZ{chr(65 + k % 26)}', f'SSID{k}': k % 17})
    out.append(sample('column', 'aprs-filters', 'new', ['import', {'APRS': [G.aprs(**fil)]}])); out.append(sample('column', 'aprs-filter-3', 'new', ['import', {'APRS': [G.aprs(**{'Receive Filter3': 1, 'Call Sign3': 'QQ1QQQ', 'SSID3': 7})]}])); out.append(sample('column', 'aprs-none', 'new', ['import', {'APRS': [G.aprs()]}])); return out
# ---- how many records, where they are, and in which order
LISTS = {'Channel': ('channel', 4000), 'RadioIDList': ('radioid', 250), 'ContactTalkGroups': ('contact', 10000), 'AnalogAddressBook': ('book', 128), 'PrefabricatedSMS': ('sms', 100), 'FM': ('fm', 100), '5ToneEncode': ('', 100), '2ToneEncode': ('', 24), 'HotKey_State': ('', 32), 'DigitalContactList': ('digital', 20000), 'RoamingChannel': ('roamch', 250), 'AMAir': ('am', 100)}
def line(kind, k, n):
    """a made up line number k of a list, that stands in place n"""
    f = f'{400 + k * 7 % 6400 / 80:.5f}'
    return list(map(str, {'Channel': lambda: G.channel(n, f'CH {k}', f, f), 'RadioIDList': lambda: [n, 1000000 + k, f'ID {k}', ''], 'ContactTalkGroups': lambda: [n, k, f'TG {k}', 'Group Call', 'None'], 'AnalogAddressBook': lambda: [n, 5000 + k, f'BOOK {k}'], 'PrefabricatedSMS': lambda: [n, f'Message {k}'], 'FM': lambda: [n, f'{88 + k % 400 / 20:.3f}', 'Add'],
        '5ToneEncode': lambda: [n, 10000 + k, 'ZVEI1', '70', f'F{k}'], '2ToneEncode': lambda: [n, f'{600 + k}.0', '700.0', f'T{k}'], 'HotKey_State': lambda: [n, f'STATE {k}'], 'DigitalContactList': lambda: [n, 2000000 + k, f'ZZ0ZZ{k % 10}', f'PERSON {k}', 'Nowhere', 'NoState', 'NoLand', '', 'Private Call', 'None'],
        'RoamingChannel': lambda: [n, f, f, '1', 'Slot1', f'ROAM {k}'], 'AMAir': lambda: [n, f'{118 + k % 700 / 40:.4f}', '1', f'AIR {k}']}[kind]()))
def records():
    out = []
    for kind, (_, most) in LISTS.items():
        for n in sorted({x for x in (1, 2, 3, 8, 9, 16, 17, 33, 100, 129, 257, 1000, most - 1, most) if x <= most}): out.append(sample('records', f'{slug(kind)}-count-{n}', 'new', ['import', {kind: [line(kind, k, k) for k in range(1, n + 1)]}]))
        for n in sorted({x for x in (2, 3, 8, 9, 17, 33, 129, 1000, most) if x <= most}): out.append(sample('records', f'{slug(kind)}-place-{n}', 'new', ['import', {kind: [line(kind, 5, n)]}]))
        out.append(sample('records', f'{slug(kind)}-gaps', 'new', ['import', {kind: [line(kind, k, k) for k in (1, 2, 4, 7, 11, 16) if k <= most]}])); out.append(sample('records', f'{slug(kind)}-backwards', 'new', ['import', {kind: [line(kind, 6 - k, k) for k in range(1, 6)]}]))
    for i, n in enumerate(('2147483647', '2147483648', '12345678901234', '98765432109876')): out.append(sample('records', f'book-number-{i + 1}', 'new', ['import', {'AnalogAddressBook': [['1', n, 'BOOK X']]}]))
    ch = [dict(no=k, name=f'CH {k}', rx=f'{430 + k / 80:.5f}', tx=f'{430 + k / 80:.5f}') for k in range(1, 401)]; ids = [('1234561', 'ID ALPHA')]; tgs = [contact(k, 100 + k, f'TG {k}') for k in range(1, 101)]
    def of(id, **k):
        d = lists(ch, tgs, ids, k.get('zones', []), k.get('scans', []), k.get('groups', [])); r = {n: v for n, v in d.items() if v}; r.update(k.get('more', {})); return sample('records', id, 'new', ['import', r])
    for n in (1, 2, 16, 17, 64, 159, 160): out.append(of(f'zone-members-{n}', zones=[('ZONE X', list(range(1, n + 1)), 1, '0')]))
    out.append(of('zone-members-order', zones=[('ZONE X', [9, 3, 7, 1, 5], 7, '0')])); out.append(of('zone-members-far', zones=[('ZONE X', [400, 256, 255, 2], 256, '0')]))
    for n in (2, 9, 100, 249, 250): out.append(of(f'zone-count-{n}', zones=[(f'ZONE {k}', [k, k + 1], k, str(k % 3 // 2)) for k in range(1, n + 1)]))
    for n in (1, 2, 16, 49, 50): out.append(of(f'scan-members-{n}', scans=[('SCAN X', list(range(1, n + 1)), TIMES)]))
    out.append(of('scan-members-order', scans=[('SCAN X', [9, 3, 7, 1, 5], TIMES)]))
    for n in (2, 9, 100, 249, 250): out.append(of(f'scan-count-{n}', scans=[(f'SCAN {k}', [k, k + 1], TIMES) for k in range(1, n + 1)]))
    for n in (1, 2, 16, 63, 64): out.append(of(f'group-members-{n}', groups=[('GROUP X', [f'TG {k}' for k in range(1, n + 1)])]))
    out.append(of('group-members-order', groups=[('GROUP X', [f'TG {k}' for k in (9, 3, 7, 1, 5)])]))
    for n in (2, 9, 100, 249, 250): out.append(of(f'group-count-{n}', groups=[(f'GROUP {k}', [f'TG {k % 100 + 1}', f'TG {(k + 7) % 100 + 1}']) for k in range(1, n + 1)]))
    ro = [line('RoamingChannel', k, k) for k in range(1, 101)]
    for n in (1, 2, 16, 63, 64): out.append(sample('records', f'roamzone-members-{n}', 'new', ['import', {'RoamingChannel': ro, 'RoamingZone': [['1', 'RZONE X', '|'.join(f'ROAM {k}' for k in range(1, n + 1))]]}]))
    for n in (2, 9, 63, 64): out.append(sample('records', f'roamzone-count-{n}', 'new', ['import', {'RoamingChannel': ro, 'RoamingZone': [[str(k), f'RZONE {k}', f'ROAM {k}|ROAM {101 - k}'] for k in range(1, n + 1)]}]))
    return out
def edits():
    """records deleted, moved, copied, cut, inserted and renamed, in every list, on the filled baseline whose records refer to each other"""
    out = []; keys = {'delete': ('delete',), 'cut': ('ctrl', 'x'), 'insert': ('ctrl', 'i'), 'up': ('ctrl', 'u'), 'down': ('ctrl', 'd')}
    for name in ('channel', 'zone', 'scan', 'roamch', 'roamzone', 'am', 'fm', 'offset', 'radioid', 'contact', 'sms', 'group', 'code', 'aes', 'arc4', 'digital', 'book'):
        node = T.PLACES[name][0]
        for what, row in (('delete', 1), ('delete', 2), ('delete', 3), ('cut', 2), ('insert', 2), ('up', 3), ('down', 1)): out.append(sample('edit', f'{name}-{what}-{row}', 'filled', ['edit', node, row, *keys[what]]))
        out.append(sample('edit', f'{name}-copy', 'filled', ['edit', node, 1, 'ctrl', 'c'], ['edit', node, 9, 'ctrl', 'v'])); out.append(sample('edit', f'{name}-cut-paste', 'filled', ['edit', node, 2, 'ctrl', 'x'], ['edit', node, 9, 'ctrl', 'v'])); out.append(sample('edit', f'{name}-delete-1-2', 'filled', ['edit', node, 2, 'delete'], ['edit', node, 1, 'delete']))
        out.append(sample('edit', f'{name}-delete-2-reopened', 'filled', ['edit', node, 2, 'delete'], ['reopen']))
        label = next((t for t, v in V.TEXTS.get(name, {}).items() if v and v.get('free')), None)
        if label: out.append(sample('edit', f'{name}-rename-2', 'filled', win(name, 2, (label, 'RENAMED'))))
    return out
# ---- texts and numbers
ACCENTS = '\u00c4\u00d6\u00dc\u00e4\u00f6\u00fc\u00df \u00e9\u00f1\u20ac\u00f8\u00c5\u00e7\u017e\u0152'; OTHER = {'cyrillic': '\u041f\u0440\u0438\u0432\u0435\u0442', 'greek': '\u0391\u03b2\u03b3', 'chinese': '\u4e2d\u6587'}
def text_fields(): return [(w, tab, t, V.TEXTS[tab or w][t]) for w, tab, t in V.fields() if V.TEXTS.get(tab or w, {}).get(t)]
def texts():
    out = []; filled = {'sms', 'book'}
    for w, tab, t, v in text_fields():
        name = tab or w; needs = NEEDS.get(name, {}).get(t, []); base = 'filled' if w in FIRST | {'gpsroam', 'gpsdeg'} else 'new'
        if v.get('free'):
            m = v['most']; full = ''.join(chr(65 + i % 26) if i % 3 else str(i % 10) for i in range(m))
            for i, x in (('one', 'Q'), ('full', full), ('less', full[:-1]), ('accents', (ACCENTS * 8)[:min(m, 15)]), ('cyrillic', OTHER['cyrillic']), ('mixed', 'A' + OTHER['greek'] + 'B' + OTHER['chinese']), ('signs', ' ,;"|\'<&>'[:m]), ('spaces', ' A B '[:m]), ('empty', '')): out.append(sample('text', f'{slug(name)}-{slug(t)}-{i}', base, win(w, 1, *needs, (t, x), tab=tab)))
        for i in ('low', 'high'):
            if i in v: out.append(sample('number', f'{slug(name)}-{slug(t)}-{i}', base, win(w, 1, *needs, (t, v[i]), tab=tab)))
        if not v.get('free') and 'most' in v and 'low' not in v: out.append(sample('number', f'{slug(name)}-{slug(t)}-short', base, win(w, 1, *needs, (t, v['a'][:3] if len(v['a']) > 3 else v['a'][:1]), tab=tab)))
    page = ''.join(bytes([b]).decode('cp1252') for b in [*range(33, 127), 0x80, *range(0x82, 0x8d), 0x8e, *range(0x91, 0x9d), 0x9e, 0x9f, *range(0xa1, 0x100)] if b != 34 and b != 124)
    for k, name in (('Channel', 'channels'), ('ContactTalkGroups', 'contacts'), ('PrefabricatedSMS', 'messages')):
        parts = [page[i:i + 14] for i in range(0, len(page), 14)]; col = {'Channel': 1, 'ContactTalkGroups': 2, 'PrefabricatedSMS': 1}[k]; rows = [line(k, i + 1, i + 1) for i in range(len(parts))]
        for r, x in zip(rows, parts): r[col] = x
        out.append(sample('text', f'codepage-{name}', 'new', ['import', {k: rows}]))
    return out
# ---- tables inside windows, reached by clicks
def cell_groups():
    hk = 'hotkey'; out = []
    for j, n in enumerate((1, 2, 3, 9, 16)): out.append(sample('cell', f'5tone-information-{n}', 'new', win('5tone', 1, ('Information ID NO.', str(n)), ('Information ID', str(10001 + 1111 * n)), ('Information Function Option', K.CHOICES['5tone']['Information Function Option'][1 + j]), ('Information Function Name', f'INFO {n}'))))
    out.append(sample('cell', '5tone-information-two', 'new', *[win('5tone', 1, ('Information ID NO.', str(n)), ('Information ID', str(10001 + 1111 * n)), ('Information Function Option', 'Call All'), ('Information Function Name', f'INFO {n}')) for n in (1, 2)]))
    out.append(sample('cell', '5tone-wake-up', 'new', win('5tone', 1, ('Information ID NO.', '16'), ('Information ID', '99001'), ('Information Function Option', 'Remotely Wake Up'))))
    key = lambda r, *cells: ['cells', hk, [661, 43], [[x, 103 + 19 * (r - 1), v] for x, v in cells]]
    for i, r in enumerate((1, 3)):
        for m in range(13): out.append(sample('cell', f'hotkey-menu-{m + 1}-{"ab"[i]}', ('new', 'filled')[i], key(r + 6 * i, (118, [1, 2]), (194, [m, 13]))))
    for x, y, t, i in ((200, 103, 'STATE X', 1), (200, 141, 'State of 3', 3)): out.append(sample('cell', f'hotkey-state-{i}', 'new', ['cells', hk, [401, 43], [[x, y, t]]]))
    for r in (1, 2, 9):
        for x, t, v in ((97, 'first', '700.5'), (180, 'second', '1000.0'), (295, 'response', [1, 3]), (295, 'answer', [2, 3]), (480, 'name', 'DEC A')): out.append(sample('cell', f'2tone-decode-{t}-{r}', 'new', ['cells', '2tone', [320, 44], [*([[97, 103 + 19 * (r - 1), '700.5']] if x != 97 else []), [x, 103 + 19 * (r - 1), v]]]))
    quick = lambda r, *cells: ['cells', hk, [140, 43], [[x, 103 + 19 * (r - 1), v] for x, v in cells]]
    for r in (1, 2, 4):
        for k in range(4): out.append(sample('cell', f'quick-call-type-{k}-{r}', 'filled', quick(r, (98, [k, 4]))))
        for k in (1, 2, 3):
            for j in (1, 2, 3): out.append(sample('cell', f'quick-call-{k}-id-{j}-{r}', 'filled', quick(r, (98, [k, 4]), (174, [j, 4]))))
    for r in (1, 3, 24):
        call = [(118, [0, 2])]; digital = call + [(270, [2, 3])]
        for k in range(3): out.append(sample('cell', f'hotkey-call-type-{k}-{r}', 'filled', key(r, *call, (270, [k, 3]))))
        for k in range(1, 7): out.append(sample('cell', f'hotkey-contact-{k}-{r}', 'filled', key(r, *digital, (345, {'contact': k}))))
        for k in range(5): out.append(sample('cell', f'hotkey-digital-type-{k}-{r}', 'filled', key(r, *digital, (345, {'contact': 2}), (420, [k, 5]))))
        for k in (2, 4):
            for u in (0.4, 0.99): out.append(sample('cell', f'hotkey-content-{k}-{int(u * 100)}-{r}', 'filled', key(r, *digital, (345, {'contact': 2}), (420, [k, 5]), (640, {'any': u}))))
        out.append(sample('cell', f'hotkey-analog-object-{r}', 'filled', quick(2, (98, [1, 4]), (174, [1, 4])), key(r, *call, (270, [1, 3]), (345, {'any': 0.99}))))
    for i, (a, b) in enumerate((('A', ''), ('HELLO', ''), ('', 'WORLD'), ('ABCDEFGHIJKLMN', 'OPQRSTUVWXYZ01'), ('abc-xyz', '0123456789')), 1): out.append(sample('cell', f'power-on-text-{i}', 'new', win('optional', 1, ('Power-on Interface', 'Custom Char'), tab='Power-on'), ['press', 'optional', 'Power-on', 1, *[y for t, at in ((a, 163), (b, 180)) if t for y in ([331, at], {'type': t})]]))
    d = [r[1] for r in FILLED['DigitalContactList']]
    for i, (ns, gone) in enumerate((([d[0]], []), ([d[2]], []), ([d[0], d[1]], []), ([d[1], d[0]], []), (d[:3], []), (d[:3], [1]), (d[:3], [0]), ([d[0]], [0])), 1): out.append(sample('cell', f'friends-{i}', 'filled', ['friend', ns, gone]))
    return out
# ---- settings that could affect each other: both, in both orders
PAIRS = [('channel', '', 1, ('Channel Type', 'A-Analog'), ('Transmit Power', 'Low')), ('channel', '', 1, ('Channel Type', 'A+D TX A'), ('Color Code', '9')), ('channel', '', 1, ('Channel Type', 'D+A TX D'), ('Slot', 'Slot2')), ('channel', '', 1, ('DMR MODE', 'DCDM/Double Slot'), ('Slot', 'Slot2')), ('channel', '', 1, ('DMR MODE', 'DMO/simplex'), ('Transmit Frequency', '447.98750')),
    ('channel', '', 1, ('DMR MODE', 'DCDM TS split'), ('TDMA Adaptive', True)), ('channel', '', 1, ('Receive Frequency', '145.12500'), ('Transmit Frequency', '147.01250')), ('channel', '', 1, ('APRS Report Type', 'Analog'), ('APRS RX', True)), ('channel', '', 1, ('APRS Report Type', 'Digital'), ('APRS RX', True)), ('channel', '', 1, ('Extend Encryption Type', 'ARC4'), ('Random key', 'On')),
    ('channel', '', 1, ('Random key', 'On'), ('Multiple key', 'On')), ('channel', '', 1, ('Talk Around(Simplex)', True), ('Work Alone', True)), ('channel', '', 1, ('Call Confirmation', True), ('SMS Confirmation', True)), ('channel', '', 1, ('PTT Prohibit', True), ('Auto Scan', True)), ('channel', '', 1, ('Send Talker Alias', True), ('DataACK Disable', True)), ('channel', '', 1, ('Ranging', True), ('BT Hands Free', True)),
    ('channel', '', 2, ('CTCSS/DCS Decode', 'DCS'), ('CTCSS/DCS Encode', 'CTCSS')), ('channel', '', 2, ('Scrambler Set', '3.3k'), ('Compander', True)), ('channel', '', 2, ('Reverse', True), ('Compander', True)), ('channel', '', 2, ('Band Width', '12.5K'), ('Squelch Mode', 'Carrier')), ('channel', '', 2, ('Optional Signal', 'DTMF'), ('Custom CTCSS', '123.4')),
    ('optional', 'Work Mode', 1, ('Main Channel Set', 'B'), ('Sub-Channel Mode', 'On')), ('optional', 'Work Mode', 1, ('Display mode', 'Frequency'), ('Choose Working Mode', 'Professional mode')), ('optional', 'Power-on', 1, ('Power-on Password', 'On'), ('Power-on Password Char', '24682468')), ('optional', 'GPS/Ranging', 1, ('GPS', 'On'), ('GPS Mode', 'BDS')), ('optional', 'GPS/Ranging', 1, ('GPS Template Information', 'On'), ('GPS Template Text', 'Template pair')),
    ('optional', 'Auto repeater', 1, ('Auto Repeater A', 'Positive'), ('Auto Repeater B', 'Negative')), ('optional', 'Auto repeater', 1, ('Auto Roaming', 'On'), ('Auto Roaming Start Condition', 'Repeater Check')), ('optional', 'Digital Func', 1, ('Digital Monitor', 'Double Slot'), ('Digital Monitor CC', 'Any')), ('optional', 'Key Function', 1, ('Knob Lock', 'On'), ('Forced Lock Key', 'On')),
    ('alarm', '', 1, ('Analog Emergency Alarm', 'Both'), ('Analog Emergency ENI Send Select', 'Selected Channel')), ('alarm', '', 1, ('Digital Emergency Alarm', 'Transpond+LocalAlarm'), ('Digital Call Type', 'Group Call')), ('aprs', '', 1, ('Fixed Location Beacon', 'On'), ('North or South', 'N')), ('aprs', '', 1, ('Send Sub Tone', 'CTC'), ('CTCSS', '100.0')), ('aprs', '', 1, ('Send Sub Tone', 'DCS'), ('DCS', 'D754')),
    ('aprs', '', 1, ('Aprs Alt Data unit', 'Meter'), ('Aprs Alt Data', '123')), ('scan', '', 1, ('Revert Channel', 'Last Used'), ('Dwell Time[s]', '4.0')), ('5tone', '', 1, ('Stop Code', 'B'), ('First Tone Length After Stop[ms]', '500')), ('contact', '', 2, ('Call Type', 'All Call'), ('Name', 'PAIR'))]
def pairs():
    out = []
    for i, (w, tab, row, a, b) in enumerate(PAIRS, 1):
        for j, vs in enumerate(((a,), (b,), (a, b), (b, a))): out.append(sample('pair', f'{i:02}-{("a", "b", "ab", "ba")[j]}', 'filled', soft(w, row, vs, tab)))
        out.append(sample('pair', f'{i:02}-a-then-b', 'filled', soft(w, row, (a,), tab), soft(w, row, (b,), tab)))
    return out
# ---- options, bands, model, builds, and what saving itself does
ALL = ['gps', 'bluetooth', 'record', 'aprs', 'aprsrx', 'am', 'handset']
def program():
    out = []; s = lambda id, base, *steps: out.append(sample('program', id, base, *steps))
    for base in ('new', 'filled'):
        s(f'options-none-{base}', base, ['options', []]); s(f'mode-unique-{base}', base, ['mode', False]); s(f'extended-all-{base}', base, ['extended', [0, 1, 2, 3, 4]])
        for o in ALL: s(f'option-{o}-off-{base}', base, ['options', [x for x in ALL if x != o and (o, x) != ('bluetooth', 'handset')]])       # without Bluetooth the CPS takes the handset off too
        for x in ('zone_hide', 'talker_alias'):
            for b in ('All Checked', 'All UNChecked'): s(f'{x}-{slug(b)}-{base}', base, ['operation', x, b])
        s(f'plain-{base}', base); s(f'reopened-{base}', base, ['reopen']); s(f'reopened-twice-{base}', base, ['reopen'], ['reopen']); s(f'restarted-{base}', base, ['reopen'], ['restart'], ['last']); s(f'default-channel-{base}', base, ['default-channel', [['Color Code', '5'], ['Transmit Power', 'Low']]])
        for w, tab in (('channel', ''), ('optional', 'Display'), ('aprs', ''), ('alarm', ''), ('5tone', ''), ('dtmf', ''), ('2tone', ''), ('alias', '')): s(f'only-ok-{w}-{base}', base, win(w, 1, tab=tab))
    for o in ([], ['am'], ALL): s(f'new-with-options-{len(o)}', 'new', ['options', o], ['new'])
    s('new-after-new', 'new', ['new']); s('opened-after-filled', 'filled', ['open', 'new']); s('filled-after-filled', 'filled', ['open', 'filled']); s('new-after-filled', 'filled', ['new']); s('import-after-filled', 'filled', ['import', {'ContactTalkGroups': CONTACTS[:2]}]); s('filled-twice', 'filled', ['import', FILLED])
    for m in (0, 1):
        for b in range(14): s(f'band-{b + 1:02}-model-{m + 1}', 'new', ['band', m, b])
    for b in (0, 3, 7, 13): s(f'band-{b + 1:02}-filled', 'filled', ['band', 0, b])
    for b in (0, 6): s(f'band-{b + 1:02}-channels', 'new', ['band', 0, b], ['import', {'Channel': [G.channel(k, f'CH {k}', f, f) for k, f in enumerate(('145.00000', '430.00000', '446.00000'), 1)]}])
    return out
NO_SINGLE = set(); NO_HELD_BACK = set()      # fields that no such sample can hold; the plan gives the reasons
GROUPS = {'single': single, 'sweep': sweep, 'column': columns, 'records': records, 'edit': edits, 'text': texts, 'cell': cell_groups, 'pair': pairs, 'program': program}
def corrected():
    """samples that the CPS didn't let through as they were planned, by their names, with the steps that it takes; and samples that were added. See anytone-rdt-d578uv-deviations.md"""
    both = ('Priority Channel Select', SELECT[3]); eni = 'Emergency ENI Send Select'; tone = [('CTCSS/DCS Decode', 'CTCSS'), ('Optional Signal', 'DTMF')]; analog = [('Channel Type', 'A-Analog')]
    new = {'single-scan-Revert_Channel-b': [win('scan', 3, both, ('Revert Channel', 'Priority Channel Select2 + TalkBack'))], 'single-book-Name-b': [win('book', 2, ('Name', 'Book name of 15'))],
        'single-channel-Squelch_Mode-a': [win('channel', 1, *analog, *tone, ('Squelch Mode', 'Optional Signal'))], 'single-channel-Squelch_Mode-b': [win('channel', 5, *tone, ('Squelch Mode', 'CTC/DCS|Optional Signal'))]}
    for x, row, i in (('a', 1, 1), ('b', 3, 2)): new[f'single-channel-ARC4_Encryption_Code-{x}'] = [win('channel', row, ('Extend Encryption Type', 'ARC4'), ('ARC4 Encryption Code', [i, 3]))]
    for kind, n in (('Analog', 3), ('Digital', 4)):
        for x, i in (('a', 1), ('b', n - 1)): new[f'single-alarm-{kind}_Emergency_Channel-{x}'] = [win('alarm', 1, (f'{kind} {eni}', 'Assigned Channel'), (f'{kind} Emergency Channel', [i, n]))]
    more = [sample('single', 'channel-Squelch_Mode-needed-a', 'new', win('channel', 1, *analog, *tone)), sample('single', 'channel-Squelch_Mode-needed-b', 'filled', win('channel', 5, *tone))]
    more += [sample('sweep', f'revert-channel-{i + 1}', 'filled', win('scan', 1, ('Revert Channel', v))) for i, v in enumerate(K.CHOICES['scan']['Revert Channel']) if v not in ('Selected', 'Priority Channel Select2')]
    more += [sample('sweep', f'contact-private-alert-{i + 1}', 'filled', win('contact', 4, ('Call Alert', [i, 3]))) for i in (0, 2)]
    for name in ('channel', 'contact'):                       # the only lists whose menu offers Insert(Paste)
        for a, b in ((1, 2), (3, 1)): node = T.PLACES[name][0]; more.append(sample('edit', f'{name}-copy-{a}-insert-{b}', 'filled', ['menu', node, a, 'Copy'], ['menu', node, b, 'Insert(Paste)']))
    return new, more + [sample('sweep', f'alarm-time-{i + 1:03}', 'filled', win('alarm', 1, ('Analog Alarm Time[s]', [i, 255]))) for i in range(255) if i + 1 not in (86, 255)]
def wanted():
    """the samples that were added after the first round of the derivation. Those of number 16 fill all records of 5Tone themselves"""
    return [x if x['id'].startswith('wanted-16') else dict(x, steps=[ready(st) for st in x['steps']]) for x in importlib.import_module('anytone-rdt-d578uv-more').samples()]
def wanted_again():
    """the samples that were added a second time and for the last time"""
    return [dict(x, steps=[ready(st) for st in x['steps']]) for x in importlib.import_module('anytone-rdt-d578uv-more2').samples()]
def samples(what):
    """every sample of a kind, in a fixed order. held: the first set of those that were held back, held2: the second set, tick: those about one box of the window Channel, trial: a try of these. All of them are in files of their own"""
    if what in ('held', 'held2'): H = importlib.import_module('anytone-rdt-d578uv-held-back'); return [dict(x, steps=[ready(st) for st in x['steps']]) for x in H.samples(H.SECOND if what == 'held2' else H.FIRST)]
    if what == 'rehearsal3': return importlib.import_module('anytone-rdt-d578uv-third').rehearsal()
    if what == 'held3': return importlib.import_module('anytone-rdt-d578uv-held-back-3').samples()
    if what == 'thirdtry': return [dict(x, steps=[ready(st) for st in x['steps']]) for x in importlib.import_module('anytone-rdt-d578uv-third').trial()]
    if what in ('wanted3', 'wanted3try'): N = importlib.import_module('anytone-rdt-d578uv-wanted3'); return N.samples() if what == 'wanted3' else N.trial()
    if what in ('long', 'longtry'): L = importlib.import_module('anytone-rdt-d578uv-long'); return L.samples() if what == 'long' else L.trial()
    if what in ('tick', 'trial'): t = importlib.import_module('anytone-rdt-d578uv-tick'); return t.samples() if what == 'tick' else t.trial()
    out = [dict(x, steps=[ready(st) for st in x['steps']]) for f in GROUPS.values() for x in f()]; ids = [x['id'] for x in out]
    new, more = corrected(); out = [dict(x, steps=[ready(st) for st in new[x['id']]]) if x['id'] in new else x for x in out] + more; ids += [x['id'] for x in more]      # the added ones come last, so that the others keep their places
    if set(new) - set(ids): raise ValueError('a corrected sample that is not there')
    late = wanted() + wanted_again(); out += late; ids += [x['id'] for x in late]
    if len(set(ids)) != len(ids): raise ValueError(sorted({i for i in ids if ids.count(i) > 1})[:5])
    return out
