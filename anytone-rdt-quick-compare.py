#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Runs the frozen decoder of the D578UV on the quick samples and compares what it reads with the exports of the CPS.

    python3 -I anytone-rdt-quick-compare.py BUNDLE OUT.tsv [--experiment] [--details] [--only KEY]

BUNDLE is the folder with decoder/, samples/ and d578uv/. OUT.tsv gets a line for each file of samples/: the decoder and its layout UNCHANGED.
The files of d578uv/ are compared first; the result goes to the standard output only.
--experiment  also reads each file with a changed copy of the layout (PATCHES below; the decoder stays as it is) and compares that. It is a look past the refusal and never counts as "reads"; its numbers go to the standard output.
--details     names every list and column that differs or is missing, with the number of cells. Never a value.
--only KEY    does one key; OUT.tsv then has the lines of this key only.
For a file that is refused the TSV has 0 values compared, and all the values that the CPS exported count as missing.
"""
import collections, copy, csv, difflib, hashlib, io, json, os, re, subprocess, sys, tempfile

# lists that have another name in another CPS; right: the name in the decoder's output
LIST = {'TalkGroups': 'ContactTalkGroups', 'DMRTalkGroups': 'ContactTalkGroups', 'DMRZone': 'Zone', 'DMRDigitalContactList': 'DigitalContactList',
        'DMRReceiveGroupCallList': 'ReceiveGroupCallList', 'AutoRepeaterOffsetFrequencies': 'AutoRepeaterOffsetFrequencys'}
# columns that have another name, letters and digits only, small; right: the name in the decoder's output. Columns that stand in the same place between two equal ones are paired without this.
COLUMN = {'Channel': {'contacttg': 'contact', 'contacttalkgroup': 'contact', 'contacttgcalltype': 'contactcalltype', 'contacttalkgroupcalltype': 'contactcalltype', 'contacttgtgdmrid': 'contacttgdmrid',
                      'contacttalkgrouptgdmrid': 'contacttgdmrid', 'rxcolorcode': 'colorcode', 'sendtalkeraias': 'sendtalkeralias', 'sendtalkeraliasdmrnx': 'sendtalkeralias', 'throughmode': 'simplex',
                      'aprsreport': 'aprsreporttype', 'aprsreportchannel': 'digitalaprsreportchannel', 'slotsuit': 'tdmaadaptive', 'aesencryptionkey': 'aesdigitalencryption', '5tonebotid': 'r5tonebot',
                      '5toneeotid': 'r5toneeot', 'encryptiontype': 'aesdigitalencryption'},
          'APRS': {'destinationcallsign': 'tocall', 'destinationssid': 'tocallssid', 'tocallssiddefaultis0': 'tocallssid', 'transmissionfrequency': 'transmissionfrequencymhz', 'aprssignalpath': 'digipeaterpath', 'sendingtext': 'enteryoursendingtext',
                   'manualtxintervalss': 'manualtxintervals', 'aprsautotxintervalss': 'aprsautotxintervals'}}
NOT_LISTS = {'AESEncryptionCode', 'AESEncryptionKey', 'ARC4EncryptionCode', 'AR4EncryptionCode', 'ARC4EncryptionKey'}   # the CPS exports a heading and no lines here; the decoder has no export for them


def table(path):
    with open(path, 'rb') as f:
        return list(csv.reader(io.StringIO(f.read().decode('cp1252'), newline='')))


def norm(s):
    return re.sub('[^a-z0-9]', '', s.lower())


def pairs(name, theirs, ours):
    """column of the export -> column of the decoder's output, or None"""
    if name == 'Zone':
        ours = [x or 'B Channel' for x in ours]   # the D578UV has no heading there
    if name == 'HotKey_HotKey' and len(ours) == 10:
        return list(range(10)) if len(theirs) == 9 else [0, 1, 2, 3, 4, 5, 6, 8, 9]   # the rows have one cell more than there are headings: 10, or 9 in the older ones, which lack the empty cell 7
    al = COLUMN.get(name, {})
    a, b = [al.get(norm(x), norm(x)) for x in ours], [al.get(norm(x), norm(x)) for x in theirs]
    got = [None] * len(b)
    for how, i, j, m, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if how == 'equal' or how == 'replace' and j - i == n - m:
            for k in range(j - i):
                got[m + k] = i + k
        elif how == 'replace':
            for k in range(m, n):
                got[k] = next((x for x in range(i, j) if a[x] == b[k]), None)
    return got


