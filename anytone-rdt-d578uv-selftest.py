#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Decodes every open sample of every build and compares it with what came back from the CPS; then tests the comparison itself, and the reader with damaged files.

    python3 anytone-rdt-d578uv-selftest.py /bundle LAYOUT.json > anytone-rdt-d578uv-selftest.txt

A third argument chooses parts, for example 1 (compare), 67 (the comparison itself, damaged files), 8 (pictures) or 9 (numbers that are rounded); without it all are done.

It reads the records and exports in its own way and shares no code with anytone-rdt-d578uv-analyse.py. The reader is anytone-rdt-d578uv-decode.py beside this file, used through its function decode(), and through its command line in the last part.
What counts (plan and bundle notes): the export; where there is none, the window that was opened again (`read_again`, or the texts of its boxes in `shown`); for the three keys the text that was typed. Exact text, nothing trimmed. Where the text of a record and the picture of the same box don't agree, the picture counts: it is the window itself.
Part 8 reads the pictures of all windows and tables that were opened again, without any of the reader's words: it compares drawings, not letters. The same drawing has to go with the same text, an empty box with an empty text, a tick with a tick, and the width and the ink of a drawing with the sums of those of its letters, which it learns from all of them.
A picture is set aside for a field only by the sign of the deviations, section 18: the record of the window names the field under `same`, it has no entry in `texts`, the last step that set it for this line doesn't name it under `changed`, and the picture before OK of that step shows another value. Then the value of the picture before OK is expected. The sign is looked up for every field of every window that was opened again, and without the reader; part 8 lists what it sets aside.
The open samples are those in main, second, control, opened-by-*, and in the same folders under first-set: random-* and edited-*, which were held back once and have values in all windows.
Exit code 0: no difference that isn't listed as explained, and all tests of the comparison passed; 1 otherwise.
"""
import sys, os, re, json, copy, zlib, random, hashlib, tempfile, itertools, subprocess, collections, importlib.util
from fractions import Fraction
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

for _k, _line in [(('wanted-16-every-second', 12), 11)] + [(('wanted-16-' + n, k), k - 1) for n, ks in (('half', (6, 12, 15)), ('less', (3, 6, 9, 12, 15)), ('one', (3, 6, 9, 12, 15))) for k in ks]:   # Msg Group: the box is empty; the record has the text of the box Information ID there
    PICTURES[_k] = ('5Tone Setting', _line, {'Information Function Option': 'Msg Group', 'Information Function Name': ''})
IN_EVERY_BUILD = {('random-03', 77): 1, ('random-07', 77): 1, ('random-23', 77): 1}   # the same samples with the same pictures in all three builds
for _k, _line in IN_EVERY_BUILD.items():
    PICTURES[_k] = ('5Tone Setting', {'random-03': 8}.get(_k[0], _line), {'Information Function Option': 'Msg Group', 'Information Function Name': ''})
PICTURES['wanted-18-c', 0] = ('Digital Contact List 1', 3, {'Call Alert': 'Online Reminder'})
for _k in (('wanted-08-alias', 83), ('wanted-08-b', 82)):   # so in the picture; the record has the word that was looked for in the drop-down, in the spelling of the survey
    PICTURES[_k][2]['Analog Emergency Alarm'] = 'Transpond+Backgound'


def pictures_count(name, facts, main=True):
    """where a record has another text than its picture, the picture counts: [(field, line, record, picture)]"""
    got = []
    for (n, k), (w, line, boxes_) in PICTURES.items():
        if n == name and (main or (n, k) in IN_EVERY_BUILD):
            for f, t in boxes_.items():
                have = facts.get((w + ': ' + f, line))
                if isinstance(have, str) and have != t:
                    got.append((w + ': ' + f, line, '%s-%d.png' % (n, k), have, t))
                    facts[w + ': ' + f, line] = t
    return got


def seen_in_pictures(name, out, main=True):
    """(field, line, picture, box, reader) for the values above"""
    got = []
    for (n, k), (w, line, boxes) in PICTURES.items():
        if n == name and (main or (n, k) in IN_EVERY_BUILD):
            for f, t in boxes.items():
                g = find(out, w + ': ' + f, line)
                got.append((w + ': ' + f, line, '%s-%d.png' % (n, k), t, g['text'] if isinstance(g, dict) and 'text' in g else g))
    return got


# Words that the survey writes in another way than the box (pictures sweep-windows-003-16, sweep-windows-002-16; whole numbers that it leaves out in a row are found by part 8)
IN_THE_BOX = {('Alarm Setting: Analog Emergency Alarm', 'Transpond+Background'): 'Transpond+Backgound', ('Alarm Setting: Digital Emergency Alarm', 'Transpond+Background'): 'Transpond+Backgound'}


FIRST_SET = 'first-set'   # deviations, section 17: 36 samples of the main build (random-*, edited-*) and 12 each of the two others that were held back once and are open now, in folders of their own


def where_is(root, st, kind, name=''):
    """a file of a sample: in the folder of its build, or of its build in the first set"""
    p = os.path.join(root, st, kind, name)
    return p if os.path.exists(p) else os.path.join(root, FIRST_SET, st, kind, name)


def names_of(root, st, kind):
    """all names in the folder of the build and in that of the first set"""
    return sorted({x for d in (os.path.join(root, st, kind), os.path.join(root, FIRST_SET, st, kind)) if os.path.isdir(d) for x in os.listdir(d)})


def in_first(root, st, name):
    return not os.path.exists(os.path.join(root, st, 'samples', name + '.rdt'))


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
                texts[name] = [IN_THE_BOX.get((name, t), t) for t in out]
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
    for k in out:   # an edit moved or emptied the line: the export doesn't have it, and the window opens there with the values of a new line
        l = next((l for l, x in LISTS.items() if x == k[0].split(': ')[0] and l in exports), None)
        if l and str(k[1]) not in {x[0] for x in exports[l][1:]}:
            out[k] = None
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


ROWS = {'GPS Roaming: Zone': ('Zone', 1)}   # source: the pictures of this window and its records: the drop-down offers the zones and one empty choice, and where they are more than 8, the record counts the 8 rows that it shows


def a_row(name, v, g, out):
    """the record has the number of a visible row of a longer list: does the choice of the reader fit it? The line itself is compared by the export and by the picture"""
    if name not in ROWS or not isinstance(v, list) or not isinstance(g, dict) or g.get('choice') is None:
        return False
    all_ = len(out['lists'][ROWS[name][0]]['lines']) + ROWS[name][1]
    return v[1] == 8 < all_ and 0 <= g['choice'] - v[0] <= all_ - v[1]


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
        if not ok and a_row(name, v, g, out):
            ok = True
            seen['(number of a row of the drop-down) ' + name].add(show(v))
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


def columns_named(out):
    """(field, does the layout say that the export has the same words?, has it?, example) for every field with a column of an export"""
    got = {}
    single = [(f, out['fields'], out['tables']['APRS'], out['tables']['APRS']['lines'][0]) for f in LAYOUT['fields'] if f.get('column')]
    for f, values, x, r in single + [(f, r.get('fields', {}), out[part][l], r) for part in ('lists', 'tables') for l, y in LAYOUT[part].items() for f in y.get('fields', []) if isinstance(f.get('column'), int) or f.get('columns') for r in out[part][l]['lines']]:
        k = f['window'] + ': ' + f['field']
        v = values.get(k)
        if v is None or isinstance(v, bool) or isinstance(v, dict) and 'unknown' in v or 'export' not in r:
            continue
        cells = [r['export'][f['column']]] if isinstance(f.get('column'), int) else [r['export'][x['header'].index(c)] for c in f.get('columns') or [f['column']]]
        t = v['text'] if isinstance(v, dict) else v
        key = k, f.get('same_words', True), [t] == cells
        if key not in got:
            got[key] = '%s: `fields` has %s, the export %s' % (k, show(t), ', '.join(map(show, cells)))
    return got


def range_shown(root, st, name, out):
    """the title of the main window has the range of the frequency mode; its line breaks count"""
    p = where_is(root, st, 'records', name + '.json')
    title = (json.load(open(p, encoding='utf-8')).get('title') or [''])[-1] if os.path.exists(p) else ''
    m = re.match(r'[^\[]*\[[^:\]]*:([^\]]*)\]', title)
    have = out['file']['frequency_mode']
    return [] if not m else [(have['code'], m.group(1), have['range'])]


def expected(root, st, name):
    d = where_is(root, st, 'exports', name)
    E = {f[:-4]: rows(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.upper().endswith('.CSV')} if os.path.isdir(d) else {}
    p = where_is(root, st, 'records', name + '.json')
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
    out = reader.decode(LAYOUT, open(where_is(ROOT, st, 'samples', name + '.rdt'), 'rb').read())
    out = json.loads(json.dumps(out))
    E, facts, lost, cells, friends = expected(ROOT, st, name)
    other = pictures_count(name, facts, st == 'main') if st in ('main', 'second', 'control') else []
    seen = {True: {}, False: {}, 'names': set(), 'all': set()}
    lines_without_record(st, name, out, seen)
    return (other, columns_named(out), range_shown(ROOT, st, name, out), seen), st, name, *compare(out, E, facts, cells, friends, JUDGE, TEXTS), lost, len(E), len(facts), sum(isinstance(v, dict) and 'shown' in v for v in facts.values()), collections.Counter(k[0] for k, v in facts.items() if isinstance(v, dict) and v.get('all')), out['notes'], together(out), seen_in_pictures(name, out, st == 'main') if st in ('main', 'second', 'control') else [], unknowns(out)


def start(root, layout):
    global ROOT, LAYOUT, JUDGE, TEXTS, NEW
    ROOT, LAYOUT = root, json.load(open(layout, encoding='utf-8'))
    TEXTS, NEW = survey(root)
    every = LAYOUT['fields'] + [f for part in ('lists', 'tables') for l in LAYOUT[part].values() for f in l.get('fields', [])]
    JUDGE = {f['window'] + ': ' + f['field']: f['judge'] for f in every}


# ---------------------------------------------------------------- what the pictures show

def _at(head, text):
    """'93: 36 Scan | 60 Name || t117: ...' -> heading, {'93,36': 'Scan' ...}"""
    out = {}
    for col in text.split(' || ') if text else ():
        x, rest = col.split(': ', 1)
        for one in rest.split(' | '):
            y, f = one.split(' ', 1)
            out['%s,%s' % (x, y)] = f
    return head, out


# Where the boxes are in the pictures of the windows (read off the pictures; "t": a tick): (window, tab) of the records -> heading -> left edge: upper edge and field. The keys that open with an empty box, and the letters of the power-on display, aren't in it.
PLACES = {
    ('2tone', ''): _at('2Tone Setting', '247: 78 1st Tone Duration[s] | 110 2nd Tone Duration[s] | 142 Long Tone Duration[s] | 174 Gap Time[ms] | 206 Auto Reset Time[s] || t144: 260 Side Tone'),
    ('5tone', ''): _at('5Tone Setting', '50: 649 BOT Standard || 146: 649 BOT Time Of Tone[ms] || 162: 609 BOT Encode ID || 210: 65 Self ID | 89 Decode Standard | 113 Decoding Response | 137 Time Of Decode Tone[ms] | 161 Decode Time[ms] | 249 Pretime[ms] | 273 Auto Reset Time[s] | 297 Time-Lapse After Encode[ms] | 321 PTT ID Pause Time[s] || 410: 649 EOT Standard || 498: 249 First Tone Length[ms] | 273 Stop Code | 297 Stop Time Length[ms] | 321 First Tone Length After Stop[ms] || 506: 649 EOT Time Of Tone[ms] || 522: 609 EOT Encode ID || 546: 113 Information Function Option | 137 Information Decoding Response | 161 Information ID | 185 Information Function Name || t131: 208 Disp AnyId || t211: 187 5TONE Dec Units 1 || t227: 187 5TONE Dec Units 2 || t243: 187 5TONE Dec Units 3 || t259: 187 5TONE Dec Units 4 || t275: 187 5TONE Dec Units 5 || t291: 187 5TONE Dec Units 6 || t307: 187 5TONE Dec Units 7 || t627: 287 Side Tone'),
    ('aes', ''): _at('AES Encryption Code', '109: 47 Encryption Id'),
    ('alarm', ''): _at('Alarm Setting', '189: 60 Analog Emergency Alarm | 84 Analog ENI Type Select | 108 Analog Emergency ID | 132 Analog Alarm Time[s] | 156 Analog Duration of TX[s] | 180 Analog Duration of RX[s] | 204 Analog Emergency ENI Send Select | 228 Analog Emergency Channel | 252 Analog Emergency Cycle | 340 Work Alone Response Time | 364 Work Alone Warning Time | 388 Work Alone Response || 597: 60 Digital Emergency Alarm | 84 Digital Alarm Time[s] | 108 Digital Duration of TX[s] | 132 Digital Duration of RX[s] | 156 Digital Emergency ENI Send Select | 180 Digital Emergency Channel | 204 Digital Emergency Cycle | 228 Digital TG/DMR ID | 252 Digital Call Type || t478: 282 Receive Alarm'),
    ('alias', ''): _at('Talk Alias Settings', '181: 84 Alias Display Priority | 108 Alias Data Format'),
    ('am', ''): _at('AM Air', '93: 36 Frequency[MHz] | 60 Scan | 84 Name'),
    ('aprs', ''): _at('APRS', '197: 44 Manual TX Interval[s] | 68 APRS Auto TX Interval[s] | 92 Support For Roaming | 116 Fixed Location Beacon | 140 Aprs Alt Data unit | 164 AprsDisTime | 428 APRS TX Tone | 452 TOCALL | 476 TOCALL SSID | 500 Your Call Sign | 524 Your SSID | 548 APRS Symbol Table | 572 APRS Map Icon | 596 Digipeater Path | 623 Enter Your Sending Text || 205: 244 Latitude | 268 North or South | 308 Longitude | 332 East or West Hemisphere || 261: 140 Aprs Alt Data || 445: 68 Report Channel 1 | 92 Report Channel 2 | 116 Report Channel 3 | 140 Report Channel 4 | 164 Report Channel 5 | 188 Report Channel 6 | 212 Report Channel 7 | 236 Report Channel 8 || 501: 316 Transmission Frequency1[MHz] | 340 Transmission Frequency4[MHz] | 364 Transmission Frequency7[MHz] | 452 Transmit Delay[ms] | 476 Send Sub Tone | 500 CTCSS | 524 DCS | 548 Prewave Time[ms] | 572 Transmit Power || 557: 620 Ana AprsTx || 581: 68 Report Slot 1 | 92 Report Slot 2 | 116 Report Slot 3 | 140 Report Slot 4 | 164 Report Slot 5 | 188 Report Slot 6 | 212 Report Slot 7 | 236 Report Slot 8 || 645: 260 Repeater Activation Delay[ms] || 717: 68 APRS TG 1 | 92 APRS TG 2 | 116 APRS TG 3 | 140 APRS TG 4 | 164 APRS TG 5 | 188 APRS TG 6 | 212 APRS TG 7 | 236 APRS TG 8 || 757: 316 Transmission Frequency2[MHz] | 340 Transmission Frequency5[MHz] | 364 Transmission Frequency8[MHz] || 829: 68 Call Type 1 | 92 Call Type 2 | 116 Call Type 3 | 140 Call Type 4 | 164 Call Type 5 | 188 Call Type 6 | 212 Call Type 7 | 236 Call Type 8 || 973: 364 PASS ALL || 1005: 316 Transmission Frequency3[MHz] | 340 Transmission Frequency6[MHz] || t957: 434 POSITION | 458 MIC-E | 482 OBJECT | 506 ITEM | 530 MESSAGE | 554 WX REPORT | 578 NMEA REPORT | 602 STATUS REPORT | 626 OTHER'),
    ('arc4', ''): _at('ARC4 Encryption Code', '114: 73 No.'),
    ('book', ''): _at('Analog Address Book', '93: 52 Number | 76 Name'),
    ('channel', ''): _at('Channel', '157: 36 Channel Name || 165: 76 Receive Frequency | 100 Transmit Frequency | 124 Correct Frequency[Hz] | 156 Channel Type | 180 Transmit Power | 204 Band Width | 228 Busy Lock/TX Permit | 252 Scan List | 276 APRS Report Type | 300 Analog APRS PTT Mode | 324 Digital APRS PTT Mode | 348 Digital APRS Report Channel | 396 DMR MODE | 420 Analog APRS Report Freq | 516 CTCSS/DCS Decode | 540 CTCSS/DCS Encode | 564 Squelch Mode | 588 Optional Signal | 612 DTMF ID | 636 2Tone ID | 660 5Tone ID | 684 PTT ID || 181: 372 Exclude Channel From Roaming || 309: 516 Decode Tone | 540 Encode Tone || 453: 156 Radio ID | 180 Color Code | 204 Slot | 228 Receive Group List | 252 Digital Encryption | 276 Extend Encryption Type | 300 ARC4 Encryption Code | 324 AES Digital Encryption | 348 Random key | 377 Multiple key | 404 TX Interrupt | 428 SMS Forbid || 501: 636 R5toneBot | 660 R5ToneEot || 509: 516 Scrambler Set | 540 Custom Scrambler || 541: 588 2TONE Decode | 612 Custom CTCSS || t318: 458 Send Talker Alias | 482 TDMA Adaptive || t326: 78 PTT Prohibit | 102 APRS RX || t430: 458 Call Confirmation | 482 SMS Confirmation || t438: 78 Talk Around(Simplex) | 102 Work Alone || t462: 570 Compander || t526: 102 DataACK Disable || t542: 570 Reverse || t550: 458 Ranging | 482 BT Hands Free || t574: 78 Auto Scan'),
    ('code', ''): _at('Encryption Code', '117: 52 Encryption Id'),
    ('contact', ''): _at('Contact/Talk Groups', '141: 52 Name | 76 Call Type | 100 TG/DMR ID | 124 Call Alert'),
    ('digital', ''): _at('Digital Contact List 1', '141: 52 Name | 76 Call Type | 100 TG/DMR ID | 124 Call Alert | 204 City | 228 Repeater Number | 252 State/Prov | 276 Country | 300 Remarks'),
    ('dtmf', ''): _at('DTMF Setting', '61: 404 PTT ID Starting(BOT) | 444 PTT ID Ending(EOT) | 492 Remotely Kill | 532 Remotely Stun || 181: 44 DTMF Transmitting Time | 68 DTMF Self ID | 92 DTMF Interval Character | 116 Group Code | 140 Decoding Response | 164 First Digit Time[ms] | 188 Pretime[ms] | 212 Auto Reset Time[s] | 236 Time-Lapse After Encode[ms] | 260 PTT ID Pause Time[s] | 284 D Code Pause || 413: 60 M1 | 84 M2 | 108 M3 | 132 M4 | 156 M5 | 180 M6 | 204 M7 | 228 M8 | 252 M9 | 276 M10 | 300 M11 | 324 M12 | 348 M13 | 372 M14 | 396 M15 | 420 M16 || t102: 330 Side Tone | 354 PTT ID'),
    ('fm', ''): _at('FM', '101: 44 Frequency[MHz] | 68 Scan'),
    ('gpsdeg', ''): _at('GPS Roaming, tab ddd.ddddd', '277: 156 Latitude Degree | 180 North or South | 220 Longtitude Degree | 244 East or West'),
    ('gpsroam', ''): _at('GPS Roaming', '253: 52 OnOff | 84 Zone | 348 Radius || 317: 156 Latitude Degree | 180 Latitude Minute | 204 North or South | 228 Longtitude Degree | 252 Longtitude Minute | 276 East or West'),
    ('group', ''): _at('Receive Group Call List', '213: 44 Receive Group Name'),
    ('offset', ''): _at('Auto Repeater Offset Frequencys', '125: 92 Offset Frequency[MHz]'),
    ('optional', 'AM/FM'): _at('AM/FM', '333: 136 AM/FM Function | 160 FM VFO/MEM | 184 FM Work Channel | 208 FM Monitor || 341: 272 AM VFO/MEM | 312 AM Work Channel | 352 AmOffset | 384 Am SqLevel'),
    ('optional', 'Alert Tone'): _at('Alert Tone', '157: 400 Call Permit Tone, First Tone Frequency[Hz] | 424 Call Permit Tone, Second Tone Frequency[Hz] | 448 Call Permit Tone, Third Tone Frequency[Hz] | 472 Call Permit Tone, Fourth Tone Frequency[Hz] | 496 Call Permit Tone, Fifth Tone Frequency[Hz] || 197: 136 SMS Alert | 160 Call Alert | 184 Digi Call ResetTone | 208 Talk Permit | 232 Key Tone | 256 Digi Idle Channel Tone | 280 Startup Sound | 304 Ana Idle Channel Tone || 245: 400 Call Permit Tone, First Tone Period[10ms] | 424 Call Permit Tone, Second Tone Period[10ms] | 448 Call Permit Tone, Third Tone Period[10ms] | 472 Call Permit Tone, Fourth Tone Period[10ms] | 496 Call Permit Tone, Fifth Tone Period[10ms] || 509: 216 Idle Channel Tone, First Tone Frequency[Hz] | 240 Idle Channel Tone, Second Tone Frequency[Hz] | 264 Idle Channel Tone, Third Tone Frequency[Hz] | 288 Idle Channel Tone, Fourth Tone Frequency[Hz] | 312 Idle Channel Tone, Fifth Tone Frequency[Hz] | 400 Call Reset Tone, First Tone Frequency[Hz] | 424 Call Reset Tone, Second Tone Frequency[Hz] | 448 Call Reset Tone, Third Tone Frequency[Hz] | 472 Call Reset Tone, Fourth Tone Frequency[Hz] | 496 Call Reset Tone, Fifth Tone Frequency[Hz] || 541: 136 plug-in recording tone || 597: 216 Idle Channel Tone, First Tone Period[10ms] | 240 Idle Channel Tone, Second Tone Period[10ms] | 264 Idle Channel Tone, Third Tone Period[10ms] | 288 Idle Channel Tone, Fourth Tone Period[10ms] | 312 Idle Channel Tone, Fifth Tone Period[10ms] | 400 Call Reset Tone, First Tone Period[10ms] | 424 Call Reset Tone, Second Tone Period[10ms] | 448 Call Reset Tone, Third Tone Period[10ms] | 472 Call Reset Tone, Fourth Tone Period[10ms] | 496 Call Reset Tone, Fifth Tone Period[10ms]'),
    ('optional', 'Alert Tone 1'): _at('Alert Tone 1', '157: 180 Call End Tone, First Tone Frequency[Hz] | 204 Call End Tone, Second Tone Frequency[Hz] | 228 Call End Tone, Third Tone Frequency[Hz] | 252 Call End Tone, Fourth Tone Frequency[Hz] | 276 Call End Tone, Fifth Tone Frequency[Hz] || 245: 180 Call End Tone, First Tone Period[10ms] | 204 Call End Tone, Second Tone Period[10ms] | 228 Call End Tone, Third Tone Period[10ms] | 252 Call End Tone, Fourth Tone Period[10ms] | 276 Call End Tone, Fifth Tone Period[10ms] || 493: 180 Call All Tone, First Tone Frequency[Hz] | 204 Call All Tone, Second Tone Frequency[Hz] | 228 Call All Tone, Third Tone Frequency[Hz] | 252 Call All Tone, Fourth Tone Frequency[Hz] | 276 Call All Tone, Fifth Tone Frequency[Hz] || 581: 180 Call All Tone, First Tone Period[10ms] | 204 Call All Tone, Second Tone Period[10ms] | 228 Call All Tone, Third Tone Period[10ms] | 252 Call All Tone, Fourth Tone Period[10ms] | 276 Call All Tone, Fifth Tone Period[10ms]'),
    ('optional', 'Auto repeater'): _at('Auto repeater', '205: 136 Auto Repeater A | 160 Auto Repeater B | 184 Auto Repeater(UHF) | 208 Auto Repeater(VHF) | 232 Repeater Check | 256 Repeater check Interval Set | 280 Repeater Check Reconnections | 304 Repeater Out of Range Notify | 328 Out of Range Notify(Times) | 352 Auto Roaming | 376 Auto Roaming Start Condition | 400 Auto Roaming at Fixed Time[m] | 424 Roaming Effect Wait[s] | 448 Roaming Zone || 549: 136 Min Freq Of Auto Repeater(VHF) | 160 Max Freq Of Auto Repeater(VHF) | 184 Min Freq Of Auto Repeater(UHF) | 208 Max Freq Of Auto Repeater(UHF) | 232 Repeater mode | 256 Rep Cc Limit | 304 Rep Slot PathA | 328 Rep Slot PathB'),
    ('optional', 'BT'): _at('BT', '165: 160 BT On/Off | 184 BT + int mic | 208 BT + int spk | 232 BT MIC Gain | 256 BT Spk Gain | 280 BT Hold Time | 304 BT RX Delay | 328 BT Ptt Hold | 352 Ptt Sleep Time | 403 VoxLevel | 427 VoxDelay | 456 Bt Vol A | 480 Bt Vol B || 525: 144 Handset Short Key P1 | 168 Handset Short Key P2 | 192 Handset Short Key P3 | 216 Handset Long Key1 P1 | 240 Handset Long Key1 P2 | 264 Handset Long Key1 P3 | 288 Handset Long Key2 P1 | 312 Handset Long Key2 P2 | 336 Handset Long Key2 P3 | 360 Handset Mic Gain | 408 Backlight Duration | 432 UpDn Kind | 456 Rx Noise Reduction Level | 480 Tx Noise Reduction Level | 504 Bt Synchronization ShutDown Host'),
    ('optional', 'Digital Func'): _at('Digital Func', '333: 136 Group Call Hold Time | 160 Private Call Hold Time | 189 Manual Dial -Group TG Hold Time | 216 Manual Dial -Private TG Hold Time | 240 Voice header repetitions | 264 TX preamble duration | 288 Filter Own ID In MissCall | 312 Digital Remote Stun&Kill | 336 Digital Monitor | 360 Digital Monitor CC | 384 Digital Monitor ID | 408 Monitor Slot Hold | 432 Remote Monitor | 456 SMS Format'),
    ('optional', 'Display'): _at('Display', '205: 136 Brightness | 184 Backlight Delay of TX[s] | 208 Menu Exit Time[s] | 232 Time Display | 256 Last Caller | 280 Call Display Mode | 304 Call Sign Display Color | 328 Call End Prompt Box | 352 Display Channel Number | 376 Display Current Contact | 400 Standby Char Color | 424 Standby BK Picture | 448 Show Last Call On Launch | 472 Separate display | 496 CH Switching Keeps Last Caller || 541: 136 A Channel Name Color | 160 B Channel Name Color | 184 A Zone Name Colour | 208 B Zone Name Colour | 232 Display channel type | 256 Display time slot | 280 Display color code | 304 Date Display Format | 328 Volume Bar'),
    ('optional', 'GPS/Ranging'): _at('GPS/Ranging', '213: 280 GPS Template Text || 333: 136 GPS | 160 Get GPS Positioning | 184 Time Zone | 208 Ranging Interval[s] | 232 Distance Unit | 256 GPS Template Information | 336 GPS Mode | 360 GPS Roaming'),
    ('optional', 'Key Function'): _at('Key Function', '205: 136 Key Lock | 160 Short Key P1 | 184 Short Key P2 | 208 Short Key P3 | 232 Short Key P4 | 256 Short Key P5 | 280 Short Key P6 | 304 Short Key PA | 328 Short Key PB | 352 Short Key PC | 376 Short Key PD | 400 Short Key Push(CH selector) | 424 Knob Lock | 448 Keyboard Lock | 472 Side Key Lock | 496 Forced Lock Key | 520 Long Key Time[s] || 549: 160 Long Key P1 | 184 Long Key P2 | 208 Long Key P3 | 232 Long Key P4 | 256 Long Key P5 | 280 Long Key P6 | 304 Long Key PA | 328 Long Key PB | 352 Long Key PC | 376 Long Key PD | 400 Long Key Push(CH selector)'),
    ('optional', 'Other'): _at('Other', '229: 136 Address Book Is Sent With Its Own Code | 160 TOT | 184 TOT rekey time[s] | 208 TOT Predict | 232 Language | 256 Frequency Step | 280 SQL Level(A) | 304 SQL Level(B) | 328 TBST | 352 Analog Call Hold Time[s] | 400 Priority Zone A | 424 Priority Zone B | 496 Weather Alarm || 549: 136 Microphone Speaker Path | 160 Fan Open | 184 Speaker Mode | 208 Encryption Type | 232 Weather Channel | 256 HandOpMode'),
    ('optional', 'Power Save'): _at('Power Save', '333: 136 Auto Shutdown | 160 Auto Shutdown Type'),
    ('optional', 'Power-on'): _at('Power-on', '325: 128 Power-on Interface | 208 Power-on Password | 232 Power-on Password Char | 272 Default Startup Channel | 296 Startup Zone A | 320 Startup Channel A | 344 Startup Zone B | 368 Startup Channel B'),
    ('optional', 'Record'): _at('Record', '333: 136 Record Function'),
    ('optional', 'STE'): _at('STE', '333: 136 STE Type Of CTCSS | 160 STE When No Signal | 184 Ste Time'),
    ('optional', 'VFO Scan'): _at('VFO Scan', '333: 136 VFO Scan Type | 160 VFO Scan Start Freq(UHF) | 184 VFO Scan End Freq(UHF) | 208 VFO Scan Start Freq(VHF) | 232 VFO Scan End Freq(VHF)'),
    ('optional', 'Volume/Audio'): _at('Volume/Audio', '333: 136 Maximum Volume | 160 Digi Mic Gain | 184 Enhanced Sound Quality | 208 Ana Mic Gain'),
    ('optional', 'Work Mode'): _at('Work Mode', '333: 136 Display mode | 160 VF/MR(A) | 184 MEM Zone(A) | 208 VF/MR(B) | 232 MEM Zone(B) | 256 Main Channel Set | 280 Sub-Channel Mode | 304 Choose Working Mode'),
    ('radioid', ''): _at('Radio ID List', '101: 52 Radio ID | 76 Radio ID Name'),
    ('roamch', ''): _at('Roaming Channel', '133: 68 Receive Frequency | 92 Transmit Frequency | 116 Name | 140 Color Code | 164 Slot'),
    ('roamzone', ''): _at('Roaming Zone', '237: 36 Roaming Zone Name'),
    ('scan', ''): _at('Scan List', '245: 36 Scan List Name || 357: 452 Priority Channel Select | 476 Priority Channel 1 | 500 Priority Channel 2 | 524 Revert Channel | 548 Look Back Time A[s] | 572 Look Back Time B[s] | 596 Dropout Delay Time[s] | 620 Dwell Time[s] | 644 Digi Group Hold Times | 668 Digi Pri Hold Times'),
    ('zone', ''): _at('Zone', '117: 60 Zone Name || 477: 44 A Channel | 68 B Channel || t117: 94 Zone Hide'),
}
LETTERS_AT = {('optional', 'Power-on', 325 + 16 * k, y): ('Power-on: Power-on Display, line %d' % n, k) for k in range(14) for n, y in ((1, 152), (2, 176))}   # one box for each letter
FRAME, BLUE = b'\x69\x69\x69', b'\x00\x78\xd4'


def shades(*v):
    """grey values of the text on its ground, from none to full -> 0 ... 6; anything else: 255"""
    t = bytearray([255] * 256)
    for k, x in enumerate(v):
        t[x] = k
    return bytes(t)


ON_WHITE = [shades(255, 219, 182, 144, 102, 58, 0), shades(255, 240, 225, 209, 193, 177, 160), shades(240, 206, 171, 135, 96, 54, 0), shades(240, 225, 212, 199, 186, 173, 160), shades(240, 219, 199, 177, 155, 132, 109)]   # black, grey, both on a grey ground, grey in a table
MARKED = shades(0, 58, 102, 144, 182, 219, 255), shades(120, 144, 168, 190, 212, 234, 255), shades(212, 219, 226, 234, 241, 247, 255)   # white on blue: red, green, blue


def png(path):
    """rows of red, green, blue"""
    b, p, d = open(path, 'rb').read(), 8, []
    while p < len(b):
        n, t = int.from_bytes(b[p:p + 4], 'big'), b[p + 4:p + 8]
        if t == b'IHDR':
            w, h, bpp = int.from_bytes(b[p + 8:p + 12], 'big'), int.from_bytes(b[p + 12:p + 16], 'big'), {2: 3, 6: 4}[b[p + 17]]
        elif t == b'IDAT':
            d.append(b[p + 8:p + 8 + n])
        p += 12 + n
    raw, s, out = zlib.decompress(b''.join(d)), w * bpp, []
    before = bytearray(s)
    for y in range(h):
        kind, r = raw[y * (s + 1)], bytearray(raw[y * (s + 1) + 1:(y + 1) * (s + 1)])
        if kind == 1:
            for c in range(bpp):
                r[c::bpp] = bytes(x & 255 for x in itertools.accumulate(r[c::bpp]))
        elif kind == 2:
            r = bytearray((a + b) & 255 for a, b in zip(r, before))
        elif kind == 3:
            for i in range(s):
                r[i] = (r[i] + ((r[i - bpp] if i >= bpp else 0) + before[i] >> 1)) & 255
        elif kind == 4:
            for i in range(s):
                a, u, c = (r[i - bpp] if i >= bpp else 0), before[i], (before[i - bpp] if i >= bpp else 0)
                e = a + u - c
                r[i] = (r[i] + min((abs(e - a), 0, a), (abs(e - u), 1, u), (abs(e - c), 2, c))[2]) & 255
        before = r
        out.append(bytes(r) if bpp == 3 else b''.join(bytes(r[i:i + 3]) for i in range(0, s, 4)))
    return w, h, out


def boxes(R, w, h):
    """(inner left and upper edge, width, height) of all boxes with a sunken frame"""
    nine = FRAME * 9
    for y in range(1, h - 8):
        r = R[y]
        a = r.find(nine)
        while a >= 0:
            if a % 3:
                a = r.find(nine, a + 1)
                continue
            x = e = a // 3
            while r[3 * e:3 * e + 3] == FRAME:
                e += 1
            if R[y - 1][a:a + 3] != FRAME:
                d = y
                while d < h and R[d][a:a + 3] == FRAME:
                    d += 1
                if d - y >= 9:
                    yield x + 1, y + 1, e - x - 1, d - y - 1
            a = r.find(nine, 3 * e)


def drawing(R, x, y, w, h):
    """(first column, columns, first row, shades) of what is written there; None: not a text; '' if nothing is"""
    rows = [R[k][3 * x:3 * (x + w)].replace(b'\xff\x87\x2b', BLUE) for k in range(y, y + h)]   # the text cursor turns the colours round
    blue = [k for k, r in enumerate(rows) if BLUE * 2 in r]
    if blue:
        a, b = min(rows[k].find(BLUE) for k in blue) // 3 * 3, max(rows[k].rfind(BLUE) for k in blue) + 3
        got = []
        for k, r in enumerate(rows):
            line = bytearray(3 * w)
            if blue[0] <= k <= blue[-1]:
                for c in range(3):
                    line[a + c:b:3] = r[a + c:b:3].translate(MARKED[c])
            got.append(bytes(line))
        if any(255 in r for r in got):
            return None
    else:
        for t in ON_WHITE:
            got = [r.translate(t) for r in rows]
            if not any(255 in r for r in got):
                break
        else:
            return None
    there = [k for k, r in enumerate(got) if any(r)]
    if not there:
        return ''
    a = min(next(i for i, v in enumerate(got[k]) if v) for k in there) // 3
    b = max(len(got[k].rstrip(b'\0')) - 1 for k in there) // 3 + 1
    if b - a == 1 and len(there) > 12:
        return ''   # only the text cursor
    return a, b - a, there[0], b'|'.join(got[k][3 * a:3 * b] for k in range(there[0], there[-1] + 1))


def grid(R, w, h):
    """lines of a table: its cells as (left edge, upper edge, width, height)"""
    long = []
    for y in range(h):
        m = max(re.finditer(rb'\0{180,}', R[y]), key=lambda m: m.end() - m.start(), default=None) if bytes(180) in R[y] else None
        if m and m.start() % 3 == 0 and m.end() - m.start() < 3 * (w - 20):
            long.append((y, m.start() // 3, m.end() // 3))
    rows = [(a, b) for a, b in zip([long[0]] + long, long) if 14 <= b[0] - a[0] <= 26 and b[2] - b[1] > 100] if long else []
    if not rows:
        return []
    a, b = min(r[1][1] for r in rows), min(w, max(r[1][2] for r in rows))
    edges = [c for c in range(a, b) if sum(R[y][3 * c:3 * c + 3] == b'\0\0\0' for r in rows for y in (r[0][0] + 3, r[1][0] - 3)) > 1.2 * len(rows)]
    edges += [b] if edges[-1] < b - 8 else []
    return [[(u + 2, top[0] + 2, v - u - 3, end[0] - top[0] - 3) for u, v in zip(edges, edges[1:]) if v - u > 8] for top, end in rows]


# the tables in the pictures, by the left edges of their columns (read off the pictures): list, fields or columns of the export; what an empty line shows
GRIDS = {(55, 138, 221, 368): ('lists', '2Tone decode', ['2Tone decode: 1st Tone Frequency[Hz]', '2Tone decode: 2nd Tone Frequency[Hz]', '2Tone decode: Response', '2Tone decode: Name'], ['', '', '', '']),
         (80, 156, 232, 308, 384, 460): ('lists', 'HotKey_HotKey', ['Hot Key: ' + f for f in ('Mode', 'Menu', 'Call Type', 'Call Object', 'Digi Call Type', 'Content')], None),
         (60,): ('lists', 'HotKey_State', ['Hot Key: State Information'], ['']), (60, 136): ('tables', 'HotKey_QuickCall', [1, 2], None), (132, 419, 526, 646): ('lists', '5ToneEncode', [1, 2, 3, 4], ['', 'ZVEI1', '70', '']), (343, 432, 521): ('lists', '2ToneEncode', [1, 2, 3], ['', '', ''])}


def in_box(R, x, y, w, h):
    """what is in a box: ticked or not, or (drawing, first marked column, column behind the last one)"""
    if w <= 12 and h <= 12:
        a = b''.join(R[k][3 * x:3 * (x + w)] for k in range(y, y + h))
        return b'\0\0\0' in a or b'\xa0\xa0\xa0' * 2 in a
    w -= 18 if R[y + 1][3 * (x + w - 17):3 * (x + w - 17) + 3] == b'\xe3' * 3 else 0
    rows = [R[k][3 * x:3 * (x + w)].replace(b'\xff\x87\x2b', BLUE) for k in range(y, y + h)]
    blue = [r for r in rows if BLUE * 2 in r]
    return (drawing(R, x, y, w, h), *((min(r.find(BLUE) for r in blue) // 3, max(r.rfind(BLUE) for r in blue) // 3 + 1) if blue else (0, w)))


def another(a, b):
    """do two pictures show another value in the same box? None: one of them can't be read. A marked text ends where the blue ground ends, and the edge of its last letter is lost: only the columns that both show are compared"""
    if isinstance(a, bool):
        return a is not b
    if a[0] is None or b[0] is None:
        return None
    u, v = max(a[1], b[1]), min(a[2], b[2])
    cut = lambda d: {(d[0] + i, d[2] + k): r[3 * i:3 * i + 3] for k, r in enumerate(d[3].split(b'|')) for i in range(d[1]) if u <= d[0] + i < v and any(r[3 * i:3 * i + 3])} if d else {}
    return bool(a[0]) != bool(b[0]) or cut(a[0]) != cut(b[0])


