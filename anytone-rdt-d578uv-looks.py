# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Looks at the box Talk Around(Simplex) in the window Channel, for the samples of anytone-rdt-d578uv-tick.py. For every look it is written down what the box shows, where the focus is, and which windows were open before.
The first picture is made as soon as the window stands, before any key or click in it; the second one half a second later, still without a key; then one after each Tab. The box is read from the picture only."""
import importlib, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); G = importlib.import_module('anytone-rdt-d578uv-lists'); K = importlib.import_module('anytone-rdt-d578uv-choices'); T = importlib.import_module('anytone-rdt-d578uv-table')
BOX = 'Talk Around(Simplex)'; X, Y = next((x, y) for x, c in T.WINDOWS['channel'].items() for y, l in c.items() if l == BOX)
HEAD = ['sample', 'build', 'runner', 'number', 'look', 'channel', 'channel_type', 'receive', 'transmit', 'apart', 'other_settings', 'entered', 'export', 'as_entered', 'looks_before_since_start', 'looks_before_in_all', 'channel_before', 'window_before', 'first', 'half_a_second_later', 'after_tab_1', 'after_tab_2', 'after_tab_3', 'focus_first', 'focus_after_tab_1', 'focus_after_tab_2', 'focus_after_tab_3', 'own_look', 'own_look_after', 'own_look_focus', 'closed_with']
COLUMN = {'Channel Type': 'Channel Type', 'Receive Frequency': 'Receive Frequency', 'Transmit Frequency': 'Transmit Frequency', BOX: BOX}
def box(p, F):
    """what the box shows in a picture of the window. A box that can't be used is grey inside, with a grey mark and a grey label"""
    q = [p.at(i, j)[0] for i in range(X, X + 9) for j in range(Y, Y + 9)]; paper = max(q); mark = sum(v < 200 for v in q); grey = F.grey(p.crop(X + 14, Y - 2, 40, 13))
    if q.count(paper) < 40 or not (mark == 0 or 12 <= mark <= 40): return 'not read'
    if grey != (paper < 250): return 'not read'
    return 'greyed out, ' * grey + ('ticked' if mark else 'not ticked')
def focus(p):
    """the field that has the focus, by its picture: the text of a box or a list is highlighted then, and the label of a tick box has a dotted frame"""
    lit = b'\x00\x78\xd4'
    for x, c in T.WINDOWS['channel'].items():
        for y, l in c.items():
            if y + 14 > p.h or x + 24 > p.w: continue
            q = p.crop(x, y, min(110, p.w - x), 14)
            if q.rgb.count(lit) > 12: return l
    for x, c in T.WINDOWS['channel'].items():
        for y, l in c.items():
            for j in range(max(0, y - 6), min(p.h, y + 1)):
                dark = [max(p.at(x + i, j)) < 100 for i in range(12, min(60, p.w - x))]
                if sum(dark) >= 12 and not any(a and b for a, b in zip(dark, dark[1:])): return l
    return ''
def entered(steps, row):
    """what the steps give this channel, in the words of the export: channel type, both frequencies and the box"""
    out = {}
    for st in steps:
        if st[0] == 'import':
            for r in st[1].get('Channel', []):
                if r[0] == str(row): out.update({k: r[G.HEAD['Channel'].index(k)] for k in COLUMN})
        elif st[0] == 'window' and st[1] == 'channel' and st[3] == row:
            for l, v in st[4]:
                if l in COLUMN: out[l] = ('Off', 'On')[v] if isinstance(v, bool) else K.CHOICES['channel'][l][v[0]] if isinstance(v, list) else v
    return out
def apart(q): return f"{float(q['Transmit Frequency']) - float(q['Receive Frequency']):+.4f}".rstrip('0').rstrip('.') if len({'Transmit Frequency', 'Receive Frequency'} & set(q)) == 2 else ''
def export(folder):
    """{number: line} of the exported channels"""
    rows = G.read(folder + '\\Channel.CSV'); return {r[0]: dict(zip(rows[0], r)) for r in rows[1:]}
def missing(rows):
    """channels whose box had no tick in at least one picture although the export has On"""
    return sorted({r['channel'] for r in rows if r['look'] == 'look' and r['export'] == 'On' and any(r[k] not in ('ticked', '') for k in HEAD[HEAD.index('first'):HEAD.index('focus_first')])})
