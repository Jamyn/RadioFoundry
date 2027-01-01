#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Compares what the decoder says about .rdt files with a table of expected values.

  anytone-rdt-d578uv-check.py EXPECTED.jsonl SAMPLES LAYOUT.json DECODE.py REPORT.txt DIFFERENCES.txt [--open] [--jobs N]
  anytone-rdt-d578uv-check.py --look EXPECTED.jsonl SAMPLES LAYOUT.json DECODE.py REPORT.txt DIFFERENCES.txt [--open] [--jobs N]

EXPECTED.jsonl is what anytone-rdt-d578uv-expect.py makes, SAMPLES a folder with
one NAME.rdt for each sample of the table; one run and one report for each
build. The rules are in anytone-rdt-d578uv-check-rules.md. REPORT.txt can be
published: it has names of samples, fields and lists, places and numbers, but
no values. DIFFERENCES.txt has the values that differ, and can't.

Exit code: 0 passed, 1 not passed, 2 the check could not be made. Files and table
are looked at first: if a file is missing, isn't the one of its record or isn't
in the table, if the table isn't whole, or if pictures still have to be read, the
script says so and ends with 2 before the decoder has run once, and there is no
report. The same if a value of a picture was read only once. What is wrong with one sample or one value only, in the table or in the
output of the decoder, doesn't stop the others, and the result is "not passed".
The two baselines and files that are no .rdt files may lie in SAMPLES; they are
left alone. --look: all of that and nothing more: no decoder is run, and there
is no report. --unfinished: goes on although pictures still have to be read; the
other values are compared, and the result is "not passed". --open: for open
samples; the folder may have more files than the table, and the table values that
nobody has read, but then it isn't passed. --older: for a table of samples that
were made without a list of first pictures; the third set has none. They passed
if every sample is read and no value is wrong, as the first plan says: values
with nothing to compare them with are listed with their number and stop nothing.
--jobs: how many processes, 3 if not given, and not more. Samples with long
lists are done one at a time. --proposals: takes a table that was made with
--proposal; the report and its last line say so. --boxes: stricter for the boxes
in CHOSEN: the record and the export don't show that such a box names a line that
is gone, since the CPS often chooses another one. "Unknown" is accepted there
only if an export or a picture of the sample shows what the box names. What is
refused by this alone is listed apart from the wrong values, with a number of its
own, and the result is "not passed".
"""
import bisect
import collections
import fractions
import hashlib
import json
import marshal
import math
import multiprocessing
import multiprocessing.connection
import os
import pickle
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SECONDS = 600                                   # for one file, and one more for every 10,000 bytes of it
JOBS = 3
BASELINES = ('baseline-new', 'baseline-filled')

# lists whose records name records of another list by their line
MEMBERS = ('Zone', 'ScanList', 'ReceiveGroupCallList', 'RoamingZone')
CELLS = {'2Tone decode': ['2Tone decode: ' + f for f in ('1st Tone Frequency[Hz]', '2nd Tone Frequency[Hz]', 'Response', 'Name')]}
WITHOUT_EXPORT = ('5Tone information', 'Friend List', 'Encryption Code', '2Tone decode')
TABLES = ('APRS', 'GPSRoaming', 'HotKey_QuickCall', 'AES Encryption Code', 'ARC4 Encryption Code')
NOT_SPELLED = 'Commercial Mode 000013'          # the survey breaks the line in the middle of this name
HEAVY = 4_000_000                               # bytes of lines: such samples are done one at a time
VALUES, PLACES = 1000, 200                      # so many different values are counted, so many places are kept for the report
VFO_LINES = 4001, 4002                          # of the list Channel: Channel VFO A and B
VFO_CASE = 'Channel VFO A or B (line 4001 or 4002): its pictures in open samples do not show that the rule for other channels holds'
PLAN_NAME = 'P'                                 # AM Air, name, in the export: taken out by the plan itself
NUMBER = ', number of the line'                 # which of the lines a name stands for; the CPS only shows the name
FIXED = {'5Tone information': 16, 'APRS': 1, 'GPSRoaming': 32, 'HotKey_HotKey': 24, 'HotKey_QuickCall': 4}     # "What can't be had"
EMPTY = ('AESEncryptionCode', 'ARC4EncryptionCode')     # always exported without a line
NO_TEXT = ('AES Encryption Code', 'ARC4 Encryption Code')

# Conditions under which the layout may say "unknown" (third plan, "Unknown"; departures, section 15): the words of the layout, with n for
# each place in the file. They are compared letter by letter. A condition that isn't here is never accepted. What the exports, the record
# or a picture have to show is told by Check.shown, Check.single and Check.one_value; the rules have a table of it.
PLACE = re.compile(r'\bn\d+(?: \+ \d+)?')
LINE = "if it names a line that doesn't exist in list %s"
OTHERS = "if it names a line of list %s that doesn't exist (and the list has others)"
WHILE_OTHERS = "if it names a line that doesn't exist in list %s, while the list has others: no sample has that"
NONE = 'if it names a line of list %s and the list is empty: no picture shows the box then'
FRONT = 'if it names a line that is missing in front of the first one, in list %s: no picture shows the box then'
ALWAYS = 'always: no place in the file was found for it'
VFO = 'in line 4001 or 4002, always: no picture shows the window of this line (Channel VFO A or B). The cells of the export are known'
# the same two lines in a layout that gives the values that pictures show there
VFO_UNLESS = re.compile(r"in line (400[12]), unless it (?:is (`[^`]*`|no tick|a tick)(?: with \d+ in n(?: and \d+ in n)*)?: no picture of this line shows another value"
                        r"|names (.+), in list ([\w ]+): no picture of this line shows another case)\. The cells of the export are known")
# the same two lines, in words about more than one value, other settings of the line, or several cases of a line that is named
VFO_TWO = re.compile(r"in line (400[12]), unless it (?:is (?P<is>.+)|names (?P<names>.+), in list (?P<list>[\w ]+)|(?P<has>has .+)): no picture of these two lines shows "
                     r"another (?:value|case)\. (?P<where>The cells of the export are known|No export has this box)")
STANDS = {'in front of the first one': 'front', 'behind the last one': 'behind', 'between two others': 'between'}
NAMED = {'line': 'a line that is there', 'front': 'a line that is missing in front of the first one', 'zero': '0, which is no line at all',
         'empty': 'a line, while the whole list is empty (it shows an empty box)', 'none': '`None`'}
CUSTOMIZE = 'a line, while the whole list is empty (it shows `customize`)'           # R5toneBot, R5ToneEot
# "if it names A or B or C, in list X: ...": what each part says about the line that is named
GONE = re.compile(r"(?:in the window, )?if it names (.+), in list (\w+): (?:no sample has that|no picture shows the box then|no picture shows it\. The cell of the export is known)")
GONE_PARTS = {'0, which is no line at all': 'zero', 'a line that is named while the whole list is empty': 'empty',
              **{"a line that is missing %s" % w: k for w, k in STANDS.items()}, **{"a line that doesn't exist %s" % w: k for w, k in STANDS.items()},
              **{"a line that exists but isn't offered %s" % w: k + ', not offered' for w, k in STANDS.items()},
              'a line that is there but is no member': 'no member'}
NO_MEMBER = 'if it names a line of list Channel that is there but is none of the members in n: no sample has that'
# the three conditions of Hot Key: Digi Call Type that look at the cells of Call Type and Call Object too
KEY_CALL = re.compile(r'if it has (`[^`]*`(?: or `[^`]*`)*) and Hot Key: Call Object in n, 2 bytes names (.+), in list ContactTalkGroups, (with 2 \(Digital\) in n'
                      r"|or Hot Key: Call Type in n isn't 2 \(Digital\), so that the place holds something else): no picture shows it")
KEY_PARTS = {'no line (0)': 'zero', 'a line, while the whole list is empty': 'empty', **{"a line that is missing %s" % w: k for w, k in STANDS.items()},
             **{'a line that is there with `%s` in "Call Type"' % t: 'there, ' + t for t in ('Private Call', 'Group Call', 'All Call')},
             'a line that is there with `All Call` in "Call Type", while another contact of this list has the number 16777215': 'there, All Call, beside another one'}
# The two lists of contacts: what the window shows of an All Call depends on the contacts with this number, and where they are. Words -> Contacts.states
ALL_CALL = '16777215'
CONTACT_WORDS = {'the All Call with 16777215 in ContactTalkGroups is on a line with another number': 'another line',
                 'two or more All Calls of ContactTalkGroups have the number 16777215': 'several',
                 'a contact of ContactTalkGroups with the number 16777215 is no All Call': 'another type',
                 'no contact of ContactTalkGroups has the number 16777215, but another one of DigitalContactList': 'only digital'}
CONTACT_WAYS = '(?:%s)' % '|'.join(map(re.escape, CONTACT_WORDS))
CONTACT_WAYS = '%s(?: or %s)*' % (CONTACT_WAYS, CONTACT_WAYS)
CONTACT = re.compile(r'if it has (?P<has>any number|`[^`]*`(?: or `[^`]*`)*) and (?P<call>it is an All Call and )?\((?P<ways>%s)\): no picture shows it' % CONTACT_WAYS)
CONTACT_NUMBER = re.compile(r'if it has any number and \(it is no All Call or (?P<ways>%s)\) and export column "Radio ID" in n, 3 bytes is 16777215: no picture shows it' % CONTACT_WAYS)
CONTACT_LISTS = {'ContactTalkGroups': ('Contact/Talk Groups: ', 3, 4), 'DigitalContactList': ('Digital Contact List 1: ', 8, 9)}        # the columns Call Type and Call Alert
# the friend's line, by its window, and the export of the contacts
FRIEND_TYPE = 'if the line of list DigitalContactList that it names has something else in column "Call Type" than `Private Call`: no sample has that'
BOTH_IN_FRONT = ('if the box with the zone names a line that is missing in front of the first one, and this box a member: no picture shows it')
NO_ZONE = 'if there is no zone'
NO_KEY = "if there is a control character in n, 64 bytes, or its number of letters doesn't fit"       # the record: confirmed with an empty key box
SQUELCH = "if n (5Tone Setting: Information Function Option) has the code 0 and the text n isn't empty"
HOTKEY = ("in line k, if there is no line k in list Channel: the CPS exports something there that isn't in the file (the same file was exported "
          'in different ways)')
AM_FIRST = {'AM Air: Frequency[MHz]': 'in line 1, if the file has no record of it: no picture shows the window of this line; the export has `108.0000`',
            'AM Air: Scan': 'in line 1, if the file has no record of it: no picture shows the window of this line; the export has `1`',
            'AM Air: Name': 'in line 1, if the file has no record of it: no sample shows it'}       # the record: line 1 was deleted
ANALOG = ("if it names a line that doesn't exist in front of the first one or a line that doesn't exist behind the last one or a line that exists "
          "but isn't offered behind the last one or a line that doesn't exist between two others or a line that exists but isn't offered "
          'between two others, in list Channel: no picture shows the box then')
DIGITAL = "if it names a line of list Channel that doesn't exist or isn't offered (and the list has others)"
DIGITAL_NONE = 'if it names a line of list Channel and none is offered: no picture shows the box then'
R5TONE = 'if it names a line of list 5ToneEncode and the list is empty, but for the number 0: no picture shows the box then'
DECODE = ('if it names a line that is missing in front of the first one or a line that is missing behind the last one or a line that is missing '
          'between two others, in list 2Tone decode: no picture shows the box then')
ZONE_B = ('if it names a line that is missing behind the last one or a line that is missing between two others, in list Zone: no picture shows the '
          'box then')
NO_MEMBERS = "if it names a line that doesn't exist in list Channel and the line has no members"
B_CHANNEL = ("if it names a line that doesn't exist in list Channel, unless this is in front of all members that are there and the first of these "
             'has the lowest number: no picture shows the box then')
# B Channel. The first isn't accepted: nothing outside the file shows that the line which is named was one of the members
B_LEFT_OPEN = ('if it names a line that is missing in front of the first one, in list Channel, unless the first member that is there is also the next one '
               'behind the line that is named, if this is a member: the pictures leave open which of them is shown')
B_NO_MEMBER_THERE = 'if it names a line that is missing in front of the first one, in list Channel, and no member is there'
B_NO_MEMBER = ('if it names a line that is there but is no member, in list Channel, and the file has another number than 0: no picture shows the box then')     # 0: line 1
B_NO_MEMBER_TOO = 'if it names a line that is there but is no member, in list Channel, and this is another line than 1: no picture shows the box then'     # the same in other words
PRIORITY_1 = "in the window, if it names a line that doesn't exist in list Channel: no picture shows it. The cell of the export is known"
NO_NUMBER = 'if it names a line of table %s that has no number'
# not accepted: no export has the line that the channel names, and the picture shows `Off` or a number
NO_NUMBER_UNLESS = {t: NO_NUMBER % t + ', unless this line is ' + ' or this line is '.join('%s and its "%s" is %s' % (w, c, e) for w in (
    'in front of all lines with a number', 'behind all lines with a number', 'between two lines with a number', 'in a table in which no line has a number'))
    for t, c, e in (('AES Encryption Code', 'Encryption Key', 'still there'), ('ARC4 Encryption Code', 'Encryption ID', 'empty'))}
CONTENT_ALL_CALL = "if Hot Key: Digi Call Type has the code 3 and the code in n isn't one of those given"       # 3: `All Call`; given is 0, `Off`
GAP = {'Digital Contact List 1: Call Type': 'if it has `All Call` and a line in front of it is missing (one with a smaller number has no record in the '
       'file): only one record shows it, with `Group Call`: edited-02 (line 3), and the picture was taken after the focus had moved',
       'Digital Contact List 1: TG/DMR ID': 'if it has any number and Digital Contact List 1: Call Type in n, bits 30 is 32 (All Call) and a line in '
       'front of it is missing (one with a smaller number has no record in the file): only one record shows it, with an empty box: edited-02 '
       '(line 3), and the picture was taken after the focus had moved'}
TWO_FEET = ('if n is 1 (GPS/Ranging: Distance Unit: `Inch System`) and the number in n, 2 bytes gives different whole numbers times 3.2808398 and '
            'times 3.28084, both rounded: 88 of the numbers up to 30000, the smallest is 12500. The pictures leave open how many decimals the '
            'factor has')
# what the window shows depends on the windows that were opened before it (asked5-unit-a, -b)
METRES_OR_FEET = ("if n is 1 (GPS/Ranging: Distance Unit: `Inch System`) and the number in n, 2 bytes isn't 0: the window shows the number as it is, like the export, "
                  'until the window Optional Setting has been opened since the CPS was started, and the number times 10000/3048, rounded, from then on. The file '
                  "doesn't say which")
TWO_METRES = ('if n is 1 (APRS: Aprs Alt Data unit) and the number in n, 2 bytes gives different whole numbers times 0.304799990 and times '
              '0.304803706, both rounded, or exactly a half: 189 of the numbers up to 9999. With exactly a half: 625, 1875, 3125, 4375, 5625, '
              '6875, 8125, 9375; the smallest of the others is 812. The samples leave open how a half is rounded and with how many decimals the '
              'CPS has the factor')
FIFTH = 'if the number in n, 3 bytes times 1/100000 needs more than 4 decimals: no sample has that'
UNSEEN = (': no picture shows it', ': no picture has these settings together')      # "if it has A and B is C": every part has to be in the cells of the line

FUNCTION, FUNCTION_NAME = '5Tone Setting: Information Function Option', '5Tone Setting: Information Function Name'
REFERENCE = {'Channel: Radio ID': (12, WHILE_OTHERS % 'RadioIDList'), 'Channel: Scan List': (22, WHILE_OTHERS % 'ScanList'),
             'Channel: Receive Group List': (23, LINE % 'ReceiveGroupCallList'), 'Zone: A Channel': (5, LINE % 'Channel'),
             'Scan List: Priority Channel 2': (10, LINE % 'Channel'), 'Hot Key: Call Object': (4, LINE % 'ContactTalkGroups')}
CELL_REFERENCE = {('Channel', 12): WHILE_OTHERS % 'RadioIDList', ('Channel', 22): WHILE_OTHERS % 'ScanList',
                  ('Channel', 23): LINE % 'ReceiveGroupCallList', ('RoamingZone', 2): LINE % 'RoamingChannel',
                  **{('Zone', c): LINE % 'Channel' for c in (5, 6, 7)}, **{('ScanList', c): LINE % 'Channel' for c in (10, 11, 12)},
                  **{('HotKey_HotKey', c): LINE % 'ContactTalkGroups' for c in (4, 5, 7)}}       # (list, column) -> condition
NAMES = {'Channel: DTMF ID': ('DTMFEncode', 16), 'Channel: 2Tone ID': ('2ToneEncode', 17), 'Channel: 5Tone ID': ('5ToneEncode', 18)}
NUMBERED = {'Channel: AES Digital Encryption': 'AES Encryption Code', 'Channel: ARC4 Encryption Code': 'ARC4 Encryption Code'}
CONTENT = {'Hot Text': 'PrefabricatedSMS', 'State Information': 'HotKey_State'}
R5 = {'Channel: R5toneBot': 47, 'Channel: R5ToneEot': 48}
# cells for which the table has the line that they named before it was gone: (list, column) -> (column with the name, the other list)
GONE_CELL = {**{('Channel', c): (9, 'ContactTalkGroups') for c in (9, 10, 11)}, ('Channel', 12): (12, 'RadioIDList'), ('Channel', 22): (22, 'ScanList'),
             **{('HotKey_HotKey', c): (4, 'ContactTalkGroups') for c in (4, 5, 7)}, **{('Zone', c): (5, 'Channel') for c in (5, 6, 7)},
             **{('Zone', c): (8, 'Channel') for c in (8, 9, 10)}, **{('ScanList', c): (7, 'Channel') for c in (7, 8, 9)},
             **{('ScanList', c): (10, 'Channel') for c in (10, 11, 12)}}
GONE_FIELD = {'Channel: Radio ID': 12, 'Channel: Scan List': 22, 'Hot Key: Call Object': 4, 'Hot Key: Digi Call Type': 4, 'Zone: A Channel': 5,
              'Scan List: Priority Channel 1': 7, 'Zone: B Channel': 8, 'Scan List: Priority Channel 2': 10}
EMERGENCY = {'Alarm Setting: Analog Emergency Channel': 'A', 'Alarm Setting: Digital Emergency Channel': 'D'}      # how the types begin that are offered
EMERGENCY_ID = 'Alarm Setting: Analog Emergency ID'
BOXES = {**dict.fromkeys(EMERGENCY, 'Channel'), 'AM/FM: AM Work Channel': 'AMAir', 'Other: Priority Zone A': 'Zone', 'Other: Priority Zone B': 'Zone', 'Work Mode: MEM Zone(A)': 'Zone', **{'APRS: Report Channel %d' % k: 'Channel' for k in range(1, 9)}}
# boxes for which at least one open sample has a CPS that chose another line when the named one went (anytone-rdt-d578uv-unknown.md): the column of the
# export that shows what they name, or None. With --boxes "unknown" needs that cell or a picture. Empty: nothing that is there is named.
CHOSEN = {**dict.fromkeys(('AM/FM: AM Work Channel', 'AM/FM: FM Work Channel', 'Alarm Setting: Analog Emergency Channel', 'Alarm Setting: Digital Emergency Channel',
                           'Auto repeater: Auto Repeater(UHF)', 'Auto repeater: Auto Repeater(VHF)', 'Other: Priority Zone A', 'Other: Priority Zone B',
                           'Work Mode: MEM Zone(A)', 'Work Mode: MEM Zone(B)', 'Power-on: Startup Channel A', 'Power-on: Startup Channel B')),
          'Channel: Receive Group List': 23, 'Scan List: Priority Channel 2': 10}
# the same for columns: the one with the name. The frequencies beside it are empty for `Off` too
CHOSEN_CELLS = {('Channel', 23): 23, ('RoamingZone', 2): 2, **{('ScanList', c): 10 for c in (10, 11, 12)}, **{('Zone', c): 8 for c in (8, 9, 10)}}
LOST = 'unknown, and neither an export nor a picture of this sample shows what the box names'
# boxes that are there once: (field, what became of the line that they name) -> condition
STATES = {('Alarm Setting: Analog Emergency Channel', 'missing'): ANALOG, ('Alarm Setting: Analog Emergency Channel', 'not offered'): ANALOG,
          ('Alarm Setting: Digital Emergency Channel', 'missing'): DIGITAL, ('Alarm Setting: Digital Emergency Channel', 'not offered'): DIGITAL,
          ('Alarm Setting: Digital Emergency Channel', 'empty'): DIGITAL_NONE,
          ('Alarm Setting: Analog Emergency ID, DTMFEncode', 'missing'): OTHERS % 'DTMFEncode',
          ('Alarm Setting: Analog Emergency ID, 5ToneEncode', 'missing'): OTHERS % '5ToneEncode',
          ('Alarm Setting: Analog Emergency ID, 5ToneEncode', 'empty'): NONE % '5ToneEncode',
          ('Work Mode: MEM Zone(B)', 'missing, not in front'): ZONE_B, ('Auto repeater: Roaming Zone', 'missing, in front'): FRONT % 'RoamingZone', ('Auto repeater: Roaming Zone', 'empty'): NONE % 'RoamingZone'}
STATES.update({(f, state): words % l for f, l in (
    ('AM/FM: AM Work Channel', 'AMAir'), ('AM/FM: FM Work Channel', 'FM'), ('Auto repeater: Auto Repeater(UHF)', 'AutoRepeaterOffsetFrequencys'),
    ('Auto repeater: Auto Repeater(VHF)', 'AutoRepeaterOffsetFrequencys')) for state, words in (('missing', OTHERS), ('empty', NONE))})

# Conditions about something that only the file has. No export, record or picture can show them, so they are never accepted.
ONLY_IN_FILE = [re.compile(p) for p in (
    r"if the code in n(, 2 bytes|, bits (30|c0))? isn't one of those given", r'if n( \([^()]+(\(Simplex\))?\))? has none of the codes \d+(, \d+)*',
    r'if there is a control character (other than a tab )?in n(, (6|10) bytes)?', r'if the number in n, 2 bytes is too large for 3 figures',
    r'if the number in n, 4 bytes has more than 7 figures and is more than 1 off from the rounded one',
    r"if one of the 1 bytes behind it \(from n\) isn't 0: only 2 values were seen, and it may be longer")]


def normal(condition):
    return PLACE.sub('n', condition)


def half_up(n, factor):
    """n times a decimal number, rounded; without the errors of floating point."""
    return math.floor(n * fractions.Fraction(factor) + fractions.Fraction(1, 2))


def two_feet(metres):
    return metres.isascii() and metres.isdigit() and half_up(int(metres), '3.2808398') != half_up(int(metres), '3.28084')


# ---------------------------------------------------------------- conditions that the cells of a line show

def tone_kind(c):
    return 'Off' if c == 'Off' else 'DCS' if c[:1] == 'D' else 'CTCSS'


def dmr_mode(r):
    """The name of the code in the cell. A condition is about the code: with 0 and Simplex Off the window says "Repeater"."""
    return {'0': 'DMO/simplex', '1': 'Repeater', '2': 'DCDM/Double Slot', '3': 'DCDM TS split'}.get(r[45])


# what the export has for a field that a condition names, as the condition writes it
CELL = {'Channel': {'Channel: Color Code': lambda r: r[20], 'Channel: Talk Around(Simplex)': lambda r: 'a tick' if r[31] in ('On', '1') else 'no tick',
                    'Channel: DMR MODE': dmr_mode, 'Channel: Channel Type': lambda r: r[4],
                    'Channel: Reverse': lambda r: 'ticked' if r[25] in ('On', '1') else 'not ticked',
                    'export column "DMR MODE"': lambda r: r[45], 'export column "Simplex"': lambda r: r[36]},
        'ContactTalkGroups': {'export column "Radio ID"': lambda r: r[1], 'Contact/Talk Groups: Call Type': lambda r: r[3], 'Contact/Talk Groups: Call Alert': lambda r: r[4]},
        'DigitalContactList': {'export column "Radio ID"': lambda r: r[1], 'Digital Contact List 1: Call Type': lambda r: r[8], 'Digital Contact List 1: Call Alert': lambda r: r[9]},
        'HotKey_HotKey': {'Hot Key: Call Object': lambda r: r[4], 'Hot Key: Digi Call Type': lambda r: r[8]}}
PART = re.compile(r'((?:export column "[^"]+")|(?:[^`"]+?: [^`"]+?)) in n(?:, \d+ bytes|, bits? [0-9a-f]+)? is (?:one of )?(.+)')
CODE = re.compile(r'(\d+)(?: \(([^()]+)\))?')
HAS = re.compile(r'`[^`]*`(?: or `[^`]*`)*|a tick|no tick|a tick or no tick')


class Cells:
    """The cells of one exported line."""
    ID = 'export column "Radio ID"'                            # of a contact; the words are known with one number only, 16777215

    def __init__(self, name, row):
        self.of, self.row = CELL.get(name, {}), row

    def meets(self, field, condition):
        """Whether every part of "if it has A or B and X is C and ..." is in the cells. What can't be read isn't met."""
        condition = normal(condition)
        end = next((u for u in UNSEEN if condition.endswith(u)), None)
        if not condition.startswith('if it has ') or end is None or field not in self.of:
            return False
        first, *more = re.split(r' and (?=export column "|[A-Z][^`]*?: )', condition[len('if it has '):-len(end)])
        if not HAS.fullmatch(first) or not more:
            return False
        if self.of[field](self.row) not in (re.findall(r'`([^`]*)`', first) or first.split(' or ')):
            return False
        for part in more:
            m = PART.fullmatch(part)
            codes = [CODE.fullmatch(c) for c in m[2].split(', ')] if m else [None]
            if not all(codes) or m[1] not in self.of or m[1] == self.ID and m[2] != ALL_CALL or self.of[m[1]](self.row) not in [c[2] or c[1] for c in codes]:
                return False
        return True


class Contacts:
    """A line of one of the two lists of contacts, for the conditions that look at the other contacts with the number 16777215.
    big: {line: type} of Contact/Talk Groups with this number, or None if it has no export; digital: the same lines of Digital Contact List."""

    def __init__(self, name, row, big, digital):
        self.name, self.row, self.states = name, row, set()
        if big is None:                                        # then nothing is shown
            return
        calls = [k for k, t in big.items() if t == 'All Call']
        if len(calls) == 1 and calls[0] != row[0]:
            self.states.add('another line')
        if len(calls) > 1:
            self.states.add('several')
        if len(calls) < len(big):
            self.states.add('another type')
        if not big and name == 'DigitalContactList' and any(k != row[0] for k in digital):
            self.states.add('only digital')

    @staticmethod
    def words(field, condition):
        """(the match, its list, which field) if these words are ones for this field, or None"""
        m = CONTACT.fullmatch(condition) or CONTACT_NUMBER.fullmatch(condition)
        for name, (first, _, _) in CONTACT_LISTS.items():
            what = field[len(first):]
            if m and field.startswith(first) and what in ('Call Type', 'Call Alert', 'TG/DMR ID') and (m.re is CONTACT_NUMBER or m['has'] == 'any number') == (what == 'TG/DMR ID') and (
                    name == 'DigitalContactList' or 'DigitalContactList' not in m['ways']):
                # Call Type says itself that it is an All Call; for the two other fields the words have to say it
                fits = m.re is CONTACT_NUMBER or (m['has'] == '`All Call`' and not m['call'] if what == 'Call Type' else bool(m['call']))
                return (m, name, what) if fits else None
        return None

    def meets(self, field, condition):
        got = self.words(field, normal(condition))
        if not got or got[1] != self.name:
            return False
        m, _, what = got
        _, kind, alert = CONTACT_LISTS[self.name]
        call = self.row[kind] == 'All Call'
        shown = bool({CONTACT_WORDS[w] for w in re.findall('|'.join(map(re.escape, CONTACT_WORDS)), m['ways'])} & self.states)
        if m.re is CONTACT_NUMBER:
            return self.row[1] == ALL_CALL and (not call or shown)
        if what != 'TG/DMR ID' and self.row[kind if what == 'Call Type' else alert] not in re.findall(r'`([^`]*)`', m['has']):
            return False
        return call and shown


class Gone:
    """A cell or a box that names a line which isn't there, for "if it names a line that is missing in front of the first one or ..., in list X".
    other: the list. states: every place where that line can have been, as the exports before the edit, the record or the cell itself show it; the
    condition has to name all of them. An empty set shows nothing."""

    def __init__(self, other, states, row=None):
        self.other, self.states, self.row = other, frozenset(states), row

    @staticmethod
    def parts(text, words):
        """The parts of a condition as a set, or None if one of them isn't known"""
        got = {words.get(q) for q in re.split(r" or (?=a line|0, which)", text)}
        return None if None in got else got

    def meets(self, field, condition):
        c = normal(condition)
        m, k = GONE.fullmatch(c), KEY_CALL.fullmatch(c)
        if c in (NO_MEMBER, B_NO_MEMBER, B_NO_MEMBER_TOO):
            return self.other == 'Channel' and bool(self.states) and self.states <= ({'no member, not line 1'} | ({'no member'} if c == NO_MEMBER else set()))
        if c == B_NO_MEMBER_THERE:
            return self.other == 'Channel' and self.states == {'front'} and self.row is not None and self.row[2].strip('|') == ''
        if c == NONE % self.other:
            return self.states == {'empty'}
        if m:
            parts = self.parts(m[1], GONE_PARTS)
            return m[2] == self.other and parts is not None and bool(self.states) and {q.split(', not line 1')[0] for q in self.states} <= parts
        if k and self.row is not None and field == 'Hot Key: Digi Call Type' and self.row[8] in re.findall('`([^`]*)`', k[1]):
            if self.row[3] != 'Digital':
                return k[3].startswith('or ')
            parts = self.parts(k[2], KEY_PARTS)
            if parts is not None and 'there, All Call' in parts:       # these words are about each All Call, whatever the other contacts are
                parts = parts | {'there, All Call, beside another one'}
            return self.other == 'ContactTalkGroups' and parts is not None and bool(self.states) and self.states <= parts
        return False