def before_ok(rec, name):
    """number of a window that was opened again -> {field: its picture before OK}, for the fields that the record gives the sign of section 18"""
    out, n, sets = collections.defaultdict(dict), -1, {}
    for x in rec.get('steps') or []:
        step = x.get('step') if isinstance(x, dict) else x
        if not step or step[0] not in ('window', 'look'):   # these two are counted: "window number n of the sample"
            continue
        n += 1
        put = [(e[0], e[1]) for e in (x.get('entered') or [] if isinstance(x, dict) else step[4])] if step[0] == 'window' else []
        record = next((int(v) for f, v in put if f == 'Information ID NO.' and str(v).isdigit()), 1)
        for f, _ in put:
            sets[(*map(str, step[1:4]), record if f.startswith('Information') else 1, f)] = '%s-entered-%d.png' % (name, n), f in ((x.get('changed') if isinstance(x, dict) else None) or [])
    for k, w in enumerate(rec.get('read_again') or []):
        if 'window' in w and w.get('row') != 'table':
            for f in w.get('same') or []:
                p, changed = sets.get((w['window'], w.get('tab', ''), str(w['row']), (w.get('no') or 0) + 1 if f.startswith('Information') else 1, f), (None, True))
                if not changed and f not in (w.get('texts') or {}):
                    out[k][f] = p
    return out


