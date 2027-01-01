#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Decodes every open sample of every build and compares it with what came back from the CPS; then tests the comparison itself, and the reader with damaged files.

    python3 anytone-rdt-d578uv-selftest.py /bundle LAYOUT.json > anytone-rdt-d578uv-selftest.txt

A third argument chooses parts, for example 1 (compare), 67 (the comparison itself, damaged files), 8 (pictures) or 9 (numbers that are rounded); without it all are done.

It reads the records and exports in its own way and shares no code with anytone-rdt-d578uv-analyse.py. The reader is anytone-rdt-d578uv-decode.py beside this file, used through its function decode(), and through its command line in the last part.
What counts (plan and bundle notes): the export; where there is none, the window that was opened again (`read_again`, or the texts of its boxes in `shown`); for the three keys the text that was typed. Exact text, nothing trimmed. Where the text of a record and the picture of the same box don't agree, the picture counts: it is the window itself.
A list with more than 20,000 lines is compared part by part, so that a file with 500,000 contacts doesn't have to be held in the memory with all its values. Part 7 also damages files with long lists of contacts: cut off, with another size of the list, with other numbers of lines, with records doubled, taken away or exchanged, and with other lines in the records of the friends.
Part 8 reads the pictures of all windows and tables that were opened again, without any of the reader's words: it compares drawings, not letters. The same drawing has to go with the same text, an empty box with an empty text, a tick with a tick, and the width and the ink of a drawing with the sums of those of its letters, which it learns from all of them. The button of a channel that has the name of the contact is compared as a whole, and the table of the Friend List cell by cell.
The value of a field of a window is what the window shows when it has just been opened, before any key or click. The pictures `<sample>-look-<number>-0.png` were taken then, and so were `<sample>-first-<number>.png`; the table anytone-rdt-d578uv-tick-looks.tsv says what each of them shows for the box Talk Around(Simplex). Before the older pictures up to two Tabs may have been pressed. If the two frequencies of a channel are different, the CPS takes that tick away when the focus leaves a frequency box (tick.md). Such a picture says nothing about the opened window; part 8 finds them by the blue ground of the box that has the focus, and lists them.
The open samples are those in main, second, control, opened-by-*, and in the folders of the same names under every other folder of the bundle that has them, such as first-set and added-tick.
Exit code 0: no difference that isn't listed as explained, and all tests of the comparison passed; 1 otherwise.
"""
import sys, os, re, gc, csv, json, copy, zlib, random, hashlib, tempfile, functools, itertools, subprocess, collections, importlib.util
from fractions import Fraction
from multiprocessing import Pool

sys.dont_write_bytecode = True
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
for _k, _line in {('rehearsal3-random-01', 'first-097'): 2, ('rehearsal3-random-02', 'first-106'): 1}.items():   # the same again; looked at: Information ID has the text, Function Name is empty
    PICTURES[_k] = ('5Tone Setting', _line, {'Information Function Option': 'Msg Group', 'Information Function Name': ''})
THIRD = {('third-random-01', 'first-104'): 12, ('third-random-03', 'first-097'): 1, ('third-random-03', 'first-105'): 10, ('third-random-04', 'first-103'): 1, ('third-random-04', 'first-097'): 14, ('third-random-05', 'first-097'): 6, ('third-random-06', 'first-106'): 9, ('third-random-07', 'first-104'): 13, ('third-random-08', 'first-104'): 8, ('third-random-08', 'first-106'): 10, ('third-random-10', 'first-105'): 2, ('third-random-11', 'first-104'): 7, ('third-random-14', 'first-097'): 5, ('third-random-15', 'first-105'): 9, ('third-random-17', 'first-097'): 2, ('third-random-17', 'first-105'): 4, ('third-random-17', 'first-103'): 7, ('third-random-22', 'first-104'): 6, ('third-random-23', 'first-097'): 12, ('fresh-random-06', 77): 13, ('fresh-random-08', 77): 11}   # the same again, all looked at
for _k, _line in THIRD.items():
    PICTURES[_k] = ('5Tone Setting', _line, {'Information Function Option': 'Msg Group', 'Information Function Name': ''})
IN_EVERY_BUILD = {('random-03', 77): 1, ('random-07', 77): 1, ('random-23', 77): 1, **{k: 1 for k in THIRD if k[0] in ('third-random-05', 'third-random-08', 'third-random-11', 'third-random-14', 'third-random-17', 'third-random-23')}}   # the same samples with the same pictures in all three builds
for _k, _line in IN_EVERY_BUILD.items():
    PICTURES[_k] = ('5Tone Setting', {'random-03': 8, 'random-07': 1, 'random-23': 1}.get(_k[0], THIRD.get(_k, _line)), {'Information Function Option': 'Msg Group', 'Information Function Name': ''})
MANY = 200000   # different values of one column; of more only this many are counted
SLICE = 20000   # lines of a list that are compared at a time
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
                    got.append((w + ': ' + f, line, '%s-%s.png' % (n, k), have, t))
                    facts[w + ': ' + f, line] = t
    return got


def seen_in_pictures(name, out, main=True):
    """(field, line, picture, box, reader) for the values above"""
    got = []
    for (n, k), (w, line, boxes) in PICTURES.items():
        if n == name and (main or (n, k) in IN_EVERY_BUILD):
            for f, t in boxes.items():
                g = find(out, w + ': ' + f, line)
                got.append((w + ': ' + f, line, '%s-%s.png' % (n, k), t, g['text'] if isinstance(g, dict) and 'text' in g else g))
    return got


# Words that the survey writes in another way than the box (pictures sweep-windows-003-16, sweep-windows-002-16; whole numbers that it leaves out in a row are found by part 8)
IN_THE_BOX = {('Alarm Setting: Analog Emergency Alarm', 'Transpond+Background'): 'Transpond+Backgound', ('Alarm Setting: Digital Emergency Alarm', 'Transpond+Background'): 'Transpond+Backgound'}


@functools.lru_cache(None)
def added_sets(root):
    """folders that have a folder for each build of their own: first-set (deviations, section 17: samples that were held back once and are open now), and samples that were added later"""
    return sorted(d for d in os.listdir(root) if any(os.path.isdir(os.path.join(root, d, st, 'samples')) for st in SETS))


@functools.lru_cache(None)
def where_all(root, st, kind):
    """name -> folder of the bundle it is in ('' for that of its build)"""
    out = {}
    for d in [''] + added_sets(root):
        q = os.path.join(root, d, st, kind)
        for x in os.listdir(q) if os.path.isdir(q) else ():
            out.setdefault(x, d)
    return out


def where_is(root, st, kind, name):
    """a file of a sample: in the folder of its build, or of its build in an added set"""
    return os.path.join(root, where_all(root, st, kind).get(name, ''), st, kind, name)


def names_of(root, st, kind):
    return sorted(where_all(root, st, kind))


def set_of(root, st, name):
    return where_all(root, st, 'samples').get(name + '.rdt', '')


SET_NAMES = {'': '', 'first-set': ', first set (held back once, open now)', 'added-long': ', added later: long lists of digital contacts', 'added-tick': ', added later: Talk Around', 'added-wanted3': ', added later: friends in far lines, channels of every type', 'added-rehearsal3': ', added later: channels of every kind, lists with gaps, windows photographed at once', 'added-zonebox': ', added last: zones, none of them on line 1, and no window confirmed', 'added-late': ', added later: one sample again, windows photographed at once', 'added-allcall': ', added later: contacts that are All Calls'}


def looks_told(root):
    """(build, sample) -> [(line, 'first' or 'half_a_second_later', ticked?, export, number, runner)] from the table of the looks: what was seen before any key or click"""
    out, p = collections.defaultdict(list), os.path.join(root, 'anytone-rdt-d578uv-tick-looks.tsv')
    if os.path.exists(p):
        R = [l.split('\t') for l in open(p, encoding='utf-8').read().split('\n') if l]
        for x in (dict(zip(R[0], l)) for l in R[1:]):
            for when in ('first', 'half_a_second_later'):
                if x[when]:
                    out[x['build'], x['sample']].append((int(x['channel']), when, x[when] == 'ticked', x['export'], x['number'], x['runner']))
    return out


def first_line(path):
    """the names in the first line of an export, as a reader of CSV files has them"""
    with open(path, encoding='cp1252', newline='') as f:
        return next(csv.reader(f))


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
        if kind and any(k > nr and isinstance(s, dict) and s.get('step', [''])[:2] == ['window', 'channel'] and any(f[0] == 'Channel Type' for f in s.get('entered', [])) for k, s in enumerate(rec['steps'])):
            return None, True   # a channel got its type after that: which channels the box offered then can't be told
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


# source: the pictures <sample>-first-* of the samples asked4-*, looked at: boxes that show something else after the file was opened again than what had been entered in them; for what is an effect of other entries the bundle notes say so ("The samples asked4-*"). (field, "sample:line ...", without "asked4-"): (entered, shown)
SHOWN_LATER = {
    ('APRS: Aprs Alt Data', 'a14-e:1'): ('1875', '572'),
    ('APRS: Aprs Alt Data', 'a14-c:1'): ('625', '191'),
    ('APRS: Aprs Alt Data', 'a14-d:1'): ('812', '247'),
    ('APRS: Aprs Alt Data', 'a14-f:1'): ('9995', '3046'),
    ('Channel: Reverse', 'a1-d:16 a1-d:22 a1-d:4002 a10-d:17 a10-d:20'): (True, False),
    ('Channel: TX Interrupt', 'a1-c:19 a1-c:25 a1-c:4002'): ('High priority', 'Off'),
    ('Channel: TX Interrupt', 'a1-b:19 a1-b:33 a1-b:4001'): ('Low priority', 'Off'),
    ('Channel: Talk Around(Simplex)', 'a10-c:11 a10-c:26'): (True, False),
    ('Contact/Talk Groups: Call Type', 'a11-a:20 a11-a:21 a11-a:29'): ('All Call', 'Group Call'),
    ('Digital Contact List 1: Call Alert', 'a11-c:8 a11-c:25'): ('Online Alert', 'None'),
    ('Digital Contact List 1: Call Alert', 'a11-c:3 a11-c:5 a11-c:12'): ('Ring', 'None'),
    ('VFO Scan: VFO Scan End Freq(UHF)', 'a14-g:1'): ('462.98767', '462.98760'),
    ('VFO Scan: VFO Scan End Freq(UHF)', 'a14-h:1'): ('477.64219', '477.64220'),
    ('VFO Scan: VFO Scan End Freq(VHF)', 'a14-g:1'): ('167.77778', '167.77780'),
    ('VFO Scan: VFO Scan End Freq(VHF)', 'a14-h:1'): ('172.05056', '172.05060'),
    ('VFO Scan: VFO Scan Start Freq(UHF)', 'a14-h:1'): ('402.71831', '402.71830'),
    ('VFO Scan: VFO Scan Start Freq(UHF)', 'a14-g:1'): ('411.12343', '411.12340'),
    ('VFO Scan: VFO Scan Start Freq(VHF)', 'a14-h:1'): ('137.90904', '137.90910'),
    ('VFO Scan: VFO Scan Start Freq(VHF)', 'a14-g:1'): ('141.33332', '141.33330'),
}


# source: the survey: the windows of more lists
WINDOW_OF = {'ContactTalkGroups': 'Contact/Talk Groups', 'DigitalContactList': 'Digital Contact List 1', 'RoamingChannel': 'Roaming Channel', 'PrefabricatedSMS': 'Prefabricated SMS'}
# source: the survey: boxes that show the number of a line of these lists
NUMBERS_OF = {'Channel: DTMF ID': 'DTMFEncode', 'Channel: 2Tone ID': '2ToneEncode', **dict.fromkeys(('Channel: 5Tone ID', 'Channel: R5toneBot', 'Channel: R5ToneEot'), '5ToneEncode')}


# source: the same for the pictures of the samples asked5-*, without "asked5-"
SHOWN_LATER_5 = {
    ('Channel: TX Interrupt', '3-a:4001 3-a:35'): ('Low priority', 'Off'),
    ('Channel: TX Interrupt', '3-a:4002 3-a:23 3-b:4002 3-b:15'): ('High priority', 'Off'),
    ('Channel: Talk Around(Simplex)', '3-b:4001'): (True, False),
    ('Digital Contact List 1: Call Alert', '8-c:12 8-c:17'): ('Ring', 'None'),
    ('Digital Contact List 1: Call Alert', '8-c:19 8-c:22 8-c:24'): ('Online Alert', 'None'),
}


def in_older_words(rec):
    """the records of the samples asked4-*, asked5-* and allcall-* with the steps of the others. Source: bundle notes, "The samples asked4-*", "The samples asked5-*" and the section about allcall-*: `set` is a window with its entries, `rows` a table, `keys` and `item` edit a list by keys or by its menu, `then` and `look` are windows that were only looked at, `back` is an import, `lines` an import with some records on other lines (`moved`: line -> lines), `once-more` opens the file another time. `read` has texts of boxes in the windows that had just been opened: they count like `shown`"""
    if 'read' not in rec:   # only these have it
        return rec
    steps = []
    for s in rec['steps']:
        q = s['step']
        if q[0] == 'set':
            s = dict(s, step=['window', *q[1:]], entered=[[f[0], f[-1]] if len(f) > 2 and isinstance(f[1], dict) else f for f in s['entered'] if not isinstance(f[-1], dict)]) if 'refused' not in s else {'step': ['after']}
        elif q[0] == 'rows':
            s = dict(s, step=['table', *q[1:]], cells=[c if len(c) > 3 else [*c, c[-1]] for c in s['cells']])
        elif q[0] in ('keys', 'item'):
            s = dict(s, step=['edit', *q[1:3], {'Delete': 'delete', 'Cut': 'x', 'Paste': 'v'}.get(q[-1], q[-1])])
        elif q[0] in ('then', 'once-more'):
            s = {'step': ['after']}
        elif q[0] == 'lines':
            s = dict(s, step=['import', {q[1]: []}], moved={a: to for a, to in q[2]})
        elif q[0] == 'back':
            s = dict(s, step=['import', {q[1]: []}])
        steps.append(s)
    shown = collections.defaultdict(dict)
    for x in rec['read']:
        if x['text'] is not None and (x['window'] in WINDOWS or x['window'] == 'optional'):
            shown[x['window'], x['tab'], x['row']][x['field']] = x['text']
    return dict(rec, steps=steps, shown=[{'window': w, 'tab': t, 'row': r, 'fields': f} for (w, t, r), f in shown.items()])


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
            if f[0] == 'Information Function Option' and 'Squelch Off' in f:   # the CPS empties the name then (bundle notes, A13): pictures of these boxes are compared in part 8
                out.pop((w + ': Information Function Name', line), None)
            if f[0] not in changed:
                out[k], when[k] = f[1] if isinstance(f[1], (list, bool)) else f[-1], nr
                if k[0] in KEYS:
                    out[k] = f[1]
                out[k] = IN_THE_BOX.get((k[0], out[k]), out[k]) if isinstance(out[k], str) else out[k]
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
                own = r['texts'].get('DTMF Self ID') if r['window'] == 'dtmf' and re.match(r'M\d+$', str(f)) else None
                if own and isinstance(out[k], str) and out[k] != r['texts'].get(f) == out[k][:-len(own)] + own:
                    pass   # the Self ID stands at the end of the text now: the window put it in when the focus went through its boxes; what was typed counts, as it was before any key
                elif f in r['texts']:
                    out[k] = r['texts'][f] or ''   # None: an empty box
                else:   # only a picture shows it
                    lost.add((k, json.dumps(out.pop(k))))
    for nr, s in enumerate(rec.get('steps', [])):   # what a later step writes anew: the texts M1 to M16 are an exported list of their own, and a choice of an AES or ARC4 number counts the lines that had one then
        q = s.get('step') if isinstance(s, dict) else None
        for k in list(out) if q and (q[0] == 'import' and 'DTMFEncode' in q[1] or q[0] == 'window' and q[1] in ('aes', 'arc4')) else ():
            if when[k] < nr and (re.match(r'DTMF Setting: M\d+$', k[0]) if q[0] == 'import' else k[0] == {'aes': 'Channel: AES Digital Encryption', 'arc4': 'Channel: ARC4 Encryption Code'}[q[1]] and isinstance(out[k], list)):
                lost.add((k, json.dumps(out.pop(k))))
        if q and q[0] == 'table' and q[1] == '2tone-decode' or q and q[0] == 'window' and q[1] == 'dtmf':   # lines of these codes were emptied or filled: the number of a choice counted the lines that were there before
            for k in [k for k in out if k[0] == ('Channel: 2TONE Decode' if q[0] == 'table' else 'Channel: DTMF ID') and when[k] < nr and isinstance(out[k], list)]:
                lost.add((k, json.dumps(out.pop(k))))
        if q and 'moved' in s:   # an import that put records on other lines: what was entered on these lines before, and what was chosen from this list, isn't there now as it was
            l, lines = next(iter(q[1])), {*s['moved'], *(x for to in s['moved'].values() for x in to)}
            for k in [k for k in out if when[k] < nr and (k[0].split(': ')[0] == WINDOW_OF.get(l, LISTS.get(l)) and (k[1] in lines or l == 'AMAir') or l in (DROP.get(k[0], (0, 0))[1], NUMBERS_OF.get(k[0])))]:
                lost.add((k, json.dumps(out.pop(k))))
    for nr, s in enumerate(rec.get('steps', [])):   # a line that was emptied: the window opens there with the values of a new line, which aren't in the file
        q = s.get('step') if isinstance(s, dict) else None
        if q and q[0] == 'edit' and q[1] != 'Channel':
            if q[-1] in ('delete', 'x'):
                for k in out:
                    if k[0].split(': ')[0] == q[1] and k[1] == q[2] and when[k] < nr:   # not if something was entered there afterwards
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
    if 'read' in rec:   # bundle notes: behind a missing line of AM Air the names come back shifted or empty; with Msg Group the CPS puts the function name into the Information ID
        am = [int(x[0]) for x in exports['AMAir'][1:]] if 'AMAir' in exports else []
        group = {int(f[-1]) for s in rec['steps'] if 'entered' in s and any(x[0] == 'Information Function Option' and x[-1] == 'Msg Group' for x in s['entered']) for f in s['entered'] if f[0] == 'Information ID NO.'}
        for k in [k for k in out if k[0] == 'AM Air: Name' and am != list(range(1, len(am) + 1)) or k[0] == '5Tone Setting: Information ID' and k[1] in group]:
            lost.add((k, json.dumps(out.pop(k))))
    for k in out:   # an edit moved or emptied the line: the export doesn't have it, and the window opens there with the values of a new line
        l = next((l for l, x in LISTS.items() if x == k[0].split(': ')[0] and l in exports), None)
        if l and str(k[1]) not in {x[0] for x in exports[l][1:]}:
            out[k] = None
    for samples, (f, lines), (was, now) in [(s, *x) for s, table in (('asked4-', SHOWN_LATER), ('asked5-', SHOWN_LATER_5)) for x in table.items()]:
        for x in lines.split():
            n, line = x.rsplit(':', 1)
            k = f, int(line)
            if samples + n == rec.get('id'):
                if isinstance(out.get(k), dict) or k in out and out[k] != was:
                    raise SystemExit('%s: %s is %s in the record, not %s' % (rec['id'], k, out[k], was))
                out[k] = now
                lost = {x for x in lost if x[0] != k}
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
        if q and q[0] == 'long-friend':   # bundle notes, "The samples wanted3-*": line, ID, callsign and name of every friend after this step; a contact that was deleted later is taken out below
            friends = [x[1] for x in s['friends']]
    if friends is not None and 'DigitalContactList' in exports:   # a contact that was deleted, or never came in, can't be there
        there = {r[1] for r in exports['DigitalContactList'][1:]}
        friends = [x for x in friends if x in there]
    return cells, friends if friends is None else sorted(friends)


class Lines:
    """the lines of the lists and tables of one OUT.json by their numbers"""
    last = None

    def __init__(self, out):
        self.out = out
        self.by = [(l, {r['line']: r for r in x['lines']}) for part in ('lists', 'tables') for l, x in out[part].items()]
        self.of = dict(self.by)

    @classmethod
    def of_out(cls, out):
        if cls.last is None or cls.last.out is not out:
            cls.last = cls(out)
        return cls.last

    def field(self, name, line):
        for _, x in self.by:
            r = x.get(line)
            if r and name in r.get('fields', {}):
                return r['fields'][name]
        return None


def find(out, name, line):
    """value of a field in OUT.json; None if there is no such line"""
    if name in out['fields']:
        return out['fields'][name]
    L = Lines.of_out(out)
    v = L.field(name, line)
    if v is not None:
        return v
    w, f = name.split(': ', 1)   # Contact is in the window of a channel, but the coverage table has it as a column of the export
    l = next((l for l, y in LISTS.items() if y == w), None)
    if l in L.of and f in out['lists'][l]['header'] and line in L.of[l]:
        return L.of[l][line]['export'][out['lists'][l]['header'].index(f)]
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


# what was entered there didn't always come back: with DMR MODE 2 and 3 a number from 9 on is one lower in the export and in the picture (the lower ones came back as they were, and with DMR MODE 0 and 1 all did). Where the export contradicts the record, the record is set aside, and the picture is compared (part 8)
ENTERED_BEFORE = {'Channel: Color Code': ('Channel', 'Color Code')}


# what was entered there wasn't always taken: a second All Call (plan, and bundle notes, "The samples asked4-*", A11), and a contact on a line that was never made. Where the export has another type, or not this line, the record is set aside. Where both have `All Call`, expected() knows what the window shows
ENTERED_TYPE = {'Contact/Talk Groups: Call Type': ('ContactTalkGroups', 'Call Type'), 'Digital Contact List 1: Call Type': ('DigitalContactList', 'Call Type')}


def exported(exports, name, line):
    l, c = (ENTERED_BEFORE.get(name) or ENTERED_TYPE[name])
    R = exports.get(l) or [[]]
    return next((r[R[0].index(c)] for r in R[1:] if r[0] == str(line)), None)


def chosen(v, choices):
    return choices[v[0]] if isinstance(v, list) and choices and len(choices) == v[1] else v[0] if isinstance(v, list) else v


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
        elif exports and (judge.get(name) == 'export' or name in ENTERED_BEFORE and exported(exports, name, line) not in (None, chosen(v, texts.get(name))) or name in ENTERED_TYPE and not isinstance(v, dict) and exported(exports, name, line) != chosen(v, texts.get(name))):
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


# source: the pictures asked4-a11-*-first-* and asked4-a12-*-first-*: the window of an All Call shows this number, whatever the export has; part 8 compares it with every picture
ALL_CALLS = {'Contact/Talk Groups: TG/DMR ID', 'Digital Contact List 1: TG/DMR ID'}


# source: the pictures asked4-a3-b-1-first-*, -a3-b-2-first-*, -a3-d-first-* and -a4-b-first-*, -a4-c-first-*: if the channel isn't there any more, the export has an empty cell, and the window the first member, or Off; part 8 compares them
GONE_IN_EXPORT = {'Zone: A Channel', 'Scan List: Priority Channel 1'}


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
                elif k in ALL_CALLS and (r['fields'].get(k.split(': ')[0] + ': Call Type') or {}).get('text') == 'All Call':
                    got.add((k, 'number', 'as in the export' if v == '16777215' else 'All Call: %s' % v, None))
                elif k in ALL_CALLS and v == '' and t == ALL:   # an All Call beside another one: nothing, see all_calls()
                    continue
                elif t == '' and k in GONE_IN_EXPORT:
                    continue
                elif v != t:   # a number with other decimals
                    a, b = (re.match(r'^-?[0-9.]+(?=$| [KM]Hz$)', s) for s in (v, t))
                    d = len((b.group() + '.').split('.')[1]) if b else 0
                    f = 1000 if t.endswith('KHz') else 1
                    got.add((k, 'number', 'as in the export' if a and b and abs(float(a.group()) * f - float(b.group())) <= 0.51 * 10**-d else '%s / %s' % (v, t), None))
    return got


def in_parts(out, E, facts):
    """(OUT.json, exports, entries in windows) for all lines, SLICE lines of each list at a time. Only the first part has the fields and tables; an entry goes with the part that has its line, or with the last one"""
    rows, rest, k = {l: iter(x['lines']) for l, x in out['lists'].items()}, dict(facts), 0
    now = {l: list(itertools.islice(r, SLICE)) for l, r in rows.items()}
    while True:
        after = {l: list(itertools.islice(r, SLICE)) for l, r in rows.items()}
        end = not any(after.values()) and all(len(R) <= 1 + (k + 1) * SLICE for R in E.values())
        o = dict(out, lists={l: dict(x, lines=now[l]) for l, x in out['lists'].items()})
        if k:
            o = dict(o, fields={}, tables={l: dict(x, lines=[]) for l, x in out['tables'].items()}, lists={l: {a: b for a, b in x.items() if a != 'not_exported'} for l, x in o['lists'].items()}, notes=[], unexplained=[])
        o = json.loads(json.dumps(o))
        have = {l: R[:1] + R[1 + k * SLICE:1 + (k + 1) * SLICE] for l, R in E.items() if not k or now.get(l) or len(R) > 1 + k * SLICE}
        here = rest if end else {x: v for x, v in rest.items() if find(o, *x) is not None}
        yield o, have, here
        if end:
            return
        rest = {x: v for x, v in rest.items() if x not in here}
        now, k = after, k + 1


def columns_named(out):
    """(field, does the layout say that the export has the same words?, has it?, example) for every field with a column of an export"""
    got = {}
    named = lambda y: [c['name'] for c in y.get('columns') or []]
    single = [(f, out['fields'], named(LAYOUT['tables']['APRS']), out['tables']['APRS']['lines'][0]) for f in LAYOUT['fields'] if out['fields'] and f.get('column')]
    for f, values, names, r in single + [(f, r.get('fields', {}), named(y), r) for part in ('lists', 'tables') for l, y in LAYOUT[part].items() for f in y.get('fields', []) if isinstance(f.get('column'), int) or f.get('columns') for r in out[part][l]['lines']]:
        k = f['window'] + ': ' + f['field']
        v = values.get(k)
        if v is None or isinstance(v, bool) or isinstance(v, dict) and 'unknown' in v or 'export' not in r:
            continue
        cells = [r['export'][f['column']]] if isinstance(f.get('column'), int) else [r['export'][names.index(c)] for c in f.get('columns') or [f['column']]]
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
    rec = in_older_words(json.load(open(p, encoding='utf-8'))) if os.path.exists(p) else {}
    facts, lost = entered(rec, E)
    C = {l: {int(x[0]): (x[R[0].index('Radio ID')], x[R[0].index('Call Type')]) for x in R[1:]} for l in ('ContactTalkGroups', CONTACTS) for R in [E.get(l) or [['Radio ID', 'Call Type']]]}
    for k in [k for k in facts if k[0] in ENTERED_TYPE]:   # an All Call, and another contact has the number 16777215: the pictures allcall-g-first-001, -i-, -j- and others; part 8 compares them
        l = ENTERED_TYPE[k[0]][0]
        if C[l].get(k[1], ('', ''))[1] == 'All Call' and call_case(C, l, k[1]) == 'another line':
            facts[k] = {'text': 'Group Call'}   # not what was entered, so the export doesn't contradict it
    H = E.get('Channel', [[]])[0]
    if 'Reverse' in H:   # tick.md: if Reverse is On, the window opens without the tick of Talk Around(Simplex), whatever was entered; the export keeps it
        both = {int(x[0]) for x in E['Channel'][1:] if x[H.index('Reverse')] == 'On'}
        for k in facts:
            if k[0] == 'Channel: Talk Around(Simplex)' and k[1] in both and facts[k]:
                facts[k] = False
    return E, facts, lost, *tables(rec, E)


def told_looks(st, name, out):
    """[(what, compared, otherwise)]: the table of the looks against the reader"""
    got = []
    for line, when, ticked, export, number, runner in LOOKS.get((st, name), ()):
        g = find(out, 'Channel: Talk Around(Simplex)', line)
        x = Lines.of_out(out).of['Channel'].get(line)
        c = x and x['export'][out['lists']['Channel']['header'].index('Talk Around(Simplex)')]
        got.append((when, g is ticked, '%s/%s, look %s of the runner %s, line %d: the table says %s, the reader %s' % (st, name, number, runner, line, 'ticked' if ticked else 'not ticked', show(g))))
        if export:
            got.append(('export', c == export, '%s/%s, line %d: the export has %s, the reader %s' % (st, name, line, export, show(c))))
    return got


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
            names = [c['name'] for c in LAYOUT[part][l].get('columns') or []]
            for r in x['lines'] + x.get('not_exported', []):
                for c, v in enumerate(r.get('export', [])):
                    if type(v) is dict:
                        put('%s, column "%s"' % (l, names[c]), v)
                for k, v in r.get('fields', {}).items():
                    put(k, v)
    return got


def job(x):
    st, name = x
    gc.disable()
    whole = reader.decode(LAYOUT, open(where_is(ROOT, st, 'samples', name + '.rdt'), 'rb').read(), at_once=False)
    E, facts, lost, cells, friends = expected(ROOT, st, name)
    pictured = st in ('main', 'second', 'control')
    other = pictures_count(name, facts, st == 'main') if pictured else []
    seen, columns, both, said = {True: {}, False: {}, 'names': set(), 'all': set()}, {}, set(), collections.Counter()
    wrong, values, unknown, over = [], collections.defaultdict(set), collections.Counter(), []
    for k, (out, have, here) in enumerate(in_parts(whole, E, facts)):
        lines_without_record(st, name, out, seen)
        w, v, u, o = compare(out, have, here, {} if k else cells, None if k else friends, JUDGE, TEXTS)
        for a, b in v.items():
            if len(values[a]) < MANY:
                values[a] |= b
        unknown.update(u)
        over += o
        for a, b in columns_named(out).items():
            columns.setdefault(a, b)
        both |= together(out)
        said.update(unknowns(out))
        if not k:
            looks, title, notes, pics = told_looks(st, name, out), range_shown(ROOT, st, name, out), out['notes'], seen_in_pictures(name, out, st == 'main') if pictured else []
            for l in E:
                if l not in out['lists'] and l not in out['tables'] and len(E[l]) == 1:
                    continue   # the lists of the AES and the ARC4 keys: their exports have no line in any sample, and the reader gives them as tables without an export
                have, there = (out['lists'].get(l) or out['tables'].get(l) or {}).get('header'), first_line(os.path.join(where_is(ROOT, st, 'exports', name), l + '.CSV'))
                if have != there:
                    w.append((l + ': first line of the export', there, have))
        wrong += w
    gc.enable()
    most = max([len(R) - 1 for R in E.values()], default=0), k + 1
    return (other, columns, title, seen, looks), st, name, wrong, values, unknown, over, lost, len(E), len(facts), sum(isinstance(v, dict) and 'shown' in v for v in facts.values()), collections.Counter(k[0] for k, v in facts.items() if isinstance(v, dict) and v.get('all')), notes, both, pics, said, most


CHANGED = {}   # field that can show another text than its own -> (list, encoding of its own text)


def start(root, layout):
    global ROOT, LAYOUT, JUDGE, TEXTS, NEW, LOOKS
    ROOT, LAYOUT = root, json.load(open(layout, encoding='utf-8'))
    TEXTS, NEW = survey(root)
    LOOKS = looks_told(root)
    every = LAYOUT['fields'] + [f for part in ('lists', 'tables') for l in LAYOUT[part].values() for f in l.get('fields', [])]
    JUDGE = {f['window'] + ': ' + f['field']: f['judge'] for f in every}
    CHANGED.update({f['window'] + ': ' + f['field']: (l, f['enc']['of']) for l, x in LAYOUT['lists'].items() for f in x['fields'] if f['enc'] and f['enc']['as'] == 'shown_by' and f['enc']['of']['as'] in ('table', 'choice', 'tick', 'listed')})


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
CURSOR = b'\xff\x87\x2b'   # the same with the text cursor in it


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
    rows = [R[k][3 * x:3 * (x + w)].replace(CURSOR, BLUE) for k in range(y, y + h)]   # the text cursor turns the colours round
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


FRIENDS = 'Friend List', ('Line', 'Name', 'TG/DMR ID', 'Callsign'), ((2, 54), (56, 254), (256, 334), (336, 427)), 17   # the columns of the table and the height of its lines (read off the pictures)


def friends_of(F, out):
    """(line of the contact, name, ID, callsign) of every friend, in the order of the names, as the window shows them: small and capital letters are the same, and a hyphen doesn't count (read off the pictures). A line of the contacts is known by the number that the record of the friend has"""
    e = next(f['enc'] for f in LAYOUT['lists'][FRIENDS[0]]['fields'])
    L, H = Lines.of_out(out).of[e['list']], out['lists'][e['list']]['header']
    got = [F.code(e, r) + 1 - e['first'] for r in F.lists[FRIENDS[0]].values()]
    return sorted(([str(n)] + [L[n]['export'][H.index(c)] for c in ('Name', 'Radio ID', 'Callsign')] for n in got if n in L), key=lambda x: (x[1].lower().replace('-', ''), int(x[0])))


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


