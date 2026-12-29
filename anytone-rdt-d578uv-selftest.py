#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Decodes every open sample of every build and compares it with what came back from the CPS; then tests the comparison itself, and the reader with damaged files.

    python3 anytone-rdt-d578uv-selftest.py /bundle LAYOUT.json > anytone-rdt-d578uv-selftest.txt

A third argument chooses parts, for example 1 (compare) or 67 (the comparison itself, damaged files); without it all are done.

It reads the records and exports in its own way and shares no code with anytone-rdt-d578uv-analyse.py. The reader is anytone-rdt-d578uv-decode.py beside this file, used through its function decode(), and through its command line in the last part.
What counts (plan and bundle notes): the export; where there is none, the window that was opened again (`read_again`, or the texts of its boxes in `shown`); for the three keys the text that was typed. Exact text, nothing trimmed.
Exit code 0: no difference that isn't listed as explained, and all tests of the comparison passed; 1 otherwise.
"""
import sys, os, re, json, copy, random, hashlib, tempfile, subprocess, collections, importlib.util
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('reader', os.path.join(HERE, 'anytone-rdt-d578uv-decode.py'))
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)

# record name of a window -> heading in the survey (the names of the coverage table)
WINDOWS = {'aprs': 'APRS', 'alarm': 'Alarm Setting', '5tone': '5Tone Setting', 'dtmf': 'DTMF Setting', '2tone': '2Tone Setting', 'alias': 'Talk Alias Settings', 'channel': 'Channel', 'scan': 'Scan List', 'zone': 'Zone', 'roamch': 'Roaming Channel', 'roamzone': 'Roaming Zone',
           'group': 'Receive Group Call List', 'am': 'AM Air', 'fm': 'FM', 'gpsroam': 'GPS Roaming', 'gpsdeg': 'GPS Roaming, tab ddd.ddddd', 'radioid': 'Radio ID List', 'contact': 'Contact/Talk Groups', 'sms': 'Prefabricated SMS', 'code': 'Encryption Code', 'aes': 'AES Encryption Code',
           'arc4': 'ARC4 Encryption Code', 'digital': 'Digital Contact List 1', 'book': 'Analog Address Book', 'offset': 'Auto Repeater Offset Frequencys'}
KEYS = {'AES Encryption Code: Encryption Key', 'Encryption Code: Encryption Key', 'ARC4 Encryption Code: Encryption ID'}   # plan, known exceptions: the typed text counts
SETS = {'main': 'main build', 'second': 'second build', 'control': 'control build', 'opened-by-second': 'files of the main build, opened and saved by the second one', 'opened-by-control': 'the same, by the control build'}


# Values that were read by eye from pictures of windows that were opened again (main build, pictures/<sample>-<number>.png): (sample, number) -> window, line -> field -> what the box shows, also in grey.
# Most of them came back otherwise than they were entered, and the record has no text for them.
def _power(*v):
    return 'Power-on', 1, dict(zip(('Power-on Display, line 1', 'Power-on Display, line 2', 'Startup Zone A', 'Startup Channel A', 'Startup Zone B', 'Startup Channel B'), v))


PICTURES = {
    ('wanted-02-b', 6): _power('WELCOME', 'ANYTONE', 'ZONE NORTH', 'CHAN 14', 'ZONE HARBOR', 'CHAN 33'), ('wanted-02-c', 6): _power('WELCOME', 'ANYTONE', 'ZONE NORTH', 'CHAN 14', 'ZONE NORTH', 'CHAN 15'),
    ('wanted-08-a', 26): _power('PMOECWEFYFT', '6UNEXLT2WKJFX', 'eXgJd9yW/QHYn', 'g85HtMcf', 'hkbKtec7FzrH', 'qowtS3FWR-C'), ('wanted-08-alias', 26): _power('SNK4MDL7X7', 'GX483IPIEFUQ', 'Q4vH/duPGg', 'NLpeFbsJo7Y', 'xt.', 'GCXNoCqSXRLTo'),
    ('wanted-08-b', 26): _power('MSDPG37WRJFZ', 'LWYHHJYE9', 'Ua', '-ASHCZ4ZxBqD', '.W3xFU4MmZ6ya-r', 'ciBkXa3'), ('wanted-08-c', 26): _power('NLFVLRA', '2P9C2HGJDG2', 'x-v Q8', '6Vz', 'MoKmnWUjUhJ.NZ/', '555SrxHAWv/ugSaj'),
    ('wanted-08-commercial-8', 26): _power('WE4FSES6T5LZD', 'DTPVIMU9ZZJBQU', 'nJgPHdcsRa9fT', 'itgv', 'Uhyns', 'eLf-UfD'), ('wanted-08-d', 26): _power('L5TZAA9', 'LNBDBVE', 'UuWaQ X', '2B3ytnQgut69sUX', 'UuWaQ X', 'YnQRLL'),
    ('wanted-08-e', 26): _power('DUN5MASJZBXR', '5NDY4KTYAV', 'ixCg', 'VFO', 'kpyEAzP3yB', 'f-V78GG'),
    ('wanted-03-fm-b', 0): ('AM/FM', 1, {'AM/FM Function': 'FM', 'FM VFO/MEM': 'MEM', 'FM Work Channel': '5', 'FM Monitor': 'Off', 'AM VFO/MEM': 'MEM', 'AM Work Channel': '1', 'AmOffset': 'Positive', 'Am SqLevel': 'Off'}),
    ('wanted-08-amateur', 21): ('AM/FM', 1, {'FM Work Channel': '5', 'FM Monitor': 'Off', 'AM Work Channel': '3', 'AmOffset': 'Negative', 'Am SqLevel': '5'}), ('wanted-08-b', 21): ('AM/FM', 1, {'FM VFO/MEM': 'VFO', 'FM Work Channel': '25', 'FM Monitor': 'On', 'AM Work Channel': '1', 'AmOffset': 'Positive', 'Am SqLevel': 'Off'}),
    ('wanted-08-commercial-8', 21): ('AM/FM', 1, {'FM VFO/MEM': 'VFO', 'FM Work Channel': '9', 'FM Monitor': 'On', 'AM Work Channel': '1'}), ('wanted-08-d', 21): ('AM/FM', 1, {'FM Work Channel': '2', 'AM Work Channel': '1', 'Am SqLevel': '5'}), ('wanted-08-e', 21): ('AM/FM', 1, {'FM Work Channel': '2', 'AM Work Channel': '2', 'AmOffset': 'Negative', 'Am SqLevel': '5'}),
    ('wanted-01-a', 7): ('Work Mode', 1, {'MEM Zone(A)': 'ZONE SOUTH', 'MEM Zone(B)': 'ZONE GLACIER'}), ('wanted-08-a', 18): ('Work Mode', 1, {'VF/MR(A)': 'MEM', 'MEM Zone(A)': 'hkbKtec7FzrH', 'VF/MR(B)': 'MEM', 'MEM Zone(B)': 'rS'}), ('wanted-08-amateur', 18): ('Work Mode', 1, {'VF/MR(A)': 'MEM', 'MEM Zone(A)': 'A5/', 'VF/MR(B)': 'MEM', 'MEM Zone(B)': 'jEqLqv'}),
    ('wanted-08-b', 18): ('Work Mode', 1, {'VF/MR(A)': 'VFO', 'MEM Zone(A)': 'rS4/qt', 'VF/MR(B)': 'MEM', 'MEM Zone(B)': '.W3xFU4MmZ6ya-r'}), ('wanted-08-d', 18): ('Work Mode', 1, {'VF/MR(A)': 'MEM', 'MEM Zone(A)': 'xjz', 'VF/MR(B)': 'MEM', 'MEM Zone(B)': 'iugX.NRrwE4'}),
    ('wanted-08-amateur', 24): ('Other', 1, {'Priority Zone A': 'pfhYgjuJLDu8d7Ag', 'Priority Zone B': 'pfhYgjuJLDu8d7Ag', 'Language': 'English'}), ('wanted-08-e', 24): ('Other', 1, {'Priority Zone A': 'ogudEi-', 'Priority Zone B': 'hUKpq3w', 'Language': 'English'}),
    ('wanted-08-alias', 29): ('GPS/Ranging', 1, {'GPS Roaming': 'Off', 'Distance Unit': 'Inch System'}), ('wanted-08-c', 29): ('GPS/Ranging', 1, {'GPS Roaming': 'On', 'Distance Unit': 'Inch System'}),
    ('wanted-06-a', 6): ('Auto repeater', 1, {'Auto Repeater(UHF)': '600.00 KHz', 'Auto Repeater(VHF)': '5.00000 MHz', 'Roaming Zone': 'Roam Zone 1'}), ('wanted-08-b', 31): ('Auto repeater', 1, {'Auto Repeater(UHF)': 'Off', 'Auto Repeater(VHF)': 'Off', 'Roaming Zone': '6J3i'}), ('wanted-08-c', 31): ('Auto repeater', 1, {'Auto Repeater(UHF)': 'Off', 'Auto Repeater(VHF)': '31.46250 MHz', 'Roaming Zone': 'W/ftu'}),
    ('wanted-08-d', 31): ('Auto repeater', 1, {'Auto Repeater(UHF)': '49.83750 MHz', 'Auto Repeater(VHF)': '49.83750 MHz', 'Roaming Zone': 's//3DkFBSp4'}), ('wanted-08-e', 31): ('Auto repeater', 1, {'Auto Repeater(UHF)': 'Off', 'Auto Repeater(VHF)': '55.10625 MHz', 'Roaming Zone': 'DvHafVV-LFaWa'}),
    ('wanted-08-alias', 13): ('DTMF Setting', 1, {'PTT ID Pause Time[s]': 'Off', 'M2': 'DC4848**3909', 'M16': 'BC'}), ('wanted-08-a', 80): ('5Tone Setting', 1, {'Stop Code': 'Off', 'Stop Time Length[ms]': '990', 'Information Function Name': 'ZL'}),
    ('sweep-needed-1-008', 8): ('5Tone Setting', 1, {'Information Function Option': 'Squelch Off', 'Information ID': '23456', 'Information Function Name': ''}), ('single-5tone-Pretime_ms-b', 0): ('5Tone Setting', 1, {'Information Function Option': 'Squelch Off', 'Information Decoding Response': 'None', 'Information ID': '', 'Information Function Name': ''}),
    ('single-alarm-Analog_ENI_Type_Select-b', 0): ('Alarm Setting', 1, {'Analog ENI Type Select': '5Tone', 'Analog Emergency ID': '1', 'Analog Emergency Channel': 'ANA TWO', 'Digital Emergency Channel': 'DIGI ONE'}),
    ('wanted-06-a', 5): ('Alarm Setting', 1, {'Analog Emergency ID': '2', 'Analog Emergency Channel': 'FAR 2', 'Digital Emergency Channel': 'FAR 12'}),
    ('wanted-08-a', 83): ('Alarm Setting', 1, {'Analog ENI Type Select': 'DTMF', 'Analog Emergency ID': '11', 'Analog Duration of TX[s]': '9', 'Analog Duration of RX[s]': '16', 'Analog Emergency Channel': 'Sab', 'Digital Emergency Channel': '3RNDDY2x9N9nRSc'}),
    ('wanted-08-alias', 83): ('Alarm Setting', 1, {'Analog Emergency ID': '13', 'Analog Emergency Channel': 'aCc/hFHjTm7', 'Digital Emergency Channel': 'MMtSX2-/3i86h'}), ('wanted-08-amateur', 83): ('Alarm Setting', 1, {'Analog ENI Type Select': '5Tone', 'Analog Emergency ID': '5', 'Analog Emergency Channel': 'Kr LxuAj9 BKf6mV', 'Digital Emergency Channel': 'teuCKKN2U-'}),
    ('wanted-08-b', 82): ('Alarm Setting', 1, {'Analog Emergency ID': '10', 'Analog Emergency Channel': 'LV/wePH5n43vJjtN', 'Digital Emergency Channel': 'tw6ekJZNB5EG'}), ('wanted-08-c', 82): ('Alarm Setting', 1, {'Analog ENI Type Select': 'None', 'Analog Emergency ID': '', 'Analog Emergency Channel': 'PuaY-nZ5. u/', 'Digital Emergency Channel': 'bAcEn'}),
    ('wanted-08-commercial-8', 83): ('Alarm Setting', 1, {'Analog Emergency ID': '', 'Analog Emergency Channel': 'Z/', 'Digital Emergency Channel': '5LxDc3L'}), ('wanted-08-e', 83): ('Alarm Setting', 1, {'Analog Emergency ID': '', 'Analog Emergency Channel': 'fiV', 'Digital Emergency Channel': 'ZyJMoi'}),
    ('wanted-08-d', 82): ('APRS', 1, {**{'Report Channel %d' % k: 'Current Channel' for k in (1, 2, 5, 6, 7)}, 'Report Channel 3': 'Channel VFO A', 'Report Channel 4': 'KySbiE', 'Report Channel 8': 'KySbiE'}),
    ('wanted-08-e', 82): ('APRS', 1, {**{'Report Channel %d' % k: 'Current Channel' for k in (1, 2, 3, 5, 8)}, 'Report Channel 4': 'xBh', 'Report Channel 6': 'TXXdAQ3h7v66G7', 'Report Channel 7': 'TXXdAQ3h7v66G7'}),
    ('wanted-08-c', 81): ('APRS', 1, {**{'Report Channel %d' % k: 'Current Channel' for k in (1, 2, 4, 5, 6, 7, 8)}, 'Report Channel 3': 'JMcFAEQwXn'}), ('wanted-05-d', 7): ('Channel', 1, {'AES Digital Encryption': '77', 'Extend Encryption Type': 'AES'}),
    ('wanted-08-b', 36): ('Channel', 2, {'Custom Scrambler': '2.6k', 'Multiple key': 'On', 'Random key': 'Off', 'SMS Forbid': 'On', 'Analog APRS PTT Mode': 'Start Of Transmission', 'Radio ID': '3x9NfPPX4n', 'Receive Group List': 'w9', 'AES Digital Encryption': 'Off'}),
    **{('wanted-08-' + n, k): ('GPS Roaming', line, {'Radius': v}) for n, k, line, v in (('alias', 60, 12, '5269'), ('amateur', 60, 16, '11102'), ('b', 60, 20, '6526'), ('d', 60, 16, '27159'), ('e', 59, 7, '6467'))},
}


def seen_in_pictures(name, out):
    """(field, line, picture, box, reader) for the values above"""
    got = []
    for (n, k), (w, line, boxes) in PICTURES.items():
        if n == name:
            for f, t in boxes.items():
                g = find(out, w + ': ' + f, line)
                got.append((w + ': ' + f, line, '%s-%d.png' % (n, k), t, g['text'] if isinstance(g, dict) and 'text' in g else g))
    return got


def survey(root):
    """field -> texts of its choices, and what the survey says that a new codeplug has"""
    texts, new, w = {}, {}, None
    for l in open(os.path.join(root, 'anytone-rdt-d578uv-survey.md'), encoding='utf-8'):
        m = re.match(r'### (?:Optional Setting, tab )?(.+?)(?: \(window .*\))?$', l.rstrip())
        if m:
            w = m.group(1)
        m = re.match(r'- (.+?): (.*)$', l.rstrip())
        if not w or not m:
            continue
        name, t = w + ': ' + m.group(1), m.group(2)
        n = re.search(r'\bNew: (.*?)\.(?: Only .*)?$', t)
        if n:
            new[name] = n.group(1)
        k = re.match(r'list of (\d+): (.*)$', t)
        if k:
            out = []
            for part in re.sub(r'\. (New: |Only ).*$|\.$', '', k.group(2)).split('; '):
                r = re.match(r'(.+?), (.+?) \.\.\. (.+) \((\d+) choices\)$', part)
                out += [None] * (int(r.group(4)) - 1) + [r.group(3)] if r else [part]
                if r:
                    out[-int(r.group(4))], out[-int(r.group(4)) + 1] = r.group(1), r.group(2)
            if len(out) == int(k.group(1)):
                texts[name] = out
    return texts, new


def rows(path):
    """the CPS doesn't double quotes inside a text; code page 1252"""
    out = []
    for k, l in enumerate(open(path, 'rb').read().split(b'\r\n')):
        if l:
            l = l[:-1] if l.endswith(b'",') else l
            out.append([x.decode('cp1252', 'backslashreplace') for x in ([x.replace(b'"', b'') for x in re.split(b',(?=[",])', l)] if k == 0 else l[1:-1].split(b'","'))])
    return out


