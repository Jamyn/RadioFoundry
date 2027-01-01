# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Which windows of a sample have to be opened again, and whether each of them has its first picture. It reads the records, the exports and the pictures, and nothing else: no .rdt file, no format, no reading.
first-pictures.py list <folder> <list.tsv> [--open]: writes the list of all samples in the folder, from records/<sample>.json and exports/<sample>/. With --open, for samples from before plan 4, a last column `picture` names the first picture that there is, or is empty: such a window is one of "Windows that older samples didn't open".
first-pictures.py test <folder> <list.tsv>: whether the list is the one that the records and exports give, whether it is the one that the runner had, and whether every window on it has its first picture on both runners: there, with its SHA-256, not white, taken before any key or click that isn't allowed; and none besides.
list ends with 0, or with 2 if nothing could be written. test ends with 0 if all is well, with 1 if something isn't, each of it in a line, and with 2 if a file is missing or has another form."""
import collections, csv, hashlib, importlib, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); R = importlib.import_module('anytone-rdt-d578uv-replay'); F = importlib.import_module('anytone-rdt-d578uv-fields'); T = importlib.import_module('anytone-rdt-d578uv-table'); V = importlib.import_module('anytone-rdt-d578uv-values')
HEAD = ['sample', 'window', 'tab', 'row', 'no', 'lines', 'why']; NEAR = 40; TABLES = {'quick': ('hotkey', 4, 4), 'state': ('hotkey', 24, 32), 'keys': ('hotkey', 24, 24), '': ('2tone', 12, 24), '2tone-decode': ('2tone', 12, 16)}      # the tables inside windows that are gone through: their window, how many lines show, and how many there are
AFTER = ('opened', 'tab', 'record chosen', 'next page'); CHANNEL, TALK, PEOPLE = 'Channel', 'Contact/Talk Groups', 'Digital Contact List 1'; LISTED = {'zone': 'Zone', 'scan': 'ScanList', 'group': 'ReceiveGroupCallList', 'roamzone': 'RoamingZone', 'am': 'AMAir'}      # lists of which every line is opened
REFERS = {'Contact': TALK, 'Scan List': 'Scan List', 'Receive Group List': 'Receive Group Call List'}; BOX = 'Talk Around(Simplex)'; FREE = ('friend', 'hotkey', 'gpsroam')      # windows in which every box can be empty
class Broken(Exception): """a file is missing or has another form"""
def pages(shows, lines):
    """the first and last lines of the pages of a table: the keys go on by a page, and the last one ends with the last line"""
    out = [(1, shows)]
    while out[-1][1] < lines: b = min(out[-1][1] + shows, lines); out.append((b - shows + 1, b))
    return [f'{a}-{b}' if len(out) > 1 else '' for a, b in out]
def steps_of(r):
    """the steps of a record, and whether the CPS took each"""
    st = [q['step'] for q in r['steps']]; taken = [bool(q['taken']) for q in r['steps_taken']] if 'steps_taken' in r else [not q.get('refused') for q in r['steps']]
    if len(st) != len(taken): raise Broken(f'{r.get("id")}: steps and steps_taken have another length')
    return st, taken
def table(ex, name): rows = ex.get(name) or []; return {int(c[0]): dict(zip(rows[0], c)) for c in rows[1:] if c and c[0].isdigit()}
def found(ex, node, b, rec_line, rec):
    """the lines where the export has this record: looked for by its name, and by its line if the name can't tell"""
    w, e, i = R.NODES[node]; rows = ex.get(e) or []; names = {int(c[0]): c[i] for c in rows[1:] if c and c[0].isdigit()}
    if not rec.name or names.get(rec_line) == rec.name: return [rec_line] if rec_line in names else []
    same = [n for n, t in names.items() if t == rec.name and not (node == CHANNEL and n in R.VFO)]; return sorted(same) or ([rec_line] if rec_line in names else [])