# boxes of a window that take the tick of Talk Around(Simplex) away when the focus leaves them, if the frequencies are different (tick.md); behind the second one the first one was left
BEHIND_A_FREQUENCY = {'Transmit Frequency', 'Correct Frequency[Hz]'}


def focus_in(R, w, h, at):
    """the boxes with blue ground: they have the focus"""
    return {at.get('%d,%d' % (x, y)) for x, y, bw, bh in boxes(R, w, h) if bw > 12 and any(BLUE * 2 in R[k][3 * x:3 * (x + bw)] for k in range(y, y + bh))}


def way_of(p, f, said, focus):
    """what a picture says about a window that has just been opened: taken before any key, or a field that the record never saw as before OK, or perhaps after a Tab"""
    if '-look-' in p or re.search(r'-first-\d+\.png$', p):
        return 'before any key'
    if focus & {'Channel Name', 'Name'}:
        return 'the focus is still in the first box'
    return 'never seen as before OK' if f in said[1] else 'perhaps after a Tab'


# source: bundle notes, "Radius in metres or feet"
BOTH = re.compile(r'shows (\d+) here until the window (.+) has been opened .*, and (\d+) from then on')


def one_of_both(v, p, pics):
    """a box of which the file leaves open which of two numbers it shows: the one that belongs to the windows that were opened before this picture"""
    m = BOTH.search(v['unknown']) if isinstance(v, dict) and 'unknown' in v else None
    if not m:
        return v
    row = [(q, win) for q, win, *_ in pics if ('-first-' in q) == ('-first-' in p)]   # in the order in which they were opened
    before = {win for q, win in row[:[q for q, _ in row].index(p)]}
    return {'text': m.group(3 if {'Optional Setting': 'optional'}[m.group(2)] in before else 1)}


