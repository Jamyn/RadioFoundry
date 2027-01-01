#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Finds out from the open samples how the CPS of the AnyTone AT-D578UV writes a .rdt file.

    python3 anytone-rdt-d578uv-analyse.py /bundle OUT

OUT gets anytone-rdt-d578uv-layout.json and anytone-rdt-d578uv-layout.md.

Nothing about the format is known to this script: no position, size, count, code or signature. What it knows:

 1. The general encodings that it tries (section ENCODINGS).
 2. Names and choices of fields, read from the survey in the bundle; which list a drop-down shows, in the words of the survey (table PHRASES); what the samples hold, from their records and exports.
 3. A few facts that are only in pictures, in the plan, or in the coordinates of a table, in tables that name their source: WINDOWS, POWER_ON, TYPED, UNTOUCHED, COMES_BACK, GONE, WORDS, SHOWS_NUMBER, LIST_BY, OTHER_UNIT, IN_FEET, NO_RECORD, GONE_IN, SPELLED, PHRASES, CHANNEL_LINES, LINES, SHOWN, FIRST_BOXES, FIRST_SHOWN, NOT_MOVED, MISSING_SHOWN, LAST_ALL, LAST_SHOWN, DEPENDS, THROUGH, CONTENT_BY, SHOWN_AS, EXPORT_OF, LIST_NAMES, and the functions cells_2tone and cells_hotkey. None of them holds a place or a size;
    UNTOUCHED only says what a window shows for a box that was never touched, the code is taken from the baselines.

Step 1, structure: all samples are read side by side from the left. Where samples that differ from their baseline in one thing get longer or shorter, something of variable length begins. Every general kind of such a thing is tried there; one is taken only if, behind it, the samples are the same as their
baselines again, and if every record of every sample is read to its end.
Step 2, fields: a place belongs to a field if its code follows the value in every sample that sets the field, and stays as in the baseline in the samples that don't.
Step 3: the boxes that don't always show what the file has for them (tables SHOWN and DEPENDS): which other setting decides it, found from pictures of windows that had just been opened; where none was taken with a setting, what the box shows is unknown. Where a line of a list is missing, the pictures are searched for each way in which it can be missing.
Step 4: whatever is left is listed as unknown.
"""
import array, bisect, sys, os, re, json, collections, itertools, hashlib, gc, functools
from fractions import Fraction

# ---------------------------------------------------------------- facts from the bundle

# what the records of the samples call a window -> its heading in the survey
WINDOWS = {'aprs': 'APRS', 'alarm': 'Alarm Setting', '5tone': '5Tone Setting', 'dtmf': 'DTMF Setting', '2tone': '2Tone Setting', 'alias': 'Talk Alias Settings', 'channel': 'Channel', 'scan': 'Scan List', 'zone': 'Zone', 'roamch': 'Roaming Channel', 'roamzone': 'Roaming Zone',
           'group': 'Receive Group Call List', 'am': 'AM Air', 'fm': 'FM', 'gpsroam': 'GPS Roaming', 'gpsdeg': 'GPS Roaming, tab ddd.ddddd', 'radioid': 'Radio ID List', 'contact': 'Contact/Talk Groups', 'sms': 'Prefabricated SMS', 'code': 'Encryption Code', 'aes': 'AES Encryption Code',
           'arc4': 'ARC4 Encryption Code', 'digital': 'Digital Contact List 1', 'book': 'Analog Address Book', 'offset': 'Auto Repeater Offset Frequencys'}
# source: pictures/<sample>-0.png of the main build, and single-Power_on-Startup_Channel_A-a-0.png for the baseline: the boxes of "Power-on Display"
POWER_ON = {'single-Power_on-Startup_Channel_A-a': ('WELCOME', 'ANYTONE'), 'cell-power-on-text-2': ('HELLOME', 'ANYTONE'), 'cell-power-on-text-3': ('WELCOME', 'WORLDNE'), 'cell-power-on-text-4': ('ABCDEFGHIJKLMN', 'APQRSTUVWXYZ01'),
            'cell-power-on-text-5': ('ABCXYZE', '0123456789')}


# source: plan, "Known exceptions": the windows open with an empty box, so the text counts that was typed
TYPED = {('AES Encryption Code', 'Encryption Key'), ('Encryption Code', 'Encryption Key'), ('ARC4 Encryption Code', 'Encryption ID')}


# source: pictures of windows on the baselines just before OK, with these boxes as the file left them (what they show; the codes of the baselines are none of those that a choice gives):
# single-Key_Function-Short_Key_P2-b-entered-0.png, single-Digital_Func-Digital_Monitor-b-entered-0.png, single-5tone-Pretime_ms-b-entered-0.png, single-dtmf-Decoding_Response-a-entered-0.png
UNTOUCHED = {('Key Function', 'Long Key P1'): 'Off', ('Key Function', 'Long Key PA'): 'Off', ('Digital Func', 'Manual Dial -Group TG Hold Time'): '1s', ('Digital Func', 'Manual Dial -Private TG Hold Time'): '1s', ('DTMF Setting', 'PTT ID'): False, ('5Tone Setting', 'BOT Time Of Tone[ms]'): '70', ('5Tone Setting', 'EOT Time Of Tone[ms]'): '70'}
# source: plan, "Known exceptions": 76 and more come back as "Off" when the file is opened again
COMES_BACK = {('DTMF Setting', 'PTT ID Pause Time[s]'): (lambda v: isinstance(v, str) and v.isdigit() and int(v) > 75, 'Off')}


# source: bundle notes, table "The samples wanted-*", numbers 2 and 3; pictures wanted-02-b-5.png, -6.png, wanted-08-c-81.png, -d-82.png, -e-82.png (each of the eight Report Channels in one of them at least); Analog Emergency Channel: picture program-only-ok-alarm-filled-entered-0.png of the baseline, whose file names a digital channel there; nothing was entered in the window: what a drop-down shows when the line that the file names isn't
# offered (any more). 'first': the first line that is offered. For the lists of zones and roaming zones the texts in the records of the samples say it (shown_for_missing)
# Digital Emergency Channel: pictures asked4-a6-b-first-001.png to -a6-f-first-001.png; the records name the text (`read`), and missing_cases compares it
# MEM Zone(B): pictures zonebox-1-first-002.png (zones 4, 9, 15 and 23) and zonebox-2-first-002.png (zones 17, 26, 40, 58 and 142): the codeplugs were saved without opening any window and opened again, the files name line 1, and the box shows the name of the first zone. missing_cases finds the pictures of this kind for each box. If there is none, it looks for one just before OK, and says so if such a box has no entry here
GONE = {('Alarm Setting', 'Analog Emergency Channel'): 'first', ('Alarm Setting', 'Digital Emergency Channel'): 'first', ('Work Mode', 'MEM Zone(B)'): 'first', **{('APRS', 'Report Channel %d' % k): 'Current Channel' for k in range(1, 9)}}
GONE_IN = {('Alarm Setting', 'Analog Emergency Channel'): 'program-only-ok-alarm-filled'}   # the sample with the picture named above; its baseline is the file that was open then
# source: bundle notes ("MEM", which is the first choice) and pictures wanted-08-b-21.png (second choice: VFO), wanted-03-fm-b-0.png (first choice: MEM): the survey names the words of these lists in another order. For the other lists that it describes in a sentence, pictures have the order that it names
WORDS = {('AM/FM', 'FM VFO/MEM'): ['MEM', 'VFO'], ('AM/FM', 'AM VFO/MEM'): ['MEM', 'VFO']}
# source: pictures wanted-03-fm-b-0.png (FM Work Channel 5, with line 4 missing), wanted-08-d-21.png (AM Work Channel 1), wanted-06-a-5.png (Emergency ID 2, with line 1 empty): these boxes show the number of the line. All others show its name or frequency: wanted-01-a-5.png to -8.png, wanted-06-a-5.png to -7.png
SHOWS_NUMBER = {('AM/FM', 'FM Work Channel'), ('AM/FM', 'AM Work Channel'), ('Alarm Setting', 'Analog Emergency ID')}
# source: pictures wanted-08-e-83.png, -c-82.png, -commercial-8-83.png, single-alarm-Receive_Alarm-b-entered-0.png (ENI type "None": an empty box), wanted-06-a-5.png (DTMF: 2), single-alarm-Analog_ENI_Type_Select-b-0.png (5Tone: 1), wanted-08-amateur-83.png (5Tone: 5; lines 1 to 4 of the 5Tone codes are empty there): another choice of the window says which list the box shows
LIST_BY = {('Alarm Setting', 'Analog Emergency ID'): ('Analog ENI Type Select', {'None': None, 'DTMF': 'DTMFEncode', '5Tone': '5ToneEncode'}, {'single-alarm-Analog_ENI_Type_Select-b': '1', 'wanted-08-amateur': '5'})}
# source: public standard: a foot is 0.3048 m. The box Radius shows feet where Distance Unit is "Inch System", else what the export has
OTHER_UNIT = {('GPS Roaming', 'Radius'): (('GPS/Ranging', 'Distance Unit'), 'Inch System', (10000, 3048))}
# source: the pictures named, all of the main build that show the box Radius in feet: what it shows -> pictures/<name>.png
IN_FEET = {('GPS Roaming', 'Radius'): {'41010': 'asked4-a14-a-first-003 asked5-unit-a-first-009 asked5-unit-a-first-017', '42260': 'asked4-a14-a-first-004', '44760': 'asked4-a14-a-first-005', '46490': 'asked4-a14-a-first-006 asked5-unit-a-first-011 asked5-unit-a-first-019', '96010': 'asked4-a14-a-first-007 asked5-unit-a-first-013 asked5-unit-a-first-021', '97740': 'asked4-a14-a-first-008', '43510': 'asked4-a14-b-first-003 asked5-unit-b-first-010 asked5-unit-b-first-018 asked5-unit-b-first-026', '46010': 'asked4-a14-b-first-004', '47740': 'asked4-a14-b-first-005', '48990': 'asked4-a14-b-first-006', '50240': 'asked4-a14-b-first-007 asked5-unit-b-first-012 asked5-unit-b-first-020 asked5-unit-b-first-028', '97260': 'asked4-a14-b-first-008 asked5-unit-b-first-014 asked5-unit-b-first-022 asked5-unit-b-first-030', '6201': 'rehearsal3-random-01-58', '11558': 'rehearsal3-random-01-59', '210': 'random-19-55', '912': 'random-06-56', '1611': 'wanted-08-commercial-8-59', '1644': 'random-07-55', '1745': 'wanted-08-a-59', '2260': 'random-10-56', '2277': 'random-10-55', '3156': 'random-15-54', '3209': 'random-19-56', '3694': 'random-06-54', '5269': 'wanted-08-alias-60', '5768': 'random-04-55', '6467': 'wanted-08-e-59', '6526': 'wanted-08-b-60', '7753': 'random-09-56 wanted-08-d-59', '8632': 'random-16-56', '9147': 'random-23-54', '9514': 'random-02-56', '9738': 'random-16-55', '10098': 'wanted-08-b-59', '10591': 'wanted-08-c-59', '10866': 'random-17-54', '11102': 'wanted-08-amateur-60', '11191': 'random-24-56', '12096': 'wanted-08-amateur-59', '12336': 'random-06-55', '12480': 'random-12-54', '13173': 'random-04-56', '13963': 'wanted-08-e-60', '14226': 'random-16-54', '14272': 'random-24-54', '14573': 'random-24-55', '15121': 'random-12-55', '15282': 'random-02-55', '17388': 'random-02-54', '18163': 'random-17-55', '18609': 'wanted-08-commercial-8-60', '21378': 'random-04-54', '23114': 'random-23-55', '23583': 'random-09-55', '23602': 'random-19-54', '23622': 'random-15-55', '23694': 'random-09-54', '24078': 'random-10-54', '24242': 'wanted-08-a-60', '24990': 'random-07-56', '26969': 'random-17-56', '27018': 'random-23-56', '27159': 'wanted-08-d-60', '27628': 'random-15-56', '27867': 'random-07-54', '28340': 'random-12-56', '28363': 'wanted-08-alias-59', '28448': 'wanted-08-c-60', '351': 'asked5-unit-a-first-010 asked5-unit-a-first-018', '6398': 'asked5-unit-a-first-012 asked5-unit-a-first-020', '91106': 'asked5-unit-a-first-014 asked5-unit-a-first-022', '2897': 'asked5-unit-b-first-009 asked5-unit-b-first-017 asked5-unit-b-first-025', '98107': 'asked5-unit-b-first-011 asked5-unit-b-first-019 asked5-unit-b-first-027', '6716': 'asked5-unit-b-first-013 asked5-unit-b-first-021 asked5-unit-b-first-029'}}
# source: the pictures named, looked at: Distance Unit is "Inch System" in these samples too, and the box Radius has the number of the export, in metres. They were taken before the window Optional Setting was opened for the first time since the CPS had been started; those in feet after it (bundle notes, "Radius in metres or feet")
IN_METRES = {('GPS Roaming', 'Radius'): ('Optional Setting', 'asked5-10-4a asked5-10-4b asked5-unit-a asked5-unit-b'.split(), (32, 32, 6, 6))}
# source: picture single-5tone-Pretime_ms-b-0.png: the boxes under Information ID NO. for a number that has no record; the survey: 16 of them
NO_RECORD = {'5Tone information': (16, {'Information Function Option': 'Squelch Off', 'Information Decoding Response': 'None', 'Information ID': '', 'Information Function Name': ''})}


# source: the pictures named, looked at one by one: words that the survey writes in another way than the box does. (The survey shortens long even rows, "1.3k, 1.4k ... 4.1k (29 choices)"; whole numbers in between have no decimals)
SPELLED = {('Alarm Setting', 'Analog Emergency Alarm'): {'Transpond+Background': ('Transpond+Backgound', 'sweep-windows-003-16 wanted-08-alias-83 wanted-08-b-82')},
           ('Alarm Setting', 'Digital Emergency Alarm'): {'Transpond+Background': ('Transpond+Backgound', 'sweep-windows-002-16 sweep-windows-006-16')},
           ('Channel', 'Custom Scrambler'): {'2.0k': ('2k', 'sweep-needed-4-008-0 wanted-08-a-37 wanted-08-d-37'), '3.0k': ('3k', 'sweep-needed-4-018-0'), '4.0k': ('4k', 'sweep-needed-4-028-0')},
           ('Channel', 'Scrambler Set'): {'3.0k': ('3k', 'sweep-windows-002-1 sweep-windows-015-1')}}


# source: the pictures themselves: (window, field) -> what the box shows -> pictures/<name>.png of the main build, after the file was opened again. With ":n" it is line n of the table in the picture. All pictures of these fields were read; here stand a few for each case that occurs.
# These are the fields where the box doesn't show what the export or the survey has: the step "boxes" finds out why from these pictures and the files. A long name is cut off by the edge of the box: the rest is that of the list
SHOWN = {
    ('Channel', 'DMR MODE'): {
        'DCDM TS split': 'wanted-08-alias-35 wanted-08-b-35 wanted-08-c-37 wanted-08-commercial-8-36 wanted-08-amateur-37 pair-06-a-then-b-0 pair-06-a-0',
        'DCDM/Double Slot': 'wanted-08-amateur-36 wanted-08-commercial-8-37 pair-04-a-then-b-0 pair-04-a-0',
        'Repeater': 'single-channel-Channel_Type-a-0 needed-channel-08-0 needed-channel-13-0 number-channel-Correct_Frequency_Hz-high-0 number-channel-Correct_Frequency_Hz-low-0 wanted-08-d-35 wanted-08-alias-36 wanted-08-d-36 single-channel-Channel_Type-b-0 needed-channel-10-0 needed-channel-12-0',
        'DMO/simplex': 'pair-02-a-then-b-0 pair-02-a-0 edit-channel-rename-2-0 needed-channel-14-0 pair-03-a-then-b-0 pair-03-a-0 needed-channel-09-0 needed-channel-11-0',
    },
    ('Channel', 'Band Width'): {
        '25K': 'single-channel-Band_Width-a-0 single-channel-Band_Width-b-0 edited-06-1 edited-07-12 tick-01-a-look-012-0 tick-07-look-015-0',
        '12.5K': 'tick-01-d-look-012-0 pair-02-a-0 single-channel-Channel_Type-a-0 tick-01-b-look-015-0 needed-channel-08-0 needed-channel-13-0 tick-01-b-look-010-0 pair-03-a-0 single-channel-Channel_Type-b-0 tick-02-look-079-0 needed-channel-09-0 needed-channel-10-0 tick-01-a-look-007-0',
    },
    ('Channel', 'Optional Signal'): {
        '2Tone': 'needed-channel-17-0 single-channel-Optional_Signal-a-0 edited-07-10 tick-07-look-019-0 random-13-30 wanted-08-a-35 wanted-08-amateur-35 tick-01-a-look-007-0',
        '5Tone': 'needed-channel-19-0 single-channel-Optional_Signal-b-0 tick-01-a-look-012-0 random-09-30 random-24-30 edited-02-12',
        'DTMF': 'needed-channel-13-0 needed-channel-14-0 single-channel-Band_Width-b-0 tick-06-look-029-0 edited-11-12 random-04-32',
        'Off': 'tick-01-d-look-012-0 pair-02-a-0 single-channel-Channel_Type-a-0 needed-channel-08-0 pair-01-a-0 pair-03-a-0 single-channel-Channel_Type-b-0 needed-channel-09-0 needed-channel-10-0 tick-02-look-053-0 tick-02-look-079-0',
    },
    ('Channel', 'Squelch Mode'): {
        'CTC/DCS&Optional Signal': 'random-19-31 random-13-30 edited-11-12 sweep-needed-1-004-6',
        'Carrier': 'tick-07-look-018-0 tick-07-look-049-0 edited-07-12 random-20-30 random-06-30 edited-04-12 random-11-30 random-22-32 wanted-08-commercial-8-35 wanted-08-c-35 needed-channel-23-0 single-channel-CTCSS_DCS_Decode-b-0 needed-channel-13-0 needed-channel-14-0 wanted-08-alias-35 wanted-08-d-35 needed-channel-22-0 pair-20-a-then-b-0 wanted-08-e-35 pair-02-a-then-b-0 pair-02-a-0 needed-channel-08-0 needed-channel-24-0 pair-03-a-then-b-0 pair-03-a-0 needed-channel-09-0 needed-channel-10-0',
        'CTC/DCS|Optional Signal': 'random-04-32 random-24-30 single-channel-Squelch_Mode-b-0 sweep-needed-1-005-6',
        'CTCSS/DCS': 'tick-01-d-look-012-0 random-11-32 random-15-32 random-21-32 random-09-30 edited-02-12 needed-channel-15-0 needed-channel-16-0 wanted-08-a-35 wanted-08-b-35 edit-channel-rename-2-0 pair-17-a-then-b-0 wanted-08-b-37',
        'Optional Signal': 'single-channel-Squelch_Mode-a-0 sweep-needed-1-003-6 wanted-08-amateur-35',
    },
    ('Channel', 'Talk Around(Simplex)'): {
        'not ticked': 'random-13-30 random-19-30 edited-02-12 edited-03-12 edited-07-12 pair-07-b-0 pair-02-a-then-b-0 edit-channel-rename-2-0 pair-03-a-then-b-0 needed-channel-09-0 wanted-08-d-35 wanted-08-alias-36 single-channel-Channel_Type-b-0 needed-channel-10-0 wanted-08-commercial-8-37 pair-04-a-then-b-0 wanted-08-alias-35 wanted-08-c-37 wanted-08-amateur-37 pair-06-a-then-b-0 wanted-08-alias-37',
        'ticked': 'random-18-30 random-05-31 edited-10-9 random-10-30 random-06-32 pair-12-a-then-b-0 pair-12-a-0 pair-12-ab-0 pair-12-ba-0 single-channel-Talk_Around_Simplex-a-0 wanted-08-d-36 single-channel-Talk_Around_Simplex-b-0 wanted-08-amateur-36',
    },
    ('Channel', 'DTMF ID'): {
        '': 'needed-channel-08-0 wanted-05-a-7 wanted-05-b-7 wanted-05-c-7 wanted-05-d-7 wanted-11-a-0 wanted-11-b-0 wanted2-01-a-after-05 wanted2-01-b-after-05 wanted2-01-c-after-05 wanted2-01-d-after-05 wanted2-03-a-after-08 wanted2-03-b-after-08 wanted2-03-c-after-08 wanted2-04-a-after-05 wanted2-04-b-after-05 wanted2-04-c-after-05 wanted2-04-d-after-05',
        '1': 'edit-channel-rename-2-0 wanted-01-a-0 wanted-01-b-0 wanted-01-c-0 wanted-02-a-0 wanted-02-b-0 wanted-02-c-0 wanted-02-d-0 wanted-02-e-0 wanted-03-contact-a-0 wanted-03-contact-b-0 wanted-03-radioid-a-0 wanted-03-radioid-b-0 wanted-05-common-1 wanted-08-a-35 wanted-08-alias-35 wanted-08-amateur-35 wanted-08-b-35 wanted-08-c-35 wanted-08-commercial-8-35 wanted-08-d-35 wanted-08-e-35',
        '2': 'single-channel-DTMF_ID-a-0',
        '11': 'wanted-08-alias-36',
        '12': 'wanted-08-amateur-36',
        '3': 'single-channel-DTMF_ID-b-0 wanted-08-c-36',
        '6': 'wanted-08-e-36',
    },
    ('Channel', '2Tone ID'): {
        '': 'needed-channel-08-0 wanted-05-a-7 wanted-05-b-7 wanted-05-c-7 wanted-05-d-7 wanted-11-a-0 wanted-11-b-0 wanted2-01-a-after-05 wanted2-01-b-after-05 wanted2-01-c-after-05 wanted2-01-d-after-05 wanted2-03-a-after-08 wanted2-03-b-after-08 wanted2-03-c-after-08 wanted2-04-a-after-05 wanted2-04-b-after-05 wanted2-04-c-after-05 wanted2-04-d-after-05',
        '1': 'edit-channel-rename-2-0 wanted-01-a-0 wanted-01-b-0 wanted-01-c-0 wanted-02-a-0 wanted-02-b-0 wanted-02-c-0 wanted-02-d-0 wanted-02-e-0 wanted-03-contact-a-0 wanted-03-contact-b-0 wanted-03-radioid-a-0 wanted-03-radioid-b-0 wanted-05-common-1 wanted-08-alias-35 wanted-08-b-35 wanted-08-d-35 wanted-08-e-35',
        '2': 'single-channel-2Tone_ID-a-0 wanted-08-c-35',
        '13': 'wanted-08-a-36',
        '15': 'wanted-08-e-37',
        '3': 'single-channel-2Tone_ID-b-0 wanted-08-a-35 wanted-08-alias-36',
        '4': 'wanted-08-commercial-8-35',
        '6': 'wanted-08-amateur-35',
    },
    ('Channel', '5Tone ID'): {
        '': 'needed-channel-08-0 wanted-05-a-7 wanted-05-b-7 wanted-05-c-7 wanted-05-d-7 wanted-11-a-0 wanted-11-b-0 wanted2-01-a-after-05 wanted2-01-b-after-05 wanted2-01-c-after-05 wanted2-01-d-after-05 wanted2-03-a-after-08 wanted2-03-b-after-08 wanted2-03-c-after-08 wanted2-04-a-after-05 wanted2-04-b-after-05 wanted2-04-c-after-05 wanted2-04-d-after-05',
        '1': 'edit-channel-rename-2-0 wanted-01-a-0 wanted-01-b-0 wanted-01-c-0 wanted-02-a-0 wanted-02-b-0 wanted-02-c-0 wanted-02-d-0 wanted-02-e-0 wanted-03-contact-a-0 wanted-03-contact-b-0 wanted-03-radioid-a-0 wanted-03-radioid-b-0 wanted-05-common-1 wanted-08-a-35',
        '2': 'single-channel-5Tone_ID-a-0',
        '12': 'wanted-08-d-37',
        '20': 'wanted-08-commercial-8-37',
        '3': 'single-channel-5Tone_ID-b-0 wanted-08-commercial-8-35',
        '4': 'wanted-08-d-35',
        '37': 'wanted-08-c-37',
        '38': 'wanted-08-alias-37',
        '40': 'wanted-08-d-36',
        '5': 'wanted-08-alias-35 wanted-08-amateur-35 wanted-08-b-35',
        '51': 'wanted-08-b-36 wanted-08-commercial-8-36',
        '7': 'wanted-08-a-37 wanted-08-c-35 wanted-08-e-35',
    },
    ('Channel', '2TONE Decode'): {
        '': 'needed-channel-08-0 wanted-05-a-7 wanted-05-b-7 wanted-05-c-7 wanted-05-d-7 wanted-11-a-0 wanted-11-b-0 wanted2-01-a-after-05 wanted2-01-b-after-05 wanted2-01-c-after-05 wanted2-01-d-after-05 wanted2-03-a-after-08 wanted2-03-b-after-08 wanted2-03-c-after-08 wanted2-04-a-after-05 wanted2-04-b-after-05 wanted2-04-c-after-05 wanted2-04-d-after-05',
        '1': 'edit-channel-rename-2-0 wanted-01-a-0 wanted-01-b-0 wanted-01-c-0 wanted-02-a-0 wanted-02-b-0 wanted-02-c-0 wanted-02-d-0 wanted-02-e-0 wanted-03-contact-a-0 wanted-03-contact-b-0 wanted-03-radioid-a-0 wanted-03-radioid-b-0 wanted-05-common-1 wanted-08-a-35 wanted-08-alias-35 wanted-08-amateur-35 wanted-08-c-35',
        '2': 'wanted-08-b-35 wanted-08-commercial-8-35 wanted-08-d-35 single-channel-2TONE_Decode-a-0',
        '4': 'wanted-08-e-35',
        '3': 'single-channel-2TONE_Decode-b-0',
    },
    ('Channel', 'R5toneBot'): {
        '1': 'edit-channel-rename-2-0 wanted-01-a-0 wanted-01-b-0 wanted-01-c-0 wanted-02-a-0 wanted-02-b-0 wanted-02-c-0 wanted-02-d-0 wanted-02-e-0 wanted-03-contact-a-0 wanted-03-contact-b-0 wanted-03-radioid-a-0 wanted-03-radioid-b-0 wanted-05-common-1',
        'customize': 'needed-channel-08-0 wanted-05-a-7 wanted-05-b-7 wanted-05-c-7 wanted-05-d-7 wanted-11-a-0 wanted-11-b-0 wanted2-01-a-after-05 wanted2-01-b-after-05 wanted2-01-c-after-05 wanted2-01-d-after-05 wanted2-03-a-after-08 wanted2-03-b-after-08 wanted2-03-c-after-08 wanted2-04-a-after-05 wanted2-04-b-after-05 wanted2-04-c-after-05 wanted2-04-d-after-05 single-channel-R5toneBot-b-0 wanted-08-b-36',
        '5': 'wanted-08-amateur-35 wanted-08-alias-36 wanted-08-amateur-37 wanted-08-amateur-36 wanted-08-b-35 wanted-08-alias-35 wanted-08-b-37 wanted-08-alias-37',
        '3': 'wanted-08-commercial-8-35 sweep-needed-3-004-0 wanted-08-a-35',
        '2': 'single-channel-R5toneBot-a-0 wanted-08-a-36',
        '7': 'wanted-08-c-36 wanted-08-e-36 wanted-08-c-35 wanted-08-e-35',
        '11': 'wanted-08-commercial-8-36',
        '14': 'wanted-08-a-37',
        '4': 'wanted-08-d-35',
        '21': 'wanted-08-c-37',
        '22': 'wanted-08-commercial-8-37',
        '23': 'wanted-08-d-36',
        '55': 'wanted-08-d-37',
    },
    ('Channel', 'R5ToneEot'): {
        '1': 'edit-channel-rename-2-0 wanted-01-a-0 wanted-01-b-0 wanted-01-c-0 wanted-02-a-0 wanted-02-b-0 wanted-02-c-0 wanted-02-d-0 wanted-02-e-0 wanted-03-contact-a-0 wanted-03-contact-b-0 wanted-03-radioid-a-0 wanted-03-radioid-b-0 wanted-05-common-1',
        'customize': 'needed-channel-08-0 wanted-05-a-7 wanted-05-b-7 wanted-05-c-7 wanted-05-d-7 wanted-11-a-0 wanted-11-b-0 wanted2-01-a-after-05 wanted2-01-b-after-05 wanted2-01-c-after-05 wanted2-01-d-after-05 wanted2-03-a-after-08 wanted2-03-b-after-08 wanted2-03-c-after-08 wanted2-04-a-after-05 wanted2-04-b-after-05 wanted2-04-c-after-05 wanted2-04-d-after-05 single-channel-R5ToneEot-b-0',
        '5': 'wanted-08-amateur-35 wanted-08-alias-35 wanted-08-amateur-36 wanted-08-b-37 wanted-08-alias-36 wanted-08-b-35 wanted-08-d-36',
        '7': 'wanted-08-c-36 wanted-08-e-35 wanted-08-c-35 wanted-08-e-37',
        '4': 'wanted-08-d-35',
        '2': 'single-channel-R5ToneEot-a-0',
        '11': 'wanted-08-commercial-8-37',
        '3': 'sweep-needed-3-001-0 wanted-08-a-35 wanted-08-commercial-8-35',
        '21': 'wanted-08-c-37',
        '30': 'wanted-08-b-36',
        '35': 'wanted-08-commercial-8-36',
        '55': 'wanted-08-alias-37',
        '56': 'wanted-08-a-37',
    },
    ('Contact/Talk Groups', 'Call Alert'): {
        'None': 'rehearsal3-random-01-first-084 wanted-08-a-66 wanted-08-alias-66 wanted-08-amateur-66 edit-contact-rename-2-0 number-contact-TG_DMR_ID-high-0 number-contact-TG_DMR_ID-low-0 single-contact-Call_Type-a-0 sweep-contact-private-alert-1-0 sweep-windows-006-9 single-contact-Call_Alert-a-0 single-contact-Call_Alert-b-0 sweep-windows-001-9 third-random-22-first-082 third-random-24-first-082 fresh-random-03-64',
        'Online Alert': 'sweep-contact-private-alert-3-0 wanted-08-alias-67 wanted-08-commercial-8-68',
        'Ring': 'sweep-windows-003-9 sweep-windows-009-9 sweep-windows-015-9',
    },
    ('Digital Contact List 1', 'Call Alert'): {
        'None': 'rehearsal3-random-01-first-089 rehearsal3-random-01-first-090 edited-02-0 late-edited-02-first-001 late-edited-02-first-002 random-05-69 random-07-70 random-16-70 random-17-71 random-23-70 random-13-70 wanted-17-window-0 single-digital-Call_Type-a-0 single-digital-Call_Type-b-0 sweep-windows-002-10 number-digital-Repeater_Number-short-0 number-digital-TG_DMR_ID-high-0 number-digital-TG_DMR_ID-low-0 wanted-08-amateur-72 wanted-08-b-74 wanted-08-commercial-8-74 long-065003-after-line-65003 long-066007-after-line-1 long-070013-edited-after-line-2 long-070013-edited-after-line-70014 long-100000-after-line-100000 long-200000-after-line-1',
        'Online Alert': 'single-digital-City-b-0 single-digital-Country-b-0 single-digital-Name-b-0',
        'Online Reminder': 'wanted-18-c-0',
        'Ring': 'edit-digital-rename-2-0 single-digital-Call_Alert-a-0 sweep-windows-001-10',
    },
    ('Digital Contact List 1', 'Call Type'): {
        'Private Call': 'single-digital-TG_DMR_ID-a-0 wanted-08-c-73 wanted-18-c-1 wanted-08-e-74',
        'Group Call': 'wanted-08-e-72 wanted-08-d-74 wanted-08-e-73 edited-02-0 late-edited-02-first-001 late-edited-02-first-002',
        'All Call': 'wanted-17-window-0 random-07-70 random-13-70 random-16-70 random-17-71 random-21-69 random-23-70',
    },
    ('Digital Contact List 1', 'TG/DMR ID'): {
        '': 'edited-02-0 late-edited-02-first-001 late-edited-02-first-002',
        '1234599': 'single-digital-TG_DMR_ID-a-0',
        '193949': 'wanted-08-c-73',
        '5214182': 'wanted-18-c-1',
        '7508358': 'wanted-08-e-74',
        '13089774': 'wanted-08-e-72',
        '8241410': 'wanted-08-d-74',
        '1911728': 'wanted-08-e-73',
        '16777215': 'wanted-17-window-0 random-07-70 random-13-70 random-16-70 random-17-71 random-21-69 random-23-70',
    },
    ('GPS Roaming', 'Zone'): {
        'ZONE ALPHA': 'number-gpsroam-Latitude_Minute-high-0',
        'ZONE BETA': 'single-gpsroam-Zone-a-0',
        '': 'single-gpsroam-Zone-b-0 wanted-08-a-59 wanted-08-a-60 wanted-08-alias-59 wanted-08-amateur-60 wanted-08-b-59 wanted-08-b-60 wanted-08-c-59 wanted-08-c-60 wanted-08-commercial-8-60 wanted-08-d-60 wanted-08-e-59',
        'ZONE GAMMA': 'sweep-windows-002-7',
        'binE-WjVUr': 'wanted-08-alias-60',
        'pfhYgjuJLDu8d7Ag': 'wanted-08-amateur-59',
        'Z7.LJAEnzXN/2T': 'wanted-08-commercial-8-59',
        'UuWaQ X': 'wanted-08-d-59',
        'hUKpq3w': 'wanted-08-e-60',
    },
    ('Zone', 'B Channel'): {
        'ANA TWO': 'single-zone-A_Channel-a-0 single-zone-Zone_Hide-a-0 single-zone-Zone_Name-a-0',
        'DIGI TWELVE': 'single-zone-A_Channel-b-0 single-zone-Zone_Hide-b-0 single-zone-Zone_Name-b-0',
        'DIGI THREE': 'single-zone-B_Channel-a-0',
        'DIGI SEVEN': 'single-zone-B_Channel-b-0',
        'Z9 jcXSAdnCQ3pj': 'wanted-08-a-38',
        'qowtS3FWR-C': 'wanted-08-a-39',
        'PxGkrDDD': 'wanted-08-a-40',
        'utu.6--JmyLJBa': 'wanted-08-alias-38',
        't3CKCzaE/VS.9': 'wanted-08-alias-39',
        'ZJZ': 'wanted-08-alias-40',
        'SLZmjpYD9k': 'wanted-08-amateur-38',
        'KY5M3': 'wanted-08-amateur-39',
        'gqoUvg5sq': 'wanted-08-amateur-40',
        'WrQGYWQoruE': 'wanted-08-b-38',
        'H6nKxj6Htzv': 'wanted-08-b-39',
        'UR7BdnNrYKE-': 'wanted-08-b-40',
        'cb-T': 'wanted-08-c-38',
        'Hk3me/kjFvB3K5i2': 'wanted-08-c-39',
        '4jYnfKzV-jT': 'wanted-08-c-40',
        'itgv': 'wanted-08-commercial-8-38',
        'NAM5T4': 'wanted-08-commercial-8-39',
        'MYyM.JYvzpDc/grD': 'wanted-08-commercial-8-40',
        'L8qA/iq2x': 'wanted-08-d-38',
        '9HR.TYP qGfnwC': 'wanted-08-d-39',
        '/ysm/CFoB': 'wanted-08-d-40',
        'uY6n/ePSjzec': 'wanted-08-e-38',
        'Cxis e8Zu-': 'wanted-08-e-39',
        'B/Sg WUS9TRKN': 'wanted-08-e-40',
        'STORK 13': 'wanted2-02-a-after-01 wanted2-02-b-after-01 wanted2-02-c-after-01 wanted2-02-d-after-01 wanted2-02-e-after-01 wanted2-04-a-after-08 wanted2-04-b-after-08 wanted2-04-c-after-08 wanted2-04-d-after-08',
        'EGRET 17': 'wanted2-03-b-after-00 wanted2-04-a-after-09',
        'AVOCET 27': 'wanted2-04-b-after-10',
    },
    ('ARC4 Encryption Code', 'No.'): {
        'Off': 'number-arc4-Encryption_ID-short-0 single-arc4-Encryption_ID-a-0',
        '255': 'number-arc4-No-high-0 single-arc4-No-b-0',
        '1': 'number-arc4-No-low-0',
        '12': 'single-arc4-Encryption_ID-b-0',
        '7': 'single-arc4-No-a-0',
    },
    ('5Tone Setting', 'Information Function Name'): {
        '': 'random-03-77 random-07-77 random-23-77 single-5tone-Information_Function_Option-b-0 sweep-needed-1-007-8 wanted-16-every-second-6 wanted-16-every-second-12 wanted-16-half-6 wanted-16-half-12 wanted-16-half-15 wanted-16-less-3 wanted-16-less-6 wanted-16-less-9 wanted-16-less-12 wanted-16-less-15 wanted-16-one-3 wanted-16-one-6 wanted-16-one-9 wanted-16-one-12 wanted-16-one-15',
    },
    ('Hot Key', 'Digi Call Type'): {
        'Off': 'cell-hotkey-call-type-0-1-table-0:1 cell-hotkey-call-type-0-24-table-0:24 cell-hotkey-call-type-0-3-table-0:3 cell-hotkey-analog-object-1-table-1:1 cell-hotkey-analog-object-24-table-1:24 cell-hotkey-analog-object-3-table-1:3 cell-hotkey-call-type-1-1-table-0:1 cell-hotkey-call-type-1-24-table-0:24 cell-hotkey-call-type-1-3-table-0:3 cell-hotkey-contact-1-1-table-0:1 cell-hotkey-contact-1-24-table-0:24 cell-hotkey-contact-1-3-table-0:3 cell-hotkey-call-type-2-1-table-0:1 cell-hotkey-call-type-2-24-table-0:24 cell-hotkey-call-type-2-3-table-0:3 third-random-02-keys-0:10 third-random-02-keys-0:12 third-random-07-keys-0:16 third-random-07-keys-0:20 third-random-07-keys-0:21 wanted-03-contact-a-keys-0:2 wanted-03-contact-a-keys-0:5 cell-hotkey-menu-1-a-table-0:1 cell-hotkey-menu-1-b-table-0:9 cell-hotkey-menu-10-a-table-0:1 cell-hotkey-analog-object-1-table-1:2 cell-hotkey-analog-object-1-table-1:3 cell-hotkey-call-type-0-1-table-0:5 third-edited-02-keys-0:3 third-edited-04-keys-0:13 third-edited-04-keys-0:18 third-edited-06-keys-0:5 third-edited-06-keys-0:17 third-edited-08-keys-0:2 third-edited-08-keys-0:18',
        'Group Call': 'cell-hotkey-digital-type-1-1-table-0:1 cell-hotkey-digital-type-1-24-table-0:24 cell-hotkey-digital-type-1-3-table-0:3',
        'Person Call': 'wanted-04-a-keys-0:17 wanted-04-b-keys-0:14 wanted-04-c-keys-0:5 third-edited-08-keys-0:6',
        'All Call': 'wanted-04-a-keys-0:9 wanted-04-b-keys-0:6 wanted-04-d-keys-0:12',
        'Hot Text': 'cell-hotkey-digital-type-2-1-table-0:1 cell-hotkey-digital-type-2-24-table-0:24 cell-hotkey-digital-type-2-3-table-0:3 cell-hotkey-content-2-40-1-table-0:1 cell-hotkey-content-2-40-24-table-0:24 cell-hotkey-content-2-40-3-table-0:3 cell-hotkey-content-2-99-1-table-0:1 cell-hotkey-content-2-99-24-table-0:24 cell-hotkey-content-2-99-3-table-0:3 wanted-08-b-keys-0:20 third-edited-02-keys-0:8 third-edited-02-keys-0:10 third-edited-02-keys-0:20 third-edited-04-keys-0:2 third-edited-04-keys-0:3 third-edited-04-keys-0:9 third-edited-04-keys-0:21 third-edited-06-keys-0:2 third-edited-06-keys-0:6 third-edited-06-keys-0:8 third-edited-06-keys-0:14 third-edited-06-keys-0:23 third-edited-08-keys-0:8 third-edited-08-keys-0:10 third-edited-08-keys-0:13 third-edited-08-keys-0:16 third-edited-08-keys-0:19 third-edited-10-keys-0:3 third-edited-10-keys-0:9 third-edited-10-keys-0:12 third-edited-10-keys-0:14 third-edited-10-keys-0:20 third-edited-10-keys-0:22 third-random-24-first-108:24 third-random-24-first-110:24 third-random-24-first-111:24',
        'Call Tip': 'cell-hotkey-digital-type-3-1-table-0:1 cell-hotkey-digital-type-3-24-table-0:24 cell-hotkey-digital-type-3-3-table-0:3 wanted-08-c-keys-0:11 third-edited-02-keys-0:13 third-edited-04-keys-0:14 third-edited-06-keys-0:18 third-edited-08-keys-0:1 third-edited-08-keys-0:22 third-edited-08-keys-0:24 third-edited-10-keys-0:11 third-random-17-first-107:14 third-random-17-first-109:14 third-random-17-first-110:14',
        'State Information': 'cell-hotkey-digital-type-4-1-table-0:1 cell-hotkey-digital-type-4-24-table-0:24 cell-hotkey-digital-type-4-3-table-0:3 cell-hotkey-content-4-40-1-table-0:1 cell-hotkey-content-4-40-24-table-0:24 cell-hotkey-content-4-40-3-table-0:3 cell-hotkey-content-4-99-1-table-0:1 cell-hotkey-content-4-99-24-table-0:24 cell-hotkey-content-4-99-3-table-0:3 wanted-04-d-keys-0:5 wanted-04-d-keys-0:10 wanted-04-d-keys-0:15 wanted-08-b-keys-0:18 third-edited-02-keys-0:1 third-edited-02-keys-0:23 third-edited-04-keys-0:5 third-edited-04-keys-0:6 third-edited-04-keys-0:15 third-edited-04-keys-0:20 third-edited-06-keys-0:1 third-edited-06-keys-0:9 third-edited-06-keys-0:10 third-edited-08-keys-0:11 third-edited-08-keys-0:14 third-edited-10-keys-0:1 third-edited-10-keys-0:10 third-edited-10-keys-0:16 third-edited-10-keys-0:23',
    },
    ('Hot Key', 'Content'): {
        'Off': 'cell-hotkey-call-type-0-1-table-0:1 cell-hotkey-call-type-0-24-table-0:24 cell-hotkey-call-type-0-3-table-0:3 cell-hotkey-analog-object-1-table-1:1 cell-hotkey-analog-object-24-table-1:24 cell-hotkey-analog-object-3-table-1:3 cell-hotkey-call-type-1-1-table-0:1 cell-hotkey-call-type-1-24-table-0:24 cell-hotkey-call-type-1-3-table-0:3 cell-hotkey-contact-1-1-table-0:1 cell-hotkey-contact-1-24-table-0:24 cell-hotkey-contact-1-3-table-0:3 cell-hotkey-digital-type-1-1-table-0:1 cell-hotkey-digital-type-1-24-table-0:24 cell-hotkey-digital-type-1-3-table-0:3 wanted-04-a-keys-0:17 wanted-04-b-keys-0:14 wanted-04-c-keys-0:5 wanted-04-a-keys-0:9 wanted-04-b-keys-0:6 wanted-04-d-keys-0:12 cell-hotkey-digital-type-2-1-table-0:1 cell-hotkey-digital-type-2-24-table-0:24 cell-hotkey-digital-type-2-3-table-0:3 cell-hotkey-digital-type-3-1-table-0:1 cell-hotkey-digital-type-3-24-table-0:24 cell-hotkey-digital-type-3-3-table-0:3 cell-hotkey-digital-type-4-1-table-0:1 cell-hotkey-digital-type-4-24-table-0:24 cell-hotkey-digital-type-4-3-table-0:3 cell-hotkey-call-type-2-1-table-0:1 cell-hotkey-call-type-2-24-table-0:24 cell-hotkey-call-type-2-3-table-0:3 wanted-03-contact-a-keys-0:2 wanted-03-contact-a-keys-0:5 wanted-08-b-keys-0:20 wanted-08-c-keys-0:11 wanted-08-b-keys-0:18 cell-hotkey-menu-1-a-table-0:1 cell-hotkey-menu-1-b-table-0:9 cell-hotkey-menu-10-a-table-0:1 cell-hotkey-analog-object-1-table-1:2 cell-hotkey-analog-object-1-table-1:3 cell-hotkey-call-type-0-1-table-0:5',
        'Made up message one': 'cell-hotkey-content-2-40-1-table-0:1 cell-hotkey-content-2-40-24-table-0:24 cell-hotkey-content-2-40-3-table-0:3',
        'Hot text number 3': 'wanted-04-d-keys-0:3 wanted-04-d-keys-0:8 wanted-04-d-keys-0:13',
        'Three': 'cell-hotkey-content-2-99-1-table-0:1 cell-hotkey-content-2-99-24-table-0:24 cell-hotkey-content-2-99-3-table-0:3',
        'STATE ALPHA': 'cell-hotkey-content-4-40-1-table-0:1 cell-hotkey-content-4-40-24-table-0:24 cell-hotkey-content-4-40-3-table-0:3',
        'STATE GAMMA': 'cell-hotkey-content-4-99-1-table-0:1 cell-hotkey-content-4-99-24-table-0:24 cell-hotkey-content-4-99-3-table-0:3',
        'STATE NO 4': 'wanted-04-d-keys-0:5 wanted-04-d-keys-0:10 wanted-04-d-keys-0:15',
    },
    ('2Tone decode', '2nd Tone Frequency[Hz]'): {
        '1000.0': 'baseline-filled-table-0:1 cell-2tone-decode-second-1-table-0:1 cell-2tone-decode-second-2-table-0:2 cell-2tone-decode-second-9-table-0:9',
        '1001.0': 'baseline-filled-table-0:2',
        '1002.0': 'baseline-filled-table-0:3',
        '': 'cell-2tone-decode-answer-1-table-0:1 cell-2tone-decode-answer-2-table-0:2 cell-2tone-decode-answer-9-table-0:9 cell-2tone-decode-first-1-table-0:1 cell-2tone-decode-first-2-table-0:2 cell-2tone-decode-first-9-table-0:9 cell-2tone-decode-name-1-table-0:1 cell-2tone-decode-name-2-table-0:2 cell-2tone-decode-name-9-table-0:9 cell-2tone-decode-response-1-table-0:1 cell-2tone-decode-response-2-table-0:2 cell-2tone-decode-response-9-table-0:9 wanted-13-b-2tone-decode-0:5',
        '1772.3': 'wanted-08-a-2tone-decode-0:1',
        '1882.3': 'wanted-08-a-2tone-decode-0:4',
        '1946.2': 'wanted-08-a-2tone-decode-0:6',
        '582.2': 'wanted-08-a-2tone-decode-0:9',
    },
}
# source: the pictures <sample>-first-<number> of the samples asked4-* (`first_pictures` of their records), looked at: windows as they stood when they had just been opened, before any key or click. (window, field) -> what the box shows -> "sample numbers | sample numbers", without "asked4-" and "-first-"; "2:3-5": picture 2, lines 3 to 5 of the table. All their pictures of these boxes are here. What the records tell themselves about these windows (`read`) is the same
ASKED4 = {
    ('2Tone decode', '2nd Tone Frequency[Hz]'): {'': 'a5-c 2:1,2:3-4,2:6-8,2:10-12,3:6-8,3:10-16 | a5-d 2:2,2:5-12,3:5-15', '1029.0': 'a5-d 2:1', '1058.0': 'a5-c 2:2', '1087.0': 'a5-d 2:3', '1116.0': 'a5-d 2:4', '1145.0': 'a5-c 2:5,3:5', '1261.0': 'a5-c 2:9,3:9', '1464.0': 'a5-d 3:16'},
    ('5Tone Setting', 'Information Function Name'): {'': 'a13-a 1-6 | a13-b 1-6'},
    ('AM Air', 'Scan'): {'Add': 'a14-i 1-3 | a14-k 1-3 | a7-f 1-2 | a7-g 1-2'},
    ('AM/FM', 'AM VFO/MEM'): {'MEM': 'a7-e 2'},
    ('AM/FM', 'FM VFO/MEM'): {'MEM': 'a7-d 2'},
    ('APRS', 'Aprs Alt Data'): {'191': 'a14-c 1', '247': 'a14-d 1', '3046': 'a14-f 1', '572': 'a14-e 1'},
    ('APRS', 'Aprs Alt Data unit'): {'Meter': 'a14-c 1 | a14-d 1 | a14-e 1 | a14-f 1'},
    ('Channel', '2TONE Decode'): {'': 'a1-a 1-2 | a1-b 1-6 | a1-c 1-6 | a1-d 1-6 | a10-a 1-10 | a10-b 1-10 | a10-c 1-16 | a10-d 1-16 | a10-e 1-12 | a10-f 1-12 | a15-a 2-6 | a15-b 2-6 | a5-a 1-12 | a5-b 1-15 | a5-e 1-5 | a5-f 1-5 | a5-g 1-6 | a5-h 1-6', '1': 'a5-d 4-5,7-8', '2': 'a5-c 4-6,8-9', '4': 'a5-d 6', '5': 'a5-c 7'},
    ('Channel', '2Tone ID'): {'': 'a1-a 1-2 | a10-a 1-10 | a10-b 1-10 | a10-c 1-16 | a10-d 1-16 | a10-e 1-12 | a10-f 1-12 | a15-a 2-6 | a15-b 2-6 | a5-c 4-9 | a5-d 4-8 | a5-e 1-5 | a5-f 1-5 | a5-g 1-6 | a5-h 1-6', '1': 'a1-b 1,3,5 | a1-c 2,4,6 | a1-d 1-6 | a5-b 1-12', '2': 'a5-a 1-9', '3': 'a5-a 10-12', '4': 'a1-c 1,3,5', '5': 'a1-b 2,4,6', '6': 'a5-b 13-15'},
    ('Channel', '5Tone ID'): {'': 'a1-a 1-2 | a10-a 1-10 | a10-b 1-10 | a10-c 1-16 | a10-d 1-16 | a10-e 1-12 | a10-f 1-12 | a15-a 2-6 | a15-b 2-6 | a5-c 4-9 | a5-d 4-8 | a5-e 1-5 | a5-f 1-5 | a5-g 1-6 | a5-h 1-6', '1': 'a1-b 1,3,5 | a1-c 2,4,6 | a1-d 1-6 | a5-b 1-12', '2': 'a5-a 1-9', '3': 'a1-b 2,4,6 | a5-a 10-12', '4': 'a1-c 1,3,5', '6': 'a5-b 13-15'},
    ('Channel', 'AES Digital Encryption'): {'10': 'a5-g 3', '13': 'a5-h 3', '42': 'a5-g 1', '45': 'a5-h 1', 'Off': 'a5-g 2 | a5-h 2'},
    ('Channel', 'ARC4 Encryption Code'): {'114': 'a5-h 4', '154': 'a5-g 4', '37': 'a5-h 6', '82': 'a5-g 6', 'Off': 'a5-g 5 | a5-h 5'},
    ('Channel', 'Analog APRS PTT Mode'): {'End Of Transmission': 'a1-c 1,3,5', 'Start Of Transmission': 'a1-b 2,4,6'},
    ('Channel', 'Analog APRS Report Freq'): {'3': 'a1-b 2,4,6', '6': 'a1-c 1,3,5'},
    ('Channel', 'Band Width'): {'12.5K': 'a1-a 1-2 | a1-b 1,3,5 | a1-c 2,4,6 | a1-d 1-6 | a10-a 1-10 | a10-b 1-10 | a10-c 1-16 | a10-d 1-16 | a10-e 1-12 | a10-f 1-12 | a15-a 2-6 | a15-b 2-6 | a5-a 1-12 | a5-b 1-15 | a5-c 4-9 | a5-d 4-8 | a5-e 1-5 | a5-f 1-5 | a5-g 1-6 | a5-h 1-6', '25K': 'a1-b 2,4,6 | a1-c 1,3,5'},
    ('Channel', 'Busy Lock/TX Permit'): {'Channel Free': 'a1-c 1,3,5', 'ChannelFree': 'a1-b 1,3,5', 'Different CDT': 'a1-b 2,4,6', 'Different Color Code': 'a1-c 2,4,6'},
    ('Channel', 'Channel Type'): {'D+A TX D': 'a1-d 2,4,6'},
    ('Channel', 'Color Code'): {'0': 'a10-a 1 | a10-b 1 | a15-a 5 | a15-b 4-5 | a5-h 6', '1': 'a1-a 1-2 | a1-b 2,6 | a1-c 1 | a10-c 1-16 | a10-d 1,3,8,11,14 | a10-e 1-12 | a10-f 1-12 | a5-a 1-12 | a5-b 1-15 | a5-c 4-9 | a5-d 4-8 | a5-e 1-5 | a5-f 1-5', '10': 'a10-a 7 | a10-b 7 | a5-h 2', '11': 'a1-b 4 | a1-d 2,4,6 | a15-a 4', '12': 'a10-a 8 | a10-b 8 | a10-d 10', '13': 'a10-a 9 | a10-b 9 | a10-d 15 | a15-a 2,6 | a5-h 1,5', '14': 'a1-c 5 | a5-g 6', '15': 'a10-a 10 | a10-b 10', '2': 'a10-a 2 | a10-b 2 | a10-d 12 | a15-b 2', '3': 'a10-d 2,13', '4': 'a1-c 2,4,6 | a10-a 3 | a10-b 3 | a10-d 4,9 | a15-b 3 | a5-h 3', '5': 'a10-a 4 | a10-b 4 | a5-g 4 | a5-h 4', '6': 'a1-d 1,3,5 | a15-a 3 | a15-b 6 | a5-g 1,5', '7': 'a10-a 5 | a10-b 5 | a10-d 5,16', '8': 'a1-c 3 | a10-a 6 | a10-b 6 | a10-d 6-7 | a5-g 3', '9': 'a1-b 1,3,5 | a5-g 2'},
    ('Channel', 'DMR MODE'): {'DCDM TS split': 'a10-e 3,6,9 | a10-f 3,6,9,12', 'DCDM/Double Slot': 'a1-c 2,4,6 | a10-e 2,5,12 | a10-f 2,5,8,11', 'DMO/simplex': 'a1-b 4,6 | a1-c 3,5 | a1-d 3-6 | a10-e 4,7,10 | a15-a 2-6 | a15-b 2-6 | a5-a 1-12 | a5-b 1-15 | a5-c 4-9 | a5-d 4-8 | a5-e 1-5 | a5-f 1-5 | a5-g 1-6 | a5-h 1-6', 'Repeater': 'a1-a 1-2 | a1-b 1-3,5 | a1-c 1 | a1-d 1-2 | a10-a 1-10 | a10-b 1-10 | a10-c 1-16 | a10-d 1-16 | a10-e 1,8,11 | a10-f 1,4,7,10'},
    ('Channel', 'DTMF ID'): {'': 'a1-a 1-2 | a10-a 1-10 | a10-b 1-10 | a10-c 1-16 | a10-d 1-16 | a10-e 1-12 | a10-f 1-12 | a15-a 2-6 | a15-b 2-6 | a5-c 4-9 | a5-d 4-8 | a5-e 1-5 | a5-f 1-5 | a5-g 1-6 | a5-h 1-6', '1': 'a1-b 1,3,5 | a1-c 2,4,6 | a1-d 1-6 | a5-b 1-12', '2': 'a5-a 1-9', '3': 'a1-c 1,3,5 | a5-a 10-12', '4': 'a1-b 2,4,6', '6': 'a5-b 13-15'},
    ('Channel', 'Digital APRS PTT Mode'): {'On': 'a1-b 1,3,5 | a1-c 2,4,6'},
    ('Channel', 'Digital APRS Report Channel'): {'4': 'a1-b 1,3,5', '6': 'a1-c 2,4,6'},
    ('Channel', 'Optional Signal'): {'2Tone': 'a1-c 1,3,5 | a5-a 2,5,8,11 | a5-b 2,5,8,11,14 | a5-c 4-9 | a5-d 4-8', '5Tone': 'a1-b 2,4,6 | a5-a 3,6,9,12 | a5-b 3,6,9,12,15 | a5-e 1-5 | a5-f 1-5', 'DTMF': 'a5-a 1,4,7,10 | a5-b 1,4,7,10,13', 'Off': 'a1-a 1-2 | a1-b 1,3,5 | a1-c 2,4,6 | a1-d 1-6 | a10-a 1-10 | a10-b 1-10 | a10-c 1-16 | a10-d 1-16 | a10-e 1-12 | a10-f 1-12 | a15-a 2-6 | a15-b 2-6 | a5-g 1-6 | a5-h 1-6'},
    ('Channel', 'R5ToneEot'): {'1': 'a1-b 1,3,5 | a1-c 2,4,6 | a1-d 1-6 | a5-b 1-15', '2': 'a5-a 1-12', '4': 'a1-b 2,4,6', '5': 'a1-c 1,3,5', 'customize': 'a1-a 1-2 | a10-a 1-10 | a10-b 1-10 | a10-c 1-16 | a10-d 1-16 | a10-e 1-12 | a10-f 1-12 | a15-a 2-6 | a15-b 2-6 | a5-c 4-9 | a5-d 4-8 | a5-e 1-5 | a5-f 1-5 | a5-g 1-6 | a5-h 1-6'},
    ('Channel', 'R5toneBot'): {'1': 'a1-b 1,3,5 | a1-c 2,4,6 | a1-d 1-6 | a5-b 1-15', '2': 'a1-b 2,4,6 | a5-a 1-12', '3': 'a1-c 1,3,5', 'customize': 'a1-a 1-2 | a10-a 1-10 | a10-b 1-10 | a10-c 1-16 | a10-d 1-16 | a10-e 1-12 | a10-f 1-12 | a15-a 2-6 | a15-b 2-6 | a5-c 4-9 | a5-d 4-8 | a5-e 1-5 | a5-f 1-5 | a5-g 1-6 | a5-h 1-6'},
    ('Channel', 'Radio ID'): {'': 'a10-a 1-10 | a10-b 1-10 | a10-c 1-16 | a10-d 1-16 | a10-e 1-12 | a10-f 1-12 | a5-a 1-12 | a5-b 1-15 | a5-c 4-9 | a5-d 4-8 | a5-e 1-5 | a5-f 1-5 | a5-g 1-6 | a5-h 1-6', 'GAZEFIDA': 'a1-c 3,5', 'KIMINUDA': 'a1-c 4,6', 'LUNEPIFA': 'a1-d 4,6', 'MISUMACA': 'a1-b 3,5', 'NUVEMOFA': 'a1-d 3,5', 'TEDALOCA': 'a1-b 4,6'},
    ('Channel', 'Reverse'): {'not ticked': 'a1-d 2,4,6 | a10-d 9,11'},
    ('Channel', 'Squelch Mode'): {'CTC/DCS&Optional Signal': 'a1-b 2,4,6', 'CTC/DCS|Optional Signal': 'a1-c 1,3,5', 'Carrier': 'a1-a 1-2 | a1-b 1,3,5 | a1-c 2,4,6 | a1-d 1-6 | a10-a 1-10 | a10-b 1-10 | a10-c 1-16 | a10-d 1-16 | a10-e 1-12 | a10-f 1-12 | a15-a 2-6 | a15-b 2-6 | a5-a 1-12 | a5-b 1-15 | a5-c 4-9 | a5-d 4-8 | a5-e 1-5 | a5-f 1-5 | a5-g 1-6 | a5-h 1-6'},
    ('Channel', 'TX Interrupt'): {'Off': 'a1-b 1,3,5 | a1-c 2,4,6'},
    ('Channel', 'Talk Around(Simplex)'): {'not ticked': 'a1-a 1-2 | a1-b 2,4,6 | a1-c 1,3,5 | a10-a 1-10 | a10-b 1-10 | a10-c 1-2,4-6,9-10,12-14 | a10-d 1-2,5,7,10,13-14,16 | a10-e 1-12 | a10-f 1-12 | a15-a 2-6 | a15-b 2-6 | a5-a 1-12 | a5-b 1-15 | a5-c 4-9 | a5-d 4-8 | a5-e 1-5 | a5-f 1-5 | a5-g 1-6 | a5-h 1-6', 'ticked': 'a1-b 1,3,5 | a1-c 2,4,6 | a1-d 1-6 | a10-c 3,7-8,11,15-16 | a10-d 3-4,6,8-9,11-12,15'},
    ('Contact/Talk Groups', 'Call Alert'): {'None': 'a11-a 1-6 | a11-b 1,4 | a15-a 12-16 | a15-b 12-16', 'Online Alert': 'a11-b 2-3,5-6'},
    ('Contact/Talk Groups', 'Call Type'): {'Group Call': 'a11-a 3-4,6'},
    ('Contact/Talk Groups', 'TG/DMR ID'): {'10717145': 'a11-a 3', '11045816': 'a15-b 15', '11489212': 'a11-a 4', '13525068': 'a15-a 16', '14097383': 'a15-b 13', '14852369': 'a15-a 15', '15643291': 'a15-b 14', '15740367': 'a15-a 14', '16777215': 'a11-a 1 | a11-b 1,3-4,6', '2127132': 'a11-b 5', '4583735': 'a15-a 12', '4590371': 'a11-a 6', '7876578': 'a15-b 16', '8453656': 'a11-a 2', '9314471': 'a15-a 13', '9467318': 'a15-b 12', '9495150': 'a11-b 2', '9665202': 'a11-a 5'},
    ('Digital Contact List 1', 'Call Alert'): {'None': 'a11-c 1-8 | a11-d 3-4,7-8 | a12-a 1-3 | a12-b 1-3 | a12-c 1-3 | a12-d 1-6 | a12-e 1-3', 'Online Alert': 'a11-d 1-2,5-6'},
    ('Digital Contact List 1', 'Call Type'): {'All Call': 'a11-c 2 | a11-d 2,4,6,8 | a12-a 1 | a12-b 1 | a12-c 1 | a12-d 1,4 | a12-e 1', 'Group Call': 'a11-c 1,3,5,7 | a11-d 1,3,5,7', 'Private Call': 'a11-c 4,6,8 | a12-a 2-3 | a12-b 2-3 | a12-c 2-3 | a12-d 2-3,5-6 | a12-e 2-3'},
    ('Digital Contact List 1', 'TG/DMR ID'): {'11821770': 'a12-c 3', '11865255': 'a11-c 8', '14317896': 'a11-c 5', '14776042': 'a12-b 2', '15257984': 'a12-a 3', '15788890': 'a11-c 3', '16777215': 'a11-c 2 | a11-d 2,4,6,8 | a12-a 1 | a12-b 1 | a12-c 1 | a12-d 1,4 | a12-e 1', '1919517': 'a11-c 7', '3001301': 'a11-d 3', '3549421': 'a11-c 6', '3751747': 'a11-d 7', '3795240': 'a12-d 6', '4107643': 'a11-c 1', '4517999': 'a11-d 1', '5207979': 'a12-c 2', '5491761': 'a12-e 3', '7169962': 'a11-d 5', '7247645': 'a12-d 5', '7335636': 'a12-d 3', '7569369': 'a12-b 3', '7783711': 'a12-a 2', '7985809': 'a12-d 2', '9620315': 'a11-c 4', '9798659': 'a12-e 2'},
    ('GPS Roaming', 'Zone'): {'': 'a14-a 3-8 | a14-b 3-8'},
    ('Hot Key', 'Content'): {'MESSAGE DODEPUPA': 'a2-g-1 1:24,2:24', 'MESSAGE DOGOSOPA': 'a2-g-1 1:18,2:18', 'MESSAGE DUPURODO': 'a8-a 1:9,2:9', 'MESSAGE GILULULA': 'a2-d 1:11,2:11', 'MESSAGE GUFALUKA': 'a2-c 1:21,2:21', 'MESSAGE KEDEBIHA': 'a2-b-1 1:20,2:20', 'MESSAGE LIPAMUMA': 'a2-e 1:22,2:22', 'MESSAGE LONUTIJA': 'a2-b-2 1:17,2:17', 'MESSAGE LOTURUNA': 'a2-f 1:12,2:12', 'MESSAGE LOVAPISA': 'a2-i 1:24,2:24', 'MESSAGE LUREROFO': 'a8-b 1:2,2:2', 'MESSAGE MORAGOQA': 'a2-g-2 1:24,2:24', 'MESSAGE MULOTEGA': 'a2-a 1:24,2:24', 'MESSAGE PUFIPOHA': 'a2-b-1 1:24,2:24', 'MESSAGE SESUKEMA': 'a2-e 1:16,2:16', 'MESSAGE SOGIZOQA': 'a2-g-2 1:17,2:17', 'MESSAGE SUGADOGA': 'a2-a 1:19,2:19', 'MESSAGE SUKUZIKA': 'a2-c 1:16,2:16', 'MESSAGE SUMISAJA': 'a2-b-2 1:24,2:24', 'MESSAGE TANEMALA': 'a2-d 1:24,2:24', 'MESSAGE TONUTERA': 'a2-h 1:20,2:20', 'MESSAGE VEDERONA': 'a2-f 1:18,2:18', 'Off': 'a15-a 27:1-24 | a15-b 27:1-24 | a2-a 1:1-18,1:20-21,1:23,2:1-18,2:20-21,2:23 | a2-b-1 1:1-19,1:22-23,2:1-19,2:22-23 | a2-b-2 1:1-16,1:19-23,2:1-16,2:19-23 | a2-c 1:1-15,1:17-18,1:20,1:22-24,2:1-15,2:17-18,2:20,2:22-24 | a2-d 1:1-10,1:13-23,2:1-10,2:13-23 | a2-e 1:1-15,1:18-21,1:23-24,2:1-15,2:18-21,2:23-24 | a2-f 1:1-11,1:14-17,1:19-24,2:1-11,2:14-17,2:19-24 | a2-g-1 1:1-17,1:20-23,2:1-17,2:20-23 | a2-g-2 1:1-16,1:18-19,1:21-23,2:1-16,2:18-19,2:21-23 | a2-h 1:1-19,1:22-24,2:1-19,2:22-24 | a2-i 1:1-19,1:21-23,2:1-19,2:21-23 | a8-a 1:1,1:4-5,1:7-8,1:10-18,1:20-24,2:1,2:4-5,2:7-8,2:10-18,2:20-24 | a8-b 1:1,1:3-8,1:10-20,1:22-24,2:1,2:3-8,2:10-20,2:22-24', 'STATE DETATUKA': 'a2-c 1:19,2:19', 'STATE DUREREDO': 'a8-a 1:3,2:3', 'STATE FEBEGADO': 'a8-a 1:6,2:6', 'STATE FIGOZAQA': 'a2-g-2 1:20,2:20', 'STATE LEBIMENA': 'a2-f 1:13,2:13', 'STATE LIKUGIFO': 'a8-b 1:21,2:21', 'STATE MIVAKOGA': 'a2-a 1:22,2:22', 'STATE NOSUKOFO': 'a8-b 1:9,2:9', 'STATE NOZIKODO': 'a8-a 1:19,2:19', 'STATE NUZUFAJA': 'a2-b-2 1:18,2:18', 'STATE PONAKOMA': 'a2-e 1:17,2:17', 'STATE POPAFOSA': 'a2-i 1:20,2:20', 'STATE REPEKEDO': 'a8-a 1:2,2:2', 'STATE VEZUFIRA': 'a2-h 1:21,2:21', 'STATE VUPOFOPA': 'a2-g-1 1:19,2:19', 'STATE VUREBAHA': 'a2-b-1 1:21,2:21', 'STATE ZAVUTULA': 'a2-d 1:12,2:12'},
    ('Hot Key', 'Digi Call Type'): {'All Call': 'a2-a 1:8,2:8 | a2-h 1:14,2:14', 'Call Tip': 'a2-a 1:11,1:23,2:11,2:23 | a2-b-1 1:18,1:23,2:18,2:23 | a2-b-2 1:16,1:19,2:16,2:19 | a2-c 1:15,1:20,2:15,2:20 | a2-d 1:10,1:18,2:10,2:18 | a2-e 1:13,1:21,2:13,2:21 | a2-f 1:11,1:14,2:11,2:14 | a2-g-1 1:16,1:21,2:16,2:21 | a2-g-2 1:12,1:23,2:12,2:23 | a2-h 1:17,2:17 | a2-i 1:18,1:23,2:18,2:23', 'Group Call': 'a2-a 1:1-2,1:7,2:1-2,2:7 | a2-b-1 1:13,2:13 | a2-c 1:4,1:12,2:4,2:12 | a2-d 1:5,1:7,2:5,2:7 | a2-e 1:2,2:2 | a2-h 1:8,2:8 | a2-i 1:2,1:10,2:2,2:10', 'Hot Text': 'a2-a 1:19,1:24,2:19,2:24 | a2-b-1 1:20,1:24,2:20,2:24 | a2-b-2 1:17,1:24,2:17,2:24 | a2-c 1:16,1:21,2:16,2:21 | a2-d 1:11,1:24,2:11,2:24 | a2-e 1:16,1:22,2:16,2:22 | a2-f 1:12,1:18,2:12,2:18 | a2-g-1 1:18,1:24,2:18,2:24 | a2-g-2 1:17,1:24,2:17,2:24 | a2-h 1:20,2:20 | a2-i 1:19,1:24,2:19,2:24 | a8-a 1:9,1:13-14,1:21,2:9,2:13-14,2:21 | a8-b 1:2,1:6,1:12,1:15,2:2,2:6,2:12,2:15', 'Off': 'a15-a 27:1-24 | a15-b 27:1-24 | a2-a 1:3-6,1:9-10,1:12-18,1:20-21,2:3-6,2:9-10,2:12-18,2:20-21 | a2-b-1 1:1-12,1:14,1:16-17,1:19,1:22,2:1-12,2:14,2:16-17,2:19,2:22 | a2-b-2 1:1-9,1:11,1:13-15,1:20-23,2:1-9,2:11,2:13-15,2:20-23 | a2-c 1:2-3,1:5-7,1:9-11,1:13-14,1:17-18,1:22-24,2:2-3,2:5-7,2:9-11,2:13-14,2:17-18,2:22-24 | a2-d 1:1-4,1:8-9,1:13-17,1:19-23,2:1-4,2:8-9,2:13-17,2:19-23 | a2-e 1:3-12,1:14-15,1:18-20,1:23-24,2:3-12,2:14-15,2:18-20,2:23-24 | a2-f 1:1-10,1:15-17,1:19-24,2:1-10,2:15-17,2:19-24 | a2-g-1 1:1-15,1:17,1:20,1:22-23,2:1-15,2:17,2:20,2:22-23 | a2-g-2 1:1-11,1:13-16,1:18-19,1:21-22,2:1-11,2:13-16,2:18-19,2:21-22 | a2-h 1:1-7,1:9-11,1:13,1:15-16,1:18-19,1:22-24,2:1-7,2:9-11,2:13,2:15-16,2:18-19,2:22-24 | a2-i 1:1,1:3-7,1:11-17,1:21-22,2:1,2:3-7,2:11-17,2:21-22 | a8-a 1:1,1:4-5,1:7-8,1:10-12,1:15-18,1:20,1:22-24,2:1,2:4-5,2:7-8,2:10-12,2:15-18,2:20,2:22-24 | a8-b 1:1,1:3-5,1:8,1:10-11,1:13,1:16-20,1:22-24,2:1,2:3-5,2:8,2:10-11,2:13,2:16-20,2:22-24', 'Person Call': 'a2-b-1 1:15,2:15 | a2-b-2 1:10,1:12,2:10,2:12 | a2-c 1:1,1:8,2:1,2:8 | a2-d 1:6,2:6 | a2-e 1:1,2:1 | a2-h 1:12,2:12 | a2-i 1:8-9,2:8-9', 'State Information': 'a2-a 1:22,2:22 | a2-b-1 1:21,2:21 | a2-b-2 1:18,2:18 | a2-c 1:19,2:19 | a2-d 1:12,2:12 | a2-e 1:17,2:17 | a2-f 1:13,2:13 | a2-g-1 1:19,2:19 | a2-g-2 1:20,2:20 | a2-h 1:21,2:21 | a2-i 1:20,2:20 | a8-a 1:2-3,1:6,1:19,2:2-3,2:6,2:19 | a8-b 1:7,1:9,1:14,1:21,2:7,2:9,2:14,2:21'},
    ('Scan List', 'Priority Channel 1'): {'BEDESULE': 'a4-d 4', 'BUPIREHE': 'a4-a 4', 'FUBEBOLE': 'a4-d 2', 'GOZEFAKE': 'a4-c 2', 'LUNAVIHE': 'a4-a 3', 'MAGILULE': 'a4-d 5', 'NETUKIKE': 'a4-c 5', 'NIGIMOKE': 'a4-c 3', 'NOPEPEHE': 'a4-a 5', 'Off': 'a4-a 1-2 | a4-b 1-2 | a4-c 1 | a4-d 1 | a9-e 1-5 | a9-f 1-5', 'PUSEMOJE': 'a4-b 5', 'TIRAGILE': 'a4-d 3', 'VEPAGOJE': 'a4-b 4', 'ZIRESOJE': 'a4-b 3', 'ZOBOVUKE': 'a4-c 4'},
    ('Scan List', 'Priority Channel 2'): {'DUBAGOLE': 'a4-d 5', 'FIDATIKE': 'a4-c 3', 'GEBABELE': 'a4-d 4', 'MEPAZIKE': 'a4-c 4', 'NIRENUJE': 'a4-b 2', 'NOMUNEJE': 'a4-b 5', 'Off': 'a4-a 3-4 | a4-b 3-4 | a4-d 2 | a9-e 1-5 | a9-f 1-5', 'PUTILALE': 'a4-d 3', 'ROVABUHE': 'a4-a 5', 'TADUSIJE': 'a4-b 1', 'VEDADIHE': 'a4-a 2', 'VELOMOKE': 'a4-c 2', 'VEZUDELE': 'a4-d 1', 'VIGORAHE': 'a4-a 1', 'VUKELOKE': 'a4-c 5', 'ZIZISEKE': 'a4-c 1'},
    ('VFO Scan', 'VFO Scan End Freq(UHF)'): {'462.98760': 'a14-g 2', '477.64220': 'a14-h 2'},
    ('VFO Scan', 'VFO Scan End Freq(VHF)'): {'167.77780': 'a14-g 2', '172.05060': 'a14-h 2'},
    ('VFO Scan', 'VFO Scan Start Freq(UHF)'): {'402.71830': 'a14-h 2', '411.12340': 'a14-g 2'},
    ('VFO Scan', 'VFO Scan Start Freq(VHF)'): {'137.90910': 'a14-h 2', '141.33330': 'a14-g 2'},
    ('Zone', 'A Channel'): {'': 'a3-g 1 | a3-h 1 | a9-c 4-5 | a9-d 1-2,5', 'BALIGOLO': 'a9-c 2', 'BARISUZA': 'a3-c-2 2', 'BEPUZIZA': 'a3-c-2 6', 'DARAKOZA': 'a3-c-2 4', 'DATO_': 'a15-a 7,10', 'DEDOREMO': 'a9-d 4', 'DETOPIDE': 'a3-f 2,6', 'DIVELEDE': 'a3-f 1', 'DUBARUBE': 'a3-d 3', 'FAVEMOCE': 'a3-e 4', 'FEGEBIGE': 'a3-h 4', 'FILODIDE': 'a3-f 4', 'FONOKOVA': 'a3-b-1 3', 'FUBAPEWA': 'a3-b-2 3', 'GOBUSULO': 'a9-c 3', 'GOLIFAXA': 'a3-c-1 6', 'KABIFUZA': 'a3-c-2 1', 'KALIMUTA': 'a3-a 3', 'KAZO_': 'a15-b 7,11', 'KIPUMUDE': 'a3-f 3', 'KOGAKEGE': 'a3-h 6', 'KOPAPEBE': 'a3-d 6', 'KUKATACE': 'a3-e 2', 'KUMAMUWA': 'a3-b-2 1', 'LIGIFOVA': 'a3-b-1 2', 'LODAKETA': 'a3-a 1', 'LUTERIMO': 'a9-d 3', 'MAGEMAGE': 'a3-h 2', 'MAGEMEXA': 'a3-c-1 4', 'MIGAMITA': 'a3-a 4', 'MIZAGOGE': 'a3-h 7', 'MUKUNUCE': 'a3-e 6', 'MUSIKACE': 'a3-e 5', 'NALULUGE': 'a3-h 5', 'NANOKUTA': 'a3-a 5-6', 'NEBU__VOPE': 'a15-a 9', 'NIBABUGE': 'a3-h 3', 'NINOGOCE': 'a3-e 1', 'NUNEZAFE': 'a3-g 5', 'PAKOLUVA': 'a3-b-1 5', 'PIBANUTA': 'a3-a 2', 'PITIVOVA': 'a3-b-1 4', 'POKAKIWA': 'a3-b-2 6', 'PUNATAFE': 'a3-g 3', 'REKEZEFE': 'a3-g 7', 'RETULAXA': 'a3-c-1 3', 'RUNUBIXA': 'a3-c-1 1', 'RUPIGIVA': 'a3-b-1 1,6', 'SAZEBIXA': 'a3-c-1 5', 'SAZOSIXA': 'a3-c-1 2', 'SEKESOFE': 'a3-g 2', 'SIGABIDE': 'a3-f 5', 'SINUNIWA': 'a3-b-2 2', 'SUTAZABE': 'a3-d 1,5', 'TELIMIBE': 'a3-d 2', 'TOREFOLO': 'a9-c 1', 'VEPABIFE': 'a3-g 4', 'VIDOFOZA': 'a3-c-2 5', 'VIKUDACE': 'a3-e 3', 'VODIDIWA': 'a3-b-2 4', 'VUBAVIBE': 'a3-d 4', 'ZARIREZA': 'a3-c-2 3', 'ZEPOKUFE': 'a3-g 6', 'ZIMUSOWA': 'a3-b-2 5', '_NELO': 'a15-b 9', '_SADE_DAGE_': 'a15-b 10', '__GEPA': 'a15-a 8,11', '__PAMU': 'a15-b 8'},
    ('Zone', 'B Channel'): {'': 'a3-g 1 | a3-h 1 | a9-c 4-5 | a9-d 1-2,5', 'BAFANIGE': 'a3-h 2', 'BALIGOLO': 'a9-c 2', 'BEPUZIZA': 'a3-c-2 6', 'BIKOZUTA': 'a3-a 4', 'DATO_': 'a15-a 7,10', 'DEDOREMO': 'a9-d 4', 'DETOPIDE': 'a3-f 3,6', 'DIPEFATA': 'a3-a 1', 'DUPOMAVA': 'a3-b-1 2', 'FALOTOWA': 'a3-b-2 3', 'FASAMUGE': 'a3-h 3', 'FUTOTOCE': 'a3-e 3', 'GABIDAGE': 'a3-h 5', 'GEPEKAXA': 'a3-c-1 1', 'GOBUSULO': 'a9-c 3', 'GOLIFAXA': 'a3-c-1 3,6', 'GOREVIVA': 'a3-b-1 3', 'KAZO_': 'a15-b 7,11', 'KEGODOFE': 'a3-g 2', 'KOFIKETA': 'a3-a 3', 'KOGAKEGE': 'a3-h 6', 'KOPAPEBE': 'a3-d 6', 'KUBAROWA': 'a3-b-2 4', 'LAZIPUBE': 'a3-d 1', 'LITEKIWA': 'a3-b-2 1', 'LUTERIMO': 'a9-d 3', 'MESAPIXA': 'a3-c-1 4', 'MIPEVOFE': 'a3-g 5', 'MIZAGOGE': 'a3-h 7', 'MOMOBUDE': 'a3-f 4', 'MUKUNUCE': 'a3-e 4,6', 'MUSIKACE': 'a3-e 1,5', 'NANOKUTA': 'a3-a 5-6', 'NEBU__VOPE': 'a15-a 9', 'NESIBEBE': 'a3-d 5', 'NILAMOBE': 'a3-d 2', 'NINOGOCE': 'a3-e 2', 'NOTEZETA': 'a3-a 2', 'PAKOLUVA': 'a3-b-1 5', 'PAPOPIZA': 'a3-c-2 4', 'PIRAROBE': 'a3-d 4', 'POKAKIWA': 'a3-b-2 6', 'REKEZEFE': 'a3-g 7', 'RISUSADE': 'a3-f 2', 'RUFITOZA': 'a3-c-2 3', 'RUPIGIVA': 'a3-b-1 6', 'SAFEPOFE': 'a3-g 3', 'SAZEBIXA': 'a3-c-1 2,5', 'SIGABIDE': 'a3-f 5', 'SOBOKEFE': 'a3-g 4', 'SUTAZABE': 'a3-d 3', 'TAVUSIZA': 'a3-c-2 1', 'TIGUGOWA': 'a3-b-2 2', 'TOREFOLO': 'a9-c 1', 'VEGAPODE': 'a3-f 1', 'VIDOFOZA': 'a3-c-2 5', 'VIZONEGE': 'a3-h 4', 'ZEPOKUFE': 'a3-g 6', 'ZIMUSOWA': 'a3-b-2 5', 'ZUBUFIVA': 'a3-b-1 4', 'ZUKUTIVA': 'a3-b-1 1', 'ZUMUFEZA': 'a3-c-2 2', '_NELO': 'a15-b 9', '_SADE_DAGE_': 'a15-b 10', '__GEPA': 'a15-a 8,11', '__PAMU': 'a15-b 8'},
}

# source: the same of the samples asked5-*, without "asked5-" and "-first-". A few pictures stand for each other: where the whole drawing of a box is the same, one of them was looked at
ASKED5 = {
    ('5Tone Setting', 'Information Function Name'): {'': '10-2a 1-16 | 10-2b 1-16'},
    ('AM Air', 'Frequency[MHz]'): {'108.00000': '10-1a 1'},
    ('AM Air', 'Name'): {'': '10-1a 1-3'},
    ('AM Air', 'Scan'): {'Add': '10-1a 1-3 | 10-1b 1-2,4-6'},
    ('AM/FM', 'AM VFO/MEM'): {'MEM': '1-b1 48 | 1-b2 46 | 1-c1 48 | 1-c2-1 46 | 1-c2-2 46 | 1-d2-1 46 | 1-d2-2 46 | 1-e1-1 48 | 1-e1-2 48 | 1-e2 46 | 11-3a 52 | 11-3b 50'},
    ('AM/FM', 'FM VFO/MEM'): {'MEM': '1-b1 48 | 1-b2 46 | 1-c1 48 | 1-c2-1 46 | 1-c2-2 46 | 1-d2-1 46 | 1-d2-2 46 | 1-e1-1 48 | 1-e1-2 48 | 1-e2 46 | 11-3a 52 | 11-3b 50'},
    ('APRS', 'Report Channel 1'): {'ROMUPUEM1': '11-3a 42'},
    ('APRS', 'Report Channel 2'): {'ROMUPUEM1': '11-3a 42'},
    ('APRS', 'Report Channel 3'): {'ROMUPUEM1': '11-3a 42'},
    ('APRS', 'Report Channel 4'): {'ROMUPUEM1': '11-3a 42'},
    ('APRS', 'Report Channel 5'): {'ROMUPUEM1': '11-3a 42'},
    ('APRS', 'Report Channel 6'): {'ROMUPUEM1': '11-3a 42'},
    ('Alarm Setting', 'Digital Emergency Channel'): {'ROMUPUEM1': '11-3a 41'},
    ('Auto repeater', 'Auto Repeater(UHF)'): {'250.00 KHz': '1-e2 40', '475.00 KHz': '1-b2 40', '700.00 KHz': '1-b1 40'},
    ('Auto repeater', 'Auto Repeater(VHF)'): {'250.00 KHz': '1-e2 40', '475.00 KHz': '1-b2 40', '700.00 KHz': '1-b1 40'},
    ('Auto repeater', 'Roaming Zone'): {'VIGIREEM1': '11-3a 44'},
    ('Channel', '2TONE Decode'): {'': '1-d1 16-25 | 1-d2-2 16-20,29-33 | 1-f1 1-5,10-14 | 1-f2 1-5,10-14 | 11-6a 1-32 | 11-6b 1-32 | 7-a 1-67 | 7-b 1-70 | 7-c 1-27 | gap-a 1-10 | gap-b 1-10 | vfo-a 1-4 | vfo-b 1-4', '12': '1-c2-1 19,30', '3': '1-a1 16-20,29-33 | 1-b1 16-20,29-33 | 1-c2-2 16-20,29-33 | 1-e1-2 16-20,29-33 | 1-e2 16-20,29-33 | 3-a 1-8 | 3-b 1-8 | 3-e 1-8 | 3-f 1-8 | 3-g 1-8 | own-b 1-14', '4': '1-a2 16-20,29-33 | 1-a3 16-20,29-33 | 1-b2 16-20,29-33 | 1-c2-1 16-18,20,29,31-33 | 1-e1-1 16-18,20,29,31-33 | 11-3a 16-18,20,33,35-37 | 3-h 1-8 | 3-i 1-8', '5': '1-c1 16-20,29-33 | own-a 1-14', '6': '3-c 1-8 | 3-d 1-8', '8': '1-e1-1 19,30 | 11-3a 19,34 | 11-3b 16-18,20,33,35-37', '9': '11-3b 19,34'},
    ('Channel', '2Tone ID'): {'': '1-d1 16-25 | 1-d2-2 16-20,29-33 | 1-f1 1-5,10-14 | 1-f2 1-5,10-14 | 7-a 1-67 | 7-b 1-70 | 7-c 1-27 | gap-a 1-10 | gap-b 1-10', '1': '11-6a 1-32 | 11-6b 1-32 | 3-a 1-8 | 3-b 1-8 | 3-e 1-8 | 3-f 1-8 | vfo-a 1-4 | vfo-b 1-4', '16': '11-3a 19,34', '20': '1-e1-1 19,30 | 11-3b 19,34', '23': '1-c2-1 19,30', '3': '1-b1 16-20,29-33 | 1-c1 16-20,29-33 | 1-c2-1 16-18,20,29,31-33 | 1-c2-2 16-20,29-33 | 1-e1-1 16-18,20,29,31-33 | 1-e1-2 16-20,29-33 | 1-e2 16-20,29-33 | 11-3b 16-18,20,33,35-37 | 3-c 1-8 | 3-d 1-8 | 3-g 1-8', '4': '1-a1 16-20,29-33 | 1-a2 16-20,29-33 | 1-a3 16-20,29-33 | 1-b2 16-20,29-33 | 3-h 1-8 | 3-i 1-8 | own-b 1-14', '5': 'own-a 1-14', '6': '11-3a 16-18,20,33,35-37'},
    ('Channel', '5Tone ID'): {'': '1-d1 16-25 | 1-d2-2 16-20,29-33 | 1-f1 1-5,10-14 | 1-f2 1-5,10-14 | 7-a 1-67 | 7-b 1-70 | 7-c 1-27 | gap-a 1-10 | gap-b 1-10', '1': '11-6a 1-32 | 11-6b 1-32 | 3-a 1-8 | 3-b 1-8 | 3-e 1-8 | 3-f 1-8 | vfo-a 2-3 | vfo-b 1-4', '10': '1-a3 16-20,29-33', '18': '11-3a 20,33', '2': 'vfo-a 1,4', '26': '1-e1-1 20,29', '28': '11-3b 20,33', '3': '1-b1 16-20,29-33 | 1-b2 16-20,29-33 | 1-c1 16-20,29-33 | 1-c2-1 16-19,30-33 | 11-3b 16-19,34-37 | 3-g 1-8', '34': '1-c2-1 20,29', '4': '1-a2 16-20,29-33 | 3-h 1-8 | 3-i 1-8', '5': '1-e1-1 16-19,30-33 | 1-e1-2 16-20,29-33 | 3-c 1-8 | 3-d 1-8 | own-b 1-14', '6': '1-a1 16-20,29-33 | 1-c2-2 16-20,29-33 | 1-e2 16-20,29-33 | own-a 1-14', '7': '11-3a 16-19,34-37'},
    ('Channel', 'AES Digital Encryption'): {'23': '3-a 6-7 | 3-b 6,8', '31': '3-a 5,8 | 3-b 5,7', '4': '11-3a 37', '45': '1-c2-1 33', '49': '1-e1-1 33', '7': '11-3b 37', 'Off': '1-a3 33 | 1-b1 33 | 1-b2 33 | 1-c1 33 | 1-c2-2 33 | 1-d2-2 33 | 1-e1-2 33 | 1-e2 33'},
    ('Channel', 'ARC4 Encryption Code'): {'13': 'vfo-b 3', '160': '1-e1-1 32', '2': '11-3a 36 | 11-3b 36', '21': 'vfo-a 3', '80': '1-c2-1 32', 'Off': '1-a3 32 | 1-b2 32 | 1-c1 32 | 1-c2-2 32 | 1-d2-2 32 | 1-e1-2 32 | 1-e2 32'},
    ('Channel', 'Analog APRS PTT Mode'): {'End Of Transmission': 'vfo-a 3 | vfo-b 3', 'Start Of Transmission': 'vfo-a 4 | vfo-b 4'},
    ('Channel', 'Analog APRS Report Freq'): {'3': 'vfo-a 4', '4': 'vfo-b 4', '6': 'vfo-a 3', '7': 'vfo-b 3'},
    ('Channel', 'Band Width'): {'12.5K': '1-a1 16-20,29-33 | 1-a2 16-20,29-33 | 1-a3 16-20,29-33 | 1-b1 16-20,29-33 | 1-b2 16-20,29-33 | 1-c1 16-20,29-33 | 1-c2-1 16-20,29-33 | 1-c2-2 16-20,29-33 | 1-d1 16-25 | 1-d2-2 16-20,29-33 | 1-e1-1 16-20,29-33 | 1-e1-2 16-20,29-33 | 1-e2 16-20,29-33 | 1-f1 1-5,10-14 | 1-f2 1-5,10-14 | 11-3a 16-20,33-37 | 11-3b 16-20,33-37 | 11-6a 1-6,8-10,12-14,16-27,29-32 | 11-6b 1-5,7,9-22,24-28,30-32 | 3-a 1-8 | 3-b 1-8 | 3-e 1-8 | 3-f 1-8 | 3-g 1-8 | 3-h 1-8 | 3-i 1-8 | 7-a 1-67 | 7-b 1-70 | 7-c 1-27 | gap-a 1-10 | gap-b 1-10 | own-a 1-14 | own-b 1-14 | vfo-a 2-3 | vfo-b 2-3', '25K': '11-6a 7,11,15,28 | 11-6b 6,8,23,29 | 3-c 1-8 | 3-d 1-8 | vfo-a 1,4 | vfo-b 1,4'},
    ('Channel', 'Busy Lock/TX Permit'): {'Channel Free': '3-c 6-7 | 3-d 6,8 | vfo-a 4', 'ChannelFree': '3-a 5,8 | 3-b 6,8', 'Different CDT': '3-c 5,8 | 3-d 5,7 | vfo-b 4', 'Different Color Code': '3-a 6-7', 'Same Color Code': '3-b 5,7'},
    ('Channel', 'Color Code'): {'0': '1-a3 19,30 | 1-b2 16,18,31,33 | 1-c2-2 16,18,31,33 | 1-d2-2 16,33 | 1-e2 18,31 | 11-3b 16,37 | 7-a 9,11,21,30-31,46,63 | 7-b 11,16-17,42,47,49,56-57,60 | 7-c 10,26', '1': '1-a2 18,31 | 1-b1 17,32 | 1-d1 18-23 | 1-e1-1 18,31 | 1-e2 17,32 | 11-6a 1-32 | 11-6b 1-32 | 3-c 1-8 | 3-d 1-8 | 3-g 1-8 | 3-h 1-8 | 3-i 1-8 | 7-a 2,35-36 | 7-b 61 | 7-c 6 | gap-a 1 | gap-b 7 | own-a 1-14 | own-b 1-14 | vfo-a 1,4 | vfo-b 1,4', '10': '1-a1 19,30 | 1-a3 20,29 | 1-c1 17,32 | 11-3a 20,33 | 7-a 14,19,23,57 | 7-b 28,39,53,65 | 7-c 8,14,16-17 | gap-a 6', '11': '1-c1 18,31 | 1-d1 17,24 | 1-e2 20,29 | 11-3a 16,37 | 3-e 2,4,6-7 | 3-f 1,4,6,8 | 7-a 16-17,26,32,55 | 7-b 27,38 | gap-a 5,9 | gap-b 3,5', '12': '1-f1 4,11 | 7-a 7,18,25,48,50 | 7-b 23,26,36,54 | 7-c 4,20 | gap-b 6,10 | vfo-b 2-3', '13': '1-b2 17,19,30,32 | 1-c2-1 16,33 | 1-d2-2 17,32 | 1-e2 19,30 | 7-a 22,38,42,56 | 7-b 8,34 | gap-a 3 | gap-b 9', '14': '1-a1 17,32 | 1-a2 16,19,30,33 | 1-c2-1 19,30 | 1-e2 16,33 | 11-3b 18,35 | 3-a 2,4,6-7 | 7-a 40,45,65 | 7-b 1,21,43,67 | 7-c 19', '15': '3-b 1,4,6,8 | 7-a 29,43 | 7-b 15,25 | 7-c 25', '2': '1-a2 17,32 | 1-a3 17,32 | 1-b1 18,31 | 1-c2-2 19-20,29-30 | 1-e1-1 16-17,32-33 | 1-e1-2 17,32 | 1-f2 4,11 | 11-3a 19,34 | 7-a 37,44,54 | 7-b 13,29,31,46,52,59,64 | 7-c 24', '3': '1-b1 19-20,29-30 | 1-c1 16,33 | 1-d1 16,25 | 1-d2-2 18,31 | 1-e1-1 19,30 | 1-e1-2 18,31 | 3-a 1,3,5,8 | 3-b 2-3,5,7 | 7-a 49,59 | 7-b 3,9,12,18,24,33,35,63 | 7-c 12 | gap-a 8', '4': '1-a1 16,18,20,29,31,33 | 1-c1 19-20,29-30 | 1-d2-2 19,30 | 1-f2 3,12 | 11-3b 17,36 | 7-a 4,6,39,66 | 7-b 6-7,51,68 | 7-c 27 | gap-a 2', '5': '1-a3 18,31 | 1-f1 2,5,10,13 | 1-f2 5,10 | 3-e 1,3,5,8 | 3-f 2-3,5,7 | 7-a 1,8,15,28,41,52,62 | 7-b 4,14,32,40,48,55 | 7-c 1,21 | gap-a 4 | gap-b 1-2', '6': '1-a2 20,29 | 1-c2-1 20,29 | 1-f1 1,3,12,14 | 11-3a 17,36 | 11-3b 19,34 | 7-a 3,10,34,60-61,67 | 7-b 5,10,62,70 | 7-c 15', '7': '1-a3 16,33 | 1-c2-1 18,31 | 1-e1-2 19,30 | 7-a 12-13,20,47,58 | 7-b 2,22,30,50,69 | 7-c 13,23 | gap-a 7 | vfo-a 2-3', '8': '1-b2 20,29 | 1-c2-2 17,32 | 1-d2-2 20,29 | 1-e1-1 20,29 | 1-f2 1,14 | 7-a 5,27,33,51 | 7-b 19,44-45,58 | 7-c 2-3,11,22 | gap-a 10 | gap-b 4,8', '9': '1-b1 16,33 | 1-c2-1 17,32 | 1-e1-2 16,20,29,33 | 1-f2 2,13 | 11-3a 18,35 | 11-3b 20,33 | 7-a 24,53,64 | 7-b 20,37,41,66 | 7-c 5,7,9,18'},
    ('Channel', 'DMR MODE'): {'DCDM TS split': '3-b 2-3,5,7 | 7-a 4,7,9,11-12,17-18,21,28,33,35,48,53,57,63,66 | 7-b 1,8,10,14,18-19,21,23,27,31,40,46,49,56,65-66 | 7-c 4,7,10,13', 'DCDM/Double Slot': '3-a 2,4,6-7 | 7-a 2,6,10,13-15,24,31,36,42,45,54,58-59,61,64 | 7-b 4,7,12,16,24,28-30,35,42-43,53,57-58,62,68 | 7-c 3,6,9,16', 'DMO/simplex': '1-a1 16-20,29-33 | 1-a2 16-20,29-33 | 1-a3 16-20,29-33 | 1-b1 16-20,29-33 | 1-b2 16-20,29-33 | 1-c1 16-20,29-33 | 1-c2-1 16-20,29-33 | 1-c2-2 16-20,29-33 | 1-d1 16-25 | 1-d2-2 16-20,29-33 | 1-e1-1 16-20,29-33 | 1-e1-2 16-20,29-33 | 1-e2 16-20,29-33 | 1-f1 1-5,10-14 | 1-f2 1-5,10-14 | 11-3a 16-20,33-37 | 11-3b 16-20,33-37 | 11-6a 1-32 | 11-6b 1-32 | 3-b 1,4,6,8 | 7-a 19,25,27,29-30,32,37-41,43,46-47,51,55,62,65,67 | 7-b 2,5-6,11,15,20,22,32-34,36,38-39,41,45,47-48,54,63-64,69-70 | 7-c 1,8,11,14,17-27 | gap-a 1-10 | gap-b 1-10', 'Repeater': '3-a 1,3,5,8 | 3-c 1-8 | 3-d 1-8 | 3-e 1-8 | 3-f 1-8 | 3-g 1-8 | 3-h 1-8 | 3-i 1-8 | 7-a 1,3,5,8,16,20,22-23,26,34,44,49-50,52,56,60 | 7-b 3,9,13,17,25-26,37,44,50-52,55,59-61,67 | 7-c 2,5,12,15 | own-a 1-14 | own-b 1-14 | vfo-a 1-4 | vfo-b 1-4'},
    ('Channel', 'DTMF ID'): {'': '1-a1 16-20,29-33 | 1-a2 16-20,29-33 | 1-a3 16-20,29-33 | 1-b1 16-20,29-33 | 1-b2 16-20,29-33 | 1-c1 16-20,29-33 | 1-c2-2 16-20,29-33 | 1-d1 16-25 | 1-d2-2 16-20,29-33 | 1-e1-2 16-20,29-33 | 1-e2 16-20,29-33 | 11-3a 16-20,33-37 | 11-3b 16-20,33-37 | 11-6a 1-32 | 11-6b 1-32 | 3-h 1-8 | 7-a 1-67 | 7-b 1-70 | 7-c 1-27 | gap-a 1-10 | gap-b 1-10', '1': '3-a 1-8 | 3-b 1-8 | 3-e 1-8 | 3-f 1-8 | vfo-a 1-4 | vfo-b 2-3', '12': '1-e1-1 18,31 | 1-f1 4,11', '13': '1-f2 4,11', '15': '1-c2-1 18,31', '2': '1-f2 1,3,5,10,12,14', '3': '1-c2-1 16-17,19-20,29-30,32-33 | 1-e1-1 16-17,19-20,29-30,32-33 | 1-f1 1,3,5,10,12,14 | 3-g 1-8 | vfo-b 1,4', '4': '3-c 1-8 | 3-d 1-8 | 3-i 1-8', '5': '1-f1 2,13', '6': '1-f2 2,13 | own-a 1-14', '7': 'own-b 1-14'},
    ('Channel', 'Digital APRS PTT Mode'): {'On': '3-a 5-8 | 3-b 5-8'},
    ('Channel', 'Digital APRS Report Channel'): {'3': '3-a 5,8 | 3-b 5,7', '7': '3-a 6-7 | 3-b 6,8'},
    ('Channel', 'Optional Signal'): {'2Tone': '1-a1 19,30 | 1-a2 19,30 | 1-a3 19,30 | 1-b1 19,30 | 1-b2 19,30 | 1-c1 19,30 | 1-c2-1 19,30 | 1-c2-2 19,30 | 1-d1 19,22 | 1-d2-2 19,30 | 1-e1-1 19,30 | 1-e1-2 19,30 | 1-e2 19,30 | 11-3a 19,34 | 11-3b 19,34 | 11-6a 11,13,24,28 | 11-6b 8,15,23-24 | 3-c 2,4,6-7 | 3-i 2,4,6-7 | own-a 3,12 | own-b 1,14', '5Tone': '1-a1 20,29 | 1-a2 20,29 | 1-a3 20,29 | 1-b1 20,29 | 1-b2 20,29 | 1-c1 20,29 | 1-c2-1 20,29 | 1-c2-2 20,29 | 1-d1 20-21 | 1-d2-2 20,29 | 1-e1-1 20,29 | 1-e1-2 20,29 | 1-e2 20,29 | 11-3a 20,33 | 11-3b 20,33 | 11-6a 4,7,25,27 | 11-6b 17,19,25,28 | 3-c 1,3,5,8 | 3-d 1,4,6,8 | 3-h 1,4,6,8 | own-a 1,14 | own-b 3,12 | vfo-a 1,4', 'DTMF': '1-a1 18,31 | 1-a2 18,31 | 1-a3 18,31 | 1-b1 18,31 | 1-b2 18,31 | 1-c1 18,31 | 1-c2-1 18,31 | 1-c2-2 18,31 | 1-d1 18,23 | 1-d2-2 18,31 | 1-e1-1 18,31 | 1-e1-2 18,31 | 1-e2 18,31 | 1-f1 1-5,10-14 | 1-f2 1-5,10-14 | 11-3a 18,35 | 11-3b 18,35 | 11-6a 8-9,12,31 | 11-6b 6,11,14,29 | 3-d 2-3,5,7 | 3-i 1,3,5,8 | own-a 7-8 | own-b 6,9 | vfo-b 1,4', 'Off': '1-a1 16-17,32-33 | 1-a2 16-17,32-33 | 1-a3 16-17,32-33 | 1-b1 16-17,32-33 | 1-b2 16-17,32-33 | 1-c1 16-17,32-33 | 1-c2-1 16-17,32-33 | 1-c2-2 16-17,32-33 | 1-d1 16-17,24-25 | 1-d2-2 16-17,32-33 | 1-e1-1 16-17,32-33 | 1-e1-2 16-17,32-33 | 1-e2 16-17,32-33 | 11-3a 16-17,36-37 | 11-3b 16-17,36-37 | 11-6a 1-3,5-6,10,14-23,26,29-30,32 | 11-6b 1-5,7,9-10,12-13,16,18,20-22,26-27,30-32 | 3-a 1-8 | 3-b 1-8 | 3-e 1-8 | 3-f 1-8 | 3-g 1-8 | 3-h 2-3,5,7 | 7-a 1-67 | 7-b 1-70 | 7-c 1-27 | gap-a 1-10 | gap-b 1-10 | own-a 2,4-6,9-11,13 | own-b 2,4-5,7-8,10-11,13 | vfo-a 2-3 | vfo-b 2-3'},
    ('Channel', 'R5ToneEot'): {'1': '11-6a 1-32 | 11-6b 1-32 | 3-a 1-8 | 3-b 1-8 | 3-e 1-8 | 3-f 1-8 | vfo-a 1-4 | vfo-b 1-4', '10': '1-a3 16-20,29-33', '18': '11-3a 20,33', '2': '3-c 1-8 | 3-d 1-8', '26': '1-e1-1 20,29', '28': '11-3b 20,33', '3': '1-b1 16-20,29-33 | 1-b2 16-20,29-33 | 1-c1 16-20,29-33 | 1-c2-1 16-19,30-33 | 11-3b 16-19,34-37 | 3-g 1-8', '34': '1-c2-1 20,29', '4': '1-a2 16-20,29-33 | 3-h 1-8 | 3-i 1-8', '5': '1-e1-1 16-19,30-33 | 1-e1-2 16-20,29-33 | own-b 1-14', '6': '1-a1 16-20,29-33 | 1-c2-2 16-20,29-33 | 1-e2 16-20,29-33 | own-a 1-14', '7': '11-3a 16-19,34-37', 'customize': '1-d1 16-25 | 1-d2-2 16-20,29-33 | 1-f1 1-5,10-14 | 1-f2 1-5,10-14 | 7-a 1-67 | 7-b 1-70 | 7-c 1-27 | gap-a 1-10 | gap-b 1-10'},
    ('Channel', 'R5toneBot'): {'1': '11-6a 1-32 | 11-6b 1-32 | 3-a 1-8 | 3-b 1-8 | 3-e 1-8 | 3-f 1-8 | vfo-a 1-4 | vfo-b 1-4', '10': '1-a3 16-20,29-33', '18': '11-3a 20,33', '26': '1-e1-1 20,29', '28': '11-3b 20,33', '3': '1-b1 16-20,29-33 | 1-b2 16-20,29-33 | 1-c1 16-20,29-33 | 1-c2-1 16-19,30-33 | 11-3b 16-19,34-37 | 3-c 1-8 | 3-d 1-8 | 3-g 1-8', '34': '1-c2-1 20,29', '4': '1-a2 16-20,29-33 | 3-h 1-8 | 3-i 1-8', '5': '1-e1-1 16-19,30-33 | 1-e1-2 16-20,29-33 | own-b 1-14', '6': '1-a1 16-20,29-33 | 1-c2-2 16-20,29-33 | 1-e2 16-20,29-33 | own-a 1-14', '7': '11-3a 16-19,34-37', 'customize': '1-d1 16-25 | 1-d2-2 16-20,29-33 | 1-f1 1-5,10-14 | 1-f2 1-5,10-14 | 7-a 1-67 | 7-b 1-70 | 7-c 1-27 | gap-a 1-10 | gap-b 1-10'},
    ('Channel', 'Radio ID'): {'': '1-d1 16-25 | 1-d2-2 16-20,29-33 | 1-f1 1-5,10-14 | 1-f2 1-5,10-14 | 11-6a 1-32 | 11-6b 1-32 | 7-a 1-67 | 7-b 1-70 | 7-c 1-27 | gap-a 1-10 | gap-b 1-10', 'BAVISUIK': '3-b 3,5', 'BOGEZIAK': '1-c2-2 16-20,29-33', 'DIRAGEIP': '3-f 3-6', 'FIGALOEN': '11-3b 16-17,36-37', 'FOLIGAIL': '3-c 3-6', 'GALUTUAJ': '1-c2-1 16-17,32-33', 'GEBEFAUD': 'own-b 1-14', 'GEZALIIN': '3-e 3-6', 'GOSAKUAJ': '1-c2-1 18-20,29-31', 'GUPEPUIJ': '3-a 3,5', 'KOTIGOIK': '3-b 4,6', 'LEREMEIM': '3-d 3-6', 'LUKEFAAF': '1-b1 16-17,32-33', 'MAVAROAH': '1-c1 16-17,32-33', 'MEFIKIEM': '11-3a 18-20,33-35', 'MEMUSOIR': '3-h 4,6', 'MIBEVEIQ': '3-g 3-6', 'MILAFUIS': '3-i 3-6', 'MOVILAAP': '1-e1-1 16-17,32-33', 'NAKIRUAP': '1-e1-1 18-20,29-31', 'NIGONEAF': '1-b1 18-20,29-31', 'NITEBEIR': '3-h 3,5', 'PUPEVAEN': '11-3b 18-20,33-35', 'RADIBEAR': '1-e2 16-20,29-33', 'RAZUPEAG': '1-b2 18-20,29-31', 'RESUBIAD': '1-a3 16-20,29-33', 'RUFUDOUC': 'own-a 1-14', 'RUPETAAH': '1-c1 18-20,29-31', 'SAFOZOAG': '1-b2 16-17,32-33', 'TEFIVOAC': '1-a2 16-20,29-33', 'VAMAZUAB': '1-a1 16-20,29-33', 'ZAVIREAQ': '1-e1-2 16-20,29-33', 'ZODEVOAM': '1-d2-1 16-20,29-33', 'ZUDAPOEM': '11-3a 16-17,36-37', 'ZUPODEIJ': '3-a 4,6'},
    ('Channel', 'Receive Group List'): {'ZANELEEM1': '11-3a 36-37'},
    ('Channel', 'Scan List'): {'PIRULAEM1': '11-3a 35-37', 'ZUPUVEEN1': '11-3b 35-37'},
    ('Channel', 'Squelch Mode'): {'CTC/DCS&Optional Signal': '11-6b 17 | 3-c 1,3,5,8 | vfo-b 1,4', 'CTC/DCS|Optional Signal': '11-6b 8 | 3-c 2,4,6-7 | vfo-a 1,4', 'CTCSS/DCS': '11-6a 9,15,17 | 11-6b 5,10,14,31 | 3-d 2-3,5,7 | 3-e 2,4,6-7', 'Carrier': '1-a1 16-20,29-33 | 1-a2 16-20,29-33 | 1-a3 16-20,29-33 | 1-b1 16-20,29-33 | 1-b2 16-20,29-33 | 1-c1 16-20,29-33 | 1-c2-1 16-20,29-33 | 1-c2-2 16-20,29-33 | 1-d1 16-25 | 1-d2-2 16-20,29-33 | 1-e1-1 16-20,29-33 | 1-e1-2 16-20,29-33 | 1-e2 16-20,29-33 | 1-f1 1-5,10-14 | 1-f2 1-5,10-14 | 11-3a 16-20,33-37 | 11-3b 16-20,33-37 | 11-6a 1-8,10,12-14,16,18-23,25-26,28-32 | 11-6b 1-4,6-7,9,11-13,15-16,18-23,25-27,30,32 | 3-a 1-8 | 3-b 1-8 | 3-e 1,3,5,8 | 3-f 1-8 | 3-g 1-8 | 3-h 1-8 | 3-i 1-8 | 7-a 1-67 | 7-b 1-70 | 7-c 1-27 | gap-a 1-10 | gap-b 1-10 | own-a 1-14 | own-b 1-14 | vfo-a 2-3 | vfo-b 2-3', 'Optional Signal': '11-6a 11,24,27 | 11-6b 24,28-29 | 3-d 1,4,6,8'},
    ('Channel', 'TX Interrupt'): {'Off': '3-a 5-8 | 3-b 6,8'},
    ('Channel', 'Talk Around(Simplex)'): {'not ticked': '1-a1 16-20,29-33 | 1-a2 16-20,29-33 | 1-a3 16-20,29-33 | 1-b1 16-20,29-33 | 1-b2 16-20,29-33 | 1-c1 16-20,29-33 | 1-c2-1 16-20,29-33 | 1-c2-2 16-20,29-33 | 1-d1 16-25 | 1-d2-2 16-20,29-33 | 1-e1-1 16-20,29-33 | 1-e1-2 16-20,29-33 | 1-e2 16-20,29-33 | 1-f1 1-5,10-14 | 1-f2 1-5,10-14 | 11-3a 16-20,33-37 | 11-3b 16-20,33-37 | 11-6a 1-32 | 11-6b 1-32 | 3-b 1-2,4,6-8 | 3-c 1-8 | 3-d 1-8 | 3-e 1-8 | 3-f 1-8 | 3-g 1-8 | 3-h 1-8 | 3-i 1-8 | 7-a 1-2,4,6-9,11-16,18,20-21,24,27-32,34-35,37-47,49-52,54-55,58-59,62-64,66-67 | 7-b 1-3,5,7-9,12-16,18-19,22-29,31-33,35-48,50-55,57-58,61,63,66-69 | 7-c 1-4,6-10,12,14,17-21,23-25 | gap-a 1-10 | gap-b 1-10 | own-a 1-14 | own-b 1-14 | vfo-a 1-4 | vfo-b 1-4', 'ticked': '3-a 1-8 | 3-b 3,5 | 7-a 3,5,10,17,19,22-23,25-26,33,36,48,53,56-57,60-61,65 | 7-b 4,6,10-11,17,20-21,30,34,49,56,59-60,62,64-65,70 | 7-c 5,11,13,15-16,22,26-27'},
    ('Contact/Talk Groups', 'Call Alert'): {'None': '8-a 2,4,6-8,10-11,15,18-21,23-25 | 8-b 41,43-47,49,51-52,54-55,57,60-62 | 8-c 1-7', 'Online Alert': '8-a 1,5,9,13-14,16-17,22,26 | 8-b 38-39,42,48,50,53,56,58,63', 'Ring': '8-a 3,12,27 | 8-b 37,40,59'},
    ('Contact/Talk Groups', 'TG/DMR ID'): {'10300333': '8-a 4', '10412625': '8-c 4', '10844852': '8-b 50', '11045760': '8-b 41', '11334119': '8-b 42', '12076353': '8-b 53', '12406281': '8-c 6', '12909535': '8-a 22', '13025032': '8-b 40', '13377583': '8-c 3', '13400115': '8-a 12', '13520502': '8-b 54', '14092424': '8-c 2', '14192962': '8-b 55', '14318796': '8-b 39', '14658104': '8-a 7', '14773691': '8-b 51', '15108551': '8-a 6', '15595509': '8-a 3', '15668263': '8-b 45', '16777215': '8-a 2,5,8,10,14-16,23-24 | 8-b 46-48,56-58,60-62 | 8-c 5', '2417716': '8-a 26', '2637400': '8-a 17', '2651528': '8-a 20', '3189860': '8-a 19', '3715638': '8-b 52', '3780509': '8-a 1', '3985402': '8-b 43', '4775143': '8-a 9', '5109685': '8-a 11', '5360956': '8-b 63', '5763773': '8-a 18', '6307544': '8-a 13', '6676424': '8-b 44', '6821982': '8-a 27', '7036193': '8-a 25', '7087519': '8-b 49', '7184713': '8-a 21', '7199045': '8-b 37', '7909831': '8-b 38', '8941669': '8-c 1', '9439116': '8-c 7', '9660180': '8-b 59'},
    ('DTMF Setting', 'M10'): {'': '1-f2 8'},
    ('DTMF Setting', 'M15'): {'': '1-f1 8'},
    ('DTMF Setting', 'M16'): {'': '1-f2 8'},
    ('DTMF Setting', 'M2'): {'': '1-f1 8'},
    ('DTMF Setting', 'M3'): {'': '1-f2 8'},
    ('DTMF Setting', 'M6'): {'933B13': '1-f2 8'},
    ('DTMF Setting', 'M9'): {'': '1-f1 8'},
    ('Digital Contact List 1', 'Call Alert'): {'None': '8-a 28-31,35-36,38-41,44,46-47,50-53,55,57-59,61-63 | 8-b 1-5,7-9,12-15,17,19-20,24-30,33,35 | 8-c 8-14 | 9-a 1-3,5-11 | 9-b 1-3,5-11 | 9-c 1-11 | 9-d 1-11', 'Online Alert': '8-a 32-33,37,42-43,45,48-49,54 | 8-b 6,10-11,16,22-23,32,34,36', 'Ring': '8-a 34,56,60 | 8-b 18,21,31'},
    ('Digital Contact List 1', 'Call Type'): {'All Call': '8-a 29,33,35,37,40-41,44,49-50,52-53,57 | 8-b 6,8,13-14,19,22,27-28,30,33,35-36 | 9-a 1-3 | 9-b 1-3 | 9-c 1-4 | 9-d 1-4', 'Group Call': '8-a 30-32,36,39,45-48,55,59,61 | 8-b 1-2,4-5,7,9,15-17,20,23,34 | 8-c 8-14', 'Private Call': '8-a 28,34,38,42-43,51,54,56,58,60,62-63 | 8-b 3,10-12,18,21,24-26,29,31-32 | 9-a 5-11 | 9-b 5-11 | 9-c 5-11 | 9-d 5-11'},
    ('Digital Contact List 1', 'TG/DMR ID'): {'10092311': '9-b 7', '10103369': '8-a 32', '10233677': '8-b 2', '10255009': '8-a 48', '10497078': '8-c 11', '10563682': '8-b 7', '10688234': '8-c 9', '10746144': '8-b 5', '10929686': '9-c 6', '10974373': '8-c 14', '11006008': '8-a 63', '11049791': '9-c 9', '11107884': '8-b 15', '11361495': '8-a 43', '11483758': '9-b 8', '11636313': '8-b 26', '11743312': '8-a 36', '1191946': '9-b 6', '12199302': '9-b 10', '12201089': '8-b 3', '12205528': '9-a 10', '12242294': '8-b 20', '12644754': '8-b 18', '12647134': '9-a 5', '12740556': '9-d 9', '12905564': '8-a 31', '13080828': '8-c 8', '1342881': '8-b 11', '13571458': '9-d 11', '13592401': '8-a 46', '14257755': '8-b 9', '14284828': '8-a 38', '14345738': '9-a 7', '14373807': '8-b 23', '14550020': '8-a 55', '14672079': '8-b 24', '14769756': '8-b 4', '14917824': '9-a 8', '1505368': '8-b 10', '15198020': '8-a 28', '1567982': '9-b 11', '15772187': '9-a 6', '15806065': '8-a 54', '16777215': '8-a 29,33,35,37,40-41,44,49-50,52-53,57 | 8-b 6,8,13-14,19,22,27-28,30,33,35-36 | 9-a 1-3 | 9-b 1-3 | 9-c 1-4 | 9-d 1-4', '1790340': '8-b 32', '2251264': '8-b 12', '2359522': '8-c 10', '2413581': '8-a 56', '2481121': '9-c 11', '2514107': '8-a 62', '2756997': '9-d 8', '2786312': '9-c 7', '3426069': '8-b 31', '3806288': '9-b 9', '3822866': '9-a 11', '3963522': '8-a 59', '4114306': '8-b 34', '4347936': '8-a 45', '4435749': '8-b 17', '4574894': '9-d 10', '4767154': '9-d 6', '5021693': '9-b 5', '5107549': '8-b 16', '5581394': '8-a 51', '5889965': '8-a 61', '6170576': '8-a 30', '6295003': '9-c 10', '6619030': '9-d 7', '7071017': '9-d 5', '7075500': '8-b 29', '7439738': '8-a 47', '7530613': '8-b 1', '7569828': '8-a 60', '7724939': '8-b 21', '8132050': '8-a 42', '8322410': '8-a 39', '8892598': '8-a 58', '8926518': '8-b 25', '8942918': '8-c 13', '9437010': '9-c 5', '9745296': '9-a 9', '9796179': '8-c 12', '9796472': '9-c 8', '9897465': '8-a 34'},
    ('GPS Roaming', 'Zone'): {'': '1-a1 13-15,34-36 | 1-a2 13-15,34-36 | 1-a3 13-15,34-36 | 1-b1 13-15,34-36 | 1-b2 13-15,34-36 | 1-c1 13-15,34-36 | 1-c2-1 14,35 | 1-c2-2 13-15,34-36 | 1-d1 13-15,26-28 | 1-d2-1 13-15,34-36 | 1-d2-2 13-15,34-36 | 1-e1-1 14,35 | 1-e1-2 13-15,34-36 | 1-e2 13-15,34-36 | 10-4a 1-32 | 10-4b 1-32 | 11-3b 14,39 | 11-4a 9,12 | 11-4b 9-12 | unit-a 1-6,9-14,17-22 | unit-b 1-6,9-14,17-22,25-30', 'FEFESUEP': '11-4a 10-11', 'GEVEZAEN1': '11-3b 13,15,38,40', 'KAMIDUEM': '11-3a 14,39', 'KENOMOAJ': '1-c2-1 13,15,34,36', 'MEDOKEEM1': '11-3a 13,15,38,40', 'NETIROAP': '1-e1-1 13,15,34,36'},
    ('Hot Key', 'Content'): {'MESSAGE BADETUAZ': '4-f 1:20,2:20,3:20,5:20,7:20,8:20', 'MESSAGE KEGUFEAS': '4-a 1:20,2:20,3:20,5:20,7:20,8:20', 'MESSAGE KOPOKIEM': '11-3a 25:8,26:8,27:8,28:8', 'MESSAGE NIVODOAV': '4-c 1:20,2:20,3:20,5:20,7:20,8:20', 'MESSAGE NUZOKOAX': '4-e 1:20,2:20,3:20,5:20,7:20,8:20', 'MESSAGE SUTABIAT': '4-b 1:20,2:20,3:20,5:20,7:20,8:20', 'MESSAGE TUPINUEN': '11-3b 25:8,26:8,27:8,28:8', 'MESSAGE ZARUSUAW': '4-d 1:20,2:20,3:20,5:20,7:20,8:20', 'Off': '10-3a 1:1-24,2:1-24 | 10-3b 1:1-2,1:4-24,2:1-2,2:4-24 | 11-1a 1:1-24,2:1-24 | 11-1b 1:1-24,2:1-24 | 11-2a 1:1-24,2:1-24 | 11-2b 1:1-24,2:1-24 | 11-2d 1:1-24,2:1-24 | 11-3a 25:1-7,25:9-13,25:15-24,26:1-7,26:9-13,26:15-24,27:1-7,27:9-13,27:15-24,28:1-7,28:9-13,28:15-24 | 11-3b 25:1-7,25:9-13,25:15-24,26:1-7,26:9-13,26:15-24,27:1-7,27:9-13,27:15-24,28:1-7,28:9-13,28:15-24 | 4-a 1:1-19,1:21,1:23-24,2:1-19,2:21,2:23-24,3:1-19,3:21,3:23-24,5:1-19,5:21,5:23-24,7:1-19,7:21,7:23-24,8:1-19,8:21,8:23-24 | 4-b 1:1-19,1:21,1:23-24,2:1-19,2:21,2:23-24,3:1-19,3:21,3:23-24,5:1-19,5:21,5:23-24,7:1-19,7:21,7:23-24,8:1-19,8:21,8:23-24 | 4-c 1:1-19,1:21,1:23-24,2:1-19,2:21,2:23-24,3:1-19,3:21,3:23-24,5:1-19,5:21,5:23-24,7:1-19,7:21,7:23-24,8:1-19,8:21,8:23-24 | 4-d 1:1-19,1:21,1:23-24,2:1-19,2:21,2:23-24,3:1-19,3:21,3:23-24,5:1-19,5:21,5:23-24,7:1-19,7:21,7:23-24,8:1-19,8:21,8:23-24 | 4-e 1:1-19,1:21,1:23-24,2:1-19,2:21,2:23-24,3:1-19,3:21,3:23-24,5:1-19,5:21,5:23-24,7:1-19,7:21,7:23-24,8:1-19,8:21,8:23-24 | 4-f 1:1-19,1:21,1:23-24,2:1-19,2:21,2:23-24,3:1-19,3:21,3:23-24,5:1-19,5:21,5:23-24,7:1-19,7:21,7:23-24,8:1-19,8:21,8:23-24', 'STATE DANEBOAV': '4-c 1:22,2:22,3:22,5:22,7:22,8:22', 'STATE DELIFEAZ': '4-f 1:22,2:22,3:22,5:22,7:22,8:22', 'STATE DEPUKIAW': '4-d 1:22,2:22,3:22,5:22,7:22,8:22', 'STATE FETOTOAS': '4-a 1:22,2:22,3:22,5:22,7:22,8:22', 'STATE GIDOFAAX': '4-e 1:22,2:22,3:22,5:22,7:22,8:22', 'STATE LUBUVIEM': '11-3a 25:14,26:14,27:14,28:14', 'STATE PUNAFOON': '10-3b 1:3,2:3', 'STATE TOLETIAT': '4-b 1:22,2:22,3:22,5:22,7:22,8:22', 'STATE TUMIFIEN': '11-3b 25:14,26:14,27:14,28:14'},
    ('Hot Key', 'Digi Call Type'): {'All Call': '4-a 1:15,1:18,2:15,2:18,3:15,3:18,5:15,5:18,7:15,7:18,8:15,8:18 | 4-b 1:15,1:18,2:15,2:18,3:15,3:18,5:15,5:18,7:15,7:18,8:15,8:18 | 4-c 1:15,1:18,2:15,2:18,3:15,3:18,5:15,5:18,7:15,7:18,8:15,8:18 | 4-d 1:15,1:18,2:15,2:18,3:15,3:18,5:15,5:18,7:15,7:18,8:15,8:18 | 4-e 1:15,1:18,2:15,2:18,3:15,3:18,5:15,5:18,7:15,7:18,8:15,8:18 | 4-f 1:15,1:18,2:15,2:18,3:15,3:18,5:15,5:18,7:15,7:18,8:15,8:18', 'Call Tip': '10-3a 1:5,1:24,2:5,2:24 | 10-3b 1:22,2:22 | 11-3a 25:20,26:20,27:20,28:20 | 11-3b 25:20,26:20,27:20,28:20 | 4-a 1:21,2:21,3:21,5:21,7:21,8:21 | 4-b 1:21,2:21,3:21,5:21,7:21,8:21 | 4-c 1:21,2:21,3:21,5:21,7:21,8:21 | 4-d 1:21,2:21,3:21,5:21,7:21,8:21 | 4-e 1:21,2:21,3:21,5:21,7:21,8:21 | 4-f 1:21,2:21,3:21,5:21,7:21,8:21', 'Group Call': '10-3a 1:2,2:2 | 11-1b 1:12,2:12 | 11-2a 1:2,1:6,1:15,1:19,2:2,2:6,2:15,2:19 | 11-2d 1:24,2:24 | 11-3a 25:3,26:3,27:3,28:3 | 11-3b 25:3,26:3,27:3,28:3 | 4-a 1:13,1:16,2:13,2:16,3:13,3:16,5:13,5:16,7:13,7:16,8:13,8:16 | 4-b 1:13,1:16,2:13,2:16,3:13,3:16,5:13,5:16,7:13,7:16,8:13,8:16 | 4-c 1:13,1:16,2:13,2:16,3:13,3:16,5:13,5:16,7:13,7:16,8:13,8:16 | 4-d 1:13,1:16,2:13,2:16,3:13,3:16,5:13,5:16,7:13,7:16,8:13,8:16 | 4-e 1:1,1:13,1:16,2:1,2:13,2:16,3:1,3:13,3:16,5:1,5:13,5:16,7:1,7:13,7:16,8:1,8:13,8:16 | 4-f 1:13,1:16,2:13,2:16,3:13,3:16,5:13,5:16,7:13,7:16,8:13,8:16', 'Hot Text': '10-3b 1:8,2:8 | 11-3a 25:8,26:8,27:8,28:8 | 11-3b 25:8,26:8,27:8,28:8 | 4-a 1:20,1:23,2:20,2:23,3:20,3:23,5:20,5:23,7:20,7:23,8:20,8:23 | 4-b 1:20,1:23,2:20,2:23,3:20,3:23,5:20,5:23,7:20,7:23,8:20,8:23 | 4-c 1:20,1:23,2:20,2:23,3:20,3:23,5:20,5:23,7:20,7:23,8:20,8:23 | 4-d 1:20,1:23,2:20,2:23,3:20,3:23,5:20,5:23,7:20,7:23,8:20,8:23 | 4-e 1:20,1:23,2:20,2:23,3:20,3:23,5:20,5:23,7:20,7:23,8:20,8:23 | 4-f 1:20,1:23,2:20,2:23,3:20,3:23,5:20,5:23,7:20,7:23,8:20,8:23', 'Off': '10-3a 1:1,1:3-4,1:6-13,1:15-23,2:1,2:3-4,2:6-13,2:15-23 | 10-3b 1:1-2,1:4-7,1:10-13,1:15-21,1:23-24,2:1-2,2:4-7,2:10-13,2:15-21,2:23-24 | 11-1a 1:1-24,2:1-24 | 11-1b 1:1-6,1:8-11,1:13-24,2:1-6,2:8-11,2:13-24 | 11-2a 1:1,1:3-5,1:7-8,1:10-14,1:16-18,1:20-23,2:1,2:3-5,2:7-8,2:10-14,2:16-18,2:20-23 | 11-2b 1:2-24,2:2-24 | 11-2d 1:1-14,1:16-19,1:21-23,2:1-14,2:16-19,2:21-23 | 11-3a 25:1-2,25:4-7,25:9-13,25:15-19,25:21-24,26:1-2,26:4-7,26:9-13,26:15-19,26:21-24,27:1-2,27:4-7,27:9-13,27:15-19,27:21-24,28:1-2,28:4-7,28:9-13,28:15-19,28:21-24 | 11-3b 25:1-2,25:4-7,25:9-13,25:15-19,25:21-24,26:1-2,26:4-7,26:9-13,26:15-19,26:21-24,27:1-2,27:4-7,27:9-13,27:15-19,27:21-24,28:1-2,28:4-7,28:9-13,28:15-19,28:21-24 | 4-a 1:1-12,1:19,2:1-12,2:19,3:1-12,3:19,5:1-12,5:19,7:1-12,7:19,8:1-12,8:19 | 4-b 1:1-12,1:19,2:1-12,2:19,3:1-12,3:19,5:1-12,5:19,7:1-12,7:19,8:1-12,8:19 | 4-c 1:1-12,1:19,2:1-12,2:19,3:1-12,3:19,5:1-12,5:19,7:1-12,7:19,8:1-12,8:19 | 4-d 1:1-12,1:19,2:1-12,2:19,3:1-12,3:19,5:1-12,5:19,7:1-12,7:19,8:1-12,8:19 | 4-e 1:2-12,1:19,2:2-12,2:19,3:2-12,3:19,5:2-12,5:19,7:2-12,7:19,8:2-12,8:19 | 4-f 1:2-3,1:5-6,1:8-12,1:19,2:2-3,2:5-6,2:8-12,2:19,3:2-3,3:5-6,3:8-12,3:19,5:2-3,5:5-6,5:8-12,5:19,7:2-3,7:5-6,7:8-12,7:19,8:2-3,8:5-6,8:8-12,8:19', 'Person Call': '10-3a 1:14,2:14 | 10-3b 1:9,1:14,2:9,2:14 | 11-1b 1:7,2:7 | 11-2a 1:9,1:24,2:9,2:24 | 11-2b 1:1,2:1 | 11-2d 1:15,1:20,2:15,2:20 | 4-a 1:14,1:17,2:14,2:17,3:14,3:17,5:14,5:17,7:14,7:17,8:14,8:17 | 4-b 1:14,1:17,2:14,2:17,3:14,3:17,5:14,5:17,7:14,7:17,8:14,8:17 | 4-c 1:14,1:17,2:14,2:17,3:14,3:17,5:14,5:17,7:14,7:17,8:14,8:17 | 4-d 1:14,1:17,2:14,2:17,3:14,3:17,5:14,5:17,7:14,7:17,8:14,8:17 | 4-e 1:14,1:17,2:14,2:17,3:14,3:17,5:14,5:17,7:14,7:17,8:14,8:17 | 4-f 1:1,1:4,1:7,1:14,1:17,2:1,2:4,2:7,2:14,2:17,3:1,3:4,3:7,3:14,3:17,5:1,5:4,5:7,5:14,5:17,7:1,7:4,7:7,7:14,7:17,8:1,8:4,8:7,8:14,8:17', 'State Information': '10-3b 1:3,2:3 | 11-3a 25:14,26:14,27:14,28:14 | 11-3b 25:14,26:14,27:14,28:14 | 4-a 1:22,1:24,2:22,2:24,3:22,3:24,5:22,5:24,7:22,7:24,8:22,8:24 | 4-b 1:22,1:24,2:22,2:24,3:22,3:24,5:22,5:24,7:22,7:24,8:22,8:24 | 4-c 1:22,1:24,2:22,2:24,3:22,3:24,5:22,5:24,7:22,7:24,8:22,8:24 | 4-d 1:22,1:24,2:22,2:24,3:22,3:24,5:22,5:24,7:22,7:24,8:22,8:24 | 4-e 1:22,1:24,2:22,2:24,3:22,3:24,5:22,5:24,7:22,7:24,8:22,8:24 | 4-f 1:22,1:24,2:22,2:24,3:22,3:24,5:22,5:24,7:22,7:24,8:22,8:24'},
    ('Other', 'Priority Zone A'): {'GEVEZAEN1': '11-3b 48'},
    ('Other', 'Priority Zone B'): {'GEVEZAEN1': '11-3b 48'},
    ('Power-on', 'Startup Zone A'): {'GEVEZAEN1': '11-3b 46', 'MEDOKEEM1': '11-3a 46'},
    ('Power-on', 'Startup Zone B'): {'GEVEZAEN1': '11-3b 46', 'MEDOKEEM1': '11-3a 46'},
    ('Scan List', 'Priority Channel 1'): {'KULOPIEW': 'gap-c 4,9', 'MULUFOEW': 'gap-c 3,10', 'NOGIDIEW': 'gap-c 5,8', 'Off': '1-a1 22,27 | 1-a2 22,27 | 1-a3 22,27 | 1-b1 22,27 | 1-b2 22,27 | 1-c1 22,27 | 1-c2-1 22,27 | 1-c2-2 22,27 | 1-d2-1 27 | 1-d2-2 27 | 1-e1-1 22,27 | 1-e1-2 22,27 | 1-e2 22,27 | 5-a 7-18 | 5-b 7-18 | 5-c 7-18 | 5-d 7-18', 'ROMUPUEM2': '11-3a 22,31', 'TENEVAEN': '11-3b 22,31', 'TEPIZIEW': 'gap-c 2,11'},
    ('Scan List', 'Priority Channel 2'): {'BOZUKUEW': 'gap-c 2,11', 'Off': '1-a1 22,27 | 1-a2 22,27 | 1-a3 22,27 | 1-b1 22,27 | 1-b2 22,27 | 1-c1 22,27 | 1-c2-1 22,27 | 1-c2-2 22,27 | 1-d2-1 27 | 1-d2-2 27 | 1-e1-1 22,27 | 1-e1-2 22,27 | 1-e2 22,27 | 5-a 7-18 | 5-b 7-18 | 5-c 7-18 | 5-d 7-18', 'ROMUPUEM2': '11-3a 22,31', 'TALETUEW': 'gap-c 3-4,9-10', 'TENEVAEN': '11-3b 22,31', 'VEGASUEW': 'gap-c 5,8'},
    ('Work Mode', 'MEM Zone(A)'): {'GEVEZAEN1': '11-3b 52', 'MEDOKEEM1': '11-3a 50'},
    ('Work Mode', 'MEM Zone(B)'): {'GEVEZAEN1': '11-3b 52', 'MEDOKEEM1': '11-3a 50'},
    ('Zone', 'A Channel'): {'': '1-d2-1 28 | 1-d2-2 28 | 5-b 1,19', 'BATOVIED': '5-c 5,23', 'BIBOFAED': '5-c 1,4,19,22', 'BUZEPEAJ': '1-c2-1 21,28', 'DEVESIEC': '5-b 3,21', 'DIBUFIAK': '1-c2-2 21,28', 'DIMIGIEF': '5-d 1-2,19-20', 'FATURIAD': '1-a3 21,28', 'FEKURAAG': '1-b2 21,28', 'FIBATOEN': '11-3b 21,32', 'FIKOMOAH': '1-c1 21,28', 'FOMASUAQ': '1-e1-2 21,28', 'KIKINUEB': '5-a 5-6,23-24', 'KURODOAR': '1-e2 21,28', 'LESINAEF': '5-d 3-4,6,21-22,24', 'MANUVOEB': '5-a 1,19', 'MEZUNUEB': '5-a 3,21', 'MIGEPEED': '5-c 2,20', 'MILIMUEC': '5-b 2,20', 'MINIGOEB': '5-a 4,22', 'NENEREEC': '5-b 4-5,22-23', 'ROMUPUEM1': '11-3a 21,32', 'TAFEVIAB': '1-a1 21,28', 'TIVEFEED': '5-c 6,24', 'VIVIDUAF': '1-b1 21,28', 'ZABIREAP': '1-e1-1 21,28', 'ZADIFOEC': '5-b 6,24', 'ZEPEBUAC': '1-a2 21,28', 'ZISEDAEB': '5-a 2,20', 'ZUDALEEF': '5-d 5,23', 'ZUPEMUED': '5-c 3,21'},
    ('Zone', 'B Channel'): {'': '1-d2-1 28 | 1-d2-2 28 | 5-b 1,19', 'BATOVIED': '5-c 5,23', 'BIBOFAED': '5-c 1,4,19,22', 'BUZEPEAJ': '1-c2-1 21,28', 'DEVESIEC': '5-b 3,21', 'DIBUFIAK': '1-c2-2 21,28', 'DIMIGIEF': '5-d 1-2,19-20', 'FATURIAD': '1-a3 21,28', 'FEKURAAG': '1-b2 21,28', 'FIBATOEN': '11-3b 21,32', 'FIKOMOAH': '1-c1 21,28', 'FOMASUAQ': '1-e1-2 21,28', 'KIKINUEB': '5-a 5-6,23-24', 'KURODOAR': '1-e2 21,28', 'LESINAEF': '5-d 3-4,6,21-22,24', 'MANUVOEB': '5-a 1,19', 'MEZUNUEB': '5-a 3,21', 'MIGEPEED': '5-c 2,20', 'MILIMUEC': '5-b 2,20', 'MINIGOEB': '5-a 4,22', 'NENEREEC': '5-b 4-5,22-23', 'ROMUPUEM1': '11-3a 21,32', 'TAFEVIAB': '1-a1 21,28', 'TIVEFEED': '5-c 6,24', 'VIVIDUAF': '1-b1 21,28', 'ZABIREAP': '1-e1-1 21,28', 'ZADIFOEC': '5-b 6,24', 'ZEPEBUAC': '1-a2 21,28', 'ZISEDAEB': '5-a 2,20', 'ZUDALEEF': '5-d 5,23', 'ZUPEMUED': '5-c 3,21'},
}


# source: the same of the samples allcall-*, without "allcall-" and "-first-": all All Calls. Where the whole drawing of a box is the same, one of them was looked at
ALLCALL = {
    ('Contact/Talk Groups', 'Call Alert'): {'None': 'b 4,7 | e 4,7 | g 3,6 | h 3-6 | i 4,7 | j 7-8,11-12'},
    ('Contact/Talk Groups', 'Call Type'): {'All Call': 'b 4,7 | e 4,7 | g 3,6 | h 3-6 | i 4,7 | j 7,12', 'Group Call': 'j 8,11'},
    ('Contact/Talk Groups', 'TG/DMR ID'): {'12286396': 'j 8,11', '16777215': 'b 4,7 | e 4,7 | g 3,6 | h 3-6 | i 4,7 | j 7,12'},
    ('Digital Contact List 1', 'Call Alert'): {'None': 'a 1,6 | b 1,10 | c 1,6 | d 1,6 | f 1,4 | g 1,8 | h 1,8 | i 1-3,8-10 | j 2-5,14-17', 'Online Alert': 'e 1,10 | j 1,6,13,18'},
    ('Digital Contact List 1', 'Call Type'): {'All Call': 'a 1,6 | b 1,10 | c 1,6 | d 1,6 | e 1,10 | f 1,4 | h 1,8 | i 2,9 | j 3,16', 'Group Call': 'g 1,8 | i 1,3,8,10 | j 1-2,4-6,13-15,17-18'},
    ('Digital Contact List 1', 'TG/DMR ID'): {'': 'g 1,8 | i 3,8 | j 6,13', '10713283': 'j 1,18', '15312347': 'j 4,15', '16777215': 'a 1,6 | b 1,10 | c 1,6 | d 1,6 | e 1,10 | f 1,4 | h 1,8 | i 2,9 | j 3,16', '3380406': 'i 1,10', '6036053': 'j 5,14', '6619323': 'j 2,17'},
}


def spelled_out(t, samples='asked4-'):
    """'a1-a 1-2,5:3-4 | a1-b 1' -> names of pictures, with the line of a table; samples: with what the names begin"""
    out = []
    for part in t.split(' | '):
        name, numbers = part.split(' ')
        for x in numbers.split(','):
            x, _, lines = x.partition(':')
            span = lambda y: range(int(y.split('-')[0]), int(y.split('-')[-1]) + 1)
            out += ['%s%s-first-%03d%s' % (samples, name, k, n) for k in span(x) for n in ([':%d' % j for j in span(lines)] if lines else [''])]
    return out


# source: the pictures named, looked at for the samples asked4-a11-*: the same ones as of the box Call Alert, without the three in which the cursor stands in this box
SHOWN['Contact/Talk Groups', 'TG/DMR ID'] = {
    '1': 'number-contact-TG_DMR_ID-low-0 single-contact-Call_Type-a-0 sweep-windows-006-9 sweep-windows-003-9 sweep-windows-009-9 sweep-windows-015-9', '4660': 'edit-contact-rename-2-0', '1234501': 'sweep-contact-private-alert-1-0 sweep-contact-private-alert-3-0',
    '2463461': 'wanted-08-alias-67', '14133842': 'rehearsal3-random-01-first-084', '16760852': 'wanted-08-commercial-8-68', '16776415': 'number-contact-TG_DMR_ID-high-0',
    '16777215': 'wanted-08-a-66 wanted-08-alias-66 wanted-08-amateur-66 third-random-22-first-082 third-random-24-first-082 fresh-random-03-64'}
SHOWN.update({k: {} for k in (('Zone', 'A Channel'), ('Scan List', 'Priority Channel 1'), ('Scan List', 'Priority Channel 2'), ('Channel', 'Radio ID'))})   # boxes that only asked4-* and asked5-* show otherwise than the export
# source: the pictures named, looked at
SHOWN['Contact/Talk Groups', 'Call Type'] = {
    'Private Call': 'asked5-8-a-first-003 asked5-8-b-first-040 sweep-contact-private-alert-1-0', 'Group Call': 'asked5-8-c-first-003 asked5-8-c-first-004 asked4-a15-a-first-014 number-contact-TG_DMR_ID-high-0',
    'All Call': 'wanted-08-a-66 wanted-08-alias-66 wanted-08-amateur-66 third-random-22-first-082 third-random-24-first-082 fresh-random-03-64 late-edited-02-first-005'}
SHOWN['Contact/Talk Groups', 'TG/DMR ID']['16777215'] += ' late-edited-02-first-005'
WITH_TABLE = {'asked4-': ASKED4, 'asked5-': ASKED5, 'allcall-': ALLCALL}   # what the names of these samples begin with -> what their pictures show
for samples_, table_ in WITH_TABLE.items():
    for key_, texts_ in table_.items():
        for text_, names_ in texts_.items():
            if key_ in SHOWN:
                SHOWN[key_][text_] = ' '.join([*SHOWN[key_].get(text_, '').split(), *spelled_out(names_, samples_)])
# source: the pictures named, looked at: the window of line 1 of AM Air while the file has no record of this line
WITHOUT_LINE = {('AM Air', 'Frequency[MHz]'): {'108.00000': 'asked4-a7-f-first-001 asked4-a7-g-first-001 asked5-10-1a-first-001 asked5-10-1b-first-001'}, ('AM Air', 'Scan'): {'Add': 'asked4-a7-f-first-001 asked4-a7-g-first-001 asked5-10-1a-first-001 asked5-10-1b-first-001'}, ('AM Air', 'Name'): {'': 'asked5-10-1a-first-001', 'KALITIOJ': 'asked5-10-1b-first-001', 'RIKENOQI': 'asked4-a7-f-first-001', 'VENEVIRI': 'asked4-a7-g-first-001'}}
# source: the pictures named, looked at: the blue ground is still in the box in which the window opens (Channel Name, or Name), so no Tab was pressed before them. Other pictures of windows that were opened again may have been taken after one or two Tabs (deviations, section 21)
NOT_MOVED = set('single-channel-Channel_Type-a-0 needed-channel-08-0 needed-channel-13-0 number-channel-Correct_Frequency_Hz-high-0 number-channel-Correct_Frequency_Hz-low-0 random-20-30 long-065003-after-line-65003 long-066007-after-line-1 long-070013-edited-after-line-2 long-070013-edited-after-line-70014 long-100000-after-line-100000 long-200000-after-line-1'.split())
# source: the pictures <sample>-first-002 ... -041 of the samples wanted3-02-* (`first_pictures` of their records): the window of each of the channels 1 to 40 as it stood when it had just been opened. For each sample what the boxes Band Width, Optional Signal, Squelch Mode, Color Code (in hexadecimal) and Talk Around(Simplex) show, one sign for each channel
FIRST_BOXES = (('Band Width', {'1': '12.5K', '2': '25K'}), ('Optional Signal', {'0': 'Off', '1': 'DTMF', '2': '2Tone', '3': '5Tone'}), ('Squelch Mode', {'0': 'Carrier', '1': 'CTCSS/DCS', '2': 'Optional Signal', '3': 'CTC/DCS&Optional Signal', '4': 'CTC/DCS|Optional Signal'}),
               ('Color Code', {'%x' % k: str(k) for k in range(16)}), ('Talk Around(Simplex)', {'v': 'ticked', '-': 'not ticked'}))
FIRST_SHOWN = {
    'ad12-both': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0011000000001100000000110000000011000000 1111111111111111111111111111111111111111 ----------------------------------------',
    'ad12-encode': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0001000000000100000000010000000001000000 1111111111111111111111111111111111111111 ----------------------------------------',
    'ad12-plain': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0001000000000100000000010000000001000000 1111111111111111111111111111111111111111 ----------------------------------------',
    'ad12-random': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0011000000001100000000110000000011000000 e369400d1e01e1e2b17accc5a69f9859e0d8997e ---vv-v----------v------v--v----------v-',
    'ad25-plain': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0001000000000100000000010000000001000000 1111111111111111111111111111111111111111 ----------------------------------------',
    'ad25-random': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0001000000000100000000010000000001000000 e40ce066de61426a2e5253233bd832e78da73eb5 ------v-v----v--v-v--vv----v--v-v-------',
    'ad25-reverse': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0000000000000000000000000000000000000000 1111111111111111111111111111111111111111 ----------------------------------------',
    'an12-both': '1111111111111111111111111111111111111111 0000000000111111111122222222223333333333 0011000000001122334400112233440011223344 1111111111111111111111111111111111111111 ----------------------------------------',
    'an12-encode': '1111111111111111111111111111111111111111 0000000000111111111122222222223333333333 0001000000000122030400012203040001220304 1111111111111111111111111111111111111111 ----------------------------------------',
    'an12-plain': '1111111111111111111111111111111111111111 0000000000111111111122222222223333333333 0001000000000122030400012203040001220304 1111111111111111111111111111111111111111 ----------------------------------------',
    'an12-random': '1111111111111111111111111111111111111111 0000000000111111111122222222223333333333 0001000000001122334400112233440011223304 620960a41236194bd1b26d9aec91dccb8ea6a88b -v--v-----v--v-----v---v-----------v---v',
    'an25-plain': '2222222222222222222222222222222222222222 0000000000111111111122222222223333333333 0001000000000122030400012203040001220304 1111111111111111111111111111111111111111 ----------------------------------------',
    'an25-random': '2222222222222222222222222222222222222222 0000000000111111111122222222223333333333 0001000000000122330400012203040001223304 d908190b5a0ccf3b95129d3028eb1d15ea7d06a3 --v---vvv-v----------vv---vv----vv-v--v-',
    'an25-reverse': '2222222222222222222222222222222222222222 0000000000111111111122222222223333333333 0000000000000022000000002200000000220000 1111111111111111111111111111111111111111 ----------------------------------------',
    'da12-plain': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0001000000000100000000010000000001000000 1111111111111111111111111111111111111111 ----------------------------------------',
    'da12-random': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0011000000000100000000010000000001000000 865d3aa1f4c3619c77e1302f11182991394378bc v------v---v------v--v---v-----vv-v----v',
    'da12-reverse': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0000000000000000000000000000000000000000 1111111111111111111111111111111111111111 ----------------------------------------',
    'da25-both': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0011000000001100000000110000000011000000 1111111111111111111111111111111111111111 ----------------------------------------',
    'da25-encode': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0001000000000100000000010000000001000000 1111111111111111111111111111111111111111 ----------------------------------------',
    'da25-plain': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0001000000000100000000010000000001000000 1111111111111111111111111111111111111111 ----------------------------------------',
    'da25-random': '1111111111111111111111111111111111111111 0000000000000000000000000000000000000000 0011000000001100000000010000000011000000 94a278e95899e329c051fb6587efa001bc18e7a1 -v----v----v-v-----v-vv--vvv-vv---v-----',
    'di12-plain': '1111111111111111111111111111111111111111 0000000000111111111122222222223333333333 0001000000000122030400012203040001220304 1111111111111111111111111111111111111111 ----------------------------------------',
    'di12-random': '1111111111111111111111111111111111111111 0000000000111111111122222222223333333333 0001000000001122034400012203440011220344 57729d089df60f65d751c533dd84fcc908c9361e --vv------v-----v--v----v-v--vv----vvv--',
    'di12-reverse': '1111111111111111111111111111111111111111 0000000000111111111122222222223333333333 0000000000000022000000002200000000220000 1111111111111111111111111111111111111111 ----------------------------------------',
    'di25-both': '1111111111111111111111111111111111111111 0000000000111111111122222222223333333333 0011000000001122334400112233440011223344 1111111111111111111111111111111111111111 ----------------------------------------',
    'di25-encode': '1111111111111111111111111111111111111111 0000000000111111111122222222223333333333 0001000000000122030400012203040001220304 1111111111111111111111111111111111111111 ----------------------------------------',
    'di25-plain': '1111111111111111111111111111111111111111 0000000000111111111122222222223333333333 0001000000000122030400012203040001220304 1111111111111111111111111111111111111111 ----------------------------------------',
    'di25-random': '1111111111111111111111111111111111111111 0000000000111111111122222222223333333333 0011000000000122034400112233440001220344 8ba63b140e598ac80c3316703919e0e4927256d0 ------------v-v-v--v-v-v--------v-v-----',
}
for _sample, _signs in FIRST_SHOWN.items():
    for (_field, _texts), _row in zip(FIRST_BOXES, _signs.split()):
        for _k, _c in enumerate(_row):
            _names = SHOWN.setdefault(('Channel', _field), {})
            _names[_texts[_c]] = (_names.get(_texts[_c], '') + ' wanted3-02-%s-first-%03d' % (_sample, _k + 2)).strip()
# source: the pictures <sample>-first-<number> of the samples rehearsal3-* (`first_pictures` of their records), all windows of channels: again as they stood when they had just been opened. For each sample the numbers of the pictures, the signs as above and one for DMR MODE, then the numbers in the boxes 2TONE Decode, R5toneBot, R5ToneEot, DTMF ID, 2Tone ID, 5Tone ID (`c` = customize, `-` = empty)
FIRST_BOXES_2 = FIRST_BOXES + (('DMR MODE', {'r': 'Repeater', 's': 'DMO/simplex', 'd': 'DCDM/Double Slot', 't': 'DCDM TS split'}),)
FIRST_NUMBERS = ('2TONE Decode', 'R5toneBot', 'R5ToneEot', 'DTMF ID', '2Tone ID', '5Tone ID')
FIRST_SHOWN_2 = {
    'rehearsal3-edited-01': ('9-11 21-40', '12111211111111111211121 31103020300003100200203 02003000401004001000202 db55ad484330d850d82abea --------v--v-v----vv--v tdrrdddsttstttstrdtdttt',
        '3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3',
        '3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3',
        '3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3',
        '- - - - - - - - - - - - - - - - - - - - - - -',
        '2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2',
        '3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3'),
    'rehearsal3-edited-02': ('10-10 20-20 23-42', '1211211121111111111111 2100101000000002003202 4300411000100000004000 6205211530b35a994a76fb --v----vv--v----v----- ssrsstsstttdtsrstrdsrd',
        '- - - - - - - - - - - - - - - - - - - - - -',
        '4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4',
        '4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4',
        '- - - - - - - - - - - - - - - - - - - - - -',
        '5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5 5',
        '4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4 4'),
    'rehearsal3-long-01': ('2-21', '11111111111111111111 00013002322000020202 00120003431000140010 389c0476e587116fc8ce ------v--v-v---vvv-v ddrtttdrdrtdttrsdddt',
        '- - - - - - - - - - - - - - - - - - - -',
        '2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2',
        '2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2',
        '- - - - - - - - - - - - - - - - - - - -',
        '1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1',
        '2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2'),
    'rehearsal3-long-02': ('2-21', '11111111111111111111 31000020000000000301 01000100000100000002 57f6db0d742066ac3c75 ---vvv--v-v----v---- tsrtttrtsssddstsdtdr',
        '- - - - - - - - - - - - - - - - - - - -',
        '17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17',
        '17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17',
        '- - - - - - - - - - - - - - - - - - - -',
        '1 3 1 3 1 3 1 3 3 3 1 3 1 3 1 1 1 3 1 3',
        '17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17 17'),
    'rehearsal3-random-01': ('51-53 111-130', '11111121121211111212211 31000020010200210201100 02010130031401000410300 0e81a11d5ced7bf479adc04 ------v-v----v---vv---- rrrdsrstrttrsrsstdsttdt',
        '1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1',
        '2 2 2 2 2 2 4 4 4 2 4 2 2 2 2 2 2 2 4 4 4 2 4',
        '2 2 2 4 2 4 4 2 2 2 2 2 4 4 2 4 2 2 2 4 2 2 2',
        '1 16 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1',
        '3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3 3',
        '2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2'),
    'rehearsal3-random-02': ('51-53 114-133', '11211111111111211111111 03301000000010130300311 00402000000011440001324 e116cc6ada52eda1f197b08 --v-v--------v--vv----- rrdrrtdtttsssdddrtdrrst',
        '2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2',
        '2 27 4 2 2 2 2 2 2 4 2 2 2 2 2 2 2 2 2 2 2 4 2',
        '2 4 58 2 2 4 4 2 4 2 2 2 2 4 2 2 4 2 4 2 2 2 2',
        '1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1 1',
        '2 2 2 3 3 2 2 2 2 2 2 2 2 2 2 2 2 2 2 3 2 3 2',
        '2 37 4 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2 2'),
}
for _sample, (_spans, _signs, *_numbers) in FIRST_SHOWN_2.items():
    _pictures = [k for x in _spans.split() for a, b in [x.split('-')] for k in range(int(a), int(b) + 1)]
    for _field, _row in [(f, [t[c] for c in r]) for (f, t), r in zip(FIRST_BOXES_2, _signs.split())] + [(f, [{'c': 'customize', '-': ''}.get(c, c) for c in r.split()]) for f, r in zip(FIRST_NUMBERS, _numbers)]:
        for _k, _t in zip(_pictures, _row):
            _names = SHOWN.setdefault(('Channel', _field), {})
            _names[_t] = (_names.get(_t, '') + ' %s-first-%03d' % (_sample, _k)).strip()
# source: the pictures named, looked at: windows of digital contacts that have a picture from the moment when they stood and another one from after a Tab: (the first one, the later one). In each pair nothing but the box with the focus is drawn in another way. So a picture of this window from after a Tab shows the other boxes as they were when the window was opened
STEADY = {'Digital Contact List 1': (('rehearsal3-long-01-first-037', 'rehearsal3-long-01-after-line-1'), ('rehearsal3-long-01-first-038', 'rehearsal3-long-01-after-line-110021'), ('rehearsal3-long-02-first-035', 'rehearsal3-long-02-after-line-1'), ('rehearsal3-long-02-first-036', 'rehearsal3-long-02-after-line-36008'), ('rehearsal3-long-02-first-037', 'rehearsal3-long-02-after-line-24'), ('rehearsal3-long-02-first-038', 'rehearsal3-long-02-after-line-10173'), ('rehearsal3-long-02-first-039', 'rehearsal3-long-02-after-line-20000'), ('rehearsal3-long-02-first-040', 'rehearsal3-long-02-after-line-33506'), ('rehearsal3-long-02-first-041', 'rehearsal3-long-02-after-line-36007'), ('rehearsal3-random-01-first-088', 'rehearsal3-random-01-71'), ('rehearsal3-random-01-first-089', 'rehearsal3-random-01-72'), ('rehearsal3-random-01-first-090', 'rehearsal3-random-01-73'), ('rehearsal3-random-02-first-088', 'rehearsal3-random-02-71'), ('rehearsal3-random-02-first-089', 'rehearsal3-random-02-72'), ('rehearsal3-random-02-first-090', 'rehearsal3-random-02-73'), ('wanted3-01-a-first-002', 'wanted3-01-a-after-line-1'), ('wanted3-01-a-first-003', 'wanted3-01-a-after-line-200000'), ('wanted3-01-b-first-002', 'wanted3-01-b-after-line-1'), ('wanted3-01-b-first-003', 'wanted3-01-b-after-line-500000'), ('wanted3-01-c-first-002', 'wanted3-01-c-after-line-1'), ('wanted3-01-c-first-003', 'wanted3-01-c-after-line-200000'))}

# source: the pictures named, looked at: a cell of the table of hot keys whose contact isn't there any more is white and empty. The number behind the name is the key
MISSING_SHOWN = {('Hot Key', 'Call Object'): {'text': '', 'names': ' '.join('third-edited-%s-keys-0:%s' % (a, k) for a, ks in {'02': '1 3 8 10 13 20 23', '04': '2 3 5 6 9 13 14 15 18 20 21', '06': '1 2 5 6 8 9 10 14 17 18 23', '08': '1 2 8 10 11 13 14 16 18 19 22 24', '10': '1 3 9 10 11 12 14 16 20 22 23'}.items() for k in ks.split()) + ''.join(' asked4-%s-first-001:%s' % (a, k) for a, ks in {'a2-a': '23', 'a2-b-1': '1 3 4 6 9 10', 'a2-b-2': '1 2 3 7 8 9', 'a2-c': '19', 'a2-d': '10', 'a2-e': '6 9 10', 'a2-i': '3 24'}.items() for k in ks.split())
                                                    + ''.join(' asked5-%s-first-001:%s' % (a, k) for a, ks in {'11-1a': '7 12', '11-2a': '1', '11-2b': '15 19 20 21 22 23', '11-2d': '4 13 14', '4-a': '1 2 3 4 5 6 7 8 9 19 20 21 22', '4-b': '1 2 3 4 5 6 7 8 9 19 20 21 22', '4-c': '1 2 3 4 5 6 7 8 9 19 20 21 22', '4-d': '1 2 3 4 5 6 7 8 9 19 20 21 22', '4-e': '2 3 4 5 6 7 8 9 20 21 22', '4-f': '2 3 5 6 8 9 20 21'}.items() for k in ks.split())}}
# source: the pictures named, looked at: the windows of Channel VFO A and Channel VFO B when they had just been opened. LAST_ALL: what all of them show; LAST_SHOWN: the rest
LAST_ALL = {**dict.fromkeys(('PTT Prohibit', 'Talk Around(Simplex)', 'Auto Scan', 'APRS RX', 'Work Alone', 'DataACK Disable', 'Send Talker Alias', 'Call Confirmation', 'Ranging', 'TDMA Adaptive', 'SMS Confirmation', 'BT Hands Free', 'Compander', 'Reverse'), 'not ticked'),
            **dict.fromkeys(('APRS Report Type', 'Analog APRS PTT Mode', 'Digital APRS PTT Mode', 'Exclude Channel From Roaming', 'Digital Encryption', 'ARC4 Encryption Code', 'AES Digital Encryption', 'Random key', 'Multiple key', 'TX Interrupt', 'SMS Forbid', 'CTCSS/DCS Decode', 'CTCSS/DCS Encode', 'Optional Signal', 'PTT ID', 'Scrambler Set', 'Decode Tone', 'Encode Tone'), 'Off'),
            'Correct Frequency[Hz]': '0', 'Channel Type': 'D-Digital', 'Transmit Power': 'High', 'Band Width': '12.5K', 'Busy Lock/TX Permit': 'Always', 'Scan List': 'None', 'Digital APRS Report Channel': '1', 'DMR MODE': 'Repeater', 'Analog APRS Report Freq': '1', 'Color Code': '1', 'Slot': 'Slot1',
            'Receive Group List': 'None', 'Extend Encryption Type': 'AES', 'Squelch Mode': 'Carrier', 'Custom Scrambler': '2.6k', 'Custom CTCSS': '251.1'}
LAST_SHOWN = {name: {'Channel Name': 'Channel VFO ' + a, 'Receive Frequency': f, 'Transmit Frequency': f, 'Radio ID': who, '2TONE Decode': d, 'DTMF ID': m, '2Tone ID': two, '5Tone ID': five, 'R5toneBot': five, 'R5ToneEot': five} for name, a, f, who, d, m, two, five in (
    ('third-edited-04-first-043', 'A', '440.00000', 'PoyN-Hszv8vBCQ8', '', '', '2', '6'), ('third-edited-06-first-043', 'A', '440.00000', 'sZjnp2PuZCvFmr', '', '', '3', '3'), ('third-random-09-first-131', 'A', '440.00000', 'BZgGKTKgHq bQ', '7', '1', '2', '5'),
    ('third-long-03-first-021', 'B', '155.00000', 'EyU', '', '', '1', '5'), ('third-random-24-first-134', 'B', '155.00000', 'DavCKD7dR5A5haoFBkKRecfuU', '1', '1', '2', '3'))}

LAST_SHOWN.update({   # source: the same, of the samples asked4-a1-*. The boxes Decode Tone and Encode Tone aren't drawn while CTCSS/DCS Decode and Encode are `Off`; they count as `Off` here
    'asked4-a1-a-first-001': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '440.00000', 'Transmit Frequency': '440.00000', 'Radio ID': '', '2TONE Decode': '', 'DTMF ID': '', '2Tone ID': '', 'R5toneBot': 'customize', '5Tone ID': '', 'R5ToneEot': 'customize'},
    'asked4-a1-a-first-002': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '155.00000', 'Transmit Frequency': '155.00000', 'Radio ID': '', '2TONE Decode': '', 'DTMF ID': '', '2Tone ID': '', 'R5toneBot': 'customize', '5Tone ID': '', 'R5ToneEot': 'customize'},
    'asked4-a1-b-first-001': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '441.91250', 'Transmit Frequency': '444.87750', 'PTT Prohibit': 'ticked', 'Talk Around(Simplex)': 'ticked', 'Auto Scan': 'ticked', 'APRS RX': 'ticked', 'Work Alone': 'ticked', 'DataACK Disable': 'ticked', 'Correct Frequency[Hz]': '130', 'Radio ID': 'MISUMACA', 'Transmit Power': 'Low', 'Color Code': '9', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'ChannelFree', 'Receive Group List': 'POKUTECA', 'Scan List': 'MIFEBOCA', 'APRS Report Type': 'Digital', 'Digital APRS PTT Mode': 'On', 'Digital APRS Report Channel': '4', 'Random key': 'On', 'Exclude Channel From Roaming': 'On', 'Multiple key': 'On', 'SMS Forbid': 'On', 'Send Talker Alias': 'ticked', 'Call Confirmation': 'ticked', 'Ranging': 'ticked', 'TDMA Adaptive': 'ticked', 'SMS Confirmation': 'ticked', 'BT Hands Free': 'ticked', '2TONE Decode': '', 'DTMF ID': '1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1'},
    'asked4-a1-b-first-002': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '159.20500', 'Transmit Frequency': '141.91250', 'PTT Prohibit': 'ticked', 'Auto Scan': 'ticked', 'APRS RX': 'ticked', 'Work Alone': 'ticked', 'Correct Frequency[Hz]': '170', 'Channel Type': 'A-Analog', 'Radio ID': 'TEDALOCA', 'Transmit Power': 'Mid', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Different CDT', 'Scan List': 'LOLITACA', 'APRS Report Type': 'Analog', 'Analog APRS PTT Mode': 'Start Of Transmission', 'Analog APRS Report Freq': '3', 'CTCSS/DCS Decode': 'CTCSS', 'Scrambler Set': '2.9k', 'CTCSS/DCS Encode': 'DCS', 'Squelch Mode': 'CTC/DCS&Optional Signal', 'Compander': 'ticked', 'Optional Signal': '5Tone', '2TONE Decode': '', 'DTMF ID': '4', 'Custom CTCSS': '77.7', '2Tone ID': '5', 'R5toneBot': '2', '5Tone ID': '3', 'R5ToneEot': '4', 'PTT ID': 'Start', 'Decode Tone': '62.5', 'Encode Tone': 'D265N'},
    'asked4-a1-c-first-001': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '475.42250', 'Transmit Frequency': '418.65000', 'PTT Prohibit': 'ticked', 'Auto Scan': 'ticked', 'APRS RX': 'ticked', 'Work Alone': 'ticked', 'Correct Frequency[Hz]': '500', 'Channel Type': 'A-Analog', 'Radio ID': 'GAZEFIDA', 'Transmit Power': 'Low', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Channel Free', 'Scan List': 'TAMIZUDA', 'APRS Report Type': 'Analog', 'Analog APRS PTT Mode': 'End Of Transmission', 'Analog APRS Report Freq': '6', 'CTCSS/DCS Decode': 'DCS', 'Scrambler Set': '4.095k', 'CTCSS/DCS Encode': 'CTCSS', 'Squelch Mode': 'CTC/DCS|Optional Signal', 'Compander': 'ticked', 'Optional Signal': '2Tone', '2TONE Decode': '', 'DTMF ID': '3', 'Custom CTCSS': '199.9', '2Tone ID': '4', 'R5toneBot': '3', '5Tone ID': '4', 'R5ToneEot': '5', 'PTT ID': 'Start&End', 'Decode Tone': 'D431I', 'Encode Tone': '62.5'},
    'asked4-a1-c-first-002': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '146.27250', 'Transmit Frequency': '140.31000', 'PTT Prohibit': 'ticked', 'Talk Around(Simplex)': 'ticked', 'Auto Scan': 'ticked', 'APRS RX': 'ticked', 'Work Alone': 'ticked', 'DataACK Disable': 'ticked', 'Correct Frequency[Hz]': '340', 'Radio ID': 'KIMINUDA', 'Transmit Power': 'Turbo', 'Color Code': '4', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'Different Color Code', 'Receive Group List': 'FUGUTODA', 'Scan List': 'TARELUDA', 'APRS Report Type': 'Digital', 'Digital APRS PTT Mode': 'On', 'Digital APRS Report Channel': '6', 'Random key': 'On', 'Exclude Channel From Roaming': 'On', 'Multiple key': 'On', 'DMR MODE': 'DCDM/Double Slot', 'SMS Forbid': 'On', 'Send Talker Alias': 'ticked', 'Call Confirmation': 'ticked', 'Ranging': 'ticked', 'TDMA Adaptive': 'ticked', 'SMS Confirmation': 'ticked', 'BT Hands Free': 'ticked', '2TONE Decode': '', 'DTMF ID': '1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1'},
    'asked4-a1-d-first-001': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '401.09250', 'Transmit Frequency': '451.10750', 'Talk Around(Simplex)': 'ticked', 'Channel Type': 'A+D TX A', 'Radio ID': 'NUVEMOFA', 'Color Code': '6', 'Busy Lock/TX Permit': 'Off', 'CTCSS/DCS Decode': 'CTCSS', '2TONE Decode': '', 'DTMF ID': '1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': '62.5'},
    'asked4-a1-d-first-002': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '173.11500', 'Transmit Frequency': '140.06750', 'Talk Around(Simplex)': 'ticked', 'Channel Type': 'D+A TX D', 'Radio ID': 'LUNEPIFA', 'Color Code': '11', 'CTCSS/DCS Decode': 'CTCSS', '2TONE Decode': '', 'DTMF ID': '1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': '62.5'},
})

LAST_SHOWN.update({   # source: the same, of the samples asked5-*.
    'asked5-3-a-first-001': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '417.18500', 'PTT Prohibit': 'ticked', 'Talk Around(Simplex)': 'ticked', 'Auto Scan': 'ticked', 'Transmit Frequency': '417.28750', 'APRS RX': 'ticked', 'Work Alone': 'ticked', 'DataACK Disable': 'ticked', 'Correct Frequency[Hz]': '150', 'Radio ID': 'GUPEPUIJ', 'Transmit Power': 'Low', 'Color Code': '3', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'ChannelFree', 'Receive Group List': 'VOMAPIIJ', 'Scan List': 'LEDEDOIJ', 'APRS Report Type': 'Digital', 'Digital APRS PTT Mode': 'On', 'AES Digital Encryption': '31', 'Digital APRS Report Channel': '3', 'Random key': 'On', 'Exclude Channel From Roaming': 'On', 'Multiple key': 'On', 'SMS Forbid': 'On', 'Send Talker Alias': 'ticked', 'Call Confirmation': 'ticked', 'Ranging': 'ticked', 'TDMA Adaptive': 'ticked', 'SMS Confirmation': 'ticked', 'BT Hands Free': 'ticked', '2TONE Decode': '3', 'DTMF ID': '1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1'},
    'asked5-3-a-first-002': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '169.80250', 'PTT Prohibit': 'ticked', 'Talk Around(Simplex)': 'ticked', 'Auto Scan': 'ticked', 'Transmit Frequency': '137.87250', 'APRS RX': 'ticked', 'Work Alone': 'ticked', 'DataACK Disable': 'ticked', 'Correct Frequency[Hz]': '460', 'Radio ID': 'ZUPODEIJ', 'Transmit Power': 'Turbo', 'Color Code': '14', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'Different Color Code', 'Receive Group List': 'VEDODAIJ', 'Scan List': 'DIVALUIJ', 'APRS Report Type': 'Digital', 'Digital APRS PTT Mode': 'On', 'AES Digital Encryption': '23', 'Digital APRS Report Channel': '7', 'Random key': 'On', 'Exclude Channel From Roaming': 'On', 'Multiple key': 'On', 'DMR MODE': 'DCDM/Double Slot', 'SMS Forbid': 'On', 'Send Talker Alias': 'ticked', 'Call Confirmation': 'ticked', 'Ranging': 'ticked', 'TDMA Adaptive': 'ticked', 'SMS Confirmation': 'ticked', 'BT Hands Free': 'ticked', '2TONE Decode': '3', 'DTMF ID': '1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1'},
    'asked5-3-a-first-007': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '169.80250', 'PTT Prohibit': 'ticked', 'Talk Around(Simplex)': 'ticked', 'Auto Scan': 'ticked', 'Transmit Frequency': '137.87250', 'APRS RX': 'ticked', 'Work Alone': 'ticked', 'DataACK Disable': 'ticked', 'Correct Frequency[Hz]': '460', 'Radio ID': 'ZUPODEIJ', 'Transmit Power': 'Turbo', 'Color Code': '14', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'Different Color Code', 'Receive Group List': 'VEDODAIJ', 'Scan List': 'DIVALUIJ', 'APRS Report Type': 'Digital', 'Digital APRS PTT Mode': 'On', 'AES Digital Encryption': '23', 'Digital APRS Report Channel': '7', 'Random key': 'On', 'Exclude Channel From Roaming': 'On', 'Multiple key': 'On', 'DMR MODE': 'DCDM/Double Slot', 'SMS Forbid': 'On', 'Send Talker Alias': 'ticked', 'Call Confirmation': 'ticked', 'Ranging': 'ticked', 'TDMA Adaptive': 'ticked', 'SMS Confirmation': 'ticked', 'BT Hands Free': 'ticked', '2TONE Decode': '3', 'DTMF ID': '1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1'},
    'asked5-3-a-first-008': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '417.18500', 'PTT Prohibit': 'ticked', 'Talk Around(Simplex)': 'ticked', 'Auto Scan': 'ticked', 'Transmit Frequency': '417.28750', 'APRS RX': 'ticked', 'Work Alone': 'ticked', 'DataACK Disable': 'ticked', 'Correct Frequency[Hz]': '150', 'Radio ID': 'GUPEPUIJ', 'Transmit Power': 'Low', 'Color Code': '3', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'ChannelFree', 'Receive Group List': 'VOMAPIIJ', 'Scan List': 'LEDEDOIJ', 'APRS Report Type': 'Digital', 'Digital APRS PTT Mode': 'On', 'AES Digital Encryption': '31', 'Digital APRS Report Channel': '3', 'Random key': 'On', 'Exclude Channel From Roaming': 'On', 'Multiple key': 'On', 'SMS Forbid': 'On', 'Send Talker Alias': 'ticked', 'Call Confirmation': 'ticked', 'Ranging': 'ticked', 'TDMA Adaptive': 'ticked', 'SMS Confirmation': 'ticked', 'BT Hands Free': 'ticked', '2TONE Decode': '3', 'DTMF ID': '1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1'},
    'asked5-3-b-first-001': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '165.12750', 'Transmit Frequency': '136.03000', 'APRS RX': 'ticked', 'Work Alone': 'ticked', 'DataACK Disable': 'ticked', 'Correct Frequency[Hz]': '460', 'Radio ID': 'KOTIGOIK', 'Transmit Power': 'Low', 'Color Code': '15', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'ChannelFree', 'Receive Group List': 'VITUPUIK', 'Scan List': 'REBOFEIK', 'APRS Report Type': 'Digital', 'Digital APRS PTT Mode': 'On', 'AES Digital Encryption': '23', 'Digital APRS Report Channel': '7', 'Random key': 'On', 'Exclude Channel From Roaming': 'On', 'Multiple key': 'On', 'DMR MODE': 'DMO/simplex', 'SMS Forbid': 'On', 'TDMA Adaptive': 'ticked', 'SMS Confirmation': 'ticked', 'BT Hands Free': 'ticked', '2TONE Decode': '3', 'DTMF ID': '1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1'},
    'asked5-3-b-first-002': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '444.80750', 'PTT Prohibit': 'ticked', 'Auto Scan': 'ticked', 'Transmit Frequency': '449.75500', 'Correct Frequency[Hz]': '150', 'Radio ID': 'BAVISUIK', 'Transmit Power': 'Mid', 'Color Code': '3', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'Same Color Code', 'Receive Group List': 'KOLOZIIK', 'Scan List': 'VEDEBAIK', 'APRS Report Type': 'Digital', 'Digital APRS PTT Mode': 'On', 'AES Digital Encryption': '31', 'Digital APRS Report Channel': '3', 'Random key': 'On', 'Exclude Channel From Roaming': 'On', 'Multiple key': 'On', 'DMR MODE': 'DCDM TS split', 'TX Interrupt': 'Low priority', 'SMS Forbid': 'On', 'Send Talker Alias': 'ticked', 'Call Confirmation': 'ticked', 'Ranging': 'ticked', '2TONE Decode': '3', 'DTMF ID': '1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1'},
    'asked5-3-b-first-007': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '444.80750', 'PTT Prohibit': 'ticked', 'Auto Scan': 'ticked', 'Transmit Frequency': '449.75500', 'Correct Frequency[Hz]': '150', 'Radio ID': 'BAVISUIK', 'Transmit Power': 'Mid', 'Color Code': '3', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'Same Color Code', 'Receive Group List': 'KOLOZIIK', 'Scan List': 'VEDEBAIK', 'APRS Report Type': 'Digital', 'Digital APRS PTT Mode': 'On', 'AES Digital Encryption': '31', 'Digital APRS Report Channel': '3', 'Random key': 'On', 'Exclude Channel From Roaming': 'On', 'Multiple key': 'On', 'DMR MODE': 'DCDM TS split', 'TX Interrupt': 'Low priority', 'SMS Forbid': 'On', 'Send Talker Alias': 'ticked', 'Call Confirmation': 'ticked', 'Ranging': 'ticked', '2TONE Decode': '3', 'DTMF ID': '1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1'},
    'asked5-3-b-first-008': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '165.12750', 'Transmit Frequency': '136.03000', 'APRS RX': 'ticked', 'Work Alone': 'ticked', 'DataACK Disable': 'ticked', 'Correct Frequency[Hz]': '460', 'Radio ID': 'KOTIGOIK', 'Transmit Power': 'Low', 'Color Code': '15', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'ChannelFree', 'Receive Group List': 'VITUPUIK', 'Scan List': 'REBOFEIK', 'APRS Report Type': 'Digital', 'Digital APRS PTT Mode': 'On', 'AES Digital Encryption': '23', 'Digital APRS Report Channel': '7', 'Random key': 'On', 'Exclude Channel From Roaming': 'On', 'Multiple key': 'On', 'DMR MODE': 'DMO/simplex', 'SMS Forbid': 'On', 'TDMA Adaptive': 'ticked', 'SMS Confirmation': 'ticked', 'BT Hands Free': 'ticked', '2TONE Decode': '3', 'DTMF ID': '1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1'},
    'asked5-3-c-first-001': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '140.91500', 'Transmit Frequency': '164.72000', 'APRS RX': 'ticked', 'Channel Type': 'A-Analog', 'Radio ID': 'FOLIGAIL', 'Transmit Power': 'Mid', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Different CDT', 'CTCSS/DCS Decode': 'DCS', 'Scrambler Set': 'customize', 'CTCSS/DCS Encode': 'CTCSS', 'Custom Scrambler': '1.7k', 'Squelch Mode': 'CTC/DCS&Optional Signal', 'Compander': 'ticked', 'Reverse': 'ticked', 'Optional Signal': '5Tone', '2TONE Decode': '6', 'DTMF ID': '4', 'Custom CTCSS': '88.8', '2Tone ID': '3', 'R5toneBot': '3', '5Tone ID': '5', 'R5ToneEot': '2', 'PTT ID': 'Start', 'Decode Tone': 'D006N', 'Encode Tone': '62.5'},
    'asked5-3-c-first-002': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '417.64500', 'Transmit Frequency': '447.99000', 'APRS RX': 'ticked', 'Channel Type': 'A-Analog', 'Radio ID': 'FOLIGAIL', 'Transmit Power': 'Low', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Channel Free', 'CTCSS/DCS Decode': 'CTCSS', 'Scrambler Set': 'customize', 'CTCSS/DCS Encode': 'DCS', 'Squelch Mode': 'CTC/DCS|Optional Signal', 'Compander': 'ticked', 'Reverse': 'ticked', 'Optional Signal': '2Tone', '2TONE Decode': '6', 'DTMF ID': '4', 'Custom CTCSS': '177.7', '2Tone ID': '3', 'R5toneBot': '3', '5Tone ID': '5', 'R5ToneEot': '2', 'PTT ID': 'End', 'Decode Tone': '62.5', 'Encode Tone': 'D607I'},
    'asked5-3-c-first-007': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '417.64500', 'Transmit Frequency': '447.99000', 'APRS RX': 'ticked', 'Channel Type': 'A-Analog', 'Radio ID': 'FOLIGAIL', 'Transmit Power': 'Low', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Channel Free', 'CTCSS/DCS Decode': 'CTCSS', 'Scrambler Set': 'customize', 'CTCSS/DCS Encode': 'DCS', 'Squelch Mode': 'CTC/DCS|Optional Signal', 'Compander': 'ticked', 'Reverse': 'ticked', 'Optional Signal': '2Tone', '2TONE Decode': '6', 'DTMF ID': '4', 'Custom CTCSS': '177.7', '2Tone ID': '3', 'R5toneBot': '3', '5Tone ID': '5', 'R5ToneEot': '2', 'PTT ID': 'End', 'Decode Tone': '62.5', 'Encode Tone': 'D607I'},
    'asked5-3-c-first-008': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '140.91500', 'Transmit Frequency': '164.72000', 'APRS RX': 'ticked', 'Channel Type': 'A-Analog', 'Radio ID': 'FOLIGAIL', 'Transmit Power': 'Mid', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Different CDT', 'CTCSS/DCS Decode': 'DCS', 'Scrambler Set': 'customize', 'CTCSS/DCS Encode': 'CTCSS', 'Custom Scrambler': '1.7k', 'Squelch Mode': 'CTC/DCS&Optional Signal', 'Compander': 'ticked', 'Reverse': 'ticked', 'Optional Signal': '5Tone', '2TONE Decode': '6', 'DTMF ID': '4', 'Custom CTCSS': '88.8', '2Tone ID': '3', 'R5toneBot': '3', '5Tone ID': '5', 'R5ToneEot': '2', 'PTT ID': 'Start', 'Decode Tone': 'D006N', 'Encode Tone': '62.5'},
    'asked5-3-d-first-001': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '459.05750', 'Transmit Frequency': '418.60250', 'APRS RX': 'ticked', 'Channel Type': 'A-Analog', 'Radio ID': 'LEREMEIM', 'Transmit Power': 'Low', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Channel Free', 'CTCSS/DCS Decode': 'CTCSS', 'Scrambler Set': 'customize', 'CTCSS/DCS Encode': 'DCS', 'Squelch Mode': 'Optional Signal', 'Compander': 'ticked', 'Reverse': 'ticked', 'Optional Signal': '5Tone', '2TONE Decode': '6', 'DTMF ID': '4', 'Custom CTCSS': '177.7', '2Tone ID': '3', 'R5toneBot': '3', '5Tone ID': '5', 'R5ToneEot': '2', 'PTT ID': 'Start', 'Decode Tone': '62.5', 'Encode Tone': 'D515I'},
    'asked5-3-d-first-002': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '167.28250', 'Transmit Frequency': '139.23000', 'APRS RX': 'ticked', 'Channel Type': 'A-Analog', 'Radio ID': 'LEREMEIM', 'Transmit Power': 'Mid', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Different CDT', 'CTCSS/DCS Decode': 'DCS', 'Scrambler Set': 'customize', 'CTCSS/DCS Encode': 'CTCSS', 'Custom Scrambler': '1.7k', 'Squelch Mode': 'CTCSS/DCS', 'Compander': 'ticked', 'Reverse': 'ticked', 'Optional Signal': 'DTMF', '2TONE Decode': '6', 'DTMF ID': '4', 'Custom CTCSS': '88.8', '2Tone ID': '3', 'R5toneBot': '3', '5Tone ID': '5', 'R5ToneEot': '2', 'PTT ID': 'Start&End', 'Decode Tone': 'D030N', 'Encode Tone': '62.5'},
    'asked5-3-d-first-007': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '167.28250', 'Transmit Frequency': '139.23000', 'APRS RX': 'ticked', 'Channel Type': 'A-Analog', 'Radio ID': 'LEREMEIM', 'Transmit Power': 'Mid', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Different CDT', 'CTCSS/DCS Decode': 'DCS', 'Scrambler Set': 'customize', 'CTCSS/DCS Encode': 'CTCSS', 'Custom Scrambler': '1.7k', 'Squelch Mode': 'CTCSS/DCS', 'Compander': 'ticked', 'Reverse': 'ticked', 'Optional Signal': 'DTMF', '2TONE Decode': '6', 'DTMF ID': '4', 'Custom CTCSS': '88.8', '2Tone ID': '3', 'R5toneBot': '3', '5Tone ID': '5', 'R5ToneEot': '2', 'PTT ID': 'Start&End', 'Decode Tone': 'D030N', 'Encode Tone': '62.5'},
    'asked5-3-d-first-008': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '459.05750', 'Transmit Frequency': '418.60250', 'APRS RX': 'ticked', 'Channel Type': 'A-Analog', 'Radio ID': 'LEREMEIM', 'Transmit Power': 'Low', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Channel Free', 'CTCSS/DCS Decode': 'CTCSS', 'Scrambler Set': 'customize', 'CTCSS/DCS Encode': 'DCS', 'Squelch Mode': 'Optional Signal', 'Compander': 'ticked', 'Reverse': 'ticked', 'Optional Signal': '5Tone', '2TONE Decode': '6', 'DTMF ID': '4', 'Custom CTCSS': '177.7', '2Tone ID': '3', 'R5toneBot': '3', '5Tone ID': '5', 'R5ToneEot': '2', 'PTT ID': 'Start', 'Decode Tone': '62.5', 'Encode Tone': 'D515I'},
    'asked5-3-e-first-001': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '148.08000', 'Transmit Frequency': '140.91250', 'Channel Type': 'D+A TX D', 'Radio ID': 'GEZALIIN', 'Transmit Power': 'Mid', 'Color Code': '5', 'CTCSS/DCS Decode': 'DCS', 'CTCSS/DCS Encode': 'CTCSS', '2TONE Decode': '3', 'DTMF ID': '1', 'Custom CTCSS': '88.8', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': 'D724N', 'Encode Tone': '62.5'},
    'asked5-3-e-first-002': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '416.23750', 'Transmit Frequency': '455.39250', 'Channel Type': 'A+D TX A', 'Radio ID': 'GEZALIIN', 'Transmit Power': 'Low', 'Color Code': '11', 'Busy Lock/TX Permit': 'Off', 'CTCSS/DCS Decode': 'CTCSS', 'Scrambler Set': 'customize', 'CTCSS/DCS Encode': 'DCS', 'Squelch Mode': 'CTCSS/DCS', '2TONE Decode': '3', 'DTMF ID': '1', 'Custom CTCSS': '177.7', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': '62.5', 'Encode Tone': 'D630I'},
    'asked5-3-e-first-007': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '416.23750', 'Transmit Frequency': '455.39250', 'Channel Type': 'A+D TX A', 'Radio ID': 'GEZALIIN', 'Transmit Power': 'Low', 'Color Code': '11', 'Busy Lock/TX Permit': 'Off', 'CTCSS/DCS Decode': 'CTCSS', 'Scrambler Set': 'customize', 'CTCSS/DCS Encode': 'DCS', 'Squelch Mode': 'CTCSS/DCS', '2TONE Decode': '3', 'DTMF ID': '1', 'Custom CTCSS': '177.7', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': '62.5', 'Encode Tone': 'D630I'},
    'asked5-3-e-first-008': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '148.08000', 'Transmit Frequency': '140.91250', 'Channel Type': 'D+A TX D', 'Radio ID': 'GEZALIIN', 'Transmit Power': 'Mid', 'Color Code': '5', 'CTCSS/DCS Decode': 'DCS', 'CTCSS/DCS Encode': 'CTCSS', '2TONE Decode': '3', 'DTMF ID': '1', 'Custom CTCSS': '88.8', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': 'D724N', 'Encode Tone': '62.5'},
    'asked5-3-f-first-001': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '475.36750', 'Transmit Frequency': '441.57750', 'Channel Type': 'D+A TX D', 'Radio ID': 'DIRAGEIP', 'Transmit Power': 'Low', 'Color Code': '11', 'CTCSS/DCS Decode': 'CTCSS', 'CTCSS/DCS Encode': 'DCS', '2TONE Decode': '3', 'DTMF ID': '1', 'Custom CTCSS': '177.7', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': '62.5', 'Encode Tone': 'D760I'},
    'asked5-3-f-first-002': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '158.02750', 'Transmit Frequency': '169.06000', 'Channel Type': 'A+D TX A', 'Radio ID': 'DIRAGEIP', 'Transmit Power': 'Mid', 'Color Code': '5', 'Busy Lock/TX Permit': 'Off', 'CTCSS/DCS Decode': 'DCS', 'Scrambler Set': 'customize', 'CTCSS/DCS Encode': 'CTCSS', 'Custom Scrambler': '1.7k', '2TONE Decode': '3', 'DTMF ID': '1', 'Custom CTCSS': '88.8', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': 'D137N', 'Encode Tone': '62.5'},
    'asked5-3-f-first-007': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '158.02750', 'Transmit Frequency': '169.06000', 'Channel Type': 'A+D TX A', 'Radio ID': 'DIRAGEIP', 'Transmit Power': 'Mid', 'Color Code': '5', 'Busy Lock/TX Permit': 'Off', 'CTCSS/DCS Decode': 'DCS', 'Scrambler Set': 'customize', 'CTCSS/DCS Encode': 'CTCSS', 'Custom Scrambler': '1.7k', '2TONE Decode': '3', 'DTMF ID': '1', 'Custom CTCSS': '88.8', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': 'D137N', 'Encode Tone': '62.5'},
    'asked5-3-f-first-008': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '475.36750', 'Transmit Frequency': '441.57750', 'Channel Type': 'D+A TX D', 'Radio ID': 'DIRAGEIP', 'Transmit Power': 'Low', 'Color Code': '11', 'CTCSS/DCS Decode': 'CTCSS', 'CTCSS/DCS Encode': 'DCS', '2TONE Decode': '3', 'DTMF ID': '1', 'Custom CTCSS': '177.7', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': '62.5', 'Encode Tone': 'D760I'},
    'asked5-3-g-first-001': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '440.00000', 'Transmit Frequency': '440.00000', 'Radio ID': 'MIBEVEIQ', '2TONE Decode': '3', 'DTMF ID': '3', '2Tone ID': '3', 'R5toneBot': '3', '5Tone ID': '3', 'R5ToneEot': '3'},
    'asked5-3-g-first-002': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '155.00000', 'Transmit Frequency': '155.00000', 'Radio ID': 'MIBEVEIQ', '2TONE Decode': '3', 'DTMF ID': '3', '2Tone ID': '3', 'R5toneBot': '3', '5Tone ID': '3', 'R5ToneEot': '3'},
    'asked5-3-g-first-007': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '155.00000', 'Transmit Frequency': '155.00000', 'Radio ID': 'MIBEVEIQ', '2TONE Decode': '3', 'DTMF ID': '3', '2Tone ID': '3', 'R5toneBot': '3', '5Tone ID': '3', 'R5ToneEot': '3'},
    'asked5-3-g-first-008': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '440.00000', 'Transmit Frequency': '440.00000', 'Radio ID': 'MIBEVEIQ', '2TONE Decode': '3', 'DTMF ID': '3', '2Tone ID': '3', 'R5toneBot': '3', '5Tone ID': '3', 'R5ToneEot': '3'},
    'asked5-3-h-first-001': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '462.61250', 'Transmit Frequency': '426.69000', 'Channel Type': 'A-Analog', 'Radio ID': 'MEMUSOIR', 'Busy Lock/TX Permit': 'Off', 'Optional Signal': '5Tone', '2TONE Decode': '4', 'DTMF ID': '', '2Tone ID': '4', 'R5toneBot': '4', '5Tone ID': '4', 'R5ToneEot': '4'},
    'asked5-3-h-first-002': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '410.84750', 'Transmit Frequency': '434.13750', 'Radio ID': 'NITEBEIR', '2TONE Decode': '4', 'DTMF ID': '', '2Tone ID': '4', 'R5toneBot': '4', '5Tone ID': '4', 'R5ToneEot': '4'},
    'asked5-3-h-first-007': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '410.84750', 'Transmit Frequency': '434.13750', 'Radio ID': 'NITEBEIR', '2TONE Decode': '4', 'DTMF ID': '', '2Tone ID': '4', 'R5toneBot': '4', '5Tone ID': '4', 'R5ToneEot': '4'},
    'asked5-3-h-first-008': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '462.61250', 'Transmit Frequency': '426.69000', 'Channel Type': 'A-Analog', 'Radio ID': 'MEMUSOIR', 'Busy Lock/TX Permit': 'Off', 'Optional Signal': '5Tone', '2TONE Decode': '4', 'DTMF ID': '', '2Tone ID': '4', 'R5toneBot': '4', '5Tone ID': '4', 'R5ToneEot': '4'},
    'asked5-3-i-first-001': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '424.44750', 'Transmit Frequency': '451.17750', 'Channel Type': 'A-Analog', 'Radio ID': 'MILAFUIS', 'Busy Lock/TX Permit': 'Off', 'Optional Signal': 'DTMF', '2TONE Decode': '4', 'DTMF ID': '4', '2Tone ID': '4', 'R5toneBot': '4', '5Tone ID': '4', 'R5ToneEot': '4'},
    'asked5-3-i-first-002': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '415.34750', 'Transmit Frequency': '426.70500', 'Channel Type': 'A-Analog', 'Radio ID': 'MILAFUIS', 'Busy Lock/TX Permit': 'Off', 'Optional Signal': '2Tone', '2TONE Decode': '4', 'DTMF ID': '4', '2Tone ID': '4', 'R5toneBot': '4', '5Tone ID': '4', 'R5ToneEot': '4'},
    'asked5-3-i-first-007': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '415.34750', 'Transmit Frequency': '426.70500', 'Channel Type': 'A-Analog', 'Radio ID': 'MILAFUIS', 'Busy Lock/TX Permit': 'Off', 'Optional Signal': '2Tone', '2TONE Decode': '4', 'DTMF ID': '4', '2Tone ID': '4', 'R5toneBot': '4', '5Tone ID': '4', 'R5ToneEot': '4'},
    'asked5-3-i-first-008': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '424.44750', 'Transmit Frequency': '451.17750', 'Channel Type': 'A-Analog', 'Radio ID': 'MILAFUIS', 'Busy Lock/TX Permit': 'Off', 'Optional Signal': 'DTMF', '2TONE Decode': '4', 'DTMF ID': '4', '2Tone ID': '4', 'R5toneBot': '4', '5Tone ID': '4', 'R5ToneEot': '4'},
    'asked5-vfo-a-first-001': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '151.95000', 'PTT Prohibit': 'ticked', 'Auto Scan': 'ticked', 'Transmit Frequency': '153.63000', 'Correct Frequency[Hz]': '210', 'Channel Type': 'A-Analog', 'Radio ID': '', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Channel Free', 'Scan List': 'RANOROOW', 'APRS Report Type': 'Analog', 'Analog APRS PTT Mode': 'Start Of Transmission', 'Exclude Channel From Roaming': 'On', 'Analog APRS Report Freq': '3', 'CTCSS/DCS Decode': 'CTCSS', 'Scrambler Set': '3.3k', 'CTCSS/DCS Encode': 'DCS', 'Squelch Mode': 'CTC/DCS|Optional Signal', 'Reverse': 'ticked', 'Optional Signal': '5Tone', '2TONE Decode': '', 'DTMF ID': '1', 'Custom CTCSS': '101.3', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '2', 'R5ToneEot': '1', 'PTT ID': 'End', 'Decode Tone': '62.5', 'Encode Tone': 'D417N'},
    'asked5-vfo-a-first-002': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '453.40500', 'Auto Scan': 'ticked', 'Transmit Frequency': '403.05000', 'APRS RX': 'ticked', 'Correct Frequency[Hz]': '380', 'Channel Type': 'A+D TX A', 'Radio ID': '', 'Transmit Power': 'Turbo', 'Color Code': '7', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'Off', 'Receive Group List': 'BABOPOOW', 'Scan List': 'SUTUMUOW', 'APRS Report Type': 'Analog', 'Extend Encryption Type': 'ARC4', 'Analog APRS PTT Mode': 'End Of Transmission', 'ARC4 Encryption Code': '21', 'Exclude Channel From Roaming': 'On', 'Analog APRS Report Freq': '6', 'SMS Forbid': 'On', 'CTCSS/DCS Decode': 'DCS', 'Scrambler Set': '3k', 'CTCSS/DCS Encode': 'CTCSS', 'Compander': 'ticked', 'Reverse': 'ticked', '2TONE Decode': '', 'DTMF ID': '1', 'Custom CTCSS': '144.4', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': 'D077N', 'Encode Tone': '62.5'},
    'asked5-vfo-a-first-003': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '453.40500', 'Auto Scan': 'ticked', 'Transmit Frequency': '403.05000', 'APRS RX': 'ticked', 'Correct Frequency[Hz]': '380', 'Channel Type': 'A+D TX A', 'Radio ID': '', 'Transmit Power': 'Turbo', 'Color Code': '7', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'Off', 'Receive Group List': 'BABOPOOW', 'Scan List': 'SUTUMUOW', 'APRS Report Type': 'Analog', 'Extend Encryption Type': 'ARC4', 'Analog APRS PTT Mode': 'End Of Transmission', 'ARC4 Encryption Code': '21', 'Exclude Channel From Roaming': 'On', 'Analog APRS Report Freq': '6', 'SMS Forbid': 'On', 'CTCSS/DCS Decode': 'DCS', 'Scrambler Set': '3k', 'CTCSS/DCS Encode': 'CTCSS', 'Compander': 'ticked', 'Reverse': 'ticked', '2TONE Decode': '', 'DTMF ID': '1', 'Custom CTCSS': '144.4', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': 'D077N', 'Encode Tone': '62.5'},
    'asked5-vfo-a-first-004': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '151.95000', 'PTT Prohibit': 'ticked', 'Auto Scan': 'ticked', 'Transmit Frequency': '153.63000', 'Correct Frequency[Hz]': '210', 'Channel Type': 'A-Analog', 'Radio ID': '', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Channel Free', 'Scan List': 'RANOROOW', 'APRS Report Type': 'Analog', 'Analog APRS PTT Mode': 'Start Of Transmission', 'Exclude Channel From Roaming': 'On', 'Analog APRS Report Freq': '3', 'CTCSS/DCS Decode': 'CTCSS', 'Scrambler Set': '3.3k', 'CTCSS/DCS Encode': 'DCS', 'Squelch Mode': 'CTC/DCS|Optional Signal', 'Reverse': 'ticked', 'Optional Signal': '5Tone', '2TONE Decode': '', 'DTMF ID': '1', 'Custom CTCSS': '101.3', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '2', 'R5ToneEot': '1', 'PTT ID': 'End', 'Decode Tone': '62.5', 'Encode Tone': 'D417N'},
    'asked5-vfo-b-first-001': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '158.60000', 'Auto Scan': 'ticked', 'Transmit Frequency': '138.92000', 'APRS RX': 'ticked', 'Correct Frequency[Hz]': '720', 'Channel Type': 'A-Analog', 'Radio ID': '', 'Transmit Power': 'Mid', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Different CDT', 'Scan List': 'RIBETEOX', 'APRS Report Type': 'Analog', 'Analog APRS PTT Mode': 'Start Of Transmission', 'Exclude Channel From Roaming': 'On', 'Analog APRS Report Freq': '4', 'CTCSS/DCS Decode': 'CTCSS', 'Scrambler Set': '4.095k', 'CTCSS/DCS Encode': 'DCS', 'Squelch Mode': 'CTC/DCS&Optional Signal', 'Reverse': 'ticked', 'Optional Signal': 'DTMF', '2TONE Decode': '', 'DTMF ID': '3', 'Custom CTCSS': '255.1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'PTT ID': 'Start&End', 'Decode Tone': '62.5', 'Encode Tone': 'D344I'},
    'asked5-vfo-b-first-002': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '442.80000', 'PTT Prohibit': 'ticked', 'Auto Scan': 'ticked', 'Transmit Frequency': '452.38000', 'Correct Frequency[Hz]': '550', 'Channel Type': 'A+D TX A', 'Radio ID': '', 'Transmit Power': 'Turbo', 'Color Code': '12', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'Off', 'Receive Group List': 'DAMOKUOX', 'Scan List': 'PAGOSAOX', 'APRS Report Type': 'Analog', 'Extend Encryption Type': 'ARC4', 'Analog APRS PTT Mode': 'End Of Transmission', 'ARC4 Encryption Code': '13', 'Exclude Channel From Roaming': 'On', 'Analog APRS Report Freq': '7', 'SMS Forbid': 'On', 'CTCSS/DCS Decode': 'DCS', 'Scrambler Set': '2.5k', 'CTCSS/DCS Encode': 'CTCSS', 'Compander': 'ticked', 'Reverse': 'ticked', '2TONE Decode': '', 'DTMF ID': '1', 'Custom CTCSS': '202.9', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': 'D146I', 'Encode Tone': '62.5'},
    'asked5-vfo-b-first-003': {'Channel Name': 'Channel VFO A', 'Receive Frequency': '442.80000', 'PTT Prohibit': 'ticked', 'Auto Scan': 'ticked', 'Transmit Frequency': '452.38000', 'Correct Frequency[Hz]': '550', 'Channel Type': 'A+D TX A', 'Radio ID': '', 'Transmit Power': 'Turbo', 'Color Code': '12', 'Slot': 'Slot2', 'Busy Lock/TX Permit': 'Off', 'Receive Group List': 'DAMOKUOX', 'Scan List': 'PAGOSAOX', 'APRS Report Type': 'Analog', 'Extend Encryption Type': 'ARC4', 'Analog APRS PTT Mode': 'End Of Transmission', 'ARC4 Encryption Code': '13', 'Exclude Channel From Roaming': 'On', 'Analog APRS Report Freq': '7', 'SMS Forbid': 'On', 'CTCSS/DCS Decode': 'DCS', 'Scrambler Set': '2.5k', 'CTCSS/DCS Encode': 'CTCSS', 'Compander': 'ticked', 'Reverse': 'ticked', '2TONE Decode': '', 'DTMF ID': '1', 'Custom CTCSS': '202.9', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'Decode Tone': 'D146I', 'Encode Tone': '62.5'},
    'asked5-vfo-b-first-004': {'Channel Name': 'Channel VFO B', 'Receive Frequency': '158.60000', 'Auto Scan': 'ticked', 'Transmit Frequency': '138.92000', 'APRS RX': 'ticked', 'Correct Frequency[Hz]': '720', 'Channel Type': 'A-Analog', 'Radio ID': '', 'Transmit Power': 'Mid', 'Band Width': '25K', 'Busy Lock/TX Permit': 'Different CDT', 'Scan List': 'RIBETEOX', 'APRS Report Type': 'Analog', 'Analog APRS PTT Mode': 'Start Of Transmission', 'Exclude Channel From Roaming': 'On', 'Analog APRS Report Freq': '4', 'CTCSS/DCS Decode': 'CTCSS', 'Scrambler Set': '4.095k', 'CTCSS/DCS Encode': 'DCS', 'Squelch Mode': 'CTC/DCS&Optional Signal', 'Reverse': 'ticked', 'Optional Signal': 'DTMF', '2TONE Decode': '', 'DTMF ID': '3', 'Custom CTCSS': '255.1', '2Tone ID': '1', 'R5toneBot': '1', '5Tone ID': '1', 'R5ToneEot': '1', 'PTT ID': 'Start&End', 'Decode Tone': '62.5', 'Encode Tone': 'D344I'},
})

# source: the pictures of SHOWN: which other settings of the record have to be looked at. (the ones that the text depends on: 'zero' if only 0 or not 0 counts, 'line' if it counts whether it names no line, one that is there, or one that isn't, and in which place that one would be; 'beside' if it counts whether another record is the All Call with the number that the windows show for all of them, in which list, for this box itself or, with 'apart', only whether that is this line or none, another line, or something else; 'its number' if it counts whether the record has this number; settings that change nothing in the pictures: only named where no picture has one of their choices)
DEPENDS = {('Channel', 'DMR MODE'): ([('Simplex', '')], []), ('Channel', 'Band Width'): ([('Channel Type', '')], []), ('Channel', 'Optional Signal'): ([('Channel Type', '')], []), ('Channel', 'Squelch Mode'): ([('CTCSS/DCS Decode', 'zero'), ('CTCSS/DCS Encode', 'zero'), ('Reverse', ''), ('Optional Signal', 'zero'), ('Channel Type', '')], []), ('Channel', 'Color Code'): ([('DMR MODE', '')], ['Simplex']), ('Channel', 'Talk Around(Simplex)'): ([('Reverse', '')], ['Channel Type', 'DMR MODE', 'Simplex']),
           ('Contact/Talk Groups', 'Call Alert'): ([('Call Type', ''), ('', 'apart')], []), ('Digital Contact List 1', 'Call Alert'): ([('Call Type', ''), ('', 'apart')], []), ('Digital Contact List 1', 'Call Type'): ([('', 'beside'), ('', 'its number')], []), ('Digital Contact List 1', 'TG/DMR ID'): ([('', 'beside'), ('', 'its number')], []), ('Hot Key', 'Digi Call Type'): ([('Call Object', 'line, Call Type')], []),
           ('Contact/Talk Groups', 'Call Type'): ([('', 'beside'), ('', 'its number')], []), ('Contact/Talk Groups', 'TG/DMR ID'): ([('', 'beside'), ('', 'its number')], [])}
# source: the survey: two lists of contacts with the same types. Each has one All Call that is made in a window; the samples allcall-* show that the one of the first list counts for both
CONTACTS = ('ContactTalkGroups', 'DigitalContactList'), 'Call Type', 'All Call', 'TG/DMR ID'
# a setting among those that changes nothing by itself, but that decides whether the box of another one shows what the file has: (the setting, the other one). Where it does, or where the other one is 0, a picture holds for all such choices of the setting; where it doesn't, or where that isn't known, a picture holds only for the choice that it was taken with. A text that the box shows instead of others, and that is itself never replaced, holds for all
THROUGH = {('Channel', 'Squelch Mode'): ('Channel Type', 'Optional Signal')}
CONTENT_BY = {('Hot Key', 'Content'): 'Digi Call Type'}   # this one says from which list the text is


def survey(root):
    """window -> field -> {'list': [texts] or None, 'text': description}, and the windows that are one line of a list"""
    W, lines, cur = {}, set(), None
    for l in open(os.path.join(root, 'anytone-rdt-d578uv-survey.md'), encoding='utf-8'):
        l = l.rstrip('\n')
        if l.startswith('### '):
            h = re.sub(r' \(window .*\)$', '', l[4:]).replace('Optional Setting, tab ', '')
            cur = W.setdefault(h, {})
            if 'one for every line of the list' in l:
                lines.add(h)
            continue
        m = re.match(r'- (.+?): (list of (\d+): (.*)|.*)$', l)
        if cur is None or not m:
            continue
        cur[m.group(1)] = {'list': expand(m.group(4), int(m.group(3))) if m.group(3) else None, 'text': m.group(2)}
    for (w, f), words in SPELLED.items():
        L = W[w][f]['list']
        if not set(words) <= set(L):
            raise SystemExit('survey: %s: %s has other words now' % (w, f))
        W[w][f]['list'] = [words[t][0] if t in words else t for t in L]
    return W, lines


def expand(s, n):
    """'Off; 1, 2 ... 30 (30 choices)' -> all texts"""
    s = re.sub(r'\.$', '', re.sub(r'\. (New: .*|Only when .*)$', '', s))
    out = []
    for part in s.split('; '):
        m = re.match(r'^(.+?), (.+?) \.\.\. (.+) \((\d+) choices\)$', part)
        out += progression(m.group(1), m.group(2), m.group(3), int(m.group(4))) if m else [part]
    if len(out) != n:
        raise ValueError('survey: a list has %d texts, not %d: %s' % (len(out), n, s[:60]))
    return out


def progression(a, b, z, k):
    if a == '0' and b[0] == '-':
        return ['0'] + ['-%d' % (j * -int(b)) for j in range(1, k)]
    ma, mb = (list(re.finditer(r'\d+(?:\.\d+)?', x)) for x in (a, b))
    i = [j for j in range(len(ma)) if ma[j].group() != mb[j].group()][-1]
    x, y = ma[i].group(), mb[i].group()
    d = len(x.split('.')[1]) if '.' in x else 0
    pre, suf = a[:ma[i].start()], a[ma[i].end():]
    w = len(x) if x[0] == '0' and d == 0 and len(x) > 1 else 0
    v0, st = round(float(x) * 10**d), round(float(y) * 10**d) - round(float(x) * 10**d)
    out = [pre + ('%d.%0*d' % ((v0 + st * j) // 10**d, d, (v0 + st * j) % 10**d) if d else '%0*d' % (w, v0 + st * j)) + suf for j in range(k)]
    if out[-1] != z:
        raise ValueError('survey: %s, %s ... %s' % (a, b, z))
    return out


class Line:
    """a line of an export, or the texts of a record, kept as one text: a list of millions of texts takes several times the room"""
    __slots__ = 't',
    between = '\0'

    def __init__(self, cells):
        self.t = self.between.join(cells)

    def __getitem__(self, k):
        return self.t.split(self.between)[k]

    def __iter__(self):
        return iter(self.t.split(self.between))

    def __len__(self):
        return self.t.count(self.between) + 1

    def __eq__(self, other):
        return list(self) == list(other)

    def __hash__(self):
        return hash(self.t)


class ByteLine(Line):
    __slots__ = ()
    between = b'\0'   # no text of a record holds it: it is what closes them


class Texts:
    """the different texts of one column of the exports, those of packed lines as marks of 8 bytes. The analysis only asks which of some words are among them"""
    def __init__(self):
        self.few, self.marks, self.sorted = set(), array.array('q'), True

    def add(self, t, packed):
        if packed:
            self.marks.append(hash(t))
            self.sorted = False
        else:
            self.few.add(t)

    def __rand__(self, words):
        if not self.sorted:
            self.marks, self.sorted = array.array('q', sorted(self.marks)), True
        n = len(self.marks)
        return {w for w in words if w in self.few or n and self.marks[min(n - 1, bisect.bisect_left(self.marks, hash(w)))] == hash(w)}


class Column:
    """(record, text of one column) for the lines of a very long list, made one after the other when they are asked for: a list of millions of texts for each column takes too much room"""
    def __init__(self, pairs, c):
        self.pairs, self.c = pairs, c

    def __len__(self):
        return len(self.pairs)

    def __getitem__(self, k):
        r, row = self.pairs[k]
        return r, row[self.c]

    def __iter__(self):
        c = self.c
        return ((r, row[c]) for r, row in self.pairs)


def different(texts):
    """how many different ones: counted by marks of 8 bytes"""
    marks = array.array('q', map(hash, texts))
    if len(marks) < 1000000:
        return len(set(marks))
    parts, n = 16, 0
    for k in range(parts):   # a part of them at a time
        n += len({m for m in marks if m % parts == k})
    return n


def csv_rows(data):
    """The CPS writes "a","b" without doubling quotes inside a text."""
    out = []
    for k, l in enumerate(data.split(b'\r\n')):
        if not l:
            continue
        if l[-2:] == b'",':
            l = l[:-1]
        parts = [x.replace(b'"', b'') for x in re.split(b',(?=[",])', l)] if k == 0 else l[1:-1].split(b'","')
        out.append([sys.intern(x.decode('cp1252', 'backslashreplace')) for x in parts])
    return out


def long_rows(data):
    """the same for a long export, a few lines at a time, and each line kept as one text"""
    out, begin = [], 0
    while begin < len(data):
        end = data.find(b'\r\n', begin + 100000)
        end = len(data) if end < 0 else end + 2
        part = csv_rows((b'"No."\r\n' if begin else b'') + data[begin:end])   # the first line of a part is taken apart as the header is, so each part gets one
        out += ([] if begin else part[:1]) + [Line(r) for r in part[1:]]
        begin = end
    return out


def header(data):
    """the names in the first line of an export, without the quotes: one that stands without quotes is empty, and behind the last names of APRS a number stands outside of them ("Transmission Frequency"0). No name has a comma"""
    return data.split(b'\r\n', 1)[0].decode('cp1252').replace('"', '').split(',')


SHARED, HEADERS = {}, collections.defaultdict(set)   # HEADERS: name of the export -> its first lines
TABBED = set()   # the cells of the exports that have a tab inside


def shared_rows(path):
    """most exports are the same as those of the baseline: each content is taken apart once"""
    data = open(path, 'rb').read()
    k = hashlib.sha256(data).digest()
    if k not in SHARED:
        SHARED[k] = csv_rows(data) if len(data) < 1000000 else long_rows(data)
        HEADERS[os.path.basename(path)[:-4]].add(tuple(header(data)))
        if b'\t' in data:
            TABBED.update(t.encode('cp1252') for r in SHARED[k] for t in r if '\t' in t)
    return SHARED[k]


def window_facts(rc, SV):
    """(window, line, field) -> the value that came back: text, True/False, or ('#', choice, choices); and the number of the step in which each was entered"""
    out, info, gone, when = {}, None, {}, {}
    for nr, s in enumerate(rc['steps']):
        if isinstance(s, list) or 'step' not in s or s['step'][0] != 'window' or 'entered' not in s:
            continue
        q = s['step']
        w = q[2] if q[1] == 'optional' else WINDOWS[q[1]]
        ch = {c if isinstance(c, str) else c[0] for c in s.get('changed') or []}
        for w2, f in TYPED:   # the box is empty whenever the window opens: a later OK without typing it again keeps nothing of it
            if w2 == w and f not in [x[0] for x in s['entered']]:
                out.pop((w, q[3], f), None)
        for f in s['entered']:
            name, v = f[0], f[2] if len(f) > 2 else f[1]
            if isinstance(v, list):
                L = SV.get(w, {}).get(name, {}).get('list')
                v = L[v[0]] if L and len(L) == v[1] else ('#', v[0], v[1])
            if isinstance(v, str):   # the word that was looked for, in the spelling of the survey
                v = SPELLED.get((w, name), {}).get(v, (v,))[0]
            key = (w, q[3], name)
            if w == '5Tone Setting' and name.startswith('Information'):   # chooses the record that the other fields show
                if name == 'Information ID NO.':
                    info = int(v) if isinstance(v, str) else v[1] + 1
                    continue
                key = (w, info or 1, name)
            if name in ch:
                out.pop(key, None)
            else:
                out[key], when[key] = v, nr
    for r in rc.get('read_again', []):
        if 'window' not in r or r.get('row') == 'table':
            continue
        w = r['tab'] if r['window'] == 'optional' else WINDOWS.get(r['window'], r['window'])
        for f in r['other']:
            row = (r['no'] or 0) + 1 if w == '5Tone Setting' and str(f).startswith('Information') else r['row']
            if (w, row, f) in out:
                t = r['texts'].get(f)
                if (w, f) in TYPED:
                    continue
                if t is None and f in r['texts'] and isinstance(out[w, row, f], str):   # an empty box
                    t = ''
                if t is None:
                    v = out.pop((w, row, f))
                    if (w, f) in COMES_BACK and COMES_BACK[w, f][0](v):
                        gone[w, row, f] = COMES_BACK[w, f][1]
                else:
                    out[w, row, f] = t
    for (w, row, f), v in list(out.items()):   # what the survey says about boxes that are grey: what is read from one then is the text of another box
        for f2, v2 in re.findall(r'(?:Only when | and )(.+?) is (.+?)(?= and |\.?$)', SV.get(w, {}).get(f, {}).get('text', '')):
            have = out.get((w, row, f2))
            if isinstance(have, str) and SV[w].get(f2, {}).get('list') and v2 in SV[w][f2]['list'] and have != v2 and len(SV[w][f2]['list']) == 2:
                out.pop((w, row, f), None)
    return out, gone, when


def things(rc):
    """how many things did the steps of a sample set? A list that is imported counts once"""
    n = 0
    for s in rc['steps']:
        q = s.get('step') if isinstance(s, dict) else None
        if q and q[0] != 'reopen':
            n += len(q[1]) if q[0] == 'import' else max(1, len(s['entered'])) if 'entered' in s else len(q[2]) if q[0] == 'table' else 1
    return n


@functools.lru_cache(None)
def sets_of(root):
    """'' and the folders of the bundle that have a folder for each build of their own: first-set (deviations, section 17: samples that were held back once and are open now), added-tick (section 21), and any other that is made in this way"""
    return ('',) + tuple(sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d, 'main', 'samples'))))


@functools.lru_cache(None)
def index_of(root, build, kind):
    """name -> folder it is in"""
    out = {}
    for d in sets_of(root):
        q = os.path.join(root, d, build, kind)
        for x in os.listdir(q) if os.path.isdir(q) else ():
            out.setdefault(x, q)
    return out


def where_is(root, build, kind, name):
    """a sample, record or export: in the folder of the build, or of the build in one of the added sets"""
    return os.path.join(index_of(root, build, kind).get(name) or os.path.join(root, build, kind), name)


def names_of(root, build, kind='samples'):
    return sorted(index_of(root, build, kind))


class Sample:
    pass


@functools.lru_cache(None)
def saved_later(root):
    """samples without a record of their own: files that were saved after a look at another sample. Its record names them under "more". -> name: (that sample, the cells of Channel that were changed)"""
    have, out = index_of(root, 'main', 'records'), {}
    if all(n[:-4] + '.json' in have for n in index_of(root, 'main', 'samples')):
        return out
    for n in have:
        with open(where_is(root, 'main', 'records', n), encoding='utf-8') as f:
            t = f.read()
        for x in json.loads(t).get('more') or [] if '"more"' in t else ():
            out[x['id']] = n[:-5], {(int(line), column) for line, column, _, _ in x['cells_that_changed']}
    return out


def in_older_words(st):
    """the steps of the samples asked4-*, asked5-* and allcall-* in the words of the others. Source: bundle notes, "The samples asked4-*", "The samples asked5-*" and "allcall-*". `set` is a window with its entries, `rows` a table, `keys` and `item` are edits of a list by keys or by its menu; a window that the CPS refused was left with Cancel. `lines` is an import of a list with its records on other lines; `once-more` opens the file another time"""
    q = st.get('step') if isinstance(st, dict) else None
    if not q or q[0] not in ('set', 'rows', 'keys', 'item', 'back', 'then', 'lines', 'once-more'):
        return st
    if q[0] == 'set':
        new = ['after'] if st.get('refused') else ['window', *q[1:]]
    elif q[0] == 'rows':
        new = ['table', *q[1:]]
    elif q[0] == 'keys':
        new = ['edit', *q[1:]]
    elif q[0] == 'item':
        new = ['edit', q[1], q[2], 'ctrl', {'Move Up': 'u', 'Move Down': 'd'}[q[3]]] if q[3] in ('Move Up', 'Move Down') else ['menu', *q[1:]]
    elif q[0] == 'back':   # the same list, without these lines
        new = ['import', {q[1]: []}]
    elif q[0] == 'lines':
        new, st = ['import', {q[1]: []}], dict(st, moved={a: b for a, b in q[2]})
    elif q[0] == 'once-more':
        new = ['reopen']
    else:   # a window that was opened again and left with Cancel
        new = ['after']
    st = dict(st, step=new)
    if new == ['after']:
        st.pop('entered', None)
    if 'entered' in st:   # a line of a list that is told by its name as well counts by what the window shows in the end
        st['entered'] = [[e[0], e[-1]] if len(e) > 2 and isinstance(e[1], dict) else e for e in st['entered'] if not isinstance(e[-1], dict)]
    if 'cells' in st:
        st['cells'] = [c if len(c) > 3 else [*c, c[-1]] for c in st['cells']]
    return st


def record_of(root, name):
    if name + '.json' in index_of(root, 'main', 'records'):
        rc = json.load(open(where_is(root, 'main', 'records', name + '.json'), encoding='utf-8'))
        return dict(rc, steps=[in_older_words(st) for st in rc['steps']]) if 'read' in rc else rc
    if name not in saved_later(root):
        raise SystemExit('%s: a sample without a record' % name)
    of, changed = saved_later(root)[name]   # it holds what the other sample was given, but for these cells
    return dict(json.load(open(where_is(root, 'main', 'records', of + '.json'), encoding='utf-8')), changed_later=changed)


def first_looks(rc, name):
    """pictures of the window of a channel that were taken when it had just been opened, before any key or click: picture -> (line, the box Talk Around(Simplex)). Source: the records of the samples tick-* (`looks`), the same as in anytone-rdt-d578uv-tick-looks.tsv"""
    return {'%s-look-%03d-0' % (name, x['number']): (int(x['channel']), x['first']) for x in rc.get('looks') or [] if x['sample'] == name and x['look'] == 'look' and x['first']}


def steps_told(rc, name, root):
    """(pictures just before OK of windows that are there once: (number of the step, tab or window, picture, fields that were entered), what each step can have written: number of the step -> kinds). Source: bundle notes: `<name>-entered-<n>.png` is window number n of the sample just before OK; a window that was opened for its picture only counts too"""
    there, n, before_ok, kinds = index_of(root, 'main', 'pictures'), -1, [], {}
    for nr, st in enumerate(rc['steps']):
        q = st.get('step') if isinstance(st, dict) else st
        if not q:
            continue
        if q[0] in ('window', 'look'):
            n += 1
            p = '%s-entered-%d' % (name, n)
            if q[3] == 1 and p + '.png' in there and WINDOWS.get(q[1]) not in LINES:
                before_ok.append((nr, q[2] if q[1] == 'optional' else WINDOWS[q[1]], p, frozenset(f[0] for f in (st.get('entered') if isinstance(st, dict) else None) or [])))
        if q[0] == 'import':
            kinds[nr] = {'import of %s' % l for l in q[1]}
        elif q[0] in ('edit', 'far', 'menu'):
            kinds[nr] = {'edit of %s' % LINES.get(q[1], q[1])}
        elif q[0] not in ('look', 'reopen', 'after'):   # these write nothing
            kinds[nr] = {'%s %s' % ('window' if q[0] in ('press', 'cells') else q[0], q[1])} if len(q) > 1 and isinstance(q[1], str) else {str(q[0])}   # `press` and `cells` use a window and confirm it
    return before_ok, kinds


def load(job):
    root, name, SV = job
    s = Sample()
    s.name = name
    s.data = open(where_is(root, 'main', 'samples', name + '.rdt'), 'rb').read()
    s.sha = hashlib.sha256(s.data).digest()
    rc = record_of(root, name)
    s.base = 'baseline-' + rc['base'] if rc.get('base') else None
    s.title = rc.get('title') or []
    s.win, s.gone, when = window_facts(rc, SV) if s.base else ({}, {}, {})   # gone: what the plan says that came back, where the record has only a picture
    s.shown = {(w['tab'] if w['window'] == 'optional' else WINDOWS[w['window']], w['row'], f): t for w in rc.get('shown') or [] for f, t in w['fields'].items()}   # source: bundle notes, "The samples wanted2-*": the text of the box after the file was opened again
    s.opened = {os.path.basename(w['picture'])[:-4]: (w['window'], (w.get('no') or 0) + 1 if w['window'] == '5tone' else w['row']) for w in rc.get('first_pictures') or [] if w['window'] in WINDOWS and not w['tab'] or w['window'] == 'optional' and w['tab']}   # source: bundle notes, "The samples wanted3-*" and "The samples zonebox-1 and zonebox-2": taken as soon as the window stood, before any key or click; a tab of Optional Setting: as soon as it had been clicked
    s.marked = {(WINDOWS.get(w['window'], w['window']), w['row'], w['field']): w['copied'] for w in rc.get('marked') or []}   # source: bundle notes, "The samples asked4-*", A15: what was marked in a box and copied
    s.chose = {}   # the choice by its number, where the text that is shown takes its place: for lines of a table that no export has (locate_table)
    for w in rc.get('read') or []:   # source: bundle notes, "The samples asked4-*": the text of boxes in the windows that had just been opened. None: it couldn't be read
        if w['text'] is not None and w['window'] != 'hotkey':
            s.shown[w['tab'] if w['window'] == 'optional' else WINDOWS[w['window']], w['row'], w['field']] = w['text']
    if 'read' in rc:
        begin = next(k for k in WITH_TABLE if name.startswith(k))
        for (w, f), texts in WITH_TABLE[begin].items():
            for t, names in texts.items():
                for p in spelled_out(names, begin) if name[len(begin):] + ' ' in names else ():
                    if p.startswith(name + '-first-') and p in s.opened and (w if w in WINDOWS.values() else 'optional') == WINDOWS.get(s.opened[p][0], s.opened[p][0]):
                        s.shown[w, s.opened[p][1], f] = {'ticked': True, 'not ticked': False}.get(t, t)
    for k, t in s.shown.items():   # what is shown in the end counts, not what was chosen before the lists were edited; a line of another list is compared where its place is sought (locate_line)
        if k in s.win and 'read' in rc and isinstance(s.win[k], (str, bool)) and s.win[k] != t:   # another step or another box of the window changed it: neither is a fact about the place of the field
            del s.win[k]
        elif k in s.win and (isinstance(s.win[k], str) or k[0] in LINES):
            if isinstance(s.win[k], tuple):
                s.chose[k] = s.win[k]
            s.win[k] = t
    s.when = when   # which step entered a value
    if 'read' in rc:   # a choice by its number, and lists that were imported or edited after it: what it stood for then isn't what the file names now
        last = max((nr for nr, st in enumerate(rc['steps']) if isinstance(st, dict) and st.get('step') and st['step'][0] in ('import', 'edit', 'far', 'menu')), default=-1)
        for k in [k for k, v in s.win.items() if isinstance(v, tuple) and when.get(k, last) < last]:
            del s.win[k]
        for nr, st in enumerate(rc['steps']):   # what was entered in a line that was edited, moved or emptied later isn't there now; the same for a list that was imported again with its records on other lines, and for choices of a list of numbers that were changed later
            q = st.get('step') if isinstance(st, dict) else None
            if not q or not (q[0] in ('edit', 'menu') or 'moved' in st or q[0] == 'window' and q[1] in ('aes', 'arc4')):
                continue
            l = next(iter(q[1])) if 'moved' in st else LINES.get(q[1], q[1])
            touched = {*st['moved'], *(x for to in st['moved'].values() for x in to)} if 'moved' in st else () if q[0] == 'window' else {q[2], q[2] - 1} if q[-1] == 'u' else {q[2], q[2] + 1} if q[-1] == 'd' else {q[2]}
            on = q[2] if q[-1] == 'Insert(Paste)' else float('inf')   # the lines behind it move on
            for k in [k for k in s.win if when.get(k, nr) < nr and (k not in s.shown or q[0] == 'window')]:   # `Off` that is shown for a line without a number isn't the choice `Off`: missing_numbers looks at it
                if q[0] == 'window' and k[0] == 'Channel' and k[2] == {'aes': 'AES Digital Encryption', 'arc4': 'ARC4 Encryption Code'}[q[1]] or LINES.get(k[0]) == l and (k[1] in touched or k[1] >= on or l == 'AMAir' and 'moved' in st) or 'moved' in st and l == 'DTMFEncode' and k[0] == 'DTMF Setting' and re.match(r'M\d+$', k[2]):   # the import of DTMF codes writes all of them (bundle notes, "DTMF codes"); that of AM Air numbers the lines anew
                    del s.win[k]
        for st in rc['steps']:   # source: bundle notes: with Msg Group the CPS puts the function name into the Information ID
            if isinstance(st, dict) and st.get('step', [''])[:2] == ['window', '5tone'] and any(f[0] == 'Information Function Option' and f[-1] == 'Msg Group' for f in st.get('entered', ())):
                for f in st['entered']:
                    if f[0] == 'Information ID NO.':
                        s.win.pop(('5Tone Setting', int(f[-1]), 'Information ID'), None)
    s.pics = {'%s-%d' % (name, k): (w['window'], w['row']) for k, w in enumerate(rc.get('read_again') or []) if 'window' in w and w.get('row') != 'table'}   # picture -> which line of which list
    s.tabs = {**{'%s-%d' % (name, k): w.get('tab') for k, w in enumerate(rc.get('read_again') or []) if w.get('window') == 'optional'}, **{os.path.basename(w['picture'])[:-4]: w['tab'] for w in [*(rc.get('shown') or []), *(rc.get('first_pictures') or [])] if w['window'] == 'optional'}}   # picture of Optional Setting -> its tab; '': as it opens
    s.pics = {k: (w, (rc['read_again'][int(k[len(name) + 1:])].get('no') or 0) + 1 if w == '5tone' else row) for k, (w, row) in s.pics.items()}
    s.pics.update({os.path.basename(w['picture'])[:-4]: (w['window'], w['row']) for w in rc.get('shown') or []})
    s.pics.update({'%s-after-line-%d' % (name, x[0]): ('digital', x[0]) for x in (rc['long'].get('shown') if isinstance(rc.get('long'), dict) else None) or []})   # source: bundle notes, "The samples long-*": the window of this line after the file was opened again
    if 'changed_later' in rc:   # the pictures of the other sample aren't those of this one
        s.pics = {}
        for line, column in rc['changed_later']:
            s.win.pop(('Channel', line, column), None)
    s.of = 'changed_later' in rc   # was it saved from another sample?
    s.first = first_looks(rc, name)
    s.pics.update({p: ('channel', row) for p, (row, _) in s.first.items()})
    s.pics.update(s.opened)
    s.said = {'%s-%d' % (name, k): ({f for f in w.get('same') or [] if isinstance(f, str)}, {f for f in w.get('other') or [] if isinstance(f, str)}) for k, w in enumerate(rc.get('read_again') or []) if 'changed_later' not in rc}   # picture -> fields that looked as before OK, and those that never did
    s.touched = {(st['step'][2] if st['step'][1] == 'optional' else WINDOWS[st['step'][1]], st['step'][3], f[0]) for st in rc['steps'] if s.base and isinstance(st, dict) and 'entered' in st and st['step'][0] == 'window' for f in st['entered']}
    s.pipe = any(isinstance(v, str) and (v == '' or '|' in v) for v in s.win.values())   # an empty name, or one with the sign that the exports put between members: they can't be counted there
    s.visited = {st['step'][1] for st in rc['steps'] if isinstance(st, dict) and 'step' in st and st['step'][0] in ('window', 'cells', 'press')} if s.base else set()
    s.friends = next((sorted(x[1] for x in st['friends']) for st in reversed(rc['steps']) if s.base and isinstance(st, dict) and 'friends' in st), None)   # source: bundle notes, "wanted3-01-*": the DMR IDs of all friends after the last step long-friend
    s.steps = [st['step'] for st in rc['steps'] if isinstance(st, dict) and 'step' in st and st['step'][0] != 'import'] if s.base else []
    s.things = things(rc) if s.base else 0
    s.before_ok, s.kinds = steps_told(rc, name, root) if s.base and 'changed_later' not in rc else ([], {})
    s.cells = [(st['step'][1], *c) for st in rc['steps'] if s.base and isinstance(st, dict) and 'step' in st and st['step'][0] == 'table' for c in st['cells']]
    edits = [(nr, st['step']) for nr, st in enumerate(rc['steps']) if s.base and isinstance(st, dict) and 'step' in st and st['step'][0] in ('edit', 'far', 'menu')]
    s.later = {k: tuple(nr2 for nr2, _ in edits if nr2 > nr) for k, nr in when.items() if edits and edits[-1][0] > nr}   # edits of lists after the entry
    s.edits = dict(edits)
    s.rows_made = [(nr, (st['step'][1], st['step'][3])) for nr, st in enumerate(rc['steps']) if s.base and isinstance(st, dict) and 'step' in st and st['step'][0] == 'window']   # which step made a line by its window
    s.imported = {l: {int(r[0]): r for r in R} for st in rc['steps'] if s.base and isinstance(st, dict) and 'step' in st and st['step'][0] == 'import' for l, R in st['step'][1].items() if R and str(R[0][0]).isdigit()}
    for st in rc['steps'] if s.base else ():   # the rows of an import whose records were put on other lines later
        for l in st['step'][1] if isinstance(st, dict) and 'moved' in st else ():
            s.imported.pop(l, None)
    if name in POWER_ON:
        s.win['Power-on', 1, 'Power-on Display, line 1'], s.win['Power-on', 1, 'Power-on Display, line 2'] = POWER_ON[name]
    s.exp = {}
    d = where_is(root, 'main', 'exports', name)
    if os.path.isdir(d):
        for f in os.listdir(d):
            if f.upper().endswith('.CSV'):
                s.exp[f[:-4]] = shared_rows(os.path.join(d, f))
    if 'read' in rc and 'AMAir' in s.exp:   # source: bundle notes: behind a missing line of AM Air the names come back shifted or empty
        lines = [int(r[0]) for r in s.exp['AMAir'][1:]]
        for k in [k for k in s.win if k[0] == 'AM Air' and k[2] == 'Name' and k not in s.shown and lines != list(range(1, len(lines) + 1))]:
            del s.win[k]
    if 'read' in rc and 'Channel' in s.exp:   # source: bundle notes, "A10": Repeater that is chosen on an empty line is exported as DMR MODE 0 with Simplex Off, the number of another choice. So the choice doesn't tell the code there
        mode, simplex = (s.exp['Channel'][0].index(c) for c in ('DMR MODE', 'Simplex'))
        have = {int(r[0]): (r[mode], r[simplex]) for r in s.exp['Channel'][1:]}
        for k in [k for k, v in s.win.items() if k[0] == 'Channel' and k[2] == 'DMR MODE' and v == 'Repeater' and have.get(k[1]) == ('0', 'Off')]:
            del s.win[k]
    return s


# ---------------------------------------------------------------- reading a file by a list of nodes
# bytes n | text max(None = the closing zero is always there; else the length at which it is missing) | opt then | list w item | block w item tail | same (one entry for each record of the list before) | packed n bits | sub w iw

class Bad(Exception):
    pass


def read(nodes, b, p, out=None, last=None):
    for nd in nodes:
        t = nd['t']
        if t == 'bytes':
            q = p + nd['n']
            v = b[p:q]
        elif t == 'text':
            m, q = nd['max'], b.find(0, p)
            if nd.get('len') == 'before':
                q = p + b[p - 1 - nd['back']]
                v = b[p:q]
            elif m is not None and (q < 0 or q - p >= m):
                q = p + m
                v = b[p:q]
            elif q < 0:
                raise Bad('text')
            else:
                v, q = b[p:q], q + 1
            if v and min(v) < 32:
                if v not in TABBED:
                    raise Bad('text')   # a text has no control characters, but for a tab where the export of a sample has the same text with a tab
                SEEN['tab', nd['id']].add(v)
        elif t == 'opt':
            q, v = p + 1, None
            if q > len(b):
                raise Bad('end')
            if b[p]:
                v = {'code': b[p]}
                q = read(nd['then'], b, q, v)
        elif t == 'list':
            n = int.from_bytes(b[p:p + nd['w']], 'little')
            q, v = p + nd['w'], []
            if q > len(b) or n > len(b):
                raise Bad('end')
            for _ in range(n):
                r = {}
                q = read(nd['item'], b, q, r)
                v.append(r)
            last = v
        elif t == 'same':
            q, v = p, []
            for _ in last:
                r = {}
                q = read(nd['item'], b, q, r)
                v.append(r)
        elif t == 'block':
            e = p + nd['w'] + int.from_bytes(b[p:p + nd['w']], 'little')
            q, v = p + nd['w'], []
            if e > len(b):
                raise Bad('end')
            while q < e - nd['tail']:
                r = {}
                q = read(nd['item'], b, q, r)
                v.append(r)
            if q != e - nd['tail']:
                raise Bad('block')
            SEEN['tail', nd['id'], bool(v)].add(b[e - nd['tail']:e])
            q = e
        elif t == 'sub':
            n = b[p] if p < len(b) else 0
            q = p + 1 + n * nd['iw']
            v = b[p + 1:q]
        elif t == 'packed':
            q, v = unpack(b, p, nd['n'], nd['bits'], nd['order'])
        if q > len(b):
            raise Bad('end')
        if out is not None:
            out[nd['id']] = v
        p = q
    return p


SEEN = collections.defaultdict(set)   # filling bits and closing bytes met by read(): cleared before the last reading of all samples


def unpack(b, p, n, bits, order):
    """n texts of letters of so many bits, each closed by a letter 0; then filled up to a whole byte"""
    out, cur, i = [], bytearray(), 0
    chunk = b[p:p + 256]
    big = int.from_bytes(chunk, order)
    total, mask = len(chunk) * 8, (1 << bits) - 1
    while len(out) < n:
        if (i + 1) * bits > total:
            raise Bad('packed')
        c = (big >> (i * bits) if order == 'little' else big >> (total - (i + 1) * bits)) & mask
        i += 1
        if c:
            cur.append(c)
        else:
            out.append(bytes(cur))
            cur = bytearray()
    rest = -(i * bits) % 8
    if rest:
        SEEN['padding', n].add((big >> (i * bits) if order == 'little' else big >> (total - i * bits - rest)) & ((1 << rest) - 1))
    return p + (i * bits + 7) // 8, ByteLine(out)


# ---------------------------------------------------------------- step 1: structure

def first_difference(a, p, b, q):
    n, k, step = min(len(a) - p, len(b) - q), 0, 4096
    while k < n:
        x, y = a[p + k:p + k + step], b[q + k:q + k + step]
        if x != y:
            if step == 1:
                return k
            step = max(1, step // 8)
        else:
            k += step
    return n


def alike(x, y):
    """the same, but for a few bytes that a window changes too when it is confirmed"""
    return x == y or sum(a != c for a, c in zip(x, y)) * 5 <= len(x)


def is_text(v):
    return all(x >= 32 for x in v)


class Structure:
    def __init__(self, samples, SV, line_windows, log):
        self.S = {s.name: s for s in samples}
        bases = [self.S[n] for n in sorted({s.base for s in samples if s.base in self.S})]
        for s in samples:   # some steps clear the codeplug: then the sample is compared with the baseline that has its size
            if s.base in self.S and len(s.data) != len(self.S[s.base].data):
                s.base = next((b.name for b in bases if len(b.data) == len(s.data)), s.base)
        self.pairs = [s for s in samples if s.base in self.S]
        self.SV, self.lines, self.log = SV, line_windows, log
        self.nodes, self.pos, self.num = [], {s.name: 0 for s in samples}, 0
        self.notes = {}
        self.text_facts()

    def text_facts(self):
        F = collections.defaultdict(dict)
        for s in self.S.values():
            for (w, row, f), v in s.win.items():
                if w not in self.lines and row in (1, None) and not f.startswith('Information') and isinstance(v, str) and not (self.SV.get(w, {}).get(f) or {}).get('list'):
                    F[w, f][s.name] = v.encode('cp1252', 'replace')
        # only what can't be a number written in binary: text with a letter in it, or a figure that the survey calls so many characters long
        self.F = {k: v for k, v in F.items() if len({x for x in v.values() if len(x) > 2}) >= 2 and (any(re.search(rb'[A-Za-z#*]', x) for x in v.values()) or 'characters' in (self.SV.get(k[0], {}).get(k[1]) or {}).get('text', ''))}

    def new(self, **k):
        self.num += 1
        k['id'] = 'n%d' % self.num
        return k

    def add(self, nd, why):
        self.nodes.append(nd)
        for s in self.S.values():
            out = {}
            prev = self.last_list.get(s.name) if nd['t'] == 'same' else None
            self.pos[s.name] = read([nd], s.data, self.pos[s.name], out, prev)
            if nd['t'] == 'list':
                self.last_list[s.name] = out[nd['id']]
        if nd['t'] != 'bytes':
            self.notes[nd['id']] = why
            self.log('  %s %s: %s' % (nd['id'], describe(nd), why))

    def run(self):
        self.last_list = {}
        while True:
            ev, r = self.event()
            q, f = self.next_text(r)
            if r is None and q is None:
                rest = {len(s.data) - self.pos[s.name] for s in self.S.values()}
                if len(rest) != 1:
                    raise SystemExit('structure: what is left has %d sizes' % len(rest))
                self.add(self.new(t='bytes', n=rest.pop()), 'rest')
                return self.nodes
            if q is not None and (r is None or q <= r + 3) and self.try_text(q, f, ev if r is not None and q > r else []):
                continue
            if r is None:
                del self.F[f]
                continue
            if r:
                self.add(self.new(t='bytes', n=r), 'plain')
            if len(self.steady) > 3 or not (self.try_size() or self.try_block(ev) or self.try_known_list(ev) or self.try_unknown(ev)):
                self.add(self.new(t='bytes', n=1), 'plain')

    def event(self):
        """the nearest place where samples that will have another size than their baseline begin to differ from it.
        Kept beside them: samples that differ first at that place but have the size of their baseline; for them nothing may shift."""
        best, ev, self.steady = None, [], []
        rest = []
        for s in self.pairs:
            b = self.S[s.base]
            if len(s.data) - self.pos[s.name] == len(b.data) - self.pos[b.name]:
                rest.append((s, b))
                continue
            k = first_difference(s.data, self.pos[s.name], b.data, self.pos[b.name])
            if best is None or k < best:
                best, ev = k, [s]
            elif k == best:
                ev.append(s)
        if best is not None:
            for s, b in rest:
                p, q = self.pos[s.name], self.pos[b.name]
                if s.data[p + best] != b.data[q + best] and s.data[p:p + best] == b.data[q:q + best]:
                    self.steady.append(s)
        fewest = lambda s: (s.things, len(s.win), len(s.steps), s.name)   # those with the fewest settings tell most; many more of them would only take time
        self.steady = sorted(self.steady, key=fewest)[:20]
        kinds, some, seen = collections.Counter(), [], set()
        few = 2 * min((s.things for s in ev), default=0) + 1   # a sample in which much was set at once can't show where one thing ends; it only has to be read to its end
        for s in sorted((s for s in ev if s.things <= few and (not s.of or all(x.of for x in ev))), key=fewest):   # nor does one that was saved from another sample
            b = self.S[s.base]
            if (s.base, s.data[self.pos[s.name]:]) in seen:   # a sample that was made or saved again, or that has the same from here on, tells nothing new: it isn't counted twice
                continue
            seen.add((s.base, s.data[self.pos[s.name]:]))
            k = (s.data[self.pos[s.name] + best], len(s.data) - len(b.data))
            kinds[k] += 1
            if kinds[k] <= 4:
                some.append(s)
        return some[:90], best

    def resync(self, nodes, ev):
        """in how many of the samples is everything behind these nodes the same as in the baseline?"""
        good, ends = 0, {}
        for s in ev:
            b = self.S[s.base]
            try:
                e = read(nodes, s.data, self.pos[s.name], None, self.last_list.get(s.name))
                if b.name not in ends:
                    ends[b.name] = read(nodes, b.data, self.pos[b.name], None, self.last_list.get(b.name))
            except Bad:
                return -1
            if len(s.data) - e == len(b.data) - ends[b.name] and alike(s.data[e:e + 96], b.data[ends[b.name]:ends[b.name] + 96]):
                good += 1
        return good

    def after(self, nodes, group):
        """how many of the next bytes are like the baseline: tells whether a text of full length has a closing zero"""
        n = 0
        for s in group:
            b = self.S[s.base]
            e, f = read(nodes, s.data, self.pos[s.name]), read(nodes, b.data, self.pos[b.name])
            n += sum(x == y for x, y in zip(s.data[e:e + 24], b.data[f:f + 24]))
        return n

    # -- a text whose value is known from a window
    def next_text(self, r):
        best = (None, None)
        limit = 400 if r is None else r + 3
        for f, facts in self.F.items():
            cand = None
            for exact in (True, False):   # a letter that isn't a figure or a letter of the alphabet can be kept as another one
                cand = None
                for n, t in facts.items():
                    if len(t) < 3:
                        continue
                    d, p = self.S[n].data, self.pos[n]
                    pat = re.compile(b'(?=' + (re.escape(t) if exact else re.sub(rb'[^0-9A-Za-z]', lambda m: b'[!-~]', t)) + b')', re.S)
                    hits = {m.start() - p for m in pat.finditer(d, p, p + limit + len(t))}
                    cand = hits if cand is None else cand & hits
                    if not cand:
                        break
                if cand:
                    break
            if cand and (best[0] is None or min(cand) < best[0]):
                best = (min(cand), f)
        return best

    def try_text(self, q, f, ev):
        facts = self.F[f]
        use = [self.S[n] for n in facts if self.S[n].base in self.S]
        longest = max(len(t) for t in facts.values())
        maxes = [None, longest]
        variants = []
        for m in maxes:
            variants.append([dict(t='bytes', n=q)] * (q > 0) + [dict(t='text', max=m)])
            if q > 0:
                for e in range(4):
                    variants.append([dict(t='bytes', n=q - 1)] * (q > 1) + [dict(t='opt', then=[dict(t='text', max=m)] + [dict(t='bytes', n=e)] * (e > 0))])
        # every text of this field, also short ones, has to be read as it is known
        scored = []
        for v in variants:
            ok, letters = True, {}
            for i, nd in enumerate(v):
                nd = v[i] = dict(nd, id='x%d' % i)
                if nd['t'] == 'opt':
                    nd['then'] = [dict(x, id='y%d' % j) for j, x in enumerate(nd['then'])]
            for n, t in facts.items():
                out = {}
                try:
                    read(v, self.S[n].data, self.pos[n], out)
                except Bad:
                    ok = False
                    break
                x = out['x%d' % (len(v) - 1)]
                x = x['y0'] if isinstance(x, dict) else (x or b'')
                if x != t and x != t.rstrip() and (len(x) != len(t) or any(letters.setdefault(c, d) != d or c != d and chr(c).isalnum() for c, d in zip(t, x))):
                    ok = False
                    break
            if ok:
                changed = {chr(c): chr(d) for c, d in letters.items() if c != d}
                for nd in v:
                    if changed:
                        (nd['then'][0] if nd['t'] == 'opt' else nd)['letters'] = changed
                scored.append((self.resync(v, use), v))
        if not scored or max(x[0] for x in scored) <= 0:
            self.log('  %s: not a text here' % (f,))
            del self.F[f]
            return False
        top = max(x[0] for x in scored)
        full = [s for s in use if len(facts[s.name]) == longest]
        v = max((x[1] for x in scored if x[0] == top), key=lambda v: self.after(v, full))
        if not self.all_read(v) or sum(1 for s in ev if s.name in facts or self.resync(v, [s]) == 1) < 0.9 * len(ev):
            return False   # something else begins before this text
        why = '%s: %d known texts, longest %d; %d samples are like their baseline again behind it' % (': '.join(f), len(facts), longest, top)
        del self.F[f]
        for nd in v:
            nd = self.new(**{k: x for k, x in nd.items() if k != 'id'})
            if nd['t'] == 'opt':
                nd['then'] = [self.new(**{k: x for k, x in y.items() if k != 'id'}) for y in nd['then']]
                nd['then'][0].update(field=list(f), seen=longest)
            elif nd['t'] == 'text':
                nd.update(field=list(f), seen=longest)
            self.add(nd, why)
        return True

    # -- a list of which an export tells the lines
    def try_known_list(self, ev):
        res = []
        if not hasattr(self, 'counts'):
            self.counts = {}
            for l in sorted({x for s in self.S.values() for x in s.exp}):
                self.counts[l] = {s.name: len(s.exp[l]) - 1 for s in self.S.values() if l in s.exp}
        for l, counts in self.counts.items():
            if any(nd.get('list') == l for nd in self.nodes) or len(set(counts.values())) < 3:
                continue
            use = [s for s in ev if s.name in counts] + [self.S[n] for n in counts]
            if len({counts[s.name] for s in ev if s.name in counts}) < 2:
                continue
            for w in (4, 2, 1):
                add = {}
                for s in use:
                    p = self.pos[s.name]
                    add.setdefault(int.from_bytes(s.data[p:p + w], 'little') - counts[s.name], set()).add(s.name)
                    if len(add) > 3:
                        break
                extra = max(add, key=lambda k: len(add[k]))
                odd = sorted(n for k, v in add.items() if k != extra for n in v)
                if len(add) <= 3 and 0 <= extra <= 4 and len(odd) * 200 < len(counts):   # an export may show a line that the file doesn't hold; such samples are named
                    res.append((l, w, extra, len(set(counts.values())), odd))
        for l, w, extra, distinct, odd in res:
            use = [s for s in self.S.values() if l in s.exp and s.name not in odd]
            item, why = self.item(l, w, use, ev)
            if item:
                nd = self.new(t='list', w=w, item=self.number(item), list=l, extra=extra)
                self.add(nd, 'count of %s in %d samples with %d different counts, always %d more than the export; %s%s' % (l, len(use), distinct, extra, why, '; not so in ' + ', '.join(odd) if odd else ''))
                self.same_count(nd, l)
                return True
        return False

    def number(self, item):
        return [self.new(**{k: v for k, v in x.items() if k != 'id'}) for x in item]

    def item(self, l, w, use, ev):
        """the grammar of one record"""
        H = use[0].exp[l][0]
        rows = {s.name: sorted((r for r in s.exp[l][1:]), key=lambda r: int(r[0])) for s in use}
        some = [s for s in use if rows[s.name]]
        # the number of the record
        idx = None
        for iw, base in itertools.product((2, 1), (0, 1)):
            if all(int.from_bytes(s.data[self.pos[s.name] + w:self.pos[s.name] + w + iw], 'little') + 1 - base == int(rows[s.name][0][0]) for s in some):
                idx = (iw, base)
                break
        if not idx:
            return None, 'no number'
        texts = [c for c in range(1, len(H)) if len({s.exp[l][i][c] for s in some for i in range(1, len(s.exp[l])) if c < len(s.exp[l][i])}) >= 3]
        order = sorted(some, key=lambda s: (-(1 < len(rows[s.name]) < 30), len(rows[s.name]) > 200))
        few = order[:60]

        def complete(item, group):
            nodes = [dict(x, id='i%d' % i) for i, x in enumerate(item)]
            for s in group:
                p, b = self.pos[s.name], s.data
                n = int.from_bytes(b[p:p + w], 'little')
                p += w
                R = rows[s.name]
                for k in range(n):
                    out = {}
                    try:
                        p = read(nodes, b, p, out)
                    except Bad:
                        return False
                    v = int.from_bytes(out['i0'][:idx[0]], 'little') + 1 - idx[1]
                    if k < len(R):
                        if v != int(R[k][0]):
                            return False
                        for x in nodes:
                            if 'col' in x and x['t'] == 'text' and same_text(out[x['id']], R[k][x['col']]) is False:
                                return False
                            if 'col' in x and x['t'] == 'sub' and not s.pipe and not as_many(len(out[x['id']]) // x['iw'], R[k][x['col']]):
                                return False
            return True

        def grow(item, cur, used, depth):
            """cur: position in the first record of every sample"""
            # may the record end here, after some more bytes?
            sizes = [0] if depth == 0 else range(0, 80)
            for k in sizes:
                it = item + [dict(t='bytes', n=k)] * (k > 0)
                if complete(it, few) and complete(it, use):   # the number of each next record shows where a record ends
                    return it
            if depth > 4:
                return None
            hit = self.next_known(l, some, rows, cur, texts, used)
            for o, kind, c in hit:
                pre = item + [dict(t='bytes', n=o)] * (o > 0)
                if depth == 0:
                    pre = [dict(t='bytes', n=idx[0] + o)]
                opts = []
                if kind == 'text':
                    longest = max(len(r[c]) for s in some for r in rows[s.name])
                    opts = [dict(t='text', max=None, col=c, seen=longest), dict(t='text', max=longest, col=c, seen=longest), dict(t='text', max=None, len='before', back=0, col=c, seen=longest)]
                else:
                    opts = [dict(t='sub', iw=i, col=c) for i in (1, 2, 3, 4)]
                for x in opts:
                    if x.get('len') and o == 0:
                        continue
                    it, nxt, ok = pre + [x], {}, True
                    for s in some:
                        try:
                            nxt[s.name] = read([dict(x, id='z')], s.data, cur[s.name] + o)
                        except Bad:
                            ok = False
                            break
                    if ok:
                        r = grow(it, nxt, used | {c}, depth + 1)
                        if r:
                            return r
            return None
        cur = {s.name: self.pos[s.name] + w + idx[0] for s in some}
        # without any text: only a number and bytes
        for k in range(idx[0], 80):
            it = [dict(t='bytes', n=k)]
            if complete(it, few) and complete(it, use):
                break
        else:
            it = grow([dict(t='bytes', n=idx[0])], cur, frozenset(), 0)
        if not it:
            it = self.guess_item(l, w, idx, use, rows, ev)
        if not it:
            return None, 'no record'
        it[0]['place'] = {'w': idx[0], 'first': idx[1]}
        return it, 'all %d records of the export are read with their numbers and texts' % sum(len(r) for r in rows.values())

    def next_known(self, l, some, rows, cur, cols, used):
        """offsets at which the first record of every sample holds a text or a number of members that the export tells"""
        out = []
        for c in cols:
            if c in used:
                continue
            known = [(s, rows[s.name][0][c]) for s in some if c < len(rows[s.name][0])]
            enc = [(s, t.encode('cp1252', 'replace')) for s, t in known]
            multi = any('|' in t for _, t in known)
            probe = sorted(enc, key=lambda x: -len(x[1]))[:12] + enc[:12]
            for o in range(0, 64):
                if len({t for _, t in enc}) >= 3 and all(s.data[cur[s.name] + o:cur[s.name] + o + len(t)] == t for s, t in probe) and all(s.data[cur[s.name] + o:cur[s.name] + o + len(t)] == t for s, t in enc):
                    out.append((o, 'text', c))
                    break
                if multi and all(as_many(s.data[cur[s.name] + o], t) for s, t in known if not s.pipe):
                    out.append((o, 'sub', c))
                    break
        return sorted(out)

    def guess_item(self, l, w, idx, use, rows, ev):
        """the export has the right lines but its texts don't help: number, some bytes, some texts"""
        for m in range(1, 3):
            for k in range(0, 9):
                it = [dict(t='bytes', n=idx[0] + k)] + [dict(t='text', max=None) for _ in range(m)]
                nodes = [dict(x, id='i%d' % i) for i, x in enumerate(it)]
                if self.resync([dict(t='list', w=w, item=nodes, id='l')], ev) <= 0:
                    continue
                ok = True
                for s in use:
                    p = self.pos[s.name] + w
                    for r in rows[s.name]:
                        out = {}
                        try:
                            p = read(nodes, s.data, p, out)
                        except Bad:
                            ok = False
                            break
                        if int.from_bytes(out['i0'][:idx[0]], 'little') + 1 - idx[1] != int(r[0]) or not all(is_text(out['i%d' % j]) for j in range(1, m + 1)):
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    return it
        return None

    def same_count(self, nd, l):
        """right behind a list: one entry for each of its records?"""
        use = [s for s in self.S.values() if l in s.exp and len(s.exp[l]) > 1]
        rows = {s.name: sorted(s.exp[l][1:], key=lambda r: int(r[0])) for s in use}
        H = use[0].exp[l][0]
        done = {x.get('col') for x in nd['item']}
        for c in range(1, min(len(rows[use[0].name][0]), len(H) + 1)):
            if c in done:
                continue
            # texts of one size, in the order of the records
            first = [(s, rows[s.name][0][c].split('\0')[0].encode('cp1252', 'replace')) for s in use if rows[s.name][0][0] == '1']
            if len({t for _, t in first}) >= 3 and any(re.search(rb'[A-Za-z]', t) for _, t in first) and all(s.data[self.pos[s.name]:self.pos[s.name] + len(t)] == t for s, t in first):
                gap = [s for s in use if len(rows[s.name]) > 1 and [int(r[0]) for r in rows[s.name][:2]] == [1, 2] and len(rows[s.name][1][c].split('\0')[0]) > 2]
                for w in range(1, 65):
                    if gap and all(s.data[self.pos[s.name] + w:].startswith(rows[s.name][1][c].split('\0')[0].encode('cp1252', 'replace')) for s in gap):
                        n = self.new(t='same', item=[self.new(t='bytes', n=w, text=True)], list=nd['list'], col=c)
                        return self.add(n, 'one text of %d bytes for each record of %s: %s' % (w, l, H[c] if c < len(H) else c))
            # one byte whose code follows a column
            code, back, ok = {}, {}, True
            for s in use:
                for k, r in enumerate(rows[s.name]):
                    x = s.data[self.pos[s.name] + k]
                    if code.setdefault(x, r[c]) != r[c] or back.setdefault(r[c], x) != x:
                        ok = False
                        break
                if not ok:
                    break
            if ok and len(code) > 1:
                n = self.new(t='same', item=[self.new(t='bytes', n=1)], list=nd['list'], col=c)
                return self.add(n, 'one byte for each record of %s: %s %s' % (l, H[c].strip(), dict(sorted(code.items()))))

    # -- a number that is the size of the file, or a constant less
    def try_size(self):
        for w in (4, 3, 2):
            d = {len(s.data) - int.from_bytes(s.data[self.pos[s.name]:self.pos[s.name] + w], 'little') for s in self.S.values()}
            if len(d) == 1 and len({len(s.data) for s in self.S.values()}) > 2:
                self.add(self.new(t='bytes', n=w, filesize=d.pop()), 'plain')
                self.log('  %s: %d bytes: size of the file less %d in all samples' % (self.nodes[-1]['id'], w, self.nodes[-1]['filesize']))
                return True
        return False

    # -- a block that begins with its size in bytes
    def try_block(self, ev):
        for w in (4, 3, 2):
            deltas = set()
            for s in ev:
                b = self.S[s.base]
                p, q = self.pos[s.name], self.pos[b.name]
                d = int.from_bytes(s.data[p:p + w], 'little') - int.from_bytes(b.data[q:q + w], 'little')
                if d == (len(s.data) - p) - (len(b.data) - q):
                    deltas.add(d)
            if len(deltas) < 3 or any(int.from_bytes(s.data[self.pos[s.name]:self.pos[s.name] + w], 'little') > len(s.data) - self.pos[s.name] for s in self.S.values()):
                continue
            r = self.block_item(w, ev)
            if r:
                l, k, n, bits, order, tail, num = r
                nd = self.new(t='block', w=w, tail=tail, item=[self.new(t='bytes', n=k), self.new(t='packed', n=n, bits=bits, order=order)], list=l)
                self.add(nd, 'size in bytes of what follows in %d samples with %d different sizes; %d records of %s with their texts, %d bit letters' % (len(ev), len(deltas), num, l, bits))
                return True
        return False

    def block_item(self, w, ev):
        for l in sorted({x for s in self.S.values() for x in s.exp}):
            use = [s for s in self.S.values() if l in s.exp and len(s.exp[l]) > 1]
            if len({len(s.exp[l]) for s in use}) < 3 or any(nd.get('list') == l for nd in self.nodes):
                continue
            cols = [c for c in range(1, len(use[0].exp[l][1])) if len({s.exp[l][1][c] for s in use}) > 2 and any(re.search('[A-Za-z]', s.exp[l][1][c]) for s in use)]
            sizes = {s.name: int.from_bytes(s.data[self.pos[s.name]:self.pos[s.name] + w], 'little') for s in use}
            probe = sorted((s for s in use if 1 < len(s.exp[l]) < 40), key=lambda s: -len(s.exp[l]))[:40]
            for bits, order, k, n, tail in itertools.product((8, 7), ('little', 'big'), range(0, 13), range(1, 9), (0, 1, 2)):
                nd = [dict(t='bytes', n=k, id='a'), dict(t='packed', n=n, bits=bits, order=order, id='b')]
                if bits == 8 and order == 'big':
                    continue
                if self.block_ok(l, cols, probe, w, nd, tail, sizes) and self.block_ok(l, cols, use, w, nd, tail, sizes):
                    return l, k, n, bits, order, tail, sum(len(s.exp[l]) - 1 for s in use)
        return None

    def block_ok(self, l, cols, group, w, nd, tail, sizes):
        for s in group:
            p = self.pos[s.name] + w
            e = p + sizes[s.name] - tail
            want = collections.Counter(tuple(r[c] for c in cols) for r in s.exp[l][1:])
            k = 0
            while p < e:
                out = {}
                try:
                    p = read(nd, s.data, p, out)
                except Bad:
                    return False
                have = {x.decode('cp1252', 'replace') for x in out['b']}
                k += 1
                if k == 1 and not any(all(x in have for x in t if x and re.search('[A-Za-z]', x) and x not in FIXED_WORDS) for t in want):
                    return False
            if p != e or k != len(s.exp[l]) - 1:
                return False
        return True

    # -- something that no export tells about
    def try_unknown(self, ev):
        """a byte that brings k more bytes unless it is 0; or a list: count, then k bytes and m texts for each record"""
        best = []
        for k in range(1, 17):
            nd = dict(t='opt', then=[dict(t='bytes', n=k, id='y')], id='x')
            if self.resync([nd], ev[:8]) <= 0:
                continue
            if self.resync([nd], self.steady) == len(self.steady):
                best.append((self.resync([nd], ev), -2, k, nd))
        for w, k, m in itertools.product((2, 1), range(0, 17), range(0, 3)):
            if k + m == 0:
                continue
            item = [dict(t='bytes', n=k, id='i')] * (k > 0) + [dict(t='text', max=None, id='j%d' % i) for i in range(m)]
            nd = dict(t='list', w=w, item=item, id='x')
            if self.resync([nd], ev[:8]) <= 0:
                continue
            if self.resync([nd], self.steady) != len(self.steady) or m and not self.texts_clean(nd, ev):
                continue
            best.append((self.resync([nd], ev), -3 - m, w, nd))
        best = [x for x in best if x[0] >= 2 and x[0] >= 0.5 * len(ev)]
        while best:
            top = max(best, key=lambda x: x[:3])
            if top[3]['t'] == 'opt' and all(s.data[self.pos[s.name]] < 2 for s in ev):
                # the byte is never more than 1: then it can't be told from a count; a count explains also why it is 1
                alt = [x for x in best if x[0] == top[0] and x[3]['t'] == 'list' and x[3]['w'] == 1]
                top = max(alt, key=lambda x: x[:3]) if alt else top
            if self.all_read([top[3]]):
                break
            best.remove(top)
        else:
            return self.before_known(ev)
        nd = top[3]
        inner = 'then' if nd['t'] == 'opt' else 'item'
        new = self.new(**{a: x for a, x in nd.items() if a not in ('id', inner)})
        new[inner] = self.number(nd[inner])
        ties = [x for x in best if x[0] == top[0] and x is not top]
        self.add(new, '%d of %d samples that change here are like their baseline again behind it%s' % (top[0], len(ev), '; also possible: ' + ', '.join(describe(x[3]) for x in ties[:4]) if ties else ''))
        return True

    def before_known(self, ev):
        """no sample changes only this. A list without texts fits if behind it stands the count of a list that an export tells, in every sample"""
        fits = []
        left = {l: c for l, c in self.counts.items() if len(set(c.values())) > 1 and not any(x.get('list') == l for x in self.nodes)}
        for k in range(1, 17):
            nd = dict(t='list', w=1, item=[dict(t='bytes', n=k, id='i')], id='x')
            near = []
            for l, counts in left.items():   # first only a few samples with different counts
                few = {c: n for n, c in counts.items()}
                try:
                    if all(self.S[n].data[read([nd], self.S[n].data, self.pos[n])] == c for c, n in few.items()):
                        near.append(l)
                except (Bad, IndexError):
                    pass
            if not near or not self.all_read([nd]):
                continue
            end = {s.name: read([nd], s.data, self.pos[s.name]) for s in self.S.values()}
            for l, counts in left.items():
                if all(self.S[n].data[end[n]] == c for n, c in counts.items()):
                    fits.append((k, l, nd))
        if len(fits) != 1:
            return False
        k, l, nd = fits[0]
        self.add(self.new(t='list', w=1, item=self.number(nd['item'])), 'no sample changes only this; with records of %d bytes, and with no other size up to 16, the count of %s follows in all samples' % (k, l))
        return True

    def all_read(self, nodes):
        try:
            for s in self.S.values():
                read(nodes, s.data, self.pos[s.name])
        except Bad:
            return False
        return True

    def texts_clean(self, nd, ev):
        for s in ev:
            out = {}
            try:
                read([nd], s.data, self.pos[s.name], out)
            except Bad:
                return False
            if not all(is_text(v) for r in out['x'] for k, v in r.items() if k[0] == 'j'):
                return False
        return True


FIXED_WORDS = {'None', 'Ring', 'Online Alert', 'Online Reminder', 'Private Call', 'Group Call', 'All Call'}   # choices of the survey in the exports of the two lists of contacts


def members(t):
    return t.count('|') + 1 if t else 0


def as_many(n, t):
    """do n members fit to this cell? An empty cell is also that of one member whose name isn't there (bundle notes, "The samples asked4-*", A9)"""
    return n == members(t) or n == 1 and t == ''


def same_text(v, t):
    return v == t.encode('cp1252', 'replace')


def describe(nd):
    t = nd['t']
    if t == 'bytes':
        return '%d bytes' % nd['n']
    if t == 'text':
        return 'text (%s)' % ('length in the byte before' if nd.get('len') else 'closed by 0' if nd['max'] is None else 'closed by 0 unless %d long' % nd['max'])
    if t == 'sub':
        return 'count and %d bytes each' % nd['iw']
    if t == 'packed':
        return '%d texts of %d-bit letters (%s)' % (nd['n'], nd['bits'], 'lowest bit first' if nd['order'] == 'little' else 'highest bit first')
    if t == 'opt':
        return 'byte; unless 0: ' + ' + '.join(describe(x) for x in nd['then'])
    if t == 'same':
        return 'for each record of the list before: ' + ' + '.join(describe(x) for x in nd['item'])
    if t == 'list':
        return 'count (%d) of [%s]' % (nd['w'], ' + '.join(describe(x) for x in nd['item']))
    return 'size (%d), records of [%s], %d more' % (nd['w'], ' + '.join(describe(x) for x in nd['item']), nd['tail'])



# ---------------------------------------------------------------- ENCODINGS: general ways to write a value
# An encoding is a dict. 'at' is a position among the fixed bytes of the file or of one record.
#   choice  code of 1 or 2 bytes, or one bit -> a text of a list          table   code -> text, as an export writes it
#   number  whole number of 1 to 4 bytes, either order, times a factor     octal   the same shown in octal figures with letters around it
#   hex     shown in hexadecimal figures                                  chars   letters, one byte each, fixed room
#   ref     the code is a line of another list (counted from 0, 1 ...), shown is something of that line
#   refs    several of them (members)                                     sum     another number of the same record plus or minus a number
#   case    one byte tells which of several encodings holds               listed  depends on whether another list names this line
#   degrees whole degrees, minutes and hundredths of minutes in three bytes

NUM = re.compile(r'^-?\d+(\.\d+)?$')


@functools.lru_cache(1 << 18)
def number(t):
    """a text as a number, or None"""
    return Fraction(t) if NUM.match(t) else None


def show(v, dec):
    """dec: number of decimals; None: as few as needed"""
    if dec is None:
        n = 10
        while n and v * 10**(n - 1) == int(v * 10**(n - 1)):
            n -= 1
        dec = n
    q = v * 10**dec
    r = int(q + Fraction(1, 2)) if q >= 0 else -int(-q + Fraction(1, 2))
    if not dec:
        return str(r)
    return '%s%d.%0*d' % ('-' if r < 0 else '', abs(r) // 10**dec, dec, abs(r) % 10**dec)


def code(vec, e):
    v = int.from_bytes(vec[e['at']:e['at'] + e.get('w', 1)], e.get('order', 'little'))
    return v & e['mask'] if 'mask' in e else v


def line_code(vec, pl):
    """the number of the line as the record has it; 'more': its highest bits stand in some bits of another byte"""
    a = pl.get('at', 0)
    c = int.from_bytes(vec[a:a + pl['w']], 'little')
    if 'more' in pl:
        m = pl['more']['mask']
        c += (vec[pl['more']['at']] & m) // (m & -m) << 8 * pl['w']
    return c


def split_number(pts):
    """a number whose highest bits stand in some bits of another byte of the record: the lowest bytes together with the fewest such bits that explain all lines"""
    out = []
    for w, i in itertools.product((3, 2, 1), range(len(pts[0][0]))):
        if i + w > len(pts[0][0]):
            continue
        for add in (0, 1):
            rest = [int(t) - add - int.from_bytes(v[i:i + w], 'little') for v, t in pts]
            if min(rest) < 0 or not max(rest) or any(x % 256**w for x in rest):
                continue
            high = [x >> 8 * w for x in rest]
            for j, low in itertools.product((j for j in range(len(pts[0][0])) if not i <= j < i + w), range(8)):
                n = max(high).bit_length()
                m = (1 << n) - 1 << low
                if m < 256 and all((v[j] & m) >> low == h for (v, _), h in zip(pts, high)):
                    out.append({'w': w, 'first': 1 - add, 'at': i, 'more': {'at': j, 'mask': m}})
    if len(out) > 1:
        raise SystemExit('the number of the line: %d ways to read it' % len(out))
    return out[0] if out else None


def fit_choice(rows, at, mask, texts):
    """rows: (vec, value); value a text of texts, a bool, or ('#', i, n)"""
    codes = {}
    for vec, v in rows:
        c = vec[at] & mask
        i = v if isinstance(v, bool) else v[1] if isinstance(v, tuple) else texts.index(v) if texts and v in texts else v
        if codes.setdefault(c, i) != i:
            return None
    if len(set(codes.values())) != len(codes):
        return None
    e = {'as': 'choice', 'at': at, 'w': 1}
    if mask != 255:
        e['mask'] = mask
    unit = mask & -mask
    if all(isinstance(i, bool) for i in codes.values()):
        e.update({'as': 'tick', 'on': next((c for c, i in codes.items() if i), None), 'off': next((c for c, i in codes.items() if not i), None)})
    elif texts and all(isinstance(i, int) for i in codes.values()) and len({i - c // unit for c, i in codes.items()}) == 1:
        e.update(texts=texts, first=next(iter(-(i - c // unit) for c, i in codes.items())), seen=len(codes))
    elif texts:
        e.update(texts=texts, codes={str(c): i for c, i in sorted(codes.items())}, seen=len(codes))
    else:
        e.update(codes={str(c): i for c, i in sorted(codes.items())}, seen=len(codes))
    return e


def fit_number(rows, at):
    """rows: (vec, text). The simplest straight line through all points, or none"""
    es = list(lines_through(rows, at))
    return min(es, key=plain) if es else None


def plain(e):
    """a line through 0 and a power of ten as factor come first, then the smallest size"""
    a = Fraction(*e['mul'])
    while a.denominator % 10 == 0:
        a *= 10
    while a.numerator % 10 == 0:
        a /= 10
    return (e['add'][0] != 0, a != 1, e['w'], e['order'] != 'little')


def lines_through(rows, at):
    pts = [(vec, number(t)) for vec, t in rows if number(t) is not None]
    words = [(vec, t) for vec, t in rows if number(t) is None]
    if len({v for _, v in pts}) < 2 or len(pts) < 2:
        return
    dec = {len(t.split('.')[1]) if '.' in t else 0 for _, t in rows if number(t) is not None}
    dec = dec.pop() if len(dec) == 1 else None
    if dec is None and any(show(number(t), None) != t for _, t in rows if number(t) is not None):
        return
    for w in (1, 2, 3, 4):
        for order in ('little', 'big')[:1 if w == 1 else 2]:
            xy = {}
            ok = True
            for vec, v in pts:
                if at + w > len(vec):
                    ok = False
                    break
                x = int.from_bytes(vec[at:at + w], order)
                if xy.setdefault(x, v) != v:
                    ok = False
                    break
            if not ok or len(xy) < 2:
                continue
            (x0, y0), (x1, y1) = sorted(xy.items())[0], sorted(xy.items())[-1]
            a = (y1 - y0) / (x1 - x0)
            c = y0 - a * x0
            if any(a * x + c != y for x, y in xy.items()) or not smooth(a):
                continue
            wd = {}
            for vec, t in words:
                x = int.from_bytes(vec[at:at + w], order)
                if wd.setdefault(x, t) != t or x in xy:
                    ok = False
            if not ok:
                continue
            e = {'as': 'number', 'at': at, 'w': w, 'order': order, 'mul': [a.numerator, a.denominator], 'add': [c.numerator, c.denominator], 'decimals': dec, 'seen': len(xy) + len(wd)}
            if wd:
                e['words'] = {str(k): v for k, v in sorted(wd.items())}
            yield e


def smooth(a):
    """a factor that a person would choose: one figure, or 25, and zeros or a decimal point"""
    if a <= 0:
        return False
    while a.denominator % 10 == 0 or a.denominator != 1 and (a * 10).denominator < a.denominator:
        a *= 10
    if a.denominator != 1:
        return False
    a = a.numerator
    while a % 10 == 0:
        a //= 10
    return a < 10 or a == 25


def fit_figures(rows, at, base):
    """numbers shown in figures of base 8 or 16, with letters before and behind: D023N"""
    pat = r'^([A-Z]*?)([0-7]{3})([A-Z]*)$' if base == 8 else r'^()([0-9A-Fa-f]{4})()$'
    if not re.match(pat, rows[0][1]):
        return None
    ms = [(vec, re.match(pat, t)) for vec, t in rows]
    if not all(m for _, m in ms) or len({m.group(0) for _, m in ms}) < 3 or len({m.group(1) for _, m in ms}) != 1:
        return None
    for w in (2, 1):
        for order in ('little', 'big')[:1 if w == 1 else 2]:
            add = {}
            for vec, m in ms:
                if at + w > len(vec):
                    break
                d = int.from_bytes(vec[at:at + w], order) - int(m.group(2), base)
                if d < 0 or add.setdefault(m.group(3), d) != d:
                    break
            else:
                if len(set(add.values())) == len(add):
                    return {'as': 'octal' if base == 8 else 'hex', 'at': at, 'w': w, 'order': order, 'figures': 3 if base == 8 else 4, 'before': ms[0][1].group(1), 'behind': {str(d): k for k, d in sorted(add.items())}, 'seen': len({m.group(0) for _, m in ms})}
    return None


def figures(v, n):
    """rounded to n figures, as a number of single precision is shown"""
    q = Fraction(10)**(n - len(str(int(abs(v)))))
    return Fraction(int(v * q + Fraction(1, 2))) / q


def fit_single(rows, at):
    """a number that was cut off after single precision: it is a little too small, and right again when shown with 7 figures"""
    if len({t for _, t in rows}) < 3 or not all(re.match(r'^\d+\.\d{5}$', t) for _, t in rows) or any(at + 4 > len(vec) for vec, _ in rows):
        return None
    for order in ('little', 'big'):
        e = {'as': 'number', 'at': at, 'w': 4, 'order': order, 'mul': [1, 100000], 'add': [0, 1], 'decimals': 5, 'figures': 7, 'seen': len({t for _, t in rows})}
        if all(show(figures(Fraction(code(vec, e), 100000), 7), 5) == t for vec, t in rows):
            return e


def fit_degrees(rows, at):
    """degrees with decimals, kept as three bytes: degrees, whole minutes, hundredths of a minute"""
    if len({t for _, t in rows}) > 1 and all(re.match(r'^\d+\.\d{5}$', t) and at + 3 <= len(vec) and vec[at + 1] < 60 and vec[at + 2] < 100 and show(degrees(vec, at), 5) == t for vec, t in rows):
        return {'as': 'degrees', 'at': at, 'w': 3, 'decimals': 5, 'seen': len({t for _, t in rows})}


def degrees(vec, at):
    return vec[at] + (vec[at + 1] + Fraction(vec[at + 2], 100)) / 60


def fit_chars(rows, at):
    """letters in a room of fixed size: how big it is, and what fills it"""
    texts = [t.encode('cp1252', 'replace') for _, t in rows]
    long = max(map(len, texts))
    if long == 1 and len(set(texts)) > 1 and all(vec[at:at + 1] == t for (vec, _), t in zip(rows, texts)):
        return {'as': 'chars', 'at': at, 'w': 1, 'fill': 0, 'side': 'behind', 'seen': len(set(texts)), **({'tab': True} if b'\t' in texts else {})}
    if long > 4 and len(set(map(len, texts))) == 1 and len(set(texts)) > 1 and all(vec[at:at + long] == t for (vec, _), t in zip(rows, texts)):
        return {'as': 'chars', 'at': at, 'w': long, 'fill': None, 'side': 'whole', 'seen': len(set(texts))}
    if len(set(texts)) < 2 or long < 3 or not any(re.search(rb'[A-Za-z0-9]{3}', t) for t in texts):
        return None
    for fill, side in ((0, 'behind'), (32, 'behind'), (48, 'before')):
        for w in range(long, long + 1):
            if all((vec[at:at + w].rstrip(bytes([fill])) == t if side == 'behind' else vec[at:at + w] == t.rjust(w, bytes([fill]))) for (vec, _), t in zip(rows, texts)):
                return {'as': 'chars', 'at': at, 'w': w, 'fill': fill, 'side': side, 'seen': len(set(texts))}
    return None


# ---------------------------------------------------------------- step 2: fields

class Fields:
    def __init__(self, st, SV, line_windows, log):
        self.S, self.SV, self.lines, self.log = st.S, SV, line_windows, log
        self.notes, self.nodes = st.notes, merge(st.nodes)
        self.split = {}   # list -> the evidence for a number of the line whose highest bits stand in another byte
        self.quick_call()
        self.names()
        self.flatten()

    def quick_call(self):
        """a byte that is 0 in all samples, between things that are 'a byte, and more unless it is 0', is one of them for which there is no sample"""
        self.assumed = []
        N, i = self.nodes, 1
        while i + 1 < len(N):
            a, b, c = N[i - 1:i + 2]
            if a['t'] == c['t'] == 'opt' and b['t'] == 'bytes' and b['n'] == 1 and [x['t'] for x in a['then']] == [x['t'] for x in c['then']] == ['bytes'] and a['then'][0]['n'] == c['then'][0]['n']:
                N[i] = {'t': 'opt', 'id': b['id'], 'then': [{'t': 'bytes', 'id': b['id'] + 'x', 'n': a['then'][0]['n']}], 'assumed': True}
                self.assumed.append(b['id'])
                self.notes[b['id']] = 'always 0 in the samples; read like its equal neighbours'
            i += 1

    def names(self):
        """lists that no export tells about are named by the window that the samples use which change them"""
        self.parsed = {}
        for s in self.S.values():
            s.tree = {}
            if read(self.nodes, s.data, 0, s.tree) != len(s.data):
                raise SystemExit('not read to the end: ' + s.name)
        used = collections.Counter()
        for nd in self.nodes:
            if nd['t'] in ('list', 'block') and 'list' not in nd:
                c = collections.Counter()
                n = 0
                for s in self.S.values():
                    if s.base in self.S and s.tree[nd['id']] != self.S[s.base].tree[nd['id']] and len(s.visited) < 3:
                        n += 1
                        c.update({LIST_NAMES.get(w, w) for w in s.visited or {st[0] for st in s.steps}})   # one window can be used by several steps
                w, k = max(c.items(), key=lambda x: (x[1], x[0] in LIST_NAMES.values(), x[0])) if c else ('?', 0)
                nd['list'] = w
                self.log('  %s is the list of the window %s: %d of %d samples that change it use that window' % (nd['id'], w, k, n))
            if nd['t'] == 'same':
                nd['of'], nd['list'] = nd['list'], nd['list'] + ', behind it'

    def flatten(self):
        """fixed bytes of the file one behind the other, and of each record"""
        self.where, self.lists = [], {}
        flat = []
        for nd in self.nodes:
            t = nd['t']
            if t == 'bytes':
                flat.append((nd['id'], nd['n'], None))
                self.where += [(nd['id'], i) for i in range(nd['n'])]
            elif t == 'opt':
                flat.append((nd['id'], 1, 'code'))
                self.where.append((nd['id'], 0))
                for x in nd['then']:
                    if x['t'] == 'bytes':
                        flat.append((nd['id'], x['n'], x['id']))
                        self.where += [(x['id'], i) for i in range(x['n'])]
            elif t in ('list', 'block', 'same'):
                w = []
                for x in nd['item']:
                    if x['t'] == 'bytes':
                        w += [(x['id'], i) for i in range(x['n'])]
                self.lists[nd['list']] = {'node': nd, 'where': w, 'bytes': [x['id'] for x in nd['item'] if x['t'] == 'bytes'], 'texts': [x for x in nd['item'] if x['t'] == 'text'], 'packed': [x for x in nd['item'] if x['t'] == 'packed'], 'subs': [x for x in nd['item'] if x['t'] == 'sub']}
        self.top_texts = {}
        for nd in self.nodes:
            if nd['t'] == 'text':
                self.top_texts[tuple(nd['field'])] = (nd['id'], None)
            elif nd['t'] == 'opt' and nd['then'][0]['t'] == 'text':
                self.top_texts[tuple(nd['then'][0]['field'])] = (nd['id'], nd['then'][0]['id'])
        for s in self.S.values():
            parts = []
            for i, n, k in flat:
                v = s.tree[i]
                if k is None:
                    parts.append(v)
                elif k == 'code':
                    parts.append(bytes([v['code'] if v else 0]))
                else:
                    parts.append(v[k] if v else bytes(n))
            s.vec = b''.join(parts)
            s.recs = {}
            for l, L in self.lists.items():
                s.recs[l] = [(b''.join(r[i] for i in L['bytes']), r) for r in s.tree[L['node']['id']]]
            for l, L in self.lists.items():
                if L['node'].get('of'):   # one entry for each record: it is found by the number of the record, or by the number of the line
                    more = [v for v, _ in s.recs[l]]
                    P, R = self.places(s, L['node']['of']), s.recs[L['node']['of']]
                    s.recs[L['node']['of']] = [(v + more[k], dict(r, line=more[p - 1] if p <= len(more) else None)) for k, (p, (v, r)) in enumerate(zip(P, R))]
        for l, L in list(self.lists.items()):
            if L['node'].get('of'):
                O = self.lists[L['node']['of']]
                O['behind'] = [len(O['where']), len(L['where']), L['node']['id']]
                O['where'] = O['where'] + L['where']
                del self.lists[l]


    def base(self, n):
        """n: name of a sample, or (name, line)"""
        return (self.S[n[0]].base if n[0] in self.S else None, n[1]) if isinstance(n, tuple) else self.S[n].base

    # -- fields of windows that are not lines of a list
    def differences(self, vecs):
        """place -> samples in which it isn't as in the baseline"""
        ch = collections.defaultdict(set)
        for n, v in vecs.items():
            b = vecs.get(self.base(n))
            if b is None or v == b:
                continue
            for k in range(0, len(v), 64):
                if v[k:k + 64] != b[k:k + 64]:
                    for i in range(k, min(k + 64, len(v))):
                        if v[i] != b[i]:
                            ch[i].add(n)
        return ch

    def strays(self, vecs, ch, at, w, mask, setters, visited):
        """samples in which this place changed although the field wasn't set: those that didn't use the window, and those that did. Confirming a window can change a place in the same way in all samples: then that is what counts as unchanged"""
        soft, hard = [], []
        cells = range(at, at + w)
        for b in sorted({self.base(n) for n in vecs if self.base(n) in vecs}, key=str):
            here = [n for n in visited if self.base(n) == b and n in vecs and n not in setters]
            get = lambda n: bytes(vecs[n][i] & mask for i in cells)
            usual = collections.Counter(get(n) for n in here).most_common(1)[0][0] if here else get(b)
            known = set(here)
            soft += [n for n in here if get(n) != usual]
            hard += [n for n in set().union(*(ch.get(i, ()) for i in cells)) if self.base(n) == b and n not in known and n not in setters and get(n) != get(b)]
        return sorted(hard), sorted(soft)

    def locate(self, facts, vecs, ch, visited, setters, kind, texts=None):
        """facts: sample -> value. All places whose code follows the value, the best first"""
        names = list(facts)
        # samples in which this field is the only one that was set, and that aren't like their baseline: the place must be among what changed
        alone = [n for n in names if self.base(n) in vecs and vecs[n] != vecs[self.base(n)] and len(self.S[n[0] if isinstance(n, tuple) else n].touched) == 1]
        cells = sorted({i for i in ch if any(n in ch[i] for n in names)})
        found = []
        for i in cells:
            if kind == 'choice':
                for mask in (255, 1, 2, 4, 8, 16, 32, 64, 128, 3, 12, 48, 192):
                    e = fit_choice([(vecs[n], facts[n]) for n in names], i, mask, texts)
                    if e and e.get('seen', 2) > 1:
                        found.append((e, i, 1, mask))
                if texts and len(texts) > 256 and all(v in texts for v in facts.values()):
                    e = fit_number([(vecs[n], str(texts.index(facts[n]))) for n in names], i)
                    if e:
                        found.append(({'as': 'choice', 'at': i, 'w': e['w'], 'order': e['order'], 'texts': texts, 'first': -e['add'][0], 'seen': e['seen']}, i, e['w'], 255))
            else:
                rows = [(vecs[n], facts[n]) for n in names]
                for f in (lambda: fit_figures(rows, i, 16), lambda: fit_chars(rows, i), lambda: fit_degrees(rows, i)):
                    e = f()
                    if e:
                        found.append((e, i, e['w'], 255))
                        break
        if kind != 'choice':   # the lowest byte of a number can be the same in all samples, so begin up to 3 places before
            es = [e for i in sorted({i - k for i in cells for k in range(4) if i >= k}) for e in lines_through([(vecs[n], facts[n]) for n in names], i)]
            if not es:
                es = [e for i in sorted({i - k for i in cells for k in range(4) if i >= k}) for e in [fit_single([(vecs[n], facts[n]) for n in names], i)] if e]
            if es:
                e = min(es, key=lambda e: (plain(e), e['at']))
                found.append((e, e['at'], e['w'], 255))
        return self.rank(found, names, vecs, ch, setters, visited, alone)

    def rank(self, found, names, vecs, ch, setters, visited, alone):
        out = []
        for e, i, w, mask in found:
            st = self.strays(vecs, ch, i, w, mask, setters, visited)
            get = lambda n: bytes(vecs[n][j] & mask for j in range(i, i + w))
            moved = {n for n in names if any(n in ch[j] for j in range(i, i + w)) and get(n) != get(self.base(n))}
            missed = [n for n in alone if n not in moved]
            out.append((len(missed), len(st[0]), len(st[1]), -len(moved), 0 if mask == 255 else bin(mask).count('1'), i, e, st))
        out.sort(key=lambda x: x[:6])
        return [x[1:] for x in out if x[0] == out[0][0]]

    def window_field(self, w, f, facts, vecs, ch, visited, setters, line=None):
        d = self.SV.get(w, {}).get(f) or {}
        texts, kind = d.get('list'), 'choice'
        ref = None
        fewer = {v[2] for v in facts.values() if isinstance(v, tuple)}
        counted = {v for v in facts.values() if isinstance(v, tuple)}
        if texts and len(fewer) > 1 and len(texts) not in fewer and len(counted) - len(fewer) <= len(counted) / 10 and any(isinstance(v, str) for v in facts.values()):   # a list with fixed words, and records that each counted another number of; that two of many counted the same happens by chance them (the drop-down was read while it was filled): what was chosen isn't sure
            self.log('  %s: %s: %d records count %s of %d choices: not used' % (w, f, sum(isinstance(v, tuple) for v in facts.values()), sorted(fewer), len(texts)))
            facts = {k: v for k, v in facts.items() if not isinstance(v, tuple)}
        vals = set(facts.values())
        if any(isinstance(v, tuple) for v in vals):
            n = {v[2] for v in vals if isinstance(v, tuple)}
            texts, ref = phrase(d.get('text', ''), n)
            texts = WORDS.get((w, f), texts)
            if texts:
                facts = {k: texts[v[1]] if isinstance(v, tuple) else v for k, v in facts.items()}
            elif ref and ref[1] in self.lists and all(isinstance(k, str) for k in facts):
                return ref, self.locate_line((w, f), facts, ref, vecs, ch, visited, setters)
            elif ref and any('table' in x and k[0] == ref[1] for k, x in self.fields.items()):
                facts = {k: self.S[k[0]].chose.get((w, k[1], f), v) if isinstance(k, tuple) else v for k, v in facts.items()}
                return ref, self.locate_table({k: v for k, v in facts.items() if isinstance(v, tuple)}, ref, vecs, ch, visited, setters)
        elif not texts and any(isinstance(v, str) for v in vals):
            kind = 'typed'
        if vals and all(isinstance(v, bool) for v in vals):
            facts = dict(facts)
            if 'baseline-new' in vecs and 'not ticked in a new codeplug' in d.get('text', ''):
                facts['baseline-new'] = False   # source: the survey
        if len(set(facts.values())) < 2:
            return None, []
        res = self.locate(facts, vecs, ch, visited, setters, kind, texts)
        return ref, res

    def scalars(self):
        self.fields = {}
        vecs = {n: s.vec for n, s in self.S.items()}
        self.ch = ch = self.differences(vecs)
        F = collections.defaultdict(dict)
        for n, s in self.S.items():
            for (w, row, f), v in s.win.items():
                if w not in self.lines and not (w == '5Tone Setting' and f.startswith('Information')):
                    F[w, f][n] = v
        win = {v: k for k, v in WINDOWS.items()}
        for (w, f), facts in sorted(F.items()):
            if (w, f) in self.top_texts:
                self.fields[w, f] = {'enc': {'as': 'text', 'node': list(self.top_texts[w, f])}, 'facts': facts, 'strays': ([], []), 'also': []}
                continue
            code = win.get(w, 'optional')
            visited = [n for n, s in self.S.items() if code in s.visited]
            setters = {n for n, s in self.S.items() if (w, 1, f) in s.touched or n in facts}
            ref, res = self.window_field(w, f, facts, vecs, ch, visited, setters)
            self.keep((w, f), facts, ref, res)
        self.by_unit()
        self.cut()
        self.whole_bytes()
        self.untouched()
        self.letters()

    def cut(self):
        """codes from a certain one on come back as another choice, although they are in the file"""
        for (w, f), x in self.fields.items():
            e = x['enc']
            back = {n: s.gone[w, 1, f] for n, s in self.S.items() if (w, 1, f) in s.gone}
            if back and e and e['as'] == 'choice':
                lost = {code(self.S[n].vec, e) for n in back}
                kept = {code(self.S[n].vec, e) for n in x['facts']}
                if max(kept) < min(lost) and len(set(back.values())) == 1:
                    e['from'] = [min(lost), next(iter(back.values()))]
                    x['strays'] = (x['strays'][0], [n for n in x['strays'][1] if n not in back])
                    self.log('  %s: %s: codes from %d on come back as %s (%d samples)' % (w, f, min(lost), next(iter(back.values())), len(back)))

    def whole_bytes(self):
        """a place that was found with some bits only: if its other bits vary too and belong to no other field, the whole byte is meant"""
        for key, x in self.fields.items():
            e = x['enc']
            if not e or e['as'] != 'tick' or e.get('mask', 255) == 255:
                continue
            i, others = e['at'], 0
            for k, y in self.fields.items():
                if k != key and y['enc'] and i in cells(y['enc']):
                    others |= y['enc'].get('mask', 255)
            if len({s.vec[i] & ~e['mask'] & ~others for s in self.S.values()}) < 2:
                continue
            by = {v: {self.S[n].vec[i] for n, w in x['facts'].items() if w is v and self.S[n].base} for v in (True, False)}
            on = by[True].pop() if len(by[True]) == 1 else None
            off = {self.S[self.S[n].base].vec[i] for n, v in x['facts'].items() if v and self.S[n].base} | by[False]
            usual = [c for c, _ in collections.Counter(s.vec[i] for s in self.S.values()).most_common() if c != on and c & e['mask'] == e['off']]
            if on is not None:
                x['enc'] = {'as': 'tick', 'at': i, 'w': 1, 'on': on, 'off': usual[0]}
                self.log('  %s: %s: the whole byte: %d ticked, %d not; others %s' % (*key, on, usual[0], usual[1:]))

    def untouched(self):
        """codes of the baselines that no choice gives: pictures tell what the window shows for them"""
        for key, text in UNTOUCHED.items():
            x = self.fields.get(key)
            if not x or not x['enc'] or 'texts' not in x['enc'] and x['enc']['as'] != 'tick':
                continue
            e = x['enc']
            if e['as'] == 'tick':
                odd = {s.vec[e['at']] for s in self.S.values() if not s.base} - {e['on'], e['off']} if 'mask' not in e else set()
                if odd:
                    e['untouched'] = {str(c): text for c in sorted(odd)}
                continue
            for s in self.S.values():
                if not s.base:
                    c = code(s.vec, e)
                    i = c - e['first'] if 'first' in e else e['codes'].get(str(c))
                    if i is None or not 0 <= i < len(e['texts']):
                        e.setdefault('untouched', {})[str(c)] = e['texts'].index(text)
            if 'untouched' in e:
                self.log('  %s: %s: codes that only an untouched window has: %s' % (*key, e['untouched']))

    def letters(self):
        """signs that the file keeps as other letters: the same ones in all texts of a window that the survey describes alike"""
        by = collections.defaultdict(lambda: collections.defaultdict(set))
        for (w, f), x in self.fields.items():
            if x['enc'] and x['enc']['as'] == 'text':
                for n, v in x['facts'].items():
                    t = value(x['enc'], Record(None, self.S[n].tree, None, None, None))
                    if len(t) == len(v):
                        for a, b in zip(t, v):
                            if a != b:
                                by[w][a].add(b)
        self.signs = {w: {a: min(b) for a, b in m.items()} for w, m in by.items() if all(len(b) == 1 for b in m.values()) and m}
        for (w, f), x in self.fields.items():
            if w in self.signs and x['enc'] and x['enc']['as'] == 'text':
                x['enc']['letters'] = self.signs[w]
                if not all(value(x['enc'], Record(None, self.S[n].tree, None, None, None)) == v for n, v in x['facts'].items()):
                    raise SystemExit('letters of %s: %s' % (w, f))
        self.log('  signs kept as letters: %s' % self.signs)

    # -- windows that show one line of a list
    def line_fields(self, co):
        win = {v: k for k, v in WINDOWS.items()}
        for w, l in sorted(LINES.items()):
            if l not in self.lists:
                continue
            F = collections.defaultdict(dict)
            touched = collections.defaultdict(set)
            for n, s in self.S.items():
                for (w2, row, f), v in s.win.items():
                    if w2 == w and (w in self.lines or f.startswith('Information')):
                        F[f][n, row] = v
                for w2, row, f in s.touched:
                    if w2 == w:
                        touched[f].add((n, row))
            used = {row for x in F.values() for _, row in x}
            recs = {(n, p): r for n, s in self.S.items() for p, r in zip(self.places(s, l), s.recs[l]) if p in used}
            vecs = {k: r[0] for k, r in recs.items()}
            usual = collections.Counter(vecs.values()).most_common(1)[0][0] if vecs else b''
            for n, row in list(vecs):   # a line that the baseline doesn't have is compared with the most usual one
                vecs.setdefault((self.S[n].base, row), usual)
            ch = self.differences(vecs)
            visited = {(n, st[3]) for n, s in self.S.items() for st in s.steps if st[0] == 'window' and st[1] == win[w]} & set(vecs)
            for f, facts in sorted(F.items()):
                facts = {k: v for k, v in facts.items() if k in recs}
                if not facts:
                    self.fields[w, f] = {'enc': None, 'facts': facts, 'strays': ([], []), 'also': [], 'list': l}
                    continue
                col, over = co.link(w, f, l, facts, recs)
                if set(facts.values()) == {True}:   # the entry changed the file, so the box wasn't ticked before
                    facts.update({(self.S[n].base, row): False for n, row in list(facts) if vecs.get((self.S[n].base, row), vecs[n, row]) != vecs[n, row]})
                if (w, f) in TYPED:   # short ones are filled up with zeros, like the other box of this window shows its number
                    wide = max(map(len, facts.values()))
                    es = [e for i in range(len(usual)) for e in [fit_figures([(vecs[k], v.rjust(wide, '0')) for k, v in facts.items()], i, 16)] if e]
                    self.fields[w, f] = {'enc': es[0] if len(es) == 1 else None, 'facts': facts, 'strays': ([], []), 'also': [], 'list': l}
                    continue
                if col is not None:
                    keep = {k: v for k, v in facts.items() if k not in over}
                    ref, res = self.window_field(w, f, keep, vecs, ch, visited, touched[f] | set(facts))
                    enc = co.columns[l][col]['enc']
                    same = [r for r in res if overlap(r[5], enc)]
                    if same and same[0][5]['as'] == 'choice' and 'texts' not in same[0][5]:   # choices without words: the column says more
                        same = []
                    self.fields[w, f] = {'enc': same[0][5] if same and not ref else None, 'column': col, 'facts': keep, 'overruled': over, 'strays': ([], []), 'also': [], 'list': l, 'ref': ref}
                    continue
                e = self.node_text(l, facts, recs)
                if e:
                    self.fields[w, f] = {'enc': e, 'facts': facts, 'strays': ([], []), 'also': [], 'list': l}
                    continue
                ref, res = self.window_field(w, f, facts, vecs, ch, visited, touched[f] | set(facts))
                self.keep((w, f), facts, ref, res)
                self.fields[w, f]['list'] = l
            for f, facts in sorted(F.items()):
                x = self.fields[w, f]
                if not x['enc'] and 'column' not in x and x['facts']:
                    e = self.by_neighbour(w, l, x['facts'], recs)
                    if e:
                        x['enc'] = e
                        self.log('  %s: %s: depends on %s' % (w, f, e['by']))
            lost = [f for f in sorted(F) if not self.fields[w, f]['enc'] and 'column' not in self.fields[w, f]]
            self.log('  window %s: %d of %d fields found in the records of %s%s' % (w, len(F) - len(lost), len(F), l, ''.join('; not found: ' + f for f in lost)))

    def node_text(self, l, facts, recs):
        L = self.lists[l]
        if not all(isinstance(v, str) for v in facts.values()) or len(set(facts.values())) < 2:
            return None
        if L.get('behind'):   # the entries that stand behind the records, one for each number of a line; the box shows it up to the first 0
            e = {'as': 'by_line', 'node': L['behind'][2], 'w': L['behind'][1], 'until_zero': True}
            if holds(e, [(Record(recs[k][0], recs[k][1], k[1], None, None), v) for k, v in facts.items()]):
                return e
        for x in L['texts']:
            if all(recs[k][1][x['id']] == v.encode('cp1252', 'replace') for k, v in facts.items()):
                return {'as': 'text', 'node': [x['id']]}
        for x in L['packed']:
            for i in range(x['n']):
                if all(recs[k][1][x['id']][i] == v.encode('cp1252', 'replace') for k, v in facts.items()):
                    return {'as': 'packed', 'node': x['id'], 'k': i}
        return None

    def by_neighbour(self, w, l, facts, recs):
        """a text box that shows one text or another, as a choice of the same window says"""
        out = []
        for (w2, f), g in self.fields.items():
            if w2 != w or g.get('list') != l or not g['enc'] or g['enc']['as'] != 'choice' or not g['enc'].get('texts') or not all(isinstance(v, str) for v in facts.values()):
                continue
            part = collections.defaultdict(dict)
            for k, v in facts.items():
                part[code(recs[k][0], g['enc'])][k] = v
            cases = {c: [{'as': 'text', 'node': [x['id']]} for x in self.lists[l]['texts'] if all(recs[k][1][x['id']] == v.encode('cp1252', 'replace') for k, v in p.items())] for c, p in part.items()}
            if not all(cases.values()):
                continue
            for c, es in cases.items():   # one value may be the same in both texts: then as in the other cases
                if len(es) > 1:
                    usual = collections.Counter(es2[0]['node'][0] for es2 in cases.values() if len(es2) == 1).most_common(1)
                    es.sort(key=lambda e: not usual or e['node'][0] != usual[0][0])
            usual = collections.Counter(es[0]['node'][0] for es in cases.values()).most_common(1)[0]
            texts = g['enc']['texts']
            rest = {c for i in range(len(texts)) for c in [i + g['enc']['first'] if 'first' in g['enc'] else None] if c is not None and c not in cases} if len(cases) > 3 and usual[1] >= len(cases) - 1 else set()
            # a choice with which the box can't be filled in: its text is empty in all samples; what the box shows if there is one isn't known
            rest = {c for c in rest if all(not r[usual[0]] for s in self.S.values() for v, r in s.recs[l] if code(v, g['enc']) == c)}
            out.append({'as': 'case', 'at': g['enc']['at'], 'w': 1, 'cases': {str(c): dict(cases[c][0], seen=len(part[c])) if c in cases else {'as': 'text', 'node': [usual[0]], 'only_empty': True} for c in sorted(set(cases) | rest)}, 'by': w + ': ' + f, 'seen': len(set(facts.values()))})
        return out[0] if len(out) == 1 else None

    def keep(self, key, facts, ref, res):
        if not res:
            self.fields[key] = {'enc': None, 'facts': facts, 'strays': ([], []), 'also': []}
            return
        best = res[0]
        also = [r for r in res[1:] if r[:4] == best[:4]]
        self.fields[key] = {'enc': best[5], 'facts': facts, 'ref': ref, 'strays': best[6], 'also': [r[4] for r in also], 'next': res[1][:5] if len(res) > 1 else None}

    # -- fields that depend on another setting of the same window
    def by_unit(self):
        """a number that no single line explains: does it follow one line for each choice of a neighbour?"""
        for key, f in self.fields.items():
            vals = f['facts']
            if f['enc'] or len(vals) < 5 or not all(isinstance(v, str) and NUM.match(v) for v in vals.values()):
                continue
            for k2, g in self.fields.items():
                if k2[0] != key[0] or not g['enc'] or g['enc']['as'] != 'choice' or 'texts' not in g['enc'] or len(g['enc']['texts']) != 2:
                    continue
                sel = g['enc']
                part = collections.defaultdict(list)
                for n, v in vals.items():
                    part[code(self.S[n].vec, sel)].append((self.S[n].vec, v))
                if len(part) != 2:
                    continue
                for main, other in itertools.permutations(sorted(part, key=lambda c: -len(part[c]))):   # the file has one of the two units
                    es = [e for i in {j for n in vals for j in self.ch if n in self.ch[j]} for e in lines_through(part[main], i)]
                    es = [e for e in es if e['add'][0] == 0 and e['mul'] == [1, 1]]
                    if es:
                        break
                else:
                    continue
                e = min(es, key=plain)
                for name, m in (('a foot is 0.3048 m', Fraction(3048, 10000)), ('a foot is 0.3048 m', Fraction(10000, 3048))):   # public standard
                    x = dict(e, mul=[m.numerator, m.denominator], conversion=name, seen=len({v for _, v in part[other]}))
                    if all(show(code(vec, x) * m, 0) == v for vec, v in part[other]):
                        x['open'] = dict(open_factors([(code(vec, x), int(v)) for vec, v in part[other]], m), up_to=int(re.search(r'from \d+ to (\d+)', self.SV[key[0]][key[1]]['text']).group(1)))
                        f['enc'] = {'as': 'case', 'at': sel['at'], 'w': 1, 'cases': {str(main): e, str(other): x}, 'by': ': '.join(k2)}
                        self.log('  %s: depends on %s' % (key, k2))

    # -- lines of the codeplug that a drop-down shows
    def places(self, s, l):
        """list -> places of its records"""
        nd = self.lists[l]['node']
        pl = nd['item'][0].get('place')
        out = []
        for k, (vec, r) in enumerate(s.recs[l]):
            out.append(line_code(vec, pl) + 1 - pl['first'] if pl else k + 1)
        return out

    def then(self, s, l, key):
        """the lines that a list had when a field was entered, and where each of them is now (None: deleted)"""
        return self.before_edits(s, l, s.later.get(key, ()))

    def before_edits(self, s, l, edits):
        """the lines that a list had before these edits (numbers of the steps), and where each of them is now (None: deleted). The edits are undone, the last one first"""
        shown = {int(r[0]) for r in s.exp[l][1:]} if l in s.exp else None   # one record of FM and AM Air isn't shown
        cur = {p: p for p in self.places(s, l) if shown is None or p in shown}
        for nr in reversed(edits):
            q = s.edits[nr]
            if LINES.get(q[1]) != l:
                continue
            p = q[2] if q[0] != 'far' else CHANNEL_LINES - q[2]   # 'far' counts from the end of the list
            what = q[-1]
            if what in ('delete', 'x', 'Delete', 'Cut'):
                cur[p] = None
            elif what in ('v', 'Paste'):
                cur.pop(p, None)
                if l == 'Channel' and p > CHANNEL_LINES - 2:   # a line that is always there
                    cur[p] = None
            elif what == 'Insert(Paste)':   # the lines behind it moved on by one
                cur.pop(p, None)
                cur = {a - 1 if a > p and not (l == 'Channel' and a > CHANNEL_LINES - 2) else a: b for a, b in cur.items()}
            elif what in ('u', 'd'):
                o = p - 1 if what == 'u' else p + 1
                a, b = cur.pop(p, None), cur.pop(o, None)
                cur.update({k: v for k, v in ((p, b), (o, a)) if v})
        return sorted(cur.items())

    @staticmethod
    def box_texts(s, l, x):
        """what a box can show for a line of a list: its number, its name or frequency"""
        return [str(x)] + [r[1] for r in s.exp.get(l, [])[1:] if r[0] == str(x)]

    def shown_for_missing(self, key, e, where=None):
        """what the box shows when the file names a line that isn't there, from the texts of the samples that were opened again: 'first' (the first line that is there), a word, or None (never seen); and the samples"""
        what = collections.defaultdict(list)
        for n, s in self.S.items():
            t, l = s.shown.get((key[0], 1, key[1])), e['list']
            if t is None or l not in s.exp or where and s.vec[where[0]] != where[1]:   # where: another box says from which list the lines are
                continue
            c, there = int.from_bytes(s.vec[e['at']:e['at'] + e['w']], 'little'), [int(r[0]) for r in s.exp[l][1:]]
            if str(c) in e['words'] or c + 1 - e['first'] in there or not there:
                continue
            what['first' if t in self.box_texts(s, l, there[0]) else t].append(n)
        if len(what) > 1:
            self.log('  %s: %s: a line that is missing is shown in different ways: %s' % (*key, dict(what)))
        return next(iter(what.items())) if len(what) == 1 else (None, [])

    def offered(self, s, l, key, label):
        """the lines (as they are now) that a drop-down showed when the field was entered; label: (letter with which the type of the channel begins, whether the two lines for VFO are shown)"""
        lines = self.then(s, l, key)
        if not label:
            return [b for _, b in lines]
        kind, vfo = label
        if kind and self.type_changed_later(s, key):
            return None
        out = []
        H, now = s.exp['Channel'][0].index('Channel Type'), {int(r[0]): r for r in s.exp['Channel'][1:]}
        for a, b in lines:
            row = now.get(b) or s.imported.get(l, {}).get(a)
            if a > CHANNEL_LINES - 2 and (vfo != 'like the others' or not row):
                if vfo != 'never':
                    out.append(b)
            elif not kind or row and row[H].startswith(kind):
                out.append(b)
            elif not row:
                return None
        return out

    def type_changed_later(self, s, key):
        """was the type of a channel chosen in its window after this field was entered? Then it isn't known which channels were offered: only the type that it has now is"""
        at = [k for k, st in enumerate(s.steps) if st[0] == 'window' and key[0] in (WINDOWS.get(st[1]), st[2]) and st[3] == key[1] and any(e[0] == key[2] for e in st[4])]
        return bool(at) and any(st[0] == 'window' and st[1] == 'channel' and any(e[0] == 'Channel Type' for e in st[4]) for st in s.steps[at[-1] + 1:])

    def locate_line(self, key, facts, ref, vecs, ch, visited, setters):
        """the code of a line of another list: how it follows from the place of that line"""
        lead, l, tail = ref
        needs = re.findall(r'(?:Only when | and )(.+?) is (.+?)(?= and |\.?$)', self.SV.get(key[0], {}).get(key[1], {}).get('text', ''))
        facts = {n: v for n, v in facts.items() if all(not isinstance(h, str) or h == t for f, t in needs for h in [self.S[n].win.get((key[0], 1, f), t)])}   # source: the survey; for another choice of that box the drop-down offers another list
        found, w = [], self.width(l)
        labels = [(k, v) for k in (None, 'A', 'D') for v in ('never', 'like the others', 'always')] if l == 'Channel' else [None]
        by = {}   # set of lines -> sample -> line or word, where the number of choices fits
        for label in labels:
            by[label] = {}
            for n, v in facts.items():
                s = self.S[n]
                there = self.offered(s, l, (key[0], 1, key[1]), label) if label is None or 'Channel' in s.exp else None
                if there is not None and len(lead) + len(there) + len(tail) == v[2]:
                    k = v[1] - len(lead)
                    x = lead[v[1]] if k < 0 else tail[k - len(there)] if k >= len(there) else there[k]
                    t = s.shown.get((key[0], 1, key[1]))
                    by[label][n] = x if t is None or t in self.box_texts(s, l, x) else None   # an edit of the list changed what was chosen
                elif there is not None and s.later.get((key[0], 1, key[1])) and (key[0], 1, key[1]) in s.shown:
                    by[label][n] = None   # an edit of another list took lines away: a zone goes with its last member
                elif there is None and 'Channel' in s.exp and (s.edits or self.type_changed_later(s, (key[0], 1, key[1]))):
                    by[label][n] = None   # an edit took a channel away or its type was chosen later, and the type that it had isn't known: which ones were offered can't be said
        sets = [(a, None) for a in labels if len(by[a]) == len(facts)] or [(a, b) for a in labels for b in labels if len(by[a]) > len(facts) // 2 and len(set(by[a]) | set(by[b])) == len(facts)]   # one set of lines; or a second one, where the first doesn't have the right number
        for label, second in sets:
            rows = {**(by[second] if second else {}), **by[label]}
            rows = {n: x for n, x in rows.items() if x is not None}
            for i in sorted({i for i in ch if any(n in ch[i] for n in rows)}):
                for first in (0, 1, 2):
                    words, lines = {}, set()
                    for n, x in rows.items():
                        c = int.from_bytes(vecs[n][i:i + w], 'little')
                        if isinstance(x, int):
                            if c != x - 1 + first:
                                break
                            lines.add(c)
                        elif words.setdefault(str(c), x) != x:
                            break
                    else:
                        if lines and len(lines) + len(words) > 1 and not lines & set(map(int, words)) and len(set(words.values())) == len(words):
                            e = {'as': 'line', 'at': i, 'w': w, 'order': 'little', 'list': l, 'first': first, 'seen': len(lines) + len(words), 'words': words, 'lead': lead, 'tail': tail, 'shown': 1}
                            if label:
                                e.update(only=label[0], vfo=label[1], vfo_lines=[CHANNEL_LINES - 1, CHANNEL_LINES])
                            if second:
                                e['sometimes_offered'] = {'only': second[0], 'vfo': second[1], 'samples': sorted(set(rows) - set(by[label]))[:4]}
                            e['place_shown_by'] = sorted(n for n, x in rows.items() if isinstance(x, int) and (x != facts[n][1] + 1 - len(lead) or x not in self.places(self.S[n], l)[x - 1:x]))   # its place isn't its number among the lines that exist, now or when it was entered
                            found.append((e, i, w, 255))
        alone = [n for n in facts if self.base(n) in vecs and vecs[n] != vecs[self.base(n)] and len(self.S[n].touched) == 1]
        out = self.rank(found, list(facts), vecs, ch, setters, visited, alone)
        if out:
            for x in out[1:]:   # another set of lines that would explain the same choices
                if x[4] == out[0][4] and x[5]['first'] == out[0][5]['first'] and 'only' in x[5] and (x[5]['only'], x[5]['vfo']) != (out[0][5]['only'], out[0][5]['vfo']) and [x[5]['only'], x[5]['vfo']] not in out[0][5].get('or_offered', []):
                    out[0][5].setdefault('or_offered', []).append([x[5]['only'], x[5]['vfo']])
            out = [out[0]] + [x for x in out[1:] if (x[4], x[5]['first']) != (out[0][4], out[0][5]['first'])]
        return out

    def locate_table(self, facts, ref, vecs, ch, visited, setters):
        """the code of a line of a table; the drop-down shows the lines that have a number. Does the code hold the line, its number, or how many are above it?"""
        lead, w2, tail = ref
        found = {}
        for (w, f), g in self.fields.items():
            if w != w2 or not g['enc'] or g['enc']['as'] != 'number' or 'lines' not in g:
                continue
            for how in ('line', 'number', 'count'):
                rows = {}
                for k, v in facts.items():
                    vec = self.S[k[0]].vec
                    no = [code(vec, move(g['enc'], i * g['step'])) for i in range(g['lines'])]
                    there = [i for i, c in enumerate(no) if c]
                    if v[2] == len(lead) + len(there) + len(tail):   # else the table was changed after that
                        j = v[1] - len(lead)
                        rows[k] = 0 if j < 0 else there[j] + 1 if how == 'line' else no[there[j]] if how == 'number' else j + 1
                if len(rows) * 2 < len(facts) or len(set(rows.values())) < 2:
                    continue
                for i in sorted({i for i in ch if any(k in ch[i] for k in rows)}):
                    if all(vecs[k][i] == c for k, c in rows.items()):
                        found.setdefault((i, f), []).append((how, len(set(rows.values()))))
        found = [({'as': 'table_line', 'at': i, 'w': 1, 'table': w2, 'shown': f, 'lead': lead, 'means': [h for h, _ in hs], 'seen': hs[0][1]}, i, 1, 255) for (i, f), hs in found.items()]
        return self.rank(found, list(facts), vecs, ch, setters, visited, [])

    def width(self, l):
        """bytes that the number of a line of this list needs"""
        if not hasattr(self, 'far'):
            self.far = {}
        if l not in self.far:
            self.far[l] = max((max(self.places(s, l), default=0) for s in self.S.values()), default=0)
        return 1 if self.far[l] <= 256 else 2 if self.far[l] <= 65536 else 3


# ---------------------------------------------------------------- the value of a field, as an encoding says

class Unknown(Exception):
    """the samples don't tell what the CPS shows for this"""


class Record:
    """fixed bytes, texts and members of one record (or of the whole file), and the lines of the other lists"""
    __slots__ = ('vec', 'tree', 'place', 'lines', 'own')

    def __init__(self, vec, tree, place, lines, own):
        self.vec, self.tree, self.place, self.lines, self.own = vec, tree, place, lines, own   # own: place -> Record of the same list


def open_factors(pairs, exact):
    """Whole numbers that are others times a known factor, rounded: which factors give all of them? A program can multiply by the factor or divide by its inverse, and have either with all its decimals, or cut off or rounded to fewer: the smallest and the largest of these that the pairs allow. And how is a half rounded? Both ways are left if no pair has one"""
    pairs = [(a, b) for a, b in pairs if a]
    low, high = max((b - Fraction(1, 2)) / a for a, b in pairs), min((b + Fraction(1, 2)) / a for a, b in pairs)
    short = lambda x: [Fraction(int(x * 10**k + up), 10**k) for k in range(13) for up in (0, Fraction(1, 2))]
    fits = [x for x in [exact] + short(exact) + [1 / y for y in short(1 / exact) if y] if low < x < high]
    if exact not in fits:
        raise SystemExit('the samples don\'t fit the factor %s' % float(exact))
    halves = {b > a * exact for a, b in pairs if (a * exact) % 1 == Fraction(1, 2)}
    pair = lambda x: [x.numerator, x.denominator]
    return {'from': pair(min(fits)), 'to': pair(max(fits)), 'samples_allow': [show(low, 7), show(high, 7)], 'half': [w for w, up in (('up', True), ('down', False)) if up in halves or not halves]}


def possible(c, u):
    """the whole numbers that can be shown for c with what open_factors() left"""
    return {int(x + Fraction(1, 2)) if w == 'up' else -int(-(x - Fraction(1, 2)) // 1) for k in ('from', 'to') for x in [c * Fraction(*u[k])] for w in u['half']}


def value(e, r, file=None):
    a = e['as']
    if a == 'place':
        return str(r.place)
    if a == 'const':
        return e['text']
    if a == 'text':
        t = r.tree[e['node'][0]]
        t = (t or {}).get(e['node'][1], b'') if len(e['node']) > 1 and e['node'][1] else t
        t = t.decode('cp1252', 'replace')
        for x, y in e.get('letters', {}).items():
            t = t.replace(x, y)
        return t
    if a == 'packed':
        return r.tree[e['node']][e['k']].decode('cp1252', 'replace')
    if a in ('table', 'tick', 'choice'):
        c = code(r.vec, e)
        if 'from' in e and c >= e['from'][0]:
            return e['from'][1]
        if str(c) in e.get('untouched', {}):
            return e['texts'][e['untouched'][str(c)]]
        if a == 'tick' and str(c) in e.get('untouched', {}):
            return e['untouched'][str(c)]
        if a == 'tick':
            return c == e['on'] if c in (e['on'], e['off']) else None
        if a == 'table':
            if str(c) not in e['codes']:
                raise Unknown('code %d' % c)
            return e['codes'][str(c)]
        if 'first' in e:
            i = c // (e.get('mask', 255) & -e.get('mask', 255)) - e['first']
        else:
            i = e['codes'].get(str(c))
        if i is None or not 0 <= i < len(e['texts']):
            raise Unknown('code %d' % c)
        return e['texts'][i]
    if a == 'number':
        c = code(r.vec, e)
        if str(c) in e.get('words', {}):
            return e['words'][str(c)]
        v = c * Fraction(*e['mul']) + Fraction(*e['add'])
        if file is not None and 'other_unit' in e and code(file, e['other_unit']['if']) == e['other_unit']['if']['code']:
            v *= Fraction(*e['other_unit']['mul'])
        t = show(figures(v, e['figures']) if 'figures' in e else v, e['decimals'])
        return e.get('before', '') + '0' * (e.get('pad', 0) - len(t.split('.')[0])) + t + e.get('behind', '')
    if a == 'units':
        v = code(r.vec, e) * Fraction(*e['mul']) + Fraction(*e['add'])
        behind, one, dec = e['small'] if v < e['below'] else e['large']
        return show(v / one, dec) + behind
    if a == 'by_place':
        if r.place == 1:
            return value(e['first_line'], r)
        if 1 in r.own and value(e['first_line'], r.own[1]) not in e['settled_for']:
            raise Unknown('no sample has something in this column in line 1 and in another line')
        return value(e['other_lines'], r)
    if a == 'by_line':
        v = r.tree['line']
        k = -1 if v is None else v.find(0)
        if e.get('until_zero'):
            return (v or b'')[:None if k < 0 else k].decode('cp1252', 'replace')
        return (bytes(e['w']) if v is None else v if k < 0 else v[:k + 1].ljust(e['w'], b' ')).decode('cp1252', 'replace')
    if a == 'line_of':
        line = r.lines(e['list']).get(e['line'])
        if not all(line or ['']) and e['missing'] is None:
            raise Unknown('line %d of %s is missing' % (e['line'], e['list']))
        return line[e['column']] if all(line or ['']) else e['missing']
    if a == 'of_line':
        t = value(e['enc'], r.own[e['line']]) if e['line'] in r.own else e['missing']
        return t[:r.vec[e['letters']]] if 'letters' in e else t
    if a == 'octal' or a == 'hex':
        c = code(r.vec, e)
        for d, t in sorted(((int(d), t) for d, t in e['behind'].items()), reverse=True):
            if c >= d:
                return e['before'] + ('%0*o' if a == 'octal' else '%0*X') % (e['figures'], c - d) + t
        raise Unknown('code %d' % c)
    if a == 'chars':
        v = r.vec[e['at']:e['at'] + e['w']]
        if e['side'] == 'last':
            n = r.vec[e['at'] + e['count']]
            v = v[len(v) - n:] if n <= len(v) else v
        v = v.rstrip(bytes([e['fill']])) if e['side'] == 'behind' else v
        return v.decode('cp1252', 'replace')
    if a == 'parts':
        return e['between'].join('%0*d' % (e['pad'], x) for x in r.vec[e['at']:e['at'] + e['w']])
    if a == 'degrees':
        return show(degrees(r.vec, e['at']), e['decimals'])
    if a == 'sum':
        s = value(e['sign'], r)
        v = Fraction(value(e['of'], r))
        return show(v if s == '0' else v + Fraction(value(e['plus'], r)) * (1 if s == '+' else -1), e['decimals'])
    if a == 'case':
        c = code(r.vec, e)
        if str(c) not in e['cases']:
            raise Unknown('code %d' % c)
        return value(e['cases'][str(c)], r)
    if a == 'ref':
        c = code(r.vec, e)
        if str(c) in e['words']:
            return e['words'][str(c)]
        line = r.lines(e['list']).get(c + 1 - e['first'])
        if line is None:
            if e['missing'] is None:
                raise Unknown('line %d of %s is missing' % (c + 1 - e['first'], e['list']))
            return e['missing']
        return line[e['column']]
    if a == 'refs':
        v = r.tree[e['node']]
        L = r.lines(e['list'])
        out = []
        for k in range(e['off'], len(v), e['step']):
            line = L.get(int.from_bytes(v[k:k + e['w']], e['order']) + 1 - e['first'])
            if line is None:
                if e['missing'] is None:
                    raise Unknown('a member is missing in ' + e['list'])
                out.append(e['missing'])
            else:
                out.append(line[e['column']])
        return e['between'].join(out)
    if a == 'listed':
        v = value(e['is'], r)
        return e['listed'] if v == e['when'] and value(e['key'], r) in {x[e['column']] for x in r.lines(e['list']).values()} else v
    if a == 'same_line':
        line = r.lines(e['list']).get(r.place)
        if not line and not e['other']:
            raise Unknown('not in the file')
        return line[e['column']] if line else value(e['other'], r)
    if a == 'table_line':
        i = e['codes'].get(str(code(r.vec, e)))
        if i is None:
            raise Unknown('code')
        return i
    raise ValueError(a)


def holds(e, rows):
    try:
        return all(value(e, r) == t for r, t in rows)
    except (Unknown, IndexError):
        return False


# ---------------------------------------------------------------- step 2b: columns of the exports

class Columns:
    def __init__(self, fl, log):
        self.fl, self.S, self.log = fl, fl.S, log
        self.maps, self.paired, self.line_bits = {}, {}, None
        self.columns = {}   # list -> column -> encoding
        self.notes = {}
        self.others = {}
        self.always, self.hiddens = {}, {}   # lines that the export shows without a record, and records that it doesn't show
        self.deep = 1

    def lines_of(self, s):
        """list -> place -> line, from the exports of this sample. A list without export: its records, the first bytes as a number"""
        def f(l):
            R = s.exp.get(l)
            if R is None:
                if l in s.recs and (s.name, l) not in self.maps:
                    self.maps[s.name, l] = {k + 1: [str(k + 1), str(int.from_bytes(v[:4], 'little') + 1)] for k, (v, _) in enumerate(s.recs[l])}
                return self.maps.get((s.name, l), {})
            k = id(R)
            if k not in self.maps:
                self.maps[k] = {int(r[0]): r for r in R[1:]}
            return self.maps[k]
        return f

    def pairs(self, l):
        """records of a list with their lines in the export, equal ones once. The lists of contacts can be very long, but no field of a window adds to their records: they are brought together once"""
        L = self.fl.lists[l]
        if l in self.paired:
            out, self.extra, self.hidden = self.paired[l]
            return out
        out, seen = [], set()
        self.extra, self.hidden = {}, set()
        if L['packed']:
            self.number_of_block(l, L)
        for s in self.S.values():
            if l not in s.exp:
                continue
            get = self.lines_of(s)
            rows = dict(get(l))
            own = {}
            for p, (vec, tree) in zip(self.fl.places(s, l), s.recs[l]):
                own[p] = Record(vec, tree, p, get, own)
            for p, (vec, tree) in zip(self.fl.places(s, l), s.recs[l]):
                row = rows.pop(p, None)
                if row is None:
                    self.hidden.add((s.name, p))
                    continue
                if len(own) > 2000:   # equal records in two such lists are rare; to remember all of them only takes room
                    out.append((own[p], row))
                    continue
                k = (vec, tuple(tuple(v) if isinstance(v, list) else v for v in tree.values()), tuple(row), s.ctx)
                if k not in seen:
                    seen.add(k)
                    out.append((own[p], row))
            for p, row in rows.items():
                self.extra.setdefault(p, {}).setdefault(tuple(row), []).append(s.name)
        if L['packed']:
            self.paired[l] = out, self.extra, self.hidden
        return out

    def number_of_block(self, l, L):
        """a block has no count: which bytes hold the number of the line? Records and lines are brought together by their texts"""
        node = L['packed'][0]['id']
        pts = []
        for s in sorted(self.S.values(), key=lambda s: (-len(s.exp.get(l, ())), s.name)):
            if l in s.exp and len(s.exp[l]) > 1:
                rows = s.exp[l][1:]
                rows = rows[::max(1, len(rows) // 300)]
                by, having = collections.defaultdict(list), collections.defaultdict(list)
                for vec, tree in s.recs[l]:
                    by[frozenset(x.decode('cp1252', 'replace') for x in tree[node] if x)].append(vec)
                for t in by:   # by one of its texts a record is found quickly
                    if t:
                        having[min(t)].append(t)
                for r in rows:
                    cells = set(r)
                    k = [by[t] for c in cells for t in having.get(c, ()) if t <= cells]
                    if len(k) == 1 and len(k[0]) == 1:
                        pts.append((k[0][0], r[0]))
            if len(pts) > 3000:
                break
        far = max((v for s in self.S.values() for v in s.exp.get(l, [()])[1:]), key=lambda v: int(v[0]))
        es = [e for i in range(len(pts[0][0])) for e in lines_through(pts, i)]
        es = [e for e in es if e['mul'] == [1, 1]]
        if es:
            e = min(es, key=plain)
            pl = {'w': e['w'], 'first': 1 - e['add'][0], 'at': e['at']}
        else:   # not in whole bytes
            pl = split_number(pts)
            if not pl:
                raise SystemExit('%s: no number of the line' % l)
        L['node']['item'][0]['place'] = pl
        if 'more' in pl:
            self.fl.split[l] = self.where_split(l, pl)
        self.log('  %s: the number of the line is at byte %d of the record (%d bytes%s), %d different ones seen up to %s, the highest line of an export is %s' % (l, pl['at'], pl['w'], ' and bits %02x of byte %d' % (pl['more']['mask'], pl['more']['at']) if 'more' in pl else '', len({t for _, t in pts}), max(int(t) for _, t in pts), far[0]))
        for s in self.S.values():   # the lines that weren't looked at above
            if l in s.exp and sorted(self.fl.places(s, l)) != sorted(int(r[0]) for r in s.exp[l][1:]):
                raise SystemExit('%s: the numbers of the lines in %s aren\'t those of the export' % (l, s.name))

    def where_split(self, l, pl):
        """the evidence for a number whose highest bits stand elsewhere: from which line on are they used, which samples show it, and how near do the others come?"""
        m, first, with_, without = pl['more']['mask'], None, [], (0, None)
        for s in self.S.values():
            v = sorted((line_code(vec, pl) + 1 - pl['first'], bool(vec[pl['more']['at']] & m)) for vec, _ in s.recs[l])
            used = [p for p, x in v if x]
            if used:
                with_.append({'sample': s.name, 'lines': len(v), 'last_without': max((p for p, x in v if not x), default=None), 'first_with': used[0], 'highest': v[-1][0]})
            elif v:
                without = max(without, (v[-1][0], s.name))
        low = max(x['last_without'] for x in with_ if x['last_without'])
        first = min(x['first_with'] for x in with_)
        if low >= first:
            raise SystemExit('%s: the highest bits of the number are used in line %d and not in line %d' % (l, first, low))
        return {'last_line_without': low, 'first_line_with': first, 'samples': sorted(with_, key=lambda x: x['highest']), 'highest_line_of_the_other_samples': {'line': without[0], 'sample': without[1]}}

    def run(self):
        ids = {}
        for s in self.S.values():   # the exports that belong together
            s.ctx = ids.setdefault(tuple(sorted((l, id(r)) for l, r in s.exp.items())), len(ids))
        order = [l for l in self.fl.lists if any(l in s.exp for s in self.S.values())]
        for l in self.fl.lists:
            self.number_of_line(l)
        for l in order:
            self.solve_list(l)

    def link(self, w, f, l, facts, recs):
        """which column of the export shows this field of the window? The name proposes, the values decide. Where the export of the same sample says something else than the record of the entry, the export counts (rule of the plan)"""
        if l not in self.columns:
            return None, {}
        plainly = lambda x: re.sub(r'[^a-z0-9]', '', re.sub(r'[\[(].*$', '', x).lower())
        best = []
        ref = phrase((self.fl.SV.get(w, {}).get(f) or {}).get('text', ''), {v[2] for v in facts.values() if isinstance(v, tuple)})[1]
        for c, x in enumerate(self.columns[l]):
            if not x['enc'] or c == 0 or x['enc']['as'] == 'const':
                continue
            pairs, whole = [], {}
            for (n, row), v in facts.items():
                line = self.lines_of(self.S[n])(l).get(row)
                if line:
                    pairs.append(((n, row), v, line[c]))
                    whole[n, row] = line
            if not pairs:
                continue
            named = plainly(x['name']) == plainly(f)
            nameless = not plainly(x['name']) and bool(ref and ref[1] == 'members')   # a column without a name isn't one of another name; and which of its members a line has isn't met by chance
            if ref and ref[1] == 'members':
                m = next(k for k, y in enumerate(self.columns[l]) if y['enc'] and y['enc']['as'] == 'refs')
                want = {}
                for k, v, t in pairs:
                    M = ref[0] + self.lines_of(self.S[k[0]])(l)[k[1]][m].split('|') + ref[2]
                    want[k] = M[v[1]] if isinstance(v, tuple) and v[1] < len(M) else v
                odd = {k: (facts[k], t) for k, _, t in pairs if t != want[k]}
                good = len({t for k, _, t in pairs if k not in odd}) > 1
            elif all(isinstance(v, str) for _, v, _ in pairs) and len({v for _, v, _ in pairs} & {t for _, _, t in pairs}) > 1:
                odd = {k: (v, t) for k, v, t in pairs if v != t}
                good = True
            elif named:
                by = collections.defaultdict(collections.Counter)
                for _, v, t in pairs:
                    by[v][t] += 1
                usual = {v: c2.most_common(1)[0][0] for v, c2 in by.items()}
                if not any(isinstance(v, tuple) for v in by):   # different values can't be the same text
                    back = collections.defaultdict(list)
                    for v, t in usual.items():
                        back[t].append(v)
                    order = (self.fl.SV.get(w, {}).get(f) or {}).get('list')
                    for t, vs in back.items():
                        for v in vs:
                            if len(vs) > 1 and v != t:
                                usual[v] = None
                    good = len({t for t in usual.values() if t}) >= min(2, len(by))
                else:
                    good = len(set(usual.values())) > 1
                odd = {k: (v, t) for k, v, t in pairs if t != usual[v]}
                if ref and ref[1] in self.fl.lists and any(isinstance(v, tuple) for v in by):   # the choices are the lines of another list: which one was taken is told by the lines that this sample has there
                    there = {}
                    for q, v, t in pairs:
                        n = q[0]
                        if n not in there:
                            X = self.lines_of(self.S[n])(ref[1])
                            there[n] = list(ref[0]) + [X[k][1] for k in sorted(X)] + list(ref[2])
                    named_by = lambda q, v: (there[q[0]][v[1]] if v[1] < len(there[q[0]]) else None) if isinstance(v, tuple) else v
                    by_line = {q: (v, t) for q, v, t in pairs if t != named_by(q, v)}
                    if len(by_line) < len(odd):
                        odd, good = by_line, len({t for q, _, t in pairs if q not in by_line}) > 1
            else:
                continue
            most = 0.4 if named and len({(v, t) for v, t in odd.values()}) == 1 else 0.2   # one kind of difference: the CPS didn't take that choice
            why = self.explained(l, c, pairs, odd, whole) if named else None
            if odd and not named and not nameless:   # a column of another name, and not all values agree: settings with two choices do that by chance, if there are few samples
                continue
            if good and (len(odd) <= most * len(pairs) + 1 and len(odd) < len(pairs) or why and len(odd) <= 0.4 * len(pairs) and len(odd) - why[0] <= 0.05 * len(pairs)):
                best.append((len(odd), not named, c, odd))
                if why and len(odd) > most * len(pairs) + 1:
                    self.log('  %s: %s: %d of %d entries of the records say something else than the export; %d of them were made where the column "%s" says %s, and there each such choice came out as the same other one' % (w, f, len(odd), len(pairs), why[0], self.columns[l][why[1]]['name'], ', '.join('`%s`' % y for y in why[2])))
        if not best:
            return None, {}
        best.sort(key=lambda x: x[:3])
        return best[0][2], best[0][3]

    def explained(self, l, c, pairs, odd, whole):
        """is there another column that tells the entries apart that came out as something else than the record says? For each choice and each text of that column the result has to be the same one, but for one in ten: (how many are explained, which column, its texts)"""
        best = None
        for k, y in enumerate(self.columns[l]):
            if k in (0, c) or not y['enc'] or not odd:
                continue
            if len({line[k] for line in whole.values()}) > 8:
                continue
            by = collections.defaultdict(collections.Counter)
            for q, v, t in pairs:
                by[v, whole[q][k]][t] += 1
            sure = {q for q, z in by.items() if sum(z.values()) > 1 and z.most_common(1)[0][1] >= 0.9 * sum(z.values())}
            hit = [q for q, v, t in pairs if q in odd and (v, whole[q][k]) in sure and by[v, whole[q][k]].most_common(1)[0][0] == t]
            if hit and (best is None or len(hit) > best[0]):
                best = (len(hit), k, sorted({whole[q][k] for q in hit}))
        return best

    # -- exports with a fixed number of lines: their values stand at fixed places of the file
    def without_record(self, l, c):
        out, seen = [], set()
        for s in self.S.values():
            if l in s.exp and s.recs[l] or l not in s.exp or s.ctx in seen:
                continue
            seen.add(s.ctx)
            f = self.lines_of(s)
            out += [(Record(None, {}, int(r[0]), f, {}), r[c]) for r in s.exp[l][1:]]
        return out

    def first_line_only(self, rows, l, c):
        """the export does something for line 1 that it doesn't do for the other lines"""
        a, b = [x for x in rows if x[0].place == 1], [x for x in rows if x[0].place != 1]
        if len({t for _, t in a}) < 3 or not b:
            return []
        self.deep = 1
        x, y = self.solve(a, l, c, 0), self.solve(b, l, c, 0)
        if not x or not y:
            return []
        e = {'as': 'by_place', 'first_line': x[0], 'other_lines': y[0], 'seen': len({t for _, t in rows})}
        # what other lines show while line 1 shows something: is there a sample?
        plain_ones = {t for r, t in b}
        e['settled_for'] = sorted({value(x[0], r.own[1]) for r, _ in b if 1 in r.own} | plain_ones)
        return [e]

    def fixed(self):
        """list -> column -> {'enc': encoding for line 1, 'step': bytes from line to line}"""
        self.tables_at = {}
        exports = {l for s in self.S.values() for l in s.exp}
        for l in sorted(exports - set(self.fl.lists)):
            some = [s for s in self.S.values() if len(s.exp.get(l, ())) > 1]
            if not some:
                self.log('  %s: every export is empty' % l)
                continue
            H = some[0].exp[l][0]
            facts, shape, numbered = {}, [], None   # (name, line) -> sample -> text
            for c in range(max(map(len, some[0].exp[l]))):
                name = H[c].strip() if c < len(H) else ''
                m = re.match(r'^(.*?)(\d+)$', name) if len(some[0].exp[l]) == 2 else None   # one line with numbered columns: Call Sign1, Call Sign2 ... are lines of a table too
                if len(some[0].exp[l]) > 2 and c == 0 and all(r[0] == str(k + 1) for k, r in enumerate(some[0].exp[l][1:])):
                    numbered = name
                    continue
                key = m.group(1) + '#' if m else name
                shape.append((name, key, int(m.group(2)) if m else None))
                for s in some:
                    for k, r in enumerate(s.exp[l][1:]):
                        facts.setdefault((key, int(m.group(2)) if m else k + 1), {})[s.name] = r[c]
            out = {}
            for key in dict.fromkeys(k for _, k, _ in shape):
                out[key] = self.regular({line: f for (k, line), f in facts.items() if k == key}, l, key)
            self.tables_at[l] = {'shape': shape, 'fields': out, 'numbered': numbered, 'lines': len(some[0].exp[l]) - 1}

    def regular(self, by_line, l, key):
        """the same encoding for all lines, at places with one distance"""
        first = min(by_line)
        texts = {t for f in by_line.values() for t in f.values()}
        if len(texts) == 1:
            self.log('  %s %s: always %r' % (l, key, texts.copy().pop()))
            return {'enc': {'as': 'const', 'text': texts.pop(), 'seen': len(by_line)}, 'step': 0, 'first': first, 'lines': len(by_line), 'values': 1}
        for line, f in by_line.items():   # rare texts first: a wrong place then falls out at once
            n = collections.Counter(f.values())
            by_line[line] = dict(sorted(f.items(), key=lambda x: (n[x[1]], x[0])))
        found = {}
        vary = [line for line, f in sorted(by_line.items()) if len(set(f.values())) > 1]
        for line in {vary[0], vary[-1]}:
            found[line] = self.place_of(by_line[line])
        order = sorted(by_line, key=lambda k: (k not in found, k not in vary, k))
        # the distance: from the lines that could be found
        best = []
        two = [min(found), max(found)]
        for line, es in [(k, found[k]) for k in two[:1]]:
            for e in es:
                steps = {0} if len(by_line) == 1 else {(e2['at'] - e['at']) // (n2 - line) for n2, x in [(k, found[k]) for k in two[1:]] if n2 != line for e2 in x if (e2['at'] - e['at']) % (n2 - line) == 0 and e2['at'] > e['at']} if e['as'] != 'text' else set()
                for d in steps:
                    base = move(e, -(line - first) * d)
                    if e['as'] != 'text' and low(base) < 0:
                        continue
                    if all(self.fits(move(base, (k - first) * d), by_line[k]) for k in order):
                        best.append((d, e.get('at'), base))
        if not best:
            self.log('  %s %s: NOT FOUND %s' % (l, key, {k: [brief(e) for e in es][:3] for k, es in found.items()}))
            return {'enc': None, 'step': 0, 'first': first, 'lines': len(by_line), 'values': len(texts)}
        uniq = []
        for d, _, e in best:
            if not any((d, e.get('at')) == (d2, e2.get('at')) for d2, e2 in uniq):
                uniq.append((d, e))
        d, e = min(uniq, key=lambda x: (-x[1].get('seen', 0), plain(x[1]) if x[1]['as'] == 'number' else (True, False, 1, False), x[1].get('at', 0)))
        uniq = [x for x in uniq if x[1]['as'] == e['as'] and (e['as'] != 'number' or plain(x[1]) == plain(e))]
        # all lines together show more values than one
        rows = [(Record(self.S[n].vec, None, None, None, None), k, t) for k, f in by_line.items() for n, t in f.items()]
        if 'codes' in e:
            for r, k, t in rows:
                e['codes'].setdefault(str(code(r.vec, move(e, (k - first) * d))), t)
            e['codes'] = dict(sorted(e['codes'].items(), key=lambda x: int(x[0])))
            if e['as'] == 'table' and 'mask' not in e and e.get('w', 1) == 1 and len(e['codes']) > 3 and all(t == chr(int(c)) for c, t in e['codes'].items()):   # not a table: each code is the letter that is shown
                e = {'as': 'chars', 'at': e['at'], 'w': 1, 'fill': 0, 'side': 'behind', 'seen': len(e['codes']), **({'tab': True} if '9' in e['codes'] else {})}
        self.log('  %s %s: %s%s, %d different values%s' % (l, key, brief(e), ', next line %d bytes on' % d if d else '', len(texts), '; also ' + ' / '.join(brief(x) + ' step %d' % y for y, x in uniq if x is not e)[:200] if len(uniq) > 1 else ''))
        return {'enc': e, 'step': d, 'first': first, 'lines': len(by_line), 'values': len(texts)}

    def fits(self, e, facts):
        try:
            seen, a, z = {}, *((low(e), high(e)) if e['as'] != 'text' else (0, 0))
            for n, t in facts.items():
                v = self.S[n].vec
                if e['as'] == 'text':
                    if value(e, Record(v, self.S[n].tree, None, None, None)) != t:
                        return False
                    continue
                k = (v[a:z], t)
                if k not in seen:
                    seen[k] = 'codes' in e and str(code(v, e)) not in e['codes'] or value(e, Record(v, None, None, None, None)) == t
            return all(seen.values())
        except (Unknown, IndexError):
            return False

    def place_of(self, facts):
        """facts: sample -> text. Encodings whose bytes change in all samples where the text isn't the usual one"""
        fl = self.fl
        usual = {}
        for b in {self.S[n].base for n in facts}:
            usual[b] = collections.Counter(t for n, t in facts.items() if self.S[n].base == b).most_common(1)[0][0]
        odd = {n for n, t in facts.items() if usual[self.S[n].base] != t}
        if not odd:
            return []
        for node in fl.top_texts.values():
            e = {'as': 'text', 'node': list(node)}
            if self.fits(e, facts):
                return [e]
        near = [i for i in fl.ch if len(fl.ch[i] & odd) * 4 >= len(odd)]
        cand = sorted({i - k for i in near for k in range(4) if i >= k})
        by, some = collections.Counter(), []
        for n in sorted(odd) + sorted(set(facts) - odd):
            by[facts[n]] += 1
            if by[facts[n]] <= 3 or n in odd and len(some) < 100:
                some.append((Record(self.S[n].vec, None, None, None, None), facts[n]))
        out = []
        for i in cand:
            for w in (1, 2, 3, 4, 6):
                cover = set().union(*(fl.ch.get(j, set()) for j in range(i, i + w)))
                if odd <= cover:
                    break
            else:
                continue
            part = [(Record(r.vec[i:i + 6], None, None, None, None), t) for r, t in some]
            es = [e for e in self.tables(part) if e['at'] == 0] if len({t for _, t in part}) < 300 else []
            ns = self.numbers(part, 1)
            if ns and (not es or ns[0]['as'] != 'number' or not ns[0]['add'][0]):
                es = ns
            for e in es:
                e = move(e, i)
                if self.fits(e, facts):
                    out.append(e)
        if any(e['as'] == 'chars' and e['w'] > 1 for e in out):
            return [e for e in out if e['as'] == 'chars']
        few = min((e['w'] for e in out), default=0)
        return [e for e in out if e['w'] == few or e['as'] == 'number'] or out


    # -- tables that no export tells about, and windows that show one line of a fixed table
    def take_over(self):
        """tables of codes that the samples show only in part, completed where another place has the same table: marked, and no more than likely"""
        lists = [(k, x['enc']) for k, x in self.fl.fields.items() if x['enc'] and x['enc']['as'] == 'choice' and x['enc'].get('texts') and not x.get('list')]
        for l, C in self.columns.items():
            for k, c in enumerate(C):
                e = c['enc']
                if not e or e['as'] == 'listed':
                    e = e and e['is']
                if not e or e['as'] != 'table':
                    continue
                have, more, why = e['codes'], {}, None
                # a list of choices of a window with the same words for the same codes
                found = [({str(i + x['first']): t for i, t in enumerate(x['texts'])}, key) for key, x in lists if 'first' in x and 'mask' not in x]
                found = [(a, key) for a, key in found if len(have) > 2 and len(a) > len(have) and all(a.get(q) == t for q, t in have.items()) and len(set(have.values()) - {'Off', 'On'}) > 2]
                if found and all(a == found[0][0] for a, _ in found) and 'mask' not in e:
                    more, why = found[0][0], 'the codes of ' + ', '.join(': '.join(key) for _, key in found)
                # the column of the same name in another list
                for l2, D in self.columns.items():
                    for d in D:
                        x = d['enc']
                        if l2 != l and d['name'] == c['name'] and x and x['as'] == 'table' and x['at'] == e['at'] and len(x['codes']) > len(have) and all(x['codes'].get(q) == t for q, t in have.items()):
                            wide = dict(e, mask=x.get('mask', 255), codes=x['codes'])
                            if holds(wide, [(r, row[k]) for r, row in self.pairs(l)]):
                                e['mask'], more, why = x.get('mask', 255), x['codes'], 'the same column of ' + l2
                # the lines that the export has without a record: does the code of line n count n?
                back = {t: int(q) for q, t in have.items()}
                usual = {p: next(iter(rows))[k] for p, rows in self.always[l].items() if len({r[k] for r in rows}) == 1}
                for p, t in sorted(usual.items()):
                    if t not in back and p > 5 and all(back.get(usual.get(q)) == q for q in range(1, p)) and str(p) not in have:
                        more, why = dict(have, **{str(p): t}), 'the usual text of line %d, since the codes of the lines before it count the lines' % p
                if more:
                    e['taken_over'], e['taken_from'] = sorted(set(more) - set(have), key=int), why
                    e['codes'] = dict(sorted(more.items(), key=lambda x: int(x[0])))
                    self.log('  %s %s: codes %s taken over: %s' % (l, c['name'], ', '.join(e['taken_over']), why))

    def window_tables(self):
        fl = self.fl
        facts = collections.defaultdict(lambda: collections.defaultdict(dict))
        for n, s in self.S.items():
            for (w, row, f), v in s.win.items():
                if w in fl.lines and w not in LINES:
                    facts[w][f].setdefault(row, {})[n] = v
        for w, F in sorted(facts.items()):
            if w in EXPORT_OF:
                self.of_export(w, F)
                continue
            got = {}
            for f, by_line in sorted(F.items()):
                got[f] = self.keys(by_line) if (w, f) in TYPED else self.ids(by_line)
            # the distance from line to line has to be the same for all fields of the window
            steps = collections.Counter(d for x in got.values() for d in {d for d, _ in x})
            d = max(steps, key=lambda d: (steps[d], -d)) if steps else None
            for f, x in got.items():
                e = [e for d2, e in x if d2 == d]
                e = min(e, key=lambda e: e['at']) if e else None
                fl.fields[w, f] = {'enc': e, 'step': d, 'first': 1, 'facts': {(n, k): v for k, y in F[f].items() for n, v in y.items()}, 'strays': ([], []), 'also': [], 'table': w}
                self.log('  %s %s: %s, next line %s bytes on' % (w, f, brief(e), d))
            if steps and all(d in {d2 for d2, _ in x} for x in got.values()):
                self.count_lines(w, d, min(low(fl.fields[w, f]['enc']) for f in F))

    def count_lines(self, w, d, at):
        """how many lines? As long as in every file what stands there looks like a line: either as in a new codeplug, or with a number"""
        b = [s.vec for s in self.S.values() if s.name.startswith('baseline')]
        empty = b[0][at + 9 * d:at + 10 * d]
        n = 0
        while at + (n + 1) * d <= len(b[0]) and any(v[at + n * d:at + (n + 1) * d] == empty for v in b):
            n += 1
        for f, x in self.fl.fields.items():
            if f[0] == w:
                x['lines'], x['empty'] = n, empty.hex()
        self.log('  %s: %d lines of %d bytes; an unused one is %s' % (w, n, d, empty.hex()[:24] + ('...' if d > 12 else '')))

    def ids(self, by_line):
        """whole numbers: (distance, encoding for line 1)"""
        out = []
        words = [(k, n, t) for k, f in by_line.items() for n, t in f.items() if not t.isdigit()]
        if words:   # a word among the numbers, as `Off`: it has to be one code that no number has
            by_line = {k: {n: t for n, t in f.items() if t.isdigit()} for k, f in by_line.items()}
            by_line = {k: f for k, f in by_line.items() if f}
            out, codes = self.ids(by_line), {}
            for d, e in out:
                for k, n, t in words:
                    codes.setdefault((d, e['at']), {}).setdefault(t, set()).add(self.S[n].vec[e['at'] + (k - 1) * d])
            numbers = {t for f in by_line.values() for t in f.values()}
            return [(d, dict(e, words={str(next(iter(c))): t for t, c in codes[d, e['at']].items()})) for d, e in out if all(len(c) == 1 and str(next(iter(c))) not in numbers for c in codes[d, e['at']].values())]
        vary = [k for k, f in by_line.items() if len(set(f.values())) > 1][:1]
        for k in vary:
            for i in sorted({i for n in by_line[k] for i in self.fl.ch if n in self.fl.ch[i]}):
                e = {'as': 'number', 'at': i, 'w': 1, 'order': 'little', 'mul': [1, 1], 'add': [0, 1], 'decimals': 0, 'seen': len({t for f in by_line.values() for t in f.values()})}
                if self.fits(e, by_line[k]):
                    out += [(d, move(e, -(k - 1) * d)) for d in range(1, 129) if all(self.fits(move(e, (j - k) * d), f) for j, f in by_line.items())]
        return out

    def keys(self, by_line):
        """letters, filled up with zeros on the left; perhaps their number is kept too"""
        out = []
        wide = max(len(t) for f in by_line.values() for t in f.values())
        for k, f in by_line.items():
            for i in sorted({i - j for n in f for i in self.fl.ch if n in self.fl.ch[i] for j in range(wide) if i >= j}):
                if not all(self.S[n].vec[i:i + wide] == t.encode().rjust(wide, b'0') for n, t in f.items()):
                    continue
                e = {'as': 'chars', 'at': i, 'w': wide, 'fill': 48, 'side': 'filled', 'seen': len({t for f in by_line.values() for t in f.values()})}
                for d in range(1, 129):
                    if all(self.S[n].vec[i + (m - k) * d:i + (m - k) * d + wide] == t.encode().rjust(wide, b'0') for m, g in by_line.items() for n, t in g.items()) and len(by_line) > 1:
                        base = move(e, -(k - 1) * d)
                        for j in list(range(-8, 0)) + list(range(wide, wide + 8)):   # a byte that holds the number of letters
                            if len({len(t) for g in by_line.values() for t in g.values()}) > 1 and all(self.S[n].vec[i + j + (m - k) * d] == len(t) for m, g in by_line.items() for n, t in g.items()):
                                base = dict(base, side='last', count=j)
                        out.append((d, base))
            if out:
                break
        return out

    def of_export(self, w, F):
        """the window shows a line of a table that is exported: find the column by the bytes"""
        l = EXPORT_OF[w]
        T = self.tables_at[l]
        for f, by_line in sorted(F.items()):
            e, best = None, None
            d = self.fl.SV.get(w, {}).get(f) or {}
            rows = {(n, k): v for k, g in by_line.items() for n, v in g.items()}
            ref, most = PHRASES.get(re.sub(r'^.*: |\.( Only .*)?$', '', d.get('text', ''))), max((v[2] for v in rows.values() if isinstance(v, tuple)), default=0)
            if ref:   # a drop-down that shows a few rows of a longer list: the record counted the rows, and the number is that of a row
                part = {k for k, v in rows.items() if isinstance(v, tuple) and v[2] == most < len(ref[0]) + len(self.lines_of(self.S[k[0]])(ref[1])) + len(ref[2])}
                if part:
                    self.log('  %s %s: %d records count the %d rows of the drop-down only: not used' % (w, f, len(part), most))
                    rows = {k: v for k, v in rows.items() if k not in part}
            step = next(x['step'] for x in T['fields'].values() if x['enc'] and x['step'])
            a0 = min(x['enc']['at'] for x in T['fields'].values() if x['enc'] and 'at' in x['enc'])
            vecs = {(n, k): self.S[n].vec[a0 + (k - 1) * step:a0 + k * step] for n, s in self.S.items() for k in by_line}
            ch = self.fl.differences(vecs)
            win = {v: k for k, v in WINDOWS.items()}
            visited = {(n, st[3]) for n, s in self.S.items() for st in s.steps if st[0] == 'window' and st[1] == win[w]} & set(vecs)
            setters = {(n, row) for n, s in self.S.items() for w2, row, f2 in s.touched if (w2, f2) == (w, f)} | set(rows)
            other = {}
            if (w, f) in OTHER_UNIT and self.fl.fields[OTHER_UNIT[w, f][0]]['enc']:   # looked at by itself: the samples where the window shows another unit
                key, text, m = OTHER_UNIT[w, f]
                s2 = self.fl.fields[key]['enc']
                other = {k: v for k, v in rows.items() if value(s2, Record(self.S[k[0]].vec, None, None, None, None)) == text}
                rows = {k: v for k, v in rows.items() if k not in other}
                for t, names in IN_FEET[w, f].items():
                    for n, (_, row) in ((s.name, s.pics[p]) for p in names.split() for s in self.S.values() if p in s.pics):
                        if other.setdefault((n, row), t) != t:
                            raise SystemExit('%s: %s: the picture of %s and its record differ' % (w, f, n))
            before = []   # pictures in which the window shows the number of the export all the same
            if other and (w, f) in IN_METRES:
                for name, number in zip(*IN_METRES[w, f][1:]):
                    s = self.S.get(name)
                    first = sorted(s.opened) if s else []
                    if s and ([s.opened[p][0] == win[w] for p in first[:number + 1]] != [True] * len(first[:number]) + [False] * (len(first) > number) or len(first) < number):
                        raise SystemExit('%s: another window was opened in front of the pictures in metres' % name)
                    before += [(p, (name, s.opened[p][1])) for p in first[:number]] if s else []
                if any(s.opened[p][0] == win[w] and 'optional' not in {s.opened[q][0] for q in sorted(s.opened) if q < p} for (n, row), t in other.items() for s in [self.S[n]] for p in IN_FEET[w, f].get(t, '').split() if p in s.opened):
                    raise SystemExit('%s %s: a picture in the other unit though that window wasn\'t opened before it' % (w, f))
            col, over = self.exported(l, f, rows)
            keep = {k: v for k, v in rows.items() if k not in over}
            ref, res = self.fl.window_field(w, f, keep, vecs, ch, visited, setters)
            if col:
                res = [r for r in res if overlap(move(r[5], a0), T['fields'][col]['enc'])]
            if not res and col:
                e = move(T['fields'][col]['enc'], -a0)
                e = {'as': 'parts', 'at': e['at'], 'w': 2, 'between': '.', 'pad': 2}
                if all(re.match(r'^\d\d\.\d\d$', v) and value(e, Record(vecs[k], None, None, None, None)) == v for k, v in keep.items()):
                    res = [(0, 0, 0, False, e['at'], e, ([], []))]
                elif holds(move(T['fields'][col]['enc'], -a0), [(Record(vecs[k], None, None, None, None), v) for k, v in keep.items()]):
                    res = [(0, 0, 0, False, 0, move(T['fields'][col]['enc'], -a0), ([], []))]
            self.fl.keep((w, f), keep, ref, res)
            x = self.fl.fields[w, f]
            if col:   # the export of the same samples agrees: that is stronger than what other samples do
                x.update(overruled=over, strays=([], []), also=[])
            x.update(table=l, step=step, first=1, lines=T['lines'])
            if col and other:
                e = dict(move(T['fields'][col]['enc'], -a0), other_unit={'if': dict({q: s2[q] for q in ('at', 'w', 'mask') if q in s2}, code=s2['texts'].index(text) + s2['first']), 'mul': list(m), 'by': ': '.join(key), 'text': text, 'seen': len(other)})
                line_of = lambda k: self.S[k[0]].vec[a0 + (k[1] - 1) * step:a0 + k[1] * step]
                e['other_unit'].update(open_factors([(Fraction(value(e, Record(line_of(k), None, None, None, None))), int(v)) for k, v in other.items()], Fraction(*m)), up_to=int(re.search(r'from \d+ to (\d+)', self.fl.SV[w][f]['text']).group(1)))
                if all(value(e, Record(line_of(k), None, None, None, None), self.S[k[0]].vec) == v for k, v in other.items()):
                    x['enc'], x['facts'] = e, {**keep, **other}
                    e['other_unit']['pictures'] = some_names({p for t in IN_FEET[w, f].values() for p in t.split() if any(p in s.pics for s in self.S.values())}, 4)
                    if before:   # the same record and the same setting, and both numbers were seen: which one comes depends on what was done in the CPS, not on the file
                        e['other_unit']['only_after'] = {'window': IN_METRES[w, f][0], 'seen_before': len(before), 'pictures_before': some_names({p for p, _ in before}, 4)}
                    e['other_unit']['pictures_without'] = some_names({p for n, s in self.S.items() for p, (v, row) in s.pics.items() if WINDOWS.get(v) == w and (n, row) in keep}, 4)
            if x['enc']:
                x['enc'] = move(x['enc'], a0)
                x['column'] = [k for k, y in T['fields'].items() if y['enc'] and 'at' in y['enc'] and overlap(x['enc'], y['enc'])]
            self.log('  %s %s: %s = %s, strays %d %d' % (w, f, brief(x['enc']), x.get('column'), len(x['strays'][0]), len(x['strays'][1])))

    def exported(self, l, f, rows):
        """the column with the name of the field, if its texts go with the values; and the entries that the export contradicts"""
        plainly = lambda x: re.sub(r'[^a-z0-9]', '', re.sub(r'[\[(].*$', '', x).lower())
        for key, x in self.tables_at[l]['fields'].items():
            if plainly(key) != plainly(f) or not x['enc']:
                continue
            c = [y[1] for y in self.tables_at[l]['shape']].index(key)
            pairs = [(k, v, self.S[k[0]].exp[l][k[1]][c]) for k, v in rows.items() if l in self.S[k[0]].exp]
            by = collections.defaultdict(collections.Counter)
            for _, v, t in pairs:
                by[v][t] += 1
            order = (self.fl.SV.get('GPS Roaming', {}).get(f) or {}).get('list') or []
            odd = {}
            for k, v, t in pairs:
                want = str(v[1]) if isinstance(v, tuple) else str(order.index(v)) if v in order and not v.isdigit() else v.split('.')[0] + '.00' if re.match(r'^\d\d\.\d\d$', v) and t.endswith('.00') else v
                if t != want:
                    odd[k] = (v, t)
            if len(odd) < 0.5 * len(pairs):
                return key, odd
        return None, {}

    def cells_2tone(self):
        """the table on the second tab of the 2Tone window. Its columns are 1st tone, 2nd tone, response, name (survey); the lines are 19 dots high and the first is at 103 (steps of the samples)"""
        F = collections.defaultdict(dict)
        for n, s in self.S.items():
            for q in s.steps:
                if q[0] == 'cells' and q[1] == '2tone':
                    for x, y, v in q[3]:
                        F[{97: '1st Tone Frequency[Hz]', 180: '2nd Tone Frequency[Hz]', 295: 'Response', 480: 'Name'}[x]][n, (y - 103) // 19 + 1] = v if isinstance(v, str) else ('#', *v)
            for t, line, col, _, v in s.cells:
                f = {'first': '1st Tone Frequency[Hz]', 'second': '2nd Tone Frequency[Hz]', 'response': 'Response', 'name': 'Name'}.get(col)
                if t == '2tone-decode' and v:
                    F[f][n, line] = v if isinstance(v, str) else ('#', *v)
                elif t == '2tone-decode':   # emptied; a line without a first tone isn't there
                    for g in list(F) if col == 'first' else [f]:
                        F[g].pop((n, line), None)
        l = '2Tone decode'
        nd = self.fl.lists[l]['node']
        rows = {k for f in F.values() for k in f}
        for w, first in itertools.product((1, 2), (0, 1)):
            if all(sorted(int.from_bytes(v[:w], 'little') + 1 - first for v, _ in self.S[n].recs[l]) == sorted(k for n2, k in rows if n2 == n) for n in {n for n, _ in rows}):
                nd['item'][0]['place'] = {'w': w, 'first': first}
                break
        recs = {(n, p): r for n, s in self.S.items() for p, r in zip(self.fl.places(s, l), s.recs[l])}
        other = None
        for f, facts in sorted(F.items(), key=lambda x: (len(x[1]), x[0])):   # the tone that isn't in all of them first
            e = self.fl.node_text(l, facts, recs)
            pts = [(recs[k][0], v) for k, v in facts.items()]
            if not e and all(isinstance(v, str) for _, v in pts):   # one value only: compared with the empty lines of the other samples
                pts += [(recs[k][0], '0.0') for k in rows - set(facts)][:1] if len({v for _, v in pts}) == 1 else []
                es = [e for i in range(1, len(pts[0][0])) for e in lines_through(pts, i) if not e['add'][0]]
                e = min(es, key=plain) if es else None
                if not e and other:   # one value only, in all samples: written like the other tone
                    es = [dict(other, at=i, seen=1) for i in range(1, len(pts[0][0]) - 1) if all(value(dict(other, at=i), Record(v, None, None, None, None)) == t for v, t in pts)]
                    e = es[0] if len(es) == 1 else None
                other = e if e and e['seen'] > 1 else other
            elif not e and all(isinstance(v, tuple) for _, v in pts):
                pts += [(recs[k][0], ('#', 0, 3)) for k in rows - set(facts)]
                es = [fit_choice(pts, i, 255, ['None', 'Beep Tone', 'Beep Tone & Respond']) for i in range(1, len(pts[0][0]))]   # texts: survey, section Tables inside windows
                es = [e for e in es if e]
                e = es[0] if len(es) == 1 else None
            if not e and len(set(facts.values())) == 1 and all(isinstance(v, str) for v in facts.values()):
                x = [x for x in self.fl.lists[l]['texts'] if all(recs[k][1][x['id']] == v.encode() for k, v in facts.items())]
                e = {'as': 'text', 'node': [x[0]['id']]} if len(x) == 1 else None
            self.fl.fields[l, f] = {'enc': e, 'facts': facts, 'strays': ([], []), 'also': [], 'list': l}
            self.log('  %s %s: %s' % (l, f, brief(e)))

    def friends(self):
        """the steps tell the DMR IDs that were added, and which of them were taken out again"""
        l = 'Friend List'
        facts = {}
        for n, s in self.S.items():
            for q in s.steps:
                if q[0] == 'friend' and 'DigitalContactList' in s.exp:   # the window shows the friends by name (bundle notes, number 18), and the steps count in that order; a contact that was deleted, or that can't be a friend, isn't there
                    there = {r[1]: r[s.exp['DigitalContactList'][0].index('Name')] for r in s.exp['DigitalContactList'][1:]}
                    now = sorted([x for x in facts.get(n, []) + q[1]], key=lambda x: there.get(x, ''))
                    facts[n] = [x for k, x in enumerate(now) if k not in q[2]]
            if s.friends is not None:
                facts[n], there = s.friends, {r[1] for r in s.exp['DigitalContactList'][1:]}
            if n in facts:   # a friend whose contact was deleted later is gone
                facts[n] = sorted(x for x in facts[n] if x in there)
        n = len(self.fl.lists[l]['where'])
        fits = []
        for i, w, first, (t, col) in itertools.product(range(n), (1, 2, 3), (0, 1), (('DigitalContactList', 1), ('ContactTalkGroups', 1))):
            if i + w <= n and w >= min(2, self.fl.width(t)) and not any((e['at'], e['first'], e['list']) == (i, first, t) for e in fits):   # the fewest bytes that fit
                e = {'as': 'ref', 'at': i, 'w': w, 'order': 'little', 'list': t, 'column': col, 'first': first, 'words': {}, 'missing': None, 'seen': len({x for f in facts.values() for x in f})}
                try:
                    if all(sorted(value(e, Record(v, r, None, self.lines_of(self.S[k]), None)) for v, r in self.S[k].recs[l]) == f for k, f in facts.items()):
                        fits.append(e)
                except Unknown:
                    pass
        for e in fits if len(fits) == 1 else ():   # the windows of a contact show another number for some types: which types had the contacts of these friends?
            head = next(iter(self.S[k].exp[e['list']][0] for k in facts))
            k2, got = head.index(CONTACTS[1]), set()
            for k in facts:
                L = self.lines_of(self.S[k])(e['list'])
                got |= {L[n][k2] for v, _ in self.S[k].recs[l] for n in [code(v, e) + 1 - e['first']] if n in L}
            e['only_for'] = {'column': k2, 'name': CONTACTS[1], 'texts': sorted(got)}
        self.log('  %s: %s, %d samples' % (l, ' / '.join(map(brief, fits)) or 'NOT FOUND', len(facts)))
        self.fl.fields[l, 'TG/DMR ID'] = {'enc': fits[0] if len(fits) == 1 else None, 'facts': {(n, 1): ' '.join(f) for n, f in facts.items()}, 'strays': ([], []), 'also': [], 'list': l}

    def numbered_texts(self):
        """boxes M1, M2 ... of a window that show the lines of a list of texts"""
        G = collections.defaultdict(dict)
        for (w, f), x in self.fl.fields.items():
            m = re.match(r'^([A-Za-z]+)(\d+)$', f)
            if m and not x.get('list') and all(isinstance(v, str) for v in x['facts'].values()):
                G[w, m.group(1)][int(m.group(2))] = x['facts']
        for (w, name), by_line in G.items():
            for l, L in self.fl.lists.items():
                for t in L['texts'] if len(by_line) > 3 else []:
                    ok, over = 0, []
                    now = {}   # without the entries after which the list was imported: that writes the texts anew
                    for k, facts in by_line.items():
                        now[k] = {n: v for n, v in facts.items() if not any('import of %s' % l in x for nr, x in self.S[n].kinds.items() if nr > self.S[n].when.get((w, 1, name + str(k)), nr))}
                        for n, v in now[k].items():
                            text = {p: r[t['id']] for p, (_, r) in zip(self.fl.places(self.S[n], l), self.S[n].recs[l])}.get(k)
                            if text is not None and w in self.fl.signs:
                                for a, b in self.fl.signs[w].items():
                                    text = text.replace(a.encode(), b.encode())
                            if (text or b'') == v.encode():
                                ok += 1
                            elif text and any(e[:2] == [name + str(k), text.decode('cp1252', 'replace')] for st in self.S[n].steps if st[0] == 'window' and w in (WINDOWS.get(st[1]), st[2]) for e in st[4]):   # the file has what was entered; the text was read again after the focus had gone through the boxes, and isn't what the window shows when it has been opened
                                over.append((k, n))
                    if ok + len(over) == sum(map(len, now.values())) and len(over) <= ok / 100:
                        for k, n in over:
                            self.log('  %s: %s%d: %s: the file has what was entered; it was read otherwise after the focus had moved: not used' % (w, name, k, n))
                            self.fl.fields[w, name + str(k)]['facts'] = now[k] = {q: v for q, v in now[k].items() if q != n}
                        for k in by_line:
                            self.fl.fields[w, name + str(k)].update(enc=dict({'as': 'line_text', 'list': l, 'line': k, 'node': t['id'], 'missing': ''}, **({'letters': self.fl.signs[w]} if w in self.fl.signs else {})), strays=([], []), also=[], next=None)
                        self.log('  %s: %s1 to %s%d are the texts of the lines of %s, %d values' % (w, name, name, max(by_line), l, ok))


    def number_of_line(self, l):
        """an export that always shows all lines: which byte of a record is the number of its line? The lines that differ from the export of the baseline tell it"""
        nd = self.fl.lists[l]['node']
        if nd['item'][0].get('place') or nd['t'] == 'block':
            return
        usual, some = set(), []
        for s in self.S.values():
            if l in s.exp:
                usual.update((x[0], c, t) for x in s.exp[l][1:] for c, t in enumerate(x)) if not s.recs[l] else some.append(s)
        by = collections.defaultdict(list)   # column by column: one may come from another list
        for s in some:
            for c in range(1, max(map(len, s.exp[l][1:]))):
                by[c].append((s, {int(x[0]) for x in s.exp[l][1:] if c < len(x) and (x[0], c, x[c]) not in usual}))
        best = []
        for (w, first), (c, facts) in itertools.product(itertools.product((1, 2), (0, 1)), by.items()):
            if len({min(x) for _, x in facts if x}) > 1 and all(want <= {int.from_bytes(v[:w], 'little') + 1 - first for v, _ in s.recs[l]} for s, want in facts):
                best.append((w, first))
        if best:
            (w, first), n = collections.Counter(best).most_common(1)[0]
            nd['item'][0]['place'] = {'w': w, 'first': first}
            self.log('  %s: the number of the line is byte 0 of the record (%d samples, %d columns of the export show it)' % (l, len(some), n))
            return
        facts = []
        if not facts:   # no export: the lines that the samples used in the window
            w = next((w for w, x in LINES.items() if x == l), None)
            facts = [(s, {row for (w2, row, f), v in s.win.items() if w2 == w and v != '' and (w in self.fl.lines or f.startswith('Information'))}) for s in self.S.values() if s.recs[l]]   # a line that was emptied may have no record
        for w, first in itertools.product((1, 2), (0, 1)):
            hit = [want <= {int.from_bytes(v[:w], 'little') + 1 - first for v, _ in s.recs[l]} for s, want in facts]
            if len({min(x) for _, x in facts if x}) > 1 and all(hit):
                nd['item'][0]['place'] = {'w': w, 'first': first}
                self.log('  %s: the number of the line is byte 0 of the record (%d samples)' % (l, len(facts)))
                return
        self.log('  %s: no number of the line' % l)

    def solve_list(self, l):
        P = self.pairs(l)
        more = (self.fl.lists[l]['node']['item'][0].get('place') or {}).get('more')
        self.line_bits = (more['at'], more['mask']) if more else None   # bits that belong to the number of the line
        H = next(s.exp[l][0] for s in self.S.values() if l in s.exp)
        width = max(len(row) for _, row in P)
        self.columns[l], self.always[l], self.hiddens[l] = [], self.extra, self.hidden
        for c in range(width):
            name = H[c].strip() if c < len(H) else ''
            rows = [(r, row[c]) for r, row in P] if len(P) < 1000000 else Column(P, c)
            if c == 0:
                e, other = {'as': 'place'}, []
                if not holds(e, rows):
                    raise SystemExit(l + ': places')
            else:
                fs = self.solve(rows, l, c)
                e, other = (fs[0], fs[1:]) if fs else (None, [])
            if c and self.extra and e and e['as'] == 'case' and e['at'] == 0:   # byte 0 is the number of the line
                es = self.first_line_only(rows, l, c)
                e, other = (es[0], []) if es else (e, other)
            if c and self.extra and (not e or e['as'] == 'const'):   # the lines that have no record have to fit too
                more = list(rows) + self.without_record(l, c)
                if e and not all(t == e['text'] for _, t in more):
                    e = None
                if not e:
                    es = self.one_line(more, l) or self.same_line(more, l) or self.first_line_only(rows, l, c)
                    e = es[0] if es else None
            self.columns[l].append({'name': name, 'enc': e, 'values': different(t for _, t in rows), 'records': len(rows)})
            self.others[l, c] = other
            self.log('  %s %d %s: %s%s' % (l, c, name, brief(e), '; also ' + ' / '.join(brief(x) for x in other[:3]) if other else ''))

    # -- all encodings that explain the lines, the plainest first
    def solve(self, rows, l, c, depth=0, room=None):
        """rows: (Record, text)"""
        one = rows[0][1]
        if all(t == one for _, t in rows):
            return [{'as': 'const', 'text': one, 'seen': len(rows)}]
        long = isinstance(rows, Column)
        found = self.from_texts(rows, l) if long else []
        if found:
            return found
        if len(rows) > 3000:   # first with some lines of every text; what explains these must then explain all. Of a very long list only the first 50,000 different texts are counted
            by, some = collections.Counter(), []
            for k, (r, t) in enumerate(rows):
                if not long or len(by) < 50000 or t in by:
                    by[t] += 1
                if 0 < by[t] <= 2 or k % (len(rows) // (7000 if long else 700)) == 0:
                    some.append((r, t))
            found = [e for e in self.solve(some, l, c, depth) if holds(e, rows)] if len(some) < 0.8 * len(rows) else []
            if found:   # the numbers that stand for a word and for no line are taken from all lines again: some may not have been among those few
                return [e['as'] == 'ref' and self.one_ref(rows, *(e[k] for k in ('at', 'w', 'order', 'list', 'column', 'first'))) or e for e in found]
        rows = list(rows)
        texts = {t for _, t in rows}
        short = {}
        for r, t in rows:
            short.setdefault((r.vec, t), r)
        plainly = [(r, t) for (_, t), r in short.items()]
        out = self.from_texts(rows, l)
        if not out:
            out = self.tables(plainly) or (self.tables(plainly, True) if depth else [])
        if not out or 'codes' in out[0] and len(texts) > 2:
            nums = self.numbers(plainly)
            if nums and (nums[0]['as'] != 'number' or not nums[0]['add'][0] or len(texts) > 8 or nums[0]['mul'] == [1, 1] and nums[0]['add'][0] == 1):   # a straight line tells more than a table of the same values
                out = nums
        if not out or 'codes' in out[0] and any(t.endswith(('KHz', 'MHz')) for t in texts):
            out = self.units(plainly) or out
        if not out and depth == 0:
            out = self.line_one(rows, l) or self.one_line(rows, l)
        if not out or out[0]['as'] == 'table' and len(texts) > 4:
            found = self.refs(rows, l)
            out = found if found and (not out or found[0]['seen'] - len(found[0].get('words', ())) > 2) else out
        if not out and depth and getattr(self, 'extra', None):
            out = self.ref_of_line_one(rows, l)
        if not out and depth == 0:
            out = self.listed(plainly, l)
        if not out and depth == 0:
            out = self.sums(plainly, l, c)
        if not out and depth < self.deep:
            out = self.cases(rows, l, c, depth)
        if not out and depth == 0 and self.deep == 1 and len(rows) < 1000:   # a case inside a case only for short lists
            self.deep = 2
            out = self.cases(rows, l, c, depth)
            self.deep = 1
        return out

    def from_texts(self, rows, l):
        L = self.fl.lists[l]
        out = []
        for x in L['texts']:
            e = {'as': 'text', 'node': [x['id']]}
            if holds(e, rows):
                out.append(e)
        if L.get('behind') and L['behind'][1] > 3:
            e = {'as': 'by_line', 'node': L['behind'][2], 'w': L['behind'][1]}   # not the entry of the record, but the one with the number of the line; shown with the closing 0 and then spaces; 0 only if there is none
            if holds(e, rows):
                out.append(e)
        for x in L['packed']:
            for k in range(x['n']):
                e = {'as': 'packed', 'node': x['id'], 'k': k}
                if holds(e, rows):
                    out.append(e)
        return out

    def units(self, rows):
        """a frequency shown in kHz when it is small, and in MHz otherwise"""
        m = [re.match(r'^(\d+\.(\d+)) (KHz|MHz)$', t) for _, t in rows]
        if not all(m) or len({x.group(3) for x in m}) != 2 or len({(x.group(3), len(x.group(2))) for x in m}) != 2:
            return []
        dec = {x.group(3): len(x.group(2)) for x in m}
        hz = [(r.vec, show(Fraction(x.group(1)) * {'KHz': 1000, 'MHz': 1000000}[x.group(3)], 0)) for (r, _), x in zip(rows, m)]
        out = []
        for i in range(len(rows[0][0].vec)):
            for e in lines_through(hz, i):
                e = {'as': 'units', 'at': i, 'w': e['w'], 'order': e['order'], 'mul': e['mul'], 'add': e['add'], 'below': 1000000, 'small': [' KHz', 1000, dec['KHz']], 'large': [' MHz', 1000000, dec['MHz']], 'seen': e['seen']}
                if not e['add'][0] and holds(e, rows):
                    out.append(e)
        return sorted(out, key=plain)

    def line_one(self, rows, l):
        """every line shows what belongs to the first one"""
        out = []
        for x in self.fl.lists[l]['texts']:
            e = {'as': 'of_line', 'line': 1, 'enc': {'as': 'text', 'node': [x['id']]}, 'missing': ''}
            if holds(e, rows):
                out.append(e)
            for i in range(len(rows[0][0].vec) if not out else 0):   # as many letters as the line itself has
                if holds(dict(e, letters=i), rows):
                    out.append(dict(e, letters=i))
        return out

    def ref_of_line_one(self, rows, l):
        """every line shows the line of another list that line 1 names"""
        there, rest = [(r.own[1], t) for r, t in rows if 1 in r.own], {t for r, t in rows if 1 not in r.own}
        if len({t for _, t in there}) < 3 or len(rest) > 1:
            return []
        out = [{'as': 'of_line', 'line': 1, 'enc': e, 'missing': min(rest) if rest else None} for e in self.refs(there, l)]
        return [dict(e, seen=len({t for _, t in rows})) for e in out if holds(e, rows)]

    def one_line(self, rows, l):
        """the same in all lines of a file: something of one line of another list"""
        by = collections.defaultdict(set)
        for r, t in rows:
            by[id(r.lines), t].add(r.place)
        out = []
        for t in sorted({k[0] for k in self.columns} | {x for s in self.S.values() for x in s.exp}):
            if t == l or t not in self.fl.lists:
                continue
            for k in range(1, 12):
                e = {'as': 'line_of', 'list': t, 'line': 1, 'column': k, 'missing': None}
                try:
                    there = [(r, x) for r, x in rows if all(r.lines(t).get(1, ['']))]   # a line without a name counts as missing
                    if len({x for _, x in there}) > 1 and all(value(e, r) == x for r, x in there):
                        gone = {x for r, x in rows if not all(r.lines(t).get(1, ['']))}
                        out.append(dict(e, missing=gone.pop() if len(gone) == 1 else None))
                except IndexError:
                    break
        return out

    def same_line(self, rows, l):
        """line k shows a column of line k of another list; where that has no line k, something of its line 1 or of a third list"""
        out = []
        for t in sorted({x for s in self.S.values() for x in s.exp} - {l}):
            if t not in self.fl.lists:
                continue
            for k in range(1, max(len(s.exp[t][0]) for s in self.S.values() if t in s.exp)):
                e = {'as': 'same_line', 'list': t, 'column': k}
                there = [(r, x, r.lines(t)[r.place][k]) for r, x in rows if r.place in r.lines(t) and k < len(r.lines(t)[r.place])]
                if len({x for _, x, _ in there}) < 2 or any(x != y for _, x, y in there):
                    continue
                rest = [(r, x) for r, x in rows if r.place not in r.lines(t)]
                for o in ([{'as': 'const', 'text': rest[0][1]}] if len({x for _, x in rest}) == 1 else self.one_line(rest, l)) if rest else [None]:
                    out.append(dict(e, other=o, seen=len({x for _, x in rows})))
        return out

    @staticmethod
    def common(cases):
        """the same byte for all cases, where that is possible. A table that is a part of the table of exactly one other case is completed from it; such codes are marked"""
        n = collections.Counter(a for es in cases.values() for a in {e['at'] for e in es if 'at' in e})
        if not n:
            return
        at = max(n, key=lambda a: (n[a], -a))
        for es in cases.values():
            es.sort(key=lambda e: e.get('at') != at)
        T = {k: es[0] for k, es in cases.items() if es[0]['as'] == 'table' and es[0]['at'] == at and 'mask' not in es[0]}
        full = {k: dict(e['codes']) for k, e in T.items()}
        for k, e in T.items():
            up = [x for j, x in full.items() if j != k and len(x) > len(full[k]) and all(x.get(a) == b for a, b in full[k].items())]
            if len(up) == 1 and len(full[k]) > 1:
                more = {a: b for a, b in up[0].items() if a not in full[k]}
                e['codes'] = dict(sorted({**full[k], **more}.items(), key=lambda x: int(x[0])))
                e['taken_over'], e['taken_from'] = sorted(more), 'the other case with the same texts for all codes that were seen here'

    def listed(self, rows, l):
        """a table with one exception: a line that another list names"""
        n = len(rows[0][0].vec)
        others = [t for t in self.fl.lists if not any(t in s.exp for s in self.S.values())]
        keys = [(0, {'as': 'place'})] + [(c, x['enc']) for c, x in enumerate(self.columns[l]) if x['enc'] and x['enc']['as'] == 'number' and x['values'] > 100]
        for i in range(n):
            for mask in (255, 192, 48, 12, 3):
                by = collections.defaultdict(collections.Counter)
                for r, t in rows:
                    by[r.vec[i] & mask][t] += 1
                odd = [(c, min(x, key=x.get)) for c, x in by.items() if len(x) == 2]
                if any(len(x) > 2 for x in by.values()) or len(odd) != 1:
                    continue
                c, word = odd[0]
                codes = {str(a): max(x, key=x.get) for a, x in sorted(by.items())}
                if len(set(codes.values())) != len(codes):
                    continue
                for t, (col, key) in itertools.product(others, keys):
                    e = {'as': 'listed', 'is': {'as': 'table', 'at': i, 'w': 1, 'mask': mask, 'codes': codes, 'seen': len(codes)}, 'when': codes[str(c)], 'listed': word, 'key': key, 'list': t, 'column': 1, 'seen': len(codes) + 1}
                    if holds(e, rows):
                        return [e]
        return []

    def tables(self, rows, twice=False):
        n = len(rows[0][0].vec)
        texts = [t for _, t in rows]
        many = len(set(texts))
        if many > 256:
            return []
        out = []
        vecs = [r.vec for r, _ in rows]
        step = len(rows) // 60 + 1   # most places fall out with a few lines
        for mask in (255, 1, 2, 4, 8, 16, 32, 64, 128, 3, 12, 48, 192):
            for i in range(n):
                if self.line_bits and i == self.line_bits[0] and mask & self.line_bits[1]:
                    continue
                few = {v[i] & mask: t for v, t in zip(vecs[::step], texts[::step])}
                if any(few[v[i] & mask] != t for v, t in zip(vecs[::step], texts[::step])):
                    continue
                pairs = set(zip([v[i] & mask for v in vecs], texts))
                if len(pairs) == len({a for a, _ in pairs}) and (len(pairs) == many or twice and len(pairs) == many + 1 > 3):   # twice: one text may have two codes
                    e = {'as': 'table', 'at': i, 'w': 1, 'codes': {str(a): t for a, t in sorted(pairs)}, 'seen': many}
                    if mask != 255:
                        e['mask'] = mask
                    out.append(self.numeral(e))
            if out:
                break
        return out

    @staticmethod
    def numeral(e):
        """texts that end with the figure of their code: 'QuickCall 2' for 2. Then the figure is the code, whatever it is"""
        m = {c: re.match(r'^([A-Za-z]+ )(\d+)$', t) for c, t in e['codes'].items()}
        if 'mask' in e or len(e['codes']) > 4 or not any(m.values()) or len({x.group(1) for x in m.values() if x}) > 1 or any(x and x.group(2) != c for c, x in m.items()):
            return e
        return {'as': 'number', 'at': e['at'], 'w': 1, 'order': 'little', 'mul': [1, 1], 'add': [0, 1], 'decimals': 0, 'before': next(x.group(1) for x in m.values() if x), 'words': {c: e['codes'][c] for c, x in m.items() if not x}, 'seen': len(m)}

    def numbers(self, rows, places=None):
        n = places or len(rows[0][0].vec)
        by = {}
        for r, t in rows:
            by.setdefault(t, r)
        some = sorted(by.items(), key=lambda x: (len(x[0]), x[0]))
        probe = [(r.vec, t) for t, r in (some[::max(1, len(some) // 40)] + some[-3:])]
        whole = [(r.vec, t) for r, t in rows]
        out = []
        m = [re.match(r'^([A-Z]*?)(-?\d+(?:\.\d+)?)( ?[A-Za-z]*)$', t) for _, t in probe]
        wide = {len(t.split('.')[0]) for _, t in rows} if all(number(t) is not None for _, t in rows) and any(re.match(r'0\d', t) for _, t in rows) else {0}
        wide = wide.pop() if len(wide) == 1 else 0   # filled up with zeros on the left
        units = {(x.group(1), x.group(3)) for x in m if x} if sum(1 for x in m if x) >= len(m) - 1 else set()
        for i in range(n):
            es = list(lines_through(probe, i))
            if not es and len(units) == 1 and units != {('', '')}:   # a number with fixed letters around it
                a, b = next(iter(units))
                cut = [(v, t[len(a):len(t) - len(b)] if t.startswith(a) and t.endswith(b) and NUM.match(t[len(a):len(t) - len(b)]) else t) for v, t in probe]
                es = [dict(e, before=a, behind=b) for e in lines_through(cut, i)]
            for f in (lambda: fit_figures(probe, i, 8), lambda: fit_figures(probe, i, 16), lambda: fit_chars(probe, i)):
                e = f() if not es else None
                es += [e] if e else []
            for e in sorted(es, key=lambda e: plain(e) if e['as'] == 'number' else (0,)):
                e = self.widen(e, rows)
                if wide > 1 and e['as'] == 'number':
                    e['pad'] = wide
                if holds(e, rows):
                    e['seen'] = len(by)
                    out.append(e)
                    break
        rank = lambda e: plain(e)[:2] if e['as'] == 'number' else (False, False)
        out.sort(key=lambda e: (plain(e) if e['as'] == 'number' else (False, False, 0, False), e['at']))
        return [e for e in out if rank(e) == rank(out[0])]

    @staticmethod
    def widen(e, rows):
        """words, and letters behind the figures, that the first few lines didn't show"""
        if e['as'] == 'octal':
            return fit_figures([(r.vec, t) for r, t in rows], e['at'], 8) or e
        return e

    def refs(self, rows, l):
        if not hasattr(self, 'pool'):
            self.pool = {}
            for s in self.S.values():
                for t, R in s.exp.items():
                    k = id(R)
                    if (t, k) not in self.pool:
                        self.pool[t, k] = True
                        for row in R[1:] if t != 'APRS' and t != 'GPSRoaming' else []:
                            for k2, v in enumerate(row):
                                if k2:
                                    self.pool.setdefault((t, 'col', k2), Texts()).add(v, isinstance(row, Line))
        texts = {t for _, t in rows}
        subs = self.fl.lists[l]['subs'] if l in self.fl.lists else []
        out = []
        multi = any('|' in t for t in texts)
        words = {x for t in texts for x in t.split('|')} if multi else texts
        targets = [(k[0], k[2]) for k, v in self.pool.items() if len(k) == 3 and k[0] != l and len(words & v) >= max(2, 0.4 * len(words))]
        by, probe = collections.Counter(), []
        for r, t in rows:
            by[t] += 1
            if by[t] <= 2 and len(probe) < 150:
                probe.append((r, t))
        n = len(rows[0][0].vec)
        for t, k in sorted(targets):
            if multi and subs:
                for x, first, (off, w, order) in itertools.product(subs, (0, 1, 2), ((o, w, d) for w in (2, 1) for o in range(4) for d in ('little', 'big')[:w])):
                    if off + w > x['iw']:
                        continue
                    e = {'as': 'refs', 'node': x['id'], 'step': x['iw'], 'off': off, 'w': w, 'order': order, 'list': t, 'column': k, 'first': first, 'between': '|', 'missing': None}
                    if sum(self.ok(e, r, v) for r, v in probe[:60]) < 0.6 * len(probe[:60]):
                        continue
                    bad = [(r, v) for r, v in rows if not self.ok(e, r, v)]
                    gone = set()   # what stands where a member has no line any more
                    for r, v in bad[:3]:
                        m, parts = r.tree[x['id']], v.split('|')
                        codes = [int.from_bytes(m[k2:k2 + w], order) + 1 - first for k2 in range(off, len(m), x['iw'])]
                        gone |= {q for q, n2 in zip(parts, codes) if n2 not in r.lines(t)} if len(parts) == len(codes) else set()
                    for miss in [None] + sorted(gone):
                        if all(self.ok(dict(e, missing=miss), r, v) for r, v in bad):
                            out.append(dict(e, missing=miss, seen=len(texts)))
                            break
                    else:
                        if len(bad) < 0.05 * len(rows):
                            self.log('    %s: almost %s, %d lines differ, for example %r' % (l, brief(e), len(bad), bad[0][1][:60]))
            else:
                for i, w, first in itertools.product(range(n), (2, 1), (0, 1, 2)):
                    for order in ('little', 'big')[:w]:
                        e = self.one_ref(probe, i, w, order, t, k, first)
                        e = e and self.one_ref(rows, i, w, order, t, k, first)
                        if e:
                            out.append(e)
        out.sort(key=lambda e: (-e['seen'], len(e.get('words', ())), e['order'] != 'little', e.get('at', 0)))   # all numbers that need two bytes have the low one first
        out = [e for e in out if e['w'] == self.fl.width(e['list'])] or out
        return [e for e in out if e['seen'] == out[0]['seen'] and len(e.get('words', ())) == len(out[0].get('words', ())) and e['order'] == out[0]['order']]

    @staticmethod
    def ok(e, r, t):
        try:
            return value(e, r) == t
        except (Unknown, IndexError):
            return False

    @staticmethod
    def one_ref(rows, i, w, order, t, k, first):
        if i + w > len(rows[0][0].vec):
            return None
        hit, words, gone = set(), {}, {}
        for r, v in rows:
            x = int.from_bytes(r.vec[i:i + w], order)
            line = r.lines(t).get(x + 1 - first)
            if line is not None and x not in words:
                if line[k] == v:
                    hit.add((x, v))
                    continue
            if line is None and first <= x < 256**w - 1:   # a place where no line is
                gone.setdefault(v, x)
                if len(gone) > 1:
                    return None
                continue
            if words.setdefault(x, v) != v or len(words) > 3:
                return None
        if len(hit) < 2 or any(x in words for x, _ in hit) or len(words) > len(hit):
            return None
        return {'as': 'ref', 'at': i, 'w': w, 'order': order, 'list': t, 'column': k, 'first': first, 'words': {str(a): b for a, b in sorted(words.items())}, 'missing': next(iter(gone), None), 'seen': len(hit) + len(words)}

    def sums(self, rows, l, c):
        """another number of the same line, plus or minus a number"""
        if not all(NUM.match(t) for _, t in rows):
            return []
        for col in self.columns[l]:
            e = col['enc']
            if not e or e['as'] != 'number' or e['decimals'] != 5:
                continue
            d = [(r, Fraction(t) - Fraction(value(e, r))) for r, t in rows]
            some = {}
            for r, x in d:
                if x:
                    some.setdefault(abs(x), r)
            if len(some) < 3:
                continue
            probe = [(r.vec, show(x, 5)) for x, r in sorted(some.items(), key=lambda x: x[0])[::max(1, len(some) // 40)]]
            for i in range(len(probe[0][0])):
                for p in lines_through(probe, i):
                    if p['add'][0] == 0 and all(value(p, r) == show(abs(x), 5) for r, x in d if x):
                        signs = [(r, '0' if not x else '+' if x > 0 else '-') for r, x in d]
                        for s in self.tables(signs):
                            return [{'as': 'sum', 'of': e, 'sign': s, 'plus': p, 'decimals': 5, 'seen': len(some)}]
        return []

    def cases(self, rows, l, c, depth):
        """one byte tells which of several encodings holds"""
        n = len(rows[0][0].vec)
        total = len({t for _, t in rows})
        taken = {x['enc']['at'] for x in self.columns[l] if x['enc'] and x['enc']['as'] in ('table', 'choice')}   # a byte that is a field of its own is a good candidate to choose between encodings, and a bad one to be another field
        out = []
        by, few = collections.Counter(), []
        for k, (r, t) in enumerate(rows):
            by[t] += 1
            if by[t] <= (3 if total < 20 else 1) and len(few) < 150 or k % (len(rows) // 100 + 1) == 0:
                few.append((r, t))
        for i in sorted(range(n), key=lambda i: (i not in taken, i)):
            if out and i not in taken and out[0][0] == 0:
                break
            part = collections.defaultdict(list)
            for r, t in rows:
                part[r.vec[i]].append((r, t))
            if not 2 <= len(part) <= 6:
                continue
            if len(few) < 0.5 * len(rows):   # most bytes fall out with a few lines
                small = collections.defaultdict(list)
                for r, t in few:
                    small[r.vec[i]].append((r, t))
                if not all(self.solve(p, l, c, depth + 1) for p in sorted(small.values(), key=len)):
                    continue
            seen = [len({t for _, t in p}) for p in part.values()]
            if max(seen) == total and depth or max(seen) < 2:
                continue
            cases = {}
            for k, p in sorted(part.items(), key=lambda x: len(x[1])):
                es = self.solve(p, l, c, depth + 1)
                if not es:
                    break
                cases[str(k)] = es
            else:
                self.common(cases)
                at = {e[0].get('at') for e in cases.values()} - {None}
                out.append((int(i not in taken), sum(size(e[0]) for e in cases.values()) + 3 * sum(a in taken for a in at), {'as': 'case', 'at': i, 'w': 1, 'cases': {k: v[0] for k, v in sorted(cases.items(), key=lambda x: int(x[0]))}, 'seen': total}))
        out.sort(key=lambda x: (x[1], x[0], x[2]['at']))
        return [e for k, z, e in out if (z, k) == (out[0][1], out[0][0])]


def parts_of(e):
    """an encoding and those in it"""
    if isinstance(e, dict):
        if 'as' in e:
            yield e
        for x in e.values():
            yield from parts_of(x)


def size(e):
    """how much had to be put into an encoding"""
    if e['as'] == 'case':
        return 1 + sum(size(x) for x in e['cases'].values())
    return len(e['codes']) if e['as'] == 'table' else 1 + len(e.get('words', ()))


def move(e, d):
    """the same encoding, d bytes on"""
    out = dict(e)
    if 'at' in e:
        out['at'] = e['at'] + d
    if 'cases' in e:
        out['cases'] = {k: move(x, d) for k, x in e['cases'].items()}
    return out


def low(e):
    return min(i for i in cells(e) if isinstance(i, int))


def high(e):
    return 1 + max(i for i in cells(e) if isinstance(i, int))


def overlap(a, b):
    """do two encodings use a byte or a text in common?"""
    return bool(cells(a) & cells(b))


def cells(e):
    """the bytes and texts that an encoding uses"""
    out = set()
    if 'at' in e:
        out |= set(range(e['at'], e['at'] + e.get('w', 1)))
        if e.get('side') == 'last':
            out.add(e['at'] + e['count'])
    if e['as'] == 'text':
        out |= {('text', x) for x in e['node'] if x}
    elif e['as'] == 'packed':
        out.add(('packed', e['k']))
    elif e['as'] == 'refs':
        out.add(('sub', e['node']))
    elif e['as'] == 'by_line':
        out.add(('behind', e['node']))
    for x in list(e.get('cases', {}).values()) + [e[k] for k in ('is', 'key', 'of', 'sign', 'plus', 'enc', 'first_line', 'other_lines', 'other') if isinstance(e.get(k), dict)]:
        out |= cells(x)
    return out


def brief(e):
    if not e:
        return 'NOT FOUND'
    a = e['as']
    at = '%d' % e['at'] + ('+%d' % e['w'] if e.get('w', 1) > 1 else '') + ('&%d' % e['mask'] if 'mask' in e else '') if 'at' in e else ''
    if a == 'case':
        return 'case %s {%s}' % (at, '; '.join('%s: %s' % (k, brief(x)) for k, x in e['cases'].items()))
    if a == 'by_place':
        return 'line 1: %s; other lines: %s; settled for %s' % (brief(e['first_line']), brief(e['other_lines']), e['settled_for'])
    if a == 'sum':
        return 'sum of (%s) %s (%s)' % (brief(e['of']), brief(e['sign']), brief(e['plus']))
    more = {'table': lambda: str(e['codes'])[:90], 'const': lambda: repr(e['text']), 'number': lambda: '*%s%s %s' % (Fraction(*e['mul']), '+%s' % Fraction(*e['add']) if e['add'][0] else '', e.get('words', '')),
            'ref': lambda: '%s[%d] from %d %s missing %r' % (e['list'], e['column'], e['first'], e['words'], e['missing']), 'refs': lambda: '%s[%d] from %d missing %r' % (e['list'], e['column'], e['first'], e['missing']), 'same_line': lambda: '%s[%d], without it %s' % (e['list'], e['column'], brief(e['other'])), 'packed': lambda: str(e['k']), 'octal': lambda: str(e['behind'])}.get(a, lambda: '')
    return ('%s %s %s' % (a, at, more())).strip() + (' (%d seen)' % e['seen'] if 'seen' in e else '')


# ---------------------------------------------------------------- step 3: the layout, and what is left

class Layout:
    def __init__(self, fl, co, root, log):
        self.fl, self.co, self.S, self.root, self.log = fl, co, fl.S, root, log
        self.used = collections.defaultdict(set)   # list (None: the file) -> bytes that belong to something
        self.who = collections.defaultdict(lambda: collections.defaultdict(set))   # list -> byte -> (bits, conditions)
        self.coarse, self.exact = [], set()

    # which bits of a byte belong to something, and under which condition
    def users(self, e, cond=()):
        a = e['as']
        if 'at' in e:
            for i in range(e['at'], e['at'] + e.get('w', 1)):
                yield i, e.get('mask', 255), cond
        if e.get('side') == 'last':
            yield e['at'] + e['count'], 255, cond
        if isinstance(e.get('letters'), int):
            yield e['letters'], 255, cond
        for k, x in e.get('cases', {}).items():
            yield from self.users(x, cond + ((e['at'], e.get('mask', 255), (int(k),)),))
        for k in ('is', 'key', 'of', 'sign', 'enc', 'first_line', 'other_lines', 'zone', 'other'):
            if isinstance(e.get(k), dict):
                yield from self.users(e[k], cond)
        if isinstance(e.get('plus'), dict):
            s = e['sign']
            yield from self.users(e['plus'], cond + ((s['at'], s.get('mask', 255), tuple(int(c) for c, x in s['codes'].items() if x != '0')),))

    def rounded(self, e, l, lines, step):
        for x in parts_of(e):
            if x['as'] == 'number' and 'no_finer' not in x and ('figures' in x or x['decimals'] is not None and Fraction(*x['mul']) * 10 ** x['decimals'] % 1):
                for k in range(lines):
                    self.coarse.append((l, x['at'] + k * step, x['w'], x.get('figures'), x['decimals']))
            elif x['as'] == 'number':
                self.exact.update((l, x['at'] + k * step) for k in range(lines))

    # positions: 'at' among the fixed bytes -> [part of the file, byte in it]
    def place(self, e, l=None, lines=1, step=0, top=True):
        if e is None:
            return None
        e = self.too_fine(e, l, lines, step)
        if top:
            for i, mask, cond in self.users(e):
                for k in range(lines):
                    self.who[l][i + k * step].add((mask, tuple((a + k * step, m, c) for a, m, c in cond)))
            self.rounded(e, l, lines, step)
        where = self.fl.lists[l]['where'] if l else self.fl.where
        for i in cells(e):
            if isinstance(i, int):
                self.used[l].update(i + k * step for k in range(lines))
        out = dict(e)
        for k in ('at', 'letters'):
            if isinstance(e.get(k), int):
                out[k] = list(where[e[k]])
                last = where[e[k] + (e.get('w', 1) - 1 if k == 'at' else 0) + (lines - 1) * step]
                if last[0] != out[k][0]:
                    raise SystemExit('a value across two parts: %s' % e)
        if 'cases' in e:
            out['cases'] = {k: self.place(x, l, lines, step, False) for k, x in e['cases'].items()}
        if 'other_unit' in e:
            out['other_unit'] = dict(e['other_unit'], **{'if': dict(e['other_unit']['if'], at=list(self.fl.where[e['other_unit']['if']['at']]))})
        for k in ('is', 'key', 'of', 'sign', 'plus', 'enc', 'first_line', 'other_lines', 'zone', 'other'):
            if isinstance(e.get(k), dict):
                out[k] = self.place(e[k], l, lines, step, False)
        if e['as'] == 'listed':   # the other list holds numbers of lines of this one
            recs = [v[:4] for s in self.S.values() for v, _ in s.recs[e['list']]]   # as Columns.lines_of() reads them; of these bytes as many as are ever used
            out['holds'] = {'at': list(self.fl.lists[e['list']]['where'][0]), 'w': next(w for w in range(min(2, self.fl.width(l)), 5) if all(not any(v[w:]) for v in recs)), 'order': 'little', 'first': 0}
            del out['key'], out['column']
        return out

    def too_fine(self, e, l, lines, step):
        """a number with fewer decimals than the file can have, and all codes of the samples need no more: what the CPS does with others isn't known"""
        if e['as'] != 'number' or e['decimals'] is None or any(k in e for k in ('figures', 'conversion', 'other_unit')) or Fraction(*e['mul']) * 10**e['decimals'] % 1 == 0:
            return e
        vecs = [s.vec for s in self.S.values()] if l is None else [v for s in self.S.values() for v, _ in s.recs[l]]
        exact = all((code(v, move(e, k * step) if k else e) * Fraction(*e['mul']) + Fraction(*e['add'])) * 10**e['decimals'] % 1 == 0 for v in vecs for k in range(lines))
        return dict(e, no_finer=True) if exact else e

    def run(self):
        fl, co = self.fl, self.co
        self.lengths()
        self.whole_bytes()
        for x in fl.fields.values():   # numbers shown with fewer figures than the file has: how far were they off?
            e = x['enc']
            if e and e['as'] == 'number' and 'figures' in e:
                off = [abs(code(self.S[n].vec, e) * Fraction(*e['mul']) + Fraction(*e['add']) - Fraction(v)) / Fraction(*e['mul']) for n, v in x['facts'].items()]
                e['within'] = int(max(off))
        self.same_file()
        out = collections.OrderedDict()
        out['files'] = 'AnyTone AT-D578UV CPS, .rdt'
        out['letters'] = 'cp1252'
        out['structure'] = fl.nodes
        out['check'] = self.checks()
        out['mode'] = self.mode()
        out['fields'] = [self.field(k, x) for k, x in sorted(fl.fields.items()) if not x.get('list') and not x.get('table')]
        self.two_on_one_place(out['fields'])
        out['lists'] = {l: self.list_of(l) for l in fl.lists}
        out['tables'] = self.tables()
        out['unknown'], out['constant'] = self.left()
        self.filling(out)
        out['no_value'] = self.idle()
        for l, x in out['lists'].items():
            if x.get('behind', {}).get('of_line'):
                item = next(n for n in self.fl.nodes if n['id'] == x['behind']['node'])['item'][0]
                out['no_value'].append({'list': l, 'at': [item['id'], 0], 'bytes': x['behind']['bytes'], 'only_if_line': True})
        for part in ('lists', 'tables'):
            for l, x in out[part].items():
                if x.get('columns'):   # AES and ARC4: the names of these exports have no spaces
                    h = HEADERS.get(l) or HEADERS[l.replace(' ', '')]
                    if len(h) != 1:
                        raise SystemExit('%s: the first line of the export has %d forms' % (l, len(h)))
                    x['header'] = list(min(h))
        out['exported_twice'] = self.twice
        self.short_numbers(out)
        self.long_lists(out)
        Boxes(self, out).run()
        out = renumber(json.loads(json.dumps(out)))
        out['unknown_when'] = unknown_when(out)
        return out

    def short_numbers(self, out):
        """a number of which only two or three values were seen, and behind it bytes that are 0 in all samples and belong to nothing: they may be its upper bytes"""
        zero = {(x['at'][0], x['at'][1] + i) for x in out['constant'] if not x['list'] and 'bits' not in x for i in range(x['bytes']) if x['value'][2 * i:2 * i + 2] == '00'}
        for l, x in out['tables'].items():
            for c in x.get('columns', []):
                e = c.get('enc')
                if e and e['as'] == 'number' and 1 < e['w'] < 4 and e.get('order') == 'little' and c['values_seen'] <= 3:
                    n = 0
                    while e['w'] + n < 4 and (e['at'][0], e['at'][1] + e['w'] + n) in zero:
                        n += 1
                    if n:
                        e['zero_behind'], c['sure'] = n, 'likely'
                        self.log('  %s %s: only %d values; %d zero byte(s) behind it' % (l, c['name'], c['values_seen'], n))

    def long_lists(self, out):
        """lists with more lines than two bytes can count: which bits beside the number were never seen in use, and what names a line of such a list with two bytes only?"""
        zero = {(x['list'], x['at'][0], x['at'][1] + i) for x in out['constant'] if 'bits' not in x for i in range(x['bytes']) if x['value'][2 * i:2 * i + 2] == '00'}
        for l, x in out['lists'].items():
            size = next((n['w'] for n in out['structure'] if n['id'] == x['node'] and n['t'] == 'block'), 0)
            if size:   # the size in front of the records: how many of its bytes were seen in use?
                most, name = max((self.block_size(s, x['node'], next(n for n in out['structure'] if n['id'] == x['node'])), s.name) for s in self.S.values())
                x['most_bytes'] = {'size': most, 'sample': name}
            if x['number'] and 'more' in x['number']:
                item = next(n for n in out['structure'] if n['id'] == x['node'])['item'][0]['id']
                never = next((c['bits'] for c in out['constant'] if c['list'] == l and c['at'] == [item, x['number']['more']['at']] and 'bits' in c and c['value'] == '00'), 0)
                x['number']['more']['never_set'] = never
                x['number']['split'] = self.fl.split[l]

        def short(l, e, to):
            """lists can be longer than the lines that the samples name here: then the bytes behind the number, which are 0 in all samples, are taken as its upper ones, as in all other numbers of the file. That isn't shown"""
            w, need = e['w'], next(n for n in range(1, 5) if out['check']['highest_place'][to] <= 256**n)
            i = next(k for k, y in enumerate(self.fl.lists[l]['where']) if list(y) == e['at'])
            named = max(code(v, {'at': i, 'w': w}) for s in self.S.values() for v, _ in s.recs[l]) + 1 - e['first']
            if named > 256**(need - 1) or w > need:   # each byte was seen in use
                return
            if any((l, e['at'][0], e['at'][1] + k) not in zero for k in range(w, need)):
                e['highest_named'], e['no_room'] = named, True   # the bytes behind the number aren't always 0, so they can't be taken as a part of it: with few samples it stays as it is, only likely
                x = {'list': l, 'of': to, 'at': e['at'], 'w': w, 'first': e['first'], 'highest_named': named}
                out['check']['named_up_to'] += [x] if x not in out['check']['named_up_to'] else []
                self.log('  %s: names lines of %s, the highest is %d; how a line is written that needs more bytes isn\'t shown' % (l, to, named))
                return
            e['w'], e['highest_named'] = need, named
            x = {'list': l, 'of': to, 'at': e['at'], 'w': need, 'first': e['first'], 'highest_named': named}
            if x not in out['check']['named_up_to']:
                out['check']['named_up_to'].append(x)
                out['constant'] = [dict(c, at=[c['at'][0], e['at'][1] + need], bytes=c['at'][1] + c['bytes'] - e['at'][1] - need, value=c['value'][2 * (e['at'][1] + need - c['at'][1]):]) if c['list'] == l and c['at'][0] == e['at'][0] and e['at'][1] <= c['at'][1] < e['at'][1] + need else c for c in out['constant']]
                out['constant'] = [c for c in out['constant'] if c['bytes'] > 0]
                self.log('  %s: names lines of %s, the highest is %d: %d bytes taken for the number, %d of them never seen in use' % (l, to, named, need, need - next(n for n in range(1, 5) if named <= 256**n)))

        def walk(l, e):
            if isinstance(e, dict):
                if e.get('as') == 'ref' and e['list'] != l:
                    short(l, e, e['list'])
                if e.get('as') == 'listed':
                    short(e['list'], e['holds'], l)
                for y in e.values():
                    walk(l, y)
            elif isinstance(e, list):
                for y in e:
                    walk(l, y)
        out['check']['named_up_to'] = []
        for l, x in out['lists'].items():
            walk(l, [x.get('columns'), x['fields']])
        for f in (f for l in out['lists'].values() for f in l['fields']):
            if f['enc'] and f['enc']['as'] == 'ref' and 'highest_named' in f['enc']:
                f['sure'] = 'likely'

    @staticmethod
    def block_size(s, node, nd):
        """what stands in front of the records of this sample: the bytes of all records and the one behind them"""
        n = nd['tail']
        for r in s.tree[node]:
            for x in nd['item']:
                n += x['n'] if x['t'] == 'bytes' else -(-sum(len(v) + 1 for v in r[x['id']]) * x['bits'] // 8)
        return n

    def two_on_one_place(self, fields):
        """two settings can't be in the same bits: where that is found, at least one of them is wrong and neither counts as sure"""
        users = collections.defaultdict(list)
        for f in fields:
            e = f['enc']
            if e and 'at' in e:
                for i in range(e['at'][1], e['at'][1] + e.get('w', 1)):
                    users[e['at'][0], i].append((f, e.get('mask', 255), e.get('by')))
        n = 0
        for us in users.values():
            for (f, m, by), (g, k, by2) in itertools.combinations(us, 2):
                names = ['%s: %s' % (x['window'], x['field']) for x in (f, g)]
                if m & k and by != names[1] and by2 != names[0]:
                    for x, other in ((f, names[1]), (g, names[0])):
                        if x['sure'] == 'sure':
                            x['sure'] = 'likely'
                        x['same_place_as'] = other
                    n += 1
                    self.log('  TWO SETTINGS ON ONE PLACE: %s, %s' % tuple(names))
        self.log('  settings that share a place: %d' % n)

    # -- bytes that hold the length of a text
    def lengths(self):
        self.length = []
        fl = self.fl
        for l, L in fl.lists.items():
            for i in range(len(L['where'])):
                for x in L['texts']:
                    pairs = {(v[i], len(r[x['id']])) for s in self.S.values() for v, r in s.recs[l]}
                    top = max((b for _, b in pairs), default=0)
                    if len(pairs) > 1 and all(a == b or b == top < a for a, b in pairs) and len({a for a, b in pairs if a == b}) > 1:
                        self.length.append({'at': list(L['where'][i]), 'text': x['id'], 'list': l, **({'cut_at': top} if any(a > b for a, b in pairs) else {})})   # a text that was too long and was cut: the number is that of the uncut one
                        self.used[l].add(i)
        for nd in fl.nodes:
            if nd['t'] == 'text':
                i = [k for k in range(len(fl.where)) if all(s.vec[k] == len(s.tree[nd['id']]) for s in self.S.values())]
                if len(i) == 1 and len({len(s.tree[nd['id']]) for s in self.S.values()}) > 2:
                    self.length.append({'at': list(fl.where[i[0]]), 'text': nd['id'], 'list': None})
                    self.used[None].add(i[0])
            if nd['t'] == 'opt':
                for x in nd['then']:
                    if x['t'] == 'text':
                        pairs = {(s.tree[nd['id']]['code'], len(s.tree[nd['id']][x['id']])) for s in self.S.values() if s.tree[nd['id']]}
                        if len(pairs) > 1 and all(a == b for a, b in pairs):
                            self.length.append({'at': [nd['id'], 0], 'text': x['id'], 'list': None})
                            self.used[None].add(fl.where.index((nd['id'], 0)))

    def open_texts(self):
        """texts that never were as long as they can be: whether the closing zero is there at full length isn't known"""
        fl = self.fl
        limit = {}   # node -> letters that the window takes
        for (w, f), x in fl.fields.items():
            m = re.search(r'up to (\d+) characters', (fl.SV.get(w, {}).get(f) or {}).get('text', ''))
            if m and x['enc'] and x['enc']['as'] in ('text', 'line_text'):
                n = x['enc']['node']
                limit[n if isinstance(n, str) else [k for k in n if k][-1]] = int(m.group(1))
        out = {}
        for l, L in fl.lists.items():
            for x in L['texts']:
                long = max((len(r[x['id']]) for s in self.S.values() for _, r in s.recs[l]), default=0)
                x['longest_seen'] = long
                if x['max'] and long and all(len(r[x['id']]) == x['max'] for s in self.S.values() for _, r in s.recs[l]):
                    x['always_full'] = True
                if x['max'] is None and x.get('len') != 'before' and long < limit.get(x['id'], 999):
                    x['open'] = True
                    out[x['id']] = long
        for nd in fl.nodes:
            for x in [nd] if nd['t'] == 'text' else nd['then'] if nd['t'] == 'opt' else []:
                if x['t'] == 'text':
                    long = max(len(s.tree[nd['id']] if nd is x else (s.tree[nd['id']] or {}).get(x['id'], b'')) for s in self.S.values())
                    x['longest_seen'] = long
                    if x['max'] and long and all(len(t) == x['max'] for s in self.S.values() for t in [s.tree[nd['id']] if nd is x else (s.tree[nd['id']] or {}).get(x['id'])] if t is not None):
                        x['always_full'] = True   # then nothing shows whether a shorter one would be closed by a 0 or filled up
                        self.log('  %s was never shorter than %d letters' % (': '.join(x.get('field', [x['id']])), long))
                    if x['max'] is None and x.get('len') != 'before' and long < limit.get(x['id'], 999):
                        x['open'] = True
                        out[x['id']] = long
        self.log('  texts that were never seen at full length: %s' % out)

    def signature(self):
        """runs of bytes that are the same in all samples and have a word in them"""
        out, fl = [], self.fl
        k = 0
        while k < len(fl.where):
            n = k
            while n < len(fl.where) and fl.where[n][0] == fl.where[k][0] and len({s.vec[n] for s in self.S.values()}) == 1 and 32 < self.S[next(iter(self.S))].vec[n] < 127:
                n += 1
            if n - k >= 4:
                out.append({'at': list(fl.where[k]), 'text': next(iter(self.S.values())).vec[k:n].decode()})
                self.used[None].update(range(k, n))
            k = max(n, k + 1)
        return out

    def checks(self):
        """what tells a good file from a damaged one"""
        fl = self.fl
        self.open_texts()
        size = next((dict(node=n['id'], less=n['filesize']) for n in fl.nodes if 'filesize' in n), None)
        i = 0
        for k, (n, o) in enumerate(fl.where):
            if size and n == size['node']:
                self.used[None].add(k)
        order = [l for l, L in fl.lists.items() if L['node']['item'][0].get('place') and all(a < b for s in self.S.values() for p in [fl.places(s, l)] for a, b in zip(p, p[1:]))]
        for l, L in fl.lists.items():
            pl = L['node']['item'][0].get('place')
            if pl:
                self.used[l].update(range(pl.get('at', 0), pl.get('at', 0) + pl['w']))
                if 'more' in pl:
                    self.used[l].add(pl['more']['at'])
                    self.who[l][pl['more']['at']].add((pl['more']['mask'], ()))
        far = {l: max((p for s in self.S.values() for p in fl.places(s, l)), default=0) for l in fl.lists}
        twice = {l: any(len(set(p)) < len(p) for s in self.S.values() for p in [fl.places(s, l)]) for l in fl.lists}
        return {'size': size, 'signature': self.signature(), 'ascending': order, 'highest_place': far, 'lengths': self.length, 'never_twice': [l for l in fl.lists if not twice[l]]}

    def mode(self):
        """model and frequency mode: from the samples in which Model Information was used"""
        text = re.search(r'## Model.*?\n(.*?)\n## ', open(os.path.join(self.root, 'anytone-rdt-d578uv-survey.md'), encoding='utf-8').read(), re.S).group(1).replace('\n', ' ')
        names = [(a.strip(), b) for a, b in re.findall(r'((?:[A-Z][A-Za-z0-9 /]*)?Mode)[: ]+(0\d+)', text)]
        facts = {}
        for n, s in self.S.items():
            for q in s.steps:
                if q[0] == 'band':
                    facts[n] = q[2]
        got = []
        for i in range(len(self.fl.where)):
            by = collections.defaultdict(set)
            for n, k in facts.items():
                by[k].add(self.S[n].vec[i])
            if len(by) > 2 and all(len(v) == 1 for v in by.values()) and len({min(v) for v in by.values()}) == len(by):
                got.append((i, {k: min(v) for k, v in by.items()}))
        if len(got) != 1:
            raise SystemExit('frequency mode: %d places' % len(got))
        i, codes = got[0]
        if len(names) != len(codes) or any(int(names[k][1]) != c for k, c in codes.items()):
            raise SystemExit('frequency mode: the codes are not the numbers in the names %s %s' % (names, codes))
        self.used[None].add(i)
        ranges = {}
        for n, k in facts.items():
            m = re.search(r'\[(.*)\]', self.S[n].title[-1], re.S) if self.S[n].title else None
            if m:
                ranges[str(codes[k])] = m.group(1).split(':', 1)[1]
        for s in self.S.values():   # nothing else changes it
            if s.name not in facts and s.vec[i] != codes[0]:
                raise SystemExit('frequency mode of ' + s.name)
        return {'at': list(self.fl.where[i]), 'codes': {str(codes[k]): '%s:%s' % names[k] for k in sorted(codes)}, 'ranges': ranges, 'seen': len(codes), 'samples': sorted(facts)[:3] + ['... %d in all' % len(facts)]}

    @staticmethod
    def values_by_sample(facts):
        out = {}
        for m, v in facts.items():
            out.setdefault(m if isinstance(m, str) else m[0], str(v))
        return out

    def evidence(self, facts):
        """sample -> value: up to three samples to name. They are different files, those that set one thing alone come first, and they show different values where there are any"""
        names = sorted((n for n in facts if not self.S[n].of), key=lambda n: (not n.startswith('single'), n))
        first, values, files = [], set(), set()
        for n in names:   # one for each value
            f = self.S[n].sha
            if len(first) < 3 and f not in files and facts[n] not in values:
                first.append(n)
                values.add(facts[n])
                files.add(f)
        for n in names:
            if len(first) < 3 and self.S[n].sha not in files:
                first.append(n)
                files.add(self.S[n].sha)
        n = len({self.S[n].sha for n in names})
        return first + (['... %d different files in all' % n] if n > 3 else [])

    # -- one field of a window
    def field(self, key, x, l=None, lines=1, step=0):
        fl = self.fl
        d = fl.SV.get(key[0], {}).get(key[1]) or {}
        e = x['enc']
        vals = {str(v) for v in x['facts'].values()}
        out = {'window': key[0], 'field': key[1], 'values_seen': len(vals)}
        names = sorted({n if isinstance(n, str) else n[0] for n in x['facts']})
        out['samples'] = self.evidence({n: next(str(v) for m, v in x['facts'].items() if (m if isinstance(m, str) else m[0]) == n) for n in names} if len(names) < 9 else self.values_by_sample(x['facts']))
        if e and e['as'] == 'line':
            e = self.with_missing(key, e) if key not in LIST_BY else e
            if key in SHOWS_NUMBER:
                e = dict(e, shown=0)
            e = dict(e, place_shown_by=self.evidence({n: '' for n in e['place_shown_by']})[:3])
            if key in LIST_BY and fl.fields[key[0], LIST_BY[key][0]]['enc']:
                other, lists, shown = LIST_BY[key]
                o = fl.fields[key[0], other]['enc']
                if all(int.from_bytes(self.S[n].vec[e['at']:e['at'] + e['w']], 'little') + 1 - e['first'] == int(t) for n, t in shown.items() if n in self.S):   # the pictures, against the place found from the records
                    m = {str(k): self.with_missing(key, dict(e, list=l), (o['at'], k)) if l else {'as': 'const', 'text': ''} for t, l in lists.items() for k in [o['texts'].index(t) + o['first']]}
                    e = {'as': 'case', 'at': o['at'], 'w': 1, 'cases': m, 'by': key[0] + ': ' + other}
            out['enc'] = self.place(e)
            out['sure'] = 'sure' if x['enc']['place_shown_by'] and x['enc']['seen'] > 2 and not x['also'] else 'likely'
            out['judge'] = 'window'
            return out
        if x.get('ref') and e and e['as'] == 'choice' and not l:
            r = self.reference(key, x)
            if r:
                out['enc'] = self.place(r)
                out['sure'] = r.pop('sure', 'sure')
                out['enc'].pop('sure', None)
                out['judge'] = 'window'
                return out
        if e and e['as'] == 'table_line':
            out['enc'], out['judge'] = self.place(e, l), 'window'
            out['sure'] = 'sure' if len(e['means']) == 1 and not x['also'] else 'unknown, but where all readings agree'
            return out
        if e and e['as'] in ('choice', 'tick') and 'texts' in e and isinstance(e['texts'], list):
            unit = e.get('mask', 255) & -e.get('mask', 255)
            seen = sorted({code(self.S[n].vec if isinstance(n, str) else self.rec(n, l, step), e) // unit for n in x['facts'] if isinstance(n, str) or self.rec(n, l, step)})
            out['codes_seen'] = len(seen)
        if e and e['as'] == 'choice' and 'texts' not in e:
            e = dict(e, texts=None)
        if not e and len(vals) == 1:   # the same in all samples, so its place can't be found
            out['always_seen'] = next(iter(x['facts'].values()))
        out['enc'] = self.place(e, l, lines, step)
        if e and e['as'] == 'chars' and not l and 'tab' not in e and any(s.marked.get((key[0], 1, key[1])) == '\t' and s.vec[e['at']:e['at'] + e['w']] == b'\t' for s in self.S.values()):   # a box out of which a tab was copied
            out['enc']['tab'] = True
        if e and isinstance(e.get('at'), int):   # its own place isn't another one
            x['also'] = [i for i in x['also'] if i != e['at']]
        out['sure'] = 'unknown' if not e else 'likely' if x['also'] or out['values_seen'] < 2 and e['as'] != 'tick' or e['as'] == 'choice' and e.get('texts') and out.get('codes_seen', 0) < len(e['texts']) or e['as'] == 'case' and any(c.get('seen', 0) < 5 and 'only_empty' not in c for c in e['cases'].values()) else 'sure'
        if x['also']:
            out['also_possible'] = [list((fl.lists[l]['where'] if l else fl.where)[i]) for i in x['also'][:6]]
        if x.get('overruled'):
            out['overruled'] = {n[0]: list(v) for n, v in sorted(x['overruled'].items())}
        out['judge'] = 'typed' if key in TYPED else 'window'
        if not l and e:
            cols = []
            for c, y in self.co.tables_at.get('APRS', {}).get('fields', {}).items():
                if key[0] == 'APRS' and y['enc'] and y['enc']['as'] != 'const':
                    cols += [c.replace('#', str(y['first'] + k)) for k in range(y['lines']) if overlap(e, move(y['enc'], k * y['step']))]
            if cols:
                out['judge'], out['column'] = 'export', cols[0]
                if len(cols) > 1:
                    out['columns'] = cols
                out['same_words'] = self.same_words('APRS', cols, {(n, 1): v for n, v in x['facts'].items()})
        return out

    def same_words(self, l, cols, facts):
        """does the window have the same text as the cell of the export? A tick is no text"""
        for (n, line), v in facts.items():
            R = self.S[n].exp.get(l)
            if R and isinstance(v, str) and (len(cols) > 1 or R[line][R[0].index(cols[0])] != v):
                return False
        return True

    def rec(self, n, l, step):
        if l is None:
            a = min(x['enc']['at'] for x in self.co.tables_at['GPSRoaming']['fields'].values() if x['enc'])
            return self.S[n[0]].vec
        for p, (v, _) in zip(self.fl.places(self.S[n[0]], l), self.S[n[0]].recs[l]):
            if p == n[1]:
                return v

    def ranked(self, s, l):
        """list -> line, if a code didn't count places but the lines that exist"""
        f = self.co.lines_of(s)
        return lambda t: {k + 1: r for k, (_, r) in enumerate(sorted(f(t).items()))} if t == l else f(t)

    def same_file(self):
        """files that another build opened and saved without a change have been exported twice. What differs then isn't in the file. The lines of a column that is explained by another list are looked at one by one: does it only happen where that list has no such line?"""
        out, files = collections.defaultdict(list), 0
        for d in sorted(x for x in os.listdir(self.root) if x.startswith('opened-by-')):
            for f in sorted(os.listdir(os.path.join(self.root, d, 'samples'))):
                name = f[:-4].split('-', 1)[1]
                s = self.S.get(name)
                if not s or not s.exp or open(os.path.join(self.root, d, 'samples', f), 'rb').read() != s.data:
                    continue
                files += 1
                for l, R in s.exp.items():
                    Q = shared_rows(os.path.join(self.root, d, 'exports', f[:-4], l + '.CSV'))
                    if Q is R:
                        continue
                    for a, b in zip(R[1:], Q[1:]):
                        for c, (x, y) in enumerate(zip(a, b)):
                            if x != y:
                                out[l, c].append((name, d, int(a[0]), x, y))
                    if len(Q) != len(R):
                        out[l, None].append((name, d, None, len(R), len(Q)))
        self.log('  %d files were exported by two builds; not the same: %s' % (files, {k: len(v) for k, v in out.items()}))
        self.twice = {'files': files, 'differences': [{'list': l, 'column': c, 'cells': len(v), 'samples': sorted({x[0] for x in v})} for (l, c), v in out.items()]}
        for (l, c), v in out.items():
            e = self.co.columns[l][c]['enc'] if l in self.co.columns and c is not None else None
            if e and e['as'] == 'same_line' and all(p not in self.co.lines_of(self.S[n])(e['list']) for n, _, p, _, _ in v):
                e['other'] = None   # not in the file

    def whole_bytes(self):
        """the same for columns of exports: a table on some bits of a byte whose other bits vary and belong to nothing"""
        for l, C in self.co.columns.items():
            vecs = [v for s in self.S.values() for v, _ in s.recs[l]]
            taken = collections.Counter()
            more = (self.fl.lists[l]['node']['item'][0].get('place') or {}).get('more')
            if more:   # the highest bits of the number of the line
                taken[more['at']] |= more['mask']
            for c in C:
                for i, m, _ in self.users(c['enc']) if c['enc'] else ():
                    taken[i] |= m
            for k, c in enumerate(C):
                e = c['enc']
                if not e or e['as'] != 'table' or e.get('mask', 255) == 255 or len({v[e['at']] & ~taken[e['at']] for v in vecs}) < 2:
                    continue
                codes = collections.defaultdict(set)
                for r, row in self.co.pairs(l):
                    codes[r.vec[e['at']]].add(row[k])
                if all(len(x) == 1 for x in codes.values()):
                    c['enc'] = {'as': 'table', 'at': e['at'], 'w': 1, 'codes': {str(a): min(x) for a, x in sorted(codes.items())}, 'seen': e['seen']}
                    self.log('  %s %s: the whole byte: %s' % (l, c['name'], c['enc']['codes']))

    def not_a_count(self, e, l, own):
        """samples that show that a code is the place of a line, not its number among the lines that exist"""
        out = set()
        if own:   # a column of an export
            cs, t = own
            for r, text in cs:
                f = r.lines(l)
                if list(f) == list(range(1, len(f) + 1)):
                    continue
                g = {k + 1: x for k, (_, x) in enumerate(sorted(f.items()))}
                try:
                    if value(e, Record(r.vec, r.tree, r.place, lambda q: g if q == l else r.lines(q), r.own)) != text:
                        out.add(id(f))
                except Unknown:
                    out.add(id(f))
            return len(out)
        gone = set(self.co.hiddens.get(l) or ())
        for s in self.S.values():   # a window: a code that changed, and that has a line as a place but not as a count
            p = [x for x in sorted(self.fl.places(s, l)) if x not in {b for _, b in gone}]
            if not s.base or not p or p == list(range(1, len(p) + 1)):
                continue
            c = code(s.vec, e)
            if c != code(self.S[s.base].vec, e) and c + 1 - e['first'] in p and c + 1 - e['first'] > len(p):
                out.add(s.name)
        return sorted(out)

    def reference(self, key, x):
        """a drop-down that shows lines of a list"""
        fl = self.fl
        lead, l, tail = x['ref']
        if l == 'members of the zone':
            k = fl.fields[key[0], key[1].replace('Channel', 'Zone')]['enc']
            if k and k['as'] == 'line':
                k = self.with_missing((key[0], key[1].replace('Channel', 'Zone')), k)
            if k and all(v[1] == self.S[n].vec[x['enc']['at']] for n, v in x['facts'].items()):
                return {'as': 'member', 'at': x['enc']['at'], 'w': 1, 'zone': k, 'words': {'0': lead[0]}, 'list': 'Zone', 'of': None, 'first': 1, 'seen': x['enc']['seen'], 'sure': 'sure' if len({code(self.S[n].vec, k) for n in x['facts']}) > 2 and x['enc']['seen'] > 2 else 'likely', **self.beyond(key, x['enc']['at'], k)}
        return None

    def with_missing(self, key, e, where=None):
        """a line of a list, with what the box shows if the file names one that isn't there"""
        rule, names = self.fl.shown_for_missing(key, e, where) if not e.get('only') else (None, [])
        if rule and GONE.get(key, rule) != rule:
            raise SystemExit('%s: %s: the pictures and the records don\'t agree about a line that is missing' % key)
        if rule or key in GONE:
            e = dict(e, gone=rule or GONE[key], **({'gone_shown_by': names[:4]} if rule else {}))
        return e

    def beyond(self, key, at, zone):
        """a member of a zone, where the zone has fewer members than the number in the file: what does the box show?"""
        refs = next((k for k, c in enumerate(self.co.columns.get('Zone', [])) if c['enc'] and c['enc']['as'] == 'refs'), None)
        what = collections.defaultdict(list)
        for n, s in self.S.items():
            t = s.shown.get((key[0], 1, key[1]))
            if t is None or refs is None:
                continue
            Z = self.co.lines_of(s)('Zone')
            z = Z.get(code(s.vec, zone) + 1 - zone['first']) or (Z[min(Z)] if Z and zone.get('gone') == 'first' else None)
            if z and s.vec[at] > len([m for m in z[refs].split('|') if m]):
                what[t].append(n)
        if len(what) != 1:
            return {}
        t, names = next(iter(what.items()))
        return {'beyond': t, 'beyond_shown_by': names[:4]}

    # -- a list
    def list_of(self, l):
        fl, co = self.fl, self.co
        L = fl.lists[l]
        nd = L['node']
        out = {'node': nd['id'], 'number': nd['item'][0].get('place'), 'most_records': max(len(s.recs[l]) for s in self.S.values()), 'records_seen': sum(len(s.recs[l]) for s in self.S.values())}
        if L.get('behind'):
            self.used[l].update(range(L['behind'][0], L['behind'][0] + L['behind'][1]))
            out['behind'] = {'node': L['behind'][2], 'bytes': L['behind'][1]}
            if any(e['as'] == 'by_line' for c in co.columns.get(l, []) for e in parts_of(c['enc'])):
                # texts found by the number of the line: what stands behind the closing 0, and in entries whose number no line has?
                k, tails, spare = nd['item'][0]['place'], set(), 0
                for s in self.S.values():
                    there = {line_code(r[nd['item'][0]['id']], k) + 1 - k['first'] for _, r in s.recs[l]}
                    for i, r in enumerate(s.tree[L['behind'][2]], 1):
                        b = b''.join(x for x in r.values() if isinstance(x, bytes))
                        if 0 in b:
                            tails |= set(b[b.index(0):])
                        spare += i not in there and any(b)
                out['behind'].update({'of_line': True, 'zeros_behind_text': tails == {0}, 'left_over': spare})
                self.log('  %s: names by the number of the line; behind the closing 0: %s; %d names without a line' % (l, sorted(tails)[:5], spare))
        if l in co.columns:
            out['columns'] = []
            for c in co.columns[l]:
                e = self.place(c['enc'], l)
                refs = [r for r in parts_of(c['enc']) if r['as'] in ('ref', 'refs')]
                if refs and refs[0]['list'] in fl.lists:
                    c['shown_by'] = self.not_a_count(c['enc'], refs[0]['list'], ([(r, row[len(out['columns'])]) for r, row in co.pairs(l)], None))
                if e and e['as'] == 'const':   # the same in all samples, so its place can't be found: unknown
                    out['columns'].append({'name': c['name'], 'enc': None, 'values_seen': c['values'], 'always_seen': e['text'], 'sure': 'unknown'})
                    continue
                out['columns'].append({'name': c['name'], 'enc': e, 'values_seen': c['values'], **({'files_that_show_a_place': c['shown_by']} if 'shown_by' in c else {}), 'sure': 'likely' if c.get('shown_by') == 0 else 'unknown' if not e else 'sure'})
            shown = {p for p in co.always[l]}
            out['always_shown'] = self.always(l, shown) if shown else {}
            out['not_exported'] = sorted({p for _, p in co.hiddens[l]})
        if l in NO_RECORD:
            out['without_record'] = {'lines': NO_RECORD[l][0], 'shows': {self.window_of(l) + ': ' + f: v for f, v in NO_RECORD[l][1].items()}}
        out['fields'] = []
        for k, x in fl.fields.items():
            if x.get('list') != l:
                continue
            f = self.field(k, x, l)
            if 'column' in x:
                f['column'], f['judge'] = x['column'], 'export'
                cells_ = [(v, self.co.lines_of(self.S[n])(l).get(row)) for (n, row), v in x['facts'].items() if isinstance(v, str)]
                f['same_words'] = all(r is None or r[x['column']] == v for v, r in cells_)
                f['sure'] = out['columns'][x['column']]['sure']
            out['fields'].append(f)
        usual = [collections.Counter(t).most_common(1)[0][0] for t in zip(*(r for s in self.S.values() for r in s.exp.get(l, [()])[1:]))] if l in SHOWN_AS else []
        for name, c in SHOWN_AS.get(l, {}).items():
            out['fields'].append({'window': 'Hot Key', 'field': name, 'enc': None, 'column': c, 'judge': 'export', 'sure': out['columns'][c]['sure'], 'values_seen': out['columns'][c]['values_seen'], 'samples': self.evidence({s.name: next(r[c] for r in s.exp[l][1:] if r[c] != usual[c]) for s in self.S.values() if any(r[c] != usual[c] for r in s.exp.get(l, [()])[1:])})})
        return out

    @staticmethod
    def window_of(l):
        return next(w for w, x in LINES.items() if x == l)

    def always(self, l, shown):
        """lines that the export has although the file has no record of them"""
        co = self.co
        H = co.columns[l]
        out = {}
        for p in sorted(shown):
            rows = [list(r) for r in co.always[l][p]]
            line = []
            for c in range(len(H)):
                ts = {r[c] for r in rows}
                e = H[c]['enc']
                line.append('record' if e and e['as'] in ('by_line', 'line_of', 'same_line') else ts.pop() if len(ts) == 1 else None)
            out[str(p)] = line
        return out

    # -- tables with a fixed number of lines
    def tables(self):
        out = {}
        for l, T in self.co.tables_at.items():
            t = out[l] = {'lines': T['lines'], 'exported': True, 'columns': []}
            if T['numbered'] is not None:   # the first column only counts the lines
                t['columns'].append({'name': T['numbered'], 'enc': {'as': 'place'}, 'step': 0, 'values_seen': T['lines'], 'sure': 'sure'})
            for name, key, line in T['shape']:
                x = T['fields'][key]
                e = x['enc']
                one = line is not None
                if e and 'at' in e and self.fl.where[e['at']][0] != self.fl.where[e['at'] + (x['lines'] - 1) * x['step']][0]:   # every line has a part of its own
                    t['columns'].append({'name': name, 'encs': [self.place(move(e, k * x['step'])) for k in range(x['lines'])], 'values_seen': x['values'], 'sure': 'sure'})
                    continue
                if e and e['as'] == 'const':
                    t['columns'].append({'name': name, 'enc': None, 'step': 0, 'values_seen': x['values'], 'always_seen': e['text'], 'sure': 'unknown'})
                    continue
                e2 = self.place(e, None, x['lines'], x['step'])
                if e2 and one and 'at' in e2:
                    e2 = dict(e2, at=[e2['at'][0], e2['at'][1] + (line - x['first']) * x['step']])
                t['columns'].append({'name': name, 'enc': e2, 'step': 0 if one else x['step'], 'values_seen': x['values'], 'sure': 'sure' if e else 'unknown'})
        for (w, f), x in sorted(self.fl.fields.items()):
            if 'table' not in x:
                continue
            t = out.setdefault(x['table'], {'lines': x.get('lines'), 'exported': False, 'columns': []})
            y = dict(x)
            if x.get('ref'):
                y['ref'] = None
                if len(x.get('column') or ()) == 1 and 'texts' not in x['enc']:   # lines of a list: the number that the export has
                    y['enc'] = self.co.tables_at[x['table']]['fields'][x['column'][0]]['enc']
            if x['enc'] and x.get('empty'):
                t['empty'], t['line_bytes'] = x['empty'], x['step']
            g = self.field((w, f), y, None, x.get('lines') or 1, x['step'])
            g['step'] = x['step']
            if x.get('column'):
                g['judge'], g['columns'] = 'export', x['column']
                g['same_words'] = self.same_words(x['table'], [c for c in x['column'] if c in self.co.tables_at[x['table']]['fields']] or x['column'], x['facts'])
            t.setdefault('fields', []).append(g)
        return out

    def filling(self, out):
        """bytes and bits that only fill up: what stands in them in all samples"""
        SEEN.clear()
        for s in self.S.values():
            read(self.fl.nodes, s.data, 0, {})
        pads = set().union(*[v for k, v in SEEN.items() if k[0] == 'padding'] or [{None}])
        out['check']['padding'] = pads.pop() if len(pads) == 1 else None   # bits behind the last letter of packed texts
        out['check']['tails'] = {}
        out['check']['tab_in'] = sorted({k[1] for k in SEEN if k[0] == 'tab'})   # texts in which a sample has a tab
        for k, v in SEEN.items():
            if k[0] == 'tail':
                out['check']['tails'].setdefault(k[1], {})['with records' if k[2] else 'without records'] = sorted(x.hex() for x in v)
        out['check']['unused_texts'] = []   # packed texts that no column and no field shows
        for l, L in self.fl.lists.items():
            shown = {(e['node'], e['k']) for c in self.co.columns.get(l, []) for e in parts_of(c['enc']) if e['as'] == 'packed'}
            shown |= {(e['node'], e['k']) for x in self.fl.fields.values() if x.get('list') == l for e in parts_of(x['enc']) if e['as'] == 'packed'}
            for x in L['packed']:
                for k in range(x['n']):
                    if (x['id'], k) not in shown:
                        out['check']['unused_texts'].append({'list': l, 'node': x['id'], 'k': k, 'values': sorted({r[x['id']][k].decode() for s in self.S.values() for _, r in s.recs[l]})[:5]})
        out['check']['between_members'] = []
        for l in self.co.columns:
            done = set()
            for c in self.co.columns[l]:
                for e in parts_of(c['enc']):
                    if e['as'] == 'refs' and e['step'] > e['w'] and e['node'] not in done:
                        done.add(e['node'])
                        for o in set(range(e['step'])) - set(range(e['off'], e['off'] + e['w'])):
                            vals = {r[e['node']][k] for s in self.S.values() for _, r in s.recs[l] for k in range(o, len(r[e['node']]), e['step'])}
                            out['check']['between_members'].append({'list': l, 'node': e['node'], 'step': e['step'], 'byte': o, 'values': sorted(vals)})

    def idle(self):
        """bytes that belong to a field only when another one has a certain value, and digits that are too small to be shown"""
        out = []
        for l in [None] + list(self.fl.lists):
            where = self.fl.lists[l]['where'] if l else self.fl.where
            last = None
            for i, us in sorted(self.who[l].items()):
                conds = {c for _, c in us}
                if () in conds:
                    last = None
                    continue
                key = tuple(sorted(conds))
                if last and last[0] == key and last[1] == i - 1 and where[i][0] == where[i - 1][0]:
                    out[-1]['bytes'] += 1
                else:
                    out.append({'list': l, 'at': list(where[i]), 'bytes': 1, 'used_only_if': [[{'at': list(where[a]), 'mask': m, 'codes': list(c)} for a, m, c in cs] for cs in key]})
                last = (key, i)
        for l, i, w, fig, dec in dict.fromkeys(self.coarse):
            if (l, i) not in self.exact:
                where = self.fl.lists[l]['where'] if l else self.fl.where
                out.append({'list': l, 'at': list(where[i]), 'bytes': w, 'rounded_to': '%d figures' % fig if fig else '%d decimals' % dec})
        return out

    # -- step 3: everything else
    def left(self):
        unknown, constant = [], []
        for l in [None] + list(self.fl.lists):
            where = self.fl.lists[l]['where'] if l else self.fl.where
            vecs = [s.vec for s in self.S.values()] if l is None else [v for s in self.S.values() for v, _ in s.recs[l]]
            runs = []
            for i, us in sorted(self.who[l].items()):
                rest = 255
                for m, _ in us:
                    rest &= ~m
                if rest and vecs and i in self.used[l] and not any(list(where[i]) == x['at'] and x['list'] == l for x in self.length):
                    vals = collections.Counter(v[i] & rest for v in vecs)
                    e = {'list': l, 'at': list(where[i]), 'bytes': 1, 'bits': rest}
                    if len(vals) > 1:
                        unknown.append(dict(e, values={str(k): n for k, n in vals.most_common(12)}))
                    else:
                        constant.append(dict(e, value='%02x' % min(vals)))
            for i in range(len(where)):
                if i in self.used[l]:
                    continue
                vals = collections.Counter(v[i] for v in vecs)
                kind = len(vals) > 1
                if runs and runs[-1]['kind'] == kind and runs[-1]['to'] == i - 1 and where[i][0] == where[i - 1][0] and not kind:
                    runs[-1]['to'], runs[-1]['value'] = i, runs[-1]['value'] + '%02x' % min(vals)
                else:
                    runs.append({'kind': kind, 'from': i, 'to': i, 'value': '%02x' % min(vals), 'vals': vals})
            for r in runs:
                e = {'list': l, 'at': list(where[r['from']]), 'bytes': r['to'] - r['from'] + 1}
                if r['kind']:
                    e['values'] = {str(k): n for k, n in sorted(r['vals'].items(), key=lambda x: (-x[1], x[0]))[:12]}
                    if l is None:
                        usual = r['vals'].most_common(1)[0][0]
                        e['samples'] = sorted(n for n, s in self.S.items() if s.vec[r['from']] != usual and not s.of)[:6]
                    unknown.append(e)
                else:
                    e['value'] = r['value']
                    t = bytes.fromhex(r['value'])
                    if len(t) > 2 and all(32 <= x < 127 for x in t):
                        e['text'] = t.decode()
                    constant.append(e)
        return unknown, constant


# ---------------------------------------------------------------- step 3b: boxes that don't show what the export or the survey has

class Unsettled(Exception):
    """the pictures that are there don't decide"""


class Boxes:
    """Finds from the pictures of SHOWN what a box shows: a line of another list, the first member, a text that depends on a second setting, a word for a number. Works on the layout with its places; every rule has to give the text of every picture, else the run stops. What no picture shows stays unknown, and so does a field for which the pictures leave more than one rule (this happens only if samples are missing)."""

    def __init__(self, layout, out):
        self.layout = layout
        self.out, self.fl, self.co, self.S, self.log = out, layout.fl, layout.co, layout.S, layout.log
        self.records, self.gaps, self.known = {}, {}, {}
        self.index = {l: {tuple(p): i for i, p in enumerate(self.fl.lists[l]['where'] if l else self.fl.where)} for l in [None] + list(self.fl.lists)}

    def run(self):
        self.pics = {p: (n, *w) for n, s in self.S.items() for p, w in s.pics.items()}
        self.no_record, self.aside, self.for_all = {}, set(), None
        for key, shown in SHOWN.items():
            f, l, step = self.find(key)
            facts, there, aside = [], [], []
            shown = {t: names.split() for t, names in shown.items()}
            if key == ('Channel', 'Talk Around(Simplex)'):   # source: the records of the samples tick-*
                for x in self.S.values():
                    for p, (_, t) in x.first.items():
                        shown[t].append(p)
            for text, names in shown.items():
                for name in names:
                    s, row = self.picture(key, name)
                    if s is None:   # a run without this sample
                        continue
                    if l and row not in self.record(s, l):
                        there.append((row, text))
                        continue
                    vec, tree = self.record(s, l)[row] if l else (s.vec, s.tree)
                    facts.append((s, row, vec, tree, text, name, step * (row - 1)))
            if there:
                self.no_record[key] = there
            e = self.place_of(f, l)
            if not facts and f['judge'] == 'export' and not there:   # without these samples nothing says that the box shows something else than the export
                continue
            ref = (self.fl.fields.get(key) or {}).get('ref')
            kind = e['as'] if e else None
            how = self.depends if key in DEPENDS else self.content if key in CONTENT_BY else self.case if kind == 'case' else self.member if kind == 'ref' and any(c['enc'] and c['enc']['as'] == 'refs' for c in self.out['lists'][l]['columns']) else self.line if ref else self.words
            try:
                if not e or not facts:
                    raise Unsettled('no place' if not e else 'no picture')
                f['enc'] = how(key, e, l, facts)
            except Unsettled as x:
                self.log('  %s: %s: not settled: %s' % (*key, x))
                f['enc'], f['sure'] = None, 'unknown'
                for k in ('column', 'columns', 'same_words'):
                    f.pop(k, None)
                f['judge'] = 'window'
                continue
            if any(x['fewest'] == 1 for x in f['enc'].get('evidence', ())):   # a rule from one line: that nothing else of that line matters isn't shown
                f['sure'] = 'likely'
            aside = f['enc'].pop('after_the_focus', [])
            self.aside |= {x['picture'] for x in aside}
            if aside:
                f['set_aside'] = aside
                self.log('  %s: %s: taken after the focus had moved, and not used: %s' % (*key, ', '.join(x['picture'] for x in aside)))
            alike = key in DEPENDS and f.get('same_words') is True and f['enc']['of']['as'] != 'tick' and not any('shows' in r for r in f['enc']['rules'])
            f['judge'], f['pictures'] = 'export' if alike else 'window', [x[5] for x in facts if x[5] not in self.aside][:1] + [x[5] for x in facts if x[5] not in self.aside][-2:]
            if l and isinstance(f.get('column'), int):
                f['same_words'] = alike
            if 'columns' in f:
                f['same_words'] = False
            self.log('  %s: %s: %d pictures: %s' % (*key, len(facts), json.dumps({k: v for k, v in f['enc'].items() if k not in ('of', 'at', 'w', 'seen')}, ensure_ascii=False)[:300]))
        self.always()
        self.without_number()
        self.missing_cases()
        self.missing_zones()
        self.missing_words()
        self.behind_gaps()
        self.out['lists']['Channel']['window_lines'] = self.last_windows()

    def last_windows(self):
        """The two lines at the end of the channels have a window each. Do they follow the rules of the other channels? Only the pictures of LAST_SHOWN say it; those of both lines are taken together. For a box with a line of another list: the cases (the line is there, a word, a missing line in this or that place). For the others: each text has to be what the rule of the other channels gives. A box that shows at least LAST_TEXTS different texts, or all that it has, follows its rule for every text; else only the texts of the pictures are known. Where the rule looks at other settings, only the parts of the rule that a picture has are known"""
        x = self.out['lists']['Channel']
        y, wrong = {'pictures': [], 'lines': [CHANNEL_LINES - 1, CHANNEL_LINES], 'fields': {}}, []
        for name, own in LAST_SHOWN.items():
            if name not in self.pics:
                continue
            n, w, row = self.pics[name]
            s = self.S[n]
            y['pictures'].append(name)
            vec, tree = self.record(s, 'Channel')[row]
            texts = dict(LAST_ALL, **own)
            names = {f['field'] for f in x['fields']}
            if names != set(texts):
                raise SystemExit('%s: fields without a text, or the other way round: %s' % (name, names ^ set(texts)))
            for f in x['fields']:
                key, t = f['window'] + ': ' + f['field'], texts[f['field']]
                t = {'ticked': True, 'not ticked': False}.get(t, t)
                e = self.place_of(f, 'Channel')
                if e is None:   # with fewer samples: nothing can be said about it here either
                    continue
                g = y['fields'].setdefault(key, {'seen': []})
                if e['as'] in ('ref', 'line'):
                    c, L = self.code(e, 'Channel', vec), self.lines(s, e['list'])
                    k = c + 1 - e['first']
                    word = e['words'].get(str(c))
                    case = 'word: ' + word if word is not None else 'there' if k in L else missing_case(k, sorted(L), False) if L else 'empty list'
                    column = e['shown'] if e['as'] == 'line' else e['column']
                    should = word if word is not None else L[k][column] if k in L else None
                    if should is not None and should != t:
                        wrong.append('%s: %s: the picture has %r, the file %r' % (name, key, t, should))
                    g.update({a: e[a] for a in ('at', 'w', 'list', 'first', 'words')})
                    other = next((o for o in g['seen'] if o['case'] == case), None)
                    one = {'case': case, **({} if k in L or word is not None or L and t == L[min(L)][column] else {'text': t})}   # with a line that is missing the first one of the list, whatever its name is
                    if other not in (None, one):
                        wrong.append('%s: %s: the picture has %r, another one of this case something else' % (name, key, t))
                else:
                    have, part = self.last_rule(f, e, s, row, vec)
                    if have != t:
                        wrong.append('%s: %s: the picture has %r, the rule of the other channels gives %r' % (name, key, t, have))
                    one = {'text': t, **({'part': part} if part is not None else {})}
                if one not in g['seen']:
                    g['seen'].append(one)
        if wrong:
            raise SystemExit('\n'.join(wrong))
        for key, g in y['fields'].items():
            if 'list' in g:
                continue
            f = next(f for f in x['fields'] if f['window'] + ': ' + f['field'] == key)
            e, texts = self.place_of(f, 'Channel'), list(dict.fromkeys(json.dumps(o['text']) for o in g['seen']))
            base = e['of'] if e['as'] == 'shown_by' else e
            try:
                all_ = len(set(self.texts(base).values())) if base['as'] in ('choice', 'tick', 'table') else None
            except Unsettled:
                all_ = None
            if len(texts) >= LAST_TEXTS or len(texts) == all_:
                g['texts'], parts = len(texts), sorted({o['part'] for o in g['seen'] if 'part' in o})
                g['seen'] = [{'part': p} for p in parts]
        self.log('  windows of the last two channels: %d pictures; boxes that follow the rule of the other channels for every text: %d of %d' % (len(y['pictures']), sum('texts' in g for g in y['fields'].values()), len(y['fields'])))
        return {str(p): y for p in y['lines']}

    def last_rule(self, f, e, s, row, vec):
        """(what the rule of the other channels gives for this record, which part of the rule: the number in `rules`, or the code on which the case depends; None if there is only one)"""
        if e['as'] == 'shown_by':
            own, _ = self.last_rule(f, e['of'], s, row, vec)
            for k, r in enumerate(e['rules']):
                if (own in r['own'] or '*' in r['own']) and all((self.code(w, 'Channel', vec) in w['codes']) == (w['is'] == 'in') for w in r['where']):
                    return r.get('shows', own), k
            return None, None
        if e['as'] == 'case':
            c = self.code(e, 'Channel', vec)
            return self.last_rule(f, e['cases'][str(c)], s, row, vec)[0], c
        if f.get('same_words') and isinstance(f.get('column'), int) and e['as'] != 'tick':
            return self.co.lines_of(s)('Channel')[row][f['column']], None
        if e['as'] in ('choice', 'tick', 'table'):
            return self.texts(e).get(self.code(e, 'Channel', vec)), None
        if e['as'] == 'table_line':   # 0: the word; else a number of the table
            c = self.code(e, 'Channel', vec)
            number = next(x for x in self.out['tables'][e['table']]['fields'] if x['field'] == e['shown'])
            return (str(self.code(number['enc'], None, s.vec, (c - 1) * number['step'])) if c else e['lead'][0]), min(c, 1)
        return value(e, Record(None, self.record(s, 'Channel')[row][1], None, self.co.lines_of(s), None)) if e['as'] in ('text', 'const') else self.number(e, vec), None

    def number(self, e, vec):
        """the text of a number, a letter or a code of a layout with its places"""
        flat = dict(e, at=self.index['Channel'][tuple(e['at'])])
        return value(flat, Record(vec, None, None, None, None))

    def place_of(self, f, l):
        """the field's own encoding, else that of its column"""
        return f['enc'] or (self.out['lists'][l]['columns'][f['column']]['enc'] if l and isinstance(f.get('column'), int) else None)

    # -- pictures and records
    def find(self, key):
        for l, x in self.out['lists'].items():
            for f in x['fields']:
                if (f['window'], f['field']) == key:
                    return f, l, 0
        for t, x in self.out['tables'].items():
            for f in x.get('fields', []):
                if (f['window'], f['field']) == key:
                    return f, None, f['step']
        raise SystemExit('no field %s: %s' % key)

    def picture(self, key, name):
        if ':' in name:
            p, line = name.split(':')
            return self.S.get(max((n for n in self.S if p.startswith(n + '-')), key=len, default=None)), int(line)
        if name not in self.pics:
            return None, 0
        n, w, row = self.pics[name]
        if WINDOWS[w] != key[0]:
            raise SystemExit('%s isn\'t a picture of %s' % (name, key[0]))
        return self.S[n], row

    def record(self, s, l):
        if (s.name, l) not in self.records:
            self.records[s.name, l] = dict(zip(self.fl.places(s, l), s.recs[l]))
        return self.records[s.name, l]

    def first_gap(self, s, l):
        """the first number that no record has"""
        if (s.name, l) not in self.gaps:
            there = self.record(s, l)
            self.gaps[s.name, l] = next(n for n in itertools.count(1) if n not in there)
        return self.gaps[s.name, l]

    def lines(self, s, q):
        """lines of a list by their numbers; of one that isn't exported only the numbers"""
        return self.co.lines_of(s)(q) if q in s.exp or q not in self.fl.lists else {p: [str(p)] for p in self.fl.places(s, q)}

    def code(self, e, l, vec, step=0):
        i = self.index[l][tuple(e['at'])] + step
        c = int.from_bytes(vec[i:i + e.get('w', 1)], e.get('order', 'little'))
        return c & e['mask'] if 'mask' in e else c

    @staticmethod
    def texts(e):
        """code -> text, of a setting with choices"""
        if e['as'] == 'tick':
            return {e['on']: True, e['off']: False}
        if e['as'] == 'choice':
            if not e.get('texts'):
                raise Unsettled('the words of the setting on which it depends aren\'t known')
            m = e.get('mask', 255)
            return {(i + e['first']) * (m & -m if 'mask' in e else 1): t for i, t in enumerate(e['texts'])}
        return {int(c): t for c, t in e.get('codes', e.get('words', {})).items()}

    # -- a line of another list
    def line(self, key, e, l, facts):
        lead, _, tail = self.fl.fields[key]['ref']
        fits = []
        for q in list(self.fl.lists) + [t for t in self.co.tables_at]:
            for first in (1, 0):
                for column in range(max((len(r) for s, *_ in facts for r in self.lines(s, q).values()), default=0)):
                    r = self.try_line(e, l, facts, q, first, column)
                    if r:
                        fits.append(r)
        fits = [r for r in fits if not self.uncounted(key, r, lead, tail)]
        if len({r['list'] for r in fits}) > 1 or not fits and len({self.code(e, l, x[2], x[6]) for x in facts}) < 3:
            raise Unsettled('lines of %s' % ' or '.join(sorted({r['list'] for r in fits})))
        if not fits:
            raise SystemExit('%s: %s: lines of which list? %s' % (*key, fits))
        r = min(fits, key=lambda r: r['shown'])
        words, seen = sorted(set(r['words'].values())), collections.defaultdict(list)
        for s, row, vec, tree, text, name, step in facts:   # for a box of a table; for the others missing_cases looks at all pictures
            n, there = self.code(e, l, vec, step) + 1 - r['first'], sorted(self.lines(s, r['list']))
            if there and n not in there and str(self.code(e, l, vec, step)) not in r['words']:
                seen[missing_case(n, there, False)].append(name)
        if seen:
            r['gone_in_shown_by'] = {k: some_names(v) for k, v in sorted(seen.items())}
            r['gone_in'] = sorted(seen)
        r.update(lead=[], tail=[t for t in tail if t in words])
        return r

    def try_line(self, e, l, facts, q, first, column):
        empty, words, gone, good = set(), {}, [], set()
        for s, row, vec, tree, text, name, step in facts:
            c, L = self.code(e, l, vec, step), self.lines(s, q)
            n = c + 1 - first
            if n in L:
                if len(L[n]) <= column or L[n][column] != text:
                    return None
                good.add(n)
            else:
                gone.append((c, text, L[min(L)][column] if L else None))
        if len(good) < 2:
            return None
        for c in {c for c, _, _ in gone}:   # a code that stands for a word: the same one everywhere, also if the list is empty, and the first line is another one
            ts = {t for d, t, _ in gone if d == c}
            if len(ts) == 1 and all(c >= d for d, _, _ in gone) and ts != {''} and any(x is not None and x != t for d, t, x in gone if d == c):
                words[str(c)] = ts.pop()
        rest = [(t, x) for c, t, x in gone if str(c) not in words]
        empty = {t for t, x in rest if x is None}
        rest = [(t, x) for t, x in rest if x is not None]
        rule = None
        if rest:
            rule = 'first' if all(t == x for t, x in rest) else rest[0][0] if len({t for t, _ in rest}) == 1 else 'none'
        if rule == 'none' or len(empty) > 1:
            return None
        return {'as': 'line', 'at': e['at'], 'w': e['w'], 'order': 'little', 'list': q, 'first': first, 'shown': column, 'words': words, 'seen': len(good), **({'gone': rule} if rule is not None else {}), **({'empty': empty.pop()} if empty else {})}

    def uncounted(self, key, r, lead, tail):
        """the records say how many choices a box had: as many as the list has lines?"""
        bad = 0
        for ref, v in self.fl.fields[key]['facts'].items():
            s = self.S[ref[0]]
            if isinstance(v, tuple) and v[0] == '#' and not s.edits:
                bad += v[2] != len(lead) + len(tail) + len(self.lines(s, r['list']))
        return bad

    # -- a line that is named and that isn't there, or is no member: the box of a record with members
    def member(self, key, e, l, facts):
        """Which cases have a picture, and what does the box show in each? The first member that is there, or a text. Where other rules give the same in all pictures of a case ("the lowest member", "the next one"), they are kept under `or`: the box is known only if all of them agree"""
        refs = next(c['enc'] for c in self.out['lists'][l]['columns'] if c['enc'] and c['enc']['as'] == 'refs')
        by = collections.defaultdict(list)
        for s, row, vec, tree, text, name, step in facts:
            L = self.co.lines_of(s)(e['list'])
            c = self.code(e, l, vec)
            k, v = c + 1 - e['first'], tree[refs['node']]
            all_ = [int.from_bytes(v[j:j + refs['w']], refs['order']) + 1 - refs['first'] for j in range(refs['off'], len(v), refs['step'])]
            if str(c) in e['words'] or k in L and k in all_:
                if (e['words'].get(str(c)) or L[k][e['column']]) != text:
                    raise SystemExit('%s: %s: %s' % (*key, name))
                continue
            case = NO_MEMBER if k in L else missing_case(k, sorted(L), False) if L else 'empty list'
            by[case].append((c, other_members(k, all_, L), lambda n, L=L: L[n][refs['column']], text, name))
        instead = {}
        for case, x in sorted(by.items()):
            some, none = [y for y in x if y[1]], [y for y in x if not y[1]]
            r = instead[case] = {}
            if some:
                ways = [w for w in WAYS if not (w == 'next' and case == NO_MEMBER) and all(w not in m or t(m[w]) == text for _, m, t, text, _ in some)]
                texts = {y[3] for y in some}
                if len(texts) == 1 and not any(t(n) == text for _, m, t, text, _ in some for n in m.values()):
                    r.update(shows='text', text=texts.pop())
                elif 'first' in ways:
                    r.update(shows='first member', **({'or': ways[1:]} if ways[1:] else {}))
                else:
                    raise SystemExit('%s: %s: what is shown for %s? %s' % (*key, case, ways))
                r['pictures'] = some_names(y[4] for y in some)
                if case == NO_MEMBER:
                    r['codes'] = sorted({y[0] for y in some})
            if none:
                if len({y[3] for y in none}) != 1:
                    raise SystemExit('%s: %s: several texts without any member' % key)
                r['without_members'] = {'text': none[0][3], 'pictures': some_names(y[4] for y in none), **({'codes': sorted({y[0] for y in none})} if case == NO_MEMBER else {})}
        return dict(e, missing=None, members=refs, instead=instead)

    # -- words for some codes of a number
    def words(self, key, e, l, facts):
        by = collections.defaultdict(set)
        for s, row, vec, tree, text, name, step in facts:
            by[self.code(e, l, vec, step)].add(text)
        words = {}
        for c, ts in by.items():
            if len(ts) > 1:
                raise SystemExit('%s: %s: code %d has several texts' % (*key, c))
            if ts != {show(c * Fraction(*e['mul']) + Fraction(*e['add']), e['decimals'])}:
                words[str(c)] = ts.pop()
        return dict(e, words=dict(e.get('words', {}), **words))

    # -- a case in which the box always shows the same, though the file has different texts
    def case(self, key, e, l, facts):
        by = collections.defaultdict(list)
        for s, row, vec, tree, text, name, step in facts:
            by[self.code(e, l, vec)].append((text, tree))
        cases = dict(e['cases'])
        for c, x in by.items():
            node = cases[str(c)]['node'][-1]
            ts, have = {t for t, _ in x}, {tree[node] for _, tree in x}
            if len(ts) != 1:
                raise SystemExit('%s: %s: case %d has several texts' % (*key, c))
            if have != {t.encode() for t in ts}:
                cases[str(c)] = {'as': 'const', 'text': ts.pop(), 'seen': len(x)}
        return dict(e, cases=cases)

    # -- the list depends on another setting
    def content(self, key, e, l, facts):
        by = self.find((key[0], CONTENT_BY[key]))[0]
        kind = by['enc']['of'] if by['enc'] and by['enc']['as'] == 'shown_by' else self.place_of(by, l)
        if not kind:
            raise Unsettled('the setting that it depends on has no place')
        zero = {x[4] for x in facts if self.code(e, l, x[2]) == 0}
        if not zero:
            raise Unsettled('no picture with the code 0')
        if len(zero) != 1:
            raise SystemExit('%s: %s: code 0 shows %s' % (*key, zero))
        words, cases = {'0': zero.pop()}, {}
        for t in sorted({self.code(kind, l, x[2]) for x in facts}):
            mine = [x for x in facts if self.code(kind, l, x[2]) == t and self.code(e, l, x[2])]
            if mine and {x[4] for x in mine} == {words['0']}:   # a type without texts: whatever the number is, the box shows the word for none
                cases[str(t)] = {'as': 'const', 'text': words['0'], 'seen': len({self.code(e, l, x[2]) for x in mine}), 'pictures': some_names(x[5] for x in mine)}
                continue
            fits = []
            for q in self.fl.lists if mine else ():
                for first in (1, 0):
                    for column in range(1, max((len(r) for x in mine for r in self.lines(x[0], q).values()), default=0)):
                        rows = [(x, self.code(e, l, x[2]) + 1 - first, self.lines(x[0], q)) for x in mine]
                        gone = [(x, n, L) for x, n, L in rows if n not in L]   # a text that isn't there any more: the word for none
                        if len(gone) < len(rows) and all(x[4] == words['0'] for x, n, L in gone) and all(len(L[n]) > column and L[n][column] == x[4] for x, n, L in rows if n in L):
                            by = collections.defaultdict(list)
                            for x, n, L in gone:
                                by[missing_case(n, sorted(L), False) if L else 'empty list'].append(x[5])
                            fits.append({'as': 'ref', 'at': e['at'], 'w': e['w'], 'order': 'little', 'list': q, 'column': column, 'first': first, 'words': words, 'missing': None, 'seen': len({x[4] for x, n, L in rows if n in L}), **({'instead': {k: {'shows': 'text', 'text': words['0'], 'pictures': some_names(v)} for k, v in sorted(by.items())}} if by else {})})
            if len(fits) > 1:
                raise Unsettled('type %d: lines of %s' % (t, ' or '.join(x['list'] for x in fits)))
            if mine and not fits:
                raise SystemExit('%s: %s: type %d: lines of which list? %s' % (*key, t, fits))
            cases[str(t)] = fits[0] if fits else {'as': 'table', 'at': e['at'], 'w': e['w'], 'codes': words, 'seen': 1}
        return {'as': 'case', 'at': kind['at'], 'w': 1, 'cases': cases, 'by': '%s: %s' % (key[0], CONTENT_BY[key])}

    # -- a text that depends on a second setting of the record
    def dimension(self, key, l, name, kind):
        """a setting that a box depends on, with its place"""
        if kind in ('beside', 'apart'):
            return {'by': CONTACTS[2], 'kind': kind, 'one': self.one_of_all(l), 'texts': {}}
        if kind == 'its number':
            o = self.one_of_all(l)
            return {'by': o['own']['by'], 'kind': kind, 'enc': o['own']['number'], 'texts': {}}
        if kind.startswith('line, '):   # and what the line has in this column
            d = self.dimension(key, l, name, 'line')
            q = self.out['lists'][d['enc']['list']]['columns']
            k = next(k for k, c in enumerate(q) if c['name'] == kind[6:])
            more = {'one': self.one_of_all(d['enc']['list'])} if d['enc']['list'] == CONTACTS[0][0] and kind[6:] == CONTACTS[1] and self.shown_for_all() else {}
            return dict(d, split={'column': k, 'name': kind[6:], **more}, types=sorted(set(self.texts(q[k]['enc']).values())) + ([CONTACTS[2] + BESIDE] if more else []))
        f = next((f for f in self.out['lists'][l]['fields'] if f['field'] == name), None)
        x = f['enc'] if f and f['enc'] else next((c['enc'] for k, c in enumerate(self.out['lists'][l]['columns']) if (k == f.get('column') if f else c['name'] == name)), None)   # some settings have only a column of the export
        if not x:
            raise Unsettled('%s, on which it depends, has no place' % name)
        if f and x['as'] == 'shown_by' and isinstance(f.get('column'), int) and f.get('same_words') is False:   # the words of its window aren't always those of the code: those of the export are
            c = self.out['lists'][l]['columns'][f['column']]
            e = c['enc']
            words = {k: show(k * Fraction(*e['mul']) + Fraction(*e['add']), e['decimals']) for k in self.texts(x['of'])} if e['as'] == 'number' else self.texts(e)
            return {'by': 'export column "%s"' % c['name'], 'kind': kind, 'enc': e, 'texts': words}
        x = x['of'] if x['as'] == 'shown_by' else x
        only = {}
        if x['as'] == 'case':   # the place names a line of the list only for one kind of record; for the others it holds something else
            c, y = next((c, y) for c, y in x['cases'].items() if y['as'] == 'ref')
            g, kinds = next((g, e) for g in self.out['lists'][l]['fields'] for e in [self.place_of(g, l)] if e and e['as'] == 'table' and e['at'] == x['at'])
            only, x = {'only': {'by': '%s: %s' % (g['window'], g['field']), 'at': x['at'], 'w': x['w'], 'code': int(c), 'text': kinds['codes'][c]}}, y
        return {'by': '%s: %s' % (key[0], name) if f else 'export column "%s"' % name, 'kind': kind, 'enc': x, 'texts': self.texts(x), **only}

    def one_of_all(self, l):
        """the All Call whose number the windows show for every All Call: where a record has its type and its number, in this list and in the one that counts for both"""
        def parts(q):
            e, n = (next(c['enc'] for c in self.out['lists'][q]['columns'] if c['name'] == x) for x in (CONTACTS[1], self.column_of(q)))
            return {'type': {'at': e['at'], 'w': e['w'], 'mask': e['mask'], 'code': next(int(c) for c, t in e['codes'].items() if t == CONTACTS[2])}, 'number': {'at': n['at'], 'w': n['w'], 'code': self.shown_for_all()}}
        first = CONTACTS[0][0]
        return {'list': first, **parts(first), 'own': {'list': l, 'by': 'export column "%s"' % self.column_of(l), **parts(l)}}

    def column_of(self, q):
        """the name of the column with the number of a contact"""
        x = self.out['lists'][q]
        k = next(f.get('column') for f in x['fields'] if f['field'] == CONTACTS[3])
        if k is None:   # this box isn't settled itself
            raise Unsettled('the number of a contact in %s' % q)
        return x['columns'][k]['name']

    def shown_for_all(self):
        """the number that windows show for an All Call instead of its own one: the same one in all pictures; 0 if no picture shows another number than that of the record, as in a run with fewer samples"""
        if self.for_all is None:
            got = collections.defaultdict(set)
            for q in CONTACTS[0]:
                x = self.out['lists'][q]
                key = next((f['window'], f['field']) for f in x['fields'] if f['field'] == CONTACTS[3])
                e, n = (next(c['enc'] for c in x['columns'] if c['name'] == y) for y in (CONTACTS[1], self.column_of(q)))
                for t, names in SHOWN[key].items():
                    for name in names.split():
                        s, row = self.picture(key, name)
                        vec = self.record(s, q)[row][0] if s and row in self.record(s, q) else None
                        if t and vec and self.texts(e).get(self.code(e, q, vec)) == CONTACTS[2] and t != str(self.code(n, q, vec)):
                            got[t].add((s.name, row))
            if got and (len(got) != 1 or len(next(iter(got.values()))) < 2):
                raise Unsettled('the number that is shown for an All Call: %s' % {t: len(x) for t, x in got.items()})
            self.for_all = int(next(iter(got), 0))
        return self.for_all

    def beside(self, o, s, row, l, vec):
        """one of BESIDE_STATES: where is the All Call with the number that is shown for all?"""
        has = lambda x, q, v: self.code(x, q, v) == x['code']
        if not has(o['own']['type'], l, vec):
            return 'no All Call'
        holders = [p for p, (v, _) in self.record(s, o['list']).items() if has(o['number'], o['list'], v)]
        if any(not has(o['type'], o['list'], self.record(s, o['list'])[p][0]) for p in holders):
            return 'another type'
        if len(holders) > 1:
            return 'several'
        if holders:
            return 'this line' if holders == [row] else 'another line'
        here = l != o['list'] and any(p != row and has(o['own']['number'], l, v) for p, (v, _) in self.record(s, l).items())
        return 'none there, one here' if here else 'none'

    @staticmethod
    def never(l, own, dims, c):
        """states that exclude each other: these needn't have a picture"""
        at = {d['kind']: x for d, x in zip(dims, c)}
        x, n = at.get('beside'), at.get('its number')
        if 'apart' in at:
            k = next(k for k, d in enumerate(dims) if not d['kind'])
            return at['apart'] > 0 and dims[k]['texts'][c[k]] != CONTACTS[2]
        if x is None:
            return False
        if own != '*' and (own == CONTACTS[2]) != (x != 'no All Call'):
            return True
        one = next(d['one'] for d in dims if d['kind'] == 'beside')
        return l == one['list'] and (x == 'none there, one here' or (x, n) in (('none', 1), ('this line', 0), ('another line', 1)))

    def state(self, d, s, row, l, vec):
        """what this record has for the setting: its code, or 0 and 1, or the name of a state"""
        if d['kind'] == 'beside':
            return self.beside(d['one'], s, row, l, vec)
        if d['kind'] == 'apart':
            return place_of(self.beside(d['one'], s, row, l, vec))
        c = self.code(d['enc'], l, vec)
        if d['kind'] == 'its number':
            return int(c == d['enc']['code'])
        if d['kind'] == 'line':   # the names of LINE_STATES
            if 'only' in d and self.code(d['only'], l, vec) != d['only']['code']:
                return 'other'
            L = self.lines(s, d['enc']['list'])
            n = c + 1 - d['enc']['first']
            o = d['split'].get('one') if 'split' in d and n in L else None   # a contact that is an All Call, and another one is the one whose number is shown for all
            far = BESIDE if o and self.beside(o, s, n, o['list'], self.record(s, o['list'])[n][0]) in APART else ''
            return 'none' if str(c) in d['enc']['words'] else 'there' + (': ' + L[n][d['split']['column']] + far if 'split' in d else '') if n in L else missing_case(n, sorted(L), False) if L else 'empty list'
        return int(c != 0) if d['kind'] else c

    def depends(self, key, e, l, facts):
        by, others = DEPENDS[key]
        if {k for _, k in by} & set(ANOTHER_RECORD) and not self.shown_for_all():   # then nothing says that another contact matters
            by = [x for x in by if x[1] not in ANOTHER_RECORD]
        dims, more = [self.dimension(key, l, *x) for x in by], [self.dimension(key, l, x, '') for x in others]
        base = e['is'] if e['as'] == 'listed' else e
        own_all = list(self.texts(base).values()) + ([e['listed']] if e['as'] == 'listed' else []) or ['*']   # '*': a number; all of them alike

        def own_of(s, row, vec):
            return '*' if own_all == ['*'] else self.co.lines_of(s)(l)[row][self.find(key)[0]['column']] if e['as'] == 'listed' else self.texts(base).get(self.code(base, l, vec))
        with_pictures = collections.defaultdict(set)
        met, late = [], []   # (its own text, the text of the picture, record, bytes, how good the picture is)
        domain = [tuple(y for x in LINE_STATES for y in (['there: ' + t for t in d['types']] if x == 'there' and 'split' in d else [x])) + (('other',) if 'only' in d else ()) if d['kind'] == 'line' else BESIDE_STATES if d['kind'] == 'beside' else (0, 1, 2) if d['kind'] == 'apart' else (0, 1) if d['kind'] else tuple(sorted(d['texts'])) for d in dims]
        everything, named = list(itertools.product(*domain)), []
        cell = lambda s, row, vec, dims: tuple(self.state(d, s, row, l, vec) for d in dims)
        for s, row, vec, tree, text, name, step in facts:
            own = own_of(s, row, vec)
            if e['as'] == 'tick':
                text = {'ticked': True, 'not ticked': False}[text]
            if own == '*' and text == show(self.code(e, l, vec) * Fraction(*e['mul']) + Fraction(*e['add']), e['decimals']) and not any(d['kind'] == 'its number' and self.state(d, s, row, l, vec) for d in dims):   # with that number both texts would be the same
                text = own
            how = 'first' if name in s.first or name in s.opened or name in NOT_MOVED or ':' in name else 'other'   # before any key (in a table the first cell still has the focus); or perhaps after one or two Tabs: the script that compared the windows pressed them as long as a field didn't look as before OK (deviations, section 21)
            same, never = s.said.get(name, ((), ()))
            if how == 'other' and text != own and key[1] in same:   # at the first comparisons it looked as before OK, in the picture it doesn't: it changed when the focus moved
                late.append({'picture': name, 'line': row, 'shows': own_text(text), 'file': own_text(own)})
                continue
            if how == 'other' and any(a in self.pics and b in self.pics for a, b in STEADY.get(key[0], ())):
                how = 'steady'   # a Tab changes no other box in this window
            if key[1] in never:
                how = 'never'   # the record says that it didn't look as before OK at any comparison; the first one is before any Tab
            met.append((own, text, s, row, vec, how))
            named.append((name, own, cell(s, row, vec, dims)))
        if own_all == ['*']:   # one text instead of every number: a record that has just this number shows it too
            at = [cell(s, row, vec, dims) for own, text, s, row, vec, how in met]
            for c in set(at):
                other = {x[1] for x, d in zip(met, at) if d == c and x[1] != x[0]}
                if len(other) == 1:
                    t = other.pop()
                    met = [(x[0], t, *x[2:]) if d == c and x[0] == x[1] and t == show(self.code(e, l, x[4]) * Fraction(*e['mul']) + Fraction(*e['add']), e['decimals']) else x for x, d in zip(met, at)]
        turned = {text for own, text, *_ in met if own != text} - {own for own, text, *_ in met if own != text}   # what the box shows instead of other texts, and never replaces by another one

        def holds_for(own, c):
            """the choices of the settings for which a picture with c counts"""
            if key not in THROUGH:
                return [c]
            a, b = [[name for name, _ in by].index(f) for f in THROUGH[key]]
            shows_, texts = self.known[key[0], THROUGH[key][1]]
            clear = lambda t: own in turned or c[b] == 0 or all(shows_.get((o, (t,))) == o for o in texts)   # does the other box show what the file has?
            return [c[:a] + (t,) + c[a + 1:] for t in domain[a] if t == c[a] or clear(t) and clear(c[a])]   # where one of them isn't known to, a picture holds only for its own choice
        seen = collections.defaultdict(lambda: collections.defaultdict(set))
        best = collections.defaultdict(set)
        for own, text, s, row, vec, how in met:
            for c in holds_for(own, cell(s, row, vec, dims)):
                seen[own, c][text].add((s.name, row))
                best[own, c, text].add(how)
        for name, own, c in named:
            for d in holds_for(own, c):
                with_pictures[own, d].add(name)
        some, some_first = collections.defaultdict(set), collections.defaultdict(set)   # another text than its own: which records show it, and which of them before any key?
        for own, text, s, row, vec, how in met:
            for c in holds_for(own, cell(s, row, vec, dims)) if text != own else ():
                some[c, text].add((s.name, row))
                if how == 'first':
                    some_first[own, c, text].add((s.name, row))
        shows, why, narrow = {}, {}, {}   # (own text, values of the other settings) -> text, or why it isn't known; narrow: known only with the choices of the settings in "others" that the one line has
        backed = []
        for (own, c), ts in seen.items():
            if len(ts) > 1:
                raise SystemExit('%s: %s: the settings don\'t explain it: %s with %s: %s' % (*key, own, c, {t: sorted(x)[:3] for t, x in ts.items()}))
            t, x = next(iter(ts.items()))
            if t != own:
                n = sorted(x)[0]
                line = '%s (line %d)' % n
                if some_first[own, c, t] and len(some[c, t]) < 2:
                    vec = self.record(self.S[n[0]], l)[n[1]][0]
                    if c != cell(self.S[n[0]], n[1], vec, dims):
                        why[own, c] = 'only known for another %s, from one line: %s in %s' % (THROUGH[key][0], own_text(t), line)
                        continue
                    if not more:   # these settings are all that have to be looked at
                        shows[own, c] = t
                        backed.append({'own': own_text(own), 'shows': own_text(t), 'before_any_key': some_first[own, c, t], 'lines': x, 'example': line, 'never_as_before_ok': 'never' in best[own, c, t]})
                        continue
                    narrow[own, c] = t, [self.state(d, self.S[n[0]], n[1], l, vec) for d in more]
                    why[own, c] = 'known only for the choices of these settings that the one line has which shows it: %s in %s' % (own_text(t), line)
                    self.log('  %s: %s: %s with %s: %s only as in %s' % (*key, own, c, t, line))
                    continue
                sure = {'first', 'never', 'steady'}
                if len(some[c, t]) < 2 or not best[own, c, t] & sure and not any(best[o, d, u] & sure for o, d, u in list(best) if d == c and u == t):
                    why[own, c] = 'only %s it, with %s%s' % ('one record shows' if len(some[c, t]) < 2 else 'pictures that may have been taken after the focus had moved show', '%s: %s' % (own_text(t) if t else 'an empty box', line), ', and the picture was taken after the focus had moved' if len(some[c, t]) < 2 else '')
                    self.log('  %s: %s: %s with %s: %s' % (*key, own, c, why[own, c]))
                    continue
                backed.append({'own': own_text(own), 'shows': own_text(t), 'before_any_key': some_first[own, c, t], 'lines': x, 'example': line, 'never_as_before_ok': 'never' in best[own, c, t], **({'steady': len(STEADY[key[0]])} if best[own, c, t] <= {'steady'} else {})})
            shows[own, c] = t
        rules = []
        impossible = lambda o, c: self.never(l, o, dims, c)
        for box in self.boxes(list(shows), own_all, domain, lambda o, c: (shows[o, c] == o, None if shows[o, c] == o else shows[o, c]) if (o, c) in shows else None, impossible):
            o, c = next((o, c) for o in box[0] for c in itertools.product(*box[1]) if (o, c) in shows)
            rules.append({'own': box[0], 'where': self.where(dims, domain, box[1], box[0], impossible), **({} if shows[o, c] == o else {'shows': shows[o, c]}), 'pictures': some_names({p for q in box[0] for d in itertools.product(*box[1]) for p in with_pictures[q, d]})})
        for (o, c), (t, g) in sorted(narrow.items()):
            rules.append({'own': [o], 'where': self.where(dims + more, domain + [tuple(sorted(d['texts'])) for d in more], [(x,) for x in (*c, *g)]), 'shows': t, 'pictures': some_names(with_pictures[o, c])})
        missing = [(o, c) for o in own_all for c in everything if (o, c) not in shows and not impossible(o, c)]
        kind = lambda o, c: (1, why.get((o, c), 'no picture shows it')) if (o, c) not in shows else None
        not_seen = [{'own': box[0], 'where': self.where(dims, domain, box[1], box[0], impossible), 'why': next(k[1] for o in box[0] for c in itertools.product(*box[1]) for k in [kind(o, c)] if k and not impossible(o, c))} for box in self.boxes(missing, own_all, domain, kind, impossible)]
        # which choices of the settings that change nothing have no picture? All pictures of the window count, not only those of the table: the self-test compares each of them
        wide, pictured = dims + more, set()
        domain2 = domain + [tuple(sorted(d['texts'])) for d in more]
        for s in self.S.values():
            there = self.record(s, l)
            for row in {p for n, (w, p) in s.pics.items() if WINDOWS.get(w) == key[0] and n not in self.aside} & set(there):
                vec = there[row][0]
                pictured.add((own_of(s, row, vec), cell(s, row, vec, wide)))
        over = [(o, c + g) for o, c in shows for g in itertools.product(*domain2[len(dims):]) if (o, c + g) not in pictured]
        left_over = set(over)
        taken = [{'own': box[0], 'where': self.where(wide, domain2, box[1]), 'why': 'no picture has these settings together'} for box in self.boxes(over, own_all, domain2, lambda o, c: True if (o, c) in left_over else None)] if more or key in THROUGH else []
        self.known[key] = {**shows, **{k: t for k, (t, _) in narrow.items()}}, [x for x in own_all if x != self.texts(base).get(0)]
        return {'as': 'shown_by', 'of': e, 'rules': rules, 'not_seen': not_seen, 'seen': len(facts), **({'evidence': self.together(backed)} if backed else {}), **({'after_the_focus': late} if late else {}), **({'no_picture': taken} if taken else {})}

    @staticmethod
    def together(backed):
        """the evidence for all choices of the settings with which a text is shown as another one, as one entry; each line counts once"""
        out = {}
        for x in backed:
            y = out.setdefault((x['own'], x['shows'], bool(x['before_any_key']), 'steady' in x), {**x, 'before_any_key': set(), 'lines': set(), 'fewest': len(x['lines']), 'combinations': 0})
            y['before_any_key'] |= x['before_any_key']
            y['lines'] |= x['lines']
            y['fewest'] = min(y['fewest'], len(x['lines']))
            y['never_as_before_ok'] |= x['never_as_before_ok']
            y['combinations'] += 1
        return [{**y, 'before_any_key': len(y['before_any_key']), 'lines': len(y['lines'])} for y in out.values()]

    @staticmethod
    def boxes(cells_, owns, domain, kind, impossible=lambda o, c: False):
        """covers the cells with as few products of sets as it finds: [(own texts, (values, values ...))]. What is impossible may be in them"""
        out = []
        for o in owns:
            left = {c for p, c in cells_ if p == o}
            while left:
                best = None
                for c in sorted(left):
                    k, sides = kind(o, c), [[x] for x in c]
                    for even, d in itertools.product((False, True), range(len(domain))):   # as wide as possible, one setting after the other; what is impossible comes last
                        for x in domain[d]:
                            to = list(itertools.product(*sides[:d], [x], *sides[d + 1:])) if x not in sides[d] else []
                            if to and all(impossible(o, y) or kind(o, y) == k for y in to) and (even or not all(impossible(o, y) for y in to)):
                                sides[d].append(x)
                    n = len(left & set(itertools.product(*sides)))
                    if best is None or n > best[0]:
                        best = n, k, tuple(tuple(sorted(x)) for x in sides)
                left -= set(itertools.product(*best[2]))
                same = next((x for x in out if x[1:] == best[1:]), None)
                if same:
                    same[0].append(o)
                else:
                    out.append(([o], *best[1:]))
        return [(os, sides) for os, _, sides in out]

    def where(self, dims, domain, sides, owns=(), impossible=None):
        out = []
        for k, (d, all_, x) in enumerate(zip(dims, domain, sides)):
            if len(x) < len(all_) and d['kind'] in ('beside', 'apart'):
                own = d['one']['own']['list'] == d['one']['list']
                if d['kind'] == 'beside' and impossible:   # what can't be needn't be named
                    x = [y for y in x if not all(impossible(o, c) for o in owns for c in itertools.product(*sides[:k], [y], *sides[k + 1:]))]
                out.append({'by': d['by'], 'is': 'beside', **d['one'], **({'its_text_says_so': True} if list(owns) == [CONTACTS[2]] else {}), 'states': [k for k in BESIDE_STATES if (k if d['kind'] == 'beside' else place_of(k)) in x and not (own and k == 'none there, one here')]})
            elif len(x) < len(all_) and d['kind'] == 'its number':
                e = d['enc']
                out.append({'by': d['by'], 'at': e['at'], 'w': e['w'], 'is': 'in' if x == (1,) else 'not', 'codes': [e['code']], 'texts': {}})
            elif len(x) < len(all_) and d['kind'] == 'line':
                e = d['enc']
                out.append({'by': d['by'], 'at': e['at'], 'w': e['w'], 'is': 'line', 'list': e['list'], 'first': e['first'], 'words': e['words'], **({'only': d['only']} if 'only' in d else {}), **({'split': d['split']} if 'split' in d else {}), 'states': [k for k in all_ if k in x]})
            elif len(x) < len(all_):
                e = d['enc']
                codes = [0] if d['kind'] else list(x)
                out.append({'by': d['by'], 'at': e['at'], 'w': e.get('w', 1), **({'mask': e['mask']} if 'mask' in e else {}), 'is': 'not' if d['kind'] and x == (1,) else 'in', 'codes': codes, 'texts': {str(c): {True: 'ticked', False: 'not ticked'}.get(d['texts'][c], d['texts'][c]) for c in codes if c in d['texts']}})
        return out

    # -- a line that isn't there: which cases have a picture?
    def boxes_with_lines(self):
        """(key, list whose records have the box or None, field, encoding, encoding on which it depends, the code for which it counts) of all boxes that show a line of another list; one of a table isn't among them"""
        for l, fields in [(None, self.out['fields'])] + [(l, x['fields']) for l, x in self.out['lists'].items()]:
            for f in fields:
                e = f['enc']
                for code, x in e['cases'].items() if e and e['as'] == 'case' else [(None, e)] if e else ():
                    if x['as'] == 'line':
                        yield (f['window'], f['field']), l, f, x, e if code is not None else None, code

    def without_number(self):
        """The boxes that show the number of a line of a table that no export has: what do they show when that line has no number? Known for the cases that a picture has: where the line stands among those with a number, and whether there is still something else on it"""
        for f in self.out['lists']['Channel']['fields']:
            e, key = f['enc'], (f['window'], f['field'])
            if not e or e['as'] != 'table_line':
                continue
            T = self.out['tables'][e['table']]
            number = next(x for x in T['fields'] if x['field'] == e['shown'])
            other = next(x for x in T['fields'] if x is not number)
            seen, texts, agree = collections.defaultdict(list), set(), 0
            for name, rows in self.pictured_rows(key[0]).items():
                s = self.S[name]
                for row, p in rows.items():
                    if row not in self.record(s, 'Channel'):
                        continue
                    c, t = self.code(e, 'Channel', self.record(s, 'Channel')[row][0]), s.shown.get((key[0], row, key[1]))
                    if not c:
                        continue
                    numbers = [self.code(number['enc'], None, s.vec, k * number['step']) for k in range(T['lines'])]
                    there = [k + 1 for k, x in enumerate(numbers) if x]
                    if c in there:
                        if t is not None and t != str(numbers[c - 1]):
                            raise SystemExit('%s: %s: %s shows %s' % (*key, p, t))
                        agree += t is not None
                    elif t is None:
                        self.log('  %s: %s: %s: line %d has no number, and nobody read the box' % (*key, p, c))
                    else:
                        i = self.index[None][tuple(other['enc']['at'])] + (c - 1) * other['step']
                        left = bool(s.vec[i:i + other['enc']['w']].strip(b'0\0'))
                        seen[missing_case(c, there, False) if there else 'empty list', left].append(p)
                        texts.add(t)
            if len(texts) > 1:
                raise SystemExit('%s: %s: a line without a number shows different texts: %s' % (*key, sorted(texts)))
            if texts:
                e['no_number'] = {'text': min(texts), 'other': {'field': other['field'], 'at': other['enc']['at'], 'w': other['enc']['w'], 'step': other['step']}, 'cases': [{'case': k, 'other_left': left, 'pictures': some_names(v)} for (k, left), v in sorted(seen.items())]}
            self.log('  %s: %s: %d pictures show the number of the line; of a line without a number: %s' % (*key, agree, {k: v for k, v in seen.items()} or 'none'))

    def pictured_rows(self, window):
        """sample -> line -> a picture of the window of this line"""
        out = {}
        for s in self.S.values():
            for p, (w, row) in s.pics.items():
                if (s.tabs.get(p) if w == 'optional' else WINDOWS.get(w)) == window:
                    out.setdefault(s.name, {}).setdefault(row, p)
        return out

    def window_step(self, w):
        """the kind of step that writes this window or tab. Optional Setting is one window: OK in one tab can write boxes of the others"""
        return 'window %s' % next((q for q, t in WINDOWS.items() if t == w), 'optional')

    def writes(self, key, e):
        """Which steps, other than OK in its own window, write this box into the file? From the files of the samples in which that window was never confirmed: where the code isn't that of the baseline any more, one of the steps has written it; where it still is, though the line isn't there or isn't offered, none has"""
        own, changed, left = self.window_step(key[0]), [], set()
        for s in self.S.values():
            if s.base not in self.S or not s.kinds:
                continue
            kinds = set().union(*s.kinds.values())
            if own in kinds:
                continue
            c = self.code(e, None, s.vec)
            if c != self.code(e, None, self.S[s.base].vec):
                changed.append(kinds)
            elif str(c) not in e['words'] and c + 1 - e['first'] not in self.offered_now(s, e):
                left |= kinds
        one = {k for x in changed if len(x) == 1 for k in x}
        for x in changed:
            if not x & one:   # not explained by a step that is known to write it: any of the others can have done it
                rest = x - left or x
                one |= rest if len(rest) == 1 else set()
        for x in changed:
            if not x & one:
                one |= x - left or x
        return one

    def offered_now(self, s, e, lines=None):
        """the lines of a list that the box offers: of the file, or of `lines`, (line at that time, line now)"""
        L = self.lines(s, e['list'])
        return sorted(a for a, b in ([(n, n) for n in L] if lines is None else lines) if not e.get('only') or b in L and L[b][4].startswith(e['only']) and not (e['vfo'] == 'never' and a in e['vfo_lines']))

    def left_before_ok(self, key, e):
        """Pictures of the window just before OK in which this box is as the file left it: nothing was entered in it, its window wasn't confirmed before, and none of the steps before is one that writes it. So the file still had the code of the baseline then. (sample, picture, vector of the baseline, lines at that time), and the steps that write the box"""
        own, writes, out = self.window_step(key[0]), self.writes(key, e), []
        for s in self.S.values():
            for nr, w, p, entered in s.before_ok if s.base in self.S and any(w == key[0] for _, w, _, _ in s.before_ok) else ():
                before = set().union(*[k for n, k in s.kinds.items() if n < nr])
                if w != key[0] or key[1] in entered or own in before or before & writes:
                    continue
                later = [n for n in s.edits if n > nr]
                made = {}   # the lines of the list that a window of its own made: line -> first step
                for n, st in s.rows_made:
                    if LINES.get(WINDOWS.get(st[0])) == e['list']:
                        made.setdefault(st[1], n)
                if any('import of %s' % e['list'] in k for n, k in s.kinds.items() if n > nr):
                    continue
                lines = [(a, b) for a, b in self.fl.before_edits(s, e['list'], later) if made.get(a, -1) < nr or a in s.imported.get(e['list'], ())]
                if e.get('only') and any(b is None for _, b in lines) or e.get('only') and any(k & {'window channel'} for n, k in s.kinds.items() if n > nr):
                    continue   # the type that the channel had then isn't known
                out.append((s, p, self.S[s.base].vec, lines))
        return out, writes

    def missing_cases(self):
        """Which cases of a missing line have a picture? What the box shows is known for these only: the same rule isn't taken over from a line between two others to one in front of them or behind them, nor from one box to another. With an empty list the box is known where a picture has one"""
        for key, l, f, e, by, by_code in self.boxes_with_lines():
            seen, empty = collections.defaultdict(list), collections.defaultdict(list)

            def add(s, vec, p, then=None):
                if by and str(self.code(by, l, vec)) != by_code:
                    return
                L = self.lines(s, e['list']) if then is None else dict(then)
                there = self.offered_now(s, e, then)
                c = self.code(e, l, vec)
                n = c + 1 - e['first']
                if str(c) in e['words'] or n in there or n == 0 and e['lead']:
                    return
                t = s.shown.get((key[0], 1, key[1])) if then is None and not l else None   # what the record tells about the text of this box
                if there:
                    seen[missing_case(n, there, n in L)].append(p)
                    if t is not None and e.get('gone') is not None and t not in (self.fl.box_texts(s, e['list'], there[0]) if e['gone'] == 'first' else [e['gone']]):
                        raise SystemExit('%s: %s: %s shows %s' % (*key, p, t))
                else:
                    empty[c].append(p)
                    if t is not None and t != e.get('empty', ''):
                        raise SystemExit('%s: %s: %s shows %s' % (*key, p, t))
            for name, rows in self.pictured_rows(key[0]).items():
                s = self.S[name]
                for row, p in rows.items():
                    if not l or row in self.record(s, l):
                        add(s, self.record(s, l)[row][0] if l else s.vec, p)
            if key in GONE_IN and GONE_IN[key] in self.S:
                s = self.S[GONE_IN[key]]
                add(s, self.S[s.base].vec, '%s-entered-0, with %s open' % (s.name, s.base))
            if not l and not by:   # a case that no window shows that was opened again: is there a picture just before OK?
                reopened, seen = seen, collections.defaultdict(list)
                pics, writes = self.left_before_ok(key, e)
                none = {c: list(v) for c, v in empty.items()}
                for s, p, vec, lines in pics:
                    add(s, vec, p, lines)
                self.log('  %s: %s: pictures just before OK in which it is as the baseline has it: %d; it names a missing line in %s. Other steps that write it: %s' % (*key, len(pics), '; '.join('%s (%d, %s)' % (k, len(v), sorted(v)[0]) for k, v in sorted(seen.items())) or 'none', ', '.join(sorted(writes)) or 'none'))
                if seen and e.get('gone') is None:
                    self.log('  %s: %s: NOT TAKEN INTO ACCOUNT: the table GONE doesn\'t say what these pictures show' % key)
                seen.update(reopened)
                empty.clear()   # the pictures of reopened windows say this
                empty.update(none)
            if '1' in (self.out['lists'].get(e['list'], {}).get('always_shown') or ()):   # the CPS shows line 1 of this list without a record too, and the box as well (asked5-1-d1)
                e['always'] = [1]
            if e.get('gone') is not None:
                if not seen:   # the place is known, but no picture has such a line for these lines of the list
                    for k in ('gone', 'gone_shown_by', 'gone_in', 'gone_in_shown_by'):
                        e.pop(k, None)
                else:
                    e['gone_in'] = sorted(seen)
                    e['gone_in_shown_by'] = {k: some_names(v) for k, v in sorted(seen.items())}
            if empty and e.get('gone') not in (None, '', 'first') and 'empty' not in e:
                self.log('  %s: %s: NOT TAKEN INTO ACCOUNT: pictures with an empty list, %s' % (*key, sorted(empty.items())[0]))
            elif empty:
                e.setdefault('empty', '')
                e['empty_shown_by'] = some_names(p for v in empty.values() for p in v)
                if e['words'] or e['lead'] or e['tail']:   # there is something to choose even then: known only for the numbers that a picture has
                    e['empty_for'] = sorted(empty)
                    if len(empty) >= EVERY and sorted(empty)[0] == 0:   # so many different numbers, the lowest one among them
                        numbers = e.pop('empty_for')
                        e['empty_numbers'] = [numbers[0], numbers[1], numbers[-1], len(empty)]
            else:
                e.pop('empty', None)
            self.log('  %s: %s: a missing line is in a picture: %s; an empty list: %s' % (*key, '; '.join('%s (%d, %s)' % (k, len(v), sorted(v)[0]) for k, v in sorted(seen.items())) or 'never', '; '.join('number %d (%d, %s)' % (k, len(v), sorted(v)[0]) for k, v in sorted(empty.items())) or 'never'))

    def missing_zones(self):
        """the boxes with a member of a zone that another box names: which cases of a missing zone do their own pictures show, with a member chosen?"""
        for f in self.out['fields']:
            e = f['enc']
            if not e or e['as'] != 'member' or not e['zone'].get('gone'):
                continue
            seen, z, none = collections.defaultdict(list), e['zone'], collections.defaultdict(list)
            for name, rows in self.pictured_rows(f['window']).items():
                s = self.S[name]
                there, n = sorted(self.lines(s, z['list'])), self.code(z, None, s.vec) + 1 - z['first']
                if there and n not in there and str(self.code(e, None, s.vec)) not in e['words']:
                    seen[missing_case(n, there, False)] += rows.values()
                elif not there and str(self.code(e, None, s.vec)) not in e['words'] and (f['window'], 1, f['field']) in s.shown:
                    none[s.shown[f['window'], 1, f['field']]] += rows.values()
            if len(none) == 1:
                e['no_zone'] = {'text': min(none), 'pictures': some_names(next(iter(none.values())))}
            z['gone_in'], z['gone_in_shown_by'] = sorted(seen), {k: some_names(v) for k, v in sorted(seen.items())}
            self.log('  %s: %s: a missing zone, with a member chosen, is in a picture: %s' % (f['window'], f['field'], '; '.join('%s (%d, %s)' % (k, len(v), sorted(v)[0]) for k, v in sorted(seen.items())) or 'never'))

    def behind_gaps(self):
        """for each list: the pictures of windows of lines that stand behind a missing one"""
        for l, x in self.out['lists'].items():
            found = []
            for w in dict.fromkeys(f['window'] for f in x['fields']) if x.get('number') else ():
                for name, rows in self.pictured_rows(w).items():
                    there = self.record(self.S[name], l)
                    found += [p for row, p in rows.items() if row in there and self.first_gap(self.S[name], l) < row]
            if found:
                x['behind_a_gap'] = some_names(found, 12)

    def named(self, s, l, vec, tree, e):
        """the encoding of one cell of another list that counts for this record, and the lines that it names: (encoding, [numbers]). One that depends on another setting: the case that the record has; one that is the same in all lines: from the record of that line"""
        while e and e['as'] in ('case', 'of_line'):
            if e['as'] == 'case':
                e = e['cases'].get(str(self.code(e, l, vec)))
            else:
                x = self.record(s, l).get(e['line'])
                if not x:
                    return None, []
                (vec, tree), e = x, e['enc']
        if e and e['as'] == 'ref':
            c = self.code(e, l, vec)
            return e, [] if str(c) in e['words'] else [c + 1 - e['first']]
        if e and e['as'] == 'refs':
            v = tree[e['node']]
            return e, [int.from_bytes(v[k:k + e['w']], e['order']) + 1 - e['first'] for k in range(e['off'], len(v), e['step'])]
        return None, []

    def missing_words(self):
        """The export has the same text for every line that is missing. Where was the missing line in each of the samples: in front of all others, between two, behind them, or was the list empty? The text is known for these cases only; so it is for a window that shows the words of the export, by its pictures"""
        there = {}

        def of(s, e, n):
            """the case of a line that isn't there"""
            if (s.name, e['list']) not in there:
                L = self.lines(s, e['list'])
                there[s.name, e['list']] = L.keys(), sorted(L)
            have, order = there[s.name, e['list']]
            return None if n in have else missing_case(n, order, False) if order else 'empty list'
        for l, x in self.out['lists'].items():
            if not any(refs_in(c['enc']) for c in x.get('columns', [])):
                continue
            self.only_members(l, x)
            cells_, seen, pictured, vfo = [], {}, {}, collections.defaultdict(set)
            for k, c in enumerate(x['columns']):
                if not refs_in(c['enc']):
                    continue
                f = next((f for f in x['fields'] if f.get('column') == k), None)
                own = f and (f['enc'] is None or f.get('same_words'))   # the window has the words of the export
                rows = self.pictured_rows(f['window']) if own else {}
                for name in MISSING_SHOWN.get((f['window'], f['field']), {}).get('names', '').split() if own else ():
                    s, row = self.picture((f['window'], f['field']), name)
                    if s:
                        rows.setdefault(s.name, {})[row] = name
                cells_.append((k, c, f if own else None, rows))
                for e in refs_in(c['enc']):
                    seen[id(e)] = collections.defaultdict(list)
                pictured[k] = collections.defaultdict(list)
            for s in self.S.values():
                for row, (vec, tree) in self.record(s, l).items() if l in s.exp else ():
                    for k, c, f, rows in cells_:
                        e, numbers = self.named(s, l, vec, tree, c['enc'])
                        for case in {of(s, e, n) for n in numbers} - {None}:
                            if l == 'Channel' and row > CHANNEL_LINES - 2:
                                vfo[k].add(case)
                                continue
                            seen[id(e)][case].append(s.name)
                            if row in rows.get(s.name, ()):
                                pictured[k][case].append(rows[s.name][row])
                                read_ = s.shown.get((f['window'], row, f['field']))
                                if read_ is not None and e['missing'] is not None and read_ != e['missing']:   # then the box needs a rule of its own (SHOWN)
                                    raise SystemExit('%s: %s: %s shows %r for a missing line, the export has %r' % (f['window'], f['field'], rows[s.name][row], read_, e['missing']))
            for k, c, f, rows in cells_:
                for e in refs_in(c['enc']):
                    if e['missing'] is not None:
                        e['missing_in'] = {t: some_samples(v) for t, v in sorted(seen[id(e)].items())}
                    elif 'members' not in e and seen[id(e)]:
                        self.log('  %s, column "%s": a missing line has several texts: %s' % (l, c['name'], {t: sorted(set(v))[:2] for t, v in seen[id(e)].items()}))
                if f:
                    f['missing_pictured'] = {t: some_names(v) for t, v in sorted(pictured[k].items())}
                    want = MISSING_SHOWN.get((f['window'], f['field']))
                    if want and {e['missing'] for e in refs_in(c['enc'])} - {None, want['text']}:   # None: no export has such a line
                        raise SystemExit('%s: %s: the pictures have %r for a missing line, the exports something else' % (f['window'], f['field'], want['text']))
                text = lambda x: ', '.join('%s (%d, %s)' % (t, len(set(v)), min(v)) for t, v in sorted(x.items())) or 'never'
                self.log('  %s, column "%s": a missing line in the exports: %s%s; in a picture of the window: %s' % (l, c['name'], '; '.join(text(seen[id(e)]) for e in refs_in(c['enc'])), '; in the lines at the end also: %s' % ', '.join(sorted(vfo[k])) if vfo[k] else '', text(pictured[k]) if f else '-'))

    def only_members(self, l, x):
        """cells with one line of a list of which the record has members too: is it a member in every sample? Then nothing says what the CPS has for a line that is there but is no member"""
        m = next((c['enc'] for c in x['columns'] if c['enc'] and c['enc']['as'] == 'refs'), None)
        for c in x['columns'] if m else ():
            e, seen, others = c['enc'], 0, []
            if not e or e['as'] != 'ref' or e['list'] != m['list']:
                continue
            for s in self.S.values():
                there = self.lines(s, e['list']) if l in s.exp else ()
                for row, (vec, tree) in self.record(s, l).items() if l in s.exp else ():
                    n = [k for k in self.named(s, l, vec, tree, e)[1] if k in there]
                    if n:
                        seen += 1
                        others += [s.name] if n[0] not in self.named(s, l, vec, tree, m)[1] else []
            if seen and not others:
                e['among'] = {**{k: m[k] for k in ('node', 'step', 'off', 'w', 'order', 'first')}, 'seen': seen}
                for f in x['fields']:   # a box with a rule of its own for the same bytes
                    if f['enc'] and f['enc']['as'] == 'ref' and f['enc']['at'] == e['at'] and 'members' not in f['enc']:
                        f['enc']['among'] = dict(e['among'])
            self.log('  %s, column "%s": a line that is there: %d; no member of this record: %s' % (l, c['name'], seen, '%d (%s)' % (len(others), min(others)) if others else 'never'))

    # -- lines that the CPS shows though the file has no record of them
    def always(self):
        for l, x in self.out['lists'].items():   # the lines of a window with a fixed number of them: a choice is written as on the other lines
            for f in x['fields'] if x.get('without_record') else ():
                k, e = '%s: %s' % (f['window'], f['field']), f['enc']
                t = x['without_record']['shows'].get(k)
                if e and e['as'] == 'choice' and t in e['texts']:
                    x['without_record']['shows'][k] = {'choice': e['texts'].index(t), 'text': t}
        for l, x in self.out['lists'].items():
            if not x.get('always_shown'):
                continue
            by, told = {}, {}
            for p, row in x['always_shown'].items():
                by[p] = {}
                pics = {}   # field -> {text: pictures}, and whether each of them is the cell of the export
                for (w, g), texts in WITHOUT_LINE.items():
                    for t, names in texts.items():
                        for q in names.split():
                            if q in self.pics and LINES.get(w) == l and self.pics[q][2] == int(p):
                                f = next(f for f in x['fields'] if (f['window'], f['field']) == (w, g))
                                c = f.get('column', next((i for i, y in enumerate(x['columns']) if f['enc'] and y['enc'] and f['enc']['as'] == y['enc']['as'] == 'by_line' and f['enc']['node'] == y['enc']['node']), None))   # a name that stands at the number of the line: the same place as in the column
                                cell = None if c is None else self.co.lines_of(self.S[self.pics[q][0]])(l)[int(p)][c]
                                pics.setdefault('%s: %s' % (w, g), []).append((t, cell is not None and t == cell.split('\0')[0].rstrip(' '), c, q))
                for f in x['fields']:
                    key, c = (f['window'], f['field']), f.get('column')
                    name = '%s: %s' % key
                    seen = {t for q, t in self.no_record.get(key, [])}
                    if name in pics:
                        y = pics[name]
                        if len({t for t, *_ in y}) == 1:
                            t = y[0][0]
                            e = self.place_of(f, l)
                            by[p][name] = {'choice': e['texts'].index(t), 'text': t} if e['as'] == 'choice' and t in (e.get('texts') or ()) else t
                        elif all(same for _, same, *_ in y):
                            by[p][name] = {'as_export': y[0][2]}
                        else:
                            raise SystemExit('%s: lines without a record show different texts: %s' % (name, y))
                        told[name] = 'pictures: %s' % names_text(some_names(q for *_, q in y))
                    elif seen:
                        if len(seen) > 1:
                            raise SystemExit('%s: lines without a record show different texts: %s' % (name, y))
                        by[p][name], told[name] = min(seen), 'as in the pictures'
                    elif not isinstance(c, int) or row[c] in (None, 'record'):
                        by[p][name], told[name] = {'unknown': 'no sample shows it'}, 'no picture shows such a line'
                    elif not any((f['window'], g['field']) in self.no_record for g in x['fields']):
                        by[p][name], told[name] = {'unknown': 'no picture shows the window of this line; the export has %s' % own_text(row[c])}, 'no picture shows such a line'
                    elif f['enc'] is None or f.get('same_words'):
                        by[p][name], told[name] = row[c], 'the words of the export, which the pictures show too'
                    else:
                        by[p][name], told[name] = {'unknown': 'no sample shows it'}, 'no picture shows such a line'
            x['always_fields'], x['always_from'] = by, told


def phrase(text, n):
    """The survey describes a list that depends on something. Short ones it names in full: 'Off, On', '1 to 8'. Others are lines of a list of the codeplug (table PHRASES)."""
    m = re.match(r'list that depends on the codeplug or on other settings[:,]? ?(.*)$', text)
    t = re.sub(r'\.( Only .*)?$', '', m.group(1)) if m else ''   # "(3 choices in the filled baseline)" stands at one field only, Analog Emergency ID; its picture (single-alarm-Analog_Emergency_ID-b-0.png) shows the numbers of the DTMF codes, and it is there only for ENI type DTMF
    for k, v in PHRASES.items():
        if t.startswith(k):
            return None, v
    out = []
    for x in t.split(', '):
        r = re.match(r'^(\d+) to (\d+)$', x)
        out += [str(i) for i in range(int(r.group(1)), int(r.group(2)) + 1)] if r else [x]
    if t.startswith('Off, 1, 2 and so on'):
        out = ['Off'] + [str(i) for i in range(1, max(n))]
    return (out, None) if n and len(out) == max(n) and (len(n) == 1 or len(out) > 2) else (None, None)


# source: the words of the survey for lists that depend on the codeplug: (words before the lines, list, words behind them)
PHRASES = {'(3 choices in the filled baseline)': ([], 'DTMFEncode', []), 'the zones and Off': ([], 'Zone', ['Off']), 'the zones': ([], 'Zone', []), 'the FM channels': ([], 'FM', []), 'the AM channels': ([], 'AMAir', []), 'None and the scan lists': (['None'], 'ScanList', []), 'the DTMF codes': ([], 'DTMFEncode', []), 'the 2Tone codes': ([], '2ToneEncode', []),
           'the 5Tone codes and customize': ([], '5ToneEncode', ['customize']), 'the 5Tone codes': ([], '5ToneEncode', []), 'the radio IDs': ([], 'RadioIDList', []), 'None and the receive groups': (['None'], 'ReceiveGroupCallList', []), 'Off and the ARC4 codes': (['Off'], 'ARC4 Encryption Code', []),
           'Off and the AES codes': (['Off'], 'AES Encryption Code', []), 'the members': ([], 'members', []), 'Off, Current Channel and the members': (['Off', 'Current Channel'], 'members', []), 'Off and the offset frequencies': (['Off'], 'AutoRepeaterOffsetFrequencys', []), 'the roaming zones': ([], 'RoamingZone', []),
           'VFO and the channels of the zone': (['VFO'], 'members of the zone', []), 'Current Channel, the channels, Channel VFO A and B': (['Current Channel'], 'Channel', []), 'the analog channels': ([], 'Channel', []), 'the digital channels': ([], 'Channel', [])}


# source: the survey (windows, and which list each one shows a line of) and the names of the exports
CHANNEL_LINES = 4002   # source: bundle notes, "far": the list of channels ends with 4000, Channel VFO A and Channel VFO B
LINES = {'Channel': 'Channel', 'Zone': 'Zone', 'Scan List': 'ScanList', 'Roaming Channel': 'RoamingChannel', 'Roaming Zone': 'RoamingZone', 'Receive Group Call List': 'ReceiveGroupCallList', 'AM Air': 'AMAir', 'FM': 'FM', 'Radio ID List': 'RadioIDList',
         'Contact/Talk Groups': 'ContactTalkGroups', 'Prefabricated SMS': 'PrefabricatedSMS', 'Encryption Code': 'Encryption Code', 'Digital Contact List 1': 'DigitalContactList', 'Analog Address Book': 'AnalogAddressBook', 'Auto Repeater Offset Frequencys': 'AutoRepeaterOffsetFrequencys', '5Tone Setting': '5Tone information'}


# source: the coverage table of the plan (names) and the table of the hot key window (cell-hotkey-*-table-0.png: its columns); the header of the export has one name fewer than the lines have values
SHOWN_AS = {'HotKey_HotKey': {'Mode': 1, 'Menu': 2, 'Call Type': 3, 'Call Object': 4, 'Digi Call Type': 8, 'Content': 9}, 'HotKey_State': {'State Information': 1}}


EXPORT_OF = {'GPS Roaming': 'GPSRoaming', 'GPS Roaming, tab ddd.ddddd': 'GPSRoaming'}


# source: names of the windows and tables in the records of the samples (step 'window', 'cells', 'friend', 'long-friend')
LIST_NAMES = {'5tone': '5Tone information', 'hotkey': 'HotKey_HotKey', 'friend': 'Friend List', 'long-friend': 'Friend List', 'code': 'Encryption Code', '2tone': '2Tone decode'}


def some_names(names, n=3):
    """a few pictures of all, from different samples if there are some; how many there are. `<picture>:<line>` is one line of the picture of a table"""
    names, by = sorted(set(names)), {}
    for p in names:
        by.setdefault(re.sub(r'-(first-|look-|after-line-|after-|keys-|table-)?\d+(-0)?$', '', p.split(':')[0]), p)
    one = list(by.values())
    step = max(1, len(one) // n)
    one, pics = one[::step][:n], {p.split(':')[0] for p in names}
    return {'names': one, 'pictures': len(pics), 'samples': len(by), **({'lines': len(names)} if len(pics) < len(names) else {})}


def some_samples(names, n=3):
    """a few samples of all, and how many there are"""
    names = sorted(set(names))
    return {'names': names[::max(1, len(names) // n)][:n], 'samples': len(names)}


def samples_text(x):
    return '%s%s' % (', '.join('`%s`' % p for p in x['names']), ' and others, %d samples' % x['samples'] if x['samples'] > len(x['names']) else '')


def names_text(x):
    return '%s%s' % (', '.join('`%s`' % p for p in x['names']), ' and others, %s%d pictures of %d samples' % ('%d lines in ' % x['lines'] if 'lines' in x else '', x['pictures'], x['samples']) if x.get('lines', x['pictures']) > len(x['names']) else '')


def merge(nodes):
    out = []
    for nd in nodes:
        if out and nd['t'] == out[-1]['t'] == 'bytes' and 'filesize' not in nd and 'filesize' not in out[-1]:
            out[-1] = dict(out[-1], n=out[-1]['n'] + nd['n'])
        else:
            out.append(dict(nd))
    return out


def derive(samples, SV, line_windows, root, log):
    """samples -> layout"""
    st = Structure(samples, SV, line_windows, log)
    log('step 1: structure')
    st.run()
    fl = Fields(st, SV, line_windows, log)
    log('step 2: fields of windows')
    fl.scalars()
    co = Columns(fl, log)
    log('step 2b: columns of exports')
    co.run()
    co.fixed()
    co.window_tables()
    fl.line_fields(co)
    co.take_over()
    co.cells_2tone()
    co.friends()
    co.numbered_texts()
    log('step 3: what is left')
    return Layout(fl, co, root, log).run()


def load_all(root, SV):
    return [load((root, n, SV)) for n in [x[:-4] for x in names_of(root, 'main')]]


def compare_builds(root):
    """files of the same name from the other builds, and files that were opened and saved again, against the main build: how many are the same, and which aren't"""
    main, out = set(names_of(root, 'main')), {}
    for folder in sorted(os.listdir(root)):
        if folder == 'main' or not os.path.isdir(os.path.join(root, folder, 'samples')):
            continue
        out[folder] = {'same': 0, 'others': []}
        for name in names_of(root, folder):
            own = name if name in main else name.split('-', 1)[1]   # an opened file has the name of the build in front
            a, b = (open(x, 'rb').read() for x in (where_is(root, folder, 'samples', name), where_is(root, 'main', 'samples', own)))
            if a == b:
                out[folder]['same'] += 1
            else:
                out[folder]['others'].append({'sample': own[:-4], 'bytes_that_differ': sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))})
    return out


# ---------------------------------------------------------------- the layout as a text

def some_texts(t, codes=None):
    """'0 = Off, 1 = On'; long even rows in short: '0...255 = 0, 1, 2 ... 255'. t: texts in the order of their codes"""
    codes = codes if codes is not None else list(range(len(t)))
    out, i = [], 0
    while i < len(t):
        j = i + 1
        if i + 3 < len(t):
            for j in range(len(t), i + 3, -1):   # the longest run from here that has even steps
                if codes[j - 1] - codes[i] != j - 1 - i:
                    continue
                try:
                    good = progression(t[i], t[i + 1], t[j - 1], j - i) == t[i:j]
                except (ValueError, IndexError):
                    good = False
                if good:
                    break
            else:
                j = i + 1
        if j - i > 3:
            out.append('%d ... %d = `%s`, `%s` ... `%s`' % (codes[i], codes[j - 1], t[i], t[i + 1], t[j - 1]))
        else:
            out.append('%d = %s' % (codes[i], '`%s`' % t[i] if t[i] else '(empty)'))
            j = i + 1
        i = j
    return ', '.join(out)


def at_text(at, w=1, mask=None):
    return '%s + %d%s%s' % (at[0], at[1], ', %d bytes' % w if w > 1 else '', ', bits %02x' % mask if mask is not None and mask != 255 else '')


def way(e, L=None):
    """where a value is and how it is written, in words"""
    if e is None:
        return 'not found in the samples'
    a = e['as']
    where = at_text(e['at'], e.get('w', 1), e.get('mask')) if 'at' in e else ''
    order = '' if e.get('w', 1) == 1 or e.get('order', 'little') == 'little' else ', high byte first'
    quote = lambda t: '`%s`' % t if t else 'an empty text'
    words = lambda: ''.join('; %s = %s' % (c, quote(t)) for c, t in e.get('words', {}).items())
    listed = lambda: {'list': e.get('list'), 'column': L['lists'][e['list']]['columns'][e['column']]['name'] if L and 'columns' in L['lists'][e['list']] else e.get('column')} if 'list' in e and 'column' in e else {}
    if a == 'place':
        return 'the line number of the record'
    if a == 'const':
        return 'always %s' % quote(e['text'])
    if a == 'text':
        return 'the text %s%s' % ([n for n in e['node'] if n][-1], signs_text(e)) + (', which is empty in all samples (if it isn\'t: unknown)' if 'only_empty' in e else '')
    if a == 'packed':
        return 'text %d of the packed texts %s' % (e['k'] + 1, e['node'])
    if a == 'line_text':
        return 'the text %s of line %d of list %s%s; no such line: empty' % (e['node'], e['line'], e['list'], signs_text(e))
    if a == 'by_line':
        if e.get('until_zero'):
            return 'the bytes that stand behind the list %s (part %s): the n-th %d bytes for LINE n, not for the n-th record; the letters up to the first 0; empty if there are fewer than n' % ('for its records', e['node'], e['w'])
        return 'the %d bytes that stand behind the list for the record: letters up to the first 0; the export adds that 0 and fills up with spaces to %d bytes. The n-th exported line gets the bytes of line n, not of the n-th record' % (e['w'], e['w'])
    if a == 'tick':
        return where + ': %d = ticked, %d = not ticked' % (e['on'], e['off']) + ''.join('; %s = never touched, shown %s' % (c, 'ticked' if t else 'not ticked') for c, t in e.get('untouched', {}).items())
    if a in ('choice', 'table'):
        if a == 'choice' and not e.get('texts'):
            return where + order + ': number of the choice'
        if a == 'choice' and 'first' in e:
            m = e.get('mask', 255)
            low = m & -m if 'mask' in e else 1
            pairs = [((i + e['first']) * low, t) for i, t in enumerate(e['texts'])]
        elif a == 'choice':
            pairs = [(int(c), e['texts'][i]) for c, i in e['codes'].items()]
        else:
            pairs = [(int(c), t) for c, t in e['codes'].items()]
        t = where + order + ': ' + some_texts([x for _, x in sorted(pairs)], [c for c, _ in sorted(pairs)])
        if 'from' in e:
            t += '; %d and more = `%s`' % tuple(e['from'])
        for c, i in e.get('untouched', {}).items():
            t += '; %s = never touched, shown as `%s`' % (c, e['texts'][i])
        if e.get('taken_over'):
            t += ' (codes %s: no sample; taken over from %s)' % (', '.join(e['taken_over']), e.get('taken_from'))
        return t
    if a == 'number':
        t = where + order + ': number'
        if e['mul'] != [1, 1]:
            t += ' x %s' % (Fraction(*e['mul']) if e['mul'][1] not in (10, 100, 100000) or e['mul'][0] != 1 else '1/%d' % e['mul'][1])
        if e['add'] != [0, 1]:
            t += ' + %s' % Fraction(*e['add'])
        if e['decimals']:
            t += ', written with %d decimals' % e['decimals']
        if e.get('no_finer'):
            t += ' (a number that needs more is unknown: no sample has one)'
        if e.get('conversion'):
            t += ', rounded (%s)' % e['conversion'] + ('; unknown where another number comes out if a half is rounded %s or the factor is calculated with fewer decimals (%s to %s; the samples allow %s to %s)' % (' or '.join(e['open']['half']), *(show(Fraction(*e['open'][k]), 9) for k in ('from', 'to')), *e['open']['samples_allow']) if 'open' in e else '')
        if e.get('figures'):
            t += ', rounded to %d figures, then filled with zeros' % e['figures']
        if e.get('within'):
            t += ' (all codes in the samples are within %d of such a number; what is shown for others is unknown)' % e['within']
        if e.get('before') or e.get('behind') or e.get('pad'):
            t += ', written `%s%s%s`' % (e.get('before', ''), 'N' * max(1, e.get('pad', 0)), e.get('behind', ''))
        if e.get('zero_behind'):
            t += '; only if the %d byte%s behind it %s 0, else unknown' % (e['zero_behind'], *(('s', 'are') if e['zero_behind'] > 1 else ('', 'is')))
        if e.get('other_unit'):
            u = e['other_unit']
            left = any(len(possible(c, u)) > 1 for c in range(u['up_to'] + 1))
            only = u.get('only_after')
            t += ('; if %s is %d (%s: `%s`) the window shows it times %s, rounded to a whole number' + (', but only after the window %s has been opened since the CPS was started; until then it shows the number as it is (pictures: %s). The file doesn\'t say which, so the value of the box is unknown then, unless it is 0' % (only['window'], names_text(only['pictures_before'])) if only else '') + '. The export always shows it as it is; ' + ('unknown where the factor with fewer decimals (%s to %s; the pictures allow %s to %s) gives another number' if left else 'a factor with fewer decimals (%s to %s; the pictures allow %s to %s) gives the same for every number up to ' + str(u['up_to'])) + '. Pictures in this unit: %s; in the other one: %s') % (at_text(u['if']['at'], 1, u['if'].get('mask')), u['if']['code'], u['by'], u['text'], '%d/%d' % tuple(u['mul']), *(float(Fraction(*u[k])) for k in ('from', 'to')), *u['samples_allow'], names_text(u['pictures']), names_text(u['pictures_without']))
        return t + words()
    if a == 'units':
        return where + ': number x %s Hz, written in%s with %d decimals below %s, else in%s with %d decimals' % (Fraction(*e['mul']), e['small'][0], e['small'][2], e['below'], e['large'][0], e['large'][2])
    if a in ('octal', 'hex'):
        t = where + ': %d %s figures' % (e['figures'], 'octal' if a == 'octal' else 'hexadecimal')
        if e['before'] or any(e['behind'].values()):
            t += ', written ' + ' or '.join('`%s%s%s`%s' % (e['before'], 'n' * e['figures'], x, ' for the number less %s' % d if int(d) else '') for d, x in e['behind'].items())
        return t
    if a == 'chars':
        b = '%s, %d bytes' % (at_text(e['at']), e['w']) if e['w'] > 1 else at_text(e['at'])
        if e['side'] == 'last':
            return b + ': the text stands at the end, filled up in front with byte %02x; %s + %d is the number of its letters' % (e['fill'], e['at'][0], e['at'][1] + e['count'])
        return b + (': letters, filled up behind with byte %02x' % e['fill'] if e['side'] == 'behind' and e['w'] > 1 else ': one letter' if e['w'] == 1 else ': letters; a shorter text was filled up in front with byte %02x and is shown with them' % e['fill'])
    if a == 'parts':
        return '%s, %d bytes: each a number of %d figures, with `%s` between' % (at_text(e['at']), e['w'], e['pad'], e['between'])
    if a == 'degrees':
        return '%s: whole degrees d, %s + %d: whole minutes m, %s + %d: hundredths of a minute h; shown is d + (m + h/100)/60 with %d decimals' % (at_text(e['at']), e['at'][0], e['at'][1] + 1, e['at'][0], e['at'][1] + 2, e['decimals'])
    if a == 'sum':
        return 'A (%s) plus or minus B (%s); sign: %s; 0 = just A. Written with %d decimals' % (way(e['of'], L), way(e['plus'], L), way(e['sign'], L), e['decimals'])
    if a == 'case':
        return 'depends on %s%s: ' % (at_text(e['at'], 1, e.get('mask')), ' (%s)' % e['by'] if e.get('by') else '') + '; '.join('%s: %s' % (c, way(x, L)) for c, x in e['cases'].items())
    if a == 'by_place':
        return 'line 1: ' + way(e['first_line'], L) + '. Other lines: ' + way(e['other_lines'], L) + ', but only sure if line 1 has nothing in this column'
    if a in ('ref', 'refs'):
        x = listed()
        t = line_number('the number of a line of list %s' % e['list'], e['first'])
        gone = '' if e['missing'] is None else '; no such line: %s, **but only for** %s; for %s it is **unknown**, no sample has that' % (quote(e['missing']), '; '.join('%s (exports: %s)' % (ref_case(k), samples_text(v)) for k, v in e['missing_in'].items()) or 'no case', ' or '.join(map(ref_case, not_exported_cases(e))))
        if a == 'ref':
            return '%s: %s; shown is column "%s"%s%s' % (where, t, x.get('column'), words(), (gone if 'instead' not in e else instead_text(e, L)) + ('; a line that is there but is none of the members in %s: **unknown**, no sample has that (%d lines were looked at)' % (e['among']['node'], e['among']['seen']) if 'among' in e else '')) + ('. The highest line that a sample names here is %d; how a line is written that needs more bytes isn\'t shown' % e['highest_named'] if 'no_room' in e else '. **Taken over:** the highest line that a sample names here is %d, so only the lowest byte was seen in use. The %d bytes behind it are 0 in all samples. The list can have more lines than they allow without them, the record has no other bytes, and all other numbers of the file have the low byte first; so they are taken as the upper bytes of this number. The samples would also allow that they mean something else' % (e['highest_named'], e['w'] - 1) if 'highest_named' in e else '') + only_for(e)
        return 'members in %s, %d byte%s each%s: %s; shown is column "%s" of each in their order, with `%s` between%s' % (e['node'], e['step'], 's' if e['step'] > 1 else '', ', the number in the last %d' % e['w'] if e['off'] else '', t, x.get('column'), e['between'], gone)
    if a == 'listed':
        h = e.get('holds') or {}
        return way(e['is'], L) + '; `%s` turns into `%s` if the line is in %s' % (e['when'], e['listed'], e['list']) + ('. **Taken over:** the highest line that a sample names there is %d, see the field of %s' % (h['highest_named'], e['list']) if 'highest_named' in h else '')
    if a == 'same_line':
        x = listed()
        return 'not in the record: line k shows column "%s" of line k of list %s; if there is no such line it isn\'t in the file and is unknown' % (x.get('column'), e['list'])
    if a == 'line_of':
        x = listed()
        return 'not in the record: column "%s" of line %d of list %s' % (x.get('column'), e['line'], e['list'])
    if a == 'of_line':
        return 'the same for all lines: from line %d, %s%s' % (e['line'], way(e['enc'], L), ', cut to the number of letters in %s of the line\'s own record' % at_text(e['letters']) if 'letters' in e else '')
    if a == 'line':
        t = where + ': '
        lead = [x for x in e['lead'] if x not in e['words'].values()]
        t += ('0 = `%s`; else ' % lead[0] if lead and e['first'] == 1 else '') + line_number('the number of a line of list %s' % e['list'], e['first']) + words()
        c = L['lists'][e['list']].get('columns') if L else None
        t += '; shown is %s' % ('the number of the line' if e['shown'] == 0 else 'column "%s" of that line' % c[e['shown']]['name'] if c else 'its name')
        if e.get('only'):
            t += '; offered are only lines whose Channel Type begins with `%s`' % e['only']
            t += {'never': ', without lines %d and %d', 'like the others': ', lines %d and %d by their type like the others', 'always': ', and lines %d and %d always'}[e['vfo']] % tuple(e['vfo_lines'])
        if 'only_seen_with' in e:
            t += e['only_seen_with']
        t += '; a line that doesn\'t exist%s%s: %s' % (' or isn\'t offered' if e.get('only') else '', ', while the list has others' if e.get('gone') in (None, 'first') else '', 'unknown' if e.get('gone') is None else 'an empty box' if not e['gone'] else '`%s`' % e['gone'] if e['gone'] != 'first' else 'the first line that is %s' % ('offered' if e.get('only') else 'there'))
        if 'gone_in' in e:
            t += ', **but only for** %s' % (' and '.join(case_text(k, e) for k in e['gone_in']) or 'no case')
            t += '. For %s it is **unknown**: no picture shows this box then' % ' or '.join(case_text(k, e) for k in not_pictured(e)) if not_pictured(e) else ''
        if e.get('gone_in_shown_by'):
            t += ' (pictures: %s)' % '; '.join('%s: %s' % (case_text(k, e), names_text(v)) for k, v in e['gone_in_shown_by'].items())
        if True:
            t += '; line 1 is always there, also without a record' if 'always' in e else '; if there is no line to choose at all: ' + ('**unknown**, no picture shows it' if 'empty' not in e else ('`%s`' % e['empty'] if e['empty'] else 'an empty box') + (', **but only for** the number %s; for others **unknown**' % ' or '.join(map(str, e['empty_for'])) if 'empty_for' in e else ' for every number: %d different ones are in pictures, from %d, %d to %d' % (e['empty_numbers'][3], *e['empty_numbers'][:3]) if 'empty_numbers' in e else '') + (' (pictures: %s)' % names_text(e['empty_shown_by']) if 'empty_shown_by' in e else ''))
        return t
    if a == 'member':
        return where + ('; if there is no zone at all: `%s`, whatever member it names (pictures: %s). Else ' % (e['no_zone']['text'], names_text(e['no_zone']['pictures'])) if 'no_zone' in e else ': ') + '0 = `%s`, else the n-th member of the zone in %s%s' % (e['words'].get('0', ''), at_text(e['zone']['at'], e['zone']['w']), ' (if that zone doesn\'t exist: of the first zone that does, **but only for** %s%s)' % (' and '.join('%s (pictures: %s)' % (CASES[k], names_text(e['zone']['gone_in_shown_by'][k])) for k in e['zone']['gone_in']) or 'no case', '; for %s it is **unknown**, no picture shows it' % ' or '.join(CASES[k] for k in not_pictured(e['zone'])) if not_pictured(e['zone']) else '') if e['zone'].get('gone') else '') + ('; if the zone has fewer members: `%s`' % e['beyond'] if 'beyond' in e else '')
    if a == 'shown_by':
        when = lambda r: (' if ' + ' and '.join(met_text(w) for w in r['where'])) if r['where'] else ' always'
        pics = lambda r: ' (pictures: %s)' % names_text(r['pictures']) if r.get('pictures', {}).get('names') else ''
        same = '; '.join('%s%s%s' % (' and '.join(own_text(t) for t in r['own']), when(r), pics(r)) for r in e['rules'] if 'shows' not in r)
        other = '; '.join('**%s** instead of %s%s%s' % (own_text(r['shows']), ' and '.join(own_text(t) for t in r['own']), when(r), pics(r)) for r in e['rules'] if 'shows' in r)
        head = '. **What the box shows depends on another setting.** It shows just this for: ' + same + ('. It shows ' + other if other else '')
        if not other and not e['not_seen']:
            head = '. **What the box shows:** just this, in every picture'
        for x in e.get('evidence', []):
            head += '. For %s that shows %s there %s' % (x['own'], x['shows'], '%s before any key or click (for example %s)' % ('is a picture of a window' if x['before_any_key'] == 1 else 'are %d lines with a picture of the window' % x['before_any_key'], x['example']) if x['before_any_key'] else 'is no picture that was surely taken before any key; ' + ('%d other windows of this kind have a picture from before any key and one from after a Tab, and nothing but the box with the focus is drawn otherwise in the second one' % x['steady'] if 'steady' in x else 'the record says that the box didn\'t look as before OK at any comparison, the first of them before any Tab' if x['never_as_before_ok'] else 'the other texts of the same setting have one') + ' (%d lines, for example %s)' % (x['lines'], x['example'])) + ('. **Only this one line shows it**, so it isn\'t settled that nothing else of the line matters' if x['lines'] == 1 else ' (%d combinations of these settings, the rarest with %d line%s)' % (x['combinations'], x['fewest'], '' if x['fewest'] == 1 else 's') if x['combinations'] > 1 else '')
        return way(e['of'], L) + head + ('. **Unknown**, whatever is said before, because no picture has these settings together: ' + '; '.join('%s%s' % (' and '.join(own_text(t) for t in r['own']), when(r)) for r in e['no_picture']) if e.get('no_picture') else '') + ('. Else: unknown' if other or e['not_seen'] else '')
    if a == 'table_line':
        t = where + ': 0 = `%s`; else ' % e['lead'][0]
        n = e.get('no_number')
        if n:
            words = {'before': 'it is in front of all lines that have one', 'between': 'it is between two lines that have one', 'behind': 'it is behind all lines that have one', 'empty list': 'no line has one'}
            left = ('the line that it names has no number, and %s' % '; or '.join('%s, and %s of that line %s' % (words[x['case']], own_text(n['other']['field']), 'isn\'t empty' if x['other_left'] else 'is empty') for x in n['cases']))
            t = where + ': 0 = `%s`; `%s` too if %s (pictures: %s); unknown for other lines without a number; else ' % (e['lead'][0], n['text'], left, '; '.join(names_text(x['pictures']) for x in n['cases']))
        if e['means'] == ['line']:
            return t + 'the line of table %s; shown is its "%s"; lines with number 0 aren\'t offered' % (e['table'], e['shown'])
        return t + 'a line of table %s; shown is its "%s". Whether the code is the line, the "%s" of the line, or its place among the lines that have one, isn\'t known: in all samples they are the same' % (e['table'], e['shown'], e['shown'])
    raise ValueError('no words for ' + a)


def line_number(what, first):
    """how a line is written as a number: 'first' is what the file has for line 1"""
    return what if first == 1 else '%s, %s %d: %d in the file is line 1, %d is line 2' % (what, 'less' if first < 1 else 'plus', abs(first - 1), first, first + 1)


def met_text(w):
    """a condition of a rule in words"""
    if w['is'] == 'beside':
        return beside_text(w)
    if w['is'] == 'line':
        words = {'none': 'no line (%s)' % ', '.join(w['words']), 'there': 'a line that is there', 'empty list': 'a line, while the whole list is empty'}
        words.update({k: 'a line that is there with %s in "%s"' % (own_text(k[7:].replace(BESIDE, '')), w['split']['name']) + (', while another contact of this list has the number %d' % w['split']['one']['number']['code'] if k.endswith(BESIDE) else '') for k in w['states'] if k.startswith('there: ')})
        o, t = w.get('only'), [words.get(k) or CASES[k] for k in w['states'] if k != 'other']
        o = '%s in %s isn\'t %d (%s), so that the place holds something else' % (o['by'], at_text(o['at'], o['w']), o['code'], o['text']) if 'other' in w['states'] else 'with %d (%s) in %s' % (o['code'], o['text'], at_text(o['at'], o['w'])) if o else ''
        return (('%s in %s names %s, in list %s' % (w['by'], at_text(w['at'], w['w']), ' or '.join(t), w['list']) if t else '') + (', or ' if t and 'other' in w['states'] else ', ' if t and o else '') + o)
    have = ', '.join('%d%s' % (c, ' (%s)' % w['texts'][str(c)] if w['texts'].get(str(c), str(c)) != str(c) else '') for c in w['codes'])
    return '%s in %s is %s' % (w['by'], at_text(w['at'], w['w'], w.get('mask')), ('not ' if w['is'] == 'not' else '') + (have if len(w['codes']) < 2 else 'one of ' + have))


def beside_text(w):
    """the states of BESIDE_STATES in words"""
    n, l, here = w['number']['code'], w['list'], w['own']['list']
    words = {'no All Call': 'it is no All Call', 'none': 'no contact of %s has the number %d%s' % (l, n, ' and no other one of %s' % here if here != l else ''), 'this line': 'the All Call with %d in %s is on the line with the same number%s' % (n, l, ', this one' if here == l else ''),
             'another line': 'the All Call with %d in %s is on a line with another number' % (n, l), 'none there, one here': 'no contact of %s has the number %d, but another one of %s' % (l, n, here), 'several': 'two or more All Calls of %s have the number %d' % (l, n),
             'another type': 'a contact of %s with the number %d is no All Call' % (l, n)}
    return ('it is an All Call and ' if 'no All Call' not in w['states'] and 'its_text_says_so' not in w else '') + ('(%s)' if len(w['states']) > 1 else '%s') % ' or '.join(words[k] for k in w['states'])


def own_text(t):
    return 'a tick' if t is True else 'no tick' if t is False else 'any number' if t == '*' else 'an empty box' if t == '' else '`%s`' % t


def signs_text(e):
    return ''.join(', letter `%s` stands for `%s`' % x for x in (e.get('letters') or {}).items())


def split_text(l, x, item):
    """the number of the line of a long list, in words"""
    k, e, big = x['number'], x['number']['split'], '{:,}'.format
    m, w = k['more']['mask'], k['w']
    one = 256**w
    low = [y for y in e['samples'] if y['last_without'] == e['last_line_without'] and y['first_with'] == e['first_line_with']]
    t = '**From line %s on the number doesn\'t fit into %d bytes.** Up to line %s the bits %02x of byte %d of the record are 0. ' % (big(e['first_line_with']), w, big(e['last_line_without']), m, k['more']['at'])
    t += 'From line %s on they hold how many times %s has to be added: line = %s%s + %s x (the bits as a number)%s. ' % (big(e['first_line_with']), big(one), at_text([item, k.get('at', 0)], w), '' if k['first'] else ' + 1', big(one), '' if m & 1 else ', the lowest of them counted as 1')
    t += 'So line %s has 0 in the %d bytes and 1 in the bits. It is the number of the line that decides, not how many lines there are. ' % (big(e['first_line_with']), w) if e['first_line_with'] == one else ''
    t += 'What the other bits of byte %d mean doesn\'t change. ' % k['more']['at']
    t += 'These samples have such lines: %s. ' % ', '.join('`%s` (%s lines, the highest is %s)' % (y['sample'], big(y['lines']), big(y['highest'])) for y in e['samples'])
    if low:
        t += '%s of them have both line %s and line %s, so the place of the change is exact. ' % ('All' if len(low) == len(e['samples']) else str(len(low)), big(e['last_line_without']), big(e['first_line_with']))
    else:
        t += 'No sample has both sides next to each other: the change lies between line %s and line %s. ' % (big(e['last_line_without']), big(e['first_line_with']))
    o = e['highest_line_of_the_other_samples']
    t += 'The highest line in a sample without such lines is %s (`%s`). ' % (big(o['line']), o['sample'])
    if k['more']['never_set']:
        t += 'The bits %02x of byte %d are 0 in all samples. A line that needs more bits would be %s or higher, and no sample has one: the CPS keeps at most 500,000 lines (notes of the bundle). So it isn\'t known what these bits mean. The number of the line can\'t be told if they aren\'t 0; the file has to be refused then.' % (k['more']['never_set'], k['more']['at'], big(one * ((m // (m & -m)) + 1)))
    return t.rstrip()


def renumber(L):
    """the parts of the file get their numbers in the order in which they stand there"""
    new = {}

    def ids(nodes):
        for n in nodes:
            new[n['id']] = 'n%d' % (len(new) + 1)
            for k in ('then', 'item'):
                ids(n.get(k, []))

    def walk(x):
        if isinstance(x, dict):
            return {new.get(k, k): walk(v) for k, v in x.items()}
        if isinstance(x, list):
            return [walk(v) for v in x]
        return new.get(x, x) if isinstance(x, str) else x
    ids(L['structure'])
    return walk(L)


def deciders(e):
    """the settings on which it depends what this encoding shows: [{'at', 'w', 'mask'}]"""
    if isinstance(e, list):
        return [d for x in e for d in deciders(x)]
    if not isinstance(e, dict):
        return []
    own = [{k: e[k] for k in ('at', 'w', 'mask') if k in e}] if e.get('as') == 'case' or 'is' in e and 'at' in e else []
    return [dict(d, w=d.get('w', 1)) for d in own] + [d for k, x in e.items() if k not in ('evidence', 'words', 'texts') for d in deciders(x)]


def refs_in(e):
    """the encodings in it that name lines of another list for a cell of the export"""
    if not isinstance(e, dict) or 'members' in e:
        return []
    return [e] if e.get('as') in ('ref', 'refs') else [y for x in e.get('cases', {}).values() for y in refs_in(x)] + refs_in(e.get('enc')) if e.get('as') in ('case', 'of_line') else []


def missing_case(n, there, known):
    """where is a line that isn't among those that are there? known: it exists, but isn't offered"""
    return ('no line' if n < 1 else 'before' if n < there[0] else 'behind' if n > there[-1] else 'between') + (', not offered' if known else '')


CASES = {'no line': '0, which is no line at all', 'before': 'a line that is missing in front of the first one', 'behind': 'a line that is missing behind the last one', 'between': 'a line that is missing between two others'}


LAST_TEXTS = 3
EVERY = 8   # with so many different numbers in the pictures a rule counts for all of them
NO_MEMBER = 'there, no member'
WAYS = ('first', 'lowest', 'higher', 'next')   # of the members that are there: the first one; the one with the lowest number; the lowest one above the line that is named; the next one behind it, if it is a member


def other_members(k, members, there):
    """way -> member"""
    M = [n for n in members if n in there]
    out = {'first': M[0], 'lowest': min(M)} if M else {}
    if any(n > k for n in M):
        out['higher'] = min(n for n in M if n > k)
    if k in members and [n for n in members[members.index(k):] if n in there]:
        out['next'] = next(n for n in members[members.index(k):] if n in there)
    return out


ANOTHER_RECORD = 'beside', 'apart', 'its number'   # the kinds of DEPENDS that need the number that is shown for all
BESIDE_STATES = ('no All Call', 'none', 'this line', 'another line', 'none there, one here', 'several', 'another type')   # where is the All Call with the number that the windows show for all of them?
APART = BESIDE_STATES[3:]   # it isn't this record, or that isn't known


def place_of(state):
    """0: this record is the one, or there is none; 1: another line has it; 2: anything else"""
    return 0 if state not in APART else 1 if state == 'another line' else 2


BESIDE = ', beside another one'   # a contact that is an All Call, while another contact of the list has the number: the states APART
LINE_STATES = ('none', 'there', 'before', 'between', 'behind', 'empty list')   # ('other', if the number stands for something else in this record) what a setting that names a line of another list can have, for a box that depends on it


WAYS_TEXT = {'lowest': 'the one with the lowest number', 'higher': 'the lowest one above the line that is named', 'next': 'the next one behind the line that is named, if this is a member'}


def instead_case(k):
    return 'a line that is there but is no member' if k == NO_MEMBER else ref_case(k)


def not_instead(e):
    """the cases of such a box that no picture shows"""
    return [k for k in [*CASES, 'empty list'] + ([NO_MEMBER] if 'members' in e else []) if k not in e['instead'] and (k != 'no line' or e['first'] == 1 and '0' not in e.get('words', {}))]


def codes_text(x):
    return ' (only with %s in the file)' % ' or '.join(map(str, x['codes'])) if 'codes' in x else ''


def only_for(e):
    """the types of the lines that a sample names here, if the windows show the number of other types in another way"""
    x = e.get('only_for')
    return '; a line with something else in column "%s" than %s: **unknown**, no sample names one' % (x['name'], ' or '.join('`%s`' % q for q in x['texts'])) if x else ''


def instead_text(e, L):
    """what the box shows for a line that isn't there, or that is no member"""
    t = ''
    for k, x in e['instead'].items():
        t += '; %s%s: ' % (instead_case(k), codes_text(x))
        if 'shows' in x:
            t += ('the first member that is there' + (', **but only if** this is also %s' % ' and '.join(WAYS_TEXT[w] for w in x['or']) if x.get('or') else '') if x['shows'] == 'first member' else '%s' % own_text(x['text'])) + ' (pictures: %s)' % names_text(x['pictures'])
        if 'without_members' in x:
            t += '%sif no member is there%s: %s (pictures: %s)' % (', and ' if 'shows' in x else '', codes_text(x['without_members']), own_text(x['without_members']['text']), names_text(x['without_members']['pictures']))
    return t + '; for %s it is **unknown**, no picture shows the box then' % ' or '.join(map(instead_case, not_instead(e))) + ('. The members: ' + way(e['members'], L) if 'members' in e else '')


def case_text(k, e):
    a = CASES[k.split(',')[0]].replace('is missing', 'doesn\'t exist') if e.get('only') else CASES[k]
    return a.replace('doesn\'t exist', 'exists but isn\'t offered') if k.endswith('not offered') else a


def not_pictured(e):
    """the cases of a missing line that no picture shows"""
    have = [k + x for k in CASES if k != 'no line' or e['first'] == 1 and '0' not in e.get('words', {}) for x in (('', ', not offered') if e.get('only') and k != 'no line' else ('',))]
    return [k for k in have if k not in e['gone_in'] and not ('always' in e and k in ('no line', 'before', 'empty list'))]   # always: line 1 is there in any case


def ref_case(k):
    return 'a line that is named while the whole list is empty' if k == 'empty list' else CASES[k]


def not_exported_cases(e, have='missing_in'):
    """the cases of a missing line that no sample has in this cell"""
    return [k for k in [*CASES, 'empty list'] if k not in e[have] and (k != 'no line' or e['first'] == 1 and '0' not in e.get('words', {}))]


def not_in_window(f, x):
    """[(encoding, cases)]: a window that shows the words of the export: the cases of a missing line that samples have in the export, but no picture in the window"""
    if 'missing_pictured' not in f:
        return []
    out = [(e, [k for k in e['missing_in'] if k not in f['missing_pictured']]) for e in refs_in(x['columns'][f['column']]['enc']) if e['missing'] is not None]
    return [(e, cases) for e, cases in out if cases]


def only_in_window(x):
    """the fields of a window whose bytes no column of the export of this list reads"""
    cells = {(n, p + i) for c in x['columns'] if c['enc'] for n, p, w, _ in used_cells(c['enc']) for i in range(w)}
    return [f['field'] for f in x['fields'] if f['enc'] and not any((n, p + i) in cells for n, p, w, _ in used_cells(f['enc']) for i in range(w))]


def unknown_when(L):
    """[field, condition] for every case in which a reader can't tell the value: from the encodings alone, so nothing is left out"""
    out = []

    def add(name, when):
        if [name, when] not in out:
            out.append([name, when])

    def walk(e, name, part=''):
        if e is None:
            return add(name, 'always: no place in the file was found for it')
        a = e['as']
        at = at_text(e['at'], e.get('w', 1), e.get('mask')) if 'at' in e else ''
        w = 256 ** e.get('w', 1)
        if a in ('choice', 'table', 'tick') and not (a == 'choice' and not e.get('texts')):
            m = e.get('mask', 255) if e.get('w', 1) == 1 else w - 1
            low = m & -m if 'mask' in e else 1
            have = {e['on'], e['off']} if a == 'tick' else {(i + e['first']) * low for i in range(len(e['texts']))} if 'first' in e else set(map(int, e['codes']))
            have |= set(map(int, e.get('untouched', {})))
            top = e['from'][0] if 'from' in e else w
            if any(c not in have for c in range(top) if c & m == c):
                add(name, 'if %sthe code in %s isn\'t one of those given' % (part, at))
        if 'no_finer' in e:
            add(name, 'if the number in %s times %s needs more than %d decimals: no sample has that' % (at, '%d/%d' % tuple(e['mul']), e['decimals']))
        if 'within' in e:
            add(name, 'if the number in %s has more than %d figures and is more than %d off from the rounded one' % (at, e['figures'], e['within']))
        if 'other_unit' in e and 'only_after' in e['other_unit']:
            u = e['other_unit']
            add(name, 'if %s is %d (%s: `%s`) and the number in %s isn\'t 0: the window shows the number as it is, like the export, until the window %s has been opened since the CPS was started, and the number times %s, rounded, from then on. The file doesn\'t say which' % (at_text(u['if']['at'], 1, u['if'].get('mask')), u['if']['code'], u['by'], u['text'], at, u['only_after']['window'], '%d/%d' % tuple(u['mul'])))
        if 'other_unit' in e:
            u = e['other_unit']
            odd = [c for c in range(u['up_to'] + 1) if len(possible(c, u)) > 1]
            if odd:
                add(name, 'if %s is %d (%s: `%s`) and the number in %s gives different whole numbers times %s and times %s, both rounded: %d of the numbers up to %d, the smallest is %d. The pictures leave open how many decimals the factor has' % (at_text(u['if']['at'], 1, u['if'].get('mask')), u['if']['code'], u['by'], u['text'], at, *(float(Fraction(*u[k])) for k in ('from', 'to')), len(odd), u['up_to'], odd[0]))
        if 'zero_behind' in e:
            add(name, 'if one of the %d bytes behind it (from %s) isn\'t 0: only %d values were seen, and it may be longer' % (e['zero_behind'], at_text([e['at'][0], e['at'][1] + e['w']]), e['seen']))
        if a in ('octal', 'hex') and (max(map(int, e['behind'])) + (8 if a == 'octal' else 16) ** e['figures']) < w:
            add(name, 'if the number in %s is too large for %d figures' % (at, e['figures']))
        if a == 'chars':
            add(name, 'if there is a control character%s in %s%s' % (' other than a tab' if e.get('tab') else '', at, ', or its number of letters doesn\'t fit' if e['side'] == 'last' else ''))
        if a == 'case' and 'open' in str(e):
            for c, x in e['cases'].items():
                if 'open' in x:
                    u = x['open']
                    odd = [n for n in range(u['up_to'] + 1) if len(possible(n, u)) > 1]
                    half = [n for n in odd if n * Fraction(*x['mul']) % 1 == Fraction(1, 2)]
                    add(name, 'if %s is %s (%s) and the number in %s gives different whole numbers times %s and times %s, both rounded, or exactly a half: %d of the numbers up to %d. With exactly a half: %s; the smallest of the others is %d. The samples leave open how a half is rounded and with how many decimals the CPS has the factor' % (at, c, e['by'], at_text(x['at'], x['w']), *(show(Fraction(*u[k]), 9) for k in ('from', 'to')), len(odd), u['up_to'], ', '.join(map(str, half)), min(set(odd) - set(half))))
        if a == 'case' and any(str(c) not in e['cases'] for c in range(256) if c & e.get('mask', 255) == c):
            add(name, 'if %s%s has none of the codes %s' % (at, ' (%s)' % e['by'] if e.get('by') else '', ', '.join(e['cases'])))
        if a == 'shown_by':
            for x in e['not_seen'] + e.get('no_picture', []):
                add(name, 'if it has %s%s: %s' % (' or '.join(own_text(t) for t in x['own']), ''.join(' and ' + met_text(w) for w in x['where']), x['why']))
            walk(e['of'], name)
        if a == 'ref' and 'instead' in e:
            add(name, 'if it names %s, in list %s: no picture shows the box then' % (' or '.join(map(instead_case, not_instead(e))), e['list']))
            for k, x in e['instead'].items():
                if 'codes' in x:
                    add(name, 'if it names %s, in list %s, and this is another line than %s: no picture shows the box then' % (instead_case(k), e['list'], ' or '.join(str(c + 1 - e['first']) for c in x['codes'])))
                if x.get('or'):
                    add(name, 'if it names %s, in list %s, unless the first member that is there is also %s: the pictures leave open which of them is shown' % (instead_case(k), e['list'], ' and '.join(WAYS_TEXT[w] for w in x['or'])))
                if x.get('shows') == 'first member' and 'without_members' not in x:
                    add(name, 'if it names %s, in list %s, and no member is there' % (instead_case(k), e['list']))
        elif a in ('ref', 'refs') and e['missing'] is None:
            add(name, 'if it names a line that doesn\'t exist in list %s' % e['list'])
        elif a in ('ref', 'refs') and not_exported_cases(e):
            add(name, 'if it names %s, in list %s: no sample has that' % (' or '.join(map(ref_case, not_exported_cases(e))), e['list']))
        if a == 'ref' and 'among' in e:
            add(name, 'if it names a line of list %s that is there but is none of the members in %s: no sample has that' % (e['list'], e['among']['node']))
        if a == 'ref' and 'only_for' in e:
            add(name, 'if the line of list %s that it names has something else in column "%s" than %s: no sample has that' % (e['list'], e['only_for']['name'], ' or '.join('`%s`' % x for x in e['only_for']['texts'])))
        if a == 'line_of' and e['missing'] is None:
            add(name, 'if line %d of list %s doesn\'t exist' % (e['line'], e['list']))
        if a == 'same_line' and not e['other']:
            add(name, 'in line k, if there is no line k in list %s: the CPS exports something there that isn\'t in the file (the same file was exported in different ways)' % e['list'])
        if a == 'by_place':
            add(name, 'in other lines than line 1, if line 1 has something else there than %s' % ' or '.join('`%s`' % x if x else 'an empty text' for x in e['settled_for']))
        if a == 'line' and 'gone_in' in e and not_pictured(e):
            add(name, 'if it names %s, in list %s: no picture shows the box then' % (' or '.join(case_text(k, e) for k in not_pictured(e)), e['list']))
        if a == 'line' and e.get('gone') is None:
            add(name, 'if it names a line of list %s that %s (and the list has others)' % (e['list'], 'doesn\'t exist or isn\'t offered' if e.get('only') else 'doesn\'t exist'))
        if a == 'line' and 'always' not in e and ('empty' not in e or 'empty_for' in e):
            add(name, 'if it names a line of list %s and %s%s: no picture shows the box then' % (e['list'], 'none is offered' if e.get('only') else 'the list is empty', ', but for the number %s' % ' or '.join(map(str, e['empty_for'])) if 'empty_for' in e else ''))
        if a == 'member':
            bad = [t for t, no in (('the zone has fewer members than the code in %s' % at, 'beyond' not in e), ('there is no zone', 'no_zone' not in e), ('the zone that the file names doesn\'t exist', not e['zone'].get('gone'))) if no]
            if bad:
                add(name, 'if ' + ', or '.join(bad))
            if e['zone'].get('gone') and not_pictured(e['zone']):
                add(name, 'if the box with the zone names %s, and this box a member: no picture shows it' % ' or '.join(CASES[k] for k in not_pictured(e['zone'])))
        if a == 'table_line':
            n = e.get('no_number')
            add(name, 'if it names a line of table %s that has no number' % e['table'] + (', unless %s' % ' or '.join('this line is %s and its "%s" %s' % ({'before': 'in front of all lines with a number', 'behind': 'behind all lines with a number', 'between': 'between two lines with a number', 'empty list': 'in a table in which no line has a number'}[x['case']], n['other']['field'], 'is still there' if x['other_left'] else 'is empty') for x in n['cases']) if n else '') + (', or can mean different lines' if len(e['means']) > 1 else ''))
        for k in ('is', 'of', 'sign', 'plus', 'enc', 'first_line', 'other_lines', 'other'):
            if isinstance(e.get(k), dict):
                walk(e[k], name)
        for c, x in e.get('cases', {}).items():
            if 'only_empty' in x:
                add(name, 'if %s%s has the code %s and the text %s isn\'t empty' % (at, ' (%s)' % e['by'] if e.get('by') else '', c, x['node'][-1]))
            walk(x, name, '%s has the code %s and ' % (e['by'], c) if e.get('by') and sum(y['as'] == x['as'] for y in e['cases'].values()) == 1 else '')
    for f in L['fields']:
        walk(f['enc'], '%s: %s' % (f['window'], f['field']))
    for part in ('lists', 'tables'):
        for l, x in L[part].items():
            for c in x.get('columns', []):
                for e in c.get('encs', [c.get('enc')]):
                    walk(e, '%s, column "%s"' % (l, c['name']))
            for f in x.get('fields', []):
                c = f.get('column')
                if f['enc'] is None and isinstance(c, int):
                    walk(x['columns'][c]['enc'], '%s: %s' % (f['window'], f['field']))
                else:
                    walk(f['enc'], '%s: %s' % (f['window'], f['field']))
                    if isinstance(c, int) and f.get('same_words'):
                        walk(x['columns'][c]['enc'], '%s: %s' % (f['window'], f['field']))
                for e, cases in not_in_window(f, x):
                    add('%s: %s' % (f['window'], f['field']), 'in the window, if it names %s, in list %s: no picture shows it. The cell of the export is known' % (' or '.join(map(ref_case, cases)), e['list']))
    for l, x in L['lists'].items():
        for p, y in x.get('always_fields', {}).items():
            for f, v in y.items():
                if isinstance(v, dict) and 'unknown' in v:
                    add(f, 'in line %s, if the file has no record of it: %s' % (p, v['unknown']))
        for p, y in x.get('window_lines', {}).items():
            for f in x['fields']:
                k = '%s: %s' % (f['window'], f['field'])
                t = last_text(y['fields'].get(k), L, field_encoding(f, x))
                if t:
                    exported = isinstance(f.get('column'), int) or places_in(field_encoding(f, x)) & {q for c in x['columns'] for q in places_in(c['enc'])}
                    add(k, 'in line %s, %s. %s' % (p, t, 'The cells of the export are known' if exported else 'No export has this box'))
    return out


def places_in(e):
    """all places that an encoding reads"""
    return ({tuple(e['at'])} if 'at' in e else set()).union(*map(places_in, e.values())) if isinstance(e, dict) else set().union(*map(places_in, e)) if isinstance(e, list) else set()


def last_text(g, L, e=None):
    """when a field of the window of one of the last two channels is unknown; e: its encoding"""
    if not g:
        return 'always: no picture shows the window of this line'
    if 'list' in g:
        words = {'there': 'a line that is there', 'empty list': 'a line, while the whole list is empty', **CASES}
        return 'unless it names %s, in list %s: no picture of these two lines shows another case' % (' or '.join('`%s`' % x['case'][6:] if x['case'].startswith('word: ') else words[x['case']] + (' (it shows %s)' % own_text(x['text']) if 'text' in x else '') for x in g['seen']), g['list'])

    def part(p):
        if e['as'] == 'case':
            return '%s is %d' % (at_text(e['at'], 1, e.get('mask')), p)
        if e['as'] == 'table_line':
            return 'it names %s line' % ('a' if p else 'no')
        r = e['rules'][p]
        return 'it has %s%s' % (' or '.join(map(own_text, r['own'])), ''.join(' and ' + met_text(w) for w in r['where']))
    if 'texts' in g:
        if not g['seen']:   # it doesn't depend on another field
            return None
        parts = len(e['cases']) if e['as'] == 'case' else 2 if e['as'] == 'table_line' else len(e['rules'])
        if len({x['part'] for x in g['seen']}) == parts:   # each is shown
            return None
        return 'unless %s: no picture of these two lines shows another case' % '; or '.join(part(x['part']) for x in g['seen'])
    return 'unless it is %s: no picture of these two lines shows another value' % ' or '.join(own_text(x['text']) + (', where %s' % part(x['part']) if 'part' in x else '') for x in g['seen'])


def field_encoding(f, x):
    """its own encoding, or that of its column"""
    return f['enc'] or (x['columns'][f['column']]['enc'] if isinstance(f.get('column'), int) else None)


def cell_text(t):
    return t.replace('|', '\\|').replace('\n', ' ')


def table(head, rows):
    return ['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(cell_text(str(x)) for x in r) + ' |' for r in rows]


def used_cells(e):
    """[(part, first byte, bytes, mask)] that an encoding reads"""
    out = []
    if isinstance(e, dict):
        if 'at' in e and isinstance(e['at'], list):
            w = 3 if e.get('as') == 'degrees' else e.get('w', 1)
            out.append((e['at'][0], e['at'][1], w, e.get('mask', 255) if w == 1 else 255))
            if 'count' in e:
                out.append((e['at'][0], e['at'][1] + e['count'], 1, 255))
        if e.get('as') == 'of_line' and 'letters' in e:
            out.append((*e['letters'], 1, 255))
        for k, v in e.items():
            if k not in ('at', 'letters'):
                out += used_cells(v)
    elif isinstance(e, list):
        for v in e:
            out += used_cells(v)
    return out


KINDS = {'bytes': 'fixed', 'text': 'text', 'opt': 'switch', 'list': 'list', 'same': 'one for each record', 'block': 'list with its size', 'sub': 'members', 'packed': 'packed texts'}


def layout_text(L):
    """the whole layout for a reader who has only this text"""
    C, out = L['check'], []
    say = out.append
    code = lambda t: '`%s`' % t
    judges = {'export': 'export', 'window': 'window', 'typed': 'as typed'}
    parts, home = {}, {}

    def walk(nodes, owner):
        for n in nodes:
            parts[n['id']], home[n['id']] = n, owner
            walk(n.get('item', []) + n.get('then', []), n['list'] if n['t'] in ('list', 'block', 'same') else owner)
    walk(L['structure'], None)
    known = {n['text']: n for n in C['lengths']}
    assumed = {i for n in parts.values() if n.get('assumed') for i in [n['id']] + [x['id'] for x in n['then']]}

    # who uses which byte
    users = collections.defaultdict(list)
    for f in L['fields']:
        for c in used_cells(f['enc']):
            users[c].append('%s: %s' % (f['window'], f['field']))
    for l, x in L['lists'].items():
        for c in x.get('fields', []):
            for u in used_cells(c['enc']):
                users[u].append('%s: %s' % (c['window'], c['field']))
        for c in x.get('columns', []):
            for u in used_cells(c['enc']):
                users[u].append('export column "%s"' % c['name'])
    for l, x in L['tables'].items():
        for c in x.get('fields', []) + x.get('columns', []):
            for k, e in enumerate(c.get('encs', [])):   # the lines are in parts of their own
                for u in used_cells(e):
                    users[u].append('table %s, line %d: %s' % (l, k + 1, c['name']))
            for p, a, w, m in used_cells(c.get('enc')):
                if x['lines'] == 1:
                    users[p, a, w, m].append('export column "%s" of %s' % (c['name'], l))
                else:
                    users[p, a, w, m].append('table %s, line 1: %s' % (l, c.get('field', c.get('name'))) + (' (next line: + %d)' % c['step'] if c.get('step') else ''))
    users[C['size']['node'], 0, 4, 255].append('size of the file, less %d' % C['size']['less'])
    users[L['mode']['at'][0], L['mode']['at'][1], 1, 255].append('frequency mode')
    for x in C['signature']:
        users[x['at'][0], x['at'][1], len(x['text']), 255].append('always the letters `%s`' % x['text'])
    for x in C['lengths']:
        users[x['at'][0], x['at'][1], 1, 255].append('number of letters of the text %s' % x['text'])
    for l, x in L['lists'].items():
        if x['number']:
            item = parts[x['node']]['item'][0]['id']
            users[item, x['number'].get('at', 0), x['number']['w'], 255].append(line_number('number of the line', x['number']['first']))
            if 'more' in x['number']:
                users[item, x['number']['more']['at'], 1, x['number']['more']['mask']].append('the highest bits of the number of the line')
    for x in L['unknown']:
        users[x['at'][0], x['at'][1], x['bytes'], x.get('bits', 255)].append('UNKNOWN: differs between samples (%s)' % ', '.join('%s in %d' % (v, n) for v, n in x['values'].items()))
    for x in L['constant']:
        users[x['at'][0], x['at'][1], x['bytes'], x.get('bits', 255)].append('constant %s in all samples, meaning unknown' % x['value'])

    def bytes_of(p):
        """table of a fixed part: which bytes are what"""
        rows = []
        for (q, a, w, m), who in sorted(((k, v) for k, v in users.items() if k[0] == p), key=lambda x: (x[0][1], -x[0][2], x[0][3])):
            names = list(dict.fromkeys(who))
            plain = [x for x in names if not x.startswith('export column')]
            rows.append(('%d' % a if w == 1 else '%d ... %d' % (a, a + w - 1), '' if m == 255 else '%02x' % m, '; '.join(plain or names)))
        return table(['byte', 'bits', 'what'], rows)

    def part_line(n, depth=0):
        k, t = n['t'], ''
        if k == 'bytes':
            t = '%d byte%s' % (n['n'], 's' if n['n'] > 1 else '')
        elif k == 'text':
            if n.get('len') == 'before':
                t = 'a text without a closing 0; its number of letters is in %s' % at_text(known[n['id']]['at'])
            elif n['max']:
                t = 'a text of at most %d letters; a shorter one is closed by a byte 0, one of %d letters is not' % (n['max'], n['max'])
                if n.get('always_full'):
                    t = 'a text of %d letters, without a byte 0 behind it. No sample has a shorter one: whether that would be closed by a byte 0 or filled up is unknown' % n['max']
            else:
                t = 'a text, closed by a byte 0' + ('; the longest in the samples has %d letters, so it isn\'t known whether a longer one may stand without its 0' % n['longest_seen'] if n.get('open') else '')
            if n.get('field'):
                t += '. ' + ': '.join(n['field'])
            if n['id'] in known and n.get('len') != 'before':
                t += '. %s holds its number of letters' % at_text(known[n['id']]['at'])
        elif k == 'opt':
            t = 'one byte: 0 = nothing follows, else the parts inside follow%s' % (' (no sample has it set; taken over from the ones beside it)' if n.get('assumed') else '')
        elif k == 'list':
            t = 'list %s: %s with the number of records, then the records' % (n['list'], 'one byte' if n['w'] == 1 else '%d bytes' % n['w'])
        elif k == 'same':
            t = 'for each record of list %s, in the same order' % n['of']
        elif k == 'block':
            tail = C['tails'][n['id']]
            t = 'list %s: %d bytes with the size in bytes of all that follows of this list, then the records, then one more byte, which counts in the size and carries no value (with records %s; without records it was left over from before: %s)' % (n['list'], n['w'], ', '.join(tail['with records']), ', '.join(tail['without records']))
        elif k == 'sub':
            t = 'one byte with the number of members, then %d byte%s for each' % (n['iw'], 's' if n['iw'] > 1 else '')
        elif k == 'packed':
            t = '%d texts of letters of %d bits, one directly behind the other, each closed by a letter 0; the lowest bits of a byte come first; the last byte is filled up with bits %d' % (n['n'], n['bits'], C['padding'])
        return (chr(160) * 4 * depth + n['id'], t)

    counts = collections.Counter()
    for f in L['fields'] + [f for x in L['lists'].values() for f in x.get('fields', [])] + [f for x in L['tables'].values() for f in x.get('fields', [])]:
        counts['unknown' if f['sure'].startswith('unknown') else f['sure']] += 1

    say('<!-- SPDX-License-Identifier: MIT -->\n<!-- Copyright (c) 2026 The RadioFoundry Authors -->\n')
    say('# How the CPS of the AnyTone AT-D578UV writes a .rdt file\n')
    say('Written by `anytone-rdt-d578uv-analyse.py` from the open samples, together with `anytone-rdt-d578uv-layout.json`, which holds the same. %s.\n' % L['files'].rstrip('.'))
    say('The samples `random-*` and `edited-*` are the first set of `anytone-rdt-d578uv-deviations.md`, section 17: they were held back until the fourth layout was tried on them, and are open samples since then, used here like all others. The same holds for `fresh-*`, the second set, and `third-*`, the third set (section 29). The samples `tick-*` (section 21) were made to find out when the box Talk Around(Simplex) shows its tick.\n')
    say('## How to read this\n')
    say('The file is a row of parts without gaps. Many parts have a length that depends on the content, so there are no fixed positions in the file: a reader goes through it part by part from the left. The parts have the names n1, n2 ... in the order of the file; a part inside a list or an optional part has a name of its own. `n58 + 23` is byte 23 of part n58, counted from 0.\n')
    say('- Numbers are unsigned, with the low byte first, if nothing else is said. Bits are given as a hexadecimal mask of the byte.\n- Texts are in code page 1252 (`%s`), but the packed texts have letters of 7 bits.\n- "Line" is the line number that the CPS shows, counted from 1.\n- "Code 3 ... 9 = `a`, `b` ... `c`" means even steps.\n- **sure**: shown by samples that differ from each other in just this. **likely**: the samples show it, but one thing is taken over from another field or not settled; the text says what. **unknown**: not settled.\n- "Judged by": what shows the right value of a field. `export`: the CSV export. `window`: what the window shows, since there is no export of it. `as typed`: neither shows it.\n' % L['letters'])
    cols = collections.Counter(c['sure'] for part in ('lists', 'tables') for x in L[part].values() for c in x.get('columns', []))
    say('Of the %d fields of windows %s. The columns of the exports are counted by themselves: of %d %s. A field or column that is sure can still be unknown in some files: "Where a value can be unknown" names each condition.\n' % (sum(counts.values()), ', '.join('%d are %s' % (counts[k], k) for k in ('sure', 'likely', 'unknown')), sum(cols.values()), ', '.join('%d are %s' % (cols[k], k) for k in ('sure', 'likely', 'unknown'))))
    say('**What a window shows** means here: what it shows when it has just been opened, before any key or click. The CPS can change a box while the focus moves through the window, although nothing is typed: with two different frequencies the tick of Talk Around(Simplex) goes when the focus leaves one of the three frequency boxes (`anytone-rdt-d578uv-tick.md`; pictures `tick-*-look-*-3`). The file and the export keep the value until OK is pressed. Many older pictures were taken after one or two Tabs. Where only such pictures show that a box has something else than the file, the value is unknown, unless the record says that the box never looked otherwise.\n')

    say('## Model, frequency mode, version of the CPS\n')
    say('- The file begins with the letters %s, and ends with them. Behind the size stand the letters `%s`, then %s. They are the same in all samples of every build, for both models that the CPS offers. So the file **doesn\'t tell** the version of the CPS or whether the model was D578UV or D578UVII; what the letters mean is unknown.' % (code(C['signature'][0]['text']), C['signature'][1]['text'], ', '.join(code(x['text']) for x in C['signature'][2:-1])))
    say('- The size of the file less %d stands in %s.' % (C['size']['less'], at_text([C['size']['node'], 0], 4)))
    say('- The frequency mode is in %s (%d modes in the samples, for example %s):\n' % (at_text(L['mode']['at']), L['mode']['seen'], ', '.join(code(x) for x in L['mode']['samples'][:3])))
    out.extend(table(['code', 'mode', 'range shown'], [(c, t, (code(L['mode']['ranges'][c]).replace('\r\n', '`, CR LF, `')) if c in L['mode']['ranges'] else 'not known') for c, t in L['mode']['codes'].items()]))
    say('\n**Builds.** The files of the other builds of the CPS were compared byte by byte with those of the main build that have the same name (`opened-by-...`: the build opened a file of the main build and saved it again; it is compared with the file as it was before):\n')
    out.extend(table(['folder of the bundle', 'files that are the same', 'files that differ'], [(k, x['same'], ', '.join('%s (%d bytes)' % (code(y['sample']), y['bytes_that_differ']) for y in x['others']) or 'none') for k, x in L['builds'].items()]))
    say('\nWhere one differs, it is only in the byte behind a list without records, which carries no value (see ' + ' and '.join(C['tails']) + '). So the build doesn\'t change the file. %d files with the same content were exported by two builds: the exports are the same%s.\n' % (L['exported_twice']['files'], ''.join(', but for column %d ("%s") of %s' % (x['column'] + 1, L['lists'][x['list']]['columns'][x['column']]['name'], x['list']) for x in L['exported_twice']['differences'])))

    say('## The parts of the file in their order\n')
    rows = []

    def add(nodes, depth):
        for n in nodes:
            a, t = part_line(n, depth)
            rows.append((a, KINDS[n['t']], t))
            add(n.get('item', []) + n.get('then', []), depth + 1)
    add(L['structure'], 0)
    out.extend(table(['part', 'kind', 'content'], rows))
    say('\nParts that are set in belong to the part above: they stand in each record of the list, or behind the switch.\n')

    say('## Every byte of the fixed parts\n')
    say('Export columns are only named where no field of a window is.\n')
    for i, n in parts.items():
        if n['t'] == 'bytes':
            say('### %s (%s%d byte%s)\n' % (i, 'in each record of %s, ' % home[i] if home[i] else '', n['n'], 's' if n['n'] > 1 else ''))
            out.extend(bytes_of(i) if any(k[0] == i for k in users) else ['nothing known'])
            say('')

    say('## Fields of the windows that are there once\n')
    long = {}

    def shorten(t):
        """the same long row of texts is written once"""
        k = t.find(': ')
        t, rule = (t + '. **What').split('. **What')[:2]
        rule = '. **What' + rule if rule else ''
        if len(t) < 400 or k < 0 or any(x in t for x in ('the number of a line of', 'the n-th member', 'the window shows it times')):   # only rows of texts
            return t + rule
        name = long.setdefault(t[k + 2:], 'row of choices %d' % (len(long) + 1))
        return t[:k + 2] + 'see ' + name + rule

    def where(c):
        if c['enc'] is None and 'always_seen' in c:   # no place, although the value is the same in all samples
            return way(None, L) + '; in all samples it is %s, but whether another value can stand there isn\'t known' % code(c['always_seen'])
        return shorten(way(c['enc'], L))

    def field_rows(fields, l=None):
        rows = []
        for f in fields:
            e, note = f['enc'], ''
            t = way(e, L)
            if l and isinstance(f.get('column'), int):
                c = L['lists'][l]['columns'][f['column']]
                if e is None or not (e['as'] in ('tick', 'shown_by') or e.get('texts')) and f.get('same_words'):
                    t = way(c['enc'], L)
                note = ', column "%s"%s' % (c['name'], '' if f.get('same_words', True) else ' (other words than the window)')
            elif f.get('columns') or f.get('column'):
                note = ', column ' + ' and '.join('"%s"' % c for c in f.get('columns') or [f['column']]) + ('' if f.get('same_words', True) else ' (in metres; the window can show feet)' if e and 'other_unit' in e else ' (other words than the window)')
            for e, cases in not_in_window(f, L['lists'][l]) if l else ():
                t += '. **In the window this is unknown** for %s: no picture shows it. The export is as said here' % ' or '.join(map(ref_case, cases))
            if f.get('missing_pictured'):
                t += '. In the window: ' + '; '.join('%s: pictures %s' % (ref_case(k), names_text(v)) for k, v in f['missing_pictured'].items())
            if f.get('set_aside'):
                t += '. Not used: %s, which %s taken after the focus had left another box; the record says that the window looked as before OK at first' % (' and '.join('`%s` (line %d: %s, the file has %s)' % (x['picture'], x['line'], x['shows'], x['file']) for x in f['set_aside']), 'was' if len(f['set_aside']) == 1 else 'were')
            rows.append((f['field'], where(f) if e is None and 'always_seen' in f else shorten(t), f['sure'], judges[f['judge']] + note, '%d' % f['values_seen'], ', '.join(code(s) if not s.startswith('...') else s for s in f.get('samples', [])) or 'all exports of the list'))
        return rows
    head = ['field', 'where and how', 'how sure', 'judged by', 'values seen', 'samples that show it']
    for w in dict.fromkeys(f['window'] for f in L['fields']):
        say('### %s\n' % w)
        out.extend(table(head, field_rows([f for f in L['fields'] if f['window'] == w])))
        say('')

    say('"5Tone Setting: Information ID NO." isn\'t in the file: it only chooses which line of the list 5Tone information the window shows (source: notes of the bundle).\n')
    say('## Lists\n')
    say('The number of records stands in front of the records (one byte or two, or the size in bytes; see the parts). Only lines that exist are in the file. Each record begins with the number of its line, so lines may have gaps; the records are in ascending order of that number in all samples of %s. No number is there twice. A line that was deleted or emptied is simply not there: no mark of it is left. In an empty list only the number 0 is there.\n' % ('all lists that have one' if set(C['ascending']) == {l for l, x in L['lists'].items() if x['number']} else ', '.join(C['ascending'])))
    for l, x in L['lists'].items():
        say('### %s\n' % l)
        n = parts[x['node']]
        t = 'Part %s, records of %s. At most %d record%s in a sample; highest line in a sample: %d. ' % (x['node'], ' + '.join(y['id'] for y in n['item']), x['most_records'], 's' if x['most_records'] > 1 else '', C['highest_place'][l])
        if x['number']:
            t += 'Which line it is stands in %s: %s.' % (at_text([n['item'][0]['id'], x['number'].get('at', 0)], x['number']['w']) + (', its highest bits in %s' % at_text([n['item'][0]['id'], x['number']['more']['at']], 1, x['number']['more']['mask']) if 'more' in x['number'] else ''), line_number('the number of the line', x['number']['first']))
            if 'more' in x['number']:
                t += '\n\n' + split_text(l, x, n['item'][0]['id'])
        else:
            t += 'The records have no number: the n-th record is line n.'
        if 'most_bytes' in x:
            t += '\n\nThe size in front of the records has %d bytes. The largest one in a sample is %s bytes (`%s`)%s.' % (n['w'], '{:,}'.format(x['most_bytes']['size']), x['most_bytes']['sample'], ', which needs all of them' if x['most_bytes']['size'] >= 256**(n['w'] - 1) else '; the highest byte is 0 in all samples')
        if x.get('behind'):
            t += ' %d byte%s for each record stand%s in a row of its own, part %s.' % (x['behind']['bytes'], *(('s', '') if x['behind']['bytes'] > 1 else ('', 's')), x['behind']['node'])
            if x['behind'].get('zeros_behind_text'):
                t += ' They hold a text up to the first 0; behind it there are only zeros in all samples.'
        for k in x.get('not_exported', []):
            t += ' Record %d is in every file, though the CPS neither shows nor exports it (unknown what it is for).' % k
        if x.get('behind_a_gap'):
            t += ' Windows of lines that stand behind a missing one are in pictures, and show what the record of the line has, but for what is said at the fields: %s.' % names_text(x['behind_a_gap'])
        if x.get('always_shown'):
            t += ' The CPS exports these lines even if they aren\'t in the file, with texts of its own: %s.' % ('; '.join('line %s: %s' % (p, ', '.join('(as for a line that is there, see below)' if v == 'record' else code(v) if v else '(empty)' for v in r)) for p, r in x['always_shown'].items()))
        say(t + '\n')
        for p, y in x.get('window_lines', {}).items():
            say('**The window of line %s (%s).** The first table below holds for the export of this line as for all others. Its window is known only as far as pictures of this line show it (%s): each field of the second table is as said there, for every value that it can have, or else it is **unknown** in this line under this condition: %s.\n' % (
                p, 'Channel VFO A' if int(p) < CHANNEL_LINES else 'Channel VFO B', ', '.join('`%s`' % n for n in y['pictures']) or 'none', '; '.join('"%s" %s' % (f['field'], last_text(y['fields'].get('%s: %s' % (f['window'], f['field'])), L, field_encoding(f, x)) or 'never') for f in x['fields'])))
        if x.get('always_from'):
            say('**The lines that aren\'t in the file, in the words of the window:** %s.\n' % '; '.join('%s %s (%s)' % (f, ' or '.join(dict.fromkeys(('as in the export, up to a zero and without the spaces that fill it up' if 'as_export' in v else own_text(v if isinstance(v, str) else v['text'])) if v != '' and 'unknown' not in v else 'unknown' if v != '' else 'empty' for v in (y[f] for y in x['always_fields'].values()))), w) for f, w in x['always_from'].items()))
        if x.get('without_record'):
            y = x['without_record']
            say('The window always has %d lines. For one without a record it shows: %s.\n' % (y['lines'], ', '.join('%s %s' % (k, code(v['text'] if isinstance(v, dict) else v) if v else 'empty') for k, v in y['shows'].items())))
        if x.get('columns'):
            say('Export:\n')
            if x['header'] != [c['name'] for c in x['columns']]:
                say('The first line of this export has other names than its columns: %s. The columns are counted here by their values.\n' % ', '.join(code(h) if h else '(empty)' for h in x['header']))
            out.extend(table(['column', 'name', 'where and how', 'how sure', 'values seen'], [(k + 1, c['name'] or '(no name)', where(c), c['sure'], c['values_seen']) for k, c in enumerate(x['columns'])]))
            say('')
        if x.get('fields'):
            say('Fields of the window:\n')
            out.extend(table(head, field_rows(x['fields'], l)))
            say('')

    say('## Tables of a fixed number of lines\n')
    for l, x in L['tables'].items():
        say('### %s\n' % l)
        t = '%d line%s, all always in the file.' % (x['lines'], 's' if x['lines'] > 1 else '')
        if x.get('line_bytes'):
            t += ' Each has %d bytes; the place given is that of line 1, line n is (n - 1) x %d further. A line that isn\'t used holds the bytes `%s`.' % (x['line_bytes'], x['line_bytes'], x['empty'])
        elif x['lines'] > 1:
            t += ' The place given is that of line 1; line n is (n - 1) x step further.'
        say(t + '\n')
        if any('encs' in c for c in x['columns']):
            out.extend(table(['column', 'name', 'line', 'where and how', 'how sure', 'values seen'], [(k + 1, c['name'], str(j + 1) if 'encs' in c else 'all', way(e, L), 'likely: no sample uses this line' if 'encs' in c and e['at'][0] in assumed else c['sure'], c['values_seen']) for k, c in enumerate(x['columns']) for j, e in enumerate(c.get('encs', [c.get('enc')]))]))
            say('')
        elif x.get('columns'):
            out.extend(table(['column', 'name', 'line 1', 'step', 'how sure', 'values seen'], [(k + 1, c['name'] or '(no name)', where(c), c['step'] if x['lines'] > 1 else '', c['sure'], c['values_seen']) for k, c in enumerate(x['columns'])]))
            say('')
        if x.get('fields'):
            out.extend(table(head[:2] + ['step'] + head[2:], [(r[0], r[1], f.get('step', ''), *r[2:]) for f, r in zip(x['fields'], field_rows(x['fields']))]))
            say('')
    if long:
        say('## Long rows of choices\n')
        for t, name in long.items():
            say('**%s:** %s\n' % (name, t))

    say('## Bytes that carry no value, or none sometimes\n')
    rows = []
    for x in L['no_value']:
        if 'rounded_to' in x:
            why = 'the window shows only %s: the last digits aren\'t shown' % x['rounded_to']
        elif 'only_if_line' in x:
            why = 'the n-th entry belongs to line n; where the list has no line n, it holds what was left there and is shown nowhere (%d such entries in the samples)' % L['lists'][x['list']]['behind']['left_over']
        else:
            why = 'used only if ' + ' or '.join(' and '.join('%s is %s' % (at_text(c['at'], 1, c['mask']), ' or '.join(map(str, c['codes']))) for c in y) for y in x['used_only_if'])
        rows.append((at_text(x['at'], x['bytes']), x['list'] or '', why))
    for i, x in C['tails'].items():
        rows.append(('the last byte of %s' % i, parts[i]['list'], 'carries no value; with records always %s' % ', '.join(x['with records'])))
    for x in C['unused_texts']:
        rows.append(('text %d of %s' % (x['k'] + 1, x['node']), x['list'], 'not shown anywhere; in the samples %s' % ' or '.join(code(v) if v else 'empty' for v in x['values'])))
    for x in C['between_members']:
        rows.append(('byte %d of each %d of a member in %s' % (x['byte'], x['step'], x['node']), x['list'], 'always %s; meaning unknown' % ', '.join(map(str, x['values']))))
    out.extend(table(['where', 'list', 'why'], rows))

    say('\n## Bytes that differ between samples and belong to no field\n')
    out.extend(table(['where', 'list', 'values (in how many samples)', 'samples'], [(at_text(x['at'], x['bytes'], x.get('bits')), x['list'] or '', ', '.join('%s (%s)' % v for v in x['values'].items()), ', '.join(code(s) for s in x.get('samples', []))) for x in L['unknown']]))
    say('\nAll other bytes that differ between samples belong to a field, to a number of records or letters, or to the places in the table above.\n')
    say('## Bytes that are the same in all samples\n')
    say('What they are for, and whether another value is possible, is unknown.\n')
    out.extend(table(['where', 'list', 'value'], [(at_text(x['at'], x['bytes'], x.get('bits')), x['list'] or '', x['value']) for x in L['constant']]))

    say('\n## Where a value can be unknown\n')
    say('A reader has to give these as unknown, not guess them. This is the whole list: what isn\'t in it has a value in every file that isn\'t refused.\n')
    by = {}
    for name, when in L['unknown_when']:
        by.setdefault(name, []).append(when)
    out.extend(table(['field or column', 'unknown'], [(n, '; '.join(w)) for n, w in by.items()]))
    say('\n## What depends on other parts\n')
    say('- The size in %s depends on the whole file.\n- A reference holds a line number, not a name: a name that is changed in one list shows in all that point there. What is shown for a reference to a line that doesn\'t exist is given with the reference; where nothing is said there, it is unknown.' % C['size']['node'])
    say('- Bytes that hold the number of letters of a text: %s.' % ', '.join('%s for %s%s' % (at_text(x['at']), x['text'], ' (a longer text was cut to %d letters, and the byte still holds the longer number)' % x['cut_at'] if 'cut_at' in x else '') for x in C['lengths']))
    say('- Meanings that depend on another field say so ("depends on").\n- There is no checksum: samples that differ in one setting differ in the bytes of this setting only.\n')
    say('## How to tell a damaged file\n')
    say('Refuse the file if one of these doesn\'t hold:\n')
    for t in ['the letters at the beginning, behind the size and at the end stand there', 'the size in the file fits the file', 'reading part by part ends exactly at the end of the file', 'the frequency mode is one of the table', 'no list has a line number below 1', 'the numbers of the records go up and none is there twice', 'a list with its size is filled exactly by its records', 'the bytes with a number of letters fit their texts', 'texts hold no control characters']:
        say('- ' + t)
    say('\nA changed byte that breaks none of these can\'t be told from a wanted change; a reader then gives another value. A code that isn\'t in the tables above has to be given as unknown, and a changed constant to be reported.')
    return '\n'.join(out) + '\n'


def main(argv):
    if len(argv) != 3:
        print(__doc__.split('\n\n')[1], file=sys.stderr)
        return 2
    root, out = argv[1:]
    gc.disable()   # much faster; nothing here makes cycles worth collecting
    sys.stdout.reconfigure(line_buffering=True)
    SV, line_windows = survey(root)
    layout = derive(load_all(root, SV), SV, line_windows, root, print)
    layout['builds'] = compare_builds(root)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'anytone-rdt-d578uv-layout.json'), 'w', encoding='utf-8') as f:
        json.dump(layout, f, ensure_ascii=False, indent=1)
        f.write('\n')
    with open(os.path.join(out, 'anytone-rdt-d578uv-layout.md'), 'w', encoding='utf-8') as f:
        f.write(layout_text(layout))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
