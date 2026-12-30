# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The open samples about one question: when does the window Channel show the tick of Talk Around(Simplex) after a codeplug was saved and opened again, and when doesn't it?
Number 1 makes four older samples again from their own steps, so that the files are the same, and looks at the channel whose tick was missing in a picture. Number 2 is one codeplug with every channel type and many distances between the two frequencies. Number 3 sets the box in the window.
Besides its steps every sample has `looks`, the plan that anytone-rdt-d578uv-looks.py follows once the sample is saved, opened again and exported."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); K = S.K; BOX = 'Talk Around(Simplex)'
AGAIN = dict(a=('held', 'random-13', 1), b=('open', 'wanted-08-alias', 3), c=('held2', 'fresh-random-14', 1), d=('held2', 'fresh-random-20', 1))      # where the steps are, the name of the older sample, and the channel
TYPES = K.CHOICES['channel']['Channel Type']
PAIRS = [('440.00000', '440.00000')] + [(f'{410 + d:.5f}', '410.00000') for d in (5, 46, 47, 47.25, 47.375, 47.4, 47.5, 48, 60)] + [('405.00000', '145.00000'), ('440.00000', '140.00000')]      # the higher and the lower frequency
OFF = [PAIRS[0], PAIRS[8], PAIRS[10]]; HAND = [(TYPES[0], 0), (TYPES[0], 10), (TYPES[1], 8), (TYPES[1], 10), (TYPES[2], 10), (TYPES[3], 4)]
def tick(no, id, steps, looks, **more): return dict(S.sample('tick', f'{no:02}' + (f'-{id}' if id else ''), 'new', *steps), looks=looks, **more)
def codeplug(channels):
    """an import of channels (type, receive, transmit, box) that are the same otherwise, with one contact and one radio ID"""
    rows = [dict(no=i, name=f'TICK LINE {i}', rx=rx, tx=tx, Contact='TG SORREL', **{'Channel Type': kind, BOX: box, 'DMR MODE': 1}) for i, (kind, rx, tx, box) in enumerate(channels, 1)]
    d = S.lists(rows, [S.contact(1, 73015, 'TG SORREL')], [('2690127', 'ID SORREL')], [], [], []); return ['import', {k: v for k, v in d.items() if v}]
def grid():
    """number 2: for each channel type every distance with the receive frequency as the higher one and as the lower one, with On, then three with Off"""
    out = []
    for kind in TYPES: out += [(kind, a, b, 'On') for hi, lo in PAIRS for a, b in dict.fromkeys(((hi, lo), (lo, hi)))] + [(kind, *p, 'Off') for p in OFF]
    return out
def samples():
    known = {}; out = []
    for x, (what, name, row) in AGAIN.items():
        if what not in known: known[what] = {q['id']: q for q in S.samples(what)}
        out.append(tick(1, x, known[what][name]['steps'], [['one', row, 1]], like=(what, name)))
    lines = grid(); out.append(tick(2, '', [codeplug(lines)], [['all', list(range(1, len(lines) + 1)), True]]))
    hand = [(kind, *PAIRS[i], 'Off') for kind, i in HAND]; rows = list(range(1, len(hand) + 1)); out.append(tick(3, '', [codeplug(hand)] + [st for r in rows for st in (S.win('channel', r, (BOX, True)), ['tick', r])], [['again', rows]])); return out
def trial():
    """a try of every kind of look on two channels, one of them far down in the list"""
    far = codeplug([(TYPES[0], *PAIRS[0], 'On'), (TYPES[1], *PAIRS[10], 'Off')]); rows = far[1]['Channel']; rows.append([*rows[1]]); rows[2][0] = '60'; rows[2][1] = 'TICK LINE 60'; rows[2][S.G.HEAD['Channel'].index(BOX)] = 'On'
    return [tick(90, 'looks', [far], [['all', [1, 60], True], ['one', 60, 1]]), tick(91, 'hand', [far, S.win('channel', 2, (BOX, True)), ['tick', 2]], [['again', [2]]])]