def compare(out, folder):
    """counts, and for each (list, column) how many cells are the same, differ, are missing"""
    each, lines, telling = collections.defaultdict(collections.Counter), [], [0]
    for f in sorted(os.listdir(folder)):
        if not f.upper().endswith('.CSV'):
            continue
        theirs, name = table(os.path.join(folder, f)), LIST.get(f[:-4], f[:-4])
        head, rows = theirs[0], theirs[1:]
        ours = out['lists'].get(name) or out['tables'].get(name) if name not in NOT_LISTS else None
        width = max([len(r) for r in rows] + [len(head)])
        if ours is None or ours['header'] is None:
            for r in rows:
                for k, c in enumerate(r):
                    if k < len(head) or c:
                        each[name, head[k] if k < len(head) else ''][ 'missing'] += 1
            if rows:
                lines.append('%s: the decoder has no such list (%d lines)' % (f[:-4], len(rows)))
            continue
        m = pairs(name, head, ours['header'])
        if name == 'APRS' and width == 64 and len(head) == 49:   # the CPS 1.05 gives 15 headings fewer than cells; the cells stand in the order of the D578UV's first 64 columns
            m = list(range(64))
            head = ours['header'][:64]
        numbered = norm(head[0]) in ('no', 'key', 'dtmfid')
        got = {(x['export'][0] if numbered else str(k)): x['export'] for k, x in enumerate(ours['lines'])}
        want = [r[0] if numbered else str(k) for k, r in enumerate(rows)]
        if want != list(got):
            lines.append('%s: lines %d in the export, %d read, %d of the same number' % (f[:-4], len(want), len(got), len(set(want) & set(got))))
        for no, r in zip(want, rows):
            for k, c in enumerate(r):
                if k >= len(m) and not c:
                    continue   # an empty cell behind the last heading
                col = m[k] if k < len(m) else None
                x = got.get(no)
                have = None if x is None or col is None or col >= len(x) else x[col]
                title = head[k] if k < len(head) else 'behind the headings'
                each[name, title]['missing' if have is None or isinstance(have, dict) else 'same' if have == c else 'differ'] += 1
                if have == c and c not in ('', '0', 'Off'):
                    telling[0] += 1
    total = sum(each.values(), collections.Counter())
    return total, each, [telling[0]] + lines   # first the number of same values that are something else than empty, 0 or Off


def decode(bundle, layout, path):
    """exit code, message, output of the frozen decoder"""
    with tempfile.TemporaryDirectory() as d:
        o = os.path.join(d, 'out.json')
        p = subprocess.run([sys.executable, '-I', os.path.join(bundle, 'decoder', 'anytone-rdt-d578uv-decode.py'), layout, path, o], capture_output=True, text=True)
        out = json.load(open(o, encoding='utf-8')) if p.returncode == 0 else None
        return p.returncode, p.stderr.strip(), out


# ---------------------------------------------------------------- the experiment

def find(nodes, i):
    for k, n in enumerate(nodes):
        if n['id'] == i:
            return nodes, k
        for c in ('item', 'then'):
            r = find(n.get(c, []), i)
            if r:
                return r


def walk(x, f):
    if isinstance(x, (dict, list)):
        if isinstance(x, dict):
            f(x)
        for v in x.values() if isinstance(x, dict) else x:
            walk(v, f)


