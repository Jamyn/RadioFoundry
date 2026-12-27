# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""For every field of the windows: which values are valid, two test values for the samples that change one field, and random values from a seed. All of them are made up."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); T = importlib.import_module('anytone-rdt-d578uv-table'); K = importlib.import_module('anytone-rdt-d578uv-choices')
PLAIN = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 abcdefghijklmnopqrstuvwxyz-+*/#.'
def word(r, low, high, letters=PLAIN):
    n = r.randint(low, high); return ''.join(r.choice(letters) for _ in range(n)).strip().ljust(low, 'X') if letters is PLAIN else ''.join(r.choice(letters) for _ in range(n))
def text(n, a, b): return dict(a=a, b=b, random=lambda r: word(r, 1, n), most=n, free=True)      # free: takes any letters
def digits(n, a, b, letters='0123456789', low=1): return dict(a=a, b=b, random=lambda r: word(r, low, n, letters), most=n)
def number(low, high, a, b, step=1, form='{}'): return dict(a=a, b=b, random=lambda r: form.format(r.randrange(low, high + 1, step)), low=form.format(low), high=form.format(high))
def mhz(low, high, a, b, step=625): return dict(a=a, b=b, random=lambda r: f'{r.randrange(low * 100000, high * 100000, step) / 100000:.5f}', low=f'{low:.5f}', high=f'{high:.5f}')
UHF = mhz(400, 480, '431.02500', '447.98750'); VHF = mhz(136, 174, '145.12500', '161.07500'); HEX = '0123456789ABCDEF'; TONE = '0123456789ABCD*#'
TONES = {t: number(0, 3000, '750', '1250', 10) if 'Frequency' in t else number(0, 200, '40', '170', 10) for c in (*T.OPTIONAL['Alert Tone'].values(), *T.OPTIONAL['Alert Tone 1'].values()) for t in c.values() if 'Tone Frequency' in t or 'Tone Period' in t}
TEXTS = {
    'Power-on': {'Power-on Password Char': digits(8, '1357', '24682468')}, 'Alert Tone': {t: v for t, v in TONES.items() if t in {x for c in T.OPTIONAL['Alert Tone'].values() for x in c.values()}}, 'Alert Tone 1': {t: v for t, v in TONES.items() if t in {x for c in T.OPTIONAL['Alert Tone 1'].values() for x in c.values()}},
    'GPS/Ranging': {'GPS Template Text': text(32, 'Template one', 'TEMPLATE TWO 0123456789 abcdefgh')},
    'VFO Scan': {'VFO Scan Start Freq(UHF)': mhz(400, 435, '410.02500', '425.12500'), 'VFO Scan End Freq(UHF)': mhz(440, 480, '460.05000', '471.38750'), 'VFO Scan Start Freq(VHF)': mhz(136, 150, '140.02500', '146.50000'), 'VFO Scan End Freq(VHF)': mhz(152, 174, '160.02500', '169.98750')},
    'Auto repeater': {'Min Freq Of Auto Repeater(VHF)': mhz(136, 150, '144.02500', '139.50000'), 'Max Freq Of Auto Repeater(VHF)': mhz(152, 174, '158.02500', '165.98750'), 'Min Freq Of Auto Repeater(UHF)': mhz(400, 435, '412.02500', '430.00000'), 'Max Freq Of Auto Repeater(UHF)': mhz(440, 480, '450.05000', '472.38750')},
    'channel': {'Channel Name': text(16, 'NAME ALPHA', 'Name beta 16 ch.'), 'Receive Frequency': UHF, 'Transmit Frequency': UHF, 'Correct Frequency[Hz]': number(10, 1270, '120', '1270', 10), 'Custom CTCSS': number(620, 2600, '88.8', '234.5') | dict(random=lambda r: f'{r.randint(620, 2600) / 10:.1f}', low='62.0', high='260.0')},
    'zone': {'Zone Name': text(16, 'ZONE X', 'Zone name of 16c')}, 'scan': {'Scan List Name': text(16, 'SCAN X', 'Scan name of 16c')}, 'roamzone': {'Roaming Zone Name': text(16, 'RZONE X', 'Roam zone of 16c')}, 'group': {'Receive Group Name': text(16, 'GROUP X', 'Group name of 16')},
    'roamch': {'Receive Frequency': UHF, 'Transmit Frequency': UHF, 'Name': text(16, 'ROAM X', 'Roam name of 16c')}, 'am': {'Frequency[MHz]': dict(a='121.50000', b='136.97500', random=lambda r: f'{r.randrange(10800000, 13697500, 2500) / 100000:.5f}', low='108.00000', high='145.00000'), 'Name': text(16, 'AIR X', 'Air name of 16ch')},
    'fm': {'Frequency[MHz]': dict(a='91.30', b='107.90', random=lambda r: f'{r.randrange(8800, 10800, 5) / 100:.2f}', low='88.00', high='108.00')},
    'gpsdeg': {'Latitude Degree': dict(a='21.34567', b='67.89012', low='0.00000', high='90.00000', random=lambda r: f'{r.randint(0, 8999999) / 100000:.5f}'), 'Longtitude Degree': dict(a='43.21098', b='156.78901', low='0.00000', high='180.00000', random=lambda r: f'{r.randint(0, 17999999) / 100000:.5f}')},
    'gpsroam': {'Latitude Minute': number(0, 5999, '12.34', '59.99') | dict(random=lambda r: f'{r.randint(0, 59):02}.{r.randint(0, 99):02}'), 'Longtitude Minute': number(0, 5999, '21.43', '01.02') | dict(random=lambda r: f'{r.randint(0, 59):02}.{r.randint(0, 99):02}'), 'Radius': number(1, 30000, '1500', '32000')},
    'radioid': {'Radio ID': number(1, 16776415, '1234567', '16776415'), 'Radio ID Name': text(26, 'RADIO X', 'Radio name of 26 letters..')}, 'contact': {'Name': text(16, 'CONTACT X', 'Contact of 16 ch'), 'TG/DMR ID': number(1, 16776415, '91234', '16776415')},
    'digital': {'Name': text(16, 'PERSON X', 'Person of 16 cha'), 'TG/DMR ID': number(1, 16776415, '1234599', '16776415'), 'City': text(15, 'CITY X', 'City of 15 char'), 'Repeater Number': digits(8, 'ZZ0ZZX', 'ZZ9ZZXYZ', 'QZ0123456789'), 'State/Prov': text(16, 'STATE X', 'State of 16 char'), 'Country': text(16, 'LAND X', 'Land of 16 chars'), 'Remarks': text(16, 'REMARK X', 'Remark of 16 cha')},
    'sms': {'Content': text(100, 'Made up text one', 'Made up text two, which is longer than the others: 0123456789 ABCDEFGHIJKLMNOPQRSTUVWXYZ')}, 'code': {'Encryption Id': digits(4, '1234', 'BEEF', HEX, 4), 'Encryption Key': digits(4, '4321', 'C0DE', HEX, 4)},
    'aes': {'Encryption Id': number(1, 255, '7', '255'), 'Encryption Key': digits(64, '00112233445566778899AABBCCDDEEFF' * 2, 'FEDCBA9876543210' * 4, HEX, 64)}, 'arc4': {'No.': number(1, 255, '7', '255'), 'Encryption ID': digits(10, '1122334455', 'FEDCBA9876', HEX, 10)},
    'offset': {'Offset Frequency[MHz]': mhz(0, 60, '0.60000', '7.60000')}, 'book': {'Number': digits(9, '5550123', '987654321'), 'Name': text(15, 'BOOK X', 'Book name of 15')},
    'dtmf': {'DTMF Self ID': digits(3, '123', '987', low=3), **{f'M{i}': digits(14, f'12{i}', '1234567890ABCD', TONE) for i in range(1, 17)}, 'PTT ID Starting(BOT)': digits(16, '1470', '0123456789ABCD*#', TONE), 'PTT ID Ending(EOT)': digits(16, '2580', '#*DCBA9876543210', TONE), 'Remotely Kill': digits(16, '3690', '13579ABCD02468*#', TONE), 'Remotely Stun': digits(16, '7410', '02468*#13579ABCD', TONE)},
    '5tone': {'Self ID': digits(7, '12345', '7654321'), 'Information ID': digits(7, '23456', '7777123'), 'Information Function Name': text(7, 'INFO X', 'Infofun'), 'BOT Encode ID': digits(12, '34567', '123456789012'), 'EOT Encode ID': digits(12, '45678', '210987654321'), **{f'5TONE Dec Units {i}': None for i in range(1, 8)}},
    'aprs': {'Aprs Alt Data': number(0, 9999, '123', '9876'), 'Latitude': dict(a='12.34567', b='78.90123', random=lambda r: f'{r.randint(0, 8999999) / 100000:.5f}'), 'Longitude': dict(a='23.45678', b='167.89012', random=lambda r: f'{r.randint(0, 17999999) / 100000:.5f}'), **{f'APRS TG {i}': number(1, 16776415, str(50000 + i), str(16776000 + i)) for i in range(1, 9)},
             **{f'Transmission Frequency{i}[MHz]': mhz(136, 174, f'144.8{i}000', f'146.{i}2500') for i in range(1, 9)}, 'TOCALL': digits(6, 'ZZT001', 'QQQ999', 'QZ0123456789'), 'Your Call Sign': digits(6, 'ZZ0ZZX', 'QQ9QQZ', 'QZ0123456789'), 'APRS Symbol Table': digits(1, '\\', 'A', '/\\ABCDEFG0123456789'), 'APRS Map Icon': digits(1, '>', '-', '>-[_#&\'(kjY'),
             'Digipeater Path': text(20, 'WIDE1-1', 'WIDE2-2,WIDE3-3'), 'Enter Your Sending Text': text(60, 'Made up beacon', 'Made up beacon text with more letters, 0123456789 to 60 char')},
    'alarm': {'Digital TG/DMR ID': number(1, 16776415, '4660', '16776415')},
}
SHOWN = {('device', 'Model'), ('device', 'Band'), ('device', 'Version'), ('5tone', 'standard (shown only)'), ('friend', 'found contacts'), ('friend', 'DMR ID (search)'), ('friend', 'Name (search)'), ('friend', 'Call Sign (search)'), ('roamch', 'fast select')}      # shown or used for searching, not kept in a codeplug as such
def fields():
    """(window, tab or '', label) of every field of the table"""
    return [('optional', tab, t) for tab, w in T.OPTIONAL.items() for c in w.values() for t in c.values()] + [(n, '', t) for n, w in T.WINDOWS.items() for c in w.values() for t in c.values() if (n, t) not in {('gpsdeg', 'OnOff'), ('gpsdeg', 'Zone'), ('gpsdeg', 'Radius')}]
TICKS = {'PTT Prohibit', 'APRS RX', 'Talk Around(Simplex)', 'Work Alone', 'Auto Scan', 'DataACK Disable', 'Send Talker Alias', 'TDMA Adaptive', 'Call Confirmation', 'SMS Confirmation', 'Ranging', 'BT Hands Free', 'Compander', 'Reverse', 'Zone Hide', 'Side Tone', 'PTT ID', 'Disp AnyId', 'Receive Alarm',
         'POSITION', 'MIC-E', 'OBJECT', 'ITEM', 'MESSAGE', 'WX REPORT', 'NMEA REPORT', 'STATUS REPORT', 'OTHER', *(f'5TONE Dec Units {i}' for i in range(1, 8))}
def kind(window, tab, label):
    """list, text, tick, other (a list whose choices depend on other lists or settings) or shown"""
    name = tab or window
    if (window, label) in SHOWN: return 'shown'
    if isinstance(K.CHOICES.get(name, {}).get(label), list): return 'list'
    if TEXTS.get(name, {}).get(label): return 'text'
    return 'tick' if label in TICKS and (window, label) != ('channel', 'PTT ID') else 'other'