def place_of(k, there):
    """Where line k would be among these lines; None if it is one of them"""
    return 'zero' if k == 0 else 'empty' if not there else None if k in there else 'front' if k < min(there) else 'behind' if k > max(there) else 'between'


class VfoLine:
    """Line 4001 or 4002 of Channel, for "in line 4001, unless it is ...". The cell of the export has to show that the value is another one than
    the one that the condition excepts. value: what the cell says; None where no cell tells it, and then nothing is shown."""
    CELLS = {'Channel: DTMF ID': 16, 'Channel: 2Tone ID': 17, 'Channel: 5Tone ID': 18, 'Channel: 2TONE Decode': 34, 'Channel: R5toneBot': 47, 'Channel: R5ToneEot': 48,
             'Channel: Radio ID': 12, 'Channel: Scan List': 22, 'Channel: Receive Group List': 23}
    NAMES = {'RadioIDList': 2, 'ScanList': 1, 'ReceiveGroupCallList': 1}

    def __init__(self, row, value, lines):
        """lines: a function that gives the lines of a list, or None if they aren't known: numbers, or for NAMES the names"""
        self.row, self.value, self.lines = row, value, lines

    def state(self, field, name):
        """What the cell names, as a key of NAMED, or another word. None: can't be told."""
        c, there = self.row[self.CELLS[field]], self.lines(name)
        if there is None:
            return None
        if name in self.NAMES:
            return 'none' if c == 'None' else 'line' if c in there else 'nothing' if c == '' and not there else None      # an empty list: no line can be named
        if not c.isdigit():
            return None
        if field in R5:                                        # one less than the number of the line, and 100 for "customize"
            if c == '100':
                return 'customize'
            c = str(int(c) + 1)
        k = int(c)
        return 'zero' if k == 0 else 'empty' if not there else 'line' if k in there else 'front' if k < min(there) else 'behind' if k > max(there) else 'between'

    SHOWS = {'Channel: Channel Name': lambda r: r[1], 'Channel: Band Width': lambda r: r[6], 'Channel: Color Code': lambda r: r[20], 'Channel: DMR MODE': dmr_mode,
             'Channel: Optional Signal': lambda r: r[15], 'Channel: Squelch Mode': lambda r: r[14],
             'Channel: Talk Around(Simplex)': CELL['Channel']['Channel: Talk Around(Simplex)']}      # what the file has, as the export tells it
    BESIDE = {**CELL['Channel'], 'Channel: CTCSS/DCS Decode': lambda r: tone_kind(r[7]), 'Channel: CTCSS/DCS Encode': lambda r: tone_kind(r[8]),
              'export column "Optional Signal"': lambda r: r[15]}
    PART = re.compile(r'(export column "[^"]+"|[A-Z][^`"]*?: [^`"]+?) in n is (one of |not )?(.+)')

    @classmethod
    def ways(cls, text):
        """[(values, [(other setting, whether it has to be one of them, its values)])] of "has A or B and X is C; or it has ...", or None"""
        out = []
        for way in text[len('has '):].split('; or it has '):
            first, *more = re.split(r' and (?=export column "|[A-Z][^`]*?: )', way)
            parts = [cls.PART.fullmatch(p) for p in more]
            codes = [[CODE.fullmatch(c) for c in p[3].split(', ')] if p else [None] for p in parts]
            if not HAS.fullmatch(first) or not all(all(c) for c in codes) or any(p[1] not in cls.BESIDE or p[2] == 'not ' and len(c) > 1 for p, c in zip(parts, codes)):
                return None
            out.append((re.findall(r'`([^`]*)`', first) or first.split(' or '), [(p[1], p[2] != 'not ', [c[2] or c[1] for c in q]) for p, q in zip(parts, codes)]))
        return out

    @classmethod
    def known(cls, field, m):
        """Whether these words are ones that can be read, for this field"""
        if m['names']:
            return field in cls.CELLS and set(m['names'].split(' or ')) <= {*NAMED.values(), CUSTOMIZE}
        return field in cls.SHOWS and bool(cls.ways(m['has']) if m['has'] else HAS.fullmatch(m['is']))

    def meets_two(self, field, m):
        """None of the cases that are excepted is the one that the cells of this line have"""
        if not self.known(field, m):
            return False
        if m['names']:
            state, names = self.state(field, m['list']), m['names'].split(' or ')
            return state is not None and NAMED.get(state) not in names and not (state == 'empty' and CUSTOMIZE in names)
        has = self.SHOWS[field](self.row)
        if has is None:
            return False
        if m['is']:
            return has not in re.findall(r'`([^`]*)`', m['is'])
        # a cell that says something else than the texts which the condition has shows that no way holds; each other setting is read from its own cell
        return not any(has in values and all((self.BESIDE[f](self.row) in q) == yes for f, yes, q in parts) for values, parts in self.ways(m['has']))

    def meets(self, field, condition):
        c = normal(condition)
        m = VFO_TWO.fullmatch(c)
        if m:
            return m[1] == self.row[0] and self.meets_two(field, m)
        m = VFO_UNLESS.fullmatch(c)
        if not m or m[1] != self.row[0]:
            return False
        if m[2]:
            if field == 'Channel: DMR MODE':                   # the cell has the code, and the name of 0 depends on Simplex
                return m[2] == '`Repeater`' and (self.row[45] != '0' or self.row[36] != 'Off')
            but = {'no tick': False, 'a tick': True}.get(m[2], m[2].strip('`'))
            return type(self.value) is type(but) and self.value != but
        if field not in self.CELLS:
            return False
        state = self.state(field, m[4])
        return state is not None and NAMED.get(state) not in m[3].split(' or ')