def patched(layout, patch, rest=0):
    """size: part, byte, n: n bytes more (or fewer) in this part from this byte on; what the layout has behind them moves along, what stood in bytes that aren't there any more becomes unknown.
    set: part, key, value. after: a part more. move: what the layout has in these bytes stands in another part, n bytes further. drop: a part that isn't there. no table, no list: a table or list that isn't there. text: the four fixed texts. rest: the lists at the end of the file aren't read."""
    L = copy.deepcopy(layout)
    for op in patch['ops']:
        if op[0] == 'no table':
            del L['tables'][op[1]]
            forget(L, lambda x: x.get('table') == op[1])
            continue
        if op[0] == 'no list':
            for node in (L['lists'][op[1]]['node'], L['lists'][op[1]].get('behind', {}).get('node')):
                if node:
                    nodes, k = find(L['structure'], node)
                    del nodes[k]
            del L['lists'][op[1]]
            forget(L, lambda x: x.get('list') == op[1])
            continue
        nodes, k = find(L['structure'], op[1])
        if op[0] == 'size':
            _, node, byte, n = op
            nodes[k]['n'] += n
            at = lambda x: x['at'] if isinstance(x.get('at'), list) and len(x['at']) == 2 and x['at'][0] == node else None
            if n < 0:
                forget(L, lambda x: at(x) and byte <= at(x)[1] < byte - n)

            def move(x):
                if at(x) and x['at'][1] >= byte:
                    x['at'] = [node, x['at'][1] + n]
            walk({key: v for key, v in L.items() if key != 'structure'}, move)
        elif op[0] == 'move':
            _, node, first, behind, other, n = op

            def there(x):
                if isinstance(x.get('at'), list) and len(x['at']) == 2 and x['at'][0] == node and first <= x['at'][1] < behind:
                    x['at'] = [other, x['at'][1] + n]
            walk({key: v for key, v in L.items() if key != 'structure'}, there)
        elif op[0] == 'set':
            nodes[k][op[2]] = op[3]
        elif op[0] == 'drop':
            gone = [op[1]] + [x['id'] for x in nodes[k].get('item', []) + nodes[k].get('then', [])]
            del nodes[k]
            for l in L['lists'].values():
                if l.get('behind', {}).get('node') == op[1]:
                    del l['behind']
            forget(L, lambda x: isinstance(x.get('at'), list) and x['at'] and x['at'][0] in gone or set(x['node'] if isinstance(x.get('node'), list) else [x.get('node')]) & set(gone))
        elif op[0] == 'after':
            nodes.insert(k + 1, op[2])
    if patch.get('rest'):   # all that follows the last known part, n bytes; the file ends with the first text again
        nodes, k = find(L['structure'], 'n127')
        nodes[k]['n'] = 3189
        nodes.insert(k + 1, {'t': 'bytes', 'n': rest + 5, 'id': 'rest'})
        L['check']['signature'][3]['at'] = ['rest', rest]
        L['constant'] = [x for x in L['constant'] if not (x['at'][0] == 'n127' and x['at'][1] >= 3189)]
    for s, t in zip(L['check']['signature'], patch['text']):
        s['text'] = t
    return L


def forget(L, hit):
    """every value that the layout takes from there becomes unknown; checks of these bytes are left out"""
    def has(x):
        got = []
        walk(x, lambda d: got.append(1) if hit(d) else None)
        return bool(got)

    def clear(x):
        if 'enc' in x and has(x['enc']):
            x['enc'] = None
        if 'encs' in x:
            x['encs'] = [None if has(e) else e for e in x['encs']]
    walk([L['fields'], L['lists'], L['tables']], clear)
    for part, name in ((L, 'constant'), (L, 'unknown'), (L['check'], 'lengths')):
        part[name] = [x for x in part[name] if not has(x)]


def experiment(bundle, base, patch, path):
    rest = 0
    while True:
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'layout.json')
            with open(p, 'w', encoding='utf-8') as f:
                json.dump(patched(base, patch, rest), f)
            code, said, out = decode(bundle, p, path)
        left = re.search(r'(\d+) bytes are left at the end', said)
        if not patch.get('rest') or not left or rest:
            if rest:
                print('    %d bytes in front of the last text were not read: the lists at the end' % rest)
            return code, said, out
        rest = int(left[1])


def report(title, total, each, lines, details):
    telling, lines = lines[0], lines[1:]
    print('%s: %d values exported, %d compared, %d the same (%d of them something else than empty, 0 or Off), %d differ, %d missing%s' % (title, sum(total.values()), total['same'] + total['differ'], total['same'], telling, total['differ'], total['missing'], '; lines: ' + '; '.join(lines) if lines else ''))
    if details:
        gone = collections.defaultdict(list)
        for (l, c), n in each.items():
            if n['differ']:
                print('    differs: %-22s %-34s same %5d, differ %5d, missing %5d' % (l, c, n['same'], n['differ'], n['missing']))
            elif n['missing']:
                gone[l].append('%s (%d%s)' % (c or 'no heading', n['missing'], ' of %d' % sum(n.values()) if n['same'] else ''))
        for l, c in gone.items():
            print('    missing: %s: %s' % (l, ', '.join(c) if len(c) < 13 else '%d columns' % len(c)))


