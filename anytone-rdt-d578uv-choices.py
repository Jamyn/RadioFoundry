# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The choices of every list box of the CPS, in the order of the list, as read from the windows of the main build. Keys are the window or the tab, and the label of the field.
The survey text and the generator both use it. A list with another number of choices than here stops the script."""
def span(a, b, step=1, form='{}'): return [form.format(v) for v in range(a, b + 1, step)]
def tenths(a, b): return [f'{v / 10:.1f}' for v in range(a, b + 1)]
SWITCH = ['Off', 'On']; TYPES = ['Private Call', 'Group Call', 'All Call']; SLOTS = ['Slot1', 'Slot2']
HOLD = span(1, 30, form='{}s') + ['30min', 'Infinite']; POWER = ['Low', 'Mid', 'High', 'Turbo']
COLORS = ['ORANGE', 'Red', 'Yellow', 'Green', 'Turquoise', 'Blue', 'White']
KEYS = ['Off', 'Voltage', 'Power', 'Talk Around', 'Reverse', 'Encrypt/Scram', 'Call', 'VFO/MR', 'Scan', 'AM/FM', 'Alarm', 'Record Switch', 'Record', 'SMS', 'Dial', 'GPS Information', 'Monitor', 'Main Channel Switch', *span(1, 6, form='Hot Key {}'),
        'Work Alone', 'Nuisance Delete', 'Digital Monitor', 'Sub CH On/Off', 'Priority Zone', 'VFO Scan', 'Enhanced Sound', 'LastCall Reply', 'Channel Type Switch', 'Ranging', 'Roaming', 'Channel Ranging', 'Max Volume', 'Slot Set', 'APRS Type Switch', 'Zone Select',
        'A Channel Mute', 'B Channel Mute', 'Roaming Setting', 'APRS Setting', 'Zone+', 'Zone-', 'exit', 'menu', 'Repeater', 'Speaker Mode', 'Ch.Name', 'Bluetooth', 'GPS', 'CDT Scan', 'TBST Send', 'APRS Send', 'Ana Aprs Info', 'GPS Roaming', 'NoiseReduc(R)', 'NoiseReduc(T)']
def keys(*without): return [k for k in KEYS if k not in without]
SHORT = keys('exit', 'menu'); LONG = keys('exit', 'menu', 'Alarm', 'Monitor', 'TBST Send')
CTCSS = [c + '' for c in ('62.5 67.0 69.3 71.9 74.4 77.0 79.7 82.5 85.4 88.5 91.5 94.8 97.4 100.0 103.5 107.2 110.9 114.8 118.8 123.0 127.3 131.8 136.5 141.3 146.2 151.4 156.7 159.8 162.2 165.5 167.9 171.3 173.8 177.3 179.9 183.5 186.2 189.9 192.8 196.6 '
          '199.5 203.5 206.5 210.7 218.1 225.7 229.1 233.6 241.8 250.3 254.1').split()]
FIVE = ['ZVEI1', 'ZVEI2', 'ZVEI3', 'PZVEI', 'DZVEI', 'PDZVEI', 'CCIR1', 'CCIR2', 'PCCIR', 'EEA', 'EURO SIGNAL', 'NATEL', 'MODAT', 'CCITT', 'EIA']; RESPONSE = ['None', 'Beep Tone', 'Beep Tone & Respond']
ZONES = [f'UTC{z}' for z in ('-12:00 -11:00 -10:00 -09:00 -08:00 -07:00 -06:00 -05:00 -04:00 -03:30 -03:00 -02:00 -01:00').split()] + ['UTC'] + [f'UTC{z}' for z in ('+01:00 +02:00 +03:00 +03:30 +04:00 +04:30 +05:00 +05:30 +05:45 +06:00 +07:00 +08:00 +08:30 +09:00 +10:00 +11:00 +12:00 +13:00').split()]
def same(choices, *labels): return {t: choices for t in labels}
CHOICES = {
    'Work Mode': {'Display mode': ['Channel', 'Frequency'], 'Main Channel Set': ['A', 'B'], 'Sub-Channel Mode': SWITCH, 'Choose Working Mode': ['Amateur mode', 'Professional mode']},
    'BT': {**same(SWITCH, 'BT On/Off', 'BT + int mic', 'BT + int spk', 'BT Ptt Hold', 'Bt Synchronization ShutDown Host'), **same(span(1, 5), 'BT MIC Gain', 'BT Spk Gain', 'Handset Mic Gain'), 'BT Hold Time': ['Off'] + span(1, 30, form='{}s') + ['Infinite'],
           'BT RX Delay': ['30ms'] + [t + 's' for t in tenths(10, 55)[::5]], 'Ptt Sleep Time': ['infinity'] + span(1, 4, form='{}min'), 'VoxLevel': span(1, 9), 'VoxDelay': tenths(5, 50)[::5], **same(span(0, 32), 'Bt Vol A', 'Bt Vol B'),
           **same(keys('exit', 'menu', 'Repeater'), 'Handset Short Key P1', 'Handset Short Key P2', 'Handset Short Key P3'), **same([k for k in LONG if k != 'Repeater'], *(f'Handset Long Key{i} P{j}' for i in (1, 2) for j in (1, 2, 3))),
           'Backlight Duration': ['Always', *span(5, 25, 5, '{}s'), *span(1, 5, form='{}min'), '15min', '35min', '45min', '1Hour'], 'UpDn Kind': ['Channel/frequency', 'Volume'], **same(['Off'] + span(1, 9), 'Rx Noise Reduction Level', 'Tx Noise Reduction Level')},
    'STE': {'STE Type Of CTCSS': ['Off', 'Silent', '120 Degree', '180 Degree', '240 Degree', '55HZ'], 'STE When No Signal': ['Off', '55.2Hz', '259.2Hz'], 'Ste Time': span(10, 1000, 10, '{}MS')},
    'AM/FM': {'AM/FM Function': ['Off', 'FM', 'AM(A)', 'AM(B)']},
    'Power Save': {'Auto Shutdown': ['Off', '10m', '30m', '60m', '120m'], 'Auto Shutdown Type': 2},
    'Key Function': {'Key Lock': ['Manual', 'Auto'], **same(SHORT, *(f'Short Key P{i}' for i in range(1, 7))), **same(KEYS, *(f'Short Key P{i}' for i in 'ABCD')), 'Short Key Push(CH selector)': keys('exit', 'menu', 'TBST Send'),
                     **same(LONG, *(f'Long Key P{i}' for i in '123456ABCD'), 'Long Key Push(CH selector)'), **same(SWITCH, 'Knob Lock', 'Keyboard Lock', 'Side Key Lock', 'Forced Lock Key'), 'Long Key Time[s]': span(1, 5)},
    'Other': {**same(SWITCH, 'Address Book Is Sent With Its Own Code', 'TOT Predict', 'Weather Alarm'), 'TOT': ['Off'] + span(30, 240, 30, '{}s'), 'TOT rekey time[s]': ['Off'] + span(1, 255), 'Language': ['English'],
              'Frequency Step': ['2.5K', '5K', '6.25K', '8.33K', '10K', '12.5K', '20K', '25K', '30K', '50K'], **same(['Off'] + span(1, 5), 'SQL Level(A)', 'SQL Level(B)'), 'TBST': ['1000Hz', '1450Hz', '1750Hz', '2100Hz'], 'Analog Call Hold Time[s]': span(0, 30),
              'Microphone Speaker Path': ['Master', 'Slave'], 'Fan Open': ['Ptt', 'temperature', 'BOTH'], 'Speaker Mode': ['Microphone', 'Radio', 'Both'], 'Encryption Type': ['Common', 'Extend Encryption'], 'Weather Channel': span(1, 10), 'HandOpMode': ['Serial port detection', 'Level detection']},
    'Digital Func': {**same(HOLD, 'Group Call Hold Time', 'Private Call Hold Time', 'Manual Dial -Group TG Hold Time', 'Manual Dial -Private TG Hold Time'), 'Voice header repetitions': span(2, 8), 'TX preamble duration': span(0, 2400, 60, '{}ms'),
                     **same(SWITCH, 'Filter Own ID In MissCall', 'Digital Remote Stun&Kill', 'Monitor Slot Hold', 'Remote Monitor'), 'Digital Monitor': ['Off', 'Single Slot', 'Double Slot'], **same(['Any', 'Same'], 'Digital Monitor CC', 'Digital Monitor ID'), 'SMS Format': ['M-SMS', 'H-SMS', 'DMR Standard']},
    'Power-on': {'Power-on Interface': ['Default Interface', 'Custom Char', 'Custom Picture'], **same(SWITCH, 'Power-on Password', 'Default Startup Channel')},
    'Alert Tone': {**same(['None', 'Ring'], 'SMS Alert', 'Call Alert'), **same(SWITCH, 'Digi Call ResetTone', 'Startup Sound', 'Ana Idle Channel Tone', 'plug-in recording tone'), 'Talk Permit': ['Off', 'Digital', 'Analog', 'Digital&Analog'],
                   'Key Tone': ['Off', *span(1, 8), 'With The Receive Tone A', 'With The Receive Tone B'], 'Digi Idle Channel Tone': ['Off', 'Type 1', 'Type 2', 'Type 3']},
    'Display': {'Brightness': span(1, 5), 'Backlight Delay of TX[s]': ['Off'] + span(1, 30), 'Menu Exit Time[s]': span(5, 60, 5), **same(SWITCH, 'Time Display', 'Call End Prompt Box', 'Display Current Contact', 'Show Last Call On Launch', 'Separate display', 'CH Switching Keeps Last Caller', 'Display channel type', 'Display time slot', 'Display color code', 'Volume Bar'),
                'Last Caller': ['Off', 'Display ID', 'Display Callsign', 'Show Both'], 'Call Display Mode': ['Name Based', 'Call Sign Based'], **same(COLORS, 'Call Sign Display Color', 'A Channel Name Color', 'B Channel Name Color', 'A Zone Name Colour', 'B Zone Name Colour'),
                'Display Channel Number': ['Actual Channel Number', 'Sequence Number In Zone'], 'Standby Char Color': ['White', 'Black', 'Orange', 'Red', 'Yellow', 'Green', 'Turquoise', 'Blue'], 'Standby BK Picture': ['Default', 'Custom1', 'Custom2'], 'Date Display Format': ['yyyy/m/d', 'd/m/yyyy']},
    'GPS/Ranging': {**same(SWITCH, 'GPS', 'Get GPS Positioning', 'GPS Template Information'), 'Time Zone': ZONES, 'Ranging Interval[s]': span(5, 255), 'Distance Unit': ['Metric', 'Inch System'], 'GPS Mode': ['GPS', 'BDS', 'GPS+BDS']},
    'VFO Scan': {'VFO Scan Type': ['TO', 'CO', 'SE']},
    'Auto repeater': {**same(['Off', 'Positive', 'Negative'], 'Auto Repeater A', 'Auto Repeater B'), **same(SWITCH, 'Repeater Check', 'Auto Roaming', 'Repeater mode'), 'Repeater check Interval Set': span(5, 50, 5), 'Repeater Check Reconnections': span(1, 3), 'Repeater Out of Range Notify': ['Off', 'Bell', 'Voice'],
                      'Out of Range Notify(Times)': span(1, 10), 'Auto Roaming Start Condition': ['Fixed time', 'Repeater Check'], 'Auto Roaming at Fixed Time[m]': span(1, 256), 'Roaming Effect Wait[s]': ['Off'] + span(1, 30), 'Rep Cc Limit': ['Off', 'Match Channel A Color Code', 'Match Channel B Color Code'],
                      **{f'Rep Slot Path{c}': ['Off', f'Channel {c} Fixed Time Slot 1', f'Channel {c} Fixed Time Slot 2'] for c in 'AB'}},
    'Record': {'Record Function': SWITCH},
    'Volume/Audio': {'Maximum Volume': ['Indoors'] + span(1, 8), 'Digi Mic Gain': span(1, 5), 'Enhanced Sound Quality': SWITCH, 'Ana Mic Gain': span(1, 5)},
    'channel': {'Channel Type': ['A-Analog', 'D-Digital', 'A+D TX A', 'D+A TX D'], 'Transmit Power': POWER, 'Busy Lock/TX Permit': ['Always', 'ChannelFree', 'Different Color Code', 'Same Color Code'], 'APRS Report Type': ['Off', 'Analog', 'Digital'],
                'DMR MODE': ['DMO/simplex', 'Repeater', 'DCDM/Double Slot', 'DCDM TS split'], **same(SWITCH, 'Exclude Channel From Roaming', 'Random key', 'Multiple key', 'SMS Forbid'), 'Color Code': span(0, 15), 'Slot': SLOTS, 'Extend Encryption Type': ['AES', 'ARC4'], 'TX Interrupt': ['Off', 'Low priority', 'High priority'],
                **same(['Off', 'CTCSS', 'DCS'], 'CTCSS/DCS Decode', 'CTCSS/DCS Encode'), 'Band Width': ['12.5K', '25K'], 'Squelch Mode': ['Carrier', 'CTCSS/DCS'], 'Scrambler Set': ['Off', '3.3k', '3.2k', '3.1k', '3k', '2.9k', '2.8k', '2.7k', '2.6k', '2.5k', '4.095k', '3.458k', 'customize'], 'Optional Signal': ['Off', 'DTMF', '2Tone', '5Tone'], 'PTT ID': ['Off', 'Start', 'End', 'Start&End']},
    'scan': {'Priority Channel Select': ['Off', 'Priority Channel Select1', 'Priority Channel Select2', 'Priority Channel Select1 + Priority Channel Select2'], 'Revert Channel': ['Selected', 'Selected + TalkBack', 'Priority Channel Select1', 'Priority Channel Select2', 'Last Called', 'Last Used', 'Priority Channel Select1 + TalkBack', 'Priority Channel Select2 + TalkBack'],
             **same(tenths(5, 50), 'Look Back Time A[s]', 'Look Back Time B[s]'), **same(tenths(1, 50), 'Dropout Delay Time[s]', 'Dwell Time[s]'), **same(HOLD, 'Digi Group Hold Times', 'Digi Pri Hold Times')},
    'roamch': {'Color Code': span(0, 15) + ['No Use'], 'Slot': SLOTS + ['No Use']},
    'am': {'Scan': ['Del', 'Add']}, 'fm': {'Scan': ['Del', 'Add']},
    'gpsroam': {'OnOff': SWITCH, 'Latitude Degree': span(0, 90), 'North or South': ['N', 'S'], 'Longtitude Degree': span(0, 180), 'East or West': ['E', 'W']},
    'contact': {'Call Type': TYPES}, 'digital': {'Call Type': TYPES, 'Call Alert': ['None', 'Ring', 'Online Alert']},
    'alias': {'Alias Display Priority': ['Off', 'Contact Alias', 'Air Alias'], 'Alias Data Format': ['ISO 8', 'ISO 7', 'Unicode']},
    'dtmf': {'DTMF Transmitting Time': [f'{n}Millisecond' for n in (50, 100, 200, 300, 500)], 'DTMF Interval Character': list('ABCD*#'), 'Group Code': ['Off', *'ABCD*#'], 'Decoding Response': RESPONSE, 'First Digit Time[ms]': span(0, 2500, 10), 'Pretime[ms]': span(10, 2500, 10), 'Auto Reset Time[s]': span(0, 250),
             'Time-Lapse After Encode[ms]': span(10, 2500, 10), 'PTT ID Pause Time[s]': ['Off'] + span(5, 250), 'D Code Pause': ['Off'] + span(1, 16, form='{}Second')},
    '2tone': {**same(tenths(5, 100), '1st Tone Duration[s]', '2nd Tone Duration[s]', 'Long Tone Duration[s]'), 'Gap Time[ms]': span(0, 2000, 100), 'Auto Reset Time[s]': span(0, 250)},
    '5tone': {'Information ID NO.': span(1, 16), 'Decode Standard': FIVE, 'Decoding Response': RESPONSE, 'Time Of Decode Tone[ms]': span(30, 100), 'Decode Time[ms]': span(0, 2000, 10), 'Pretime[ms]': span(10, 2550, 10), 'Auto Reset Time[s]': span(0, 250), 'Time-Lapse After Encode[ms]': span(10, 2550, 10), 'PTT ID Pause Time[s]': ['Off'] + span(5, 75),
              'Information Function Option': ['Squelch Off', 'Call All', 'Emergency Alarm', 'Remotely Kill', 'Remotely Stun', 'Remotely Wake Up', 'Msg Group'], 'First Tone Length[ms]': span(10, 2550, 10), 'Stop Code': ['Off', 'B', 'C', 'D', 'F'], 'Stop Time Length[ms]': 255, 'First Tone Length After Stop[ms]': span(0, 2500, 10),
              'BOT Standard': FIVE, 'BOT Time Of Tone[ms]': span(30, 100), 'EOT Standard': FIVE, 'EOT Time Of Tone[ms]': span(30, 100)},
    'aprs': {'Manual TX Interval[s]': span(0, 255), 'APRS Auto TX Interval[s]': ['Off'] + span(60, 3870, 15), **same(SWITCH, 'Support For Roaming', 'Fixed Location Beacon', 'PASS ALL', 'APRS TX Tone'), 'Aprs Alt Data unit': ['Feet', 'Meter'], 'AprsDisTime': span(3, 15, form='{}S') + ['Infinity'],
             **{f'Report Slot {i}': ['Channel Slot'] + SLOTS for i in range(1, 9)}, **{f'Call Type {i}': TYPES for i in range(1, 9)}, 'Repeater Activation Delay[ms]': ['Off'] + span(100, 1000, 100), 'North or South': ['N', 'S'], 'East or West Hemisphere': ['E', 'W'],
             'Transmit Delay[ms]': span(0, 5100, 20), **same(['0'] + span(-15, -1)[::-1], 'TOCALL SSID', 'Your SSID'), 'Send Sub Tone': ['Off', 'CTC', 'DCS'], 'CTCSS': CTCSS, 'DCS': [f'D{n:03o}' for n in range(512)], 'Prewave Time[ms]': span(0, 2550, 10), 'Transmit Power': POWER, 'Ana AprsTx': ['Narrow', 'Wide']},
    'alarm': {'Analog Emergency Alarm': ['Alarm', 'Transpond+Background', 'Transpond+Alarm', 'Both'], 'Digital Emergency Alarm': ['Alarm', 'Transpond+Background', 'Transpond+NoLocalAlarm', 'Transpond+LocalAlarm'], **same(span(1, 255), 'Digital Alarm Time[s]', 'Digital Duration of TX[s]', 'Digital Duration of RX[s]'),
              **same(['Assigned Channel', 'Selected Channel'], 'Analog Emergency ENI Send Select', 'Digital Emergency ENI Send Select'), **same(['Continuous'] + span(1, 255), 'Analog Emergency Cycle', 'Digital Emergency Cycle'), 'Digital Call Type': TYPES,
              'Work Alone Response Time': span(1, 256, form='{}m'), 'Work Alone Warning Time': span(1, 256, form='{}s'), 'Work Alone Response': ['Key', 'Voice Transmit']},
}