def named(r, ex, b=None):
    """channels that are opened because of a record of another list: among the first 40 lines those that name an edited record or one behind it, and on any line those that have lost a name that the import had"""
    b = b or R.play(*steps_of(r)); out = set(); ch = table(ex, 'Channel'); first = {c: {q.name for n, q in b.at[node].items() if n >= b.first[node]} for c, node in REFERS.items() if node in b.first and edited_list(r, node)}
    for n, c in ch.items():
        if n in R.VFO: continue
        if n <= NEAR and any(c.get(col) and c[col] in names for col, names in first.items()): out.add(n)
    for n, rec in b.at[CHANNEL].items():
        if not rec.row: continue
        for line in found(ex, CHANNEL, b, n, rec):
            for col in REFERS:
                i = COLUMN[col]
                if i < len(rec.row) and rec.row[i] not in ('', 'None') and ch[line].get(col) in ('', 'None', None): out.add(line)
    return out
COLUMN = {'Contact': 9, 'Scan List': 22, 'Receive Group List': 23}
def edited_list(r, node): return any(st[0] in ('edit', 'keys', 'item', 'menu', 'far') and st[1] == node and not (len(st) > 3 and (st[3] == 'Copy' or tuple(st[3:]) == ('ctrl', 'c'))) for st in steps_of(r)[0])
def drawn(rows, seed, known):
    """ten channels by Talk Around(Simplex) and Reverse, as in plan 3, drawn from the export: all four combinations, wherever they are in the list. The same as channels() of anytone-rdt-d578uv-third.py"""
    r = random.Random(f'channels to open, {seed}'); q = [(n, c) for n, c in rows.items() if n not in known]; out = []
    for want, many in ((('On', 'On'), 4), (('On', 'Off'), 3), (('Off', 'On'), 2), (('Off', 'Off'), 1)): k = [n for n, c in q if (c[BOX], c['Reverse']) == want]; out += r.sample(k, min(many, len(k)))
    return out
def wanted(r, ex):
    """the list of one sample: [window, tab, row, no, lines, why], in the order in which a sample with an odd number opens them"""
    steps, taken = steps_of(r); b = R.play(steps, taken); out = []; add = lambda w, row=1, tab='', no='', lines='', why='always': out.append([w, tab, str(row), str(no), lines, why])
    for t in T.OPTIONAL: add('optional', tab=t)
    add('alarm'); add('aprs')
    for n in range(16): add('5tone', no=n)
    for t in ('', '2tone-decode'): [add('2tone', tab=t, lines=q) for q in pages(*TABLES[t][1:])]
    add('dtmf'); add('alias')
    for t in ('quick', 'state', 'keys'): [add('hotkey', tab=t, lines=q) for q in pages(*TABLES[t][1:])]
    add('friend'); [add('gpsroam', n) for n in range(1, 33)]
    for w, e in LISTED.items():
        lines = sorted(table(ex, e)); [add(w, n, why='line') for n in ([] if w != 'am' or 1 in lines else [1]) + lines]
    for n in R.VFO: add('channel', n)
    hand = collections.defaultdict(dict)
    for node, q in b.at.items():
        for n, rec in q.items():
            if rec.hand: hand[node].update({k: 'by hand' for k in found(ex, node, b, n, rec)})
    for st, ok in zip(steps, taken):
        if st[0] == 'long-line' and ok and st[2] != 'delete' and not isinstance(st[1], dict): hand[PEOPLE][int(st[1])] = 'by hand'
    for node, e, col in ((TALK, 'ContactTalkGroups', 'Call Alert'), (PEOPLE, 'DigitalContactList', 'Call Alert')):
        rows = table(ex, e); lines = sorted(rows)
        for i, n in enumerate(lines):
            kind = rows[n]['Call Type']
            if n <= NEAR and (kind == 'All Call' or kind == 'Group Call' and rows[n][col] not in ('', 'None')): hand[node].setdefault(n, 'line')
            if n <= NEAR and kind == 'All Call' and n > 1 and n - 1 not in rows: [hand[node].setdefault(k, 'neighbour') for k in (*lines[max(i - 1, 0):i], *lines[i + 1:i + 2])]
        there = set(lines); [add(R.NODES[node][0], n, why=why) for n, why in sorted(hand[node].items()) if n in there]
    ch = {n: c for n, c in table(ex, 'Channel').items() if n not in R.VFO}; again = [st for st, ok in zip(steps, taken) if st[0] == 'again']; c = {n: why for n, why in hand[CHANNEL].items() if n not in R.VFO}
    for _, _, seed, *names in again: [c.setdefault(n, 'always') for n, q in ch.items() if names and q['Channel Name'] in names[0]]; [c.setdefault(n, 'always') for n in drawn(ch, seed, set(c))]
    [c.setdefault(n, 'names') for n in named(r, ex, b)]; [add('channel', n, why=why) for n, why in sorted(c.items()) if n in ch]; have = {(q[0], q[2]) for q in out}
    for node, q in sorted(hand.items()):
        if node not in (TALK, PEOPLE, CHANNEL): [add(R.NODES[node][0], n, why='step') for n in sorted(q) if (R.NODES[node][0], str(n)) not in have and R.NODES[node][0] not in ('state', '5tone', '2tone', 'dtmf')]
    for st, ok in zip(steps, taken):                          # windows without a list that knows its lines, such as those of the codes
        if ok and st[0] in ('window', 'set', 'look', 'after') and st[1] not in R.WINDOW and st[1] not in ('gpsdeg', 'hotkey', '2tone', '5tone') and (st[1], str(st[3])) not in {(q[0], q[2]) for q in out}: add(st[1], st[3], why='step')
    return out