def lists_then(rec, exports, nr):
    """the names of the lines of a list when step nr was done, in their order: from the export if nothing was changed after that, from the import if nothing was changed before; else None"""
    edits = [(k, s['step'][1]) for k, s in enumerate(rec['steps']) if isinstance(s, dict) and s.get('step', [''])[0] in ('edit', 'far', 'menu')]
    first = {}
    for s in rec['steps']:
        if isinstance(s, dict) and s.get('step', [''])[0] == 'import':
            first.update(s['step'][1])

    def names(l, kind):
        w = LISTS[l]
        later = any(k > nr and x == w for k, x in edits)
        if not later:
            R = exports.get(l, [])[1:]
        elif not any(k < nr and x == w for k, x in edits):
            R = first.get(l)
        else:
            R = None
        if R is None:
            return None, True
        if l == 'AMAir' and later:   # bundle notes: the import doesn't keep the numbers of these lines
            R = [[str(k + 1)] + r[1:] for k, r in enumerate(sorted(R, key=lambda r: int(r[0])))]
        return [r[NAME.get(l, 1)] for r in sorted(R, key=lambda r: int(r[0])) if l != 'Channel' or r[4][0] in (kind or 'AD') and not (kind and int(r[0]) > 4000)], later
    return names


# source: the survey (what a drop-down offers) and the bundle notes (numbers 1, 2, 3 and 6): (texts before the lines, list, kind of the channels, texts behind them)
LISTS = {'Channel': 'Channel', 'Zone': 'Zone', 'ScanList': 'Scan List', 'ReceiveGroupCallList': 'Receive Group Call List', 'RoamingZone': 'Roaming Zone', 'RadioIDList': 'Radio ID List', 'FM': 'FM', 'AMAir': 'AM Air', '2ToneEncode': '2Tone', '5ToneEncode': '5Tone', 'AutoRepeaterOffsetFrequencys': 'Auto Repeater Offset Frequencys'}
NAME = {'RadioIDList': 2, 'FM': 0, 'AMAir': 0}   # which column of the export the box shows: pictures wanted-03-fm-b-0.png and wanted-08-d-21.png for FM and AM
DROP = {'AM/FM: FM Work Channel': ([], 'FM', None, []), 'AM/FM: AM Work Channel': ([], 'AMAir', None, []), 'Other: Priority Zone A': ([], 'Zone', None, []), 'Other: Priority Zone B': ([], 'Zone', None, []), 'Power-on: Startup Zone A': ([], 'Zone', None, []), 'Power-on: Startup Zone B': ([], 'Zone', None, []), 'Work Mode: MEM Zone(A)': ([], 'Zone', None, []), 'Work Mode: MEM Zone(B)': ([], 'Zone', None, []),
        'Auto repeater: Roaming Zone': ([], 'RoamingZone', None, []), 'Alarm Setting: Analog Emergency Channel': ([], 'Channel', 'A', []), 'Alarm Setting: Digital Emergency Channel': ([], 'Channel', 'D', []), 'Channel: Scan List': (['None'], 'ScanList', None, []), 'Channel: Receive Group List': (['None'], 'ReceiveGroupCallList', None, []),
        'Channel: Radio ID': ([], 'RadioIDList', None, []), **{'APRS: Report Channel %d' % k: (['Current Channel'], 'Channel', 'D', ['Channel VFO A', 'Channel VFO B']) for k in range(1, 9)}}


