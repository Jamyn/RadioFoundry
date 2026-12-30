# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The open samples `wanted3-*`: friends in far lines of a long Digital Contact List, and channels of every type with every Band Width, Optional Signal and Squelch Mode, with and without a tone, as the import takes them.
All names, numbers and callsigns are made up."""
import importlib, itertools, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); L = importlib.import_module('anytone-rdt-d578uv-long'); G = S.G; C = S.COLUMNS
# ---- 1: the Friend List
FAR = (1, 255, 256, 257, 65535, 65536, 65537, 131072, 131073, 199999, 200000)
def above(n, most, many): return tuple(sorted(random.Random(f'D578UV wanted3, friends above {n}').sample(range(n + 1, most), many)))
HALF = (262144, *above(262144, 500000, 3), 500000)
def people(seed, n, lines): return ['long', L.spec(seed, n, 'none', 'mixed', ('City', 'State', 'Country', 'Remarks'), private=lines)]      # Friend List finds private calls only, so these lines are private calls
def friends():
    a = [people('wanted3 friends a, 31', 200000, FAR), ['long-friend', dict(lines=FAR)]]
    return [('01-a', 'new', *a), ('01-b', 'new', people('wanted3 friends b, 4', 500000, HALF), ['long-friend', dict(lines=HALF)]),
        ('01-c', 'new', *a, ['reopen'], ['long-friend', dict(out=[7])], ['long-line', dict(friend=3), 'delete'], ['long-line', 300, 'delete'])]      # taken out: the friend in line 131072. Deleted from the long list: the friend in line 257, and line 300, which is no friend
# ---- 2: channels as the import takes them
TYPES, WIDTHS, SIGNALS, MODES = (C[k] for k in ('Channel Type', 'Band Width', 'Optional Signal', 'Squelch Mode')); SHORT = {'A-Analog': 'AN', 'D-Digital': 'DI', 'A+D TX A': 'AD', 'D+A TX D': 'DA'}
COMBINATIONS = list(itertools.product(TYPES, WIDTHS, SIGNALS, range(len(MODES)), (False, True)))      # channel type, band width, optional signal, squelch mode, and whether CTCSS/DCS Decode has a tone
def settings(q, tone='88.5'):
    """the columns of the import for one of the combinations"""
    kind, width, signal, mode, has = q; return {'Channel Type': kind, 'Band Width': width, 'Optional Signal': signal, 'Squelch Mode': MODES[mode], 'CTCSS/DCS Decode': tone if has else 'Off'}
def label(q): return f'{SHORT[q[0]]}{q[1][:2]} {q[2][:3]} S{q[3]} {"tone" if q[4] else "off"}'      # the name of the channel says what was imported
def tones(kind, width, encode, reverse):
    """the same forty channels as plain ones, but with a tone in CTCSS/DCS Encode, with Reverse on, or both: Reverse decides which of the two tones counts for Squelch Mode in the window"""
    codes, (_, d), again = channels(kind, width); h = G.HEAD['Channel']
    for c in d['Channel']: c[h.index('CTCSS/DCS Encode')] = 'D023N' if encode else 'Off'; c[h.index('Reverse')] = 'On' if reverse else 'Off'
    return [codes, ['import', d], again]
def channels(kind, width, seed=None):
    """the forty channels of one type and one band width, on the lines 1 to 40. With a seed everything else about them is at random, and the tones are CTCSS and DCS in turn"""
    r = random.Random(f'D578UV wanted3, {seed}'); own = [q for q in COMBINATIONS if q[:2] == (kind, width)]; F = S.FILLED; out = []; fixed = set(settings(own[0])) | {'Contact', 'Radio ID'}
    for n, q in enumerate(own, 1):
        rx, tx = (f'{(r.randrange(160200, 191800) if seed else 160000 + 40 * n + d) / 400:.5f}' for d in (0, 1200)); more = {}
        if seed:
            c = r.choice(F['ContactTalkGroups']); more = {k: str(r.choice(list(v))) for k, v in C.items() if k not in fixed}
            more.update({'Contact': c[2], 'Contact Call Type': c[3], 'Contact TG/DMR ID': c[1], 'Radio ID': r.choice(F['RadioIDList'])[2]})
        out.append(G.channel(n, label(q), rx, tx, **{**more, **settings(q, r.choice([t for t in S.TONES if t.startswith('D') == (n % 4 < 2) and t != 'Off']) if seed else '88.5')}))
    lists = {k: F[k] for k in ('RadioIDList', 'ContactTalkGroups', 'ReceiveGroupCallList', '5ToneEncode', '2ToneEncode')}
    if seed: lists['ScanList'] = [[str(i), old[1], *('|'.join(c[k] for c in m) for k in (1, 2, 3)), *old[5:]] for i, old in enumerate(F['ScanList'], 1) for m in [r.sample(out, 3)]]
    codes = [S.win('dtmf', 1, ('M1', '12A'), ('M2', '20B'), ('M3', '4567'))]      # with no codes a DTMF ID of 2 becomes 1
    return [*codes, ['import', {'Channel': out, **lists}], ['again', '', '', [c[1] for c in out]]]
def types():
    out = [(f'02-{SHORT[k].lower()}{w[:2]}-{x}', 'new', *channels(k, w, seed and f'{k}, {w}')) for x, seed in (('plain', False), ('random', True)) for k in TYPES for w in WIDTHS]
    return out + [(f'02-{SHORT[k].lower()}{w[:2]}-{x}', 'new', *tones(k, w, *q)) for i, (x, q) in enumerate((('encode', (True, False)), ('reverse', (False, True)), ('both', (True, True)))) for j, k in enumerate(TYPES) for w in [WIDTHS[(i + j) % 2]]]
def samples(): return [S.sample('wanted3', *x) for x in friends() + types()]
def trial():
    """tries, not samples: how the CPS looks for a friend, and one of the samples with channels"""
    lines = (1, 2, 3, 65537, 199999); return [S.sample('wanted3try', 'friends', 'new', people('wanted3 try', 200000, lines), ['long-friend', dict(lines=lines)], ['reopen'], ['long-friend', dict(out=[1])], ['long-line', dict(friend=3), 'delete']), S.sample('wanted3try', 'channels', 'new', *channels('D+A TX D', '25K', 'a try'))]
