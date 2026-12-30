#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The auditor's own comparison and tests. It uses nothing of -expect.py, and -check.py only as the thing that is tested in part "check".

  anytone-rdt-d578uv-audit.py BUNDLE REPOSITORY WORK [--readings FILE] [--table FILE] [PART ...]

BUNDLE has open/ and held-back-2/, REPOSITORY is a clone of the evidence branch, WORK a folder for decoded files.
--readings: the values that were read from pictures by eye; that file isn't published, because it holds values of samples.
--table: the table of expected values of the second set, main build, that -expect.py makes (WORK/expected-main.jsonl if not given). Only the parts talk and check use it.
Parts, all of them if none is named:
  record    files against the tables, the signed tables and the attestations; signatures of commits and tags
  exports   every cell, header, record, place and member of every export of the second set against the decoder
  keys      the keys that were typed against the decoder
  eye       the readings by eye against the decoder
  boxes     all pictures of windows opened again: the same drawing has to go with the same text of the decoder
  talk      the one tick that pictures and exports disagree about, in all samples
  edits     whether a sample that was held back has an insertion
  layout    for every field, whether the samples that the layout names for it show it
  text      a small reader made from the tables of layout.md alone, against the exports
  check     changes to the decoder's output, given to the comparison of -check.py
The output has names, places and numbers, and no value of a sample. Exit code: 0 if nothing differs, else 1.
"""
import base64, collections, copy, csv, glob, hashlib, importlib.util, json, os, re, struct, subprocess, sys, zlib
from concurrent.futures import ThreadPoolExecutor

P = 'anytone-rdt-d578uv'
BAD = []
def say(*a): print(*a, flush=True)
def bad(*a): BAD.append(' '.join(map(str, a))); say('  DIFFERS', *a)
def sha(b): return hashlib.sha256(b).hexdigest()
def tsv(p):
    with open(p, encoding='utf-8', newline='') as f: r = list(csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE))
    return [dict(zip(r[0], x)) for x in r[1:]]


# ---------------------------------------------------------------- record

def sets():
    return {'open/main': 'open-main', 'open/second': 'open-second', 'open/control': 'open-control', 'open/opened-by-second': 'open-main_second',
            'open/opened-by-control': 'open-main_control', 'open/first-set/main': 'held-back-main', 'open/first-set/second': 'held-back-second',
            'open/first-set/control': 'held-back-control', 'held-back-2/main': 'held-back-2-main', 'held-back-2/second': 'held-back-2-second',
            'held-back-2/control': 'held-back-2-control'}

def record():
    say('== record ==')
    signed = collections.defaultdict(lambda: collections.defaultdict(list))
    for p in glob.glob(f'{R}/{P}-signed-tables/run-*/*.tsv'):
        for r in tsv(p): signed[os.path.basename(p)][r['sample']].append(r)
    for d, t in sets().items():
        T = {r['sample']: r for r in tsv(f'{R}/{P}-hashes-{t}.tsv')}
        names = sorted(n for n in os.listdir(f'{B}/{d}/samples') if n.endswith('.rdt'))
        with ThreadPoolExecutor(2) as ex: H = dict(zip([n[:-4] for n in names], ex.map(lambda n: sha(open(f'{B}/{d}/samples/{n}', 'rb').read()), names)))
        pre = {'open/opened-by-second': 'second-', 'open/opened-by-control': 'control-'}.get(d)
        want = {k.replace(pre + 'opened-', pre, 1): r for k, r in T.items() if k.startswith(pre + 'opened-')} if pre else T
        wrong = [k for k in H if k not in want or want[k]['sha256'] != H[k]]; miss = [k for k in want if k not in H and not k.startswith('baseline-')]
        for k in wrong + miss: bad(d, k)
        S = signed[f'{P}-hashes-{t}.tsv']; two = one = 0
        for k, r in T.items():
            if any(x['sha256'] == r['sha256'] and x['result'] == 'same' for x in S[k]): continue
            seen = sum((x['sha256'] == r['sha256']) + (x.get('other_sha256') == r['sha256']) for x in S[k])
            two += seen >= 2; one += seen == 1
            if not seen: bad(d, k, 'its SHA-256 is in no signed table')
        say(f'  {d}: {len(H)} files, {len(H) - len(wrong)} as in the table; {len(T) - two - one} rows signed as the same on two runners of one run, {two} put together from two signed runs, {one} where the signed tables show the SHA-256 of one runner only')
    A = {}
    for l in open(f'{R}/{P}-attestations.txt', encoding='utf-8'):
        if not l.startswith('#'): h, rest = l.split('  ', 1); A[rest.split()[0]] = h
    F = [os.path.relpath(p, R) for p in glob.glob(f'{R}/{P}-signed-tables/run-*/*.tsv')]
    say(f'  signed tables: {len(F)}, with the SHA-256 of the attestations: {sum(A.get(f) == sha(open(f"{R}/{f}", "rb").read()) for f in F)}')
    good = collections.Counter(); key = strings(base64.b64decode(open(f'{B}/allowed_signers').read().split()[2]))[1]
    for c in git('rev-list', 'HEAD').decode().split():
        head, _, body = git('cat-file', 'commit', c).partition(b'\n\n'); out, sig, on = [], [], False
        for l in head.split(b'\n'):
            if l.startswith(b'gpgsig '): on = True; sig.append(l[7:])
            elif on and l.startswith(b' '): sig.append(l[1:])
            else: on = False; out.append(l)
        good['commits without a signature' if not sig else 'commits with a good signature' if sshsig(b'\n'.join(out) + b'\n\n' + body, b'\n'.join(sig).decode(), key) else 'commits with a BAD signature'] += 1
    for t in git('tag').decode().split():
        raw = git('cat-file', 'tag', t); i = raw.find(b'-----BEGIN SSH'); good['tags with a good signature' if i > 0 and sshsig(raw[:i], raw[i:].decode(), key) else 'tags with a BAD signature'] += 1
    for k, v in sorted(good.items()): say(f'  {k}: {v}'); 'BAD' in k and bad(k, v)
    for a, b, fs in ((f'{P}-plan-locked', 'HEAD', ('plan.md', 'sources.md')), (f'{P}-layout-frozen-2', 'HEAD', ('layout.json', 'layout.md', 'decode.py', 'output.md', 'analyse.py', 'check.py', 'check-rules.md', 'expect.py', 'expect-letters.json', 'check-test.py'))):
        n = git('log', '--format=%h', f'{a}..{b}', '--', *[f'{P}-{f}' for f in fs]).decode().split(); say(f'  changed after {a}: {len(n)} commits to {len(fs)} files'); n and bad('changed after', a, *n)

def git(*a): return subprocess.run(['git', '-C', R, *a], check=True, capture_output=True).stdout
# Ed25519 (RFC 8032) and the signature format of SSH
q = 2**255 - 19; L = 2**252 + 27742317777372353535851937790883648493; D = -121665 * pow(121666, q - 2, q) % q
def root(y, s):
    x2 = (y * y - 1) * pow(D * y * y + 1, q - 2, q) % q; x = pow(x2, (q + 3) // 8, q)
    if (x * x - x2) % q: x = x * pow(2, (q - 1) // 4, q) % q
    if (x * x - x2) % q: raise ValueError('no point')
    return q - x if x & 1 != s else x
def add(a, b):
    A, B_, C, E = (a[1] - a[0]) * (b[1] - b[0]) % q, (a[1] + a[0]) * (b[1] + b[0]) % q, 2 * a[3] * b[3] * D % q, 2 * a[2] * b[2] % q
    e, f, g, h = B_ - A, E - C, E + C, B_ + A; return e * f % q, g * h % q, f * g % q, e * h % q
def times(n, a):
    r = (0, 1, 1, 0)
    while n: r = add(r, a) if n & 1 else r; a = add(a, a); n >>= 1
    return r
def point(b): y = int.from_bytes(b, 'little'); s = y >> 255; y &= (1 << 255) - 1; x = root(y, s); return x, y, 1, x * y % q
G = point((4 * pow(5, q - 2, q) % q).to_bytes(32, 'little'))
def ed25519(pub, msg, sig):
    s = int.from_bytes(sig[32:], 'little')
    if s >= L: return False
    a, b = times(s, G), add(point(sig[:32]), times(int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(), 'little') % L, point(pub)))
    return (a[0] * b[2] - b[0] * a[2]) % q == 0 and (a[1] * b[2] - b[1] * a[2]) % q == 0
def strings(b):
    o = []
    while b: n = struct.unpack('>I', b[:4])[0]; o.append(b[4:4 + n]); b = b[4 + n:]
    return o
def sshsig(payload, armor, key):
    raw = base64.b64decode(''.join(l for l in armor.splitlines() if not l.startswith('-----'))); pk, ns, res, ha, sg = strings(raw[10:]); s = lambda b: struct.pack('>I', len(b)) + b
    return raw[:6] == b'SSHSIG' and strings(pk)[1] == key and ns == b'git' and ed25519(key, b'SSHSIG' + s(ns) + s(res) + s(ha) + s(getattr(hashlib, ha.decode())(payload).digest()), strings(sg)[1])


# ---------------------------------------------------------------- the second set

BUILDS = ('main', 'second', 'control')
def samples(k): return sorted(n[:-4] for n in os.listdir(f'{B}/held-back-2/{k}/samples') if n.startswith('fresh-'))
def rec(k, s): return json.load(open(f'{B}/held-back-2/{k}/records/{s}.json', encoding='utf-8'))
def decoded(k, s):
    p = f'{W}/{k}-{s}.json'
    if not os.path.exists(p):
        os.makedirs(W, exist_ok=True); r = subprocess.run([sys.executable, '-I', f'{R}/{P}-decode.py', f'{R}/{P}-layout.json', f'{B}/held-back-2/{k}/samples/{s}.rdt', p], capture_output=True, text=True)
        if r.returncode: raise SystemExit(f'{k} {s}: the decoder ended with {r.returncode}')
    return json.load(open(p, encoding='utf-8'))
def cells(p):
    """the rows of a CSV file of the CPS: every cell between quotes, code page 1252"""
    first, _, t = open(p, 'rb').read().decode('cp1252', 'surrogateescape').partition('\r\n'); rows, row, i = [next(csv.reader([first]))], [], 0      # some headers have no quotes, or a digit behind them
    while i < len(t):
        if t[i] == '"':
            j = i + 1
            while not (t[j] == '"' and (j + 1 == len(t) or t[j + 1] in ',\r\n')): j += 1
            row.append(t[i + 1:j]); i = j + 1
        elif t[i] == ',': i += 1
        else:
            if row: rows.append(row); row = []
            i += 1
    return rows + ([row] if row else [])
REFER = {'Zone': ('Channel', {2: 1, 3: 2, 4: 3}), 'ScanList': ('Channel', {2: 1, 3: 2, 4: 3}), 'ReceiveGroupCallList': ('ContactTalkGroups', {2: 2, 3: 1}), 'RoamingZone': ('RoamingChannel', {2: 5})}

def exports():
    say('== exports ==')
    for k in BUILDS:
        n, unknown, lists, members, heads, gone, notrim = collections.Counter(), collections.Counter(), 0, 0, 0, 0, collections.Counter(); lost = collections.Counter()
        for s in samples(k):
            d = decoded(k, s); T = {**d['lists'], **d['tables']}; X = {}
            for f in sorted(glob.glob(f'{B}/held-back-2/{k}/exports/{s}/*.CSV')):
                name = os.path.basename(f)[:-4]; head, *rows = cells(f); X[name] = rows; lists += 1
                if name in ('AESEncryptionCode', 'ARC4EncryptionCode'):
                    if rows: bad(k, s, name, 'has lines')
                    continue
                t = T.get(name)
                if t is None or 'header' not in t: bad(k, s, name, 'no such list'); continue
                trim = lambda h: (lambda x: x[:max([i + 1 for i, y in enumerate(x) if y], default=0)])([y.strip() for y in h])
                if trim(t['header']) != trim(head): lost[name] += 1
                else: heads += 1; notrim[name] += t['header'] != head
                want = [i + 1 for i in range(len(rows))] if name in ('GPSRoaming', 'APRS') else [int(r[0]) for r in rows]
                if [l['line'] for l in t['lines']] != want: bad(k, s, name, 'lines'); continue
                for l, r in zip(t['lines'], rows):
                    if len(r) != len(l['export']): bad(k, s, name, l['line'], 'number of cells', len(r), len(l['export']))
                    for c, (a, b) in enumerate(zip(r, l['export'])):
                        if isinstance(b, dict): unknown[f'{name}, column {c}'] += 1
                        elif a != b: bad(k, s, name, 'line', l['line'], 'column', c)
                        else: n[name] += 1
            for name, (other, cols) in REFER.items():
                O = {int(r[0]): r for r in X[other]}
                for l, r in zip(T[name]['lines'], X[name]):
                    m = l['members']; members += len(m); gone += sum(i not in O for i in m)
                    for c, oc in cols.items():
                        if '|'.join(O[i][oc] if i in O else '' for i in m) != r[c]: bad(k, s, name, 'line', l['line'], 'members, column', c)
        say(f'  {k}: {len(samples(k))} samples, {lists} lists, {heads} headers the same but for spaces and empty cells at the end, {sum(n.values())} cells the same, {members} members the same ({gone} of them name a line that is not there)')
        say(f'    unknown cells: {dict(sorted(unknown.items()))}; of these headers not the same to the byte: {dict(+notrim)}')
        for name, x in lost.items(): bad(k, name, 'the decoder gives another number of header cells, in', x, 'samples')

def keys():
    say('== keys ==')
    A = {'code': ('Encryption Code', 'Encryption Code: Encryption Key', 'Encryption Key', 4), 'aes': ('AES Encryption Code', 'AES Encryption Code: Encryption Key', 'Encryption Key', 0), 'arc4': ('ARC4 Encryption Code', 'ARC4 Encryption Code: Encryption ID', 'Encryption ID', 10)}
    for k in BUILDS:
        c = collections.Counter(); short = 0
        for s in samples(k):
            d = decoded(k, s); T = {**d['lists'], **d['tables']}; last = {}
            for st in rec(k, s)['steps']:
                x = st.get('step') or []
                if x and x[0] == 'window' and x[1] in A:
                    t = [e[1] for e in st['entered'] if e[0] == A[x[1]][2]]; last[x[1], x[3]] = t[-1] if t else None
            for (w, row), t in last.items():
                name, field, _, fill = A[w]; have = {l['line']: l['fields'][field] for l in T[name]['lines']}
                if t is None: c[name + ', no key typed'] += 1; continue
                short += len(t) < fill
                if have.get(row) != t.zfill(fill): bad(k, s, name, 'line', row, 'key')
                else: c[name] += 1
            for w, (name, *_ ) in A.items():
                if {l['line'] for l in T[name]['lines']} != {r for q_, r in last if q_ == w}: c[name + ': lines beside those that were typed'] += 1
        say(f'  {k}: {dict(sorted(c.items()))}; keys shorter than the number of digits: {short}')


# ---------------------------------------------------------------- windows

LIST = {'channel': ('Channel', 'Channel: '), 'zone': ('Zone', 'Zone: '), 'scan': ('ScanList', 'Scan List: '), 'group': ('ReceiveGroupCallList', 'Receive Group Call List: '), 'contact': ('ContactTalkGroups', 'Contact/Talk Groups: '), 'digital': ('DigitalContactList', 'Digital Contact List 1: '),
        'radioid': ('RadioIDList', 'Radio ID List: '), 'roamch': ('RoamingChannel', 'Roaming Channel: '), 'roamzone': ('RoamingZone', 'Roaming Zone: '), 'fm': ('FM', 'FM: '), 'am': ('AMAir', 'AM Air: '), 'sms': ('PrefabricatedSMS', 'Prefabricated SMS: '), 'book': ('AnalogAddressBook', 'Analog Address Book: '), 'code': ('Encryption Code', 'Encryption Code: '),
        'aes': ('AES Encryption Code', 'AES Encryption Code: '), 'arc4': ('ARC4 Encryption Code', 'ARC4 Encryption Code: '), 'offset': ('AutoRepeaterOffsetFrequencys', 'Auto Repeater Offset Frequencys: '), 'gpsroam': ('GPSRoaming', 'GPS Roaming: '), 'gpsdeg': ('GPSRoaming', 'GPS Roaming, tab ddd.ddddd: ')}
ONCE = {'alarm': 'Alarm Setting: ', 'aprs': 'APRS: ', 'dtmf': 'DTMF Setting: ', '2tone': '2Tone Setting: ', '5tone': '5Tone Setting: ', 'alias': 'Talk Alias Settings: '}
SHOWN_NOT = {'AES Encryption Code: Encryption Key', 'Encryption Code: Encryption Key', 'ARC4 Encryption Code: Encryption ID', 'Other: Language'}      # a key box is always empty; Language is always unknown
def show(v): return ('[x]' if v else '[ ]') if isinstance(v, bool) else v if isinstance(v, str) else None if 'unknown' in v else v['text']
def fields_of(d, kind, row, no):
    """{label: text} of one window by the decoder, or None if it doesn't have the line"""
    w, _, tab = kind.partition(':'); T = {**d['lists'], **d['tables']}
    if w in LIST:
        name, pre = LIST[w]; l = next((l for l in T[name]['lines'] if l['line'] == row), None)
        if l is None: return None
        f = dict(l['fields'])
        if w == 'gpsdeg': f.update({pre + x: l['fields']['GPS Roaming: ' + x] for x in ('OnOff', 'Zone', 'Radius')})
        o = {x[len(pre):]: show(v) for x, v in f.items() if x.startswith(pre)}
        if w == 'channel': o['Contact'] = l['export'][9]
        if 'members' in l: o['members'] = ' '.join(map(str, l['members']))
        return o
    pre = tab + ': ' if w == 'optional' else ONCE[w]; o = {x[len(pre):]: show(v) for x, v in d['fields'].items() if x.startswith(pre)}
    if w == '5tone' and no: o.update({x[len(pre):]: show(v) for x, v in next(l for l in T['5Tone information']['lines'] if l['line'] == no + 1)['fields'].items()})
    if w == 'dtmf': o.update({f'M{l["line"]}': o.get(f'M{l["line"]}', l['export'][1]) for l in T['DTMFEncode']['lines']})
    return o