def turned(lines, backward):
    """the order in which the windows are opened: each window with all its pictures, and for a sample with an even number the last one first"""
    groups = collections.OrderedDict()
    for q in lines: groups.setdefault((q[0], q[2]), []).append(q)
    g = list(groups.values()); return g[::-1] if backward else g
def key(q): return tuple(map(str, q[:5]))
def key_of(p):
    """the place of a first picture in the list. In older records the first page of a table has no lines, the first record of 5Tone no number, and the tab in front of Optional Setting and Hot Key no name"""
    w, t = p['window'], p['tab']; no = '' if p.get('no') is None else str(p['no']); lines = p.get('lines'); lines = lines if isinstance(lines, str) else '-'.join(map(str, lines)) if lines else ''
    if w == '5tone' and not no: no = '0'
    if not t: t = {'optional': 'GPS/Ranging', 'hotkey': 'keys'}.get(w, '')      # the tab that is in front when the window opens: so in all 753 and 151 older pictures without a name of a tab
    if not lines and w == (TABLES.get(t) or ('',))[0]: lines = pages(*TABLES[t][1:])[0]
    return w, t, str(p['row']), no, lines
def export(folder):
    """{list: lines} of an exported folder"""
    out = {}
    if not os.path.isdir(folder): raise Broken(f'there is no export {os.path.basename(folder)}')
    for f in os.listdir(folder):
        m = re.fullmatch(r'(\w+)\.CSV', f, re.I)
        if m: out[m[1]] = list(csv.reader(open_text(f'{folder}/{f}')))
    return out
def open_text(path):
    with open(path, encoding='cp1252', errors='replace', newline='') as f: return f.read().splitlines(True)
def record(path):
    try:
        with open(path, encoding='utf-8') as f: r = json.load(f)
        r['steps'], r['id']; return r
    except (OSError, ValueError, KeyError) as e: raise Broken(f'{os.path.basename(path)}: {type(e).__name__}')
def names(folder, sub='records'):
    if not os.path.isdir(f'{folder}/{sub}'): raise Broken(f'there is no folder {sub}')
    return sorted(f[:-5] for f in os.listdir(f'{folder}/{sub}') if f.endswith('.json') and not f.startswith('baseline-'))
def whole(r, folder):
    """the record with the steps of its baseline in front, if that isn't an empty one"""
    f = f'{folder}/records/baseline-{r.get("base")}.json'
    if r.get('base') in (None, 'new') or not os.path.exists(f) or 'steps_taken' in r: return r
    return {**r, 'steps': [dict(step=q[0]) for q in record(f)['steps'] if isinstance(q, list) and q and isinstance(q[0], list)] + r['steps']}
def all_of(folder, old=False):
    """the list of every sample of a folder"""
    out = []; ids = names(folder)
    if not ids: raise Broken('there is no record')
    for id in ids:
        r = record(f'{folder}/records/{id}.json'); w = wanted(whole(r, folder) if old else r, export(f'{folder}/exports/{id}')); there = {}
        for p in r.get('first_pictures', ()) if old else (): there.setdefault(key_of(p), p['picture'])
        out += [[id, *q, *([there.get(key(q), '')] if old else [])] for q in w]
    return out