def look(x):
    """all pictures of one sample: [(kind, field, what the reader says, drawing, cut off?, where)]"""
    st, name, pics, records = x
    data = open(where_is(ROOT, st, 'samples', name + '.rdt'), 'rb').read()
    out, F = reader.decode(LAYOUT, data, at_once=False), reader.File(LAYOUT, data)
    shown = {row for _, _, _, row, _ in pics}
    if any(win == 'friend' for _, win, *_ in pics):
        e = next(f['enc'] for f in LAYOUT['lists'][FRIENDS[0]]['fields'])
        shown |= {F.code(e, r) + 1 - e['first'] for r in F.lists[FRIENDS[0]].values()}
    for y in out['lists'].values():   # of a long list only the lines that a picture shows
        y['lines'] = list(itertools.islice(y['lines'], SLICE)) + [r for r in y['lines'] if r['line'] in shown] if not isinstance(y['lines'], list) else y['lines']
    by_line = Lines.of_out(out)
    plain = lambda v: v if not isinstance(v, dict) else None if 'unknown' in v else v['text']
    got, short = [], lambda d: d and (d[1], hashlib.md5(b'%d,%d|' % (d[1], d[2]) + d[3]).hexdigest(), (d[2], d[3].count(b'|')))
    for p, win, tab, row, no in pics:
        w, h, R = png(where_is(ROOT, st, 'pictures', p))
        if win == 'friend':
            x0, y0 = (0, 0) if h < 400 else (340, 52)   # the picture of the table alone, or of the whole window
            for k, r in enumerate(friends_of(F, out) + [['', '', '', '']]):   # the line behind the last one has to be empty
                for t, c, (a, b) in zip(r, FRIENDS[1], FRIENDS[2]):
                    d = drawing(R, x0 + a, y0 + 2 + FRIENDS[3] * k, b - a, FRIENDS[3] - 2)
                    got.append(('cell', 'Friend List: the table, column %s, line %d' % (c, k + 1), t, short(d), bool(d) and (d[0] + d[1] >= b - a - 3 or -(b - a)), p))
            continue
        head, at = PLACES.get((win, tab), ('', {}))
        if win == 'channel':   # the button that opens the window Contact Selection has the name of the contact on it; black, or grey where it can't be used
            x0, y0, bw, bh = 453, 133, 188, 18
            r = [R[y][3 * x0:3 * (x0 + bw)] for y in range(y0, y0 + bh)]
            ground = r[0][:3]
            ys = [y for y in range(bh) if r[y] != ground * bw]
            xs = [x for x in range(bw) if any(l[3 * x:3 * x + 3] != ground for l in r)]
            seen = b'|'.join(l[3 * xs[0]:3 * xs[-1] + 3] for l in r[ys[0]:ys[-1] + 1]) if ys else b''
            t = find(out, 'Channel: Contact', row)
            if t is not None:
                got.append(('button', 'Channel: Contact' + (', greyed out' if b'\xa0\xa0\xa0' in seen and b'\0\0\0' not in seen else ''), plain(t), hashlib.md5(seen).hexdigest() if seen else '', False, p))
        said, focus = records.get(p, (set(), set())), focus_in(R, w, h, at) if at else set()
        for bx, by, bw, bh in boxes(R, w, h) if (win, tab) in PLACES else ():
            if (win, tab, bx, by) in LETTERS_AT:
                f, k = LETTERS_AT[win, tab, bx, by]
                t = plain(out['fields'][f])
                got.append(('letter', f, None if t is None else t[k:k + 1], short(drawing(R, bx, by, bw, bh)), False, p))
                continue
            tick = bw <= 12 and bh <= 12
            f = at.get(('t' if tick else '') + '%d,%d' % (bx, by))
            if not f:
                continue
            short_name = f
            f = head + ': ' + f
            line = (no or 0) + 1 if f.startswith('5Tone Setting: Information') else row
            if f in out['fields']:
                v = out['fields'][f]
            elif by_line.field(f, line) is not None:
                v = by_line.field(f, line)
                if f in CHANGED and plain(v) is not None:   # the box shows another text than its own
                    l, e = CHANGED[f]
                    own = F.value(e, F.lists[l][line]) if line in F.lists[l] else plain(v)
                    if own != plain(v):
                        got.append(('changed', f, (show(own), show(plain(v))), way_of(p, short_name, said, focus), False, p))
            else:
                got.append(('no line', f, None, None, False, p))   # its record is gone: the window opens with a new line
                continue
            v = one_of_both(v, p, pics)
            if tick:
                a = b''.join(R[y][3 * bx:3 * (bx + bw)] for y in range(by, by + bh))
                if short_name == 'Talk Around(Simplex)' and v is True and way_of(p, short_name, said, focus) != 'before any key' and focus & BEHIND_A_FREQUENCY and find(out, 'Channel: Receive Frequency', row) != find(out, 'Channel: Transmit Frequency', row):
                    got.append(('moved', 'line %s: the focus is in %s, the frequencies are %s and %s; the box is %s' % (row, ', '.join(sorted(map(str, focus))), show(find(out, 'Channel: Receive Frequency', row)), show(find(out, 'Channel: Transmit Frequency', row)), 'ticked' if b'\0\0\0' in a or b'\xa0\xa0\xa0' * 2 in a else 'not ticked'), None, None, False, p))
                    continue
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
            if f.startswith('DTMF Setting: M') and short_name in said[1] and way_of(p, short_name, said, focus) != 'before any key':   # the Self ID that the window writes into a box when the focus comes there
                got.append(('self id', 'line %s: %s has %s in the file' % (row, short_name, show(plain(v))), None, None, False, p))
                continue
            got.append(('box', f, plain(v), short(d), edge, p))
            if d and (plain(v) or '')[-1:] == 'f' and any(BLUE * 2 in r[3 * bx:3 * (bx + room)] for r in R[by:by + bh]):
                got.append(('hook', f, plain(v), short(d), edge, p))
            if d and not edge and d[2] + d[3].count(b'|') < bh - 3:   # else the lower edge of the box cuts off a part of letters like g
                got.append(('ink', f, plain(v), (short(d), sum(d[3]) - 124 * d[3].count(b'|')), any(BLUE * 2 in l or CURSOR in l for l in (r[3 * bx:3 * (bx + room)] for r in R[by:by + bh])), p))
        for k, cells in enumerate(grid(R, w, h) if (win, tab) not in PLACES or win in ('5tone', '2tone') else (), (no or 0) if (win, tab) in (('2tone', '2tone-decode'), ('hotkey', 'state')) else 0):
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
    """(set, sample, [(picture, window, tab, row, number)], {picture: (fields that looked as before OK, fields that never did)}) for everything that was opened again"""
    for st in SETS:
        there, used, jobs, said = set(names_of(root, st, 'pictures')), set(), {}, collections.defaultdict(dict)
        if not there:
            continue
        for name in (f[:-4] for f in names_of(root, st, 'samples')):
            p = where_is(root, st, 'records', name + '.json')
            rec = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
            for k, r in enumerate(rec.get('read_again') or []):
                q = '%s-%d.png' % (name, k)
                if q in there and 'window' in r and r.get('row') != 'table':
                    jobs.setdefault(name, []).append((q, r['window'], r.get('tab', ''), r['row'], r.get('no')))
            said[name] = {'%s-%d.png' % (name, k): tuple({f for f in r.get(what) or [] if isinstance(f, str)} for what in ('same', 'other')) for k, r in enumerate(rec.get('read_again') or [])}
            for r in rec.get('looks') or []:   # looks at the window Channel before any key; the record has also those at the files that were saved from this one
                q = '%s-look-%03d-0.png' % (r['sample'], r['number'])
                if r['look'] == 'look' and r['first'] and q in there:
                    jobs.setdefault(r['sample'], []).append((q, 'channel', '', int(r['channel']), None))
            for r in rec.get('shown') or []:
                jobs.setdefault(name, []).append((r['picture'], r['window'], r['tab'], r['row'], None))
            for r in rec.get('first_pictures') or []:   # bundle notes, "The samples wanted3-*": every window that was opened again, as soon as it stood
                jobs.setdefault(name, []).append((r['picture'], r['window'], r['tab'], r['row'], r['lines'][0] - 1 if r.get('lines') else r['no']))   # the next page of a table: the record has the lines that it shows
            jobs.setdefault(name, [])
            if name + '-friends.png' in there:
                jobs[name].append((name + '-friends.png', 'friend', '', 'table', None))
        used = {q[0] for x in jobs.values() for q in x}
        for q in sorted(there - used):
            m = re.match(r'(.+)-after-line-(\d+)\.png$', q)
            if m and m.group(1) in jobs:   # bundle notes: the window of this line of a long list of contacts, after the file was opened again
                jobs[m.group(1)].append((q, 'digital', '', int(m.group(2)), None))
                continue
            m = re.match(r'(.+)-(table|keys|quick|state|2tone-decode)-(\d+)\.png$', q)
            if m and '-entered' not in q and not (m.group(2) in ('state', '2tone-decode') and m.group(3) != '0'):   # their second picture is scrolled
                name = max((n for n in jobs if q.startswith(n + '-')), key=len, default=None)
                if name:
                    jobs[name].append((q, 'table', '', None, None))
        for name, x in jobs.items():
            if x:
                yield st, name, x, said[name]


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
TOUCH = 'fZtT#LYj', 36, 3   # letters that reach into the one next to them: there some is missing. So what is learned for an f is a little less than a free one has


CUT = 0xE000


def cut_short(t):
    """a text that is marked, white on blue, ends where the blue ends: what reaches out of its last letter isn't drawn there. So that letter is learned as one of its own"""
    return t[:-1] + chr(CUT + ord(t[-1])) if t[-1] in 'fr' else t   # the two letters for which the pictures show it


def whole(t):
    return t[:-1] + chr(ord(t[-1]) - CUT) if CUT < ord(t[-1]) < CUT + 128 else t


def ink_fits(ink, t, n):
    """has a drawing as much ink as its text? None: a letter that isn't known"""
    o = off(ink, t, n)
    return None if o is None else -(TOUCH[1] if set(whole(t)) & set(TOUCH[0]) else INK) <= o <= INK + TOUCH[2] * whole(t).count('f')


def learn(texts, limits=(12, 4, 2, 2)):
    """the widths of the letters, without the texts that don't fit"""
    good = texts
    for limit in limits:
        wide = letters_wide(good)
        good = [x for x in texts if abs(off(wide, *x) or 0) < limit and all(n in wide for n in [('first', x[0][0])])]
    return letters_wide(good)


# source: the pictures wanted-08-a-82 and those of six samples of the first set, looked at: the sign "_" lies on the lowest line of its box, and the edge of the box covers it
LOOKED_AT = {('APRS: APRS Map Icon', '_'), ('APRS: APRS Symbol Table', '_')}
ROOM = 2.5   # pixels; with the right texts nearly all are off by less than 1


def pictures_part(root, pool, say):
    """compares every box of every picture with the reader; True if something is wrong"""
    jobs = sorted(all_pictures(root), key=lambda x: -len(x[2]))
    bad, n, kinds, silent, noline, blind = False, collections.Counter(), collections.Counter(), collections.defaultdict(list), collections.Counter(), collections.Counter()
    empty, ticks, drawn = collections.defaultdict(list), collections.defaultdict(list), {'box': collections.defaultdict(lambda: collections.defaultdict(list)), 'cell': collections.defaultdict(lambda: collections.defaultdict(list)), 'letter': collections.defaultdict(lambda: collections.defaultdict(list))}
    hooks, selfs, every, fields, later, inks, moved, changed = set(), [], [], set(), [], collections.defaultdict(list), [], collections.defaultdict(collections.Counter)
    buttons = collections.defaultdict(lambda: collections.defaultdict(list))

    def put(kind, field, t, d, edge, where):
        drawn[kind][d][t, edge].append(where)
        every.append((kind, field, t, d, edge))
    for st, name, got in pool.imap(look, jobs, chunksize=4):
        n[st + (' (%s)' % set_of(root, st, name) if set_of(root, st, name) else '')] += len({x[5] for x in got})
        for kind, f, v, d, edge, p in got:
            field, where = re.sub(r', line \d+$', '', f) if kind == 'cell' else f, '%s/%s, %s' % (st, p, f)
            if kind == 'hook':
                hooks.add((v, d))
                continue
            if kind == 'self id':
                selfs.append('%s/%s, %s' % (st, p, f))
                continue
            if kind == 'moved':
                moved.append((d, '%s/%s, %s' % (st, p, f)))
                continue
            if kind == 'changed':
                changed[f, *v][d] += 1
                continue
            if kind == 'no line':
                noline[f] += 1
                continue
            if kind == 'no grid':
                blind[f] += 1
                continue
            if kind == 'ink':
                if v is not None and v.strip():
                    inks[cut_short(v.strip()) if edge else v.strip(), d].append(where)
                continue
            fields.add(field)
            kinds[kind] += 1
            if kind == 'button':   # letters in colours: only compared as a whole
                if v is None:
                    silent[field].append(where)
                elif bool(v.strip()) != bool(d):
                    empty[field].append((where, v, 'nothing' if not d else 'something'))
                elif d:
                    buttons[field][v.strip(), d].append(where)
                continue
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
    say('   Pictures of windows and tables that were opened again: %s. Compared: %s' % (', '.join('%s %d' % x for x in n.items()), ', '.join('%d %s' % (v, {'box': 'boxes', 'tick': 'ticks', 'button': 'buttons', 'cell': 'cells of tables', 'letter': 'letters of the power-on display'}[k]) for k, v in sorted(kinds.items()))))
    if selfs:
        say('   Boxes of the window DTMF that say nothing about the opened window, because the focus had gone through them and the record says that they never looked as before OK: %d%s' % (len(selfs), ''.join('\n      ' + x for x in sorted(selfs))))
    say('   Pictures of Talk Around(Simplex) that say nothing about the opened window, because the focus had left a frequency box and the two frequencies are different: %d; the reader has a tick in each of them%s' % (len(moved), ''.join('\n      ' + x for _, x in sorted(moved))))
    say('   Boxes that show another text than the one that belongs to the code in the file, because of another setting, and when their pictures were taken:')
    for (f, own, shown), x in sorted(changed.items()):
        say('      %s: %s instead of %s: %s' % (f, shown, own, ', '.join('%s: %d' % y for y in sorted(x.items()))))
        if set(x) == {'perhaps after a Tab'}:   # then it may only be another text of the same field with which the box shows this in a picture that counts
            other = any(set(y) - {'perhaps after a Tab'} for (f2, _, shown2), y in changed.items() if (f2, shown2) == (f, shown))
            say('         ' + ('only together with the pictures of the other texts of this field' if other else 'NO PICTURE THAT COUNTS'))
            bad |= not other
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
    mixed = collections.defaultdict(list)
    for f, x in sorted(buttons.items()):
        by = [collections.defaultdict(set), collections.defaultdict(set)]
        for k in x:
            by[0][k[0]].add(k)
            by[1][k[1]].add(k)
        for k in (0, 1):
            for y in by[k].values():
                if len(y) > 1:
                    most = max(sorted(y), key=lambda z: len(x[z]))
                    mixed[f] += [(w, z[0], most[0], x[most][0]) for z in sorted(y - {most}) for w in x[z]]
        say('      %s: %d pictures, %d texts, %d drawings; %d of them in one picture only' % (f, sum(map(len, x.values())), len(by[0]), len(by[1]), sum(len(v) < 2 for v in x.values())))
    told('   The name on a button: one drawing for different texts, or one text with different drawings', mixed, lambda v: '%s: %s, but %s in %s' % (v[0], show(v[1]), show(v[2]), v[3]))
    for kind in ('box', 'cell'):
        T = sorted({(t, d[0]) for d, x in drawn[kind].items() for t, edge in x if not edge})
        for d, x in drawn[kind].items():
            for (t, edge), v in x.items():
                if not edge:
                    o = off(wide, t, d[0])
                    if o is not None and o < 0 and (t, d) in hooks:   # where the text is marked, the hook of an f at its end is cut off: `/MNC7kEaecf`, `f`, `mf` and five more texts are 2 or 3 pixels wider in a box where they aren't marked
                        o = min(0, o + 2)
                    if o is None or abs(o) > ROOM:
                        narrow[v[0].split(', ', 1)[1].split(', line')[0]] += [(w, t, o) for w in v]
        close = [abs(off(wide, *x) or 0) for x in T]
        say('      widths of %d different texts in %s: %d within 1 pixel of the sum of their letters, %d within %s' % (len(T), {'box': 'boxes', 'cell': 'tables'}[kind], sum(o <= 1 for o in close), sum(o <= ROOM for o in close), ROOM))
    told('d) Drawings that are wider or narrower than the letters of the text', narrow, lambda v: '%s: %s, %s' % (v[0], show(v[1]), 'letters seen nowhere else' if v[2] is None else '%+.0f pixels' % v[2]))
    pale = collections.defaultdict(list)
    for (t, (d, n_)), v in inks.items():
        if ink_fits(ink, t, n_) is False:
            pale[v[0].split(', ', 1)[1]] += [(w, whole(t), off(ink, t, n_)) for w in v]
    say('      ink of %d different texts in boxes: %d within 2 of the sum of their letters' % (len(inks), sum(abs(off(ink, t, n_) or 0) <= 2 for t, (d, n_) in inks)))
    told('   Drawings with more or less ink than the letters of the text', pale, lambda v: '%s: %s, %+.0f' % (v[0], show(v[1]), v[2]))
    say('   e) The box shows something and the reader says "unknown": ' + ('; '.join('%s: %d (for example %s)' % (k, len(v), v[0].split(',')[0]) for k, v in sorted(silent.items())) or 'none'))
    nowhere = {f['window'] + ': ' + f['field'] for f in LAYOUT['fields'] if not f['enc']}   # no place was found for them at all
    bad |= bool(set(silent) - nowhere)   # a picture settles it, so the layout must not call it unknown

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


# source: the pictures asked4-a14-a-first-003 to -008 and -b-first-003 to -008, looked at; the metres are those of the imports in their records. The six lines of each in their order
# asked5-unit-a-first-009 to -014 and -b-first-009 to -014: the same windows after Optional Setting had been opened
FEET_SEEN = {'asked4-a14-a': (41010, 42260, 44760, 46490, 96010, 97740), 'asked4-a14-b': (43510, 46010, 47740, 48990, 50240, 97260), 'asked5-unit-a': (41010, 351, 46490, 6398, 96010, 91106), 'asked5-unit-b': (2897, 43510, 98107, 50240, 6716, 97260)}


def rounded_in(name):
    """(numbers of Aprs Alt Data in metres, of Radius in feet, last figures of AM Air) in one sample"""
    alt, rad, am = set(), set(), collections.Counter()
    F = reader.File(LAYOUT, open(where_is(ROOT, 'main', 'samples', name + '.rdt'), 'rb').read())
    field = lambda l, w, f: next(x for x in (LAYOUT['fields'] if l is None else LAYOUT['tables'][l]['fields']) if (x['window'], x['field']) == (w, f))
    fine = next(c['enc'] for c in LAYOUT['lists']['AMAir']['columns'] if c['name'] == 'Frequency[MHz]')
    am.update(F.code(fine, r) % 10 for r in F.lists['AMAir'].values())
    p = where_is(ROOT, 'main', 'records', name + '.json')
    for w in (json.load(open(p, encoding='utf-8')).get('read_again') or []) if os.path.exists(p) else []:
        t = (w.get('texts') or {}).get('Aprs Alt Data')
        if w.get('window') == 'aprs' and t and F.field(field(None, 'APRS', 'Aprs Alt Data unit'))['text'] == 'Meter':
            alt.add((F.code(next(iter(field(None, 'APRS', 'Aprs Alt Data')['enc']['cases'].values()))), int(t)))
    if name in FEET_SEEN:
        import_ = next(st['step'][1]['GPSRoaming'] for st in json.load(open(p, encoding='utf-8'))['steps'] if 'step' in st and st['step'][0] == 'import')
        rad |= {(int(r[-1]), t) for r, t in zip(import_, FEET_SEEN[name])}
    return alt, rad, am