def read_condition(field, condition):
    """'evidence': a condition for which this script knows what has to show it; 'file': only the file could show it; 'never': it isn't
    only about the file, but this script has no way that proves it, so "unknown" is refused there; None: a wording that it doesn't know"""
    c = normal(condition)
    if any(p.fullmatch(c) for p in ONLY_IN_FILE):
        return 'file'
    if c == TWO_METRES and field == 'APRS: Aprs Alt Data':
        return 'never'                 # the record has the feet that were typed, and no sample shows that the file still has them in metres
    if c == B_LEFT_OPEN and field == 'Zone: B Channel' or field in NUMBERED and c == NO_NUMBER_UNLESS[NUMBERED[field]]:
        return 'never'
    if Contacts.words(field, c):
        return 'evidence'
    if KEY_CALL.fullmatch(c) and field == 'Hot Key: Digi Call Type':
        return 'evidence' if Gone.parts(KEY_CALL.fullmatch(c)[2], KEY_PARTS) else None
    n = next((n for n, of in CELL.items() if field in of), None)
    if n and c.startswith('if it has ') and c.endswith(UNSEEN):
        # each part has to be one that can be read, with a field that the export has
        first, *more = re.split(r' and (?=export column "|[A-Z][^`]*?: )', c[len('if it has '):-len(next(u for u in UNSEEN if c.endswith(u)))])
        parts = [PART.fullmatch(p) for p in more]
        return 'evidence' if HAS.fullmatch(first) and parts and all(m and m[1] in CELL[n] and (m[1] != Cells.ID or m[2] == ALL_CALL) and all(CODE.fullmatch(q) for q in m[2].split(', ')) for m in parts) else None
    m = re.fullmatch(r'(\w+), column "(.*)"', field)
    gone = GONE.fullmatch(c)
    if c == BOTH_IN_FRONT or gone and m and (m[1], m[2]) in MEMBER_COLUMNS and Gone.parts(gone[1], GONE_PARTS):
        return 'never'
    if gone:
        other = BOXES.get(field) or (GONE_CELL.get((m[1], next((k for (n, k), h in GONE_HEADERS.items() if (n, h) == (m[1], m[2])), None)), (0, None))[1] if m else
                                     {'Channel: Radio ID': 'RadioIDList', 'Channel: Scan List': 'ScanList', 'Hot Key: Call Object': 'ContactTalkGroups',
                                      'Zone: A Channel': 'Channel', 'Zone: B Channel': 'Channel', 'Scan List: Priority Channel 1': 'Channel',
                                      'Scan List: Priority Channel 2': 'Channel', EMERGENCY_ID: 'DTMFEncode', **{f: l for f, (l, _) in NAMES.items()}}.get(field))
        if field == 'Hot Key: Content' and gone[2] in CONTENT.values():
            other = gone[2]
        if gone[2] == other and Gone.parts(gone[1], GONE_PARTS):
            return 'evidence'
    known = {NONE % 'Zone'} if field == 'GPS Roaming: Zone' else {DIGITAL_NONE} if field.startswith('APRS: Report Channel ') else set()
    known |= {ALWAYS} if field in ('Other: Language', 'Channel, column "AES Digital Encryption"', 'ScanList, column "Scan Mode"', 'APRS, column ""') else set()
    if m:
        known |= {q for (n, k), q in CELL_REFERENCE.items() if (n, HEADERS.get((n, k))) == (m[1], m[2])}
        known |= {NO_MEMBER} if (m[1], m[2]) in {(n, GONE_HEADERS[n, k]) for n, k in NO_MEMBER_CELLS} else set()
        known |= {HOTKEY} if m[1] == 'HotKey_HotKey' and m[2] == 'Call Object TG/DMR ID' else {FIFTH} if m[1] == 'AMAir' else set()
    else:
        known |= {VFO} if field.startswith('Channel: ') else set()
        m = VFO_TWO.fullmatch(c) if field.startswith('Channel: ') else None
        if m:
            if field in ONLY_WINDOW['Channel']:                # no export has them, whatever the words say about that
                return 'file' if m['is'] and HAS.fullmatch(m['is']) else None
            return 'evidence' if VfoLine.known(field, m) and m['where'].startswith('The cells') else None
        m = VFO_UNLESS.fullmatch(c) if field.startswith('Channel: ') else None
        if m and (m[2] or field in VfoLine.CELLS and set(m[3].split(' or ')) <= set(NAMED.values())):
            # fields that no export has: nothing outside the file shows which value this line has
            return 'file' if field in ONLY_WINDOW['Channel'] else 'evidence'
        known |= {q for (f, _), q in STATES.items() if f.split(', ')[0] == field}
        known |= {REFERENCE[field][1]} if field in REFERENCE else set()
        known |= {OTHERS % NAMES[field][0]} if field in NAMES else set()
        known |= {AM_FIRST[field]} if field in AM_FIRST else {GAP[field]} if field in GAP else {R5TONE} if field in R5 else set()
        known |= {'Hot Key: Content': {LINE % l for l in CONTENT.values()} | {CONTENT_ALL_CALL}, 'Channel: 2TONE Decode': {DECODE},
                  'Zone: B Channel': {NO_MEMBERS, B_CHANNEL, B_NO_MEMBER_THERE, B_NO_MEMBER, B_NO_MEMBER_TOO},
                  'Scan List: Priority Channel 1': {PRIORITY_1}, 'Friend List: TG/DMR ID': {LINE % 'DigitalContactList', FRIEND_TYPE},
                  'Channel: AES Digital Encryption': {NO_NUMBER % 'AES Encryption Code'}, 'Channel: ARC4 Encryption Code': {NO_NUMBER % 'ARC4 Encryption Code'},
                  'Power-on: Startup Channel A': {NO_ZONE}, 'Power-on: Startup Channel B': {NO_ZONE}, 'GPS Roaming: Radius': {TWO_FEET, METRES_OR_FEET},
                  FUNCTION_NAME: {SQUELCH}, 'AES Encryption Code: Encryption Key': {NO_KEY}}.get(field, set())
    return 'evidence' if c in known else None