def others(rows, bad):
    """as many channels that had the tick in every picture, spread evenly over all of them"""
    good = sorted({r['channel'] for r in rows if r['look'] == 'look' and r['export'] == 'On'} - set(bad)); n = min(len(bad), len(good)); return [good[(2 * i + 1) * len(good) // (2 * n)] for i in range(n)]
class Looks:
    def __init__(s, m, C, F, build, order): s.m, s.C, s.F, s.build, s.order = m, C, F, build, order; s.rows, s.extra, s.said = [], [], []; s.moved = False
    def begin(s, x): s.x = x; s.id = x['id']; s.rows, s.extra, s.said = [], [], []; s.cells = {}; s.count = {}; s.m.c.opened[:] = []
    def add(s, kind, row, shows, focus, closed, own=('', '', '')):
        """one look: shows and focus are lists for the first picture, the one half a second later, and those after each Tab"""
        old = s.m.c.opened[:-1]; name = lambda q: f'{q[0]} {q[1]}'; q = entered(s.x['steps'], row); before = [r for n, r in old if n == 'channel']; key = str(row); s.count[key] = s.count.get(key, 0) + 1; shows = (shows + [''] * 5)[:5]; focus = (focus + [''] * 4)[:4]
        s.rows.append(dict(sample=s.id, build=s.build, runner=s.order, number=len(s.rows) + 1, look=kind, channel=row, channel_type=q.get('Channel Type', ''), receive=q.get('Receive Frequency', ''), transmit=q.get('Transmit Frequency', ''), apart=apart(q), other_settings=s.x.get('other', {}).get(row, ''), entered=q.get(BOX, ''), export='', as_entered='', looks_before_since_start=before.count(row), looks_before_in_all=s.count[key] - 1,
            channel_before=before[-1] if before else 'none', window_before=name(old[-1]) if old else 'none', **dict(zip(HEAD[HEAD.index('first'):], shows)), **dict(zip(HEAD[HEAD.index('focus_first'):], focus)), **dict(zip(HEAD[HEAD.index('own_look'):], own)), closed_with=closed))
    def exported(s, rows, folder):
        """fills in what the export has, and whether the other three cells are as they were entered, as far as the steps give them"""
        s.cells = export(folder)
        for r in rows:
            c = s.cells.get(str(r['channel'])); q = entered(s.x['steps'], r['channel']); r['export'] = c[BOX] if c else 'no such channel'; r['as_entered'] = 'yes' if c and all(c[k] == q[k] for k in COLUMN if k != BOX and k in q) else 'no'
    # looks that the script makes by itself: when it sets fields and when it compares them
    def own(s, kind, row, p, after, closed): s.add(kind, row, [], [], closed, (box(p, s.F), after, s.focus(s.m.c.windows()[0], p)))
    def focus(s, w, p):
        """the field that has the focus, by its picture, or a button, which Windows tells"""
        r = s.C.W.focus(s.m.c.pid)
        if not r: return 'none'
        return f'button {r[1]}' if r[1] else focus(p) or 'not told by the picture'
    def window(s, row):
        """opens the window of a channel in the same way as Cps.open, but doesn't touch it, not even with the mouse. The list shows 41 lines: to one further down the arrow keys go, and it is the last line in view then. A list that was moved goes back to its first line for the others"""
        c = s.m.c; W = s.C.W; c.node('Channel'); time.sleep(0.4)
        if row > 41 or s.moved: c.line(1, double=False); time.sleep(0.2); s.C.press('ctrl', 'home'); time.sleep(0.2)
        if row > 41: s.C.press('down', times=row - 1); time.sleep(0.4)
        s.moved = row > 41
        c.line(min(row, 41)); w = c.popup(); title = W.text(w) if w else ''
        if title != f'Channel Information Edit---{row}': raise s.C.Stop(f'the window of channel {row} did not open: {title!a}')
        c.opened.append(('channel', row)); return w
    def look(s, row, tabs=3, end='close', kind='look'):
        c = s.m.c; w = s.window(row); ps = [c.picture(w)]; focus = [s.focus(w, ps[0])]; time.sleep(0.5); ps.append(c.picture(w))
        for _ in range(tabs): s.C.press('tab'); time.sleep(0.2); ps.append(c.picture(w)); focus.append(s.focus(w, ps[-1]))
        if end == 'close': c.shut()
        else: s.said += c.ok(w)
        n = len(s.rows) + 1
        for i, p in enumerate(ps): open(f'{s.m.out}\\pictures\\{s.id}-look-{n:03}-{i}.png', 'wb').write(s.C.W.png(p.w, p.h, p.rgb))
        tops = [p.crop(0, 0, min(p.w, 690), 150) for p in ps]; open(f'{s.m.out}\\pictures\\{s.id}-top-{n:03}.png', 'wb').write(s.C.W.png(tops[0].w, 150 * len(tops), b''.join(t.rgb for t in tops)))      # the upper parts of all pictures of a look, one below the other
        if row in s.x.get('whole', []): open(f'{s.m.out}\\pictures\\{s.id}-top-{n:03}-whole.png', 'wb').write(s.C.W.png(ps[0].w, ps[0].h, ps[0].rgb))
        s.add(kind, row, [box(p, s.F) for p in ps], focus, 'nothing' if end == 'close' else 'OK'); return w
    def keep(s, name, rows):
        """saves the codeplug that is open now under another name, opens it after a new start, exports it, and compares it with the file and the export of before"""
        m = s.m; c = m.c; id = f'{s.id}-{name}'; p = f'{m.out}\\samples\\{id}.rdt'; c.save(p); h = m.digest(p); old = dict(s.cells); m.fresh(); c = m.c; c.load(p); q = m.tmp + '\\again.rdt'; c.save(q); again = m.digest(q); e = f'{m.out}\\exports\\{id}'; c.exports(e); new = export(e)
        change = {(n, k): (old[n][k], new[n][k]) for n in old if n in new for k in old[n] if old[n][k] != new[n].get(k)}; first = s.start
        r = dict(id=id, **h, same_file=h['sha256'] == first['sha256'], saved_again='same' if again == h else 'differs', cells_that_changed=[[*k, *v] for k, v in change.items()], channels=[len(old), len(new)], other_lists=[list(map(ascii, x)) for x in s.lists(first['export'], e)]); s.extra.append(r)
        s.id = id; n = len(s.rows)
        for row in rows: s.look(row)
        s.exported(s.rows[n:], e); s.id = s.x['id']; s.exported([], first['export'])
    def lists(s, a, b):
        """lists of two exports that aren't the same"""
        out = []
        for f in sorted(set(os.listdir(a)) | set(os.listdir(b))):
            q = [open(f'{d}\\{f}', 'rb').read() if os.path.exists(f'{d}\\{f}') else None for d in (a, b)]
            if q[0] != q[1]: out.append([f])
        return out
    def new_start(s): s.m.fresh(); s.m.c.load(s.path)
    def after(s, path, sha, folder):
        """the looks of a sample, once it is saved and exported"""
        s.path = path; s.start = dict(sha256=sha, export=folder); s.exported(s.rows, folder); n = len(s.rows)
        for what, *a in s.x['looks']: getattr(s, 'at_' + what)(*a)
        s.exported([r for r in s.rows[n:] if r['sample'] == s.id], folder)
    # the plan of a sample
    def at_one(s, row, tab):
        """number 1: twice as the first window after a new start, three times more, a channel with Off, the first one again and OK. Then two more files: OK at once, and OK after so many Tabs"""
        s.new_start(); s.look(row); s.new_start(); [s.look(row) for _ in range(4)]; off = next(int(n) for n, c in s.cells.items() if c[BOX] == 'Off' and len(entered(s.x['steps'], int(n))) == len(COLUMN)); s.look(off); s.look(row, end='ok'); s.keep('ok', [row])
        for name, tabs in (('ok-at-once', 0), (f'ok-after-{tab}', tab)): s.new_start(); s.look(row, tabs, end='ok'); s.keep(name, [row])
    def at_all(s, rows, more):
        """number 2: each channel once, then once in the opposite order after a new start; the other runner the other way round. Then those without the tick at least once, and as many others, three times each"""
        rows = rows[::-1] if s.order == 'backward' else rows; n = len(s.rows)
        for turn in (rows, rows[::-1])[:2 if s.build == 'main' else 1]: s.new_start(); [s.look(r) for r in turn]
        s.exported(s.rows[n:], s.start['export']); done = [dict(r) for r in s.rows]; bad = missing(done)
        if more and s.build == 'main':
            s.new_start()
            for r in sorted(bad + others(done, bad), reverse=s.order == 'backward'): [s.look(r) for _ in range(3)]
        q = s.m.tmp + '\\looked.rdt'; s.m.c.save(q); s.said.append('saved after all looks: ' + ('same' if s.m.digest(q)['sha256'] == s.start['sha256'] else 'differs'))
    def at_ways(s, rows):
        """a try to prove a first explanation wrong: the window is opened anew for each way of going through its fields, or of only waiting, and closed without OK"""
        def click(l): return lambda w: s.m.c.at(w, *next((x + 60, y + 8) for x, c in T.WINDOWS['channel'].items() for y, t in c.items() if t == l))
        name, rx, tx = map(click, ('Channel Name', 'Receive Frequency', 'Transmit Frequency')); other = click('Correct Frequency[Hz]'); tab = lambda w: s.C.press('tab')
        ways = {'three seconds without a key': [lambda w: time.sleep(3)], 'click into Transmit Frequency': [tx], 'click into Transmit Frequency, click into Channel Name': [tx, name], 'click into Receive Frequency': [rx], 'click into Receive Frequency, click into Channel Name': [rx, name], 'click into Correct Frequency[Hz], click into Channel Name': [other, name], 'two Tabs, click into Channel Name, three seconds': [tab, tab, name, lambda w: time.sleep(3)]}
        s.new_start()
        for r in rows[::-1] if s.order == 'backward' else rows: [s.way(r, *q) for q in ways.items()]
    def way(s, row, name, does):
        c = s.m.c; w = s.window(row); p = c.picture(w); f = s.focus(w, p)
        for do in does: do(w); time.sleep(0.25)
        q = c.picture(w); g = s.focus(w, q); c.shut(); n = len(s.rows) + 1; tops = [z.crop(0, 0, min(z.w, 690), 150) for z in (p, q)]; open(f'{s.m.out}\\pictures\\{s.id}-top-{n:03}.png', 'wb').write(s.C.W.png(tops[0].w, 300, b''.join(t.rgb for t in tops))); s.add('another way', row, [box(p, s.F)], [f], 'nothing', (box(q, s.F), name, g))
    def at_again(s, rows):
        """number 3: after a new start each channel is looked at twice"""
        s.new_start(); [s.look(r) for r in (rows[::-1] if s.order == 'backward' else rows)]; [s.look(r) for r in rows]