def look(x):
    """all pictures of one sample: [(kind, field, what the reader says, drawing, cut off?, where)]"""
    st, name, pics, signs = x
    out = reader.decode(LAYOUT, open(where_is(ROOT, st, 'samples', name + '.rdt'), 'rb').read())
    plain = lambda v: v if not isinstance(v, dict) else None if 'unknown' in v else v['text']
    got, short = [], lambda d: d and (d[1], hashlib.md5(b'%d,%d|' % (d[1], d[2]) + d[3]).hexdigest(), (d[2], d[3].count(b'|')))
    by_line = {(k, r['line']): v for part in ('lists', 'tables') for l in out[part].values() for r in l['lines'] for k, v in r.get('fields', {}).items()}
    for p, win, tab, row, no in pics:
        w, h, shown = png(where_is(ROOT, st, 'pictures', p))
        head, at = PLACES.get((win, tab), ('', {}))
        sign, first, R = signs.get(p, {}), {}, shown
        for bx, by, bw, bh in boxes(R, w, h) if (win, tab) in PLACES else ():
            if (win, tab, bx, by) in LETTERS_AT:
                f, k = LETTERS_AT[win, tab, bx, by]
                t = plain(out['fields'][f])
                got.append(('letter', f, None if t is None else t[k:k + 1], short(drawing(R, bx, by, bw, bh)), False, p))
                continue
            tick = bw <= 12 and bh <= 12
            f, R = at.get(('t' if tick else '') + '%d,%d' % (bx, by)), shown
            if not f:
                continue
            if f in sign:   # is the value the one of the picture before OK?
                q = sign[f]
                if q not in first:
                    first[q] = png(where_is(ROOT, st, 'pictures', q))[2]
                a, b = in_box(first[q], bx, by, bw, bh), in_box(shown, bx, by, bw, bh)
                odd = another(a, b)
                got.append(('sign', head + ': ' + f, None, odd, False, p))
                if odd:
                    got.append(('aside', '%s: %s, line %s' % (head, f, row), q, ('ticked' if b else 'not ticked', 'ticked' if a else 'not ticked') if tick else ('another text', 'a text'), False, p))
                    R = first[q]
            f = head + ': ' + f
            line = (no or 0) + 1 if f.startswith('5Tone Setting: Information') else row
            if f in out['fields']:
                v = out['fields'][f]
            elif (f, line) in by_line:
                v = by_line[f, line]
            else:
                got.append(('no line', f, None, None, False, p))   # its record is gone: the window opens with a new line
                continue
            if tick:
                a = b''.join(R[y][3 * bx:3 * (bx + bw)] for y in range(by, by + bh))
                got.append(('tick', f, None if isinstance(v, dict) else v, b'\0\0\0' in a or b'\xa0\xa0\xa0' * 2 in a, False, p))
                continue
            if bh > 26:
                continue   # a text of several lines
            arrow = R[by + 1][3 * (bx + bw - 17):3 * (bx + bw - 17) + 3] == b'\xe3' * 3
            room = bw - (18 if arrow else 0)
            d = drawing(R, bx, by, room, bh)
            if d and bh == 21 and not arrow:
                d = d[0], d[1], d[2] - 1, d[3]
            edge = bool(d) and (d[0] + d[1] >= room - 3 or d[0] <= 0)
            got.append(('box', f, plain(v), short(d), edge, p))
            if d and not edge and d[2] + d[3].count(b'|') < bh - 3:   # else the lower edge of the box cuts off a part of letters like g
                got.append(('ink', f, plain(v), (short(d), sum(d[3]) - 124 * d[3].count(b'|')), False, p))
        R = shown
        for k, cells in enumerate(grid(R, w, h) if (win, tab) not in PLACES or win in ('5tone', '2tone') else ()):
            kind = GRIDS.get(tuple(c[0] - 2 for c in cells))
            if kind is None:
                got.append(('no grid', p, None, None, False, p))
                break
            part, l, fields, new = kind
            r = next((r for r in out[part][l]['lines'] if r['line'] == k + 1), None)
            if r is None and new is None:
                got.append(('no line', l, None, None, False, p))
                continue
            for c, (x0, y0, cw, ch) in enumerate(cells):
                v = new[c] if r is None else r['export'][fields[c]] if isinstance(fields[c], int) else r['fields'][fields[c]]
                d = drawing(R, x0, y0, cw, ch)
                got.append(('cell', '%s, line %d' % (fields[c] if isinstance(fields[c], str) else '%s, column %d' % (l, fields[c] + 1), k + 1), plain(v), short(d), bool(d) and (d[0] + d[1] >= cw - 3 or d[0] <= 0 or d[3].count(b'|') > 13 or -cw), p))   # -cw: a text with spaces that is wider goes on in a second line, which can't be seen
    return st, name, got