def main(argv):
    flags, rest = {a for a in argv if a in ('--experiment', '--details')}, [a for a in argv if a not in ('--experiment', '--details')]
    only = None
    if '--only' in rest:
        k = rest.index('--only')
        only, rest = rest[k + 1], rest[:k] + rest[k + 2:]
    if len(rest) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    bundle, tsv = rest
    frozen = os.path.join(bundle, 'decoder', 'anytone-rdt-d578uv-layout.json')
    base = json.load(open(frozen, encoding='utf-8'))
    for f in sorted(os.listdir(os.path.join(bundle, 'd578uv'))):
        if f.endswith('.rdt') and not only:
            code, said, out = decode(bundle, frozen, os.path.join(bundle, 'd578uv', f))
            if out is None:
                print('d578uv/%s: %d %s' % (f, code, said))
                continue
            report('d578uv/' + f, *compare(out, os.path.join(bundle, 'd578uv', 'exports', f[:-4])), True)
    rows = []
    for key in sorted(os.listdir(os.path.join(bundle, 'samples'))):
        if only and key != only:
            continue
        top = os.path.join(bundle, 'samples', key)
        names = sorted(f for f in os.listdir(top) if f.endswith('.rdt'))
        extra = os.path.join(top, 'opened')
        names += ['opened/' + f for f in sorted(os.listdir(extra)) if f.endswith('.rdt')] if os.path.isdir(extra) else []
        for f in names:
            path = os.path.join(top, f)
            folder = os.path.join(top, 'exports', os.path.basename(f)[:-4])
            code, said, out = decode(bundle, frozen, path)
            if out is None:
                total = collections.Counter(missing=sum(compare({'lists': {}, 'tables': {}}, folder)[0].values()))
            else:
                total, each, lines = compare(out, folder)
                report('%s, unchanged' % f, total, each, lines, '--details' in flags)
            rows.append([key, f, hashlib.sha256(open(path, 'rb').read()).hexdigest(), code, said, total['same'] + total['differ'], total['same'], total['differ'], total['missing']])
            if '--experiment' in flags and key in PATCHES:
                code, said, out = experiment(bundle, base, PATCHES[key], path)
                if out is None:
                    print('EXPERIMENT %s: %d %s' % (f, code, said))
                else:
                    report('EXPERIMENT ' + f, *compare(out, folder), '--details' in flags)
                    print('    notes of the decoder: %d' % len(out['notes']))
    with open(tsv, 'w', encoding='utf-8', newline='\n') as f:
        f.write('key\tfile\tsha256\texit_code\tmessage\tvalues_compared\tvalues_the_same\tvalues_that_differ\tvalues_missing\n')
        for r in rows:
            f.write('\t'.join(map(str, r)) + '\n')
    return 0


NEWER = [   # the same in all groups but the D578UV and the D868UV: 10 key functions, not 20, other single settings, no byte 11 to 15 behind the channel name, no hold times in a scan list, 3 bytes for the size of the contact list
    ['size', 'n38', 11, 3], ['size', 'n38', 26, -10], ['size', 'n38', 40, 1], ['size', 'n38', 55, 1], ['size', 'n41', 0, 1], ['size', 'n41', 10, 1], ['size', 'n43', 4, 1], ['size', 'n43', 28, 2],
    ['size', 'n60', 11, -5], ['size', 'n74', 11, -3], ['set', 'n83', 'w', 3], ['no list', 'AMAir']]