def rounding_part(root, pool, say):
    """numbers that the CPS calculates and rounds: which ways of doing it fit all samples, and does the reader say "unknown" just where these ways differ? True if something is wrong"""
    bad, alt, rad, am = False, set(), set(), collections.Counter()
    field = lambda F, l, w, f: next(x for x in (LAYOUT['fields'] if l is None else LAYOUT['tables'][l]['fields']) if (x['window'], x['field']) == (w, f))
    pair = ('APRS', 'Aprs Alt Data')
    for a, b, c in pool.imap(rounded_in, [f[:-4] for f in names_of(root, 'main', 'samples')], chunksize=16):
        alt |= a
        rad |= b
        am.update(c)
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
            except reader.Unknown as x:   # Radius: the reader names both numbers, the one of the export and the other one
                both = BOTH.search(str(x))
                yield k, {'unknown': int(both.group(3)), 'like the export': both.group(1) == str(k), 'window': both.group(2)} if both else None
    for title, seen, ways, f, unit, choice, top in (('Altitude in metres (the file has feet)', alt, IN_METRES, field(None, None, *pair), field(None, None, 'APRS', 'Aprs Alt Data unit'), 'Meter', 9999), ('Radius in feet (the file has metres)', rad, IN_FEET, field(None, 'GPSRoaming', 'GPS Roaming', 'Radius'), field(None, None, 'GPS/Ranging', 'Distance Unit'), 'Inch System', 30000)):
        say('   %s: %d different numbers that a window showed' % (title, len(seen)))
        fits = []
        for what, how in ways:
            n = sum(how(a) != b for a, b in seen)
            say('      %s: %s' % (what, 'fits all' if not n else 'wrong for %d' % n))
            fits += [how] if not n else []
        got = {k: v for k, v in answers(f, unit, choice, range(1, top + 1))}
        two = {k: v for k, v in got.items() if isinstance(v, dict)}   # source: bundle notes, "Radius in metres or feet"
        if two or f['field'] == 'Radius':
            wrong = [k for k in got if k not in two or not two[k]['like the export'] or two[k]['window'] != 'Optional Setting']
            say('      the reader says "unknown" for %d of them and names both numbers, that of the export and the calculated one, with the window after which it changes; not so: %d %s' % (len(two), len(wrong), wrong[:5] or ''))
            bad |= bool(wrong)
            got.update({k: v['unknown'] for k, v in two.items()})
        say_of = {k: {how(k) for how in fits} for k in got}
        odd = [k for k, v in got.items() if (v is None) != (len(say_of[k]) > 1) or v is not None and v not in say_of[k]]
        open_ = [k for k in got if got[k] is None]
        say('      numbers from 1 to %d for which the ways that fit differ: %d; the reader says "unknown" because of that for %d%s; otherwise than it should: %d %s' % (top, sum(len(x) > 1 for x in say_of.values()), len(open_), ' (%s ...)' % ', '.join(map(str, open_[:9])) if open_ else '', len(odd), odd[:5] or ''))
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
    return bad or n[True, 'unknown'] + n[False, 'unknown'] > 0 or not set(am) - {0}   # since asked4-a14-i and -k the exports show how the fifth one is rounded; part 1 compares them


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
                    if k == 'AM Air: Name' and not there and v == r['export'][3].split('\0')[0].rstrip(' '):
                        continue   # pictures asked4-a7-f-first-001 and -g-first-001: line 1 was deleted, and the window still has the name of the export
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


VFO_LINES = (4001, 4002)   # bundle notes, "far", and survey: the two lines behind the last channel, Channel VFO A and B. The CPS has a window for each; which of them has a picture is looked up in the records


def channel_line(tree, rec):
    """the line of the channel whose record this is, else None"""
    l = LAYOUT['lists']['Channel']
    nd = next(y for y in LAYOUT['structure'] if y['id'] == l['node'])['item'][0]
    if not any(r is rec for r in tree[l['node']]):
        return None
    a, w = nd['place'].get('at', 0), nd['place']['w']
    return int.from_bytes(rec[nd['id']][a:a + w], 'little') + 1 - nd['place']['first']


def reads_byte(e, node, byte):
    if isinstance(e, list):
        return any(reads_byte(x, node, byte) for x in e)
    if not isinstance(e, dict):
        return False
    at = e.get('at')
    return isinstance(at, list) and at[0] == node and at[1] <= byte < at[1] + e.get('w', 1) or any(reads_byte(x, node, byte) for x in e.values())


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
    if at == q - 1 and tree.get(node) == [] and next((x.get('tail') for x in LAYOUT['structure'] if x['id'] == node), 0):
        return 'the byte behind a list without records'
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
    if channel_line(tree, rec) in VFO_LINES and any(reads_byte(f['enc'], node, byte) for f in LAYOUT['lists']['Channel']['fields']):
        return 'only in a window that no picture shows (lines 4001 and 4002 of the channels)'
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
    data = open(where_is(ROOT, 'main', 'samples', name + '.rdt'), 'rb').read()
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


class Where(reader.Reader):
    """the reader, and where the list of digital contacts and each of its records begin"""
    def parts(self, nodes, p, out, last=None):
        for nd in nodes:
            q = super().parts([nd], p, out, last)
            if nd['id'] in self.found:
                self.found[nd['id']].append(p)
            if nd['t'] == 'list':
                last = out[nd['id']]
            p = q
        return p


CONTACTS = 'DigitalContactList'
SIZES = {}


def whole_file(data):
    """a mark for every value that the reader gives, line by line"""
    out = reader.decode(LAYOUT, data, at_once=False)
    mark = lambda v: zlib.crc32(json.dumps(v).encode())
    return {**{(k, a): mark(v) for k in ('file', 'fields', 'tables') for a, v in out[k].items()}, **{(l, r['line']): (mark(r.get('export')), mark(r)) for l, x in out['lists'].items() for part in ('lines', 'not_exported') for r in x.get(part, ())}}, out['notes'], out['unexplained']


