# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The open samples about one question: when does the window Channel show the tick of Talk Around(Simplex) after a codeplug was saved and opened again, and when doesn't it?
Number 1 makes four older samples again from their own steps, so that the files are the same, and looks at the channel whose tick was missing in a picture. Number 2 is one codeplug with every channel type and many distances between the two frequencies. Number 3 sets the box in the window. Numbers 4 to 7 weren't asked for: more distances, other ways through the fields of the window, and other settings of the channel, to prove a first explanation wrong.
Besides its steps every sample has `looks`, the plan that anytone-rdt-d578uv-looks.py follows once the sample is saved, opened again and exported."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); K = S.K; BOX = 'Talk Around(Simplex)'
AGAIN = dict(a=('held', 'random-13', 1), b=('open', 'wanted-08-alias', 3), c=('held2', 'fresh-random-14', 1), d=('held2', 'fresh-random-20', 1))      # where the steps are, the name of the older sample, and the channel
TYPES = K.CHOICES['channel']['Channel Type']
PAIRS = [('440.00000', '440.00000')] + [(f'{410 + d:.5f}', '410.00000') for d in (5, 46, 47, 47.25, 47.375, 47.4, 47.5, 48, 60)] + [('405.00000', '145.00000'), ('440.00000', '140.00000')]      # the higher and the lower frequency
OFF = [PAIRS[0], PAIRS[8], PAIRS[10]]; HAND = [(TYPES[0], 0), (TYPES[0], 10), (TYPES[1], 8), (TYPES[1], 10), (TYPES[2], 10), (TYPES[3], 4)]
MORE = [(f'{410 + d:.5f}', '410.00000') for d in (10, 15, 20, 25, 30, 35, 40, 45)] + [('447.37500', '400.00000'), ('480.00000', '432.62500'), ('480.00000', '400.00000'), ('400.00000', '174.00000'), ('480.00000', '136.00000')] + [(f'{136 + d:.5f}', '136.00000') for d in (5, 20, 38)]      # number 4: what lies between 5 and 46, the same distance elsewhere, the ends of both bands, and VHF alone
WAYS = [(TYPES[1], 0), (TYPES[1], 8), (TYPES[1], 10), (TYPES[0], 10)]
TONES = [('D023N', 'Off'), ('Off', 'D023N'), ('D023N', 'D754I'), ('100.0', 'Off')]; tones = lambda a, b: {'CTCSS/DCS Decode': a, 'CTCSS/DCS Encode': b}
def settings():
    """number 6: two frequencies 48 MHz apart with other settings of the channel, one at a time; the same frequency with some of them; and very small distances"""
    D, A = TYPES[1], TYPES[0]; far, one = PAIRS[8], PAIRS[0]; out = [(kind, *far, 'On', tones(*t)) for kind in TYPES for t in TONES]
    out += [(D, *far, 'On', q) for q in ({'DMR MODE': 0}, {'DMR MODE': 2}, {'DMR MODE': 3}, {'Correct Frequency[Hz]': 420}, {'PTT Prohibit': 'On'}, {'Work Alone': 'On'}, {'Auto Scan': 1}, {'APRS RX': 'On'}, {'APRS Report Type': 'Digital'}, {'Exclude Channel From Roaming': 1})] + [(A, *far, 'On', q) for q in ({'Correct Frequency[Hz]': 420}, {'Reverse': 'On'}, {'Optional Signal': 'DTMF'}, {'APRS Report Type': 'Analog'})]
    out += [(D, *one, 'On', {'DMR MODE': n}) for n in (0, 2, 3)] + [(A, *one, 'On', tones(*TONES[0]))]; return out + [(D, f'{440 + a:.5f}', f'{440 + b:.5f}', 'On', {}) for a, b in ((0.0125, 0), (0, 0.0125), (1, 0), (0, 1))]