PATCHES = {
    'd578uv-122': {'text': ['V1057', 'D578UV', 'V111', 'V1057'], 'ops': [
        ['size', 'n60', 32, 1], ['size', 'n122', 523, 23], ['size', 'n122', 330, 56], ['size', 'n127', 3189, 5]]},
    'd578uv-116': {'text': ['V1048', 'D578UV', 'V110', 'V1048'], 'ops': [
        ['size', 'n60', 30, -2], ['size', 'n104', 60, -40], ['size', 'n122', 519, -5], ['size', 'n127', 384, -2805], ['no table', 'ARC4 Encryption Code']]},
    'd578uv-105': {'text': ['V1021', 'D578UV', 'V100', 'V1021'], 'ops': [
        ['size', 'n20', 0, -2], ['size', 'n60', 22, -10], ['drop', 'n69'], ['size', 'n74', 11, -3], ['set', 'n83', 'w', 3], ['size', 'n104', 60, -40], ['size', 'n122', 484, -40], ['size', 'n122', 74, -342], ['no list', 'AMAir'],
        ['size', 'n127', 0, -3189], ['no table', 'GPSRoaming'], ['no table', 'ARC4 Encryption Code']]},
    'at10g-303': {'text': ['V1299', 'D878S', 'V101', 'V1299'], 'ops': NEWER + [
        ['size', 'n122', 510, -14], ['size', 'n122', 33, 6]]},
    'd878uv-306': {'text': ['V1302', 'D878UV', 'V101', 'V1302'], 'ops': NEWER + [
        ['size', 'n60', 27, 1], ['size', 'n122', 513, -11], ['size', 'n122', 330, 57], ['size', 'n122', 33, 6], ['size', 'n127', 3189, 5]]},
    'd168uv-107': {'text': ['V1292', 'D168UV', 'V100', 'V1292'], 'ops': [op for op in NEWER if op != ['set', 'n83', 'w', 3]] + [
        ['size', 'n60', 27, 8], ['after', 'n50', {'t': 'bytes', 'n': 6, 'id': 'x1'}], ['drop', 'n69'], ['after', 'n68', {'t': 'bytes', 'n': 1, 'id': 'x2'}],
        ['size', 'n122', 523, 9], ['size', 'n122', 330, 56], ['size', 'n122', 33, 6],
        ['after', 'n122', {'t': 'bytes', 'n': 2805, 'id': 'x4'}], ['after', 'n122', {'t': 'bytes', 'n': 3214, 'id': 'x3'}], ['move', 'n127', 384, 3189, 'x4', -384],   # x3: 100 lines QDC1200EnCodeTable and 14 bytes; then the ARC4 lines in front of GPSRoaming
        ['after', 'n127', {'t': 'bytes', 'n': 10, 'id': 'x7'}], ['move', 'n127', 3189, 3194, 'x7', -3184], ['set', 'n127', 'n', 384],
        ['after', 'n127', {'t': 'list', 'w': 1, 'id': 'x5', 'item': [{'t': 'bytes', 'n': 8, 'id': 'x6'}, {'t': 'text', 'max': 16, 'id': 'x8'}]}]]},   # QDC1200AddressBook
}
PATCHES['d890uv-105'] = {'text': ['V1323', 'D890UV', 'V100', 'V1323'], 'rest': True, 'ops': [op for op in NEWER if op[1] != 'n74'] + [
    ['size', 'n60', 27, 23], ['after', 'n50', {'t': 'bytes', 'n': 10, 'id': 'x1'}], ['after', 'n69', {'t': 'same', 'id': 'x2', 'item': [{'t': 'bytes', 'n': 2, 'id': 'x3'}]}],
    ['after', 'n76', {'t': 'bytes', 'n': 2, 'id': 'x4'}], ['after', 'n80', {'t': 'bytes', 'n': 3, 'id': 'x5'}],   # the number of records, in front of the size of the two contact lists
    ['after', 'n92', {'t': 'text', 'max': 16, 'id': 'x6'}],   # name of an FM line
    ['size', 'n122', 523, 18], ['size', 'n122', 330, 65], ['size', 'n122', 33, 6]]}
PATCHES['d868uv-140'] = {'text': ['V1244', 'D868UVE', 'V102', 'V1244'], 'ops': NEWER[:6] + [
    ['size', 'n20', 0, -2], ['size', 'n43', 35, -10], ['size', 'n43', 4, 2], ['size', 'n60', 6, -26], ['drop', 'n69'], ['size', 'n74', 11, -3], ['set', 'n83', 'w', 3], ['size', 'n104', 60, -40],
    ['no list', 'AMAir'], ['no list', 'RoamingChannel'], ['no list', 'RoamingZone'], ['no table', 'APRS'], ['no table', 'GPSRoaming'], ['no table', 'AES Encryption Code'], ['no table', 'ARC4 Encryption Code']] + [
    ['drop', 'n%d' % n] for n in (*range(106, 115), 122)] + [['size', 'n127', 0, -3123]]}   # 71 bytes behind the GPS text and nothing else
PATCHES['maverick-105'] = PATCHES['d890uv-105']
PATCHES['d168uv-105'] = PATCHES['gd168-107'] = PATCHES['d168uv-107']
PATCHES['d878uvii-308'] = {'text': ['V1303', 'D878UVII', 'V101', 'V1303'], 'ops': [op for op in PATCHES['d878uv-306']['ops'] if op != ['set', 'n83', 'w', 3]]}   # but for the texts, this one byte is all that differs from the D878UV
PATCHES['d878uvii-400'] = PATCHES['d878uvii-308']
PATCHES['d878s-303'], PATCHES['d878uv-400'] = PATCHES['at10g-303'], PATCHES['d878uv-306']   # by SHA-256 the same files

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