def write(path, lines, old=False):
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write(''.join('\t'.join(q) + '\n' for q in [HEAD + ['picture'] * old, *lines]))
def read(path):
    try:
        with open(path, encoding='utf-8', newline='') as f: r = list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    except (OSError, UnicodeDecodeError) as e: raise Broken(f'{os.path.basename(path)}: {type(e).__name__}')
    if not r or r[0][:len(HEAD)] != HEAD or any(len(q) != len(r[0]) for q in r): raise Broken(f'{os.path.basename(path)} has another form')
    return [q[:len(HEAD)] for q in r[1:]]
def white(p, window, tab=''):
    """whether a picture shows nothing: one colour only, or a window whose boxes are drawn and all still white"""
    if len(p.rgb) < 3 or p.rgb == p.rgb[:3] * (p.w * p.h): return True
    if window in FREE: return False
    boxes = 0
    for x, c in (T.OPTIONAL.get(tab) or T.WINDOWS[window]).items():
        for y, label in c.items():
            if V.kind(window, tab if window == 'optional' else '', label) == 'tick' or y + 12 > p.h or p.at(x + 1, y + 1) != F.WHITE: continue
            w = 1
            while x + 1 + w < p.w and w < 600 and p.at(x + 1 + w, y + 1) == F.WHITE: w += 1
            if w >= 20 and (boxes := boxes + 1) and p.crop(x + 1, y + 1, w, 11).rgb.strip(b'\xff'): return False
    return boxes > 0
def pictures(r, lines, folder, seen=None):
    """what is wrong with the first pictures of one record: lines is its part of the list"""
    bad = []; want = [key(q) for q in lines]; have = collections.Counter(key_of(p) for p in r.get('first_pictures', ())); say = lambda k: ', '.join(t for t in k if t)
    bad += [f'no first picture of {say(k)}' for k in want if k not in have] + [f'{n} pictures of {say(k)}' for k, n in have.items() if n > 1] + [f'a picture that the list does not want: {say(k)}' for k in have if k not in set(want)]
    for p in r.get('first_pictures', ()):
        k = say(key_of(p)); f = f'{folder}/{p["picture"]}'
        if p.get('after') not in AFTER: bad.append(f'{k} was taken after something that is not allowed: {p.get("after")}')
        if not os.path.exists(f): bad.append(f'the picture of {k} is missing'); continue
        with open(f, 'rb') as g: h = hashlib.sha256(g.read()).hexdigest()
        if h != p.get('sha256'): bad.append(f'the picture of {k} has another SHA-256 than the record says'); continue
        try: empty = white(F.read(f), p['window'], p['tab'])
        except Exception as e: bad.append(f'the picture of {k} can not be read: {type(e).__name__}'); continue
        if empty: bad.append(f'the picture of {k} is white')
    return bad
def test(folder, path):
    lines = read(path); now = all_of(folder); bad = []
    if lines != now: a, b = set(map(tuple, lines)), set(map(tuple, now)); bad += [f'{q[0]}: only on the list: {", ".join(t for t in q[1:6] if t)}' for q in sorted(a - b)[:20]] + [f'{q[0]}: not on the list: {", ".join(t for t in q[1:6] if t)}' for q in sorted(b - a)[:20]] or ['the list has another order']
    for sub in ('records', 'records-2'):
        if sub == 'records-2' and names(folder) != names(folder, sub): bad.append('the two runners have other samples'); continue
        for id in names(folder, sub):
            r = record(f'{folder}/{sub}/{id}.json'); own = [q[1:] for q in now if q[0] == id]
            if r.get('wanted') != own: bad.append(f'{id}, {sub}: the runner had another list')
            bad += [f'{id}, {sub}: {t}' for t in pictures(r, own, f'{folder}/{sub.replace("records", "pictures")}')]
    return bad
def main(argv):
    old = '--open' in argv; a = [q for q in argv[1:] if q != '--open']
    try:
        if len(a) == 3 and a[0] == 'list': lines = all_of(a[1], old); write(a[2], lines, old); print(f'{len(lines)} pictures of {len({q[0] for q in lines})} samples' + (f', {sum(not q[-1] for q in lines)} of them not there' if old else '')); return 0
        if len(a) == 3 and a[0] == 'test' and not old: bad = test(a[1], a[2]); print('\n'.join(bad) or 'every window has its first picture'); return 1 if bad else 0
    except (Broken, OSError) as e: print(f'stopped: {type(e).__name__}: {e}'); return 2
    print(__doc__); return 2
if __name__ == '__main__': sys.exit(main(sys.argv))