def all_pictures(root):
    """(set, sample, [(picture, window, tab, row, number)], {picture: {field with the sign of section 18: its picture before OK}}) for everything that was opened again"""
    for st in SETS:
        there, used, jobs, signs = set(names_of(root, st, 'pictures')), set(), {}, collections.defaultdict(dict)
        if not there:
            continue
        for name in (f[:-4] for f in names_of(root, st, 'samples')):
            p = where_is(root, st, 'records', name + '.json')
            rec = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
            for k, r in enumerate(rec.get('read_again') or []):
                q = '%s-%d.png' % (name, k)
                if q in there and 'window' in r and r.get('row') != 'table':
                    jobs.setdefault(name, []).append((q, r['window'], r.get('tab', ''), r['row'], r.get('no')))
            signs[name] = {'%s-%d.png' % (name, k): {f: p for f, p in x.items() if p in there} for k, x in before_ok(rec, name).items()}
            for r in rec.get('shown') or []:
                jobs.setdefault(name, []).append((r['picture'], r['window'], r['tab'], r['row'], None))
            jobs.setdefault(name, [])
        used = {q[0] for x in jobs.values() for q in x}
        for q in sorted(there - used):
            m = re.match(r'(.+)-(table|keys|quick|state|2tone-decode)-(\d+)\.png$', q)
            if m and '-entered' not in q and not (m.group(2) in ('state', '2tone-decode') and m.group(3) != '0'):   # their second picture is scrolled
                name = max((n for n in jobs if q.startswith(n + '-')), key=len, default=None)
                if name:
                    jobs[name].append((q, 'table', '', None, None))
        for name, x in jobs.items():
            if x:
                yield st, name, x, signs[name]