def pictures(k, s):
    """(kind, picture, line, number of the 5Tone record) of every window that was opened again"""
    out, n, t = [], 0, 0
    for x in rec(k, s)['read_again']:
        kind = x['window'] + ((':' + x['tab'] if isinstance(x['tab'], str) else f':table{x["tab"][0]}') if x['tab'] else '')
        if x['row'] == 'table': out.append((kind, f'{s}-friends' if x['window'] == 'friend' else f'{s}-table-{t}', None, None)); t += x['window'] != 'friend'
        else: out.append((kind, f'{s}-{n}', x['row'], x.get('no'))); n += 1
    return out

def alike(t): return t.replace('rn', 'm').translate(str.maketrans({'l': 'I', '1': 'I', '|': 'I', 'O': '0', 'q': 'g', ' ': '', "'": '`'}))      # letters that an eye takes for one another
def eye():
    say('== eye ==')
    if not READ: say('  not run: no readings given'); return
    say('  SHA-256 of the readings:', sha(open(READ, 'rb').read())); got = []
    for l in open(READ, encoding='utf-8').read().split('\n'):
        if l.startswith('@'): kind, pic = l[1:].rsplit(' ', 1); got.append((kind, pic, []))
        elif l: a, _, b = l.partition('='); a, b = (l.split(']=')[0] + ']', l.split(']=', 1)[1]) if ']=' in l and a.count('[') > a.count(']') else (a, b); got[-1][2].append((a, b))
    c, near, cut = collections.Counter(), [], []; kinds = collections.Counter()
    where = {p: (kd, row, no) for s in samples('main') for kd, p, row, no in pictures('main', s)}
    for kind, pic, vs in got:
        s = re.match(r'fresh-\w+-\d+', pic)[0]; d = decoded('main', s); T = {**d['lists'], **d['tables']}; kd, row, no = where[pic]; kinds[kd] += 1
        have = {}
        if kd == 'hotkey:table661':
            for l in T['HotKey_HotKey']['lines']: have[str(l['line'])] = ','.join(show(l['fields']['Hot Key: ' + f]) for f in ('Mode', 'Menu', 'Call Type', 'Call Object', 'Digi Call Type', 'Content'))
        elif kd == 'hotkey:table140': have = {str(l['line']): ','.join(l['export'][1:]) for l in T['HotKey_QuickCall']['lines']}
        elif kd == '2tone:table320':
            have = {str(l['line']): ','.join(show(l['fields']['2Tone decode: ' + f]) for f in ('1st Tone Frequency[Hz]', '2nd Tone Frequency[Hz]', 'Response', 'Name')) for l in T['2Tone decode']['lines']}; have['count'] = str(len(T['2Tone decode']['lines']))
        elif kd == 'friend':
            ids = [show(l['fields']['Friend List: TG/DMR ID']) for l in T['Friend List']['lines']]; by = {l['export'][1]: l for l in T['DigitalContactList']['lines']}
            have = {str(by[i]['line']): ','.join((by[i]['export'][3], i, by[i]['export'][2])) for i in ids}; c['friends beside those in the picture'] += len(ids) - len(vs)
        else:
            f = fields_of(d, kd, row, no)
            if f is None:
                if vs[0][0] == '(new line)': c['a window of a line that is not there, and the decoder has none'] += 1
                else: bad(pic, 'the decoder has no such line')
                continue
            have = f
            if kd == 'aprs':
                x = T['APRS']['lines'][0]['export']; h = T['APRS']['header']
                have.update({f'filter {i}': None for i in range(1, 8)}); FILTER.append((pic, vs, x, h))
            if kd == '5tone':
                have.update({'5TONE Dec Units': ''.join(have[f'5TONE Dec Units {i}'] for i in range(1, 8)), 'Information ID NO.': str(no + 1), **{f'encode {l["line"]}': ','.join(l['export'][i] for i in (1, 2, 4)) for l in T['5ToneEncode']['lines']}})
            if kd == '2tone': have.update({f'encode {l["line"]}': ','.join(l['export'][1:4]) for l in T['2ToneEncode']['lines']}); have['encode count'] = str(len(T['2ToneEncode']['lines']))
            if kd == 'group':
                O = {l['line']: l['export'] for l in T['ContactTalkGroups']['lines']}; m = next(l['members'] for l in T['ReceiveGroupCallList']['lines'] if l['line'] == row); have['members by name'] = ';'.join(O[i][2] + ',' + O[i][1] for i in m)
            if kd == 'optional:Power-on': have['Power-on Display'] = have['Power-on Display, line 1'] + ',' + have['Power-on Display, line 2']
            for t in ('Call Permit Tone', 'Idle Channel Tone', 'Call Reset Tone', 'Call End Tone', 'Call All Tone'):
                if f'{t}, First Tone Frequency[Hz]' in have: have['tones ' + t] = ' '.join(','.join(have[f'{t}, {o} Tone {u}'] for u in ('Frequency[Hz]', 'Period[10ms]')) for o in ('First', 'Second', 'Third', 'Fourth', 'Fifth'))
        norm = lambda x: re.sub(r'[^a-z0-9]', '', x.lower().replace('lenght', 'length').replace('infomation', 'information')); look = {norm(x): x for x in have}
        alias = {'tgdmrid': 'digitaltgdmrid', 'calltype': 'digitalcalltype', 'responsetime': 'workaloneresponsetime', 'warningtime': 'workalonewarningtime', 'response': 'workaloneresponse'} if kd == 'alarm' else {}
        for a, b in vs:
            x = look.get(alias.get(norm(a), norm(a))) or look.get(norm(a.removeprefix('Handset ')))
            if x is None: bad(pic, 'the decoder has no field', a); continue
            v = have[x]
            if a.startswith('filter'): continue
            if v is None: c['the decoder says unknown'] += 1; say(f'  unknown: {pic}, {a}'); continue
            if '~' in b and kd == 'hotkey:table661':
                bs, hs = b.split(','), v.split(','); t = bs[3][1:]; ok = bs[:3] + bs[4:] == hs[:3] + hs[4:] and alike(t[1:-1]) in alike(hs[3])       # a name that is cut at both ends of its cell
                c['the same' if ok else 'differs'] += 1; ok or bad(pic, 'line', a)
            elif v == b: c['the same'] += 1
            elif alike(v) == alike(b): c['the same but for letters that look alike or spaces'] += 1; near.append(f'{pic}: {a}')
            elif len(b) > 9 and v.startswith(b): c['the same as far as the box shows the text'] += 1; cut.append(f'{pic}: {a}')
            else: bad(pic, a)
    for pic, vs, x, h in FILTER:
        base = next(i for i, n in enumerate(h) if 'ilter' in n) if any('ilter' in n for n in h) else 64
        for a, b in vs:
            if a.startswith('filter'):
                i = int(a.split()[1]) - 1; on, call, ssid = b.split(','); have = x[base + 3 * i:base + 3 * i + 3]; want = [str(int(on == 'On')), call, '0' if ssid == 'Off' and on == 'Off' else ssid.lstrip('-')]
                c['APRS filter lines: on or off and call sign the same' if have[0] in (want[0], on) and alike(have[1]) == alike(call) else 'APRS filter lines that differ'] += 1
                if not (have[0] in (want[0], on) and alike(have[1]) == alike(call)): bad(pic, a)
    say(f'  {len(got)} pictures of {len(kinds)} kinds of windows'); [say(f'  {v:5} {k_}') for k_, v in sorted(c.items())]
    say('  letters that look alike:', '; '.join(near)); say('  cut at the edge of the box:', '; '.join(cut))
