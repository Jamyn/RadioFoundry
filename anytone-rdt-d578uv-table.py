# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The fields of every window of the CPS, by the place of their white area in the window (left: top label). Typed from the windows of the main build with all annex options on.
Survey and generator both use it: a field at another place, or one that is missing here, stops the script."""
def rows(top, step, *labels): return {top + step * i: t for i, t in enumerate(labels) if t}
def column(text):
    """'136 Display mode; 160 VF/MR(A)' -> {136: 'Display mode', ...}"""
    return {int(y): t for y, t in (p.strip().split(' ', 1) for p in text.split(';'))}
TONES = ('First', 'Second', 'Third', 'Fourth', 'Fifth')
def tone(name, x1, x2, top): return {x1: rows(top, 24, *(f'{name}, {t} Tone Frequency[Hz]' for t in TONES)), x2: rows(top, 24, *(f'{name}, {t} Tone Period[10ms]' for t in TONES))}
def join(*parts):
    out = {}
    for p in parts:
        for x, c in p.items(): out.setdefault(x, {}).update(c)
    return out
OPTIONAL = {
    'Work Mode': {333: rows(136, 24, 'Display mode', 'VF/MR(A)', 'MEM Zone(A)', 'VF/MR(B)', 'MEM Zone(B)', 'Main Channel Set', 'Sub-Channel Mode', 'Choose Working Mode')},
    'BT': {165: column('160 BT On/Off; 184 BT + int mic; 208 BT + int spk; 232 BT MIC Gain; 256 BT Spk Gain; 280 BT Hold Time; 304 BT RX Delay; 328 BT Ptt Hold; 352 Ptt Sleep Time; 403 VoxLevel; 427 VoxDelay; 456 Bt Vol A; 480 Bt Vol B'),
           525: column('144 Handset Short Key P1; 168 Handset Short Key P2; 192 Handset Short Key P3; 216 Handset Long Key1 P1; 240 Handset Long Key1 P2; 264 Handset Long Key1 P3; 288 Handset Long Key2 P1; 312 Handset Long Key2 P2; 336 Handset Long Key2 P3; '
                       '360 Handset Mic Gain; 408 Backlight Duration; 432 UpDn Kind; 456 Rx Noise Reduction Level; 480 Tx Noise Reduction Level; 504 Bt Synchronization ShutDown Host')},
    'STE': {333: rows(136, 24, 'STE Type Of CTCSS', 'STE When No Signal', 'Ste Time')},
    'AM/FM': {333: rows(136, 24, 'AM/FM Function', 'FM VFO/MEM', 'FM Work Channel', 'FM Monitor'), 341: column('272 AM VFO/MEM; 312 AM Work Channel; 352 AmOffset; 384 Am SqLevel')},
    'Power Save': {333: rows(136, 24, 'Auto Shutdown', 'Auto Shutdown Type')},
    'Key Function': {205: rows(136, 24, 'Key Lock', *('Short Key ' + k for k in ('P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'PA', 'PB', 'PC', 'PD', 'Push(CH selector)')), 'Knob Lock', 'Keyboard Lock', 'Side Key Lock', 'Forced Lock Key', 'Long Key Time[s]'),
                     549: rows(160, 24, *('Long Key ' + k for k in ('P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'PA', 'PB', 'PC', 'PD', 'Push(CH selector)')))},
    'Other': {229: {**rows(136, 24, 'Address Book Is Sent With Its Own Code', 'TOT', 'TOT rekey time[s]', 'TOT Predict', 'Language', 'Frequency Step', 'SQL Level(A)', 'SQL Level(B)', 'TBST', 'Analog Call Hold Time[s]'), **column('400 Priority Zone A; 424 Priority Zone B; 496 Weather Alarm')},
              549: rows(136, 24, 'Microphone Speaker Path', 'Fan Open', 'Speaker Mode', 'Encryption Type', 'Weather Channel', 'HandOpMode')},
    'Digital Func': {333: column('136 Group Call Hold Time; 160 Private Call Hold Time; 189 Manual Dial -Group TG Hold Time; 216 Manual Dial -Private TG Hold Time; 240 Voice header repetitions; 264 TX preamble duration; 288 Filter Own ID In MissCall; '
                                 '312 Digital Remote Stun&Kill; 336 Digital Monitor; 360 Digital Monitor CC; 384 Digital Monitor ID; 408 Monitor Slot Hold; 432 Remote Monitor; 456 SMS Format')},
    'Power-on': {325: column('128 Power-on Interface; 208 Power-on Password; 232 Power-on Password Char; 272 Default Startup Channel; 296 Startup Zone A; 320 Startup Channel A; 344 Startup Zone B; 368 Startup Channel B')},
    'Alert Tone': join({197: rows(136, 24, 'SMS Alert', 'Call Alert', 'Digi Call ResetTone', 'Talk Permit', 'Key Tone', 'Digi Idle Channel Tone', 'Startup Sound', 'Ana Idle Channel Tone'), 541: {136: 'plug-in recording tone'}},
                       tone('Idle Channel Tone', 509, 597, 216), tone('Call Permit Tone', 157, 245, 400), tone('Call Reset Tone', 509, 597, 400)),
    'Display': {205: column('136 Brightness; 184 Backlight Delay of TX[s]; 208 Menu Exit Time[s]; 232 Time Display; 256 Last Caller; 280 Call Display Mode; 304 Call Sign Display Color; 328 Call End Prompt Box; 352 Display Channel Number; 376 Display Current Contact; '
                            '400 Standby Char Color; 424 Standby BK Picture; 448 Show Last Call On Launch; 472 Separate display; 496 CH Switching Keeps Last Caller'),
                541: rows(136, 24, 'A Channel Name Color', 'B Channel Name Color', 'A Zone Name Colour', 'B Zone Name Colour', 'Display channel type', 'Display time slot', 'Display color code', 'Date Display Format', 'Volume Bar')},
    'GPS/Ranging': {333: column('136 GPS; 160 Get GPS Positioning; 184 Time Zone; 208 Ranging Interval[s]; 232 Distance Unit; 256 GPS Template Information; 336 GPS Mode; 360 GPS Roaming'), 213: {280: 'GPS Template Text'}},
    'VFO Scan': {333: rows(136, 24, 'VFO Scan Type', 'VFO Scan Start Freq(UHF)', 'VFO Scan End Freq(UHF)', 'VFO Scan Start Freq(VHF)', 'VFO Scan End Freq(VHF)')},
    'Auto repeater': {205: rows(136, 24, 'Auto Repeater A', 'Auto Repeater B', 'Auto Repeater(UHF)', 'Auto Repeater(VHF)', 'Repeater Check', 'Repeater check Interval Set', 'Repeater Check Reconnections', 'Repeater Out of Range Notify', 'Out of Range Notify(Times)',
                                'Auto Roaming', 'Auto Roaming Start Condition', 'Auto Roaming at Fixed Time[m]', 'Roaming Effect Wait[s]', 'Roaming Zone'),
                      549: column('136 Min Freq Of Auto Repeater(VHF); 160 Max Freq Of Auto Repeater(VHF); 184 Min Freq Of Auto Repeater(UHF); 208 Max Freq Of Auto Repeater(UHF); 232 Repeater mode; 256 Rep Cc Limit; 304 Rep Slot PathA; 328 Rep Slot PathB')},
    'Record': {333: {136: 'Record Function'}},
    'Volume/Audio': {333: rows(136, 24, 'Maximum Volume', 'Digi Mic Gain', 'Enhanced Sound Quality', 'Ana Mic Gain')},
    'Alert Tone 1': join(tone('Call End Tone', 157, 245, 180), tone('Call All Tone', 493, 581, 180)),
}
WINDOWS = {
    'channel': {157: {36: 'Channel Name'}, 165: column('76 Receive Frequency; 100 Transmit Frequency; 124 Correct Frequency[Hz]; 156 Channel Type; 180 Transmit Power; 204 Band Width; 228 Busy Lock/TX Permit; 252 Scan List; 276 APRS Report Type; 300 Analog APRS PTT Mode; '
                    '324 Digital APRS PTT Mode; 348 Digital APRS Report Channel; 396 DMR MODE; 420 Analog APRS Report Freq; 516 CTCSS/DCS Decode; 540 CTCSS/DCS Encode; 564 Squelch Mode; 588 Optional Signal; 612 DTMF ID; 636 2Tone ID; 660 5Tone ID; 684 PTT ID'),
                181: {372: 'Exclude Channel From Roaming'}, 453: column('156 Radio ID; 180 Color Code; 204 Slot; 228 Receive Group List; 252 Digital Encryption; 276 Extend Encryption Type; 300 ARC4 Encryption Code; 324 AES Digital Encryption; 348 Random key; 377 Multiple key; 404 TX Interrupt; 428 SMS Forbid'),
                326: {78: 'PTT Prohibit', 102: 'APRS RX'}, 438: {78: 'Talk Around(Simplex)', 102: 'Work Alone'}, 574: {78: 'Auto Scan'}, 526: {102: 'DataACK Disable'}, 318: {458: 'Send Talker Alias', 482: 'TDMA Adaptive'}, 430: {458: 'Call Confirmation', 482: 'SMS Confirmation'}, 550: {458: 'Ranging', 482: 'BT Hands Free'},
                309: {516: 'Decode Tone', 540: 'Encode Tone'}, 509: {516: 'Scrambler Set', 540: 'Custom Scrambler'}, 462: {570: 'Compander'}, 542: {570: 'Reverse'}, 541: {588: '2TONE Decode', 612: 'Custom CTCSS'}, 501: {636: 'R5toneBot', 660: 'R5ToneEot'}},
    'zone': {117: {60: 'Zone Name', 94: 'Zone Hide'}, 477: {44: 'A Channel', 68: 'B Channel'}},
    'scan': {245: {36: 'Scan List Name'}, 357: rows(452, 24, 'Priority Channel Select', 'Priority Channel 1', 'Priority Channel 2', 'Revert Channel', 'Look Back Time A[s]', 'Look Back Time B[s]', 'Dropout Delay Time[s]', 'Dwell Time[s]', 'Digi Group Hold Times', 'Digi Pri Hold Times')},
    'roamch': {133: rows(44, 24, 'fast select', 'Receive Frequency', 'Transmit Frequency', 'Name', 'Color Code', 'Slot')}, 'roamzone': {237: {36: 'Roaming Zone Name'}}, 'group': {213: {44: 'Receive Group Name'}},
    'am': {93: rows(36, 24, 'Frequency[MHz]', 'Scan', 'Name')}, 'fm': {101: rows(44, 24, 'Frequency[MHz]', 'Scan')}, 'device': {85: {44: 'Model', 76: 'Band', 172: 'Version'}},
    'gpsroam': {253: {52: 'OnOff', 84: 'Zone', 348: 'Radius'}, 317: rows(156, 24, 'Latitude Degree', 'Latitude Minute', 'North or South', 'Longtitude Degree', 'Longtitude Minute', 'East or West')},
    'gpsdeg': {253: {52: 'OnOff', 84: 'Zone', 348: 'Radius'}, 277: {156: 'Latitude Degree', 180: 'North or South', 220: 'Longtitude Degree', 244: 'East or West'}},      # its second tab, ddd.ddddd
    'radioid': {101: {52: 'Radio ID', 76: 'Radio ID Name'}}, 'contact': {141: rows(52, 24, 'Name', 'Call Type', 'TG/DMR ID', 'Call Alert')}, 'sms': {101: {113: 'Content'}}, 'code': {117: {52: 'Encryption Id', 84: 'Encryption Key'}},
    'aes': {109: {47: 'Encryption Id'}, 101: {79: 'Encryption Key'}}, 'arc4': {114: {73: 'No.', 105: 'Encryption ID'}}, 'digital': {141: {**rows(52, 24, 'Name', 'Call Type', 'TG/DMR ID', 'Call Alert'), **rows(204, 24, 'City', 'Repeater Number', 'State/Prov', 'Country', 'Remarks')}},
    'friend': {125: rows(60, 24, 'DMR ID (search)', 'Name (search)', 'Call Sign (search)'), 21: {164: 'found contacts'}}, 'alias': {181: {84: 'Alias Display Priority', 108: 'Alias Data Format'}}, 'book': {93: {52: 'Number', 76: 'Name'}},
    'dtmf': {181: rows(44, 24, 'DTMF Transmitting Time', 'DTMF Self ID', 'DTMF Interval Character', 'Group Code', 'Decoding Response', 'First Digit Time[ms]', 'Pretime[ms]', 'Auto Reset Time[s]', 'Time-Lapse After Encode[ms]', 'PTT ID Pause Time[s]', 'D Code Pause'),
             413: rows(60, 24, *(f'M{i}' for i in range(1, 17))), 102: {330: 'Side Tone', 354: 'PTT ID'}, 61: column('404 PTT ID Starting(BOT); 444 PTT ID Ending(EOT); 492 Remotely Kill; 532 Remotely Stun')},
    '2tone': {247: rows(78, 32, '1st Tone Duration[s]', '2nd Tone Duration[s]', 'Long Tone Duration[s]', 'Gap Time[ms]', 'Auto Reset Time[s]'), 144: {260: 'Side Tone'}},
    '5tone': {514: {49: 'Information ID NO.'}, 210: column('65 Self ID; 89 Decode Standard; 113 Decoding Response; 137 Time Of Decode Tone[ms]; 161 Decode Time[ms]; 249 Pretime[ms]; 273 Auto Reset Time[s]; 297 Time-Lapse After Encode[ms]; 321 PTT ID Pause Time[s]'),
              546: column('113 Information Function Option; 137 Information Decoding Response; 161 Information ID; 185 Information Function Name'), **{211 + 16 * i: {187: f'5TONE Dec Units {i + 1}'} for i in range(7)}, 131: {208: 'Disp AnyId'},
              498: rows(249, 24, 'First Tone Length[ms]', 'Stop Code', 'Stop Time Length[ms]', 'First Tone Length After Stop[ms]'), 627: {287: 'Side Tone'}, 738: {57: 'standard (shown only)'}, 162: {609: 'BOT Encode ID'}, 522: {609: 'EOT Encode ID'},
              50: {649: 'BOT Standard'}, 146: {649: 'BOT Time Of Tone[ms]'}, 410: {649: 'EOT Standard'}, 506: {649: 'EOT Time Of Tone[ms]'}},
    'aprs': {197: column('44 Manual TX Interval[s]; 68 APRS Auto TX Interval[s]; 92 Support For Roaming; 116 Fixed Location Beacon; 140 Aprs Alt Data unit; 164 AprsDisTime; 428 APRS TX Tone; 452 TOCALL; 476 TOCALL SSID; 500 Your Call Sign; 524 Your SSID; 548 APRS Symbol Table; '
                         '572 APRS Map Icon; 596 Digipeater Path; 623 Enter Your Sending Text'), 261: {140: 'Aprs Alt Data'}, 205: column('244 Latitude; 268 North or South; 308 Longitude; 332 East or West Hemisphere'),
             445: rows(68, 24, *(f'Report Channel {i}' for i in range(1, 9))), 581: rows(68, 24, *(f'Report Slot {i}' for i in range(1, 9))), 717: rows(68, 24, *(f'APRS TG {i}' for i in range(1, 9))), 829: rows(68, 24, *(f'Call Type {i}' for i in range(1, 9))),
             645: {260: 'Repeater Activation Delay[ms]'}, 757: {316: 'Transmission Frequency2[MHz]', 340: 'Transmission Frequency5[MHz]', 364: 'Transmission Frequency8[MHz]'}, 1005: {316: 'Transmission Frequency3[MHz]', 340: 'Transmission Frequency6[MHz]'}, 973: {364: 'PASS ALL'},
             501: column('316 Transmission Frequency1[MHz]; 340 Transmission Frequency4[MHz]; 364 Transmission Frequency7[MHz]; 452 Transmit Delay[ms]; 476 Send Sub Tone; 500 CTCSS; 524 DCS; 548 Prewave Time[ms]; 572 Transmit Power'), 557: {620: 'Ana AprsTx'},
             957: rows(434, 24, 'POSITION', 'MIC-E', 'OBJECT', 'ITEM', 'MESSAGE', 'WX REPORT', 'NMEA REPORT', 'STATUS REPORT', 'OTHER')},
    'offset': {125: {92: 'Offset Frequency[MHz]'}},
    'alarm': {189: column('60 Analog Emergency Alarm; 84 Analog ENI Type Select; 108 Analog Emergency ID; 132 Analog Alarm Time[s]; 156 Analog Duration of TX[s]; 180 Analog Duration of RX[s]; 204 Analog Emergency ENI Send Select; 228 Analog Emergency Channel; 252 Analog Emergency Cycle; '
                          '340 Work Alone Response Time; 364 Work Alone Warning Time; 388 Work Alone Response'),
              597: column('60 Digital Emergency Alarm; 84 Digital Alarm Time[s]; 108 Digital Duration of TX[s]; 132 Digital Duration of RX[s]; 156 Digital Emergency ENI Send Select; 180 Digital Emergency Channel; 204 Digital Emergency Cycle; 228 Digital TG/DMR ID; 252 Digital Call Type'), 478: {282: 'Receive Alarm'}},
}
# lists inside windows: left edges of the columns, top of the first line, height of a line, lines that show, and what the columns hold
LINES = {
    'zone': [((14, 68), 126, 17, 23, ('available: No.', 'available: Name')), ((342, 396), 126, 17, 23, ('member: No.', 'member: Name'))],
    'scan': [((22, 76), 94, 17, 20, ('available: No.', 'available: Name')), ((350, 404), 94, 17, 20, ('member: No.', 'member: Name'))],
    'roamzone': [((14, 68), 94, 17, 23, ('available: No.', 'available: Name')), ((342, 396), 94, 17, 23, ('member: No.', 'member: Name'))],
    'group': [((22, 223), 102, 17, 15, ('available: Name', 'available: TG/DMR ID')), ((350, 551), 102, 17, 15, ('member: Name', 'member: TG/DMR ID'))],
    'friend': [((342, 396, 596, 676), 54, 17, 22, ('No.', 'Name', 'column 3', 'column 4'))],
    '5tone': [((133, 420, 527, 647), 402, 19, 7, ('Encode ID', 'Encode Standard', 'Time Of Encode Tone[ms]', 'Name'))],
    '2tone': [((344, 433, 522), 95, 19, 12, ('1st Tone Frequency[Hz]', '2nd Tone Frequency[Hz]', 'Name'))],
    'aprs': [((678, 745, 812), 485, 24, 7, ('Receive Filter', 'Call Sign', 'SSID'))],
}
# where a window is opened: item of the tree, whether a line of the list is double-clicked, title. The title of a record's window ends with its number
PLACES = {'channel': ('Channel', 1, 'Channel Information Edit'), 'zone': ('Zone', 1, 'Zone Edit'), 'scan': ('Scan List', 1, 'Scan Edit'), 'roamch': ('Roaming Channel', 1, 'Roaming Channel Edit'), 'roamzone': ('Roaming Zone', 1, 'Roaming Zone Edit'),
    'am': ('AM Air', 1, 'AM Channel Edit'), 'fm': ('FM', 1, 'FM Channel Edit'), 'offset': ('Auto Repeater Offset Frequencys', 1, 'Auto Repeater Offset Frequency'), 'device': ('Device Information', 0, 'Device Information'), 'optional': ('Optional Setting', 0, 'Optional Setting'),
    'alarm': ('Alarm Setting', 0, 'Emergency Information'), 'hotkey': ('Hot Key', 0, 'Hot Key Set'), 'aprs': ('APRS', 0, 'APRS'), 'gpsroam': ('GPS Roaming', 1, 'ZONE_BARS'), 'gpsdeg': ('GPS Roaming', 1, 'ZONE_BARS'), 'radioid': ('Radio ID List', 1, 'Radio ID Edit'), 'contact': ('Contact/Talk Groups', 1, 'Contact/Talk Groups Edit'),
    'sms': ('Prefabricated SMS', 1, 'Prefabricated SMS Edit'), 'group': ('Receive Group Call List', 1, 'Receive Group Call List Edit'), 'code': ('Encryption Code', 1, 'Encryption Code'), 'aes': ('AES Encryption Code', 1, 'Encryption Code'), 'arc4': ('ARC4 Encryption Code', 1, 'ARC4 Encryption Code'),
    'digital': ('Digital Contact List 1', 1, 'Digital Contact Edit'), 'friend': ('Friend List', 0, 'Friend List Edit'), 'alias': ('Talk Alias Settings', 0, 'Talk Alias Settings'), 'book': ('Analog Address Book', 1, 'Analog Address Book Edit'), '5tone': ('5Tone Setting', 0, '5Tone'),
    '2tone': ('2Tone Setting', 0, '2Tone'), 'dtmf': ('DTMF Setting', 0, 'DTMF')}
TABS = list(OPTIONAL)
EDITABLE = {'Decode Tone', 'Encode Tone', 'Encryption Id', 'No.'}      # list boxes that take typed text; End and Home only move the text cursor in them
TALL = {'Content', 'Digipeater Path', 'Enter Your Sending Text', 'GPS Template Text', 'standard (shown only)', 'found contacts'}      # text areas higher than a line