def letters_wide(texts):
    """how wide is each letter? From all texts and the widths of their drawings (least squares). In front of the first letter and behind the last one the room isn't drawn"""
    names = sorted({(k, c) for t, _ in texts for k, c in [('any', c) for c in t] + [('first', t[0]), ('last', t[-1])]})
    I, N = {n: i for i, n in enumerate(names)}, len(names)
    A, B = [[0.0] * N for _ in range(N)], [0.0] * N
    for i in range(N):
        A[i][i] = 0.001
    for t, w in texts:
        r = collections.Counter([I['any', c] for c in t] + [I['first', t[0]], I['last', t[-1]]])
        for i, a in r.items():
            B[i] += a * w
            for j, b in r.items():
                A[i][j] += a * b
    for i in range(N):
        top = A[i]
        for j in range(i + 1, N):
            f = A[j][i] / top[i]
            if f:
                row = A[j]
                for k in range(i, N):
                    row[k] -= f * top[k]
                B[j] -= f * B[i]
    X = [0.0] * N
    for i in range(N - 1, -1, -1):
        X[i] = (B[i] - sum(A[i][k] * X[k] for k in range(i + 1, N))) / A[i][i]
    return {n: X[i] for n, i in I.items()}


def off(wide, t, w):
    """by how many pixels is a drawing wider than its text? None: a letter that isn't known"""
    names = [('any', c) for c in t] + [('first', t[0]), ('last', t[-1])]
    return w - sum(wide[n] for n in names) if all(n in wide for n in names) else None