def edited(data, steps):
    for what, *x in steps:
        if what == 'cut':
            data = data[:x[0]]
        elif what == 'put':
            data = data[:x[0]] + bytes.fromhex(x[1]) + data[x[0] + len(x[1]) // 2:]
        elif what == 'order':   # the parts between these places in another order
            a, order = x
            data = data[:a[0]] + b''.join(data[a[k]:a[k + 1]] for k in order) + data[a[-1]:]
        elif what == 'add':
            data = data[:x[0]] + (int.from_bytes(data[x[0]:x[0] + x[1]], 'little') + x[2]).to_bytes(x[1], 'little') + data[x[0] + x[1]:]
        elif what == 'size':   # the size of the file is put right again
            at, w, less = x
            data = data[:at] + (len(data) - less).to_bytes(w, 'little') + data[at + w:]
    return data


def damaged_long(x):
    """-> 'refused' and the message, or what is different from the undamaged file: (lines gone, new lines, other values, new notes)"""
    name, what, steps = x
    if name not in SIZES:
        SIZES.clear()   # only one long file at a time
        SIZES[name] = [open(where_is(ROOT, 'main', 'samples', name + '.rdt'), 'rb').read(), None]
    gc.disable()
    try:
        have, notes, odd = whole_file(edited(SIZES[name][0], steps))
    except reader.Refused as e:
        return x, 'refused', re.sub(r'\d+', 'N', str(e))
    finally:
        gc.enable()
    if not SIZES[name][1]:
        SIZES[name][1] = whole_file(SIZES[name][0])
    good, said, odd0 = SIZES[name][1]
    got = sorted(set(good) - set(have), key=str), sorted(set(have) - set(good), key=str), sorted((k for k in good if k in have and good[k] != have[k]), key=str), [n for n in notes if n not in said] or ([] if odd == odd0 else ['unexplained'])
    if not any(got) and steps[0][0] == 'put':
        return x, 'named', named('main/' + name, SIZES[name][0], steps[0][1], int(steps[0][2], 16))
    return x, 'read', (*got, {k: 'the same export' for k in got[2] if isinstance(good[k], tuple) and good[k][0] == have[k][0]})


def damaged_friends(root, pool, say):
    """one bit of the record of a friend, or of their number: refused, another friend that the reader names, or unknown. True if one isn't noticed"""
    bad, e = False, next(f['enc'] for f in LAYOUT['lists'][FRIENDS[0]]['fields'])
    node = LAYOUT['lists'][FRIENDS[0]]['node']
    small = [n for n in (f[:-4] for f in names_of(root, 'main', 'samples') if re.match(r'cell-friends-\d+\.rdt$', f)) if len(reader.File(LAYOUT, open(where_is(root, 'main', 'samples', n + '.rdt'), 'rb').read()).lists[FRIENDS[0]]) > 2]
    far = [f[:-4] for f in names_of(root, 'main', 'samples') if re.match(r'wanted3-01-a\.rdt$', f)]
    for name, picks in [(n, None) for n in small[:1]] + [(n, 3) for n in far]:
        data = open(where_is(root, 'main', 'samples', name + '.rdt'), 'rb').read()
        F = Where(LAYOUT, data, {})
        item = reader.File.item(F, node)[0]['id']
        F.found, tree = {node: [], item: []}, {}
        F.parts(LAYOUT['structure'], 0, tree)
        width = F.found[item][0] - F.found[node][0]
        at = F.found[item] if picks is None else F.found[item][-picks:][:1]
        jobs = [(name, 'number of friends', [('put', F.found[node][0] + b // 8, '%02x' % (data[F.found[node][0] + b // 8] ^ 1 << b % 8))]) for b in range(8 * width)]
        jobs += [(name, 'the line in a friend', [('put', p + e['at'][1] + b // 8, '%02x' % (data[p + e['at'][1] + b // 8] ^ 1 << b % 8))]) for p in at for b in range(8 * e['w'])]
        count, odd = collections.defaultdict(collections.Counter), []
        for (_, what, steps), how, got in pool.imap(damaged_long, jobs):
            if how == 'refused':
                t, ok = 'refused', True
            elif how == 'named':
                t, ok = 'NOT NOTICED', False
            else:
                gone, new, other, notes, _ = got
                friend = [k for k in other if k[0] == FRIENDS[0]]
                ok = what != 'number of friends' and not gone and not new and len(friend) == 1 and {k[0] for k in other} <= {FRIENDS[0], CONTACTS}
                t = 'read, and this friend is another contact or unknown' if ok else 'NOT NOTICED: gone %s, new %s, other %s' % (gone[:3], new[:3], other[:3])
            count[what][t] += 1
            odd += [] if ok else [steps]
        say('   %s, one bit changed in the Friend List: %s' % (name, '; '.join('%s (%d): %s' % (w, sum(c.values()), ', '.join('%s %d' % x for x in sorted(c.items()))) for w, c in count.items())))
        for x in odd[:8]:
            say('      %s' % x)
        bad |= bool(odd)
    return bad


def long_part(root, pool, say):
    """damaged files with long lists of contacts: nothing may be read shorter or otherwise without a sign. True if something is wrong"""
    have = {}
    for f in names_of(root, 'main', 'samples'):
        p = where_is(root, 'main', 'samples', f)
        if os.path.getsize(p) > 1000000:
            F = Where(LAYOUT, open(p, 'rb').read(), {})
            node = LAYOUT['lists'][CONTACTS]['node']
            nd = reader.File.item(F, node)
            F.found = {node: [], nd[0]['id']: []}
            tree = {}
            F.parts(LAYOUT['structure'], 0, tree)
            have[f[:-4]] = F.found[node][0], F.found[nd[0]['id']], len(F.b)
    if not have:
        say('   no file with a long list')
        return False
    L = LAYOUT['lists'][CONTACTS]
    nd, pl, C = next(x for x in LAYOUT['structure'] if x['id'] == L['node']), L['number'], LAYOUT['check']['size']
    split = pl['split']['first_line_with'] if 'split' in pl else 65536
    over = sorted((x for x in have.items() if len(x[1][1]) > split), key=lambda x: x[1][2])
    if not over:
        say('   no list that is long enough')
        return True
    small, big = over[0], over[-1]
    first = {}
    p = 0
    for x in LAYOUT['structure']:   # the size of the file stands near its beginning, behind parts of a fixed size
        if x['id'] == C['node']:
            break
        p += x['n']
    right = ('size', p, next(x['n'] for x in LAYOUT['structure'] if x['id'] == C['node']), C['less'])
    rnd, bad, w = random.Random(4), False, nd['w']
    for (name, (at, recs, size)), much in ((small, 1), (big, 0)):
        end = at + w + int.from_bytes(open(where_is(root, 'main', 'samples', name + '.rdt'), 'rb').read()[at:at + w], 'little')   # behind the list
        n = len(recs)
        data = open(where_is(root, 'main', 'samples', name + '.rdt'), 'rb').read()
        stop = recs[1:] + [end - nd['tail']]
        jobs = []
        put = lambda what, *steps: jobs.append((name, what, list(steps)))
        refused = 'refused'
        some = lambda k: sorted(rnd.sample(range(at + w + 1, end), k))
        for k in some(40 if much else 3) + [recs[n // 2], recs[-1], end - 1, end] + ([size - 1] if much else []):
            put('cut off', ('cut', k))
            put('cut off, and the size of the file put right', ('cut', k), right)
        for k in [recs[n // 2], recs[-1]]:
            put('cut off between two records, with the size of the list and that of the file put right', ('cut', k), ('add', at, w, k - end), right)
        for k in range(w):
            for b in range(8) if much else (0, 7):
                put('one bit of the size of the list changed', ('put', at + k, '%02x' % (data[at + k] ^ 1 << b)))
        for d in (-1, 1, recs[-1] - stop[-1], recs[-2] - stop[-1], recs[1] - recs[0], -(recs[n // 2] - recs[0])) if much else (-1, recs[-1] - stop[-1]):
            put('the size of the list smaller or larger by 1 byte, or by one or more records', ('add', at, w, d))
        line = lambda r: int.from_bytes(data[r + pl['at']:r + pl['at'] + pl['w']], 'little') + ((data[r + pl['more']['at']] & pl['more']['mask']) // (pl['more']['mask'] & -pl['more']['mask']) << 8 * pl['w']) + 1 - pl['first']
        number = {line(r): (k, r) for k, r in enumerate(recs)}
        if much:
            for x in (min(number), 1000, split - 1, split, split + 100, max(number)):
                k, r = number[x]
                for b in range(8 * pl['w']):
                    put('one bit of the number of a line changed', ('put', r + pl['at'] + b // 8, '%02x' % (data[r + pl['at'] + b // 8] ^ 1 << b % 8)))
                for b in range(8):
                    if (pl['more']['mask'] | pl['more']['never_set']) >> b & 1:
                        put('one of the highest bits of the number of a line changed', ('put', r + pl['more']['at'], '%02x' % (data[r + pl['more']['at']] ^ 1 << b)))
                if k + 1 < n:
                    put('two records exchanged', ('order', [r, stop[k], stop[k + 1]], [1, 0]))
                one = stop[k] - r
                put('a record twice, with the sizes put right', ('order', [r, stop[k]], [0, 0]), ('add', at, w, one), right)
                put('a record taken away, with the sizes put right', ('order', [r, stop[k]], []), ('add', at, w, -one), right)
                put('a record taken away, the sizes left', ('order', [r, stop[k]], []))
            for k in sorted(rnd.sample(range(at, end), 150)):
                put('one byte at a random place of the list changed', ('put', k, '%02x' % rnd.choice([c for c in range(256) if c != data[k]])))
        del data
        count, texts, odd = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), []
        behind = []
        for (_, what, steps), how, got in pool.imap(damaged_long, jobs, chunksize=4):
            if how == 'refused':
                count[what]['refused'] += 1
                texts[what][got] += 1
                continue
            if how == 'named' and got:
                count[what]['named as ' + got] += 1
                continue
            gone, new, other, notes, good = got if how == 'read' else ((), (), (), (), {})
            here = {l for l, _ in (*gone, *new, *other)} <= {CONTACTS}
            if 'number of a line' in what or 'random place' in what and here and len(gone) == len(new) == 1 and not other:
                ok, t = here and len(gone) == len(new) == 1 and not other, 'read, and the line has another number'
            elif what == 'a record taken away, with the sizes put right':
                ok, t = {l for l, _ in (*gone, *new)} == {CONTACTS} and len(gone) == 1 and not new and all(x == ('file', 'bytes') or x[0] == CONTACTS and x in good for x in other), 'read as if this line had been deleted'
                if ok and len(other) > 1:
                    behind += [x[1] for x in other if x[0] == CONTACTS]
            elif 'random place' in what:
                ok, t = not gone and not new and (len(other) == 1 and here or notes and not other), 'read, and one line has another value' if other else 'read, with a note'
            else:
                ok, t = False, 'READ'
            count[what][t if ok else 'NOT NOTICED: ' + t] += 1
            odd += [] if ok else ['%s: %s: gone %s, new %s, other %s' % (what, steps, gone[:3], new[:3], other[:3])]
        say('   %s (%d lines, %d bytes): %d copies' % (name, n, size, len(jobs)))
        for what, c in count.items():
            say('      %s: %d: %s' % (what, sum(c.values()), ', '.join('%s %d' % x for x in sorted(c.items()))))
        say('      why refused: ' + '; '.join('%s (%d)' % x for x in sorted(sum(texts.values(), collections.Counter()).items(), key=lambda x: (-x[1], x[0]))))
        if behind:
            say('      with a line taken away, the export of all others is the same; the window of line %s is another one: it is an All Call, and what is shown there depends on the other contacts (layout)' % ', '.join(map(str, sorted(set(behind)))))
        for x in odd[:12]:
            say('      ' + x)
        bad |= bool(odd)
    return bad


def missing_place(n, there, all_=()):
    """where a line would be among those that are offered; all_: lines that are there too, but aren't offered"""
    return 'no line' if n < 1 else ('before' if n < min(there) else 'behind' if n > max(there) else 'between') + (', not offered' if n in all_ else '')


# the boxes that show a line of another list -> (list, first letter of the Channel Type of the lines that are offered, what the box shows with an empty list, what it shows for a line that is missing in a list with others; None: see what the pictures have, 'first': the first line). The texts were read from pictures: the box of R5toneBot and R5ToneEot says "customize" with an empty list (needed-channel-08-0), that of Scan List "None" (wanted2-03-a-after-08)
NAMES_LINE = {**{k: (l, kind, '') for k, (_, l, kind, _) in DROP.items()}, 'Channel: Scan List': ('ScanList', None, 'None'), 'Channel: R5toneBot': ('5ToneEncode', None, 'customize'), 'Channel: R5ToneEot': ('5ToneEncode', None, 'customize'), 'Channel: DTMF ID': ('DTMFEncode', None, ''), 'Channel: 2Tone ID': ('2ToneEncode', None, ''),
              'Channel: 5Tone ID': ('5ToneEncode', None, ''), 'Channel: 2TONE Decode': ('2Tone decode', None, ''), 'Scan List: Priority Channel 1': ('Channel', None, 'Off'), 'Scan List: Priority Channel 2': ('Channel', None, 'Off'), 'Alarm Setting: Analog Emergency ID': ('DTMFEncode', None, '')}
SAME_FOR_ALL = {'APRS: Report Channel %d' % k: 'Current Channel' for k in range(1, 9)}   # one text for each line that is missing: pictures wanted-08-c-81, -d-82, -e-82, in front, behind and between
CHOICES_LEFT = {'Channel: R5toneBot', 'Channel: R5ToneEot'}   # there is something to choose with an empty list too. Pictures asked4-a5-e-first-*, -f-first-*: `customize` for 0, 1, 2, 3, 5, 50, 64, 98 and 99; the bundle notes (A5) say the same for every number
# what a box shows for a line that isn't there or isn't offered, in a list with others. Looked at, for each box: the pictures named in `samples` of part 10 and in the layout. 'first': the first line that is offered
MISSING_TEXT = {**dict.fromkeys(('AM/FM: FM Work Channel', 'Other: Priority Zone A', 'Other: Priority Zone B', 'Power-on: Startup Zone A', 'Power-on: Startup Zone B', 'Work Mode: MEM Zone(A)', 'Work Mode: MEM Zone(B)', 'Auto repeater: Roaming Zone', 'Alarm Setting: Analog Emergency Channel', 'Alarm Setting: Digital Emergency Channel',
                                 'Alarm Setting: Analog Emergency ID', 'Channel: R5toneBot', 'Channel: R5ToneEot', 'Channel: 2TONE Decode', 'AM/FM: AM Work Channel', 'Channel: Radio ID', 'Channel: DTMF ID', 'Channel: 2Tone ID', 'Channel: 5Tone ID'), 'first'), **SAME_FOR_ALL, 'Scan List: Priority Channel 1': 'Off', 'Scan List: Priority Channel 2': 'Off'}   # Priority Channel 2: asked5-5-a-first-007, asked5-5-c-first-007, a channel between two others is gone
# source: picture program-only-ok-alarm-filled-entered-0.png: with baseline-filled open, line 1 is a digital channel, the first analog one is line 2, and the box shows this one
SEEN_BEFORE_OK = {('Alarm Setting: Analog Emergency Channel', 'before, not offered')}


# the places of a missing channel for which an export has a Priority Channel, 1 or 2; its cell is empty. In front: edit-channel-delete-1, asked4-a4-b; between: asked4-a4-c, asked5-5-a to -d; 2 in front of all others: in none
PRIORITY_GONE = {('1', 'before'), ('1', 'between'), ('2', 'between')}


def box_of(name):
    """(list whose records have it or None, place, bytes, code of line 1, codes with a word) of a box"""
    for l, fields in [(None, LAYOUT['fields'])] + [(l, x['fields']) for l, x in LAYOUT['lists'].items()]:
        for f in fields:
            if f['window'] + ': ' + f['field'] == name:
                e = f['enc']['cases']['1'] if name == 'Alarm Setting: Analog Emergency ID' else f['enc'] if f['enc'] and f['enc']['as'] in ('line', 'ref') else LAYOUT['lists'][l]['columns'][f['column']]['enc']   # the Emergency ID: with Analog ENI Type Select on DTMF
                return l, e['at'], e.get('w', 1), e['first'], e['words']
    raise SystemExit('no box ' + name)


def to_choose(F, name):
    l, kind, _ = NAMES_LINE[name]   # line 1 of AM Air is offered without a record too: picture asked5-1-d1-first-002, AM Work Channel 1, with no record in that list
    last = {'Channel': 4000, 'FM': 100, 'AMAir': 100}.get(l, 10**6) if not name.startswith('Scan List: ') and name not in SAME_FOR_ALL else 10**6   # Report Channel offers Channel VFO A and B if they are digital
    return [p for p in sorted({*F.lists[l], *([1] if l == 'AMAir' else [])}) if p <= last and (not kind or F.cell(l, p, 4).startswith(kind))]


def setting_of(F, name):
    """the text of a setting that is there once"""
    v = F.field(next(f for f in LAYOUT['fields'] if f['window'] + ': ' + f['field'] == name))
    return v['text'] if isinstance(v, dict) else v


def lines_in_pictures(x):
    """which numbers of lines that aren't there the opened windows of one sample had"""
    st, name, pics, _ = x
    shown, got = collections.defaultdict(set), set()
    for _, window, tab, row, _ in pics:
        shown[PLACES.get((window, tab), ('',))[0]].add(row)
    F = None
    for box in NAMES_LINE:
        w = box.split(': ')[0]
        if w not in shown:
            continue
        F = F or reader.File(LAYOUT, open(where_is(ROOT, st, 'samples', name + '.rdt'), 'rb').read())
        l, at, width, first, words = box_of(box)
        there = to_choose(F, box)
        for r in [F.lists[l][p] for p in shown[w] if p in F.lists[l]] if l else [None]:
            c = F.code({'at': at, 'w': width}, r)
            if box == 'Alarm Setting: Analog Emergency ID' and setting_of(F, 'Alarm Setting: Analog ENI Type Select') != 'DTMF':
                continue
            if str(c) not in words and c + 1 - first not in there:
                got.add((box, 'empty list', c) if not there else (box, 'others', missing_place(c + 1 - first, there, F.lists[NAMES_LINE[box][0]])))
    if 'AM Air' in shown and 1 in shown['AM Air'] and 1 not in (F or reader.File(LAYOUT, open(where_is(ROOT, st, 'samples', name + '.rdt'), 'rb').read())).lists['AMAir']:
        got.add(('AM Air', 'line 1', None))
    return got


def met_in_pictures(x):
    """what the opened windows of channels and zones of one sample had: which settings together, and which lines that aren't there"""
    st, name, pics, _ = x
    folder, got = where_is(ROOT, st, 'exports', name), set()
    lines = {w: {row for _, window, _, row, _ in pics if window == w} for w in ('channel', 'zone')}
    if not any(lines.values()) or not os.path.exists(os.path.join(folder, 'Channel.CSV')):
        return got
    C, T = ({int(r[0]): r for r in rows(os.path.join(folder, f + '.CSV'))[1:]} for f in ('Channel', '5ToneEncode'))
    head = rows(os.path.join(folder, 'Channel.CSV'))[0]
    at = {k: head.index(k) for k in ('Channel Type', 'Color Code', 'DMR MODE', 'Simplex', 'Reverse', 'Talk Around(Simplex)', '2TONE Decode', 'R5toneBot', 'R5ToneEot')}
    decode2 = None
    for p in lines['channel'] & set(C):
        r = {k: C[p][c] for k, c in at.items()}
        got.add(('Color Code', r['Color Code'], r['DMR MODE'], r['Simplex']))
        got.add(('Talk Around(Simplex)', r['Talk Around(Simplex)'], r['Reverse'], r['Channel Type'], r['DMR MODE'], r['Simplex']))
        for k in ('R5toneBot', 'R5ToneEot'):
            if T and r[k] != '100' and int(r[k]) + 1 not in T:
                got.add((k, missing_place(int(r[k]) + 1, T)))
        if decode2 is None:   # this list isn't exported
            decode2 = set(reader.File(LAYOUT, open(where_is(ROOT, st, 'samples', name + '.rdt'), 'rb').read()).lists['2Tone decode'])
        if decode2 and int(r['2TONE Decode']) not in decode2:
            got.add(('2TONE Decode', missing_place(int(r['2TONE Decode']), decode2)))
    return got


def with_settings(x):
    """a copy of a sample in which these bytes of some lines (of this list; without one: of channels) or of the settings that are there once are others -> what the reader gives for these lines"""
    name, l, puts = x
    data = bytearray(open(where_is(ROOT, 'main', 'samples', name + '.rdt'), 'rb').read())
    F = Where(LAYOUT, bytes(data), {})
    F.found = {at[0]: [] for _, at, _, _ in puts}
    F.parts(LAYOUT['structure'], 0, {})
    R = reader.File(LAYOUT, bytes(data))
    for line, at, w, code in puts:
        have = F.found[at[0]]
        order = sorted(R.lists[l or 'Channel']) if line else [None]
        if len(have) != len(order):
            raise SystemExit('%s: %s: %d places for %d lines' % (name, at, len(have), len(order)))
        p = have[order.index(line)] + at[1]
        data[p:p + w] = code.to_bytes(w, 'little')
    out = reader.decode(LAYOUT, bytes(data))
    lines = {line for line, _, _, _ in puts}
    return x, out['fields'] if l is None else {r['line']: r for r in out['lists'][l]['lines'] if r['line'] in lines}


# OK in one tab of Optional Setting can write boxes of its other tabs that nobody touched (wanted2-02-a to -f: nothing was chosen in the tabs Work Mode and AM/FM, and the file names the first line of the list for MEM Zone(A) and (B) and for FM Work Channel, not line 1 any more. Other windows had been confirmed there too, and lists were edited. But besides the imports, OK in Optional Setting is the only step that all samples have in common in which FM Work Channel or MEM Zone(B) came to the first line in this way: for the first also wanted2-03-a to -c, for the second rehearsal3-edited-01; an import alone leaves line 1 (records-FM-place-2, zonebox-1). The Priority Zones stay as they are in wanted2-02-e and -f). A step that changes the channels writes the two Emergency Channels
# (records-Channel-place-17, only an import: the file names line 17). A picture taken after such a step says nothing about a line that isn't there
WITH_CHANNELS = {'Alarm Setting: Analog Emergency Channel', 'Alarm Setting: Digital Emergency Channel'}


def before_ok(root):
    """[(box, case, picture, line that the box has to show or None)]: windows just before OK in which a box names a line that isn't there. The number is that of the baseline: nothing was entered in the box, its window hadn't been confirmed before, and no step before writes it. The lines are those of the import, or of the baseline, and those that a window made"""
    there, out, base = set(names_of(root, 'main', 'pictures')), [], {}
    boxes_ = collections.defaultdict(list)
    for box, (l, kind, _) in NAMES_LINE.items():
        own, at, width, first, words = box_of(box)
        if own is None:
            boxes_[box.split(': ')[0]].append((box, box.split(': ')[1], l, at, width, first, words))
    for b in ('new', 'filled'):
        F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', 'baseline-%s.rdt' % b), 'rb').read())
        base[b] = {box: (F.code({'at': at, 'w': width}), to_choose(F, box), sorted(F.lists[l])) for x in boxes_.values() for box, _, l, at, width, _, _ in x}
    made_by = {'zone': 'Zone', 'roamzone': 'RoamingZone', 'offset': 'AutoRepeaterOffsetFrequencys', 'fm': 'FM', 'am': 'AMAir'}
    for f in names_of(root, 'main', 'records'):
        rec = json.load(open(where_is(root, 'main', 'records', f), encoding='utf-8'))
        if rec.get('base') not in base:
            continue
        n, lists, done, edited, channels = -1, {}, set(), set(), False
        for st in rec['steps']:
            q = st.get('step') if isinstance(st, dict) else st
            if not q:
                continue
            if q[0] == 'import':
                lists.update({l: {int(r[0]) for r in rows_} for l, rows_ in q[1].items() if l in made_by.values()})
                channels |= 'Channel' in q[1]
            elif q[0] in ('edit', 'far', 'menu'):
                edited.add(q[1])
            if q[0] not in ('window', 'look'):
                done |= {q[1]} if q[0] in ('press', 'cells') else set()
                continue
            n += 1
            p, entered = '%s-entered-%d.png' % (f[:-5], n), {x[0] for x in (st.get('entered') if isinstance(st, dict) else None) or []}
            w = q[2] if q[1] == 'optional' else WINDOWS.get(q[1])
            for box, field, l, _, _, first, words in boxes_.get(w, ()) if q[1] not in done and p in there else ():
                code, offered, all_ = base[rec['base']][box]
                if field in entered or edited or l == 'Channel' and (channels or box not in WITH_CHANNELS):
                    continue
                offered = sorted(lists.get(l, offered))
                if str(code) not in words and code + 1 - first not in offered:
                    out.append((box, missing_place(code + 1 - first, offered, all_ if l == 'Channel' else ()) if offered else 'empty list', p, (q[1], q[2]), offered[0] if offered else None))
            if q[0] == 'window':
                done.add(q[1])
                channels |= q[1] == 'channel'
                if q[1] in made_by and q[3] != 'table':
                    l = made_by[q[1]]
                    lists.setdefault(l, set(next((x[2] for b, x in base[rec['base']].items() if NAMES_LINE[b][0] == l), ()))).add(q[3])
    return out


def shown_before_ok(root, pool, judge, odd):
    """the pictures of before_ok: does the reader know these boxes in these cases, and does the picture show the first line? -> what is to be said"""
    found, by = before_ok(root), collections.defaultdict(list)
    for box, case, p, _, _ in found:
        by[box, case].append(p)
    enc = {'%s: %s' % (f['window'], f['field']): f['enc']['cases']['1'] if f['field'] == 'Analog Emergency ID' else f['enc'] for f in LAYOUT['fields']}
    for (box, case), pics in sorted(by.items()):
        e = enc[box]
        known = 'empty' in e if case == 'empty list' else 'gone' in e and any(x.startswith(case) for x in e.get('gone_in', ()))
        if not known:
            odd.append('%s, %s: a picture shows it (%s), and the layout calls it unknown' % (box, case, pics[0]))
    # source: the pictures named here, taken just before OK. rehearsal3-edited-02-entered-1: the file names line 1, the zones are 3, 6, 11 and 27, and both boxes show the zone of line 3; Display mode was set, and the focus had moved; no box of a zone was touched. third-edited-02-entered-1: line 1 again, the zones are 2, 5, 21 and more, Default Startup Channel was set to Off, which it was before, and both boxes show the zone of line 2. The drawing in the box has to be the same as in the window that was opened again, when the file names just this line
    for name, tab, two, line in (('rehearsal3-edited-02', 'Work Mode', ('MEM Zone(A)', 'MEM Zone(B)'), 3), ('third-edited-02', 'Power-on', ('Startup Zone A', 'Startup Zone B'), 2)):
        F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', name + '.rdt'), 'rb').read())
        text, same = F.cell('Zone', line, 1), []
        for b in two:
            at, box = next(tuple(map(int, k.split(','))) for k, v in PLACES['optional', tab][1].items() if v == b and k[0] != 't'), '%s: %s' % (tab, b)
            draw = []
            for p in ('-entered-1.png', '-1.png'):
                w, h, R = png(where_is(root, 'main', 'pictures', name + p))
                _, _, bw, bh = next(x for x in boxes(R, w, h) if x[:2] == at)
                draw.append(drawing(R, *at, bw - 18, bh))
            same.append(draw[0] == draw[1] and draw[0] is not None and F.code(enc[box]) + 1 - enc[box]['first'] == line)
            if (name + '-entered-1.png', line) not in [(p, n) for b2, _, p, _, n in found if b2 == box]:
                odd.append('%s: the picture %s-entered-1.png isn\'t among those found: %s' % (box, name, [x for x in found if x[0] == box and x[4]]))
        if not all(same):
            odd.append('%s: the picture %s-entered-1.png: %s' % (' and '.join(two), name, same))
    name, box = 'rehearsal3-edited-02', 'Work Mode: MEM Zone(B)'
    text = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', name + '.rdt'), 'rb').read()).cell('Zone', 3, 1)
    # source: bundle notes, "The samples zonebox-1 and zonebox-2": no window was confirmed before the file was saved, none of the zones is on line 1, the file was opened again and the tab was photographed as soon as it had been clicked. The files name line 1 in both boxes, and both show the first zone. The text is compared with all others where the pictures are compared; here: the two boxes have the same drawing, and it isn't that of the other sample
    reopened = {}
    for sample, zones in (('zonebox-1', [4, 9, 15, 23]), ('zonebox-2', [17, 26, 40, 58, 142])):
        F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', sample + '.rdt'), 'rb').read())
        w, h, R = png(where_is(root, 'main', 'pictures', sample + '-first-002.png'))
        ok = sorted(F.lists['Zone']) == zones
        for b in ('MEM Zone(A)', 'MEM Zone(B)'):
            at = next(tuple(map(int, k.split(','))) for k, v in PLACES['optional', 'Work Mode'][1].items() if v == b and k[0] != 't')
            _, _, bw, bh = next(x for x in boxes(R, w, h) if x[:2] == at)
            reopened.setdefault(sample, []).append(drawing(R, *at, bw - 18, bh))
            e, got = enc['Work Mode: ' + b], reader.decode(LAYOUT, F.data)['fields']['Work Mode: ' + b]
            ok = ok and F.code(e) + 1 - e['first'] == 1 and got.get('line') == zones[0] and got.get('text') == F.cell('Zone', zones[0], 1)
            examples = e.get('gone_in_shown_by', {}).get('before', {'names': ()})   # names some examples, and how many pictures there are
            if sample + '-first-002' not in examples['names'] and examples.get('pictures', 0) <= len(examples['names']) and b == 'MEM Zone(B)':
                odd.append('%s: the layout doesn\'t name the picture %s-first-002 for a line in front of all zones' % (box, sample))
        if not ok or None in reopened[sample] or reopened[sample][0] != reopened[sample][1]:
            odd.append('%s: MEM Zone(A) and (B) aren\'t the first zone in the file, the reader or the picture' % sample)
    if reopened['zonebox-1'][0] == reopened['zonebox-2'][0]:
        odd.append('zonebox-1 and -2: the same drawing for two names')
    # every number in both boxes, in files with the zones 3, 5, 8 and 12, or 3, 6, 11 and 27, and in the two named above. (A) has pictures of a line in front of all and between two others; (B) has only pictures of a line in front of all; none has one behind the last
    for sample in ('wanted2-02-a', name, 'zonebox-1', 'zonebox-2'):
        F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', sample + '.rdt'), 'rb').read())
        zones = sorted(F.lists['Zone'])
        two = ('Work Mode: MEM Zone(A)', box)
        jobs = [(sample, None, [(None, enc[b]['at'], 1, c) for b in two]) for c in range(256)]   # the same number in both
        for x, got in pool.imap(with_settings, jobs, chunksize=16):
            n = x[2][0][3] + 1
            for b in two:
                line = n if n in zones else zones[0] if n < zones[0] or b != box and n < zones[-1] else None
                judge(b + ', a list with others', got[b], F.cell('Zone', line, 1) if line else None, 'line %d in %s' % (n, sample), n)
                if line and got[b].get('line') != line:
                    odd.append('%s, line %d in %s: the reader gives the line %s, it has to be %d' % (b, n, sample, got[b].get('line'), line))
    return '   Pictures just before OK in which a box of a window that is there once names a line that isn\'t there, because it is as the baseline has it: ' + '; '.join('%s, %s: %d (%s)' % (b, c, len(p), min(p)) for (b, c), p in sorted(by.items())) + '. `%s-entered-1.png` shows "%s" in MEM Zone(A) and (B), the zone of line 3. The windows of zonebox-1 and zonebox-2, opened again, show the first zone in both boxes, line 4 and line 17; the files name line 1' % (name, text)


def members_of(F, l, line):
    """the lines of the members of a zone or a scan list"""
    return F.members(next(c['enc'] for c in LAYOUT['lists'][l]['columns'] if c['enc']['as'] == 'refs'), F.lists[l][line])


def boxes_of_settings(root, pool, seen, judge, odd):
    """every box of a setting that is there once and that shows a line of another list: each number, in files whose lists have lines in front, between and behind that aren't there, or that aren't offered. Given is what a picture has, for just this box and this case"""
    before = {(box, case) for box, case, _, _, _ in before_ok(root)} | SEEN_BEFORE_OK
    some = {(b, place) for b, what, place in seen if what == 'others'} | before
    eni = next(f['enc'] for f in LAYOUT['fields'] if f['window'] + ': ' + f['field'] == 'Alarm Setting: Analog ENI Type Select')
    files = {'Channel': ('asked4-a6-b', 'wanted-08-d'), 'Zone': ('wanted2-02-a', 'zonebox-2'), 'FM': ('asked4-a7-a', 'asked4-a7-b'), 'AMAir': ('asked4-a7-f',), 'RoamingZone': ('asked4-a3-b-1', 'wanted-08-d'), 'AutoRepeaterOffsetFrequencys': ('asked4-a7-m',), 'DTMFEncode': ('asked4-a6-k',)}
    jobs, want, tries, have = [], [], {}, set(names_of(root, 'main', 'samples'))
    for box, (l, _, _) in NAMES_LINE.items():
        own, at, w, first, words = box_of(box)
        for sample in files.get(l, ()) if own is None else ():
            if sample + '.rdt' not in have:
                continue
            F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', sample + '.rdt'), 'rb').read())
            there, all_, column = to_choose(F, box), F.lists[l], 1
            if not there:
                continue
            number = l in ('FM', 'AMAir', 'DTMFEncode')   # these boxes show the number of the line
            ends = {c for n in (*there, *all_) for c in (n - 1, n, n + 1, n + 2)} | set(range(40)) | {max(all_) + 200}
            for c in range(256) if w == 1 else sorted(ends):   # of two bytes: every line that is there, and those beside it
                n = c + 1 - first
                place = None if str(c) in words or n in there else missing_place(n, there, all_)
                line = n if place is None else there[0] if MISSING_TEXT.get(box) == 'first' else None
                e = words[str(c)] if str(c) in words else None if place is not None and (box, place) not in some else MISSING_TEXT[box] if line is None else str(line) if number else F.cell(l, line, column)
                tries.setdefault(sample, {}).setdefault(box, []).append(((None, at, w, c), e, n if place is not None else None, '%s in %s' % (place or 'line %d' % n, sample)))
    for sample, x in tries.items():   # the k-th try of all boxes in one copy
        more = [(None, eni['at'], 1, eni['texts'].index('DTMF') + eni['first'])] if 'Alarm Setting: Analog Emergency ID' in x else []
        for k in range(max(map(len, x.values()))):
            some_ = {box: y[k] for box, y in x.items() if k < len(y)}
            jobs.append((sample, None, [y[0] for y in some_.values()] + more))
            want.append(some_)
    for some_, (_, got) in zip(want, pool.imap(with_settings, jobs, chunksize=16)):
        for box, (_, e, n, about) in some_.items():
            judge(('%s, every number' % box) if not box.startswith('APRS') else 'APRS: Report Channels, every number', got[box], e, about, n)
    return '   Cases in which a picture shows a box of a setting whose line isn\'t there or isn\'t offered: ' + '; '.join('%s: %s' % (b, ', '.join(sorted(c for b2, c in some if b2 == b))) for b in sorted({b for b, _ in some if box_of(b)[0] is None}))


def missing_lines(root, pool, seen, judge, odd):
    """boxes that name a line that isn't there: with an empty list, in a list with others where the export has one text for each such line, and the lines that the export has without a record"""
    jobs, want = [], []

    def add(sample, box, lines, tries, more=()):
        """a copy of the sample for each number of `tries`, or for as many of them as there are lines: (number, what the box has to be or None, the cell of the export)"""
        l, at, w, first, _ = box_of(box)
        for k in range(0, len(tries), len(lines)):
            some = list(zip(lines, tries[k:k + len(lines)]))
            jobs.append((sample, l, [*((line, at, w, c) for line, (c, _, _) in some), *more]))
            want.append((box, [(line, c, e, export, c + 1 - first) for line, (c, e, export) in some]))
    kind = next(c['enc'] for c in LAYOUT['lists']['Channel']['columns'] if c['name'] == 'Channel Type')
    analog = int(next(c for c, t in kind['codes'].items() if t == 'A-Analog'))
    no_lines = {'RoamingZone': 'records-RoamingChannel-count-1'}   # the new codeplug has a line in this list
    for box, (list_, letter, text) in NAMES_LINE.items():
        l, at, w, first, words = box_of(box)
        empty = no_lines.get(list_, 'baseline-new')
        F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', empty + '.rdt'), 'rb').read())
        more = [(p, kind['at'], 1, analog) for p in to_choose(F, box)] if letter == 'D' else []   # there is no digital channel then
        if to_choose(F, box) and not more or l and l != 'Channel':
            continue   # no sample has these lists empty
        tries, known = [], {c for b, what, c in seen if (b, what) == (box, 'empty list')}
        if box == 'Alarm Setting: Analog Emergency ID':
            eni = next(f['enc'] for f in LAYOUT['fields'] if f['window'] + ': ' + f['field'] == 'Alarm Setting: Analog ENI Type Select')
            more = [(None, eni['at'], 1, eni['texts'].index('DTMF') + eni['first'])]
        for c in [*range(256 if w == 1 else 40)]:
            if str(c) in words:
                e = words[str(c)]
            elif not known or (box in CHOICES_LEFT or box in SAME_FOR_ALL) and c not in known and not (len(known) >= 8 and 0 in known):
                e = None
            else:
                e = SAME_FOR_ALL.get(box, text)
            tries.append((c, e, None))
        add(empty, box, [p for p in sorted(F.lists[l]) if p < 4001] if l else [None], tries, more)
    full = 'wanted-08-d'
    F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', full + '.rdt'), 'rb').read())
    for box, column in (('Channel: Radio ID', 2), ('Channel: Scan List', 1), ('Scan List: Priority Channel 1', 1), ('Scan List: Priority Channel 2', 1)):
        l, at, w, first, words = box_of(box)
        q, there = NAMES_LINE[box][0], to_choose(F, box)
        some, tries = {(b, place) for b, what, place in seen if what == 'others'}, []
        for c in range(256 if w == 1 else max(p for p in there if p < 4001) + 6):
            n = c + 1 - first
            t = words.get(str(c)) or (F.cell(q, n, column) if n in there else None)
            place = missing_place(n, there) if t is None else None   # the export of Priority Channel 1: edit-channel-delete-1 and -1-2 have a line in front of all others, asked4-a4-c one between two others, and it is empty
            shown = F.cell(q, there[0], column) if MISSING_TEXT.get(box) == 'first' else NAMES_LINE[box][2]
            # the export of Radio ID with no line in front of all others: asked5-3-c to -g, an empty cell, and the box has the first Radio ID
            tries.append((c, t if t is not None or (box, place) not in some else shown, t if t is not None else '' if (box[-1], place) in PRIORITY_GONE and box.startswith('Scan') or box == 'Channel: Radio ID' and place == 'before' else {}))
        add(full, box, [p for p in sorted(F.lists[l]) if p < 4001 or l != 'Channel'], tries)
    for (sample, l, _), (box, some), (_, got) in zip(jobs, want, pool.imap(with_settings, jobs, chunksize=8)):
        what = '%s, %s' % (box if not box.startswith('APRS') else 'APRS: Report Channels', 'a list with others' if sample == full else 'nothing to choose')
        for line, code, e, export, n in some:
            if box.startswith('Scan List: ') and n in F.lists['Channel'] and n not in members_of(F, 'ScanList', line):   # no picture shows one, and no export has one: see no_member
                e, n, export = None, None, export if export is None else {}
            judge(what, got[line]['fields'][box] if l else got[box], e, 'number %d in %s' % (code, sample), n)
            if export is not None:   # what the export has: its text, or {}: unknown there too
                c = next(f['column'] for f in LAYOUT['lists'][l]['fields'] if f['window'] + ': ' + f['field'] == box)
                have = got[line]['export'][c]
                if have != export and not (export == {} and isinstance(have, dict) and 'unknown' in have):
                    odd.append('%s, number %d: the cell of the export is %s' % (box, code, show(have)))
    # source: the pictures asked4-a7-f-first-001 and -g-first-001: the window of AM Air, line 1, after this line was deleted or cut: 108.00000, Add, and the name that the export has
    name = 'edit-am-delete-1'
    one = next(r for r in reader.decode(LAYOUT, open(where_is(root, 'main', 'samples', name + '.rdt'), 'rb').read())['lists']['AMAir']['lines'] if r['line'] == 1)
    E = rows(os.path.join(where_is(root, 'main', 'exports', name), 'AMAir.CSV'))[1]
    for k, t in (('Frequency[MHz]', '108.00000'), ('Scan', 'Add'), ('Name', E[3].split('\0')[0].rstrip(' '))):
        judge('AM Air, line 1 without a record', one['fields'].get('AM Air: ' + k), t if ('AM Air', 'line 1', None) in seen else None, k)
    if one['export'] != E or len(one['fields']) != 3:
        odd.append('AM Air, line 1 without a record: the export is %s, the fields are %s' % (one['export'], sorted(one['fields'])))


def zones_in_pictures(x):
    """the cases of the boxes A Channel and B Channel in the windows of zones of one sample: (box, case, is a member there?, the number of the line if it is there but no member)"""
    st, name, pics, _ = x
    lines, got = {row for _, window, _, row, _ in pics if window == 'zone'}, set()
    F = reader.File(LAYOUT, open(where_is(ROOT, st, 'samples', name + '.rdt'), 'rb').read()) if lines else None
    for z in lines:
        for box in ('Zone: A Channel', 'Zone: B Channel') if z in F.lists['Zone'] else ():
            _, at, w, first, _ = box_of(box)
            n, all_, there = F.code({'at': at, 'w': w}, F.lists['Zone'][z]) + 1 - first, members_of(F, 'Zone', z), F.lists['Channel']
            if n not in there or n not in all_:
                got.add((box, 'no member' if n in there else missing_place(n, there) if there else 'empty list', any(m in there for m in all_), n if n in there else None))
    return got


def zone_boxes(root, pool, seen, judge, odd):
    """A Channel and B Channel: every number in zones of several files"""
    # source: the pictures asked4-a3-*-first-* and -a9-c-first-004, looked at. A Channel: the line is missing between two others, and the first member that is there is also the lowest one, the next higher one and the next one behind it in all three pictures; empty without any member. B Channel: the first member that is there, missing in front (never as a member with others in front of it) or between; the channel of line 1, which is no member: the first member, empty without any
    jobs, want, have = [], [], set(names_of(root, 'main', 'samples'))
    for sample in ('wanted2-02-a', 'asked4-a3-b-1', 'asked4-a3-c-1', 'asked4-a3-d', 'asked4-a9-c', 'third-edited-09'):
        if sample + '.rdt' not in have:
            continue
        F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', sample + '.rdt'), 'rb').read())
        there = F.lists['Channel']
        for box in ('Zone: A Channel', 'Zone: B Channel'):
            _, at, w, first, _ = box_of(box)
            tries = {}   # zone -> what is tried there: the k-th ones of all zones go into one copy
            for z in sorted(F.lists['Zone'])[-6:]:
                all_ = members_of(F, 'Zone', z)
                M = [m for m in all_ if m in there]
                near = sorted(all_ + [q for m in all_ for q in (m - 1, m + 1)] + [1, 2, max(p for p in there if p < 4001) + 3])
                for n in sorted({n for n in near if n > 0}):
                    place = None if n in there and n in all_ else 'no member' if n in there else missing_place(n, there)
                    e = None
                    if place is None:
                        e = F.cell('Channel', n, 1)
                    elif (box, place, bool(M), n if n in there else None) in seen:
                        behind = next((m for m in all_[all_.index(n):] if m in there), None) if n in all_ else None
                        also = {behind} - {None} if box == 'Zone: B Channel' and place == 'before' and M else set()
                        e = '' if not M else F.cell('Channel', M[0], 1) if also <= {M[0]} else None
                    tries.setdefault(z, []).append((n - 1 + first, e, n if place not in (None, 'no member') else None, 'zone %d in %s, line %d (%s), members %s' % (z, sample, n, place, all_[:6])))
            for k in range(max(map(len, tries.values()))):
                some = {z: x[k] for z, x in tries.items() if k < len(x)}
                jobs.append((sample, 'Zone', [(z, at, w, x[0]) for z, x in some.items()]))
                want.append((box, some))
    for (box, some), (_, got) in zip(want, pool.imap(with_settings, jobs, chunksize=8)):
        for z, (_, e, n, about) in some.items():
            judge(box, got[z]['fields'][box], e, about, n)


def no_member(root, pool, judge, odd):
    """the cells with one channel of a zone or a scan list: a channel that is there but is none of the members. Has an export such a cell? Then a number of every kind in copies of some files"""
    many = {}
    for l in ('Zone', 'ScanList'):
        cols = [c['name'] for c in LAYOUT['lists'][l]['columns']]
        members = next(k for k, c in enumerate(LAYOUT['lists'][l]['columns']) if c['enc'] and c['enc']['as'] == 'refs')
        for k in (k for k, c in enumerate(LAYOUT['lists'][l]['columns']) if c['enc'] and c['enc']['as'] == 'ref' and c['enc']['column'] == 1):
            outside, rows = 0, 0
            for name in names_of(root, 'main', 'samples'):
                path = os.path.join(where_is(root, 'main', 'exports', name[:-4]), l + '.CSV')
                for r in list(csv.reader(open(path, encoding='cp1252', newline='')))[1:] if os.path.exists(path) else ():
                    rows += 1
                    outside += r[k] not in ('', 'Off', 'Current Channel', *r[members].split('|'), r[members])
            many[l, k] = outside, rows
    for sample, l in (('asked4-a3-b-1', 'Zone'), ('wanted2-02-a', 'Zone'), ('asked4-a4-c', 'ScanList'), ('third-edited-09', 'ScanList'), ('third-edited-09', 'Zone')):
        if sample + '.rdt' not in names_of(root, 'main', 'samples'):
            continue
        F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', sample + '.rdt'), 'rb').read())
        there = [k for k in sorted(F.lists['Channel']) if k <= 4000]
        for k, (outside, _) in ((k, x) for (q, k), x in many.items() if q == l):
            e, more = LAYOUT['lists'][l]['columns'][k]['enc'], [q for q in (k + 1, k + 2) if LAYOUT['lists'][l]['columns'][q]['enc']['as'] == 'ref' and LAYOUT['lists'][l]['columns'][q]['enc']['at'] == LAYOUT['lists'][l]['columns'][k]['enc']['at']]
            z = sorted(F.lists[l])[-1]
            all_ = members_of(F, l, z)
            some = sorted({*[m for m in all_ if m in there], *[m for m in there if m not in all_][:6], there[-1]})
            jobs = [(sample, l, [(z, e['at'], e['w'], n - 1 + e['first'])]) for n in some]
            for n, (_, got) in zip(some, pool.imap(with_settings, jobs)):
                known = n in all_ or outside
                for q in (k, *more):
                    judge('%s, column %d, a channel that is there' % (l, q), got[z]['export'][q], F.cell('Channel', n, LAYOUT['lists'][l]['columns'][q]['enc']['column']) if known else None, 'line %d in line %d of %s, members %s' % (n, z, sample, all_[:6]))
    return '   Is a channel that one cell names a member of its zone or scan list? Cells of the exports with another one: ' + '; '.join('%s, column %d: %d of %d' % (*q, *x) for q, x in many.items()) + '. Where no export has one, the reader has to say unknown'


def without_number(root, pool, judge, odd):
    """the boxes AES Digital Encryption and ARC4 Encryption Code of a channel, every line of the table"""
    # source: the pictures asked4-a5-g-first-002 and -005, -h-first-002 and -005, looked at: `Off` for line 3, whose number was set to Off, between two lines with a number. The key of the AES line is still in the file; the box Encryption ID of the ARC4 line was empty when that window was confirmed. In front of all lines with a number: asked5-1-a3-first-016 and -017, behind them: asked5-1-c1-first-016 and -017, with no number in the table: asked5-1-d2-2-first-016 and -017: `Off` too, with the key still there for AES and the box empty for ARC4. An AES line that never had a key is in no picture
    for sample, channel in (('asked4-a5-g', {'AES': 4, 'ARC4': 26}), ('asked4-a5-h', {'AES': 3, 'ARC4': 25})):
        if sample + '.rdt' not in names_of(root, 'main', 'samples'):
            continue
        F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', sample + '.rdt'), 'rb').read())
        rec = in_older_words(json.load(open(where_is(root, 'main', 'records', sample + '.json'), encoding='utf-8')))
        for kind, box, window in (('AES', 'Channel: AES Digital Encryption', 'aes'), ('ARC4', 'Channel: ARC4 Encryption Code', 'arc4')):
            number = {}
            for q in (s['step'] for s in rec['steps'] if s['step'][0] == 'window' and s['step'][1] == window):
                number.update({q[3]: e[1] for e in q[4] if e[0] in ('Encryption Id', 'No.')})
            there = [k for k, t in number.items() if isinstance(t, str)]
            e = next(f['enc'] for f in LAYOUT['lists']['Channel']['fields'] if f['window'] + ': ' + f['field'] == box)
            jobs = [(sample, 'Channel', [(channel[kind], e['at'], 1, n)]) for n in range(11)]
            for (_, _, puts), (_, got) in zip(jobs, pool.imap(with_settings, jobs)):
                n = puts[0][3]
                known = not n or n in number and n not in there or kind == 'ARC4'
                judge(box, got[channel[kind]]['fields'][box], number[n] if n in there else 'Off' if known else None, 'line %d in %s' % (n, sample))

VFO_WHY = 'no picture shows the window of this line (Channel VFO A or B) in this case'
VFO_FILES = ('column-all-1', 'column-vfo-a-1', 'column-vfo-a-2', 'column-vfo-a-3', 'column-vfo-b-1', 'column-vfo-b-2', 'column-vfo-b-3', 'wanted-08-d', 'wanted-08-e', 'records-Channel-count-3999', 'records-Channel-count-4000', 'wanted3-02-ad25-random', 'rehearsal3-random-01', 'third-edited-03', 'third-edited-05')
VFO_NAMES = {'Channel: Radio ID': 'RadioIDList', 'Channel: DTMF ID': 'DTMFEncode', 'Channel: 2Tone ID': '2ToneEncode', 'Channel: 5Tone ID': '5ToneEncode', 'Channel: R5toneBot': '5ToneEncode', 'Channel: R5ToneEot': '5ToneEncode', 'Channel: 2TONE Decode': '2Tone decode', 'Channel: Scan List': 'ScanList', 'Channel: Receive Group List': 'ReceiveGroupCallList'}   # the boxes that show a line of another list: any line that is there counts as seen

def vfo_lines(root, pool, judge, odd):
    """the windows of the lines 4001 and 4002 of the channels: is a field known there just where the pictures of these two lines say so, nowhere else unknown for this reason, and is every cell of the export given? -> what is to be said"""
    pics = {(n, row): p for _, n, ps, _ in all_pictures(root) for p, window, _, row, _ in ps if window == 'channel' and row in VFO_LINES}
    free = copy.deepcopy(LAYOUT)
    free['lists']['Channel'].pop('window_lines')   # what the reader gives by the rules of the other channels
    text = lambda v: v.get('text', v.get('unknown')) if isinstance(v, dict) else v

    def read(name):
        """(the lines with and without the entry of the layout, the whole output, the reader)"""
        data = open(where_is(root, 'main', 'samples', name + '.rdt'), 'rb').read()
        out = reader.decode(LAYOUT, data)
        return {p: r for r in out['lists']['Channel']['lines'] for p in [r['line']]}, {r['line']: r for r in reader.decode(free, data)['lists']['Channel']['lines'] if r['line'] in VFO_LINES}, out, reader.File(LAYOUT, data)

    encs = {f['window'] + ': ' + f['field']: f['enc'] or LAYOUT['lists']['Channel']['columns'][f['column']]['enc'] for f in LAYOUT['lists']['Channel']['fields']}

    def like(F, p, k, v):
        """what of a field has to be as in a picture: the text and the part of the rule that gives it, or the case of a line of another list"""
        r = F.lists['Channel'][p]
        if k not in VFO_NAMES:
            e = encs[k]
            return text(v), F.which(e, F.value(e['of'], r), r) if e['as'] == 'shown_by' else F.code(e, r) if e['as'] == 'case' else min(F.code(e, r), 1) if e['as'] == 'table_line' else None
        _, at, w, first, words = box_of(k)
        c, L = F.code({'at': at, 'w': w}, r), F.lists[VFO_NAMES[k]]
        n = c + 1 - first
        return 'the word ' + words[str(c)] if str(c) in words else 'there' if n in L else 'no line' if n < 1 else 'empty list' if not L else missing_place(n, L)
    seen = collections.defaultdict(set)   # of both lines
    for n, p in sorted(pics):
        lines, plain, _, F = read(n)
        for k, v in lines[p]['fields'].items():
            seen[k].add(like(F, p, k, plain[p]['fields'][k]))
            judge('Channel, the window of the lines 4001 and 4002', v, text(plain[p]['fields'][k]), '%s, line %d, %s' % (n, p, k))

    def known(k, x):
        """a box with three different texts in pictures, or with all that it can have, follows the rule of the other channels for every text, where the same part of the rule gave one of them; else only what was seen"""
        if x in seen[k] or k in VFO_NAMES:
            return x in seen[k]
        e = encs[k]['of'] if encs[k]['as'] == 'shown_by' else encs[k]
        every = 2 if e['as'] == 'tick' else len(e['texts']) if e['as'] == 'choice' else len(set(e['codes'].values())) if e['as'] == 'table' else None
        texts = {t for t, _ in seen[k]}
        return (len(texts) >= 3 or len(texts) == every) and x[1] in {part for _, part in seen[k]}
    given = 0
    for name in VFO_FILES:
        lines, plain, out, F = read(name)
        E = {int(r[0]): r for r in rows(os.path.join(where_is(root, 'main', 'exports', name), 'Channel.CSV'))[1:]}
        every = {'%s: %s' % (f['window'], f['field']) for f in LAYOUT['lists']['Channel']['fields']}
        for p in VFO_LINES:
            if set(lines[p]['fields']) != every:
                odd.append('%s, line %d of the channels: the fields are %s' % (name, p, sorted(lines[p]['fields'])[:5]))
            for k, v in lines[p]['fields'].items():
                w = plain[p]['fields'][k]
                told = known(k, like(F, p, k, w)) and not (isinstance(w, dict) and 'unknown' in w)
                given += not told
                if told or not (isinstance(w, dict) and 'unknown' in w):   # else it is unknown for another reason
                    judge('Channel, the window of the lines 4001 and 4002', dict(v, missing_line=None) if isinstance(v, dict) and 'unknown' in v else v, text(w) if told else None, '%s, line %d, %s' % (name, p, k))
            if [c for c, t in zip(lines[p]['export'], E[p]) if c != t and not isinstance(c, dict)] or len(lines[p]['export']) != len(E[p]):
                odd.append('%s, line %d of the channels: the cells of the export are otherwise' % (name, p))
        other = [r['line'] for l, x in out['lists'].items() for r in x['lines'] if (l, r['line']) not in {('Channel', p) for p in VFO_LINES} and VFO_WHY in json.dumps(r)]
        if other or VFO_WHY in json.dumps([out['fields'], out['tables']]):
            odd.append('%s: unknown for this reason in other places too: %s' % (name, other[:5]))
    if not given or not pics:
        odd.append('the lines 4001 and 4002: %d pictures, %d unknown values: this test says nothing' % (len(pics), given))
    return '   Lines 4001 and 4002 of the channels: %d pictures of their windows (%s). In these samples every field has to be given; in %d others every field that is as in a picture of one of the two lines, or that follows the rule of the other channels for all its texts, and no other one; that were %d unknown ones. Every cell of the export has to be as the CPS has it.' % (len(pics), ', '.join('%s line %d' % x for x in sorted(pics)), len(VFO_FILES), given)


CALL_WORDS = {'Private Call': 'Person Call', 'Group Call': 'Group Call', 'All Call': 'All Call'}   # the type of a contact, and the word of the table Hot Key for it


def keys_in_pictures(x):
    """(Digi Call Type that the export has, what the contact is) of every hot key of a sample whose table was photographed"""
    st, name, pics, _ = x
    if not any(window == 'hotkey' or '-keys-' in p for p, window, *_ in pics):
        return set()
    F, got = reader.File(LAYOUT, open(where_is(ROOT, st, 'samples', name + '.rdt'), 'rb').read()), set()
    C = {c['name'] or str(k): c['enc'] for k, c in enumerate(LAYOUT['lists']['HotKey_HotKey']['columns'])}
    there = F.lists['ContactTalkGroups']
    for r in F.lists['HotKey_HotKey'].values():
        n = F.code({'at': C['Call Object']['cases']['2']['at'], 'w': 2}, r)
        state = 'other' if F.code({'at': C['Call Object']['at']}, r) != 2 else 'none' if not n else 'empty list' if not there else F.cell('ContactTalkGroups', n, 3) if n in there else missing_place(n, there)
        if state == 'All Call' and call_case(contacts_of(F), 'ContactTalkGroups', n) not in BY_ITSELF:
            state += ', beside another one'
        got.add((C['Content']['codes'][str(F.code({'at': C['Content']['at']}, r))], state))
    return got


def hot_keys(root, pool, pictured, judge, odd):
    """the contact of a hot key: every type with no contact, one that is there, and one that isn't, in each place; and one line of keys that names what the columns 5 and 7 have in all lines"""
    # source: the pictures of the tables Hot Key of the samples third-edited-* and asked4-a2-*, looked at; no contact in front of all others: asked5-4-c, asked5-11-2b and -2d, behind them: asked5-4-d; the box Call Object and its cell are empty. Group Call, Person Call and All Call: the box shows the type of the contact that is there now, and Off with none, or with one that isn't there; the other types stay
    seen = set().union(*pool.imap_unordered(keys_in_pictures, pictured, chunksize=32))
    name = 'rehearsal3-random-01'   # its contacts are of all three types
    F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', name + '.rdt'), 'rb').read())
    C = {c['name'] or str(k): (k, c['enc']) for k, c in enumerate(LAYOUT['lists']['HotKey_HotKey']['columns'])}
    k, by = C['Call Object']
    e, there = by['cases']['2'], sorted(F.lists['ContactTalkGroups'])
    types = {t: int(c) for c, t in C['Content'][1]['codes'].items()}
    gap = [n for n in range(there[0], there[-1]) if n not in there]
    each = [next(n for n in there if F.cell('ContactTalkGroups', n, 3) == t) for t in CALL_WORDS if any(F.cell('ContactTalkGroups', n, 3) == t for n in there)]   # a contact of each type
    if len(each) < len(CALL_WORDS):
        odd.append('hot keys: %s has no contact of some type, so this test says too little' % name)
    jobs, want, keys = [], [], sorted(F.lists['HotKey_HotKey'])
    tries = [(t, n, place) for t in types for place, ns in (('none', [0]), ('there', each + there[-1:]), ('between', gap[:3]), ('behind', [there[-1] + 1, there[-1] + 300]), ('before', range(1, min(there[0], 4))), ('analog', range(5))) for n in ns]   # an analog key has the number of a QuickCall there: pictures of Off only, such as third-random-02-keys-0, keys 10 and 12
    for j in range(0, len(tries), len(keys) - 1):
        some = list(zip(keys[1:], tries[j:j + len(keys) - 1]))
        jobs.append((name, 'HotKey_HotKey', [x for key, (t, n, place) in some for x in ((key, by['at'], 1, 1 if place == 'analog' else 2), (key, e['at'], 2, n), (key, C['Content'][1]['at'], 1, types[t]))]))
        want.append(some)
    for some, (_, got) in zip(want, pool.imap(with_settings, jobs)):
        for key, (t, n, place) in some:
            about, r = 'key %d, %s, contact %d (%s)' % (key, t, n, place), got[key]
            text = 'Off' if place == 'none' or place == 'analog' and not n else 'QuickCall %d' % n if place == 'analog' else F.cell('ContactTalkGroups', n, 2) if place == 'there' else ''
            judge('Hot Key: Call Object', r['fields']['Hot Key: Call Object'], text, about, n)
            judge('Hot Key: Call Object, the export', r['export'][k], text, about, n)
            state = 'other' if place == 'analog' else F.cell('ContactTalkGroups', n, 3) if place == 'there' else place
            shown = None if (t, state) not in seen else t if t not in CALL_WORDS.values() else CALL_WORDS.get(state, 'Off')
            v = r['fields']['Hot Key: Digi Call Type']
            judge('Hot Key: Digi Call Type', dict(v, missing_line=None) if isinstance(v, dict) and 'unknown' in v else v, shown, about)
    # Content. source: the pictures asked5-10-3a-first-001 and -10-3b-first-001, looked at: Off, Group Call, Person Call and Call Tip have no texts, and the box shows `Off` with the number of a text of the type before too; All Call was only seen with no number. Hot Text and State Information: asked4-a8-a, asked4-a8-b, asked5-4-a to -d: `Off` for a text that isn't there, between two others; in front or behind in no picture
    tries = []
    for t, l in (('Off', None), ('Group Call', None), ('Person Call', None), ('Call Tip', None), ('All Call', None), ('Hot Text', 'PrefabricatedSMS'), ('State Information', 'HotKey_State')):
        have = F.lists[l] if l else {}
        for n in sorted({0, 1, 2, 9, 200, *(x + y for x in have for y in (-1, 0, 1))}):
            text = 'Off' if not n or not l and t != 'All Call' else None if not l else F.cell(l, n, 1) if n in have else 'Off' if missing_place(n, have) == 'between' else None
            tries.append((t, n, text))
    at = {'at': C['Content'][1]['at'], 'number': C['9'][1]['at']}
    for j in range(0, len(tries), len(keys) - 1):
        some = list(zip(keys[1:], tries[j:j + len(keys) - 1]))
        (_, got), = pool.imap(with_settings, [(name, 'HotKey_HotKey', [x for key, (t, n, _) in some for x in ((key, by['at'], 1, 2), (key, e['at'], 2, each[0]), (key, at['at'], 1, types[t]), (key, at['number'], 1, n))])])
        for key, (t, n, shown) in some:
            v = got[key]['fields']['Hot Key: Content']
            judge('Hot Key: Content', dict(v, missing_line=None) if isinstance(v, dict) and 'unknown' in v else v, shown, 'key %d, %s, number %d' % (key, t, n))
    name = 'third-edited-02'   # key 1 has to have a record
    F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', name + '.rdt'), 'rb').read())
    there = sorted(F.lists['ContactTalkGroups'])
    gap = [n for n in range(there[0], there[-1]) if n not in there]
    jobs = [(name, 'HotKey_HotKey', [(1, by['at'], 1, 2), (1, e['at'], 2, n)]) for n in [there[0], there[-1], *gap[:2], *range(1, there[0]), there[-1] + 1]]
    for (_, _, puts), (_, got) in zip(jobs, pool.imap(with_settings, jobs)):   # a line in front of all: the export of asked4-a2-i
        n = puts[1][3]
        c = [F.cell('ContactTalkGroups', n, q) if n in there else None if n > there[-1] else x for q, x in ((3, ''), (1, '-1'))]
        for q, x in zip((5, 7), c):
            judge('Hot Key: the columns that all lines take from key 1', got[1]['export'][q], x, 'contact %d, export[%d]' % (n, q), n)


ALL = '16777215'
BY_ITSELF = ('none', 'this line')   # no other All Call of Contact/Talk Groups has the number that the window shows for all


def contacts_of(F, lists=('ContactTalkGroups', CONTACTS)):
    """{list: {line: (number, type)}} of both lists of contacts, from the cells of the exports"""
    at = {l: [next(k for k, c in enumerate(LAYOUT['lists'][l]['columns']) if c['name'] == w) for w in ('Radio ID', 'Call Type')] for l in lists}
    return {l: {n: tuple(F.cell(l, n, k) for k in at[l]) for n in F.lists[l]} for l in lists}


def call_case(C, l, line):
    """where the number 16777215 stands in both lists, for an All Call in this line of this list. Source: the first pictures allcall-a to -j, looked at, and all others of an All Call (part 8 compares them): see the derivation"""
    there = {n: t for n, (number, t) in C['ContactTalkGroups'].items() if number == ALL}
    if set(there.values()) - {'All Call'}:
        return 'another type'
    if there:
        return 'several' if len(there) > 1 else 'this line' if line in there else 'another line'
    return 'none there, one here' if l == CONTACTS and any(number == ALL and n != line for n, (number, _) in C[l].items()) else 'none'


CALL_WINDOWS = {'contact': ('ContactTalkGroups', 'Contact/Talk Groups'), 'digital': (CONTACTS, 'Digital Contact List 1')}


def calls_in_pictures(x):
    """the windows of contacts of one sample: (list, what, type, case, is its own number the one that is shown for all?) and the same with the alert; and the types of the contacts that are friends, from the pictures of that table"""
    st, name, pics, _ = x
    rows = {(CALL_WINDOWS[w][0], row) for _, w, _, row, _ in pics if w in CALL_WINDOWS}
    friends = any(w == 'friend' for _, w, *_ in pics)
    if not rows and not friends:
        return set()
    F, got = reader.File(LAYOUT, open(where_is(ROOT, st, 'samples', name + '.rdt'), 'rb').read()), set()
    C = contacts_of(F)
    for l, n in rows:
        if n in C[l]:
            number, kind = C[l][n]
            case = call_case(C, l, n) if kind == 'All Call' else None
            alert = next(k for k, c in enumerate(LAYOUT['lists'][l]['columns']) if c['name'] == 'Call Alert')
            got |= {(l, kind, case, number == ALL), (l, 'alert', kind, 'by itself' if case in BY_ITSELF else case, F.cell(l, n, alert))}
    if friends:
        e = LAYOUT['lists'][FRIENDS[0]]['fields'][0]['enc']
        got |= {('friend', C[CONTACTS][n][1]) for r in F.lists[FRIENDS[0]].values() for n in [F.code(e, r) + 1 - e['first']] if n in C[CONTACTS]}
    return got


def with_contacts(x):
    """a copy of a sample in which some bits of some lines of several lists are others -> what the reader gives for these lists, and what the exports have of the contacts"""
    name, puts = x
    data = bytearray(open(where_is(ROOT, 'main', 'samples', name + '.rdt'), 'rb').read())
    F, R = Where(LAYOUT, bytes(data), {}), reader.File(LAYOUT, bytes(data))
    F.found = {at[0]: [] for _, _, at, _, _, _ in puts}
    F.parts(LAYOUT['structure'], 0, {})
    for l, line, at, w, mask, code in puts:
        p = F.found[at[0]][sorted(R.lists[l]).index(line)] + at[1]
        data[p:p + w] = (int.from_bytes(data[p:p + w], 'little') & ~mask | code).to_bytes(w, 'little')
    out = reader.decode(LAYOUT, bytes(data), at_once=False)
    return contacts_of(reader.File(LAYOUT, bytes(data))), {l: {r['line']: r for r in out['lists'][l]['lines']} for l in ('ContactTalkGroups', CONTACTS, 'HotKey_HotKey', FRIENDS[0])}


def all_calls(root, pool, small, judge, odd):
    """the windows of contacts, with the number 16777215 in no line, in one and in several lines of both lists; the hot keys that name such a contact; and friends of every type"""
    # source: the pictures allcall-*-first-*, late-edited-02-first-001 and -002 and the others of All Calls, looked at: if an All Call in another line of Contact/Talk Groups has the number 16777215, the boxes show `Group Call` and the number of the contact's own record, and nothing if that is 16777215 too; if it is this line, or none, `All Call` and 16777215. Call Alert: asked4-a11-b-first-*, -d-first-*: with a Group Call and an All Call `Ring` shows as `Online Alert` and `Online Alert` as `None`. What no picture shows is unknown
    seen, keys_seen = (set().union(*pool.imap_unordered(f, small, chunksize=32)) for f in (calls_in_pictures, keys_in_pictures))
    name = 'rehearsal3-random-01'   # it has both lists, hot keys and friends
    F, rnd = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', name + '.rdt'), 'rb').read()), random.Random(14)
    enc = {(l, c['name']): c['enc'] for l in ('ContactTalkGroups', CONTACTS, 'HotKey_HotKey') for c in LAYOUT['lists'][l]['columns']}
    types, alerts = [0, 16, 32], [0, 64, 128]
    lists = {l: sorted(F.lists[l]) for l in ('ContactTalkGroups', CONTACTS, 'HotKey_HotKey')}
    obj, content = enc['HotKey_HotKey', 'Call Object'], enc['HotKey_HotKey', 'Content']
    e_friend = LAYOUT['lists'][FRIENDS[0]]['fields'][0]['enc']
    friend_of = lambda r: F.code(e_friend, r) + 1 - e_friend['first']
    friends = {friend_of(r) for r in F.lists[FRIENDS[0]].values()}
    jobs = []
    for _ in range(4):
        for there, here in itertools.product(((), (32,), (32, 32), (0,), (16,), (32, 0), (16, 0)), (0, 1, 2)):   # the types of the contacts in Contact/Talk Groups that have the number, and how many have it in the other list
            puts = []
            for l, have in (('ContactTalkGroups', list(there)), (CONTACTS, [None] * here)):
                number, kind, alert = enc[l, 'Radio ID'], enc[l, 'Call Type'], enc[l, 'Call Alert']
                alert = alert.get('is', alert)
                holders = dict(zip(rnd.sample(lists[l], len(have)), have))
                for n in lists[l]:
                    t = holders.get(n)
                    puts += [(l, n, number['at'], 3, 0xffffff, 16777215 if n in holders else rnd.randrange(1, 16777000)), (l, n, kind['at'], 1, kind['mask'], rnd.choice(types + [32, 32]) if t is None else t), (l, n, alert['at'], 1, alert['mask'], rnd.choice(alerts))]
                if l == 'ContactTalkGroups':   # the keys name contacts: those with the number, and others
                    for k, n in zip(lists['HotKey_HotKey'], list(holders) * 3 + rnd.sample(lists[l], len(lists['HotKey_HotKey']))):
                        puts += [('HotKey_HotKey', k, obj['at'], 1, 255, 2), ('HotKey_HotKey', k, obj['cases']['2']['at'], 2, 0xffff, n), ('HotKey_HotKey', k, content['at'], 1, 255, int(rnd.choice([c for c, t in content['codes'].items() if t in CALL_WORDS.values()])))]
            jobs.append((name, puts))
    met = set()
    plain = lambda v: dict(v, missing_line=None) if isinstance(v, dict) and 'unknown' in v else v
    for (_, puts), (C, got) in zip(jobs, pool.imap(with_contacts, jobs)):
        code = {(l, n, tuple(at), mask): c for l, n, at, _, mask, c in puts}
        for l, window in CALL_WINDOWS.values():
            number_at, kind_at, e = enc[l, 'Radio ID']['at'], enc[l, 'Call Type']['at'], enc[l, 'Call Alert']
            e = e.get('is', e)
            for n, (number, kind) in C[l].items():
                if (number, kind) != (str(code[l, n, tuple(number_at), 0xffffff]), enc[l, 'Call Type']['codes'][str(code[l, n, tuple(kind_at), 48])]):
                    odd.append('contacts: %s, line %d: the exports have %s, %s' % (l, n, number, kind))
                case, own, v = call_case(C, l, n) if kind == 'All Call' else None, number == ALL, got[l][n]['fields']
                alert = e['codes'][str(code[l, n, tuple(e['at']), e['mask']])]
                alert = 'Online Reminder' if l == CONTACTS and n in friends and alert == 'Online Alert' else alert
                about = '%s, line %d: %s, %s, 16777215: %s' % (l, n, kind, number, case)
                met.add((l, kind, case, own))
                known = (l, kind, case, own) in seen
                judge(window + ': Call Type', v[window + ': Call Type'], (kind if case in (None, *BY_ITSELF) else 'Group Call') if known else None, about)
                judge(window + ': TG/DMR ID', plain(v[window + ': TG/DMR ID']), (number if case is None else ALL if case in BY_ITSELF else '' if own else number) if known else None, about)
                known = (l, 'alert', kind, 'by itself' if case in BY_ITSELF else case, alert) in seen
                judge(window + ': Call Alert', v[window + ': Call Alert'], (alert if kind == 'Private Call' else {'Ring': 'Online Alert', 'Online Alert': 'None'}.get(alert, alert)) if known else None, about + ', ' + alert)
        for k, r in ((k, got['HotKey_HotKey'][k]) for k in lists['HotKey_HotKey']):
            n, t = code['HotKey_HotKey', k, tuple(obj['cases']['2']['at']), 0xffff], content['codes'][str(code['HotKey_HotKey', k, tuple(content['at']), 255])]
            state = C['ContactTalkGroups'][n][1]
            if state == 'All Call' and call_case(C, 'ContactTalkGroups', n) not in BY_ITSELF:
                state += ', beside another one'
            judge('Hot Key: Digi Call Type, by the contact', plain(r['fields']['Hot Key: Digi Call Type']), CALL_WORDS[state] if (t, state) in keys_seen else None, 'key %d, %s, contact %d: %s' % (k, t, n, state))
        for k, r in got[FRIENDS[0]].items():
            n = friend_of(F.lists[FRIENDS[0]][k])
            number, kind = C[CONTACTS][n]
            judge('Friend List: TG/DMR ID', plain(r['fields']['Friend List: TG/DMR ID']), number if ('friend', kind) in seen else None, 'contact %d: %s' % (n, kind))
    miss = {(l, 'All Call', case, own) for l in lists if l in ('ContactTalkGroups', CONTACTS) for case, own in (('none', False), ('another line', False), ('several', False), ('several', True), ('another type', False), ('another type', True))} | {(CONTACTS, 'All Call', 'none there, one here', False), (CONTACTS, 'All Call', 'another line', True)}
    odd.extend('contacts: no copy has %s' % (x,) for x in sorted(miss - met, key=str))
    return '   Contacts, in %d copies of %s with other types, alerts and numbers; of an All Call the windows were seen with: %s' % (len(jobs), name, '; '.join('%s: %s' % (w, ', '.join(sorted({x[2] + (' (its own number is %s)' % ALL if x[3] else '') for x in seen if x[:2] == (l, 'All Call')}))) for l, w in CALL_WINDOWS.values()))


def not_pictured_part(root, pool, say):
    """Settings of a channel that no picture has together, and lines that are missing at a place that no picture has: does the reader say "unknown" just there? True if something is wrong"""
    seen = set().union(*pool.imap_unordered(met_in_pictures, [x for x in all_pictures(root) if os.path.getsize(where_is(root, x[0], 'samples', x[1] + '.rdt')) < 1000000], chunksize=32))
    C = LAYOUT['lists']['Channel']
    col = {c['name']: c['enc'] for c in C['columns']}
    codes = {k: {t: int(c) for c, t in col[k]['codes'].items()} if col[k]['as'] == 'table' else None for k in ('Channel Type', 'Reverse', 'Talk Around(Simplex)', 'Simplex')}
    code = lambda k, t: codes[k][t] if codes.get(k) else int(t)
    base = 'wanted-08-d'   # lines are missing in its lists of 5Tone codes and of channels
    F = reader.File(LAYOUT, open(where_is(root, 'main', 'samples', base + '.rdt'), 'rb').read())
    there = [p for p in sorted(F.lists['Channel']) if p < 4001]
    five, two = sorted(F.lists['5ToneEncode']), sorted(F.lists['2Tone decode'])
    want, jobs, k = {}, [], 0
    puts = []

    def add(what, settings, expect):
        nonlocal puts, k
        line = there[k % len(there)]
        puts += [(line, col[c]['at'], col[c].get('w', 1), v) for c, v in settings.items()]
        want[len(jobs), line] = what, settings, expect
        k += 1
        if k % len(there) == 0:
            jobs.append((base, 'Channel', puts))
            puts = []
    types, modes = sorted(codes['Channel Type']), ('0', '1', '2', '3')
    for mode, simplex, reverse in itertools.product(modes, ('Off', 'On'), ('Off', 'On')):
        pair = {'DMR MODE': int(mode), 'Simplex': code('Simplex', simplex), 'Reverse': code('Reverse', reverse)}
        for c in range(16 if reverse == 'Off' else 0):
            known = ('Color Code', str(c), mode, simplex) in seen
            add('Color Code', dict(pair, **{'Color Code': c}), ('0' if c == 15 and mode in '23' else str(c)) if known else None)
        for t, ticked in itertools.product(types, ('Off', 'On')):
            known = ('Talk Around(Simplex)', ticked, reverse, t, mode, simplex) in seen
            add('Talk Around(Simplex)', dict(pair, **{'Talk Around(Simplex)': code('Talk Around(Simplex)', ticked), 'Channel Type': codes['Channel Type'][t]}), (ticked == 'On' and reverse == 'Off') if known else None)
    for f, list_, first in (('R5toneBot', five, 0), ('R5ToneEot', five, 0), ('2TONE Decode', two, 1)):
        for c in range(256):
            n = c + 1 - first
            if c == 100 and not first:
                e = 'customize'
            elif n in list_:
                e = str(n)
            else:
                e = str(list_[0]) if (f, missing_place(n, list_)) in seen else None
            add(f, {f: c}, e)
    while puts:   # the last copy: filled with lines that stay as they are
        jobs.append((base, 'Channel', puts))
        puts = []
    count, odd = collections.defaultdict(collections.Counter), []

    def judge(what, v, e, about, n=None):
        t = v.get('text') if isinstance(v, dict) else v
        if e is None:
            ok = isinstance(v, dict) and 'unknown' in v and v.get('missing_line') == n
        else:
            ok = t == e and not (isinstance(v, dict) and 'unknown' in v)
        count[what]['unknown, as it has to be' if e is None and ok else 'given, as it has to be' if ok else 'OTHERWISE'] += 1
        odd.extend([] if ok else ['%s: %s: %s, the reader has %s' % (what, about, 'has to be ' + ('unknown' if e is None else str(e)), show(v))])
    for (i, x), (_, got) in zip(enumerate(jobs), pool.map(with_settings, jobs)):
        for line in {p[0] for p in x[2]}:
            what, settings, e = want[i, line]
            r = got[line]
            judge('Channel: ' + what, r['fields']['Channel: ' + what], e, settings, settings[what] + 1 - (what[0] == '2') if what[0] in '2R' else None)
            if what[0] in '2R' or what == 'Color Code':   # the export has the number of the file in each case
                have = r['export'][next(q for q, c in enumerate(C['columns']) if c['name'] == what)]
                if have != str(settings[what]):
                    odd.append('%s: the cell of the export is %s, the file has %s' % (what, show(have), settings[what]))
    small = [x for x in all_pictures(root) if os.path.getsize(where_is(root, x[0], 'samples', x[1] + '.rdt')) < 1000000]
    named = set().union(*pool.imap_unordered(lines_in_pictures, small, chunksize=32))
    missing_lines(root, pool, named, judge, odd)
    of_settings = boxes_of_settings(root, pool, named, judge, odd)
    zone_boxes(root, pool, set().union(*pool.imap_unordered(zones_in_pictures, small, chunksize=32)), judge, odd)
    without_number(root, pool, judge, odd)
    say(no_member(root, pool, judge, odd))
    say('   Settings of a channel that the opened windows of all samples have together, and the places of missing lines: from the exports. Copies of %s, baseline-filled, baseline-new and the samples named in the script get every combination and every number; the box has to be unknown where no picture has it, and given elsewhere:' % base)
    hot_keys(root, pool, small, judge, odd)
    say(all_calls(root, pool, small, judge, odd))
    vfo = vfo_lines(root, pool, judge, odd)
    left = shown_before_ok(root, pool, judge, odd)
    for w, c in sorted(count.items()):
        say('      %s: %s' % (w, ', '.join('%s: %d' % x for x in sorted(c.items()))))
    say(of_settings)
    say(vfo)
    say(left)
    for x in odd[:12]:
        say('      ' + x)
    return bool(odd) or len(count) < 7 or any('OTHERWISE' in c for c in count.values())


def main(argv):
    if len(argv) not in (3, 4):
        print(__doc__, file=sys.stderr)
        return 2
    root, layout = argv[1], argv[2]
    parts = argv[3] if len(argv) == 4 else '1234567890'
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
        seen_looks, odd_looks, lengths = collections.Counter(), [], []
        for (other, cols, rng, ls, looks), st, name, w, seen, u, o, lo, ne, nf, ns, na, no, pairs, pics, un, most in pool.imap(job, jobs, chunksize=16):
            contradicted += other
            for what, ok, text in looks:
                seen_looks[what] += 1
                odd_looks += [] if ok else [text]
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
            lengths += [(*most, st, name)] if most[1] > 1 else []
            total[st, set_of(root, st, name)].update(files=1, exports=ne, entries=nf, shown=ns, **{'with exports': ne > 0})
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
                if len(values[k]) < MANY:
                    values[k] |= v
        print('1. Files read and compared\n')
        for (st, added), c in sorted(total.items(), key=lambda x: (x[0][1], list(SETS).index(x[0][0]))):
            print('   %-17s %s: %d files, all read; %d of them with exports (%d lists); %d entries in windows compared%s' % (st, SETS[st] + SET_NAMES.get(added, ', ' + added), c['files'], c['with exports'], c['exports'], c['entries'], ', %d of them as the text that a box showed when the file was open again' % c['shown'] if c['shown'] else ''))
        if lengths:
            print('\n   Files with a list of more than %d lines, compared part by part: %s' % (SLICE, ', '.join('%s/%s: %d' % (st, name, n) for n, _, st, name in lengths)))
        print('\n   Looks at the window Channel before any key or click (table of the looks), the box Talk Around(Simplex): %d first ones, %d half a second later; the reader has another tick for %d. Export of the same channel: %d, otherwise: %d' % (seen_looks['first'], seen_looks['half_a_second_later'], sum('the table says' in x for x in odd_looks), seen_looks['export'], sum('the export has' in x for x in odd_looks)))
        for x in odd_looks[:20]:
            print('      ' + x)
        bad |= bool(odd_looks) or '1' in parts and not seen_looks['first']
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
        print('\n   Notes of the reader about unexpected things: %d' % len(notes))
        for x in notes[:10]:
            print('      %s/%s: %s' % x)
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
        twofold = {f['window'] + ': ' + f['field'] for x in LAYOUT['tables'].values() for f in x.get('fields', ()) if 'only_after' in ((f['enc'] or {}).get('other_unit') or {})}   # shows the number of the export or another one; only given where both are the same
        odd = sorted(x[False] if says else x[True] for (k, says), x in by.items() if k not in twofold and (False in x if says else False not in x))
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
        vfo = {k: n for (k, why), n in said.items() if VFO_WHY in why}   # each field of the window, in two lines of each file: said once for all of them
        for n in sorted(set(vfo.values())):
            some = [k for k in vfo if vfo[k] == n]
            print('   Channel, %d fields of the window: %d each, %s%s' % (len(some), n, VFO_WHY, '' if set(some) <= named else ' - NOT NAMED IN THE LAYOUT'))
        for (k, why), n in sorted(x for x in said.items() if VFO_WHY not in x[0][1]):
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
            print('   %6d%s %s' % (len(v), '+' if len(v) >= MANY else ' ', k))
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
        some = ['baseline-filled', next(n for s, n in every_file if s == 'main' and n.startswith('column-all'))] + [n for s, n in every_file if n == 'wanted3-02-ad12-random'] if '7' in parts else []
        for name in some:
            data = open(where_is(root, 'main', 'samples', name + '.rdt'), 'rb').read()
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
        if '7' in parts:
            bad |= damaged_friends(root, pool, print)
            bad |= long_part(root, pool, print)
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
            bad |= rounding_part(root, pool, print)
        print('\n10. What no picture shows\n')
        if '0' in parts:
            bad |= not_pictured_part(root, pool, print)
    print('\nResult: ' + ('NOT PASSED' if bad else 'passed'))
    return 1 if bad else 0


# source: the pictures: these boxes show a line of a list as it is when the file is opened, or a text that another setting of the line changes
NOT_ONE_TO_ONE = {'Channel: ' + f for f in ('Talk Around(Simplex)', 'Band Width', 'Optional Signal', 'DTMF ID', '2Tone ID', '5Tone ID', '2TONE Decode', 'R5toneBot', 'R5ToneEot', 'DMR MODE', 'Squelch Mode', 'Color Code', 'Radio ID')} | {'Scan List: Priority Channel 2', 'Contact/Talk Groups: Call Alert', 'Digital Contact List 1: Call Alert', 'Zone: B Channel', 'Hot Key: Content', 'Hot Key: Digi Call Type', 'Contact/Talk Groups: Call Type', 'Digital Contact List 1: Call Type'}


# differences that something in the samples explains: none are left
EXPLAINED = {}


if __name__ == '__main__':
    sys.exit(main(sys.argv))
