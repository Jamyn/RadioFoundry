# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The lists of a codeplug as the CSV files that the CPS imports and exports itself. All names, callsigns, numbers and frequencies are made up."""
import csv, os
FILES = ['Channel', 'RadioIDList', 'Zone', 'ScanList', 'AnalogAddressBook', 'ContactTalkGroups', 'PrefabricatedSMS', 'FM', 'ReceiveGroupCallList', '5ToneEncode', '2ToneEncode', 'DTMFEncode', 'HotKey_QuickCall', 'HotKey_State', 'HotKey_HotKey', 'DigitalContactList',
         'AutoRepeaterOffsetFrequencys', 'RoamingChannel', 'RoamingZone', 'APRS', 'AMAir', 'GPSRoaming', 'AESEncryptionCode', 'ARC4EncryptionCode']
def columns(t): return [c.strip() for c in t.split(';')]
HEAD = {
    'Channel': columns('No.; Channel Name; Receive Frequency; Transmit Frequency; Channel Type; Transmit Power; Band Width; CTCSS/DCS Decode; CTCSS/DCS Encode; Contact; Contact Call Type; Contact TG/DMR ID; Radio ID; Busy Lock/TX Permit; Squelch Mode; Optional Signal; DTMF ID; 2Tone ID; 5Tone ID; PTT ID; '
                       'Color Code; Slot; Scan List; Receive Group List; PTT Prohibit; Reverse; TDMA; TDMA Adaptive; AES Digital Encryption; Digital Encryption; Call Confirmation; Talk Around(Simplex); Work Alone; Custom CTCSS; 2TONE Decode; Ranging; Simplex; APRS RX; Analog APRS PTT Mode; Digital APRS PTT Mode; '
                       'APRS Report Type; Digital APRS Report Channel; Correct Frequency[Hz]; SMS Confirmation; Exclude Channel From Roaming; DMR MODE; DataACK Disable; R5toneBot; R5ToneEot; Auto Scan; Send Talker Alias; ARC4; ex_emg_kind'),
    'RadioIDList': columns('No.; Radio ID; Name; Name'),
    'Zone': columns('No.; Zone Name; Zone Channel Member; Zone Channel Member RX Frequency; Zone Channel Member TX Frequency; A Channel; A Channel RX Frequency; A Channel TX Frequency; ; B Channel RX Frequency; B Channel TX Frequency') + ['Zone Hide '],
    'ScanList': columns('No.; Scan List Name; Scan Channel Member; Scan Channel Member RX Frequency; Scan Channel Member TX Frequency; Scan Mode; Priority Channel Select; Priority Channel 1; Priority Channel 1 RX Frequency; Priority Channel 1 TX Frequency; Priority Channel 2; Priority Channel 2 RX Frequency; '
                        'Priority Channel 2 TX Frequency; Revert Channel; Look Back Time A[s]; Look Back Time B[s]; Dropout Delay Time[s]; Dwell Time[s]'),
    'AnalogAddressBook': columns('No.; Number; Name'), 'ContactTalkGroups': columns('No.; Radio ID; Name; Call Type; Call Alert'), 'PrefabricatedSMS': columns('No.; Text'), 'FM': columns('No.; Frequency[MHz]; Scan'), 'ReceiveGroupCallList': columns('No.; Group Name; Contact; Contact TG/DMR ID'),
    '5ToneEncode': columns('NO.; Encode ID; Encode Standard; Time Of Encode Tone[ms]; Name'), '2ToneEncode': columns('NO.; 1st Tone Frequency[Hz]; 2nd Tone Frequency[Hz]; Name'), 'DTMFEncode': columns('DTMF ID; DTMF Encode'), 'HotKey_QuickCall': columns('No.; Operation Type; Call ID'), 'HotKey_State': columns('No.; State Content'),
    'HotKey_HotKey': columns('Key; Mode; Menu; Call Type; Call Object; Call Object Call Type; Call Object TG/DMR ID; Digi Call Type; Content'), 'DigitalContactList': columns('No.; Radio ID; Callsign; Name; City; State; Country; Remarks; Call Type; Call Alert'), 'AutoRepeaterOffsetFrequencys': columns('No.; Offset Frequency'),
    'RoamingChannel': columns('No.; Receive Frequency; Transmit Frequency; Color Code; Slot; Name'), 'RoamingZone': columns('No.; Name; Roaming Channel Member'), 'AMAir': columns('No.; Frequency[MHz]; Scan; Name'),
    'GPSRoaming': columns('OnOff; Zone; Latitude Degree; North or South; Longtitude Degree; East or West; Latitude Minute; Latitude Minute1; Longtitude Minute; Longtitude Minute1; Radius(Meter)'), 'AESEncryptionCode': columns('id; num; aeskey'), 'ARC4EncryptionCode': columns('id; aeskey'),
    'APRS': columns('Manual TX Interval[s]; APRS Auto TX Interval[s]; Support For Roaming; Fixed Location Beacon; LatiDegree; LatiMinInt; LatiMinMark; North or South; LongtiDegree; LongtiMinInt; LongtiMinMark; East or West Hemisphere') + [f'{n}{i}' for i in range(1, 9) for n in ('channel', 'slot', 'Aprs Tg', 'Call Type')]
            + columns('APRS TG; Call Type; Repeater Activation Delay[ms]; APRS TX Tone; TOCALL; TOCALL SSID   (default is 0); Your Call Sign; Your SSID; APRS Symbol Table; APRS Map Icon; Digipeater Path; Enter Your Sending Text; Transmission Frequency [MHz]; Transmit Delay[ms]; Send Sub Tone; CTCSS; DCS; Prewave Time[ms]; Transmit Power; ')
            + [f'{n}{i}' for i in range(1, 33) for n in ('Receive Filter', 'Call Sign', 'SSID')] + columns('POSITION; MIC-E; OBJECT; ITEM; MESSAGE; WX REPORT; NMEA REPORT; STATUS REPORT; OTHER') + [f'Transmission Frequency{i}' for i in range(8)],
}
def row(name, start, **changes):
    """a line of a list: the values of start, but for the columns that are changed. A column that the list doesn't have is an error"""
    r = dict(zip(HEAD[name], start)); bad = set(changes) - set(r)
    if bad or len(start) != len(HEAD[name]): raise ValueError(f'{name}: {bad or len(start)}')
    return [str(v) for v in {**r, **changes}.values()]