INK = 8      # the shades (0 to 6 for each colour of each pixel) of a drawing, added up, are those of its letters, up to a few
TOUCH = 'fZtT#LYj', 36   # letters that reach into the one next to them: there some is missing


def ink_fits(ink, t, n):
    """has a drawing as much ink as its text? None: a letter that isn't known"""
    o = off(ink, t, n)
    return None if o is None else -(TOUCH[1] if set(t) & set(TOUCH[0]) else INK) <= o <= INK


def learn(texts, limits=(12, 4, 2, 2)):
    """the widths of the letters, without the texts that don't fit"""
    good = texts
    for limit in limits:
        wide = letters_wide(good)
        good = [x for x in texts if abs(off(wide, *x) or 0) < limit and all(n in wide for n in [('first', x[0][0])])]
    return letters_wide(good)


# source: the pictures wanted-08-a-82 and those of six samples of the first set, looked at: the sign "_" lies on the lowest line of its box, and the edge of the box covers it
LOOKED_AT = {('APRS: APRS Map Icon', '_')}
ROOM = 2.5   # pixels; with the right texts nearly all are off by less than 1


def pictures_part(root, pool, say):
    """compares every box of every picture with the reader; True if something is wrong"""
    jobs = sorted(all_pictures(root), key=lambda x: -len(x[2]))
    bad, n, kinds, silent, noline, blind = False, collections.Counter(), collections.Counter(), collections.defaultdict(list), collections.Counter(), collections.Counter()
    empty, ticks, drawn = collections.defaultdict(list), collections.defaultdict(list), {'box': collections.defaultdict(lambda: collections.defaultdict(list)), 'cell': collections.defaultdict(lambda: collections.defaultdict(list)), 'letter': collections.defaultdict(lambda: collections.defaultdict(list))}
    every, fields, later, inks, signs, aside = [], set(), [], collections.defaultdict(list), collections.Counter(), []

    def put(kind, field, t, d, edge, where):
        drawn[kind][d][t, edge].append(where)
        every.append((kind, field, t, d, edge))
    for st, name, got in pool.imap(look, jobs, chunksize=4):
        n[st + (' (first set)' if in_first(root, st, name) else '')] += len({x[5] for x in got})
        for kind, f, v, d, edge, p in got:
            field, where = re.sub(r', line \d+$', '', f) if kind == 'cell' else f, '%s/%s, %s' % (st, p, f)
            if kind == 'sign':
                signs[d] += 1
                continue
            if kind == 'aside':
                aside.append('%s/%s: the box shows: %s; before OK (%s): %s' % (st, where.split('/', 1)[1], d[0], v, d[1]))
                continue
            if kind == 'no line':
                noline[f] += 1
                continue
            if kind == 'no grid':
                blind[f] += 1
                continue
            if kind == 'ink':
                if v is not None and v.strip():
                    inks[v.strip(), d].append(where)
                continue
            fields.add(field)
            kinds[kind] += 1
            if v is None:
                silent[field].append(where)
            elif d is None:
                blind[field] += 1
            elif kind == 'tick':
                if v is not d:
                    ticks[field].append((where, 'ticked' if d else 'not ticked'))
            elif not d or not v.strip():
                if bool(d) != bool(v.strip()) and (f, v) not in LOOKED_AT:
                    empty[field].append((where, v, 'nothing' if not d else 'something'))
            elif kind == 'cell':
                later.append((kind, field, v.strip(), d, edge, where))
            else:
                put(kind, field, v.strip(), d, edge, where)
    wide = learn(sorted({(t, d[0]) for d, x in drawn['box'].items() for t, edge in x if not edge}))
    ink, dark = learn(sorted({(t, n) for t, (d, n) in inks}), (60, 20, 10, 6)), {d: n for t, (d, n) in inks}
    for kind, field, t, d, edge, where in later:   # the letters of the tables are those of the boxes
        o = off(wide, t, -edge)
        put(kind, field, t, d, edge is True or ' ' in t and o is not None and o < 3, where)
    say('   Pictures of windows and tables that were opened again: %s. Compared: %s' % (', '.join('%s %d' % x for x in n.items()), ', '.join('%d %s' % (v, {'box': 'boxes', 'tick': 'ticks', 'cell': 'cells of tables', 'letter': 'letters of the power-on display'}[k]) for k, v in sorted(kinds.items()))))
    say('   Set aside by the sign of the deviations, section 18 (the record says that the field looked as before OK, and the picture shows another value than the one before OK; the value before OK is expected): %d of %d boxes that were compared with the picture before OK%s%s' % (len(aside), signs[True] + signs[False], ' (%d more can\'t be read)' % signs[None] if signs[None] else '', ''.join('\n      ' + x for x in sorted(aside))))
    say('   Fields of windows seen in a picture: %d. In no picture, or only in one that can\'t be compared: %s' % (len(fields), '; '.join(sorted(k for k in JUDGE if k not in fields and k.split(', letter')[0] not in fields)) or 'none'))
    say('   Boxes that can\'t be read (colours of another kind): %s' % (', '.join('%s: %d' % x for x in sorted(blind.items())) or 'none'))
    say('   Pictures of a line whose record is gone (the window opens with a new line): %d' % sum(noline.values()))

    def told(title, x, line):
        nonlocal bad
        total = sum(map(len, x.values()))
        say('   %s: %d' % (title, total))
        for k, v in sorted(x.items()):
            say('      %s: %d, for example %s' % (k, len(v), line(v[0])))
        bad |= bool(total)
    told('a) Something is in the box and the reader gives an empty text, or the other way round', empty, lambda v: '%s: the reader says %s, the box shows %s' % (v[0], show(v[1]), v[2]))
    told('b) Ticks that are otherwise', ticks, lambda v: '%s: the box is %s' % v)
    two, narrow = collections.defaultdict(list), collections.defaultdict(list)
    for kind, D in drawn.items():
        for d, x in D.items():
            texts = {t: v for (t, edge), v in x.items() if not edge}
            if len(texts) > 1:
                most = max(sorted(texts), key=lambda t: len(texts[t]))
                for t, v in sorted(texts.items()):
                    if t != most:
                        two[v[0].split(', ', 1)[1].split(', line')[0]] += [(w, t, most, texts[most][0]) for w in v]
    told('c) One drawing for which the reader gives different texts (the one that it gives most often stands behind)', two, lambda v: '%s: %s, but %s in %s' % (v[0], show(v[1]), show(v[2]), v[3]))
    size = collections.defaultdict(lambda: collections.defaultdict(list))   # (kind, text, columns, rows) -> drawings
    for kind, D in drawn.items():
        for d, x in D.items():
            for (t, edge), v in x.items():
                if not edge:
                    size[kind, t, d[0], d[2]][d] += v
    other = collections.defaultdict(list)
    for (kind, t, *_), x in size.items():
        most = max(sorted(x), key=lambda d: len(x[d]))
        for d, v in x.items():
            if d != most:
                other[v[0].split(', ', 1)[1].split(', line')[0]] += [(w, t, x[most][0]) for w in v]
    told('   One text with different drawings of the same size', other, lambda v: '%s: %s; otherwise in %s' % (v[0], show(v[1]), v[2]))
    for kind in ('box', 'cell'):
        T = sorted({(t, d[0]) for d, x in drawn[kind].items() for t, edge in x if not edge})
        for d, x in drawn[kind].items():
            for (t, edge), v in x.items():
                if not edge:
                    o = off(wide, t, d[0])
                    if o is None or abs(o) > ROOM:
                        narrow[v[0].split(', ', 1)[1].split(', line')[0]] += [(w, t, o) for w in v]
        close = [abs(off(wide, *x) or 0) for x in T]
        say('      widths of %d different texts in %s: %d within 1 pixel of the sum of their letters, %d within %s' % (len(T), {'box': 'boxes', 'cell': 'tables'}[kind], sum(o <= 1 for o in close), sum(o <= ROOM for o in close), ROOM))
    told('d) Drawings that are wider or narrower than the letters of the text', narrow, lambda v: '%s: %s, %s' % (v[0], show(v[1]), 'letters seen nowhere else' if v[2] is None else '%+.0f pixels' % v[2]))
    pale = collections.defaultdict(list)
    for (t, (d, n_)), v in inks.items():
        if ink_fits(ink, t, n_) is False:
            pale[v[0].split(', ', 1)[1]] += [(w, t, off(ink, t, n_)) for w in v]
    say('      ink of %d different texts in boxes: %d within 2 of the sum of their letters' % (len(inks), sum(abs(off(ink, t, n_) or 0) <= 2 for t, (d, n_) in inks)))
    told('   Drawings with more or less ink than the letters of the text', pale, lambda v: '%s: %s, %+.0f' % (v[0], show(v[1]), v[2]))
    say('   e) The box shows something and the reader says "unknown": ' + ('; '.join('%s: %d (for example %s)' % (k, len(v), v[0].split(',')[0]) for k, v in sorted(silent.items())) or 'none'))

    # would another text be noticed?
    rnd, tried = random.Random(3), collections.defaultdict(lambda: [0, 0])
    of_field = collections.defaultdict(set)
    for kind, f, v, d, edge in every:
        if not edge and kind != 'letter':
            of_field[f].add(v)
    pick = sorted({x for x in every if x[0] != 'letter' and not x[4]})
    for kind, f, v, d, edge in rnd.sample(pick, min(4000, len(pick))):
        others = sorted(of_field[f] - {v})
        k = rnd.randrange(len(v))
        change = {'another text of the same field': rnd.choice(others) if others else None, 'a letter missing': v[:k] + v[k + 1:], 'a letter changed': v[:k] + rnd.choice([c for c in 'aeKW38' if c != v[k]]) + v[k + 1:], 'one decimal more': v + '0' if re.match(r'\d+\.\d+$', v) else None, 'the number of the line instead of the text': str(rnd.randrange(0, 5)) if not v.isdigit() else None}
        for what, t in change.items():
            if t and t.strip() and t.strip() != v:
                t = t.strip()
                o = off(wide, t, d[0])
                known = {u for (u, edge), w in drawn[kind][d].items() if not edge and len(w) > 1} - {t}
                like = size.get((kind, t, d[0], d[2]))   # the same text in another box, as large, but drawn in another way
                tried[what][0 if known or like and d not in like or o is None or abs(o) > ROOM or d in dark and ink_fits(ink, t, dark[d]) is False else 1] += 1
    say('   f) Would a wrong text be noticed? 4000 drawings, each with other texts:')
    for what, (a, b) in sorted(tried.items()):
        say('      %s: %d noticed, %d not' % (what, a, b))
    bad |= any(a < 4 * b for a, b in tried.values())   # a letter for another one of the same width and nearly the same ink isn't noticed where the drawing is seen only once; such texts were typed, and the records have them
    return bad