def reverse():
    """number 7: Reverse, which took the tick away in number 6, with every channel type and three distances, and the settings that number 6 doesn't have, one at a time"""
    A, D = TYPES[:2]; far, one = PAIRS[8], PAIRS[0]; R = {'Reverse': 'On'}; out = [(kind, *q, 'On', R) for kind in TYPES for q in (one, far, far[::-1])] + [(A, *far, 'Off', R), (A, *far, 'On', {**R, **tones(*TONES[0])})]
    out += [(A, *far, 'On', q) for q in ({'Band Width': '25K'}, {'Transmit Power': 'Turbo'}, {'Busy Lock/TX Permit': 'Channel Free'}, {'Squelch Mode': 'CTCSS/DCS'}, {'Optional Signal': '2Tone'}, {'Optional Signal': '5Tone'}, {'PTT ID': 'Start'}, {'Work Alone': 'On'}, {'PTT Prohibit': 'On'})]
    return out + [(D, *far, 'On', q) for q in ({'TDMA': 'On'}, {'TDMA Adaptive': 'On'}, {'Call Confirmation': 'On'}, {'SMS Confirmation': 'On'}, {'DataACK Disable': 1}, {'Send Talker Alias': 1}, {'Ranging': 'On'}, {'Simplex': 'On'}, {'Slot': 2}, {'Busy Lock/TX Permit': 'Different Color Code'})]
def tick(no, id, steps, looks, **more): return dict(S.sample('tick', f'{no:02}' + (f'-{id}' if id else ''), 'new', *steps), looks=looks, **more)
def codeplug(channels):
    """an import of channels (type, receive, transmit, box, and perhaps other settings) that are the same otherwise, with one contact and one radio ID"""
    rows = [dict(no=i, name=f'TICK LINE {i}', rx=rx, tx=tx, Contact='TG SORREL', **{'Channel Type': kind, BOX: box, 'DMR MODE': 1, **(more[0] if more else {})}) for i, (kind, rx, tx, box, *more) in enumerate(channels, 1)]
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
    hand = [(kind, *PAIRS[i], 'Off') for kind, i in HAND]; rows = list(range(1, len(hand) + 1)); out.append(tick(3, '', [codeplug(hand)] + [st for r in rows for st in (S.win('channel', r, (BOX, True)), ['tick', r])], [['again', rows]]))
    lines = [(TYPES[1], *q, 'On') for hi, lo in MORE for q in ((hi, lo), (lo, hi))]; out.append(tick(4, '', [codeplug(lines)], [['all', list(range(1, len(lines) + 1)), False]]))
    lines = [(kind, *PAIRS[i][::z], 'On') for kind, i in WAYS for z in ((1,) if not i else (1, -1))]; out.append(tick(5, '', [codeplug(lines)], [['ways', list(range(1, len(lines) + 1))]]))
    lines = settings(); out.append(tick(6, '', [codeplug(lines)], [['all', list(range(1, len(lines) + 1)), False]], other=other(lines)))
    lines = reverse(); out.append(tick(7, '', [codeplug(lines)], [['all', list(range(1, len(lines) + 1)), False], ['one', 2, 1]], other=other(lines), whole=[1, 2, 5])); return out
def other(lines): return {i: ', '.join(f'{k} {v}' for k, v in q[4].items()) for i, q in enumerate(lines, 1)}
def trial():
    """a try of every kind of look on a few channels"""
    far = codeplug([(TYPES[0], *PAIRS[0], 'On'), (TYPES[1], *PAIRS[10], 'Off')]); rows = far[1]['Channel']; rows.append([*rows[1]]); rows[2][0] = '3'; rows[2][1] = 'TICK LINE 3'; rows[2][S.G.HEAD['Channel'].index(BOX)] = 'On'
    return [tick(90, 'looks', [far], [['all', [1, 3], True]]), tick(91, 'hand', [far, S.win('channel', 2, (BOX, True)), ['tick', 2]], [['again', [2]], ['ways', [1, 2]]])]
