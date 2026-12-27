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
                509: {516: 'Scrambler Set', 540: 'Custom Scrambler'}, 462: {570: 'Compander'}, 542: {570: 'Reverse'}, 541: {588: '2TONE Decode', 612: 'Custom CTCSS'}, 501: {636: 'R5toneBot', 660: 'R5ToneEot'}},
    'zone': {None: 'Zone Name; A Channel; B Channel; Zone Hide; members (order)'},
    'scan': {None: 'Scan List Name; members (order); Priority Channel Select; Priority Channel 1; Priority Channel 2; Revert Channel; Look Back Time A[s]; Look Back Time B[s]; Dropout Delay Time[s]; Dwell Time[s]; Digi Group Hold Times; Digi Pri Hold Times'},
    'roamzone': {None: 'Roaming Zone Name; members (order)'}, 'group': {None: 'Receive Group Name; members (order)'},
    'offset': {125: {92: 'Offset Frequency[MHz]'}},
    'alarm': {189: column('60 Analog Emergency Alarm; 84 Analog ENI Type Select; 108 Analog Emergency ID; 132 Analog Alarm Time[s]; 156 Analog Duration of TX[s]; 180 Analog Duration of RX[s]; 204 Analog Emergency ENI Send Select; 228 Analog Emergency Channel; 252 Analog Emergency Cycle; '
                          '340 Work Alone Response Time; 364 Work Alone Warning Time; 388 Work Alone Response'),
              597: column('60 Digital Emergency Alarm; 84 Digital Alarm Time[s]; 108 Digital Duration of TX[s]; 132 Digital Duration of RX[s]; 156 Digital Emergency ENI Send Select; 180 Digital Emergency Channel; 204 Digital Emergency Cycle; 228 Digital TG/DMR ID; 252 Digital Call Type'), 478: {282: 'Receive Alarm'}},
}