FILTER = []

def png(p):
    b = open(p, 'rb').read(); i, z = 8, []
    while i < len(b):
        n, t = struct.unpack('>I4s', b[i:i + 8])
        if t == b'IHDR': w, h, dep, col = struct.unpack('>IIBB', b[i + 8:i + 18])
        elif t == b'IDAT': z.append(b[i + 8:i + 8 + n])
        i += 12 + n
    r = zlib.decompress(b''.join(z)); s = w * 3 + 1
    if (dep, col) != (8, 2) or any(r[::s]): raise ValueError('another kind of PNG: ' + p)
    return w, h, [r[y * s + 1:y * s + s] for y in range(h)]
CORNER = b'\x69' * 27
def drawings(p):
    """{(x, y, width, height): (state, drawing)} of every sunken box; the state says whether its text is black, grey, marked or missing"""
    w, h, Y = png(p); out = {}
    for y in range(1, h - 4):
        row, x = Y[y], -1
        while (x := row.find(CORNER, x + 1)) >= 0:
            if x % 3 or x < 6 or row[x - 3:x] == b'\x69' * 3 or Y[y - 1][x:x + 27] not in (b'\xa0' * 27, b'\xff' * 27): continue
            x -= 3; e = x + 3      # x is the outer border, that another box may cover
            while row[e:e + 3] == b'\x69\x69\x69': e += 3
            y2 = y + 1
            while y2 < h and Y[y2][x + 3:x + 6] == b'\x69\x69\x69': y2 += 1
            if y2 - y < 8 or e >= 3 * w - 9: x += 3; continue
            x0 = x; x += 3; l, r = x0 + 6, e; t = Y[y + 1][l:r]; b = t.find(b'\xe3\xe3\xe3')                                # a drop-down has its button at the right end
            if b > 0: r = l + b
            body = b''.join(Y[j][l:r] for j in range(y + 1, y2)); state = 'marked' if b'\x00\x78\xd7' in body or b'\x00\x78\xd4' in body else 'empty' if body == b'\xff' * len(body) else 'black' if b'\x00\x00\x00' in body else 'grey'
            out[x0 // 3, y, (e - x0) // 3, y2 - y] = state, hashlib.sha256(body).digest()[:10]
    return out
def grid(p):
    """the cells of the tables Hot Key and 2Tone decode, found by the lines between them"""
    w, h, Y = png(p); out = {}; ys = [y for y in range(85, h - 60) if Y[y][360:390] == b'\0' * 30]
    xs = [x for x in range(30, w - 25) if all(Y[ys[1] + 2 + n][3 * x:3 * x + 3] == b'\0\0\0' for n in range(14))]
    if xs[-1] - xs[0] > 400 and w - xs[-1] > 60: xs.append(w - 40)      # the last column of Hot Key has no line at its right
    for i, (a, b) in enumerate(zip(ys, ys[1:])):
        if b - a != 19: break
        for j, (l, r) in enumerate(zip(xs, xs[1:])):
            body = b''.join(Y[y][3 * l + 6:3 * r - 3] for y in range(a + 2, b - 1)); ground = body[:3]
            state = 'marked' if b'\x00\x78\xd7' in body or b'\x00\x78\xd4' in body else 'empty' if body == ground * (len(body) // 3) else 'black' if ground == b'\xff\xff\xff' else 'grey'
            out[i + 1, j + 1] = state, hashlib.sha256(body).digest()[:10]
    return out

def clashes(pairs):
    """pairs of a drawing with its state and a text: drawings that go with several texts, and texts with several drawings in one state"""
    a, b = collections.defaultdict(set), collections.defaultdict(set)
    for (state, h), t in pairs:
        t = '' if t == '[ ]' else t
        if state == 'empty': (t == '' or a[h].update(('', t)))
        else: a[h].add(t); b[state, t].add(h)
    return sum(len(v) > 1 for v in a.values()), sum(len(v) > 1 for v in b.values())
def match(ok):
    """gives every field a box of its own from those that fit"""
    of = {}
    def go(f, seen):
        for b in ok[f]:
            if b not in seen:
                seen.add(b)
                if b not in of or go(of[b], seen): of[b] = f; return True
        return False
    return {f for f in ok if not go(f, set())}

def boxes():
    say('== boxes ==')
    say('  Every field needs a box of its own whose drawings go one to one with the texts of the decoder, in all pictures of its kind of window (main build; the pictures of the other two are the same files).')
    V, D, skipped, total, unknown = collections.defaultdict(list), collections.defaultdict(list), 0, 0, collections.Counter()
    H = {k: {n: sha(open(f'{B}/held-back-2/{k}/pictures/{n}', 'rb').read()) for n in os.listdir(f'{B}/held-back-2/{k}/pictures')} for k in BUILDS}
    for k in ('second', 'control'): x = [n for n in H[k] if H['main'].get(n) != H[k][n]]; say(f'  {k}: {len(H[k])} pictures, {len(H[k]) - len(x)} the same as in main'); x and bad(k, len(x), 'pictures')
    T5 = collections.defaultdict(list)
    for s in samples('main'):
        d = decoded('main', s); T = {**d['lists'], **d['tables']}
        for kind, p, row, no in pictures('main', s):
            f = f'{B}/held-back-2/main/pictures/{p}.png'; total += 1
            if kind == 'friend': continue
            if ':table' in kind:
                if kind.endswith('140'): name, cols = 'HotKey_QuickCall', None; L_ = {l['line']: l['export'] for l in T[name]['lines']}
                elif kind.endswith('661'): L_ = {l['line']: [None] + [show(l['fields']['Hot Key: ' + c]) for c in ('Mode', 'Menu', 'Call Type', 'Call Object', 'Digi Call Type', 'Content')] for l in T['HotKey_HotKey']['lines']}
                else: L_ = {l['line']: [None] + [show(l['fields']['2Tone decode: ' + c]) for c in ('1st Tone Frequency[Hz]', '2nd Tone Frequency[Hz]', 'Response', 'Name')] for l in T['2Tone decode']['lines']}
                for (i, j), h in grid(f).items():
                    t = (L_[i][j] if j < len(L_[i]) else None) if i in L_ else ''
                    if t is None: unknown[f'{kind} column {j}'] += 1
                    else: T5[kind, j].append((h, t, f'{p} line {i}'))
                continue
            v = fields_of(d, kind, row, no)
            if v is None: skipped += 1; continue
            v = {a: b for a, b in v.items() if a != 'members' and a != 'Contact' and not (a == 'Content' and kind == 'sms') and next((q_ for q_ in SHOWN_NOT if q_.endswith(': ' + a) and (LIST.get(kind, ('', ''))[1] + a == q_ or kind == 'optional:Other')), None) is None}
            for i in (1, 2):                      # this window has a box for each of the 14 letters
                x = v.pop(f'Power-on Display, line {i}', None)
                if x is not None: v.update({f'Power-on Display, line {i}, letter {j + 1}': (x + ' ' * 14)[j].strip() for j in range(14)})
            V[kind].append((p, v)); D[kind].append(drawings(f))
    say(f'  {total} pictures; {skipped} show the window of a line that the decoder does not have')
    pairs = fields = weak = 0; broke = tried = 0
    for kind in sorted(V):
        names = sorted({a for _, v in V[kind] for a in v}); places = sorted({b for d in D[kind] for b in d}); ok, info = {}, {}
        for a in names:
            fit = []
            for b in places:
                if (b[2] < 14) != any(v.get(a) in ('[x]', '[ ]') for _, v in V[kind]): continue
                have = [(d[b], v[a]) for (_, v), d in zip(V[kind], D[kind]) if b in d and v.get(a) is not None and a in v]; lack = sum(b not in d and v.get(a) not in (None, 'Off') for (_, v), d in zip(V[kind], D[kind]))
                if have and not lack:
                    c = clashes(have)
                    if c[0] == 0: fit.append((c[1], b, len(have)))
            fit.sort(); ok[a] = [b for c, b, _ in fit if c == 0]; info[a] = fit
        lost = match(ok); fields += len(names)
        for a in names:
            u = sum(v.get(a) is None for _, v in V[kind] if a in v); unknown[f'{kind}: {a}'] += u
            pairs += sum(v.get(a) is not None for _, v in V[kind] if a in v); different = len({v.get(a) for _, v in V[kind]} - {None}); weak += different < 2
        for a in sorted(lost):
            best = info[a][:1]; LOST.append((kind, a, best[0][0] if best else None)); say(f'  to look at: {kind}, {a}: {"no box fits" if not best else f"the best box has {best[0][0]} texts with two drawings"}')
        # what the method notices: one text of one picture exchanged for another one of the same field
        for a in names:
            idx = [i for i, (_, v) in enumerate(V[kind]) if v.get(a) is not None]; vals = [V[kind][i][1][a] for i in idx]
            if a in lost or len(set(vals)) < 2: continue
            tried += 1; i = idx[len(idx) // 2]; old = V[kind][i][1][a]; new = next(x for x in vals if x != old); V[kind][i][1][a] = new
            again = any(b in ok[a] and not sum(clashes([(d[b], v[a]) for (_, v), d in zip(V[kind], D[kind]) if b in d and v.get(a) is not None])) for b in ok[a]); V[kind][i][1][a] = old; broke += not again
    say(f'  windows: {fields} fields of {len(V)} kinds, {pairs} pairs of a text and a drawing, {fields - len(LOST)} fields have such a box; {weak} fields have one text only')
    say(f'  one text exchanged for another one of the same field, once for each of {tried} fields: noticed for {broke}')
    for (kind, j), x in sorted(T5.items()):
        c = clashes([(h, t) for h, t, _ in x]); say(f'  table {kind}, column {j}: {len(x)} cells, {len({t for _, t, _ in x})} texts; drawings with two texts {c[0]}, texts with two drawings {c[1]}')
        if c[0]:
            by = collections.defaultdict(set); wh = collections.defaultdict(list)
            for h, t, p in x: by[h[1]].add(t); wh[h[1]].append(p)
            for h, t in by.items():
                if len(t) > 1: say('    two texts:', '; '.join(wh[h][:4]))
    say('  unknown:', dict(sorted((a, b) for a, b in unknown.items() if b)))
LOST = []

def talk():
    say('== talk ==')
    say('  Talk Around(Simplex) of every channel that was opened again, where this can be told apart (one of the two states of the export; in the other one all pictures agree), all samples of the main build: does its picture show what the export has?')
    c, lost, moved = collections.Counter(), [], collections.Counter()
    for d in ('open/main', 'open/first-set/main', 'held-back-2/main'):
        for f in sorted(glob.glob(f'{B}/{d}/records/*.json')):
            s = os.path.basename(f)[:-5]; e = f'{B}/{d}/exports/{s}/Channel.CSV'; r = json.load(open(f, encoding='utf-8')); n = -1
            if not os.path.exists(e): continue
            L_ = {x[0]: x for x in cells(e)[1:]}
            for x in r.get('read_again', []):
                n += x['row'] != 'table'; l = L_.get(str(x['row'])); p = f'{B}/{d}/pictures/{s}-{n}.png'
                if x['window'] != 'channel' or not l or not os.path.exists(p): continue
                if l[31] != 'On': moved[drawings(p)[436, 77, 11, 10][0] == 'empty'] += 1; continue
                far = abs(float(l[2]) - float(l[3])) > 47.4; tick = drawings(p)[436, 77, 11, 10][0] != 'empty'
                c[('the two frequencies more than 47.4 MHz apart' if far else 'not more than that') + (', one channel type' if l[4] == 'D-Digital' else ', the other channel types'), 'the same' if tick else 'OTHERWISE'] += 1
                if not tick: lost.append(f'{s}, picture {n}, line {x["row"]}, the record has it under ' + ('same' if 'Talk Around(Simplex)' in x['same'] else 'other'))
    for (a, b), n in sorted(c.items()): say(f'  {n:3} {b:9} {a}')
    say(f'  the other state: {moved[True]} pictures the same as the export, {moved[False]} otherwise'); [say('  otherwise:', x) for x in lost]
    say('  The check for the two samples of the second set, if the picture of the opened window counts as in the other cases:')
    C, X = checker(); f = 'Channel: Talk Around(Simplex)'
    for s in ('fresh-random-14', 'fresh-random-20'):
        n = [p for k, p, row, no in pictures('main', s) if (k, row) == ('channel', 1)][0]; before = drawings(f'{B}/held-back-2/main/pictures/{n.replace(s + "-", s + "-entered-")}.png').get((436, 77, 11, 10), ('?',))[0]
        x = copy.deepcopy(X[s]); w = x['lines']['Channel']['1']; was = w.get(f, C.SHARED['rows'][x['derived_Channel']]['1'].get(f)); by = 'the picture' if f in w else 'the rule for the export'; w[f] = False; a, b = C.Result(s), C.Result(s); C.compare(X[s], decoded('main', s), a); C.compare(x, decoded('main', s), b)
        say(f'    {s}: the picture before OK shows {"the same as" if before != "empty" else "something else than"} the export; the table expects {"the same as" if was is True else "something else than"} the export, by {by}; wrong values with the table {len(a.wrong)}, with the picture {len(b.wrong)}')


def edits():
    say('== edits ==')
    say('  Insert(Paste) after a line of the same list was cut or copied, in the two sets that were held back (departure 19 says that no sample of the second set has this)')
    for d in ('open/first-set/main', 'held-back-2/main'):
        for f in sorted(glob.glob(f'{B}/{d}/records/*edited-*.json')):
            s = os.path.basename(f)[:-5]; r = json.load(open(f, encoding='utf-8')); clip = {}; first = {}
            for i, x in enumerate(r['steps']):
                x = x.get('step') or ['']
                if x[0] == 'import': first.update(x[1])
                if x[0] != 'edit': continue
                if x[3:] == ['ctrl', 'i'] and x[1] in clip:
                    was = {(str(l[1]), str(l[2])): int(l[0]) for l in first.get(x[1], [])} if x[1] == 'Channel' else {}; now = {(l[1], l[2]): int(l[0]) for l in cells(f'{B}/{d}/exports/{s}/{x[1]}.CSV')[1:]} if was else {}
                    c = collections.Counter(now[k] - was[k] for k in was if k in now and was[k] > x[2])
                    bad(d, s, x[1], f'line {clip[x[1]][0]} is {clip[x[1]][1]}, then inserted at line {x[2]}; lines behind it that were imported and are exported:', ', '.join(f'{n} moved by {m}' for m, n in sorted(c.items())), '; the line that was cut or copied', 'was there' if clip[x[1]][0] in was.values() else 'was empty')
                if x[3:] in (['ctrl', 'x'], ['ctrl', 'c']): clip[x[1]] = x[2], {'x': 'cut', 'c': 'copied'}[x[4]]

# ---------------------------------------------------------------- the layout

def layout():
    say('== layout ==')
    t = open(f'{R}/{P}-layout.md', encoding='utf-8').read().split('\n'); T = {r['sample'] for r in tsv(f'{R}/{P}-hashes-open-main.tsv')} | {r['sample'] for r in tsv(f'{R}/{P}-hashes-held-back-main.tsv')}
    sect = sub = ''; n, un, base = collections.Counter(), [], {k: open(f'{B}/open/main/samples/baseline-{k}.rdt', 'rb').read() for k in ('new', 'filled')}
    for l in t:
        if l.startswith('## '): sect = l[3:]
        if l.startswith('### '): sub = l[4:]
        c = [x.strip() for x in re.split(r'(?<!\\)\|', l)[1:-1]]
        if len(c) == 6 and c[2] in ('sure', 'likely', 'unknown'):
            n[c[2]] += 1; N = [x for x in re.findall(r'`([\w.-]+)`', c[5])]; miss = [x for x in N if x not in T]
            for x in miss: bad('layout:', sub, c[0], 'names a sample that is not there', x)
            one = [x for x in N if x.startswith(('single-', 'number-', 'text-', 'cell-', 'column-', 'wanted'))]; moved = 0
            for x in N:
                p = f'{B}/open/main/samples/{x}.rdt'
                if os.path.exists(p): b = open(p, 'rb').read(); moved += b not in base.values()
            n['fields with a sample whose file differs from both baselines'] += moved > 0
            if c[2] == 'sure' and (not moved or not re.fullmatch(r'\d+', c[4]) or int(c[4]) < 2): un.append(f'{sub}: {c[0]} (values seen: {c[4]}, samples named: {len(N)}, of them other than a baseline: {moved})')
    same, other = [], 0
    for a in sorted(glob.glob(f'{B}/open/main/samples/single-*-a.rdt')):
        if os.path.exists(b := a[:-5] + 'b.rdt'):
            if open(a, 'rb').read() == open(b, 'rb').read(): same.append(os.path.basename(a)[7:-6])
            else: other += 1
    say(f'  pairs single-...-a and -b: {other} differ, {len(same)} are the same file, so this pair shows nothing about its field: {"; ".join(same)}')
    say(' ', dict(n)); say('  called sure with fewer than two values seen, or without a named sample whose file is not a baseline:', len(un)); [say('   ', x) for x in un]

# ---------------------------------------------------------------- a small reader, made from the tables of layout.md alone

def part_table(t):
    """the table of parts: a row of (depth, name, kind, content)"""
    i = t.index('## The parts of the file in their order'); out = []
    for l in t[i:]:
        if l.startswith('## Every byte'): break
        m = re.match(r'\|\s(\s*)(n\d+) \| ([^|]*) \| (.*) \|$', l)
        if m: out.append((len(m[1]) > 0, m[2], m[3].strip(), m[4].strip()))
    tops = []
    for deep, *x in out: (tops[-1][3] if deep else tops).append((*x, []))
    return tops
def take_text(b, i, c, got):
    if m := re.search(r'number of letters is in (n\d+) \+ (\d+)', c): n = got[m[1]][int(m[2])]; return b[i:i + n], i + n
    if m := re.match(r'a text of (\d+) letters', c): n = int(m[1]); return b[i:i + n], i + n
    m = re.match(r'a text of at most (\d+)', c); n = int(m[1]) if m else len(b); j = b.find(b'\0', i, i + n)
    return (b[i:i + n], i + n) if j < 0 else (b[i:j], j + 1)
def take(b, i, parts, got, lists, now=None):
    for name, kind, c, inner in parts:
        if i >= len(b): raise ValueError(f'the file ends in front of {name}')
        num = lambda k: int.from_bytes(b[i:i + k], 'little')
        if kind == 'fixed': n = int(c.split()[0]); got[name] = b[i:i + n]; i += n
        elif kind == 'text': got[name], i = take_text(b, i, c, got)
        elif kind == 'switch':
            got[name] = b[i:i + 1]; i += 1
            if got[name] != b'\0': i = take(b, i, inner, got, lists)
        elif kind == 'members':
            n, k = b[i], int(re.search(r'then (\d+) byte', c)[1]); got[name] = [b[i + 1 + k * j:i + 1 + k * j + k] for j in range(n)]; i += 1 + n * k
        elif kind == 'packed texts':
            bits, out = 0, []
            while len(out) < 6:
                w = b''
                while True:
                    v = (int.from_bytes(b[i + bits // 8:i + bits // 8 + 2], 'little') >> bits % 8) & 127; bits += 7
                    if not v: break
                    w += bytes([v])
                out.append(w)
            got[name] = out; i += (bits + 7) // 8
        elif kind == 'list':
            k = int(m[1]) if (m := re.search(r': (\d+) bytes with the number', c)) else 1; n = num(k); i += k; L = lists.setdefault(re.match(r'list ([^:]*):', c)[1], [])
            for _ in range(n): r = {}; i = take(b, i, inner, r, lists); L.append(r)
        elif kind == 'list with its size':
            k = int(re.search(r': (\d+) bytes with the size', c)[1]); end = i + k + num(k); i += k; L = lists.setdefault(re.match(r'list ([^:]*):', c)[1], [])
            while i < end - 1: r = {}; i = take(b, i, inner, r, lists); L.append(r)
            i = end
        elif kind == 'one for each record':
            for r in lists[re.search(r'of list ([^,]*),', c)[1]]: i = take(b, i, inner, r, lists)
        else: raise ValueError(kind)
    return i
def words(c):
    """'0 = `a`, 1 ... 3 = `b`, `c` ... `d`' as a table; None if it says something that this reader doesn't know"""
    o = {}
    for m in re.finditer(r'(\d+)(?: \.\.\. (\d+))? = (an empty text|`[^`]*`(?:, `[^`]*`)?(?: \.\.\. `[^`]*`)?)', c):
        a, z = int(m[1]), int(m[2] or m[1]); w = re.findall(r'`([^`]*)`', m[3]) or ['']
        if z == a: o[a] = w[0]
        elif all(re.search(r'\d+$', x) for x in (w[0], w[-1])):
            x, y = (int(re.search(r'\d+$', x)[0]) for x in (w[0], w[-1])); s = (y - x) // (z - a); [o.__setitem__(a + k, w[0][:len(w[0]) - len(str(x))] + str(x + s * k)) for k in range(z - a + 1)]
        else: return None
    return {k: v.replace('\\|', '|') for k, v in o.items()}
UNKNOWN = object()
class Reader:
    def __init__(self, md):
        self.t = md.split('\n'); self.parts = part_table(self.t); self.sub = {}; name = None
        for l in self.t[self.t.index('## Lists'):]:
            if l.startswith('### '): name = l[4:]; self.sub[name] = {'cols': []}
            c = [x.strip() for x in re.split(r'(?<!\\)\|', l)[1:-1]]
            if len(c) == 5 and c[0].isdigit(): self.sub[name]['cols'].append((c[1], c[2], c[3]))
            if name and (m := re.search(r'Number of the line: (n\d+) \+ (\d+)(?:, (\d) bytes)?(, less 1)?', l)): self.sub[name]['line'] = m[1], int(m[2]), int(m[3] or 1), bool(m[4])
        self.rows = {m[1]: m[2] for l in self.t if (m := re.match(r'\*\*row of choices (\d+):\*\* (.*)', l))}; self.skip = collections.Counter()
    def read(self, b):
        self.lists = {}; self.top = {}; end = take(b, 0, self.parts, self.top, self.lists); self.by = {}
        for n, L in self.lists.items():
            if 'line' in self.sub.get(n, {}): p, o, k, less = self.sub[n]['line']; self.by[n] = {int.from_bytes(r[p][o:o + k], "little") + less: r for r in L}
            else: self.by[n] = dict(enumerate(L, 1))
        return end == len(b)
    def cell(self, name, line, col):
        r = self.by[name][line]; h, c, sure = self.sub[name]['cols'][col]
        try: return self.value(c, r, line)
        except (NotImplementedError, KeyError, TypeError, IndexError, ValueError) as e: self.skip[f'{name}, column {col}'] += 1; return UNKNOWN
    def refer(self, c, r, x):
        m = re.search(r'a line number of list ([^,;]*)(?:, (less|plus) (\d+))?; shown is column "([^"]*)"(.*)', c); w = words(m[5].split('; no such line')[0]) or {}
        if x in w: return w[x]
        k = x + (int(m[3]) if m[2] and m[2] == 'plus' else -0) if m[2] != 'less' else x + 1      # "less 1": the file has the line number less 1
        if m[2] == 'plus': k = x - int(m[3])                                                       # "plus 1": the file has the line number plus 1
        if k not in self.by[m[1]]:
            n = re.search(r'no such line: (an empty text|`[^`]*`)', c)
            if not n: raise NotImplementedError
            return n[1].strip('`') if n[1][0] == '`' else ''
        L = self.sub[m[1]]['cols']; return self.cell(m[1], k, next(i for i, z in enumerate(L) if z[0] == m[4]))
    def value(self, c, r, line):
        if c == 'the line number of the record': return str(line)
        if m := re.fullmatch(r'the text (n\d+)', c): return r[m[1]].decode('cp1252')
        if m := re.fullmatch(r'text (\d) of the packed texts (n\d+)', c): return r[m[2]][int(m[1]) - 1].decode('cp1252')
        if m := re.match(r'depends on (n\d+) \+ (\d+)(?: \([^)]*\))?: (.*)', c):
            x = r[m[1]][int(m[2])]; b = m[3]
            if z := re.match(r'see row of choices (\d+)', b): b = self.rows[z[1]]
            z = re.search(rf'(?:^|; ){x}: (.*?)(?=; \d+: |$)', b); return self.value(z[1], r, line)
        if m := re.fullmatch(r'always (an empty text|`([^`]*)`)', c): return m[2] or ''
        if m := re.match(r'members in (n\d+), (\d) bytes? each(, the number in the last (\d))?', c):
            sep = re.search(r'with `(.*?)` between', c); sep = sep[1].replace('\\|', '|')
            return sep.join(self.refer(c, r, int.from_bytes(x[-int(m[4]):] if m[4] else x, 'little')) for x in r[m[1]])
        if m := re.match(r'A \((.*?)\) plus or minus B \((.*?)\); sign: (n\d+) \+ (\d+)', c):
            f = lambda s: int.from_bytes(r[(z := re.match(r'(n\d+) \+ (\d+), (\d) bytes', s))[1]][int(z[2]):int(z[2]) + int(z[3])], 'little'); s = words(c.split('sign:')[1])[r[m[3]][int(m[4])]]
            v = f(m[1]) + (f(m[2]) if s == '+' else -f(m[2]) if s == '-' else 0); return f'{v // 100000}.{v % 100000:05}'
        m = re.match(r'(n\d+) \+ (\d+)(?:, (\d+) bytes?)?(?:, bits ([0-9a-f]+))?: (.*)', c)
        if not m: raise NotImplementedError
        p, o, k = r[m[1]], int(m[2]), int(m[3] or 1); x = int.from_bytes(p[o:o + k], 'little'); d = m[5]
        if m[4]: mask = int(m[4], 16); x = (x & mask) >> (mask & -mask).bit_length() - 1
        if 'a line number of list' in d: return self.refer(d, r, x)
        if d.startswith('3 octal figures'): return f'D{x % 512:03o}' + ('I' if x >= 512 else 'N')
        if d.startswith('number'):
            w = words(d) or {}
            if x in w: return w[x]
            if ' Hz, written' in d: raise NotImplementedError
            if z := re.match(r'number x 1/(\d+), written with (\d) decimals', d): q_ = int(z[1]); return f'{x // q_}.{x % q_ * 10 ** int(z[2]) // q_:0{z[2]}}'
            if z := re.match(r'number x (\d+)', d): return str(x * int(z[1]))
            if z := re.match(r'number \+ (\d+)', d): return str(x + int(z[1]))
            if d == 'number' or d.startswith('number;'): return str(x)
            raise NotImplementedError
        return words(d)[x]

def text():
    say('== text =='); say('  A reader that knows nothing but the tables of layout.md (parts, lists, rows of choices), written by the auditor, reads the exported lists of the second set, main build.')
    X = Reader(open(f'{R}/{P}-layout.md', encoding='utf-8').read()); same = collections.Counter(); wrong = collections.defaultdict(list); absent = collections.Counter(); whole = 0
    for s in samples('main'):
        if not X.read(open(f'{B}/held-back-2/main/samples/{s}.rdt', 'rb').read()): bad(s, 'the parts do not end at the end of the file'); continue
        whole += 1
        for name in X.sub:
            f = f'{B}/held-back-2/main/exports/{s}/{name}.CSV'
            if not os.path.exists(f) or not X.sub[name]['cols']: continue
            for row in cells(f)[1:]:
                n = int(row[0])
                if n not in X.by[name]: absent[name] += 1; continue
                for c in range(len(X.sub[name]['cols'])):
                    v = X.cell(name, n, c)
                    if v is UNKNOWN: continue
                    if v == row[c]: same[name] += 1
                    else: wrong[f'{name}, column {c}'].append(f'{s} line {n}')
    say(f'  files whose parts end exactly at the end of the file: {whole} of {len(samples("main"))}'); say(f'  cells the same: {sum(same.values())} {dict(same)}')
    for k, v in wrong.items(): bad(k, len(v), 'cells, first', v[0])
    say(f'  cells that this reader leaves out: {dict(X.skip)}'); say(f'  lines of an export that are not in the file: {dict(absent)}')

# ---------------------------------------------------------------- the check

def checker():
    if not CHECKER:
        spec = importlib.util.spec_from_file_location('check', f'{R}/{P}-check.py'); C = importlib.util.module_from_spec(spec); spec.loader.exec_module(C)
        C.begin(TABLE, f'{R}/{P}-layout.json', json.load(open(f'{R}/{P}-expect-letters.json', encoding='utf-8'))['choices']); CHECKER.append((C, {json.loads(l)['sample']: json.loads(l) for l in C.table_lines(TABLE)[1]}))
    return CHECKER[0]
CHECKER = []
def check():
    say('== check =='); say('  The comparison of -check.py gets the output of the decoder for the second set, main build, changed in one way. "passes" means that no value is called wrong.')
    C, X = checker()
    S = samples('main'); O = {s: decoded('main', s) for s in S}
    def run(change, names=S):
        w = collections.Counter(); r_ = collections.Counter()
        for s in names:
            d = copy.deepcopy(O[s]); r_['changed'] += change(d) or 0; r = C.Result(s); C.compare(X[s], d, r); w.update(x[0] for x in r.wrong); r_['compared'] += sum(r.compared.values())
        return w, r_
    c = collections.Counter(); no = lambda v: isinstance(v, list) and v[:1] == ['-']; rows = C.SHARED['rows']
    for s in S:
        x = X[s]
        for n, h in x['exports'].items():
            c['cells of exports'] += sum(map(len, rows[h])); own = x['lines'].get(n, {})
            c['fields of a line, by a rule from the same line of the export'] += sum(not no(v) and a not in own.get(k, {}) for k, f in (rows.get(x.get('derived_' + n)) or {}).items() for a, v in f.items()); c['fields of a line, from its own window'] += sum(not no(v) for f in own.values() for v in f.values())
        c['fields that are there once'] += sum(not no(v) for v in x['fields'].values())
    say('  what the table of expected values has for these samples:', dict(c)); say('  different frequency modes in them:', len({X[s]['code'] for s in S}), 'of 14 in the layout')
    w, r_ = run(lambda d: 0); say(f'  unchanged: {sum(w.values())} wrong, {r_["compared"]} compared'); w and bad('check: unchanged output')
    walk = lambda d: [v for g in (d['lists'], d['tables']) for t in g.values() for l in t['lines'] for v in [l.get('fields') or {}]] + [d['fields']]
    def each(do):
        def f(d):
            n = 0
            for v in walk(d):
                for a in v: n += bool(do(v, a))
            return n
        return f
    lines = lambda d: [(n, l) for g in (d['lists'], d['tables']) for n, t in g.items() for l in t['lines']]
    def pop(key): return lambda d: sum(l.pop(key, None) is not None for _, l in lines(d))
    def missing(v, a): return isinstance(v[a], dict) and [v[a].update({k: 12345}) for k in ('missing_line', 'missing_member') if k in v[a]]
    def null(v, a):
        if isinstance(v[a], dict) and 'choice' in v[a]: v[a]['choice'] = None; return 1
    def list_choice(v, a):
        if isinstance(v[a], dict) and 'line' in v[a] and v[a].get('choice') is not None: v[a]['choice'] += 1000; return 1
    def list_name(v, a):
        if isinstance(v[a], dict) and 'list' in v[a]: v[a]['list'] = 'another'; return 1
    def head(d):
        for g in (d['lists'], d['tables']):
            for t in g.values():
                if t['header']: keep = {c for l in t['lines'] for c, v in enumerate(l['export']) if isinstance(v, dict)}; t['header'] = [h if c in keep else 'x' for c, h in enumerate(t['header'])]
        return sum(bool(t['header']) for g in (d['lists'], d['tables']) for t in g.values())
    def only(names, new):
        def f(d):
            n = 0
            for v in walk(d):
                for a in names:
                    if a in v and new is not None and not (isinstance(v[a], dict) and 'unknown' in v[a]): v[a] = new(v[a]); n += 1
            return n
        return f
    other = lambda v: (not v) if isinstance(v, bool) else 'zz' if isinstance(v, str) else {**v, 'text': 'zz'}
    opened = {s: {(k, row) for k, _, row, _ in pictures('main', s)} for s in S}
    def closed(d):
        s = next(x for x in S if O[x]['file']['bytes'] == d['file']['bytes'] and O[x]['fields'] == d['fields']); n = 0
        for name, key, F in (('Channel', 'channel', C.ONLY_WINDOW['Channel']), ('ScanList', 'scan', C.ONLY_WINDOW['ScanList'])):
            for l in d['lists'][name]['lines']:
                if (key, l['line']) not in opened[s]:
                    for a in F: l['fields'][a] = other(l['fields'][a]); n += 1
        return n
    def sign(d): d['file']['signature'] = ['x']; d['unexplained'] = []; d['notes'] = ['a constant byte has another value']; return 1
    def extra(d): d['more'] = 1; return 1
    def hidden(d):
        n = 0
        for t in d['lists'].values(): n += bool(t.get('not_exported')) ; t.pop('not_exported', None)
        return n
    when = C.SHARED['when']
    def dunno(d):
        n = 0
        for g in ('lists', 'tables'):
            for name, t in d[g].items():
                for l in t['lines']:
                    for a, v in (l.get('fields') or {}).items():
                        if a in when and not (isinstance(v, dict) and 'unknown' in v): l['fields'][a] = {'unknown': 'x'}; n += 1
        return n
    def always(d):
        n = 0
        for g in ('lists', 'tables'):
            for name, t in d[g].items():
                for c, h in enumerate(t['header'] or ()):
                    if C.ALWAYS in when.get(f'{name}, column "{h}"', ()):
                        for l in t['lines']: n += not isinstance(l['export'][c], dict); l['export'][c] = {'unknown': 'x'}
        return n
    def twin(d):
        n = 0; T = {**d['lists'], **d['tables']}
        for name, (o, cols) in REFER.items():
            key = {l['line']: tuple(l['export'][c] if not isinstance(l['export'][c], dict) else None for c in cols.values()) for l in T[o]['lines']}; same = collections.defaultdict(list); [same[v].append(k) for k, v in key.items()]
            for l in T[name]['lines']:
                for i, m in enumerate(l['members']):
                    z = [k for k in same.get(key.get(m), ()) if k != m]
                    if z: l['members'][i] = z[0]; n += 1
        return n
    for what, f in (('a member is another line with the same cells', twin), ('"unknown" for every field of a line for which the layout names some condition', dunno), ('"unknown" in every column that the layout calls always unknown', always), ('wrong values in the 13 fields of a channel and 2 of a scan list that only the window has, on every line whose window was not opened again', closed), ('missing_line and missing_member have another number', each(missing)),
                    ('missing_lines is left out', pop('missing_lines')), ('in_file is left out', pop('in_file')), ('every number of a choice is null', each(null)), ('the number of the choice is another one where a field names a line of a list', each(list_choice)), ('the name of the list is another one where a field names a line of a list', each(list_name)),
                    ('every header is another one, but for columns that have an unknown cell', head), ('another signature, nothing in unexplained, and a note that a constant byte differs', sign), ('line 101 of FM and AM Air (not_exported) is left out', hidden), ('a key that the description does not have', extra)):
        w, r_ = run(f); say(f'  {"passes" if not w else "FAILS "} {r_["changed"]:7} changed: {what}' + ('' if not w else f' ({sum(w.values())} wrong)'))
    # one value of every field, in one sample; then in every sample that has it
    F = collections.defaultdict(list)
    for s in S:
        for g in ('fields',):
            for a, v in O[s]['fields'].items(): F[a].append((s, None, None, a))
        for g in ('lists', 'tables'):
            for n, t in O[s][g].items():
                for i, l in enumerate(t['lines']):
                    for a in l.get('fields') or {}: F[a].append((s, g + '/' + n, i, a))
                    for c in range(len(l.get('export') or ())): F[f'{n}, column {c}'].append((s, g + '/' + n, i, c))
    size = {s: O[s]['file']['bytes'] for s in S}; blind, noticed, unk = [], 0, []; kind = {v[0]: k for k, v in LIST.items() if k != 'gpsdeg'}
    def seen_window(x): return x[1] is not None and (kind.get(x[1].split('/', 1)[1]), O[x[0]][x[1].split('/')[0]][x[1].split('/', 1)[1]]['lines'][x[2]]['line']) in opened[x[0]]
    for a, L_ in sorted(F.items()):
        L_ = sorted(L_, key=lambda x: (not seen_window(x), size[x[0]])); seen = tried = 0; know = []
        for s, g, i, c in L_:
            o = O[s] if g is None else O[s][g.split('/')[0]][g.split('/', 1)[1]]['lines'][i]; box = o['fields'] if isinstance(c, str) else o['export']
            if isinstance(box[c], dict) and 'unknown' in box[c]: continue
            know.append((s, box, c))
        if not know: unk.append(a); continue
        by = {s for s, _, _ in know}
        for s, box, c in know[:60]:
            old = box[c]; box[c] = other(old); r = C.Result(s); C.compare(X[s], O[s], r); box[c] = old; tried += 1
            if r.wrong: seen = 1; break
        noticed += seen
        if not seen: blind.append((a, tried, len(by)))
    say(f'  one value of a field or column changed: {noticed} of {len(F)} noticed; always unknown: {len(unk)}: {"; ".join(unk)}')
    for a, t, n in blind: say(f'    not noticed: {a}, {t} tries, the field is known in {n} samples')
    if blind: bad('check: fields where a wrong value is not noticed', len(blind))


def main(argv):
    global B, R, W, READ, TABLE
    READ = TABLE = None
    for o in ('--readings', '--table'):
        if o in argv: i = argv.index(o); v = argv[i + 1]; del argv[i:i + 2]; READ, TABLE = (v, TABLE) if o == '--readings' else (READ, v)
    if len(argv) < 4: print(__doc__, file=sys.stderr); return 2
    B, R, W = map(os.path.abspath, argv[1:4]); TABLE = TABLE or f'{W}/expected-main.jsonl'; parts = argv[4:] or ['record', 'exports', 'keys', 'eye', 'boxes', 'talk', 'edits', 'layout', 'text', 'check']
    for x in parts: {'record': record, 'exports': exports, 'keys': keys, 'eye': eye, 'boxes': boxes, 'talk': talk, 'edits': edits, 'layout': layout, 'text': text, 'check': check}[x]()
    say(f'== {len(BAD)} differences in {", ".join(parts)} =='); return 1 if BAD else 0

if __name__ == '__main__': sys.exit(main(sys.argv))