def near(x, down=False):
    # the whole number next to x; a half goes up, or down
    return -int(-(x - Fraction(1, 2)) // 1) if down else int(x + Fraction(1, 2))


# numbers that the CPS calculates: (what it may do, how). A foot is 0.3048 m (public standard)
IN_METRES = [('feet times 0.3048, a half goes up', lambda n: near(n * Fraction('0.3048'))), ('the same, a half goes down', lambda n: near(n * Fraction('0.3048'), True)), ('feet divided by 3.28084', lambda n: near(n / Fraction('3.28084'))), ('feet divided by 3.2808', lambda n: near(n / Fraction('3.2808'))),
             ('feet divided by 3.281', lambda n: near(n / Fraction('3.281'))), ('feet times 0.305', lambda n: near(n * Fraction('0.305'))), ('feet times 0.3048, cut off', lambda n: int(n * Fraction('0.3048')))]
IN_FEET = [('metres divided by 0.3048, a half goes up', lambda n: near(n / Fraction('0.3048'))), ('the same, a half goes down', lambda n: near(n / Fraction('0.3048'), True)), ('metres times 3.28084', lambda n: near(n * Fraction('3.28084'))), ('metres times 3.28084, a half goes down', lambda n: near(n * Fraction('3.28084'), True)),
           ('metres times 3.2808398', lambda n: near(n * Fraction('3.2808398'))), ('metres times 3.2808', lambda n: near(n * Fraction('3.2808'))), ('metres times 3.281', lambda n: near(n * Fraction('3.281'))), ('metres divided by 0.3048, cut off', lambda n: int(n / Fraction('0.3048')))]


def rounding_part(root, say):
    """numbers that the CPS calculates and rounds: which ways of doing it fit all samples, and does the reader say "unknown" just where these ways differ? True if something is wrong"""
    bad, alt, rad, am = False, set(), set(), collections.Counter()
    field = lambda F, l, w, f: next(x for x in (LAYOUT['fields'] if l is None else LAYOUT['tables'][l]['fields']) if (x['window'], x['field']) == (w, f))
    pair = ('APRS', 'Aprs Alt Data')
    for st in ('main',):
        for name in (f[:-4] for f in names_of(root, st, 'samples')):
            F = reader.File(LAYOUT, open(where_is(root, st, 'samples', name + '.rdt'), 'rb').read())
            fine = next(c['enc'] for c in LAYOUT['lists']['AMAir']['columns'] if c['name'] == 'Frequency[MHz]')
            am.update(F.code(fine, r) % 10 for r in F.lists['AMAir'].values())
            p = where_is(root, st, 'records', name + '.json')
            for w in json.load(open(p, encoding='utf-8')).get('read_again') or []:
                t = (w.get('texts') or {}).get('Aprs Alt Data')
                if w.get('window') == 'aprs' and t and F.field(field(F, None, 'APRS', 'Aprs Alt Data unit'))['text'] == 'Meter':
                    alt.add((F.code(next(iter(field(F, None, *pair)['enc']['cases'].values()))), int(t)))
                if w.get('window') == 'gpsroam' and w.get('row') != 'table' and F.field(field(F, None, 'GPS/Ranging', 'Distance Unit'))['text'] == 'Inch System':
                    f = field(F, 'GPSRoaming', 'GPS Roaming', 'Radius')
                    e = reader.moved(f['enc'], (w['row'] - 1) * f['step'])
                    try:
                        rad.add((F.code(e), int(F.value(e))))
                    except reader.Unknown:
                        pass
    data = open(os.path.join(root, 'main', 'samples', 'baseline-filled.rdt'), 'rb').read()

    def answers(f, unit, choice, numbers):
        # what the reader says for each of the numbers, put into the file, with that unit
        F = reader.File(LAYOUT, data)
        u, e = unit['enc'], f['enc']
        n = next(iter(e['cases'].values())) if e['as'] == 'case' else e
        for x, c in ((u, u['texts'].index(choice) + u['first']), (n, None)):
            F.tree[x['at'][0]] = bytearray(F.tree[x['at'][0]])
            if c is not None:
                F.tree[x['at'][0]][x['at'][1]] = c
        for k in numbers:
            F.tree[n['at'][0]][n['at'][1]:n['at'][1] + n['w']] = k.to_bytes(n['w'], n['order'])
            try:
                yield k, int(F.value(e))
            except reader.Unknown:
                yield k, None
    for title, seen, ways, f, unit, choice, top in (('Altitude in metres (the file has feet)', alt, IN_METRES, field(None, None, *pair), field(None, None, 'APRS', 'Aprs Alt Data unit'), 'Meter', 9999), ('Radius in feet (the file has metres)', rad, IN_FEET, field(None, 'GPSRoaming', 'GPS Roaming', 'Radius'), field(None, None, 'GPS/Ranging', 'Distance Unit'), 'Inch System', 30000)):
        say('   %s: %d different numbers that a window showed' % (title, len(seen)))
        fits = []
        for what, how in ways:
            n = sum(how(a) != b for a, b in seen)
            say('      %s: %s' % (what, 'fits all' if not n else 'wrong for %d' % n))
            fits += [how] if not n else []
        got = {k: v for k, v in answers(f, unit, choice, range(1, top + 1))}
        say_of = {k: {how(k) for how in fits} for k in got}
        odd = [k for k, v in got.items() if (v is None) != (len(say_of[k]) > 1) or v is not None and v not in say_of[k]]
        open_ = [k for k in got if got[k] is None]
        say('      numbers from 1 to %d for which the ways that fit differ: %d; the reader says "unknown" for %d%s; otherwise than it should: %d %s' % (top, sum(len(x) > 1 for x in say_of.values()), len(open_), ' (%s ...)' % ', '.join(map(str, open_[:9])) if open_ else '', len(odd), odd[:5] or ''))
        bad |= bool(odd) or not fits
    c = next(c['enc'] for c in LAYOUT['lists']['AMAir']['columns'] if c['name'] == 'Frequency[MHz]')
    F, n = reader.File(LAYOUT, data), collections.Counter()
    r = min(F.lists['AMAir'].values(), key=lambda r: r['place'])
    start = F.code(c, r)
    for k in range(start, start + 1000):
        r[c['at'][0]] = r[c['at'][0]][:c['at'][1]] + k.to_bytes(c['w'], c['order']) + r[c['at'][0]][c['at'][1] + c['w']:]
        try:
            F.value(c, r)
            n[k % 10 == 0, 'a number'] += 1
        except reader.Unknown:
            n[k % 10 == 0, 'unknown'] += 1
    say('   AM Air: Frequency[MHz], five decimals in the file and four shown: last figure in the samples: %s. The reader, for 1000 numbers: ending in 0: %d given, %d unknown; others: %d given, %d unknown' % (', '.join('%d (%d times)' % x for x in sorted(am.items())), n[True, 'a number'], n[True, 'unknown'], n[False, 'a number'], n[False, 'unknown']))
    return bad or n[True, 'unknown'] > 0 or n[False, 'a number'] > 0 or set(am) != {0}


def lines_without_record(st, name, out, seen):
    """words of `fields` on lines that the file doesn't have, and those of the others"""
    def form(v):
        if isinstance(v, bool):
            return 'tick'
        if isinstance(v, dict):
            return 'unknown' if 'unknown' in v else ('object', re.sub(r'\d', '9', v['text']))
        return 'text', re.sub(r'\d', '9', v)
    for part in ('lists', 'tables'):
        for l, x in out[part].items():
            if part == 'tables' or all(r['in_file'] for r in x['lines']) and len(x['lines']) > 500:
                continue   # all lines are in the file, and there are others to compare with
            for r in x['lines']:
                there = r.get('in_file', True)
                for k, v in r.get('fields', {}).items():
                    f, y = form(v), seen[there].setdefault((l, k), {})
                    if f not in y:
                        y[f] = '%s/%s, line %d: %s' % (st, name, r['line'], show(v))
                seen['all' if there else 'names'].add((l, tuple(sorted(r.get('fields', {})))))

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
    parts = argv[3] if len(argv) == 4 else '123456789'
    start(root, layout)
    bad = False
    print('SPDX-License-Identifier: MIT\nCopyright (c) 2026 The RadioFoundry Authors\n')
    print('Selftest of the reader anytone-rdt-d578uv-decode.py on the open samples. Made by anytone-rdt-d578uv-selftest.py; two runs write the same.\n')
    every_file = [(s, f[:-4]) for s in SETS for f in names_of(root, s, 'samples')]
    jobs, both = every_file if '1' in parts else [], set()
    total, values = collections.defaultdict(collections.Counter), collections.defaultdict(set)
    wrong, over, unknown, lost, notes = collections.defaultdict(list), collections.defaultdict(list), collections.Counter(), collections.Counter(), []
    with Pool(os.cpu_count(), start, (root, layout)) as pool:
        pictures, said, names = [], collections.Counter(), collections.Counter()
        contradicted, columns, ranges, lines = [], {}, collections.defaultdict(collections.Counter), {True: {}, False: {}, 'names': set(), 'all': set()}
        for (other, cols, rng, ls), st, name, w, seen, u, o, lo, ne, nf, ns, na, no, pairs, pics, un in pool.imap(job, jobs, chunksize=16):
            contradicted += other
            for k, v in cols.items():
                columns.setdefault(k, '%s/%s: %s' % (st, name, v))
            for code, a, b in rng:
                ranges[code][a, b] += 1
            for t in (True, False):
                for k, v in ls[t].items():
                    for f, e in v.items():
                        lines[t].setdefault(k, {}).setdefault(f, e)
            lines['names'] |= ls['names']
            lines['all'] |= ls['all']
            total[st, in_first(root, st, name)].update(files=1, exports=ne, entries=nf, shown=ns, **{'with exports': ne > 0})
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
        for (st, first), c in sorted(total.items(), key=lambda x: (x[0][1], list(SETS).index(x[0][0]))):
            print('   %-17s %s: %d files, all read; %d of them with exports (%d lists); %d entries in windows compared%s' % (st, SETS[st] + (', first set (held back once, open now)' if first else ''), c['files'], c['with exports'], c['exports'], c['entries'], ', %d of them as the text that a box showed when the file was open again' % c['shown'] if c['shown'] else ''))
        apart = sorted({x[0] for x in both} & set(NOT_ONE_TO_ONE))
        both = {x for x in both if x[0] not in NOT_ONE_TO_ONE}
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
        print('   Fields that both a window and an export show: %d different pairs of window value and export text. Left out here, because the box depends on more than the text of the export (part 8 compares them with the pictures): %s' % (len(both), ', '.join(apart)))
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
        print('   Texts of a record that the picture of the same box contradicts (table PICTURES; the picture counts): %d%s' % (len(contradicted), ''.join('\n      %s, line %s, %s: the record has %s, the box shows %s' % (*x[:3], show(x[3]), show(x[4])) for x in contradicted)))
        n = {c: sum(x.values()) for c, x in ranges.items()}
        odd = [(c, a, b, k) for c, x in sorted(ranges.items()) for (a, b), k in x.items() if a != b]
        print('   Range of the frequency mode against the title of the window: %d titles, %d modes; %d otherwise %s' % (sum(n.values()), len(n), sum(x[3] for x in odd), odd or ''))
        bad |= bool(odd)
        by = collections.defaultdict(dict)
        for (k, says, is_), e in columns.items():
            by[k, says][is_] = e
        odd = sorted(x[False] if says else x[True] for (k, says), x in by.items() if (False in x if says else False not in x))
        print('   Fields with a column of an export: %d; the layout says for each whether the words are the same, and that is wrong for %d' % (len(by), len(odd)))
        for x in odd:
            print('      ' + x)
        bad |= bool(odd)
        odd = [(k, v) for k, x in sorted(lines[False].items()) for f, v in x.items() if f != 'unknown' and f not in lines[True].get(k, {}) and k in lines[True]]
        gone = [(l, names) for l, names in sorted(lines['names']) if {n for m, n in lines['all'] if m == l} and (l, names) not in lines['all']]
        print('   Lines that the CPS shows and that have no record: fields with a value of a form that no line with a record has: %d; lists whose lines then have other fields: %d' % (len(odd), len(gone)))
        for k, v in odd:
            print('      %s: %s; with a record for example %s' % (k[1], v, next(iter(lines[True][k].values()))))
        for l, names in gone:
            print('      %s: only %s' % (l, ', '.join(names)))
        bad |= bool(odd or gone)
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
        print('\n8. What the pictures show\n')
        if '8' in parts:
            bad |= pictures_part(root, pool, print)
        print('\n9. Numbers that the CPS calculates and rounds\n')
        if '9' in parts:
            bad |= rounding_part(root, print)
    print('\nResult: ' + ('NOT PASSED' if bad else 'passed'))
    return 1 if bad else 0


# source: the pictures: these boxes show a line of a list as it is when the file is opened, or a text that another setting of the line changes
NOT_ONE_TO_ONE = {'Channel: ' + f for f in ('DTMF ID', '2Tone ID', '5Tone ID', '2TONE Decode', 'R5toneBot', 'R5ToneEot', 'DMR MODE', 'Squelch Mode')} | {'Contact/Talk Groups: Call Alert', 'Digital Contact List 1: Call Alert', 'Zone: B Channel', 'Hot Key: Content', 'Hot Key: Digi Call Type'}


# differences that something in the samples explains: none are left
EXPLAINED = {}


if __name__ == '__main__':
    sys.exit(main(sys.argv))
