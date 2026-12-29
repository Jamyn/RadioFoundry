#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Compares what the decoder says about .rdt files with a table of expected values.

  anytone-rdt-d578uv-check.py EXPECTED.jsonl SAMPLES LAYOUT.json DECODE.py REPORT.txt DIFFERENCES.txt [--open] [--jobs N]

EXPECTED.jsonl is what anytone-rdt-d578uv-expect.py makes, SAMPLES a folder with
one NAME.rdt for each sample of the table. The rules are in
anytone-rdt-d578uv-check-rules.md. REPORT.txt can be published: it has names of
samples, fields and lists, places and numbers, but no values. DIFFERENCES.txt
has the values that differ, and can't.

Exit code: 0 passed, 1 not passed, 2 the check could not be made. Files and table
are looked at first: if a file is missing, isn't the one of its record or isn't
in the table, or if the table can't be used, the script says so and ends with 2
before the decoder has run once, and there is no report. The two baselines and
files that are no .rdt files may lie in SAMPLES; they are left alone.
--open: for open samples, whose table may have values that nobody has read, and
which may be a part of the folder. --jobs: how many processes, 3 if not given.
"""
import collections
import fractions
import hashlib
import json
import math
import multiprocessing
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SECONDS = 300                                   # for one file
JOBS = 3
BASELINES = ('baseline-new', 'baseline-filled')

# lists whose records name records of another list by their line
MEMBERS = ('Zone', 'ScanList', 'ReceiveGroupCallList', 'RoamingZone')
WITHOUT_EXPORT = ('5Tone information', 'Friend List', 'Encryption Code', '2Tone decode')
TABLES = ('APRS', 'GPSRoaming', 'HotKey_QuickCall', 'AES Encryption Code', 'ARC4 Encryption Code')
NOT_SPELLED = 'Commercial Mode 000013'          # the survey breaks the line in the middle of this name
EMPTY = ('AESEncryptionCode', 'ARC4EncryptionCode')     # always exported without a line
NO_TEXT = ('AES Encryption Code', 'ARC4 Encryption Code')

# Conditions under which the layout may say "unknown", and what of the exports, records or pictures has to show
# that they are met (departures, section 15). A condition that isn't here is never accepted.
ALWAYS = 'always: no place in the file was found for it'
MISSING = 'if it names a line'
NO_ZONE = 'if there is no zone'
NO_KEY = "or its number of letters doesn't fit"       # the record: the window was confirmed with an empty key box
SQUELCH = 'a function name was typed, and the option is Squelch Off'
FUNCTION, FUNCTION_NAME = '5Tone Setting: Information Function Option', '5Tone Setting: Information Function Name'
REFERENCE = {'Channel: Receive Group List': (23,), 'Zone: A Channel': (5,), 'Zone: B Channel': (8,), 'Scan List: Priority Channel 2': (10,)}
NAMES = {'Channel: DTMF ID': ('DTMFEncode', 16), 'Channel: 2Tone ID': ('2ToneEncode', 17), 'Channel: 5Tone ID': ('5ToneEncode', 18)}
CONTENT = {'Hot Text': 'PrefabricatedSMS', 'State Information': 'HotKey_State'}
HOTKEY = 'in line k, if there is no line k in list Channel'
AM_FIRST = 'in line 1, if the file has no record of it'     # the record: line 1 was deleted; the export lists it all the same
NO_MEMBERS = 'and the line has no members'
UNSEEN = ': no picture shows it'            # "if it has A and B is C": every part has to be in the cells of the exported line

GAP = 'a line in front of it is missing'
GAPS = (re.compile(r'if it has `All Call` and a line in front of it is missing \(one with a smaller number has no record in the file\): .*'),
        re.compile(r'if it has any number and Digital Contact List 1: Call Type in n\d+ \+ \d+, bits 30 is 32 \(All Call\) and a line in front of it '
                   r'is missing \(one with a smaller number has no record in the file\): .*'))
TWO_FEET = 'the metres give two numbers of feet'
RADIUS = re.compile(r'if n\d+ \+ \d+ is 1 \(GPS/Ranging: Distance Unit: `Inch System`\) and the number in n\d+ \+ \d+, 2 bytes gives different '
                    r'whole numbers times 3\.2808398 and times 3\.28084, both rounded: .*', re.S)
TWO_METRES = 'the feet give two numbers of metres'
ALTITUDE = re.compile(r'if n\d+ \+ \d+ is 1 \(APRS: Aprs Alt Data unit\) and the number in n\d+ \+ \d+, 2 bytes gives different whole numbers '
                      r'times 0\.304799990 and times 0\.304803706, both rounded, or exactly a half: .*', re.S)
FIFTH = 'the window shows a fifth decimal'
DECIMALS = re.compile(r'if the number in n\d+ \+ \d+, 3 bytes times 1/100000 needs more than 4 decimals: .*')


def half_up(n, factor):
    """n times a decimal number, rounded; without the errors of floating point."""
    return math.floor(n * fractions.Fraction(factor) + fractions.Fraction(1, 2))


def two_feet(metres):
    return metres.isascii() and metres.isdigit() and half_up(int(metres), '3.2808398') != half_up(int(metres), '3.28084')


def two_metres(feet):
    return feet is not None and (half_up(feet, '0.304799990') != half_up(feet, '0.304803706')
                                 or (feet * fractions.Fraction('0.3048')) % 1 == fractions.Fraction(1, 2))


# ---------------------------------------------------------------- conditions that the cells of a line show

def tone_kind(c):
    return 'Off' if c == 'Off' else 'DCS' if c[:1] == 'D' else 'CTCSS'


def dmr_mode(r):
    """The name of the code in the cell. A condition is about the code: with 0 and Simplex Off the window says "Repeater"."""
    return {'0': 'DMO/simplex', '1': 'Repeater', '2': 'DCDM/Double Slot', '3': 'DCDM TS split'}.get(r[45])


# what the export has for a field that a condition names
CELL = {'Channel': {'Channel: Channel Type': lambda r: r[4], 'Channel: Squelch Mode': lambda r: r[14], 'Channel: Optional Signal': lambda r: r[15],
                    'Channel: Talk Around(Simplex)': lambda r: r[31], 'Channel: CTCSS/DCS Decode': lambda r: tone_kind(r[7]),
                    'Channel: DMR MODE': dmr_mode, 'export column "Simplex"': lambda r: r[36]},
        'ContactTalkGroups': {'Contact/Talk Groups: Call Type': lambda r: r[3], 'Contact/Talk Groups: Call Alert': lambda r: r[4]},
        'DigitalContactList': {'Digital Contact List 1: Call Type': lambda r: r[8], 'Digital Contact List 1: Call Alert': lambda r: r[9]},
        'HotKey_HotKey': {'Hot Key: Call Object': lambda r: r[4], 'Hot Key: Digi Call Type': lambda r: r[8]}}
PART = re.compile(r'((?:export column "[^"]+")|(?:[^`"]+?: [^`"]+?)) in n\d+ \+ \d+(?:, \d+ bytes|, bits? \d+)? is (?:one of )?(\d+ \([^()`]+(?:\(Simplex\))?\)'
                  r'(?:, \d+ \([^()`]+\))*)')


class Cells:
    """The cells of one exported line."""

    def __init__(self, name, row):
        self.of, self.row = CELL.get(name, {}), row

    def meets(self, field, condition):
        """Whether every part of "if it has A or B and X is C and ..." is in the cells. What can't be read isn't met."""
        if not condition.startswith('if it has ') or not condition.endswith(UNSEEN) or field not in self.of:
            return False
        first, *more = re.split(r' and (?=export column "|[A-Z][^`]*?: )', condition[len('if it has '):-len(UNSEEN)])
        if first == 'a tick':
            has = {'On', '1'}
        else:
            has = set(re.findall(r'`([^`]*)`', first))
            if ' or '.join('`%s`' % t for t in re.findall(r'`([^`]*)`', first)) != first:
                return False
        if self.of[field](self.row) not in has or not more:
            return False
        for part in more:
            m = PART.fullmatch(part)
            if not m or m[1] not in self.of or self.of[m[1]](self.row) not in re.findall(r'\d+ \(([^()]+)\)', m[2]):
                return False
        return True


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


# ---------------------------------------------------------------- the decoder

class Broken(Exception):
    pass


def decode(decoder, layout, rdt, folder):
    """Runs the decoder on one file by itself. It sees the file under a name that says nothing, and no older output."""
    work = tempfile.mkdtemp(dir=folder)
    src, out = os.path.join(work, 'file.rdt'), os.path.join(work, 'out.json')
    try:
        with open(rdt, 'rb') as a, open(src, 'wb') as b:
            b.write(a.read())
        try:
            p = subprocess.run([sys.executable, '-I', decoder, layout, src, out], cwd=work, stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=SECONDS)
        except subprocess.TimeoutExpired:
            raise Broken('the decoder did not end')
        if p.returncode == 1 and p.stderr.startswith(b'refused: '):
            raise Broken('refused by the decoder')
        if p.returncode != 0:
            raise Broken('the decoder ended with code %d' % p.returncode)
        if not os.path.exists(out):
            raise Broken('the decoder wrote nothing')
        try:
            d = json.loads(open(out, 'rb').read().decode('utf-8', 'surrogatepass'), object_pairs_hook=no_twins)
        except (ValueError, RecursionError):
            raise Broken('the output of the decoder is no JSON object')
        if not isinstance(d, dict) or not all(isinstance(d.get(k), dict) for k in ('file', 'fields', 'lists', 'tables')):
            raise Broken('the output of the decoder has another form')
        return d
    finally:
        for f in (src, out):
            if os.path.exists(f):
                os.remove(f)
        try:
            os.rmdir(work)
        except OSError:
            pass


def no_twins(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise ValueError('a key twice')
    return d


# ---------------------------------------------------------------- comparing

class Result:
    def __init__(self, name):
        self.name = name
        self.compared = collections.Counter()   # field -> values
        self.values = collections.defaultdict(set)      # field -> hashes of the different values
        self.wrong = []                         # (field, place, what, expected, decoder)
        self.unknown = []                       # (field, place)
        self.skipped = []                       # (field, place, reason)
        self.notes = 0

    def good(self, field, value):
        self.compared[field] += 1
        self.values[field].add(hashlib.sha256(json.dumps(value, ensure_ascii=True).encode()).digest()[:12])

    def bad(self, field, place, what, want=None, have=None):
        self.wrong.append((field, place, what, want, have))


def plain(v):
    """Text of a value of the decoder, or True/False, or None if it has another form."""
    if isinstance(v, (str, bool)):
        return v
    if isinstance(v, dict) and isinstance(v.get('text'), str) and 'unknown' not in v:
        return v['text']
    return None


class Check:
    def __init__(self, unknown_when, choices, rows, result):
        self.when, self.choices, self.rows, self.r = unknown_when, choices, rows, result

    def value(self, field, place, want, have, shown=None):
        """One value. want: text, True/False, {"text", "lines"} or ["-", reason]. shown: tells whether a condition of the layout is met."""
        r = self.r
        if isinstance(have, dict) and 'unknown' in have:
            if isinstance(want, dict) and want.get('gone'):
                shown = list(shown or ()) + [MISSING]
            if want == ['-', 'N10']:
                shown = list(shown or ()) + [NO_KEY]
            if any(self.met(c, shown) or any(isinstance(s, Cells) and s.meets(field, c) for s in shown or ()) for c in self.when.get(field, ())):
                r.unknown.append((field, place))
            else:
                r.bad(field, place, 'unknown, but the layout does not name it, or nothing shows that its condition is met', want, have)
            return
        if isinstance(want, list):
            if want[0] != '-':
                raise Broken('the table has a value that nobody has read')
            r.skipped.append((field, place, want[1]))
            return
        lines = named = None
        if isinstance(want, dict):
            want, lines, named = want['text'], want['lines'], want
        v = plain(have)
        if v is None or type(v) is not type(want) or v != want:
            r.bad(field, place, 'another value', want, have)
            return
        if named and lines is None:
            r.skipped.append((field, place, 'N11'))
        elif lines is not None:
            k = have.get('line') if isinstance(have, dict) else None
            if lines and k not in lines or not lines and k is not None:
                r.bad(field, place, 'another line', lines, have)
                return
            if len(lines) > 1:
                r.skipped.append((field, place, 'N3'))
        elif isinstance(have, dict):
            c = self.choices.get(field)
            if c and want in c and have.get('choice') is not None and (
                    not isinstance(have['choice'], int) or not 0 <= have['choice'] < len(c) or c[have['choice']] != want):
                r.bad(field, place, 'another place in the drop-down', c.index(want), have)
                return
            if 'line' in have:
                r.bad(field, place, 'a line where there is none', want, have)
                return
        r.good(field, want)

    @staticmethod
    def met(condition, shown):
        if condition == ALWAYS:
            return True
        shown = shown or ()
        if condition.startswith(MISSING):
            return MISSING in shown and (not condition.endswith(NO_MEMBERS) or NO_MEMBERS in shown)
        if condition.startswith(AM_FIRST):
            return AM_FIRST in shown
        if condition.endswith("has the code 0 and the text n9 isn't empty"):
            return SQUELCH in shown
        if condition.endswith(NO_KEY):
            return NO_KEY in shown
        if condition == NO_ZONE:
            return NO_ZONE in shown
        if condition.startswith(HOTKEY):
            return HOTKEY in shown
        if any(q.fullmatch(condition) for q in GAPS):
            return GAP in shown
        for q, sign in ((RADIUS, TWO_FEET), (ALTITUDE, TWO_METRES), (DECIMALS, FIFTH)):
            if q.fullmatch(condition):
                return sign in shown
        return False

    # ---- one sample

    def sample(self, x, d):
        r = self.r
        f = d['file']
        if 'bytes' in x:
            self.number('file: size', '', x['bytes'], f.get('bytes'))
        mode = f.get('frequency_mode') if isinstance(f.get('frequency_mode'), dict) else {}
        self.number('Frequency Mode: number', '', x['code'], mode.get('code'))
        if x['mode'] == NOT_SPELLED:
            r.skipped.append(('Frequency Mode', '', 'N11'))
        else:
            self.value('Frequency Mode', '', x['mode'], mode.get('name'))
        if x.get('range') is not None:
            if mode.get('range') is None and 'range' in mode:
                r.bad('Frequency Mode: range', '', 'not given', x['range'], None)
            else:
                self.value('Frequency Mode: range', '', x['range'], mode.get('range'))
        # fields that are there once
        have = d['fields']
        self.names('fields', '', x['fields'], have)
        channels = {row[0] for row in self.exported_rows(x, 'Channel')}
        zones = self.exported_rows(x, 'Zone')
        for k in sorted(x['fields']):
            if k in have:
                shown = ([MISSING] if k in x['gone'] else []) + ([NO_ZONE] if not zones and 'Zone' not in x.get('no_export', ()) and k.startswith('Power-on: Startup Channel') else [])
                if k == 'APRS: Aprs Alt Data' and x['fields'].get('APRS: Aprs Alt Data unit') == 'Meter' and two_metres(x['feet']):
                    shown.append(TWO_METRES)
                self.value(k, '', x['fields'][k], have[k], shown)
        # lists and tables
        gone = set(x.get('no_export', ()))                  # the CPS gave nothing to compare these lists with
        expected = set(x['exports']) | set(WITHOUT_EXPORT) | set(NO_TEXT) | gone - set(EMPTY)
        self.names('lists', '', expected - set(TABLES), d['lists'])
        self.names('tables', '', expected & set(TABLES), d['tables'])
        for n in sorted(expected):
            t = (d['tables'] if n in TABLES else d['lists']).get(n)
            if t is None:
                continue
            if n in gone:
                r.skipped.append(('list ' + n, '', 'N15'))
                continue
            if not isinstance(t, dict) or not isinstance(t.get('lines'), list) or not all(isinstance(l, dict) for l in t['lines']):
                r.bad('list ' + n, '', 'another form')
                continue
            if n == 'Friend List':
                self.friends(x['friends'], t['lines'], x['friends_gone'])
            elif n in x['exports']:
                self.exported(x, n, t['lines'], channels, d)
            else:
                self.unexported(x, n, t['lines'])
        n = d.get('notes')
        r.notes = len(n) if isinstance(n, list) else 1

    def exported_rows(self, x, n):
        return self.rows[x['exports'][n]] if n in x['exports'] else []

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

    def places(self, n, want, lines):
        """Number of records and their places; lines that both have."""
        r, have = self.r, [l.get('line') for l in lines]
        self.number(n + ': number of records', '', len(want), len(have))
        if not all(type(k) is int for k in have) or have != sorted(set(have)):
            r.bad(n + ': place', '', 'lines twice, not in order or without a number')
        got = {k: l for k, l in zip(have, lines) if type(k) is int}
        for k in want:
            if k in got:
                r.good(n + ': place', k)
            else:
                r.bad(n + ': place', 'line %d' % k, 'record missing')
        for k in sorted(set(got) - set(want)):
            r.bad(n + ': place', 'line %d' % k, 'a record too many')
        return got

    def exported(self, x, n, lines, channels, d):
        r, rows = self.r, self.rows[x['exports'][n]]
        whole = n in ('APRS', 'GPSRoaming')
        want = {(i + 1 if whole else int(row[0])): row for i, row in enumerate(rows)}
        got = self.places(n, list(want), lines)
        header = (d['tables'] if n in TABLES else d['lists'])[n].get('header')
        other = set(x['not_cells'].get(n, ()))
        words = self.rows[x['derived_' + n]] if 'derived_' + n in x else {}
        members = self.rows[x['members'][n]] if n in MEMBERS else {}
        only = x['lines'].get(n, {})
        for k, row in want.items():
            if k not in got:
                continue
            place, l = 'line %d' % k, got[k]
            cells = l.get('export')
            if not isinstance(cells, list) or len(cells) != len(row):
                r.bad(n + ': columns', place, 'another number of columns', len(row), len(cells) if isinstance(cells, list) else None)
            else:
                for c, (a, b) in enumerate(zip(row, cells)):
                    name = '%s, column %d' % (n, c)
                    if n == 'AMAir' and c == 3 and k in other:
                        r.skipped.append((name, place, 'N4'))
                        continue
                    head = header[c] if isinstance(header, list) and c < len(header) else ''
                    if isinstance(b, dict) and 'unknown' in b:
                        # the layout names a column by its header
                        shown = [HOTKEY] if n == 'HotKey_HotKey' and str(k) not in channels else []
                        if n == 'AMAir' and re.fullmatch(r'\d+\.\d{4}[1-9]', str(words.get(str(k), {}).get('AM Air: Frequency[MHz]'))):
                            shown.append(FIFTH)
                        if [n, k, c] in x['gone_cells']:
                            shown.append(MISSING)
                        if any(self.met(q, shown) for q in self.when.get('%s, column "%s"' % (n, head), ())):
                            r.unknown.append((name, place))
                        else:
                            r.bad(name, place, 'unknown, but the layout does not name it, or nothing shows that its condition is met', a, b)
                    elif type(b) is not str or a != b:
                        r.bad(name, place, 'another value', a, b)
                    else:
                        r.good(name, a)
            # what the window says
            w = dict(words.get(str(k), {}))
            w.update(only.get(str(k), {}))
            have = l.get('fields') if isinstance(l.get('fields'), dict) else {}
            for f in ONLY_WINDOW.get(n, ()):
                w.setdefault(f, ['-', 'N1'])
            if n == 'GPSRoaming':
                w.setdefault('GPS Roaming: Radius', ['-', 'N2'])
            if w or have:
                self.names('fields of the line', place, w, have)
            for f, v in w.items():
                if f in have:
                    self.value(f, place, v, have[f], self.shown(x, n, k, row, f))
            if n in MEMBERS:
                self.members(n, place, members[str(k)], l.get('members'))

    def shown(self, x, n, k, row, f):
        """What the exports and the record show about the conditions of a field of this line."""
        out = [Cells(n, row)]
        if any([n, k, c] in x['gone_cells'] for c in REFERENCE.get(f, ())):
            out.append(MISSING)
        lines = lambda other: {r[0] for r in self.exported_rows(x, other)}
        if f in NAMES:                                     # the cell has a number, and the list has others but not this one
            other, c = NAMES[f]
            if lines(other) and row[c] not in lines(other):
                out.append(MISSING)
        if f == 'Hot Key: Content' and row[9] != '0' and row[8] in CONTENT and row[9] not in lines(CONTENT[row[8]]):
            out.append(MISSING)
        if n == 'Zone' and row[2] == '':
            out.append(NO_MEMBERS)
        if n == 'AMAir' and k == 1 and x['am_first']:
            out.append(AM_FIRST)
        if n == 'DigitalContactList' and row[8] == 'All Call' and sum(int(i) < k for i in lines(n)) < k - 1:
            out.append(GAP)
        if n == 'GPSRoaming' and f == 'GPS Roaming: Radius' and x['fields'].get('GPS/Ranging: Distance Unit') == 'Inch System' and two_feet(row[10]):
            out.append(TWO_FEET)
        return out

    def members(self, n, place, want, have):
        """Members: their number, and each at its place in the order."""
        r, f = self.r, n + ': members'
        if not isinstance(have, list) or not all(type(k) is int for k in have):
            r.bad(f, place, 'no members given')
            return
        if want['number'] is None:
            r.skipped.append((f, place, 'N3'))
            return
        self.number(n + ': number of members', place, want['number'], len(have))
        if 'lines' not in want:
            r.skipped.append((f, place, 'N3'))
            return
        for i, (a, b) in enumerate(zip(want['lines'], have)):
            if a is None:                       # exported as an empty name: the member names a record that isn't there
                if b in want['there']:
                    r.bad(f, '%s, member %d' % (place, i + 1), 'a record that is there for one that is missing', None, b)
                else:
                    r.skipped.append((f, '%s, member %d' % (place, i + 1), 'N11'))
            elif b not in a:
                r.bad(f, '%s, member %d' % (place, i + 1), 'another member', a, b)
            elif len(a) > 1:
                r.skipped.append((f, '%s, member %d' % (place, i + 1), 'N3'))
            else:
                r.good(f, b)

    def unexported(self, x, n, lines):
        want = x['lines'][n]
        if isinstance(want, list):
            self.r.skipped.append((n + ': place', '', want[1]))
            return
        got = self.places(n, [int(k) for k in sorted(want, key=int)], lines)
        for k, row in want.items():
            l = got.get(int(k))
            if l is None:
                continue
            place, have = 'line ' + k, l.get('fields') if isinstance(l.get('fields'), dict) else {}
            self.names('fields of the line', place, row, have)
            for f, v in row.items():
                if f in have:
                    off = f == FUNCTION_NAME and int(k) in x['named'] and row.get(FUNCTION) == 'Squelch Off'
                    self.value(f, place, v, have[f], [SQUELCH] if off else [])

    def friends(self, want, lines, gone):
        """The window sorts the friends by name: compared are their IDs, each as often as it is there, and their number."""
        r, f = self.r, 'Friend List: TG/DMR ID'
        if want and want[0] == '-':
            r.skipped.append((f, '', want[1]))
            return
        if [l.get('line') for l in lines] != list(range(1, len(lines) + 1)):
            r.bad('Friend List: place', '', 'lines twice, not in order or left out')
        for l in lines:
            v = l.get('fields', {}).get(f) if isinstance(l.get('fields'), dict) else None
            if gone and isinstance(v, dict) and 'unknown' in v and any(c.startswith(MISSING) for c in self.when.get(f, ())):
                r.unknown.append((f, 'line %s' % l.get('line')))
                lines, gone = [m for m in lines if m is not l], gone - 1
        have = [plain(l.get('fields', {}).get(f)) if isinstance(l.get('fields'), dict) else None for l in lines]
        self.number('Friend List: number of records', '', len(want), len(have))
        a, b = collections.Counter(want), collections.Counter(have)
        for v in (a & b).elements():
            r.good(f, v)
        for v in (a - b).elements():
            r.bad(f, '', 'a friend is missing', v, None)
        for v in (b - a).elements():
            r.bad(f, '', 'a friend too many', None, v)
        if len(want) > 1:
            r.skipped.append(('Friend List: place', '', 'N9'))


ONLY_WINDOW = {
    'Channel': ['Channel: ' + f for f in (
        'AES Digital Encryption', 'ARC4 Encryption Code', 'Analog APRS Report Freq', 'BT Hands Free', 'Compander', 'Custom Scrambler',
        'Digital Encryption', 'Extend Encryption Type', 'Multiple key', 'Random key', 'SMS Forbid', 'Scrambler Set', 'TX Interrupt')],
    'ScanList': ['Scan List: Digi Group Hold Times', 'Scan List: Digi Pri Hold Times'],
    'AMAir': ['AM Air: Name']}


# ---------------------------------------------------------------- many samples

SHARED = {}


def begin(table, layout, choices):
    """Every process has the rows of the table once, and the conditions of the layout."""
    rows = {}
    with open(table, encoding='utf-8', errors='surrogatepass') as f:
        for l in f:
            if '"kind":"rows"' in l[:20] or l.startswith('{"kind":"rows"'):
                o = json.loads(l)
                rows[o['sha256']] = o['rows']
    when = collections.defaultdict(list)
    for field, condition in json.load(open(layout, encoding='utf-8')).get('unknown_when', []):
        when[field].append(condition)
    SHARED.update(rows=rows, when=dict(when), choices=choices)


def one(job):
    line, samples, layout, decoder, folder = job
    x = json.loads(line)
    r = Result(x['sample'])
    path = os.path.join(samples, x['sample'] + '.rdt')
    try:
        if not os.path.exists(path):
            raise Broken('there is no such file')
        if 'sha256' in x and sha(path) != x['sha256']:
            raise Broken('the file is not the one of the record')
        d = decode(decoder, layout, path, folder)
        compare(x, d, r)
    except Broken as e:
        r.bad('file', '', str(e))
    return r


def compare(x, d, r):
    try:
        Check(SHARED['when'], SHARED['choices'], SHARED['rows'], r).sample(x, d)
    except Exception as e:                      # with the answer that perfect() makes from the same table there is none
        r.bad('file', '', 'the output of the decoder has another form (%s)' % type(e).__name__)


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
    d = {'file': {'bytes': x.get('bytes'), 'frequency_mode': {'code': x['code'], 'name': x['mode'], 'range': value(x.get('range'))}},
         'fields': fields(x['fields']), 'lists': {}, 'tables': {}, 'notes': []}
    for n in set(x['exports']) | set(WITHOUT_EXPORT) | set(NO_TEXT) | set(x.get('no_export', ())) - set(EMPTY):
        lines = []
        if n == 'Friend List':
            f = [v for v in x['friends']] if x['friends'][:1] != ['-'] else []
            lines = [{'line': i + 1, 'fields': {'Friend List: TG/DMR ID': v}} for i, v in enumerate(f)]
        elif n in x['exports']:
            words = rows[x['derived_' + n]] if 'derived_' + n in x else {}
            only, members = x['lines'].get(n, {}), rows[x['members'][n]] if n in MEMBERS else {}
            for i, row in enumerate(rows[x['exports'][n]]):
                k = i + 1 if n in ('APRS', 'GPSRoaming') else int(row[0])
                w = dict(words.get(str(k), {}))
                w.update(only.get(str(k), {}))
                for f in ONLY_WINDOW.get(n, ()):
                    w.setdefault(f, ['-', 'N1'])
                if n == 'GPSRoaming':
                    w.setdefault('GPS Roaming: Radius', ['-', 'N2'])
                l = {'line': k, 'export': list(row), 'fields': fields(w)}
                if n in MEMBERS:
                    m = members[row[0]]
                    there = set(m.get('there', ()))
                    l['members'] = [q[0] if q else next(j for j in range(1, 9999) if j not in there) for q in m['lines']] if 'lines' in m \
                        else [1] * (m['number'] or 0)
                lines.append(l)
        elif isinstance(x['lines'].get(n), dict):
            lines = [{'line': int(k), 'fields': fields(x['lines'][n][k])} for k in sorted(x['lines'][n], key=int)]
        d['tables' if n in TABLES else 'lists'][n] = {'header': None, 'lines': lines}
    return d


def rehearse(line):
    """The errors that the check finds in the perfect answer; they would be errors of the table or of this script."""
    x = json.loads(line)
    r = Result(x['sample'])
    try:
        d = json.loads(json.dumps(perfect(x, SHARED['rows'], SHARED['choices'])))
        Check(SHARED['when'], SHARED['choices'], SHARED['rows'], r).sample(x, d)
        # a member with a name that no line has can't be right, whatever the decoder says; that is known and no error here
        wrong = [w for w in r.wrong if not w[0].endswith(': members')]
        return ['%s: %s, %s: %s' % (x['sample'], f, place, what) for f, place, what, _, _ in wrong[:3]]
    except Exception as e:
        return ['%s: %s: %s' % (x['sample'], type(e).__name__, e)]


def choices_file():
    return os.path.join(HERE, 'anytone-rdt-d578uv-expect-letters.json')


def table_lines(path):
    """The first line, the samples, and whether the table is whole."""
    head, samples = None, []
    with open(path, encoding='utf-8', errors='surrogatepass') as f:
        for i, l in enumerate(f):
            if i == 0:
                head = json.loads(l)
            elif '"kind":"sample"' in l:
                samples.append(l)
            elif '"kind":"rows"' not in l[:20]:
                raise ValueError('line %d of the table' % (i + 1))
    if not head or head.get('kind') != 'expected values':
        raise ValueError('no table of expected values')
    return head, samples


def run(table, samples, layout, decoder, report, differences, is_open):
    head, lines = table_lines(table)
    names = [json.loads(l)['sample'] for l in lines]
    if names != head['samples'] or not names:
        raise ValueError('the table does not have the samples that it names')
    if head.get('open') and not is_open:
        raise ValueError('this table is one of open samples; values can be missing')
    if len(set(names)) != len(names):
        raise ValueError('the table names a sample twice')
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
        for l in lines:
            x = json.loads(l)
            if x['sample'] in there and x.get('sha256') != sha(os.path.join(samples, x['sample'] + '.rdt')):
                wrong.append('%s: the file is not the one of the record' % x['sample'])
        wrong += ['%s: the table does not name this file' % n for n in sorted(there - set(names)) if n not in BASELINES]
    if wrong and not is_open:
        raise ValueError('wrong files, nothing was decoded:\n  ' + '\n  '.join(wrong))
    choices = json.load(open(choices_file(), encoding='utf-8'))['choices']
    jobs = max(1, min(JOBS, os.cpu_count() or 1, len(lines)))
    with tempfile.TemporaryDirectory() as folder:
        work = [(l, samples, layout, decoder, folder) for l in lines]
        size = max(1, min(16, len(work) // 20))
        if jobs == 1:
            begin(table, layout, choices)
            bad = sum(map(rehearse, lines), [])
        else:
            p = multiprocessing.Pool(jobs, begin, (table, layout, choices))
            bad = sum(p.imap(rehearse, lines, chunksize=size), [])
        if bad:
            raise ValueError('the table cannot be used, nothing was decoded:\n  ' + '\n  '.join(bad[:40]))
        if jobs == 1:
            results = list(map(one, work))
        else:
            with p:
                results = p.map(one, work, chunksize=size)
    return write(head, results, table, layout, decoder, report, differences)


def write(head, results, table, layout, decoder, report, differences):
    compared, values = collections.Counter(), collections.defaultdict(set)
    wrong, unknown, skipped = [], collections.defaultdict(list), collections.defaultdict(list)
    for r in results:
        compared.update(r.compared)
        for f, v in r.values.items():
            values[f] |= v
        wrong += [(r.name,) + w for w in r.wrong]
        for f, p in r.unknown:
            unknown[f].append((r.name, p))
        for f, p, why in r.skipped:
            skipped[why, f].append((r.name, p))
    with open(differences, 'w', encoding='utf-8', errors='backslashreplace') as f:
        f.write('sample\tfield\tplace\twhat\texpected\tdecoder\n')
        for s, field, place, what, a, b in wrong:
            f.write('\t'.join([s, field, place, what, json.dumps(a, ensure_ascii=False), json.dumps(b, ensure_ascii=False)]) + '\n')
    fields = sorted(set(compared) | {w[1] for w in wrong} | set(unknown) | {f for _, f in skipped})
    never = [f for f in fields if len(values[f]) < 2]
    passed = not wrong and len(results) == len(head['samples']) > 0
    out = ['# SPDX-License-Identifier: MIT', '# Copyright (c) 2026 The RadioFoundry Authors', '',
           'AnyTone D578UV .rdt: check of the decoder against expected values', '',
           'SHA-256']
    for what, p in (('table of expected values', table), ('layout', layout), ('decoder', decoder), ('this script', os.path.abspath(__file__)),
                    ('letters and lists', choices_file()), ('values that differ (not published)', differences)):
        out.append('  %s  %s' % (sha(p), what))
    out.append('  %s  script that made the table' % head['script'])
    out.append('  %s  untouched values that it used' % head['untouched'])
    out += ['', '%d samples, %d of them without a wrong value' % (len(results), sum(not r.wrong for r in results)),
            '%d values compared, %d wrong' % (sum(compared.values()), len(wrong)),
            '%d values unknown and not solved' % sum(map(len, unknown.values())),
            '%d values not compared' % sum(map(len, skipped.values())),
            '%d samples where the decoder has notes' % sum(r.notes > 0 for r in results), '']
    if len(results) <= 60:
        out.append('Samples: ' + ', '.join(r.name for r in results))
        out.append('')
    if any(r.notes for r in results):
        n = [r.name for r in results if r.notes]
        out += ['Samples where the decoder has notes: ' + ', '.join(n[:40]) + (' and %d more' % (len(n) - 40) if len(n) > 40 else ''), '']
    out.append('== Wrong values: %d ==' % len(wrong))
    kinds = collections.defaultdict(list)
    for w in wrong:
        kinds[w[1], w[3]].append(w)
    for (f, what), l in sorted(kinds.items()):
        out.append('%s: %s, %d times' % (f, what, len(l)))
        most = 1000 if len(results) <= 60 else 6
        out += ['    %s%s' % (w[0], ', ' + w[2] if w[2] else '') for w in l[:most]]
        if len(l) > most:
            out.append('    and %d more; all are in the file of the values that differ' % (len(l) - most))
    out += ['', '== Unknown, not solved ==']
    for f, l in sorted(unknown.items()):
        out.append('%s: %d values in %d samples' % (f, len(l), len({s for s, _ in l})))
        if len(results) <= 60:
            by = collections.defaultdict(list)
            for s, p in l:
                by[s].append(p)
            out += ['    %s%s' % (s, ': ' + ', '.join(p) if any(p) else '') for s, p in by.items()]
    out += ['', '== Not compared ==']
    for (why, f), l in sorted(skipped.items()):
        out.append('%s  %s: %d values in %d samples' % (why, f, len(l), len({s for s, _ in l})))
        if len(results) <= 60 and why not in ('N1', 'N3'):
            out += ['      %s%s' % (s, ', ' + p if p else '') for s, p in l]
    out.append('Reasons:')
    out += ['  %s  %s' % x for x in sorted(head['reasons'].items())]
    out += ['', '== Values for each field: compared, different ones, wrong, unknown, not compared ==']
    bad = collections.Counter(w[1] for w in wrong)
    no = collections.Counter()
    for (_, f), l in skipped.items():
        no[f] += len(l)
    for f in fields:
        out.append('%8d %6d %5d %6d %7d  %s%s' % (compared[f], len(values[f]), bad[f], len(unknown.get(f, ())), no[f], f,
                                                  '   NOT CHECKED' if f in never else ''))
    out += ['', '== Fields with fewer than two different values: not checked, %d ==' % len(never)] + ['  ' + f for f in never]
    out += ['', 'PASSED' if passed else 'NOT PASSED', '']
    with open(report, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    print('\n'.join(out[6:0:-1][:0] + [l for l in out if l.startswith(tuple('0123456789')) and ('samples' in l or 'values' in l)][:5] + [out[-2]]))
    return 0 if passed else 1


def main(argv):
    global JOBS
    argv = list(argv)
    if '--jobs' in argv[:-1]:
        i = argv.index('--jobs')
        JOBS = int(argv[i + 1]) if argv[i + 1].isdigit() else JOBS
        del argv[i:i + 2]
    is_open = '--open' in argv
    a = [x for x in argv[1:] if x != '--open']
    if len(a) != 6:
        print(__doc__, file=sys.stderr)
        return 2
    table, samples, layout, decoder, report, differences = [os.path.abspath(p) for p in a]
    for f in (report, differences):
        if os.path.exists(f):
            os.remove(f)
    try:
        return run(table, samples, layout, decoder, report, differences, is_open)
    except Exception as e:
        print('the check could not be made: %s' % e, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