def channel(no, name, rx, tx, **changes):
    return row('Channel', f'{no}|{name}|{rx}|{tx}|D-Digital|High|12.5K|Off|Off|Contact 1|Group Call|1||Always|Carrier|Off|1|1|1|Off|1|1|None|None|Off|Off|Off|Off|Normal Encryption|Off|Off|Off|Off|251.1|0|Off|Off|Off|Off|Off|Off|1|0|Off|0|0|0|0|0|0|0|0|0'.split('|'), **changes)
def aprs(**changes):
    start = '0 0 0 0 23 0 0 0 113 0 0 0'.split() + ['0'] * 32 + ['1', '0', '0', '0', 'ZZTEST', '0', 'ZZ0ZZZ', '0', '/', '[', 'WIDE1-1,WIDE2-1', 'MADE UP', '145', '0', '0', '0', '17', '0', '0', '0'] + ['0', '', '16'] * 32 + ['0'] * 17
    r = dict(enumerate(start))
    for k, v in changes.items(): r[HEAD['APRS'].index(k) if isinstance(k, str) else k] = str(v)
    return list(r.values())
def write(folder, data):
    """data: the lines of every list, without the heads. A list that is missing isn't written and isn't imported"""
    names = [n for n in FILES if n in data]
    for n in names:
        if any(len(r) != len(HEAD[n]) for r in data[n]): raise ValueError(n)
        with open(os.path.join(folder, n + '.CSV'), 'w', encoding='cp1252', newline='') as f: csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator='\r\n').writerows([HEAD[n] + [''] * (n == 'RoamingZone'), *data[n]])
    with open(os.path.join(folder, 'all.LST'), 'w', encoding='cp1252', newline='') as f: f.write(f'{len(names)}\r\n' + ''.join(f'{FILES.index(n)},"{n}.CSV"\r\n' for n in names))
def read(path):
    with open(path, encoding='cp1252', errors='replace', newline='') as f: return [r for r in csv.reader(f)]
def compare(a, b):
    """what differs between the lists that were written and those that the CPS exports: (list, line, column, written, exported)"""
    out = []
    for n in FILES:
        p, q = os.path.join(a, n + '.CSV'), os.path.join(b, n + '.CSV')
        if not os.path.exists(p): continue
        if not os.path.exists(q): out.append((n, 'not exported')); continue
        x, y = read(p), read(q)
        if len(x) != len(y): out.append((n, 'lines', len(x) - 1, len(y) - 1))
        for i, (r, s) in enumerate(zip(x, y)):
            for j in range(max(len(r), len(s))):
                u, v = (t[j] if j < len(t) else None for t in (r, s))
                if u != v: out.append((n, i, x[0][j] if j < len(x[0]) else j, u, v))
    return out