def entered(rec, exports):
    """(field, line) -> what counts from the windows: a text, a tick, [choice, choices], or for a line of a list {'text': its name, 'choice': ...}"""
    out, info, when = {}, 1, {}
    for nr, s in enumerate(rec.get('steps', [])):
        if not isinstance(s, dict) or 'step' not in s or 'entered' not in s or s['step'][0] != 'window':
            continue
        _, win, tab, row = s['step'][:4]
        w = tab if win == 'optional' else WINDOWS[win]
        for k in KEYS:   # the box for a key is empty when the window opens: after a later OK nothing is known of what was typed before
            if k.split(': ')[0] == w:
                out.pop((k, row), None)
        changed = {c if isinstance(c, str) else c[0] for c in s.get('changed') or []}
        for f in s['entered']:
            line = row
            if win == '5tone' and f[0].startswith('Information'):
                if f[0] == 'Information ID NO.':
                    info = f[1][0] + 1 if isinstance(f[1], list) else int(f[1])
                    continue
                line = info
            k = (w + ': ' + f[0], line)
            out.pop(k, None)
            if f[0] not in changed:
                out[k], when[k] = f[1] if isinstance(f[1], (list, bool)) else f[-1], nr
                if k[0] in KEYS:
                    out[k] = f[1]
    lost, again = set(), set()
    for r in rec.get('read_again', []):
        if 'window' not in r or r.get('row') == 'table':
            continue
        w = r['tab'] if r['window'] == 'optional' else WINDOWS.get(r['window'], r['window'])
        at = lambda f: (w + ': ' + str(f), (r['no'] or 0) + 1 if r['window'] == '5tone' and str(f).startswith('Information') else r['row'])
        again |= {at(f) for f in r['same'] + r['other']}
        for f in r['other']:
            k = at(f)
            if k in out and k[0] not in KEYS:
                if f in r['texts']:
                    out[k] = r['texts'][f] or ''   # None: an empty box
                else:   # only a picture shows it
                    lost.add((k, json.dumps(out.pop(k))))
    for s in rec.get('steps', []):   # a line that was emptied: the window opens there with the values of a new line, which aren't in the file
        q = s.get('step') if isinstance(s, dict) else None
        if q and q[0] == 'edit' and q[1] != 'Channel':
            if q[-1] in ('delete', 'x'):
                for k in out:
                    if k[0].split(': ')[0] == q[1] and k[1] == q[2]:
                        out[k] = None
    edited = [nr for nr, s in enumerate(rec.get('steps', [])) if isinstance(s, dict) and s.get('step', [''])[0] in ('edit', 'far', 'menu')]
    for k, v in list(out.items()):
        if edited and max(edited) > when[k] and k not in again:   # its line was changed later and wasn't opened again
            lost.add((k, json.dumps(out.pop(k))))
        elif isinstance(v, list) and k[0] in DROP and k[1] == 1 or isinstance(v, list) and k[0].startswith('Channel: ') and k[0] in DROP:
            lead, l, kind, tail = DROP[k[0]]
            there, later = lists_then(rec, exports, when[k])(l, kind)
            if there is None:
                lost.add((k, json.dumps(out.pop(k))))
            elif len(lead) + len(there) + len(tail) == v[1]:
                out[k] = {'text': (lead + there + tail)[v[0]], **({} if later else {'choice': v[0]})}
            elif kind and not later and len(lead) + len(lists_then(rec, exports, when[k])(l, 'AD')[0]) + len(tail) == v[1]:
                # in `filled`, as long as nothing was imported, a Report Channel offers all channels: the record's number stands for the line of that longer list
                out[k] = {'text': (lead + lists_then(rec, exports, when[k])(l, 'AD')[0] + tail)[v[0]], 'all': True}
            elif later:
                lost.add((k, json.dumps(out.pop(k))))
    for r in rec.get('shown') or []:   # bundle notes, "The samples wanted2-*": the texts of the boxes after the file was opened again count, not what was chosen before the lists were edited
        w = r['tab'] if r['window'] == 'optional' else WINDOWS[r['window']]
        l = next((l for l, x in LISTS.items() if x == w and l in exports), None) if r['window'] != 'optional' else None
        there = l is None or str(r['row']) in {x[0] for x in exports[l][1:]}
        for f, v in r['fields'].items():   # a window of a line that doesn't exist opens with the values of a new one: the reader must not have that line
            k = (w + ': ' + f, r['row'])
            out[k] = {'text': v, 'shown': True} if there else None
            lost = {x for x in lost if x[0] != k}
    return out, lost