def wordings(layout):
    """{what read_condition() says: [(field, condition)]} for every condition of "unknown" in the layout"""
    out = collections.defaultdict(list)
    for field, condition in layout.get('unknown_when', []):
        out[read_condition(field, condition)].append((field, condition))
    return out


def told_wordings(layout):
    """The part of the report about them: a new layout can have words that this script has never seen"""
    W = wordings(layout)
    out = ['', '== Conditions for "unknown" that the layout names: %d ==' % sum(map(len, W.values())),
           '%d that an export, the record or a picture can show; accepted only in a sample where it does' % len(W['evidence']),
           '%d that only the file could show, and so never accepted' % len(W['file']),
           '%d that this script knows and has no way to prove, and so never accepts' % len(W['never'])] + ['    %s: %s' % q for q in W['never']]
    return out + ['%d IN WORDS THAT THIS SCRIPT DOES NOT KNOW, and so never accepted' % len(W[None])] + ['    %s: %s' % q for q in W[None]]


# the headers of the columns in CELL_REFERENCE, by which the layout names them
HEADERS = {('Channel', 12): 'Radio ID', ('Channel', 22): 'Scan List', ('Channel', 23): 'Receive Group List', ('RoamingZone', 2): 'Roaming Channel Member',
           ('Zone', 5): 'A Channel', ('Zone', 6): 'A Channel RX Frequency', ('Zone', 7): 'A Channel TX Frequency',
           ('ScanList', 10): 'Priority Channel 2', ('ScanList', 11): 'Priority Channel 2 RX Frequency', ('ScanList', 12): 'Priority Channel 2 TX Frequency',
           ('HotKey_HotKey', 4): 'Call Object', ('HotKey_HotKey', 5): 'Call Object Call Type', ('HotKey_HotKey', 7): 'Digi Call Type'}
GONE_HEADERS = {**HEADERS, ('Channel', 9): 'Contact', ('Channel', 10): 'Contact Call Type', ('Channel', 11): 'Contact TG/DMR ID',
                ('Zone', 8): '', ('Zone', 9): 'B Channel RX Frequency', ('Zone', 10): 'B Channel TX Frequency',
                ('ScanList', 7): 'Priority Channel 1', ('ScanList', 8): 'Priority Channel 1 RX Frequency', ('ScanList', 9): 'Priority Channel 1 TX Frequency'}
# cells that name a channel, which can be there without being a member: the column with the name
NO_MEMBER_CELLS = {**{('Zone', c): 5 for c in (5, 6, 7)}, **{('ScanList', c): 7 for c in (7, 8, 9)}, **{('ScanList', c): 10 for c in (10, 11, 12)}}
# cells with many names, of which one can be gone: what this script compares there has no place for which of them it was
MEMBER_COLUMNS = {*(('Zone', 'Zone Channel Member' + w) for w in ('', ' RX Frequency', ' TX Frequency')), *(('ScanList', 'Scan Channel Member' + w) for w in ('', ' RX Frequency', ' TX Frequency')),
                  ('ReceiveGroupCallList', 'Contact'), ('ReceiveGroupCallList', 'Contact TG/DMR ID')}