def pilot():
    """a small codeplug with every list filled"""
    ch = [channel(1, 'IMPORT ONE', '441.00000', '446.00000', Contact='TG ALPHA', **{'Contact TG/DMR ID': 4660, 'Color Code': 7, 'Slot': 2, 'Radio ID': 'ID ALPHA', 'Scan List': 'SCAN ALPHA', 'Receive Group List': 'GROUP ALPHA'}),
          channel(2, 'IMPORT TWO', '145.50000', '144.90000', **{'Channel Type': 'A-Analog', 'Transmit Power': 'Low', 'Band Width': '25K', 'CTCSS/DCS Decode': '88.5', 'CTCSS/DCS Encode': 'D023N', 'Squelch Mode': 'CTCSS/DCS', 'Busy Lock/TX Permit': 'Off', 'PTT Prohibit': 'On'}),
          channel(3, 'IMPORT THREE', '433.12500', '433.12500', **{'Contact': 'TG BETA', 'Contact TG/DMR ID': 22136, 'Transmit Power': 'Turbo', 'Simplex': 'On', 'DMR MODE': 1}), channel(7, 'IMPORT SEVEN', '434.00000', '434.00000')]
    m = '441.00000|145.50000'; t = '446.00000|144.90000'
    return {'Channel': ch, 'RadioIDList': [['1', '1234561', 'ID ALPHA', ''], ['2', '1234562', 'ID BETA', '']], 'ContactTalkGroups': [['1', '1', 'Contact 1', 'Group Call', 'None'], ['2', '4660', 'TG ALPHA', 'Group Call', 'Ring'], ['3', '22136', 'TG BETA', 'Private Call', 'None'], ['4', '16777215', 'TG ALL', 'All Call', 'None']],
            'Zone': [['1', 'ZONE ALPHA', 'IMPORT ONE|IMPORT TWO', m, t, 'IMPORT ONE', '441.00000', '446.00000', 'IMPORT TWO', '145.50000', '144.90000', '0'], ['2', 'ZONE BETA', 'IMPORT TWO|IMPORT ONE', '145.50000|441.00000', '144.90000|446.00000', 'IMPORT TWO', '145.50000', '144.90000', 'IMPORT ONE', '441.00000', '446.00000', '1']],
            'ScanList': [['1', 'SCAN ALPHA', 'IMPORT ONE|IMPORT TWO', m, t, 'Off', 'Priority Channel Select1', 'IMPORT ONE', '441.00000', '446.00000', 'Off', '', '', 'Selected', '2.0', '3.0', '2.9', '2.8']], 'AnalogAddressBook': [['1', '5551', 'BOOK ALPHA'], ['2', '5552', 'BOOK BETA']],
            'PrefabricatedSMS': [['1', 'Made up message one'], ['2', 'Made up message two']], 'FM': [['1', '88.000', 'Add'], ['2', '99.500', 'Del']], 'ReceiveGroupCallList': [['1', 'GROUP ALPHA', 'TG ALPHA|TG BETA', '4660|22136']], '5ToneEncode': [['1', '12345', 'ZVEI1', '70', 'FIVE A']],
            '2ToneEncode': [['1', '600.0', '700.0', 'TWO A']], 'DTMFEncode': [['1', '123A'], ['2', '456B']], 'HotKey_QuickCall': [['1', 'Analog', '1'], ['2', 'Off', 'Off'], ['3', 'Off', 'Off'], ['4', 'Off', 'Off']], 'HotKey_State': [['1', 'STATE ALPHA'], ['2', 'STATE BETA']],
            'HotKey_HotKey': [[str(i), 'Menu', 'SMS', 'Analog', 'Off', '', 'Group Call', '', 'Off'] for i in range(1, 25)], 'DigitalContactList': [['1', '1234567', 'ZZ0ZZA', 'PERSON ALPHA', 'Nowhere', 'NoState', 'NoLand', 'none', 'Private Call', 'None'], ['2', '1234568', 'ZZ0ZZB', 'PERSON BETA', 'Elsewhere', 'NoState', 'NoLand', '', 'Private Call', 'None']],
            'AutoRepeaterOffsetFrequencys': [['1', '0.60000'], ['2', '5.00000']], 'RoamingChannel': [['1', '441.00000', '446.00000', '3', 'Slot1', 'ROAM ALPHA'], ['2', '442.00000', '447.00000', '4', 'Slot2', 'ROAM BETA']], 'RoamingZone': [['1', 'RZONE ALPHA', 'ROAM ALPHA|ROAM BETA']], 'APRS': [aprs(**{'LatiDegree': 12, 'Manual TX Interval[s]': 5})],
            'AMAir': [['1', '118.0000', '1', 'AIR ALPHA'], ['2', '120.5000', '0', 'AIR BETA']], 'GPSRoaming': [['1', '0', '12', '0', '34', '1', '12.00', '34.00', '45.00', '56.00', '1000']] + [['0'] * 6 + ['00.00'] * 4 + ['0'] for _ in range(31)],
            'AESEncryptionCode': [['1', '256', '0123456789ABCDEF' * 4]], 'ARC4EncryptionCode': [['1', '0123456789']]}