def tables(rec, exports):
    """what was typed into tables inside windows: 2Tone decode and Friend List (the other tables are in an export)"""
    cells, friends = {}, None
    for s in rec.get('steps', []):
        q = s.get('step') if isinstance(s, dict) else None
        if q and q[0] == 'cells' and q[1] == '2tone':
            for x, y, v in q[3]:   # columns by the header of the table, lines of 19 dots
                cells['2Tone decode: ' + {97: '1st Tone Frequency[Hz]', 180: '2nd Tone Frequency[Hz]', 295: 'Response', 480: 'Name'}[x], (y - 103) // 19 + 1] = v
        if q and q[0] == 'table' and q[1] == '2tone-decode':
            for line, col, _, v in s['cells']:
                k = ('2Tone decode: ' + {'first': '1st Tone Frequency[Hz]', 'second': '2nd Tone Frequency[Hz]', 'response': 'Response', 'name': 'Name'}[col], line)
                cells[k] = v
                if col == 'first' and not v:   # a line without its first tone isn't there any more
                    for f in {f for f, n in cells if n == line}:
                        cells[f, line] = None
        if q and q[0] == 'friend':   # the window shows them by name, and the numbers of those that were taken out count in that order
            there = {r[1]: r[exports['DigitalContactList'][0].index('Name')] for r in exports['DigitalContactList'][1:]} if 'DigitalContactList' in exports else {}
            friends = [x for k, x in enumerate(sorted((friends or []) + q[1], key=lambda x: there.get(x, ''))) if k not in q[2]]
    if friends is not None and 'DigitalContactList' in exports:   # a contact that was deleted, or never came in, can't be there
        friends = [x for x in friends if x in {r[1] for r in exports['DigitalContactList'][1:]}]
    return cells, friends if friends is None else sorted(friends)


def find(out, name, line):
    """value of a field in OUT.json; None if there is no such line"""
    if name in out['fields']:
        return out['fields'][name]
    for part in ('lists', 'tables'):
        for l in out[part].values():
            for r in l['lines']:
                if r['line'] == line and name in r.get('fields', {}):
                    return r['fields'][name]
    w, f = name.split(': ', 1)   # Contact is in the window of a channel, but the coverage table has it as a column of the export
    x = out['lists'].get(next((l for l, y in LISTS.items() if y == w), None))
    if x and f in x['header']:
        for r in x['lines']:
            if r['line'] == line:
                return r['export'][x['header'].index(f)]
    return None


def same(name, want, got, texts):
    """is this the value that came back?"""
    if isinstance(got, dict) and 'unknown' in got:
        return None
    if isinstance(want, bool):
        return got is want
    if isinstance(want, dict):   # a line of a list
        return (got['text'] == want['text'] and got['choice'] == want.get('choice', got['choice'])) if isinstance(got, dict) else got == want['text']   # a text: from the column of the export
    if isinstance(want, list):
        L = texts.get(name)
        t = L[want[0]] if L and len(L) == want[1] else None
        if isinstance(got, dict):
            return got['choice'] == want[0] and (t is None or got['text'] == t)
        return got == t if t is not None else None
    if isinstance(got, dict):
        return got['text'] == want
    if name == 'ARC4 Encryption Code: Encryption ID':
        want = want.rjust(10, '0')   # plan: a short key is filled up with zeros
    if name == 'Encryption Code: Encryption Key':
        want = want.rjust(4, '0')   # section 10 of the deviations, this field alone: four digits, zeros in front
    return got == want


def show(v):
    return json.dumps(v, ensure_ascii=False)


def compare(out, exports, facts, cells, friends, judge, texts):
    """-> (list of (field, expected, got)), counters: field -> set of values"""
    wrong, seen, unknown, over = [], collections.defaultdict(set), collections.Counter(), []
    for l, R in exports.items():
        x = out['lists'].get(l) or out['tables'].get(l)
        if x is None or len(R) < 2 and not (x['lines'] and 'export' in x['lines'][0]):
            if len(R) > 1:
                wrong.append((l, 'a list with %d lines' % (len(R) - 1), 'nothing'))
            continue
        got = [r['export'] for r in x['lines']]
        if len(got) != len(R) - 1:
            wrong.append((l + ': number of lines', len(R) - 1, len(got)))
        for a, b in zip(R[1:], got):
            if len(a) != len(b):
                wrong.append((l + ': number of columns', len(a), len(b)))
            for c, (v, g) in enumerate(zip(a, b)):
                k = '%s, column %d %s' % (l, c + 1, R[0][c] if c < len(R[0]) else '')
                if isinstance(g, dict):
                    unknown[k] += 1
                elif v != g:
                    wrong.append((k + ', line ' + a[0], v, g))
                else:
                    seen[k].add(v)
    for (name, line), v in list(facts.items()) + list(cells.items()):
        g = find(out, name, line)
        ok = same(name, v, g, texts) if g is not None else v is None
        if v is None:   # a line that was emptied
            v = 'no such line'
        if ok:
            seen[name].add(show(v['text'] if isinstance(v, dict) and 'shown' in v else v))
        elif ok is None:
            unknown[name] += 1
        elif judge.get(name) == 'export' and exports:
            over.append((name, line, show(v), show(g)))
        else:
            wrong.append(('%s, line %s' % (name, line), v, g))
    if friends is not None:
        g = sorted(str(r['fields']['Friend List: TG/DMR ID']) for r in out['lists']['Friend List']['lines'])
        if g == friends:
            seen['Friend List: TG/DMR ID'].update(friends)
        else:
            wrong.append(('Friend List', friends, g))
    return wrong, seen, unknown, over


def together(out):
    """(field, text of the export, value of the window) for every line: they have to go together"""
    got = set()
    for l, x in LAYOUT['lists'].items():
        cs = [(f['window'] + ': ' + f['field'], f['column'], f.get('same_words')) for f in x['fields'] if isinstance(f.get('column'), int)]
        for r in out['lists'][l]['lines']:
            for k, c, words in cs:
                v, t = r.get('fields', {}).get(k), r['export'][c]
                if isinstance(v, dict) and 'unknown' in v or isinstance(t, dict):
                    continue
                if isinstance(v, (dict, bool)):
                    got.add((k, t, show(v), words))
                elif v != t:   # a number with other decimals
                    a, b = (re.match(r'^-?[0-9.]+(?=$| [KM]Hz$)', s) for s in (v, t))
                    d = len((b.group() + '.').split('.')[1]) if b else 0
                    f = 1000 if t.endswith('KHz') else 1
                    got.add((k, 'number', 'as in the export' if a and b and abs(float(a.group()) * f - float(b.group())) <= 0.51 * 10**-d else '%s / %s' % (v, t), None))
    return got


def expected(root, st, name):
    d = os.path.join(root, st, 'exports', name)
    E = {f[:-4]: rows(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.upper().endswith('.CSV')} if os.path.isdir(d) else {}
    p = os.path.join(root, st, 'records', name + '.json')
    rec = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    facts, lost = entered(rec, E)
    return E, facts, lost, *tables(rec, E)


def unknowns(out):
    """every value that the reader gave as unknown, by the names that the layout uses in "unknown_when", with the reason"""
    got = collections.Counter()

    def put(name, v):
        if isinstance(v, dict) and 'unknown' in v:
            got[name, re.sub(r'\d+', 'N', v['unknown'])] += 1
    for k, v in out['fields'].items():
        put(k, v)
    for part in ('lists', 'tables'):
        for l, x in out[part].items():
            for r in x['lines'] + x.get('not_exported', []):
                for c, v in enumerate(r.get('export', [])):
                    put('%s, column "%s"' % (l, x['header'][c]), v)
                for k, v in r.get('fields', {}).items():
                    put(k, v)
    return got


def job(x):
    st, name = x
    out = reader.decode(LAYOUT, open(os.path.join(ROOT, st, 'samples', name + '.rdt'), 'rb').read())
    out = json.loads(json.dumps(out))
    E, facts, lost, cells, friends = expected(ROOT, st, name)
    return st, name, *compare(out, E, facts, cells, friends, JUDGE, TEXTS), lost, len(E), len(facts), sum(isinstance(v, dict) and 'shown' in v for v in facts.values()), collections.Counter(k[0] for k, v in facts.items() if isinstance(v, dict) and v.get('all')), out['notes'], together(out), seen_in_pictures(name, out) if st == 'main' else [], unknowns(out)


def start(root, layout):
    global ROOT, LAYOUT, JUDGE, TEXTS, NEW
    ROOT, LAYOUT = root, json.load(open(layout, encoding='utf-8'))
    TEXTS, NEW = survey(root)
    every = LAYOUT['fields'] + [f for part in ('lists', 'tables') for l in LAYOUT[part].values() for f in l.get('fields', [])]
    JUDGE = {f['window'] + ': ' + f['field']: f['judge'] for f in every}


# ---------------------------------------------------------------- the comparison itself, and damaged files

def altered(E, facts, out, rnd):
    """expected tables with one thing changed: (kind, what, exports, facts)"""
    def cell(l, c, line, new):
        X = copy.deepcopy(E)
        k = next(k for k, r in enumerate(X[l]) if k and r[0] == line)
        X[l][k][c] = new
        return X
    H = E['Channel'][0]
    ch = E['Channel'][1]
    yield 'text', 'a letter of a channel name', cell('Channel', 1, ch[0], ch[1] + 'x'), facts
    yield 'text', 'a space behind a channel name', cell('Channel', 1, ch[0], ch[1] + ' '), facts
    yield 'text', 'a capital letter of a channel name', cell('Channel', 1, ch[0], ch[1].swapcase()), facts
    yield 'number', 'a receive frequency', cell('Channel', 2, ch[0], ch[2][:-1] + '1'), facts
    yield 'choice', 'a transmit power', cell('Channel', H.index('Transmit Power'), ch[0], 'Mid' if ch[H.index('Transmit Power')] != 'Mid' else 'Low'), facts
    yield 'reference', 'the contact of a channel', cell('Channel', H.index('Contact'), ch[0], E['ContactTalkGroups'][-1][2] + '?'), facts
    for z in E['Zone'][1:2]:
        yield 'reference', 'a member of a zone too many', cell('Zone', 2, z[0], z[2] + '|' + z[2].split('|')[0]), facts
        yield 'reference', 'a member of a zone missing', cell('Zone', 2, z[0], '|'.join(z[2].split('|')[:-1])), facts
    X = copy.deepcopy(E)
    X['Channel'][-3][0] = str(int(X['Channel'][-3][0]) + 1)
    yield 'position', 'the place of a channel', X, facts
    for l in (l for l in ('Channel', 'ScanList', 'FM') if len(E[l]) > 1):
        X = copy.deepcopy(E)
        del X[l][-1]
        yield 'number of records', 'one line fewer in ' + l, X, facts
        X = copy.deepcopy(E)
        X[l].append([str(int(X[l][-1][0]) + 1)] + X[l][-1][1:])
        yield 'number of records', 'one line more in ' + l, X, facts
    for kind, t in (('tick in a window', bool), ('choice in a window', list), ('line of a list in a window', dict), ('text or number in a window', str)):
        some = [k for k, v in facts.items() if isinstance(v, t) and JUDGE.get(k[0]) != 'export' and same(k[0], v, find(out, *k), TEXTS)]
        for k in rnd.sample(sorted(some), min(5, len(some))):
            f = dict(facts)
            f[k] = (not f[k]) if t is bool else [(f[k][0] + 1) % f[k][1], f[k][1]] if t is list else {'text': f[k]['text'] + '1'} if t is dict else f[k] + '1'
            yield kind, '%s, line %s' % k, E, f


class Traced(reader.Reader):
    """the reader, and where every part of the file stands"""
    trace = None

    def parts(self, nodes, p, out, last=None):
        for nd in nodes:
            q = super().parts([nd], p, out, last)
            self.trace.append((p, q, nd['id'], out))
            if nd['t'] == 'list':
                last = out[nd['id']]
            p = q
        return p


def named(name, data, at, new):
    """does the written format say that this byte carries no value here? (part "no_value" of the layout; and codes that mean the same)"""
    if name not in TRACE:
        T = Traced(LAYOUT, data, {})
        T.trace, tree = [], {}
        T.parts(LAYOUT['structure'], 0, tree)
        TRACE[name] = T.trace, tree
    trace, tree = TRACE[name]
    p, q, node, rec = min((x for x in trace if x[0] <= at < x[1]), key=lambda x: x[1] - x[0])
    byte = at - p
    for x in LAYOUT['no_value']:
        if x['at'][0] != node or not x['at'][1] <= byte < x['at'][1] + x['bytes']:
            continue
        if 'only_if_line' in x:
            l = LAYOUT['lists'][x['list']]
            k = next(i for i, r in enumerate(tree[l['behind']['node']], 1) if r is rec)
            nd = next(y for y in LAYOUT['structure'] if y['id'] == l['node'])['item'][0]
            if k not in {int.from_bytes(r[nd['id']][nd['place'].get('at', 0):nd['place'].get('at', 0) + nd['place']['w']], 'little') + 1 - nd['place']['first'] for r in tree[l['node']]}:
                return 'an entry whose line isn\'t there'
            continue
        if 'rounded_to' in x:
            return 'digits below those that the CPS shows'
        if not any(all((rec[c['at'][0]] if c['at'][0] in rec else tree[c['at'][0]])[c['at'][1]] & c['mask'] in c['codes'] for c in cs) for cs in x['used_only_if']):
            return 'without a value because of another setting'
    old = {str(data[at]), str(new)}
    for part in [LAYOUT['fields']] + [y for l in LAYOUT['lists'].values() for y in (l.get('columns', []), l['fields'])]:
        for f in part:
            e = f['enc']
            if e and e.get('at') == [node, byte]:
                if old & set(e.get('untouched', {})) or e['as'] == 'table' and old <= set(e['codes']) and len({e['codes'][c] for c in old}) == 1:
                    return 'two codes for the same value'
    return None


TRACE = {}
GOOD = {}


def damaged(x):
    """one byte changed: what does the reader say?"""
    name, at, new = x
    data = open(os.path.join(ROOT, 'main', 'samples', name + '.rdt'), 'rb').read()
    if name not in GOOD:
        GOOD[name] = reader.decode(LAYOUT, data)
    good = GOOD[name]
    try:
        bad = reader.decode(LAYOUT, data[:at] + bytes([new]) + data[at + 1:])
    except reader.Refused as e:
        return name, at, new, 'refused', str(e)
    for k in ('file', 'fields', 'lists', 'tables'):
        if bad[k] != good[k]:
            return name, at, new, 'another value', k
    if bad != good:
        return name, at, new, 'a place without known meaning', str([x for x in bad['notes'] if x not in good['notes']] or bad['unexplained'])
    why = named(name, data, at, new)
    return name, at, new, 'named as ' + why if why else 'NOT NOTICED', ''


def cut(x):
    name, data = x
    try:
        reader.decode(LAYOUT, data)
        return name, 'READ'
    except reader.Refused as e:
        return name, 'refused: ' + str(e)


def main(argv):
    if len(argv) not in (3, 4):
        print(__doc__, file=sys.stderr)
        return 2
    root, layout = argv[1], argv[2]
    parts = argv[3] if len(argv) == 4 else '1234567'
    start(root, layout)
    bad = False
    print('SPDX-License-Identifier: MIT\nCopyright (c) 2026 The RadioFoundry Authors\n')
    print('Selftest of the reader anytone-rdt-d578uv-decode.py on the open samples. Made by anytone-rdt-d578uv-selftest.py; two runs write the same.\n')
    every_file = [(s, f[:-4]) for s in SETS for f in sorted(os.listdir(os.path.join(root, s, 'samples')))]
    jobs, both = every_file if '1' in parts else [], set()
    total, values = collections.defaultdict(collections.Counter), collections.defaultdict(set)
    wrong, over, unknown, lost, notes = collections.defaultdict(list), collections.defaultdict(list), collections.Counter(), collections.Counter(), []
    with Pool(os.cpu_count(), start, (root, layout)) as pool:
        pictures, said, names = [], collections.Counter(), collections.Counter()
        for st, name, w, seen, u, o, lo, ne, nf, ns, na, no, pairs, pics, un in pool.imap(job, jobs, chunksize=16):
            total[st].update(files=1, exports=ne, entries=nf, shown=ns, **{'with exports': ne > 0})
            for a, b, c in w:
                wrong[a.split(', line')[0]].append((st, name, a, b, c))
            for a, line, b, c in o:
                over[a].append((name, line, b, c))
            unknown.update(u)
            names.update(na)
            lost.update(k[0] for k, _ in lo)
            notes += [(st, name, x) for x in no]
            both |= pairs
            pictures += pics
            said.update(un)
            for k, v in seen.items():
                values[k] |= v
        print('1. Files read and compared\n')
        for st, c in total.items():
            print('   %-17s %s: %d files, all read; %d of them with exports (%d lists); %d entries in windows compared%s' % (st, SETS[st], c['files'], c['with exports'], c['exports'], c['entries'], ', %d of them as the text that a box showed when the file was open again' % c['shown'] if c['shown'] else ''))
        print('\n2. Values that differ\n')
        n = 0
        for k, x in sorted(wrong.items()):
            why = EXPLAINED.get(k)
            n += len(x)
            bad |= not why
            print('   %s: %d. %s' % (k, len(x), why or 'NOT EXPLAINED'))
            for st, name, a, b, c in x[:10]:
                print('      %s/%s: %s: came back %s, the reader says %s' % (st, name, a, show(b), show(c)))
        print('   %d in all' % n)
        print('\n   Entries in windows that the export of the same sample contradicts. The export counts, and the reader agrees with it in every one of them (the exports are compared above):')
        for k, x in sorted(over.items()):
            print('   %s: %d, for example %s, line %s: window %s, reader %s' % (k, len(x), *x[0]))
        print('\n   Notes of the reader about unexpected bytes: %d' % len(notes))
        print('   Fields that both a window and an export show: %d different pairs of window value and export text.' % len(both))
        for key in ('export', 'window'):
            by = collections.defaultdict(set)
            for k, t_, v, words in both:
                if t_ != 'number' and (key == 'export' or words is not False):   # a window can show less than the export: CTCSS, not the tone
                    by[(k, t_) if key == 'export' else (k, v)].add(v if key == 'export' else t_)
            odd = {k: v for k, v in by.items() if len(v) > 1}
            print('      %s with two values of the %s: %d %s' % (key, 'window' if key == 'export' else 'export', len(odd), sorted(map(str, odd.items()))[:5] if odd else ''))
            bad |= bool(odd)
        odd = sorted(x for x in both if x[1] == 'number' and x[2] != 'as in the export')
        print('      numbers that differ by more than their last decimal: %d %s' % (len(odd), odd[:5] if odd else ''))
        bad |= bool(odd)
        print('\n3. Not compared\n')
        print('   Fields for which the reader said "unknown" or gave a text where the record has only the number of a choice (then the export is what is compared):')
        for k, x in sorted(unknown.items()):
            print('   %s: %d' % (k, x))
        print('   Entries that came back otherwise and that only a picture shows (left out here): ' + ', '.join('%s: %d' % x for x in sorted(lost.items())))
        print('   Entries compared by the name of the line, not by the number of the choice, because the CPS offered all channels there and not only the digital ones (the file doesn\'t tell which): ' + (', '.join('%s: %d' % x for x in sorted(names.items())) or 'none'))
        never = sorted(k for k in JUDGE if k not in values)
        cols = {}
        for part in ('lists', 'tables'):
            for l, x in LAYOUT[part].items():
                for f in x.get('fields', []):
                    c = f.get('column')
                    if isinstance(c, int):
                        name = x['columns'][c]['name']
                        cols[f['window'] + ': ' + f['field']] = '%s, column %d %s' % (l, c + 1, name)
        print('   Fields never compared by an entry in a window: ' + '; '.join('%s%s' % (k, ' (its column of the export is: %d values)' % len(values[cols[k]]) if cols.get(k) in values else ' (NOT COMPARED AT ALL)') for k in never))
        named = {n for n, _ in LAYOUT['unknown_when']}
        print('   What the reader gave as "unknown" in all files, compared or not:')
        for (k, why), n in sorted(said.items()):
            print('   %s: %d, %s%s' % (k, n, why, '' if k in named else ' - NOT NAMED IN THE LAYOUT'))
        bad |= any(k not in named for k, _ in said)
        odd = [x for x in pictures if x[3] != x[4] and not (isinstance(x[4], dict) and 'unknown' in x[4])]
        print('   Values read by eye from %d pictures (table PICTURES in this script): %d, of which the reader gives another one for %d; it says "unknown" for %s' % (len({x[2] for x in pictures}), len(pictures), len(odd), ', '.join('%s: %d' % x for x in sorted(collections.Counter(x[0] for x in pictures if isinstance(x[4], dict)).items())) or 'none'))
        for x in odd:
            print('      %s, line %s, %s: the box shows %s, the reader says %s' % (*x[:3], show(x[3]), show(x[4])))
        bad |= bool(odd)
        print('\n4. A new codeplug and what the survey says about it ("New: ...")\n')
        out = reader.decode(LAYOUT, open(os.path.join(root, 'main', 'samples', 'baseline-new.rdt'), 'rb').read())
        ok, odd = 0, []
        for k, t in sorted(NEW.items()):
            if k in out['fields']:
                v = out['fields'][k]
                g = v['text'] if isinstance(v, dict) and 'text' in v else ('ticked' if v else 'not ticked') if isinstance(v, bool) else v
                if g == t or g is False and t in ('off', 'Off') or t == 'empty' and g == '':
                    ok += 1
                else:
                    odd.append((k, t, g))
        print('   %d fields as the survey says; %d otherwise:' % (ok, len(odd)))
        for x in odd:
            print('   %s: survey %s, reader %s' % (x[0], show(x[1]), show(x[2])))
        print('\n5. Different values compared, for every column of an export and every field of a window\n')
        for k, v in sorted(values.items()):
            print('   %6d  %s' % (len(v), k))
        print('\n   %d in all, %d of them with fewer than two different values' % (len(values), sum(len(v) < 2 for v in values.values())))

        print('\n6. The comparison has to fail when the expected table is wrong\n')
        rnd = random.Random(1)
        kinds = collections.defaultdict(lambda: [0, 0])
        for name in () if '6' not in parts else ('column-all-1', 'sweep-windows-001', 'sweep-windows-014', 'wanted-08-a', 'wanted-08-commercial-8', 'cell-5tone-information-16', 'single-alarm-Receive_Alarm-b', 'single-5tone-Side_Tone-b'):
            if not os.path.exists(os.path.join(root, 'main', 'samples', name + '.rdt')):
                continue
            E, facts, _, cells, friends = expected(root, 'main', name)
            out = json.loads(json.dumps(reader.decode(LAYOUT, open(os.path.join(root, 'main', 'samples', name + '.rdt'), 'rb').read())))
            if compare(out, E, facts, cells, friends, JUDGE, TEXTS)[0]:
                print('   %s: the right table fails' % name)
                bad = True
            for kind, what, X, f in altered(E, facts, out, rnd):
                hit = bool(compare(out, X, f, cells, friends, JUDGE, TEXTS)[0])
                kinds[kind][0 if hit else 1] += 1
                if not hit:
                    print('   NOT NOTICED: %s, %s, %s' % (name, kind, what))
                    bad = True
            for other in ('sweep-windows-002', 'column-all-2', 'records-Zone-gaps'):
                if other != name and os.path.exists(os.path.join(root, 'main', 'samples', other + '.rdt')):
                    X = expected(root, 'main', other)
                    hit = bool(compare(out, X[0], X[1], X[3], X[4], JUDGE, TEXTS)[0])
                    kinds['table of another sample'][0 if hit else 1] += 1
                    bad |= not hit
        for k, (a, b) in kinds.items():
            print('   %s: %d noticed, %d not noticed' % (k, a, b))

        print('\n7. Damaged files\n')
        pick = random.Random(2)
        some = ['baseline-filled', next(n for s, n in every_file if s == 'main' and n.startswith('column-all'))] if '7' in parts else []
        for name in some:
            data = open(os.path.join(root, 'main', 'samples', name + '.rdt'), 'rb').read()
            cuts = [('empty', b''), ('one byte more', data + b'\0'), ('its last byte twice', data + data[-1:]), ('two files one behind the other', data + data)] + [('cut to %d bytes' % k, data[:k]) for k in sorted(pick.sample(range(1, len(data)), 200)) + [len(data) - 1]]
            r = pool.map(cut, cuts, chunksize=8)
            print('   %s: empty, extended (3) or cut off (201): %d copies, %d refused' % (name, len(r), sum(x.startswith('refused') for _, x in r)))
            bad |= any(not x.startswith('refused') for _, x in r)
            for n2, x in r[:4]:
                print('      %s: %s' % (n2, x))
            tries = []
            for k in range(200):
                at = pick.randrange(len(data))
                tries.append((name, at, pick.choice([c for c in range(256) if c != data[at]])))
            every = [(name, at, data[at] ^ (1 << (at * 5 + at // 8) % 8)) for at in range(len(data))] if len(data) < 30000 else []
            for what, T in (('200 copies with one byte at a random place changed to a random other value', tries), ('one copy for every byte of the file, one bit changed', every))[:2 if every else 1]:
                r = pool.map(damaged, T, chunksize=64)
                c = collections.Counter(x[3] for x in r)
                print('   %s, %s: %s' % (name, what, ', '.join('%s %d (%.1f %%)' % (k, v, 100 * v / len(T)) for k, v in c.most_common())))
                for x in [x for x in r if x[3] == 'NOT NOTICED'][:12]:
                    print('      NOT NOTICED: byte %d, %02x' % x[1:3])
                    bad = True
        with tempfile.TemporaryDirectory() as d:
            good, res = os.path.join(root, 'main', 'samples', 'baseline-filled.rdt'), os.path.join(d, 'out.json')
            half = os.path.join(d, 'half.rdt')
            open(half, 'wb').write(open(good, 'rb').read()[:9000])
            run = lambda *a: subprocess.run([sys.executable, '-I', os.path.join(HERE, 'anytone-rdt-d578uv-decode.py'), *a], capture_output=True, text=True).returncode
            codes = [run(layout, half, res), os.path.exists(res), run(layout, os.path.join(d, 'none'), res), run(layout), run(layout, good, res), os.path.exists(res)]
        print('   On the command line: half a file gives exit code %d and %s OUT.json; a file that isn\'t there %d; a wrong call %d; a good file %d' % (codes[0], 'an' if codes[1] else 'no', codes[2], codes[3], codes[4]))
        bad |= codes != [1, False, 2, 2, 0, True]
    print('\nResult: ' + ('NOT PASSED' if bad else 'passed'))
    return 1 if bad else 0


# differences that something in the samples explains: none are left
EXPLAINED = {}


if __name__ == '__main__':
    sys.exit(main(sys.argv))