def sha(path):
    with open(path, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


# ---------------------------------------------------------------- the decoder

class Broken(Exception):
    pass


def decode(decoder, layout, rdt, folder):
    """Runs the decoder on one file by itself. It sees the file under a name that says nothing, and no older output."""
    work = tempfile.mkdtemp(dir=folder)
    src, out = os.path.join(work, 'file.rdt'), os.path.join(work, 'out.json')
    try:
        shutil.copyfile(rdt, src)
        try:
            p = subprocess.run([sys.executable, '-I', decoder, layout, src, out], cwd=work, stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=SECONDS + os.path.getsize(src) // 10_000)
        except subprocess.TimeoutExpired:
            raise Broken('the decoder did not end')
        if p.returncode == 1 and p.stderr.startswith(b'refused: '):
            raise Broken('refused by the decoder')
        if p.returncode != 0:
            raise Broken('the decoder ended with code %d' % p.returncode)
        if not os.path.exists(out):
            raise Broken('the decoder wrote nothing')
        os.remove(src)
        return read_output(out, folder)
    finally:
        for f in (src, out):
            if os.path.exists(f):
                os.remove(f)
        try:
            os.rmdir(work)
        except OSError:
            pass


def read_output(path, folder):
    try:
        with open(path, encoding='utf-8', errors='surrogatepass', newline='') as f:
            d = Text(f, folder).output()
    except (ValueError, RecursionError):
        raise Broken('the output of the decoder is no JSON object')
    if not all(isinstance(d.get(k), dict) for k in ('file', 'fields', 'lists', 'tables')):
        raise Broken('the output of the decoder has another form')
    return d


def no_twins(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise ValueError('a key twice')
    return d


class Lines:
    """The lines of a list, one after the other. A long list lies in a file, so that it isn't in the memory as a whole."""
    PART = 1000

    def __init__(self, folder):
        self.folder, self.part, self.file, self.n = folder, [], None, 0

    def add(self, line):
        self.part.append(line)
        self.n += 1
        if len(self.part) == self.PART:
            if self.file is None:
                self.file = tempfile.TemporaryFile(dir=self.folder)
            marshal.dump(self.part, self.file)
            self.part = []

    def __len__(self):
        return self.n

    def __iter__(self):
        if self.file is not None:
            self.file.seek(0)
            for _ in range(self.n // self.PART):
                yield from marshal.load(self.file)
        yield from self.part


class Text:
    """Reads a JSON text piece by piece. Only the lines of the lists are taken apart here, all else by the json module."""
    PIECE = 1 << 20

    def __init__(self, f, folder):
        self.f, self.folder, self.buffer, self.at, self.over = f, folder, '', 0, False
        self.read = json.JSONDecoder(object_pairs_hook=no_twins).raw_decode

    def more(self, n=PIECE):
        if self.at > self.PIECE:
            self.buffer, self.at = self.buffer[self.at:], 0
        t = self.f.read(n)
        self.over = not t
        self.buffer += t

    def next(self):
        """The next sign that isn't a space, or '' at the end."""
        while True:
            while self.at < len(self.buffer) and self.buffer[self.at] in ' \t\r\n':
                self.at += 1
            if self.at < len(self.buffer):
                return self.buffer[self.at]
            if self.over:
                return ''
            self.more()

    def take(self, signs):
        c = self.next()
        if not c or c not in signs:
            raise ValueError('not %s' % signs)
        self.at += 1
        return c

    def value(self):
        self.next()
        n = self.PIECE
        while True:
            try:
                v, end = self.read(self.buffer, self.at)
                if end < len(self.buffer) or self.over:
                    self.at = end
                    return v
            except json.JSONDecodeError:
                if self.over:
                    raise
            self.more(n)
            n *= 2

    def members(self, form):
        """An object whose values form(key) reads."""
        self.take('{')
        d = {}
        if self.next() == '}':
            self.at += 1
            return d
        while True:
            k = self.value()
            if not isinstance(k, str) or k in d:
                raise ValueError('a key twice, or none')
            self.take(':')
            d[k] = form(k)
            if self.take(',}') == '}':
                return d

    def lines(self):
        out = Lines(self.folder)
        self.take('[')
        if self.next() == ']':
            self.at += 1
            return out
        while True:
            out.add(self.value())
            if self.take(',]') == ']':
                return out

    def output(self):
        one = lambda k: self.lines() if k == 'lines' and self.next() == '[' else self.value()
        many = lambda k: self.members(one) if self.next() == '{' else self.value()
        d = self.members(lambda k: self.members(many) if k in ('lists', 'tables') and self.next() == '{' else self.value())
        if self.next():
            raise ValueError('more behind the end')
        return d


# ---------------------------------------------------------------- comparing

class Result:
    """What the check says about one sample. Everything is counted; the places are kept for the report up to a number.
    file: gets every value that differs."""

    def __init__(self, name, file=None):
        self.name, self.file = name, file
        self.compared = collections.Counter()           # field -> values
        self.values = collections.defaultdict(set)      # field -> hashes of the different values, not more than VALUES
        self.told = collections.Counter()               # (field, case) -> compared values that a rule tells
        self.wrong, self.unknown, self.skipped, self.open, self.lost = {}, {}, {}, {}, {}     # what -> [number, places]
        self.errors, self.unread, self.notes = [], 0, 0

    def good(self, field, value, case=None, counts=True):
        """counts: whether the value helps its field to two different ones; those of the windows of Channel VFO A and B don't"""
        self.compared[field] += 1
        v = self.values[field]
        if len(v) < VALUES and counts:
            v.add(hashlib.sha256(json.dumps(value, ensure_ascii=True).encode()).digest()[:12])
        if case is not None:
            self.told[field, case] += 1

    @staticmethod
    def count(where, key, place, n=1):
        x = where.setdefault(key, [0, []])
        x[0] += n
        if len(x[1]) < PLACES:
            x[1].append(place)

    def bad(self, field, place, what, want=None, have=None):
        self.count(self.wrong, (field, what), place)
        if self.file is not None:
            self.file.write('\t'.join([self.name, field, place, what, json.dumps(want, ensure_ascii=False), json.dumps(have, ensure_ascii=False)]) + '\n')

    def lose(self, field, place, want, have):
        """An "unknown" that only --boxes refuses"""
        self.count(self.lost, field, place)
        if self.file is not None:
            self.file.write('\t'.join([self.name, field, place, LOST, json.dumps(want, ensure_ascii=False), json.dumps(have, ensure_ascii=False)]) + '\n')

    def take(self, r):
        """Adds what was compared in the sample r, which doesn't keep it: thousands of samples would need gigabytes for it."""
        self.compared.update(r.compared)
        self.told.update(r.told)
        for f, v in r.values.items():
            if len(self.values[f]) < VALUES:
                self.values[f] |= v
        r.compared = r.told = r.values = None

    def skip(self, field, place, reason, n=1):
        self.count(self.skipped, (reason, field), place, n)

    def error(self, where, what):
        self.errors.append((where, what))

    def right(self, older=False):
        """older: open samples from before the third plan, see the rules, "Values with nothing to compare them with"."""
        return not self.wrong and not self.lost and not self.errors and (older or not self.open) and not self.unread


def plain(v):
    """Text of a value of the decoder, or True/False, or None if it has another form."""
    if isinstance(v, (str, bool)):
        return v
    if isinstance(v, dict) and isinstance(v.get('text'), str) and 'unknown' not in v:
        return v['text']
    return None


def names_nothing(field, want, shown, case):
    """Whether a picture of the box or its cell shows that it names no line that is there. case: of the rule that told the value; None if a picture did.
    A box that shows a line that is there doesn't tell whether it names this one or one that is gone."""
    if case is None and not isinstance(want, list) and text_of(want) == '':
        return True
    row = next((s.row for s in shown if isinstance(s, Cells)), None)
    if any(isinstance(s, Gone) and s.states and all(q.startswith('no member') for q in s.states) for s in shown):
        return True
    return CHOSEN[field] is not None and row is not None and row[CHOSEN[field]] == ''


class Check:
    def __init__(self, unknown_when, choices, rows, result, boxes=False):
        self.when, self.choices, self.rows, self.r, self.boxes = unknown_when, choices, rows, result, boxes

    def value(self, field, place, want, have, shown=(), case=None, counts=True):
        try:
            self.one_value(field, place, want, have, shown, case, counts)
        except Exception as e:
            self.r.bad(field, place, 'cannot be compared (%s)' % type(e).__name__, want, None)

    def one_value(self, field, place, want, have, shown, case, counts):
        """One value. want: text, True/False, {"text", "lines"}, ["-", reason], ["!", case] where no picture and no rule that a picture
        shows tells it, or ["?", picture] that nobody has read. shown: tells whether a condition of the layout is met; a list, or
        a function that makes it. case: of the rule that tells the value, if it isn't seen."""
        r = self.r
        if isinstance(want, list) and want[0] == '?':
            r.unread += 1
            return
        if isinstance(have, dict) and 'unknown' in have:
            shown = list(shown() if callable(shown) else shown)
            if isinstance(want, dict) and want.get('gone') and field in NUMBERED:
                shown.append(NO_NUMBER % NUMBERED[field])
            if isinstance(want, list) and want[2:] == ['key']:
                shown.append(NO_KEY)
            met = [c for c in self.when.get(field, ()) if self.met(c, shown) or any(hasattr(s, 'meets') and s.meets(field, c) for s in shown)]
            if met:
                # the conditions of lines 4001 and 4002 aren't about a line that is gone, and their cell shows what is named
                if self.boxes and field in CHOSEN and not any(normal(c).startswith('in line 400') for c in met) and not names_nothing(field, want, shown, case):
                    r.lose(field, place, want, have)
                else:
                    r.count(r.unknown, field, place)
            else:
                r.bad(field, place, 'unknown, but the layout does not name it, or nothing shows that its condition is met', want, have)
            return
        if isinstance(want, list):
            if want[0] == '-':
                r.skip(field, place, want[1])
            elif want[0] == '!':
                r.count(r.open, (field, want[1]), place)
            else:
                raise ValueError('a value of another form in the table')
            return
        lines = named = None
        if isinstance(want, dict):
            want, lines, named = want['text'], want['lines'], want
        v = plain(have)
        if v is None or type(v) is not type(want) or v != want:
            r.bad(field, place, 'another value', want, have)
            return
        if named and lines is None:
            r.skip(field + NUMBER, place, '4')
        elif lines is not None:
            k = have.get('line') if isinstance(have, dict) else None
            if lines and k not in lines or not lines and k is not None:
                r.bad(field, place, 'another line', lines, have)
                return
            if len(lines) > 1:
                r.skip(field + NUMBER, place, '4')
        elif isinstance(have, dict):
            c = self.choices.get(field)
            if c and want in c and have.get('choice') is not None and (
                    not isinstance(have['choice'], int) or not 0 <= have['choice'] < len(c) or c[have['choice']] != want):
                r.bad(field, place, 'another place in the drop-down', c.index(want), have)
                return
            if 'line' in have:
                r.bad(field, place, 'a line where there is none', want, have)
                return
        r.good(field, want, case, counts)

    @staticmethod
    def met(condition, shown):
        """shown: the conditions that the exports, the record or a picture show to be met, in the words of the layout"""
        c = normal(condition)
        return c == ALWAYS or c in (shown or ())

    # ---- one sample

    def sample(self, x, d):
        """Every part by itself: an error in one doesn't stop the others."""
        r = self.r
        for where, what in x['errors']:
            r.error(where, what)
        n = d.get('notes')
        r.notes = len(n) if isinstance(n, list) else 1
        self.numbers = {}
        self.part('file', self.header, x, d['file'])
        self.part('fields', self.single, x, d['fields'])
        gone = set(x.get('no_export', ()))                  # the CPS gave nothing to compare these lists with; an error of the sample
        expected = set(x['exports']) | set(WITHOUT_EXPORT) | set(NO_TEXT) | gone - set(EMPTY)
        self.names('lists', '', expected - set(TABLES), d['lists'])
        self.names('tables', '', expected & set(TABLES), d['tables'])
        for n in sorted(expected - gone):
            t = (d['tables'] if n in TABLES else d['lists']).get(n)
            if t is not None:
                self.part('list ' + n, self.whole_list, x, n, t)

    def part(self, what, how, *more):
        try:
            how(*more)
        except Exception as e:                      # with the answer that perfect() makes from the same table there is none
            self.r.bad(what, '', 'the output of the decoder has another form (%s)' % type(e).__name__)

    def header(self, x, f):
        r = self.r
        if 'bytes' in x:
            self.number('file: size', '', x['bytes'], f.get('bytes'))
        mode = f.get('frequency_mode') if isinstance(f.get('frequency_mode'), dict) else {}
        self.number('Frequency Mode: number', '', x['code'], mode.get('code'))
        self.value('Frequency Mode', '', ['!', 'how the CPS writes this name is not known'] if x['mode'] == NOT_SPELLED else x['mode'], mode.get('name'))
        if x.get('range') is not None:
            if mode.get('range') is None and 'range' in mode:
                r.bad('Frequency Mode: range', '', 'not given', x['range'], None)
            else:
                self.value('Frequency Mode: range', '', x['range'], mode.get('range'))

    def single(self, x, have):
        """Fields that are there once."""
        self.names('fields', '', x['fields'], have)
        no_zone = not self.exported_rows(x, 'Zone') and 'Zone' not in x.get('no_export', ())
        for k in sorted(x['fields']):
            if k in have:
                shown = self.states(x, k) + self.box_places(x, k) + ([NO_ZONE] if no_zone and k.startswith('Power-on: Startup Channel') else [])
                self.value(k, '', x['fields'][k], have[k], shown, x['told'].get(k))

    @staticmethod
    def states(x, k):
        """What became of the line that this box names, by the record and the exports"""
        if k == 'Alarm Setting: Analog Emergency ID':          # a line of one list or of the other, as the type says
            kind = text_of(x['fields'].get('Alarm Setting: Analog ENI Type Select'))
            k += ', ' + {'DTMF': 'DTMFEncode', '5Tone': '5ToneEncode'}.get(kind if isinstance(kind, str) else None, '')
        c = STATES.get((k, x['states'].get(k)))
        return [c] if c else []

    def whole_list(self, x, n, t):
        if not isinstance(t, dict) or not isinstance(t.get('lines'), Lines):
            self.r.bad('list ' + n, '', 'another form')
        elif n == 'Friend List':
            self.friends(x, list(t['lines']))
        elif n in x['exports']:
            self.exported(x, n, t)
        else:
            self.unexported(x, n, t['lines'])

    def exported_rows(self, x, n):
        return self.rows[x['exports'][n]] if n in x['exports'] else []

    def lines_of(self, x, n):
        """The numbers of the lines of an exported list, going up."""
        if n not in self.numbers:
            self.numbers[n] = sorted(int(r[0]) for r in self.exported_rows(x, n))
        return self.numbers[n]

    def is_there(self, x, n, k):
        L = self.lines_of(x, n)
        i = bisect.bisect_left(L, k)
        return i < len(L) and L[i] == k

    def number(self, field, place, want, have):
        if type(have) is not int or have != want:
            self.r.bad(field, place, 'another number', want, have)
        else:
            self.r.good(field, want)

    def names(self, what, place, want, have):
        """No name may be missing, and none may be too many."""
        for k in sorted(set(want) - set(have)):
            self.r.bad(k if what in ('fields', 'fields of the line') else 'list ' + k, place, 'missing in the output')
        for k in sorted(set(have) - set(want)):
            self.r.bad(k if what in ('fields', 'fields of the line') else 'list ' + k, place, 'not expected')

    def walk(self, n, want, lines, each, whole=True):
        """Number of records and their places; each(number, line) for every line that both have. want: numbers -> anything.
        whole: whether all lines are known, so that their number can be compared."""
        r, field, before, order, left, found = self.r, n + ': place', -1, True, set(want), 0
        for l in lines:
            k = l.get('line') if isinstance(l, dict) else None
            if type(k) is not int or k <= before:
                order = False
                if type(k) is not int:
                    r.bad(n, '', 'a line without a number, or of another form')
                    continue
            before = k
            if k in left:
                left.remove(k)
                r.good(field, k)
                found += 1
                try:
                    each(k, l)
                except Exception as e:
                    r.bad(n, 'line %d' % k, 'the line has another form (%s)' % type(e).__name__)
            else:
                r.bad(field, 'line %d' % k, 'a line twice' if k in want else 'a record too many')
        if whole:
            self.number(n + ': number of records', '', len(want), len(lines))
        if not order:
            r.bad(field, '', 'lines twice, not in order or without a number')
        for k in sorted(left):
            r.bad(field, 'line %d' % k, 'record missing')

    def exported(self, x, n, t):
        rows = self.exported_rows(x, n)
        whole = n in ('APRS', 'GPSRoaming')
        want = {(i + 1 if whole else int(row[0])): i for i, row in enumerate(rows)}
        header = t.get('header')
        window = Window(x, n, self.rows)
        members = self.rows[x['members'][n]] if n in MEMBERS else None
        whens = [self.when.get('%s, column "%s"' % (n, header[c] if isinstance(header, list) and c < len(header) else ''), ()) for c in range(len(rows[0]) if rows else 0)]
        names = ['%s, column %d' % (n, c) for c in range(len(whens))]

        def each(k, l):
            r, row, i = self.r, rows[want[k]], want[k]
            place, cells = 'line %d' % k, l.get('export')
            if not isinstance(cells, list) or len(cells) != len(row):
                r.bad(n + ': columns', place, 'another number of columns', len(row), len(cells) if isinstance(cells, list) else None)
            else:
                for c, (a, b) in enumerate(zip(row, cells)):
                    if n == 'AMAir' and c == 3:
                        r.skip(names[c], place, PLAN_NAME)
                    elif type(b) is str and a == b:
                        r.good(names[c], a)
                    elif isinstance(b, dict) and 'unknown' in b:
                        # the layout names a column by its header
                        shown = [HOTKEY] if n == 'HotKey_HotKey' and not self.is_there(x, 'Channel', k) else []
                        if n == 'AMAir' and re.fullmatch(r'\d+\.\d{4}[1-9]', str(window.line(k, i, row)[0].get('AM Air: Frequency[MHz]'))):
                            shown.append(FIFTH)
                        if [n, k, c] in x['gone_cells'] and (n, c) in CELL_REFERENCE and self.others(x, CELL_REFERENCE[n, c]):
                            shown.append(CELL_REFERENCE[n, c])
                        if (n, c) in GONE_CELL:
                            shown.append(Gone(GONE_CELL[n, c][1], self.places(x, n, k, c, row), row))
                        if any(self.met(q, shown) or any(hasattr(s, 'meets') and s.meets(names[c], q) for s in shown) for q in whens[c]):
                            if self.boxes and (n, c) in CHOSEN_CELLS and '' not in (a.split('|') if n == 'RoamingZone' else [row[CHOSEN_CELLS[n, c]]]) \
                                    and not ((n, c) in NO_MEMBER_CELLS and self.no_member(x, row, CHOSEN_CELLS[n, c])):
                                r.lose(names[c], place, a, b)
                            else:
                                r.count(r.unknown, names[c], place)
                        else:
                            r.bad(names[c], place, 'unknown, but the layout does not name it, or nothing shows that its condition is met', a, b)
                    else:
                        r.bad(names[c], place, 'another value', a, b)
            w, cases = window.line(k, i, row)
            have = l.get('fields') if isinstance(l.get('fields'), dict) else {}
            if w.keys() != have.keys():
                self.names('fields of the line', place, w, have)
            for f, v in w.items():
                if f in have:
                    self.value(f, place, v, have[f], lambda: self.shown(x, n, k, row, f) + ([VfoLine(row, window.exported(f, i, row), lambda q: self.vfo_lists(x, q))] if n == 'Channel' and k in VFO_LINES else []), cases.get(f), not (n == 'Channel' and k in VFO_LINES))
            if members is not None:
                self.members(n, place, members[str(k)], l.get('members'))

        self.walk(n, want, t['lines'], each)

    def shown(self, x, n, k, row, f):
        """What the exports and the record show about the conditions of a field of this line."""
        out = [Cells(n, row)] + [VFO] * (n == 'Channel' and k in VFO_LINES)
        if n in CONTACT_LISTS:
            out.append(Contacts(n, row, *self.all_call_lines(x)))
        if f in GONE_FIELD:
            out.append(Gone(GONE_CELL[n, GONE_FIELD[f]][1], self.places(x, n, k, GONE_FIELD[f], row), row))
        if f == 'GPS Roaming: Zone' and row[1].isdigit() and 'Zone' in x['exports']:      # the cell has one less than the number of the line
            out.append(Gone('Zone', {place_of(int(row[1]) + 1, self.lines_of(x, 'Zone'))} - {None}))
        if f in REFERENCE:
            c, words = REFERENCE[f]
            if [n, k, c] in x['gone_cells'] and self.others(x, words):
                out.append(words)
        if f in NAMES:                                     # the cell has a number, and the list has others but not this one
            other, c = NAMES[f]
            if other in x['exports']:
                out.append(Gone(other, {place_of(int(row[c]), self.lines_of(x, other))} - {None}))
            if self.lines_of(x, other) and not self.is_there(x, other, int(row[c])):
                out.append(OTHERS % other)
        if f in R5 and row[R5[f]] not in ('0', '100') and '5ToneEncode' in x['exports'] and not self.lines_of(x, '5ToneEncode'):
            out.append(R5TONE)
        if f == 'Channel: 2TONE Decode' and row[34] != '0':          # the table has no export: pictures, the record and the baseline tell its lines
            there = x['lines'].get('2Tone decode')
            if isinstance(there, dict) and there and not x['hidden'].get('2Tone decode') and row[34] not in there:
                out.append(DECODE)
        if f == 'Hot Key: Content' and row[9] != '0' and row[8] in CONTENT and not self.is_there(x, CONTENT[row[8]], int(row[9])):
            out += [LINE % CONTENT[row[8]]] + [Gone(CONTENT[row[8]], {place_of(int(row[9]), self.lines_of(x, CONTENT[row[8]]))})] * (CONTENT[row[8]] in x['exports'])
        if f == 'Hot Key: Content' and row[8] == 'All Call' and row[9].isdigit() and row[9] != '0':
            out.append(CONTENT_ALL_CALL)
        if f == 'Scan List: Priority Channel 1' and row[7] == '' and self.all_named(x):
            out.append(PRIORITY_1)
        if f == 'Zone: B Channel' and row[8] == '' and self.all_named(x):
            if row[2] == '':
                out.append(NO_MEMBERS)
            if self.not_in_front(x, k):
                out.append(B_CHANNEL)
        if n == 'AMAir' and k == 1 and x['am_first'] and f in AM_FIRST and row[1:3] == ['108.0000', '1']:
            out.append(AM_FIRST[f])
        if f in GAP and row[8] == 'All Call' and bisect.bisect_left(self.lines_of(x, n), k) < k - 1:
            out.append(GAP[f])
        if n == 'GPSRoaming' and f == 'GPS Roaming: Radius' and row[10].isdigit():
            # Distance Unit by its picture, or, if there is none, by the last step of the record that confirmed it
            inch = text_of(x['fields'].get('GPS/Ranging: Distance Unit')) == 'Inch System'
            out += [TWO_FEET] * (inch and two_feet(row[10])) + [METRES_OR_FEET] * ((inch or x.get('inch_by_record') is True) and int(row[10]) != 0)
        return out

    def places(self, x, n, k, c, row):
        """Where the line can have been that this cell named, as a set for Gone; empty if that isn't shown. The record and the exports before
        have the number of the line. Without it an empty cell shows something only if the list is empty: otherwise the record that was named can
        still be there on another line, and then the condition isn't shown."""
        c, other = GONE_CELL[n, c]
        if other not in x['exports']:
            return set()
        if n in ('Zone', 'ScanList') and row[c] != '':
            return self.no_member(x, row, c)
        if n == 'HotKey_HotKey' and row[c] not in ('', 'Off'):                  # the contact is there: what it is, if all of this name are the same
            big = self.all_call_lines(x)[0]
            return {'there, ' + r[3] + ', beside another one' * (r[3] == 'All Call' and any(q != r[0] for q in big)) for r in self.exported_rows(x, other) if r[2] == row[c]}
        there, before = self.lines_of(x, other), x.get('gone_lines', {}).get(n, {}).get(str(k), {}).get(str(c))
        if before:
            got = {place_of(q, there) for q in before}
            return set() if None in got else got
        return {'zero', 'empty'} if row[c] == '' and not there else set()

    def all_call_lines(self, x):
        """The lines of the two lists of contacts that have the number 16777215, with their types; None for Contact/Talk Groups without an export"""
        if 'all calls' not in self.numbers:
            self.numbers['all calls'] = [{r[0]: r[kind] for r in self.exported_rows(x, n) if r[1] == ALL_CALL} if n in x['exports'] else None if n == 'ContactTalkGroups' else {}
                                         for n, (_, kind, _) in CONTACT_LISTS.items()]
        return self.numbers['all calls']

    def no_member(self, x, row, c):
        """Whether the channel in this cell and the two behind it is there, and is none of the members of the same line"""
        named, members = tuple(row[c:c + 3]), set(zip(*(row[k].split('|') for k in (2, 3, 4))))
        at = {int(r[0]) for r in self.exported_rows(x, 'Channel') if (r[1], r[2], r[3]) == named}
        return set() if not at or named in members else {'no member'} if 1 in at else {'no member, not line 1'}

    def box_places(self, x, f):
        """The same for a box that is there once. For Report Channel a line can be there and not be offered, and "the first one" can be the first of
        the list or the first that is offered: both have to say the same."""
        if f == EMERGENCY_ID:                          # the number of a line of one list or of the other, as the type says
            other = 'DTMFEncode' if text_of(x['fields'].get('Alarm Setting: Analog ENI Type Select')) == 'DTMF' else None
            before = x.get('gone_boxes', {}).get('%s, %s' % (f, other))
        else:
            before, other = x.get('gone_boxes', {}).get(f), BOXES.get(f)
        if not before or other not in x['exports']:
            return []
        rows = {int(r[0]): r for r in self.exported_rows(x, other) if f not in EMERGENCY or r[0] not in ('4001', '4002')}
        offered = sorted(k for k, r in rows.items() if (r[4] != 'A-Analog' if f.startswith('APRS: ') else r[4][:1] == EMERGENCY[f] if f in EMERGENCY else True))
        got = set()
        if not offered and rows and f.startswith('APRS: '):
            return [DIGITAL_NONE]
        for k in before:
            a, b = place_of(k, [q for q in rows if q != k]), place_of(k, offered)
            got.add(None if a != b or k in offered else a + ', not offered' if k in rows else a)
        return [] if None in got else [Gone(other, got)]

    def vfo_lists(self, x, name):
        """The lines of a list that a cell of Channel names: their names, or their numbers. None if they aren't known."""
        if name in VfoLine.NAMES:
            return {r[VfoLine.NAMES[name]] for r in self.exported_rows(x, name)} if name in x['exports'] else None
        if name == '2Tone decode':                             # no export: pictures, the record and the baseline tell its lines
            there = x['lines'].get(name)
            return {int(q) for q in there} if isinstance(there, dict) and not x['hidden'].get(name) else None
        return set(self.lines_of(x, name)) if name in x['exports'] else None

    def others(self, x, words):
        """Whether the list that a condition names has lines, if the condition says so"""
        return 'while the list has others' not in words or bool(self.lines_of(x, words.split(' list ')[1].split(',')[0]))

    def all_named(self, x):
        """Whether every exported channel has a name: then an empty cell for a channel names none that is there."""
        if 'unnamed' not in self.numbers:
            self.numbers['unnamed'] = [r[0] for r in self.exported_rows(x, 'Channel') if r[1] == '']
        return 'Channel' in x['exports'] and not self.numbers['unnamed']

    def not_in_front(self, x, k):
        """B Channel of zone k names a channel that isn't there. Whether it is shown that this isn't the one case that pictures have: the
        missing line in front of all members, and the first member with the lowest number."""
        L = [q for q in self.rows[x['members']['Zone']][str(k)].get('lines', ()) if q]
        if not L:
            return False
        if any(max(q) < min(L[0]) for q in L[1:]):             # the first member hasn't the lowest number
            return True
        lowest = max(min(q) for q in L) if any(len(q) > 1 for q in L) else min(q[0] for q in L)
        named = [q for q in x['zone_b'].get(str(k), ()) if not self.is_there(x, 'Channel', q)]
        if named:                                              # the record says which channel was chosen
            return all(q > lowest for q in named)
        return all(self.is_there(x, 'Channel', q) for q in range(1, lowest))      # no line is missing in front of them

    def members(self, n, place, want, have):
        """Members: their number, and each at its place in the order."""
        r, f = self.r, n + ': members'
        if not isinstance(have, list) or not all(type(k) is int for k in have):
            r.bad(f, place, 'no members given')
            return
        if want['number'] is None:
            r.count(r.open, (f, 'the cell can be cut into names in more than one way, or not at all'), place)
            return
        self.number(n + ': number of members', place, want['number'], len(have))
        if 'lines' not in want:
            r.count(r.open, (f, 'the cell can be cut into names in more than one way, or not at all'), place)
            return
        for i, (a, b) in enumerate(zip(want['lines'], have)):
            at = '%s, member %d' % (place, i + 1)
            if a is None:                       # exported as an empty name: the member names a record that isn't there
                if b in want['there']:
                    r.bad(f, at, 'a record that is there for one that is missing', None, b)
                else:
                    r.skip(f + NUMBER, at, '4')
            elif b not in a:
                r.bad(f, at, 'another member', a, b)
            elif len(a) > 1:
                r.skip(f + NUMBER, at, '4')
            else:
                r.good(f, b)

    def unexported(self, x, n, lines):
        want, told = x['lines'][n], x['told_lines'].get(n, {})
        if isinstance(want, list):
            self.r.skip(n + ': place', '', want[1])
            return
        hidden, r = {int(k): case for k, case in x['hidden'].get(n, {}).items()}, self.r
        if hidden:                                        # lines that were set and that no picture that counts shows
            for k, case in sorted(hidden.items()):
                for f in [n + ': place'] + [g for g in CELLS[n]]:
                    r.count(r.open, (f, case), 'line %d' % k)
            r.count(r.open, (n + ': number of records', next(iter(hidden.values()))), '')
            lines = [l for l in lines if not (isinstance(l, dict) and type(l.get('line')) is int and l['line'] in hidden)]

        def each(k, l):
            place, have, row = 'line %d' % k, l.get('fields') if isinstance(l.get('fields'), dict) else {}, want[str(k)]
            self.names('fields of the line', place, row, have)
            for f, v in row.items():
                if f in have:
                    # a name was typed into this record, and it is still there with this option: the picture has to show it. "asked4-a13-*" show
                    # that the CPS can empty the box, so that it was typed once isn't enough
                    off = f == FUNCTION_NAME and k in x['named'] and row.get(FUNCTION) == 'Squelch Off' and isinstance(v, str) and v.strip(' ') != ''
                    self.value(f, place, v, have[f], [SQUELCH] if off else [], told.get(str(k), {}).get(f))

        self.walk(n, {int(k): None for k in sorted(want, key=int)}, lines, each, not hidden)

    def friends(self, x, lines):
        """The window sorts the friends by name: compared are their IDs, each as often as it is there, their number, and whatever else
        the decoder gives of what the window shows: number of the line in the list of contacts, name, callsign."""
        r, f, want, gone = self.r, FRIEND[2], x['friends'], x['friends_gone']
        case = x['told'].get('Friend List')
        if want and want[0] == '-':
            r.skip(f, '', want[1])
            return
        if [l.get('line') for l in lines] != list(range(1, len(lines) + 1)):
            r.bad('Friend List: place', '', 'lines twice, not in order or left out')
        fields = [l.get('fields') if isinstance(l.get('fields'), dict) else {} for l in lines]
        types = {r[0]: r[8] for r in self.exported_rows(x, 'DigitalContactList')} if any('unknown' in h[f] for h in fields if isinstance(h.get(f), dict)) else {}
        for i, h in enumerate(fields):
            for k in sorted(set(h) - set(FRIEND)) + [f] * (f not in h):
                r.bad(k, 'line %d' % (i + 1), 'not expected' if k in h else 'missing in the output')
        for i, h in list(enumerate(fields)):
            v = h.get(f)
            if isinstance(v, dict) and 'unknown' in v and gone and any(normal(c) == LINE % 'DigitalContactList' for c in self.when.get(f, ())):
                r.count(r.unknown, f, 'line %d' % (i + 1))
                fields.remove(h)
                gone -= 1
                continue
            other = [w for w in want if not any(isinstance(q, list) for q in w) and types.get(w[0], 'Private Call') != 'Private Call'] if isinstance(v, dict) and 'unknown' in v else ()
            if other and any(normal(c) == FRIEND_TYPE for c in self.when.get(f, ())):
                r.count(r.unknown, f, 'line %d' % (i + 1))
                fields.remove(h)
                want = [w for w in want if w is not other[0]]
        self.number('Friend List: number of records', '', len(want), len(fields))
        open_ones = [w for w in want if any(isinstance(v, list) for v in w)]
        r.unread += sum(isinstance(v, list) for w in open_ones for v in w)
        left = [w for w in want if w not in open_ones]
        for h in fields:
            has = {k: plain(v) for k, v in h.items()}
            hit = [w for w in left if w[2] == has.get(f)]
            if not hit:
                if len(open_ones) == 0:
                    r.bad(f, '', 'a friend too many', None, has.get(f))
                else:
                    open_ones.pop()
                continue
            w = max(hit, key=lambda w: sum(has.get(k) == w[i] for i, k in enumerate(FRIEND)))
            left.remove(w)
            r.good(f, w[2], case)
            line = h[f].get('line') if isinstance(h[f], dict) else None
            if line is not None:
                self.number(f + NUMBER, 'the friend with line %s' % w[0], int(w[0]), line)
            for i, k in enumerate(FRIEND):
                if k in h and k != f:
                    self.value(k, 'the friend with line %s' % w[0], w[i], h[k], (), case)
        for w in left:
            r.bad(f, '', 'a friend is missing', w[2], None)
        if len(want) > 1:
            r.skip('Friend List: place', '', '4')


FRIEND = ('Friend List: No.', 'Friend List: Name', 'Friend List: TG/DMR ID', 'Friend List: Call Sign')


def text_of(v):
    return v['text'] if isinstance(v, dict) else v


class Window:
    """What the windows show for the lines of an exported list: first what a picture shows, else what a rule says."""

    def __init__(self, x, n, rows):
        d = rows[x['derived_' + n]] if 'derived_' + n in x else {'fields': {}, 'other': {}}
        self.cells = [(f, s['cell']) for f, s in d['fields'].items() if 'cell' in s]
        self.lists = [(f, s['values']) for f, s in d['fields'].items() if 'values' in s]
        self.other, self.seen, self.only = d['other'], x['pictured'].get(n, {}), x['untouched'].get(n, {})
        self.never = {f: ['-', '1'] for f in ONLY_WINDOW.get(n, ())}
        self.cases = {f: RULE for f, _ in self.cells + self.lists}
        self.radio = None
        if n == 'Channel':                                     # the box shows the name of a line of Radio ID List; all with this name are right
            self.radio = collections.defaultdict(lambda: {'lines': [] if 'RadioIDList' in x['exports'] else None})
            for r in rows[x['exports']['RadioIDList']] if 'RadioIDList' in x['exports'] else ():
                self.radio[r[2]]['lines'].append(int(r[0]))
            for name, v in self.radio.items():
                v['text'] = name

    def line(self, k, i, row):
        """{field: value}, and {field: case} of those that a rule tells"""
        w, cases = self.texts(k, i, row)
        if self.radio is not None and isinstance(w.get(RADIO_ID), str) and w[RADIO_ID]:
            w[RADIO_ID] = {**self.radio[w[RADIO_ID]], 'text': w[RADIO_ID]}
        return w, cases

    def texts(self, k, i, row):
        w, k = {f: row[c] for f, c in self.cells}, str(k)
        w.update((f, v[i]) for f, v in self.lists)
        w.update(self.never)
        seen, special, only = self.seen.get(k), self.other.get(k), self.only.get(k)
        if not (seen or special or only):
            return w, self.cases
        cases = dict(self.cases)
        for f, (v, case) in [*(special or {}).items(), *(only or {}).items()]:
            w[f], cases[f] = v, case
        for f, v in (seen or {}).items():
            w[f] = v
            cases.pop(f, None)
        return w, cases


    def exported(self, f, i, row):
        """What the cell of the export says for a field, without the cases where the window shows something else. None: no cell has it."""
        v = next((row[c] for g, c in self.cells if g == f), next((v[i] for g, v in self.lists if g == f), None))
        return None if f in self.never or isinstance(v, list) else text_of(v)


RULE, RADIO_ID = 'as the cell of the export', 'Channel: Radio ID'

ONLY_WINDOW = {
    'Channel': ['Channel: ' + f for f in (
        'AES Digital Encryption', 'ARC4 Encryption Code', 'Analog APRS Report Freq', 'BT Hands Free', 'Compander', 'Custom Scrambler',
        'Digital Encryption', 'Extend Encryption Type', 'Multiple key', 'Random key', 'SMS Forbid', 'Scrambler Set', 'TX Interrupt')],
    'ScanList': ['Scan List: Digi Group Hold Times', 'Scan List: Digi Pri Hold Times'],
    'AMAir': ['AM Air: Name']}


# ---------------------------------------------------------------- many samples

SHARED = {}


class Rows:
    """The lines of the exports in the table. They are read when they are needed, and compared with their SHA-256."""

    def __init__(self, path, where):
        self.path, self.where, self.kept = path, where, collections.OrderedDict()

    def size(self, x):
        names = list(x.get('exports', {}).values()) + [v for k, v in x.items() if k.startswith('derived_')]
        return sum(self.where[k][1] for k in names if k in self.where)

    def __getitem__(self, k):
        if k in self.kept:
            self.kept.move_to_end(k)
            return self.kept[k]
        at, n = self.where[k]
        with open(self.path, 'rb') as f:
            f.seek(at)
            b = f.read(n)
        if hashlib.sha256(b).hexdigest() != k:
            raise ValueError('lines of the table are not those that it names')
        v = json.loads(b.decode('utf-8', 'surrogatepass'))
        del b
        while len(self.kept) > 100 or n > 1 << 20 and any(self.where[q][1] > 1 << 20 and q not in self.now for q in self.kept):
            self.kept.pop(next((q for q in self.kept if self.where[q][1] > 1 << 20 and q not in self.now), next(iter(self.kept))))
        self.kept[k] = v
        return v

    now = ()

    def for_sample(self, x):
        self.now = set(x.get('exports', {}).values()) | {v for k, v in x.items() if k.startswith('derived_')}


def begin(table, where, layout, choices, boxes=False):
    """What every process needs: where the lines of the table are, and the conditions of the layout."""
    when = collections.defaultdict(list)
    for field, condition in json.load(open(layout, encoding='utf-8')).get('unknown_when', []):
        when[field].append(condition)
    SHARED.update(rows=Rows(table, where), when=dict(when), choices=choices, boxes=boxes)


def one(job):
    """One sample: first the answer that a decoder without a mistake would give, then that of the decoder."""
    line, samples, layout, decoder, folder, number, look = job
    x = json.loads(line)
    path = os.path.join(samples, x['sample'] + '.rdt')
    with open(os.path.join(folder, '%d.tsv' % number), 'w', encoding='utf-8', errors='backslashreplace') as f:
        r = Result(x['sample'], f)
        if 'failed' in x:
            r.error(x['sample'], 'the table has no values for this sample')
            for where, what in x['errors']:
                r.error(where, what)
        else:
            SHARED['rows'].for_sample(x)
            for fault in rehearse(x):
                r.error(x['sample'], 'the table cannot be used: ' + fault)
        try:
            if look:
                for where, what in x['errors'] if 'failed' not in x else ():
                    r.error(where, what)
                return r
            if not os.path.exists(path):
                raise Broken('there is no such file')
            if 'sha256' in x and sha(path) != x['sha256']:
                raise Broken('the file is not the one of the record')
            d = decode(decoder, layout, path, folder)
            if 'failed' not in x:
                compare(x, d, r)
        except Broken as e:
            r.bad('file', '', str(e))
        except Exception as e:
            r.error(x['sample'], 'the check stopped: %s' % type(e).__name__)
        finally:
            r.file = None
    return r


def compare(x, d, r):
    Check(SHARED['when'], SHARED['choices'], SHARED['rows'], r, SHARED.get('boxes', False)).sample(x, d)


class Made(Lines):
    """Lines that are made one at a time."""

    def __init__(self, n, make):
        self.n, self.make = n, make

    def __iter__(self):
        return self.make()


def perfect(x, rows, choices):
    """What a decoder without a mistake would say about this sample, made from the table alone."""
    def value(v):
        if isinstance(v, list):
            return 'not compared'
        if isinstance(v, dict):
            return {'text': v['text'], 'line': next(k for k in v['lines'] if k is not None)} if any(
                k is not None for k in v.get('lines') or ()) else v['text']
        return v
    fields = lambda d: {f: value(v) for f, v in d.items()}

    def exported(n):
        lines, window = rows[x['exports'][n]], Window(x, n, rows)
        members = rows[x['members'][n]] if n in MEMBERS else {}

        def make():
            for i, row in enumerate(lines):
                k = i + 1 if n in ('APRS', 'GPSRoaming') else int(row[0])
                l = {'line': k, 'export': list(row), 'fields': fields(window.line(k, i, row)[0])}
                if n in MEMBERS:
                    m = members[row[0]]
                    there = set(m.get('there', ()))
                    l['members'] = [q[0] if q else next(j for j in range(1, 9999) if j not in there) if q is None else 0 for q in m['lines']] if 'lines' in m \
                        else [1] * (m['number'] or 0)
                yield l
        return Made(len(lines), make)

    d = {'file': {'bytes': x.get('bytes'), 'frequency_mode': {'code': x['code'], 'name': x['mode'], 'range': value(x.get('range'))}},
         'fields': fields(x['fields']), 'lists': {}, 'tables': {}, 'notes': []}
    for n in set(x['exports']) | set(WITHOUT_EXPORT) | set(NO_TEXT) | set(x.get('no_export', ())) - set(EMPTY):
        lines = []
        if n == 'Friend List':
            f = x['friends'] if x['friends'][:1] != ['-'] else []
            lines = [{'line': i + 1, 'fields': {FRIEND[2]: value(v[2])}} for i, v in enumerate(f)]
        elif n in x['exports']:
            d['tables' if n in TABLES else 'lists'][n] = {'header': None, 'lines': exported(n)}
            continue
        elif isinstance(x['lines'].get(n), dict):
            lines = [{'line': int(k), 'fields': fields(x['lines'][n][k])} for k in sorted(x['lines'][n], key=int)]
        d['tables' if n in TABLES else 'lists'][n] = {'header': None, 'lines': Made(len(lines), lambda lines=lines: iter(lines))}
    return d


def rehearse(x):
    """The errors that the check finds in the perfect answer; they would be errors of the table or of this script."""
    r = Result(x['sample'])
    try:
        compare(x, perfect(x, SHARED['rows'], SHARED['choices']), r)
        # a member with a name that no line has can't be right, whatever the decoder says; that is known and no error here
        return ['%s, %s: %s' % (f, L[0], what) for (f, what), (_, L) in r.wrong.items() if not f.endswith(': members')][:3]
    except Exception as e:
        return ['%s: %s' % (type(e).__name__, e)]


def choices_file():
    return os.path.join(HERE, 'anytone-rdt-d578uv-expect-letters.json')


def table_lines(path):
    """The first line, the samples, the last line, and where the lines of the exports are."""
    head, end, samples, where, at = None, None, [], {}, 0
    with open(path, 'rb') as f:
        for i, l in enumerate(f):
            if l.startswith(ROWS):
                k = l[len(ROWS):len(ROWS) + 64].decode('ascii')
                if l[len(ROWS) + 64:].startswith(b'","rows":') and l.endswith(b'}\n') and k not in where \
                        and hashlib.sha256(memoryview(l)[len(ROWS) + 73:-2]).hexdigest() == k:
                    where[k] = at + len(ROWS) + 73, len(l) - len(ROWS) - 73 - 2
                else:
                    raise ValueError('line %d of the table' % (i + 1))
            else:
                x = json.loads(l.decode('utf-8', 'surrogatepass'))
                if i == 0:
                    head = x
                elif x.get('kind') == 'sample' and end is None:
                    samples.append(l.decode('utf-8', 'surrogatepass'))
                elif x.get('kind') == 'end' and end is None:
                    end = x
                else:
                    raise ValueError('line %d of the table' % (i + 1))
            at += len(l)
    if not head or head.get('kind') != 'expected values':
        raise ValueError('no table of expected values')
    if head.get('version') != 6:
        raise ValueError('a table of another version')
    if not end or end.get('samples') != len(samples):
        raise ValueError('the table is not whole')
    for l in samples:
        x = json.loads(l)
        if any(k not in where for k in list(x.get('exports', {}).values()) + list(x.get('members', {}).values()) + [v for q, v in x.items() if q.startswith('derived_')]):
            raise ValueError('the table does not have all lines of %s' % x['sample'])
    return head, samples, end, where


ROWS = b'{"kind":"rows","sha256":"'


# ---- processes

def worker(job, work, chunk, folder):
    for i in chunk:
        p = os.path.join(folder, str(i))
        with open(p + '.part', 'wb') as f:
            pickle.dump(job(work[i]), f, protocol=5)
        os.replace(p + '.part', p)


def spread(job, work, heavy, folder, first, args):
    """The results of all jobs in their order, None for one without a result. If a process ends without its results, each of its
    samples is tried once more by itself. So a sample can only take itself out, and it counts as an error."""
    how = multiprocessing.get_context('fork' if 'fork' in multiprocessing.get_all_start_methods() else None)
    light = [i for i in range(len(work)) if i not in heavy]
    size = max(1, min(12, len(light) // 12))
    todo = [light[i:i + size] for i in range(0, len(light), size)]
    big, running, broken = [[i] for i in heavy], [], set()
    while todo or big or running:
        while len(running) < JOBS and (todo or big and not any(h for _, _, h in running)):
            h = bool(big) and not any(h for _, _, h in running)
            chunk = (big if h else todo).pop(0)
            p = how.Process(target=started, args=(first, args, job, work, chunk, folder))
            p.start()
            running.append((p, chunk, h))
        multiprocessing.connection.wait([p.sentinel for p, _, _ in running])
        for x in [x for x in running if x[0].exitcode is not None]:
            running.remove(x)
            x[0].join()
            left = [i for i in x[1] if not os.path.exists(os.path.join(folder, str(i)))]
            if len(x[1]) == 1:
                broken |= set(left)
            else:
                todo[:0] = [[i] for i in left]
    for i in range(len(work)):
        if i in broken:
            yield None
        else:
            with open(os.path.join(folder, str(i)), 'rb') as f:
                yield pickle.load(f)


def started(first, args, job, work, chunk, folder):
    first(*args)
    worker(job, work, chunk, folder)


def brief(line):
    """Of a sample only what is needed before it is done; all samples as a whole would take gigabytes."""
    return {k: v for k, v in json.loads(line).items() if k in ('sample', 'sha256', 'failed', 'exports') or k.startswith('derived_')}


def run(table, samples, layout, decoder, report, differences, ways):
    is_open, look = 'open' in ways, 'look' in ways
    head, lines, end, where = table_lines(table)
    parts = [brief(l) for l in lines]
    names = [x['sample'] for x in parts]
    if names != head['samples'] or not names:
        raise ValueError('the table does not have the samples that it names')
    if head.get('older') and not is_open and 'older' not in ways:
        raise ValueError('this table has samples whose first pictures are not listed; the third set has none of this kind')
    if head.get('open') and not is_open:
        raise ValueError('this table is one of open samples; values can be missing')
    if head.get('proposals') and 'proposals' not in ways:
        raise ValueError('this table was made with proposals that no plan has (%s); the check of the plan is made without them' % ', '.join(head['proposals']))
    if len(set(names)) != len(names):
        raise ValueError('the table names a sample twice')
    if bool(head.get('twice')) == bool(head.get('older')):
        raise ValueError('the table does not say how often its pictures were read')
    if end['once'] and not is_open and 'unfinished' not in ways:
        raise ValueError('pictures still have to be read: %d values have no second reading' % end['once'])
    if (end['unread'] or end['differ']) and not is_open and 'unfinished' not in ways:
        raise ValueError('pictures still have to be read: %d values not read, %d read differently' % (end['unread'], end['differ']))
    if not os.path.isfile(decoder) or not os.path.isfile(layout):
        raise ValueError('no such file: %s' % (layout if os.path.isfile(decoder) else decoder))
    json.load(open(layout, encoding='utf-8'))
    for f in (report, differences):
        os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
        open(f, 'w').close()                    # not after hours that it can't be written
        os.remove(f)
    there = {n[:-4] for n in os.listdir(samples) if n.endswith('.rdt')}
    wrong = ['%s: there is no such file' % n for n in names if n not in there]
    if not is_open:
        for x in parts:
            if x['sample'] in there and 'failed' not in x and x.get('sha256') != sha(os.path.join(samples, x['sample'] + '.rdt')):
                wrong.append('%s: the file is not the one of the record' % x['sample'])
        wrong += ['%s: the table does not name this file' % n for n in sorted(there - set(names)) if n not in BASELINES]
    if wrong and not is_open:
        raise ValueError('wrong files, nothing was decoded:\n  ' + '\n  '.join(wrong))
    choices = json.load(open(choices_file(), encoding='utf-8'))['choices']
    rows = Rows(table, where)
    heavy = [i for i, x in enumerate(parts) if rows.size(x) > HEAVY]
    del parts
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(report)), prefix='check-') as folder:
        work = [(l, samples, layout, decoder, folder, i, look) for i, l in enumerate(lines)]
        results, every = [], Result('all samples')
        for i, r in enumerate(spread(one, work, heavy, folder, begin, (table, where, layout, choices, 'boxes' in ways))):
            if r is None:
                r = Result(names[i])
                r.error(names[i], 'the process of the check ended before the sample was done')
            every.take(r)
            results.append(r)
        if look:
            faults = ['%s, %s: %s' % ((r.name,) + e) for r in results for e in r.errors]
            print('\n'.join(faults + ['%d samples looked at, %d errors, no decoder was run' % (len(results), len(faults))]))
            return 2 if faults else 0
        with open(differences, 'w', encoding='utf-8', errors='backslashreplace') as f:
            f.write('sample\tfield\tplace\twhat\texpected\tdecoder\n')
            for i in range(len(work)):
                p = os.path.join(folder, '%d.tsv' % i)
                if os.path.exists(p):
                    with open(p, encoding='utf-8') as g:
                        shutil.copyfileobj(g, f)
    rests = collections.Counter(w for l in lines for w, _, _ in json.loads(l).get('proposed', ()))
    return write(head, end, results, every, table, layout, decoder, report, differences, rests, 'boxes' in ways)


def gather(results, what):
    """{key: [number, [(sample, place)], number of samples]}"""
    out = {}
    for r in results:
        for k, (n, places) in getattr(r, what).items():
            x = out.setdefault(k, [0, [], 0])
            x[0] += n
            x[1] += [(r.name, p) for p in places]
            x[2] += 1
    return out


def write(head, end, results, every, table, layout, decoder, report, differences, rests, boxes):
    older = bool(head.get('older'))
    compared, values, told = every.compared, every.values, every.told
    wrong, unknown, skipped, no_source, lost = [gather(results, w) for w in ('wrong', 'unknown', 'skipped', 'open', 'lost')]
    errors = [(r.name,) + e for r in results for e in r.errors]
    unread = sum(r.unread for r in results)
    total = lambda d: sum(x[0] for x in d.values())
    bad, no, never_said, nowhere = [collections.Counter() for _ in range(4)]
    for (f, _), x in wrong.items():
        bad[f] += x[0]
    for f, x in unknown.items():
        never_said[f] += x[0]
    for (_, f), x in skipped.items():
        no[f] += x[0]
    for (f, _), x in no_source.items():
        nowhere[f] += x[0]
    fields = sorted(set(compared) | set(bad) | set(lost) | set(never_said) | set(no) | set(nowhere))
    checked = [f for f in fields if len(values[f]) >= 2 and not bad[f] and f not in lost]
    passed = not wrong and not lost and not errors and (older or not no_source) and not unread and not end['once'] and not end['differ'] \
        and all(r.right(older) for r in results) and len(results) == len(head['samples']) > 0
    out = ['# SPDX-License-Identifier: MIT', '# Copyright (c) 2026 The RadioFoundry Authors', '',
           'AnyTone D578UV .rdt: check of the decoder against expected values', '',
           'Build: %s%s' % (head.get('build') or 'not named', ', open samples' if head.get('open') or head.get('older') else ''), '', 'SHA-256']
    for what, p in (('table of expected values', table), ('layout', layout), ('decoder', decoder), ('this script', os.path.abspath(__file__)),
                    ('letters and lists', choices_file()), ('values that differ (not published)', differences)):
        out.append('  %s  %s' % (sha(p), what))
    out.append('  %s  script that made the table' % head['script'])
    out.append('  %s  untouched values that it used' % head['untouched'])
    out.append('  %s  rules that pictures of open samples show' % head['rules'])
    if head.get('proposals'):
        out += ['', 'THE TABLE WAS MADE WITH PROPOSALS THAT NO PLAN HAS, so this is no check of the plan:'] + [
            '  %s: %d values rest on it' % (w, rests[w]) for w in head['proposals']]
    several = lambda L: len(L) <= 60
    out += ['', '%d samples, in %d of them every value is right, was read and has a source' % (len(results), sum(r.right(older) for r in results)),
            'not so: %d samples with a wrong value, %d with an error, %d with a value that nobody has read, %d with a value without a source (one '
            'sample can be in several)' % tuple(sum(bool(x) for x in L) for L in zip(*[(r.wrong, r.errors, r.unread, r.open and not older)
                                                                                        for r in results] or [(0,) * 4])),
            '%d values compared, %d wrong' % (sum(compared.values()), total(wrong)),
            '%d values of them told by a rule, not seen in a picture' % sum(told.values()),
            '%d values unknown and not solved' % total(unknown),
            *(['%d values unknown and refused by the stricter form for boxes (--boxes), apart from the wrong ones' % total(lost)] if boxes else []),
            '%d values not compared, for a reason of the plan' % total(skipped),
            '%d values with no source and no reason of the plan' % total(no_source),
            '%d values of pictures that nobody has read; a value that several pictures show counts once here, and in to-read.tsv once for each '
            'picture' % unread,
            '%d values of pictures that were read only once' % end['once'] if not older else
            'the pictures were read once, by the script; that is enough for these older open samples only',
            '%d errors in the samples or the table' % len(errors),
            '%d samples where the decoder has notes' % sum(r.notes > 0 for r in results), '']
    if older:
        out += ['These are open samples from before the third plan. Passed means here what the first plan says: every sample is read, and no value is wrong. '
                'The %d values with nothing to compare them with are listed for each sample and field.' % total(no_source), '']
    if several(results):
        out += ['Samples: ' + ', '.join(r.name for r in results), '']
    if any(r.notes for r in results):
        n = [r.name for r in results if r.notes]
        out += ['Samples where the decoder has notes: ' + ', '.join(n[:40]) + (' and %d more' % (len(n) - 40) if len(n) > 40 else ''), '']
    out += told_wordings(json.load(open(layout, encoding='utf-8')))[1:] + ['']
    out.append('== Errors in the samples or the table: %d ==' % len(errors))
    out += ['  %s, %s: %s' % e for e in errors]
    most = 1000 if several(results) else 6

    def places(L, n):
        rows = ['    %s%s' % (s, ', ' + p if p else '') for s, p in L[:most]]
        return rows + (['    and %d more; all are in the file of the values that differ' % (n - len(rows))] if n > len(rows) else [])

    out += ['', '== Wrong values: %d ==' % total(wrong)]
    for (f, what), (n, L, _) in sorted(wrong.items()):
        out.append('%s: %s, %d times' % (f, what, n))
        out += places(L, n)
    if boxes:
        out += ['', '== "Unknown" that only the stricter form for boxes refuses: nothing in the sample shows what the box names: %d ==' % total(lost)]
        for f, (n, L, k) in sorted(lost.items()):
            out.append('%s: %d values in %d samples' % (f, n, k))
            out += places(L, n)
    out += ['', '== No picture, no rule that a picture shows, and no reason of the plan: %d ==' % total(no_source)]
    for (f, case), (n, L, k) in sorted(no_source.items()):
        out.append('%s: %s: %d values in %d samples' % (f, case, n, k))
        if older and case == VFO_CASE:
            out.append('    in every sample, for each of the two lines that the export has')
        elif older:
            out += ['    %s: %d' % (r.name, r.open[f, case][0]) for r in results if (f, case) in r.open]
        else:
            out += ['    %s%s' % (s, ', ' + p if p else '') for s, p in L[:most]]
    out += ['', '== Unknown, not solved ==']
    for f, (n, L, k) in sorted(unknown.items()):
        out.append('%s: %d values in %d samples' % (f, n, k))
        if several(results):
            by = collections.defaultdict(list)
            for s, p in L:
                by[s].append(p)
            out += ['    %s%s' % (s, ': ' + ', '.join(p) if any(p) else '') for s, p in by.items()]
    out += ['', '== Not compared: field, reason ==']
    for (why, f), (n, L, k) in sorted(skipped.items(), key=lambda x: (x[0][1], x[0][0])):
        out.append('  %s  %s: %d values in %d samples' % (why, f, n, k))
    out.append('Reasons:')
    out += ['  %s  %s' % x for x in sorted(head['reasons'].items())]
    out.append('  %s  the plan takes this column out: the window is the judge' % PLAN_NAME)
    out += ['', '== Told by a rule, not seen in a picture: field, rule, values that were compared and right ==']
    out += ['  %s: %s: %d' % (f, case, n) for (f, case), n in sorted(told.items())]
    out += ['', '== Values for each field: compared, different ones (%d and more as %d), wrong, unknown, not compared, no source ==' % (VALUES, VALUES)]
    for f in fields:
        out.append('%9d %5d %5d %6d %8d %5d  %s%s' % (compared[f], len(values[f]), bad[f], never_said[f], no[f], nowhere[f], f,
                                                      '' if f in checked else '   NOT CHECKED'))
    out += ['', '== Fields that count as checked in this build: %d ==' % len(checked)] + ['  ' + f for f in checked]
    out += ['', '== Fields that do not count as checked in this build, and why: %d ==' % (len(fields) - len(checked))]
    for f in fields:
        if f in checked:
            continue
        why = ['%d wrong' % bad[f]] if bad[f] else []
        if compared[f]:
            why += ['only one value in %d comparisons' % compared[f]] if len(values[f]) < 2 else []
        else:
            why.append('no value was compared')
        n = f.removesuffix(': number of records')
        if n != f and n in FIXED:
            why.append('the table always has %d lines' % FIXED[n])
        why += ['%d not compared, reason %s' % (x[0], q) for (q, g), x in sorted(skipped.items()) if g == f]
        why += ['%d unknown' % never_said[f]] if never_said[f] else []
        why += ['%d with no source' % nowhere[f]] if nowhere[f] else []
        why += ['%d unknown and refused by --boxes' % lost[f][0]] if f in lost else []
        out.append('  %s: %s' % (f, '; '.join(why)))
    out += ['', ('PASSED' if passed else 'NOT PASSED') + (', WITH PROPOSALS THAT NO PLAN HAS' if head.get('proposals') else ''), '']
    with open(report, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    print('\n'.join([l for l in out if re.match(r'\d+ (samples|values|errors)', l)][:9] + [out[-2]]))
    return 0 if passed else 1


def main(argv):
    global JOBS
    argv = list(argv)
    if '--jobs' in argv[:-1]:
        i = argv.index('--jobs')
        JOBS = max(1, min(3, int(argv[i + 1]))) if argv[i + 1].isdigit() else JOBS
        del argv[i:i + 2]
    ways = {x[2:] for x in argv[1:] if x in ('--open', '--look', '--older', '--unfinished', '--proposals', '--boxes')}
    a = [x for x in argv[1:] if x[2:] not in ways or x[:2] != '--']
    if len(a) != 6:
        print(__doc__, file=sys.stderr)
        return 2
    table, samples, layout, decoder, report, differences = [os.path.abspath(p) for p in a]
    for f in (report, differences):
        if os.path.exists(f):
            os.remove(f)
    try:
        return run(table, samples, layout, decoder, report, differences, ways)
    except Exception as e:
        print('the check could not be made: %s' % e, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
