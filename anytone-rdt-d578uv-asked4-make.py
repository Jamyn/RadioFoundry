# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Makes the open samples of anytone-rdt-d578uv-asked4.py. The scripts of the other samples are only used here, not changed.
asked4-make.py jobs <request file>: the list of jobs for the workflow. asked4-make.py make <program> <machine.json> <folder> <names, with commas> <part>/<parts> <forward|backward>: makes samples. asked4-make.py compare <found> <tables>: puts the tables of the two runners side by side.
What is different from make.py: right after the finished file was opened again, the windows that the sample names are opened in their order and photographed at once, before the file is saved again and exported; a step that the CPS doesn't take is written down and doesn't end the sample;
and the record has `offered`, pictures of what a box offered where something was chosen, `windows`, every window that was opened, in order, and with which button it was closed, and `read`, the text of the fields that are chosen from another list."""
import importlib, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); A = importlib.import_module('anytone-rdt-d578uv-asked4'); G = A.G; NAME = 'asked4'      # anytone-rdt-d578uv-asked5-make.py puts its own samples and their name here
KINDS = {'keys': 'hotkey', 'state': 'hotkey', 'quick': 'hotkey', '2tone-decode': '2tone'}
OFFERS = {'DMR MODE', 'Call Alert', 'Busy Lock/TX Permit', 'Information Decoding Response'}      # what these boxes offer depends on other settings, so it is always photographed
CALLS = {2: ['None', 'Online Alert'], 3: ['None', 'Ring', 'Online Alert']}      # Call Alert of a contact: a group call has no Ring
TYPES = {4: ['Off', 'Hot Text', 'Call Tip', 'State Information']}      # Digi Call Type without a Call Object, as the first trial showed it: by how many choices it offers
THIN = {'APRS Symbol Table', 'APRS Map Icon'}                  # boxes with one sign. A thin one has so few dark pixels that it looks grey, but they can always be used
def jobs(text):
    """every line: groups or names with commas, how many jobs, and forward or backward if only one runner is asked for"""
    out = []; known = [x['id'] for x in A.samples()]
    for line in text.splitlines():
        if not line.strip() or line.startswith('#'): continue
        what, n, *one = line.split(); ids = [x['id'] for x in A.samples(what.split(','))]
        if not ids or one and one not in (['forward'], ['backward']): raise ValueError(line)
        for w in what.split(','):
            if w not in A.GROUPS and f'{NAME}-' + w.removeprefix(f'{NAME}-') not in known: raise ValueError(w)
        for i in range(int(n)):
            for order in one or ('forward', 'backward'): out.append(dict(name=f'{NAME}-main-{"again" if one else "all"}-{len(out):02}-{i + 1}of{n}-{order}', ids=','.join(ids), part=f'{i}/{n}', order=order))
    if not 0 < len(out) <= 250: raise ValueError(f'{len(out)} jobs')
    return out
def moved_lines(rows, moves):
    """the lines of an exported list, as bytes, with some of them on other lines. Only the number in front is written anew"""
    number = lambda x: int(x.split(b',')[0].strip(b'"')); there = {number(x): x for x in rows}; go = {n: to for n, to in moves}
    if len(there) != len(rows) or not set(go) <= set(there): raise ValueError('a line that is to be moved is not in the export')
    def on(x, n): old = x.split(b',')[0]; return old.replace(str(number(x)).encode(), str(n).encode()) + x[len(old):]
    out = {n: x for n, x in there.items() if n not in go}; out.update({k: on(there[n], k) for n, to in go.items() for k in to}); return [out[n] for n in sorted(out)]
def make(argv):
    M = importlib.import_module('anytone-rdt-d578uv-make'); C, F, W = M.C, M.F, M.W; until = C.until
    def stack(ps): return F.Picture(ps[0].w, sum(p.h for p in ps), b''.join(p.rgb for p in ps))
    class Cps(C.Cps):
        """a CPS that writes down which windows were opened and how they were closed"""
        def __init__(s, *a): s.trail = []; s.here, s.top = None, None; super().__init__(*a)
        def start(s): super().start(); s.top = None
        def node(s, name): s.here = name; super().node(name)
        @property
        def moved(s):
            """whether this list may stand elsewhere than at its first line. Each list keeps its place while others are shown, so once one of them went far each has to go back when its turn comes. top: the lists that did since then; None: nothing went far yet"""
            return s.top is not None and s.here not in s.top
        @moved.setter
        def moved(s, far):
            if far: s.top = set()
            elif s.top is not None: s.top.add(s.here)
        def open(s, name, row=1): w = super().open(name, row); s.trail.append([name, row, 'open']); return w
        def ended(s, how):
            if s.trail and s.trail[-1][2] == 'open': s.trail[-1][2] = how
        def ok(s, w): said = super().ok(w); s.ended('OK'); return said
        def shut(s, *a): r = super().shut(*a); s.ended('Cancel'); return r
        def go(s, node, row):
            """clicks a line of a list, also one that isn't in view: the arrow keys go to it, and then it is the last one in view. Gives its place in the view"""
            s.node(node); time.sleep(0.4); s.moved = s.moved or row > 41; s.back()
            if row > 41: s.line(1, double=False); time.sleep(0.2); C.press('down', times=row - 1); s.rest(); time.sleep(0.4)
            s.moved = row > 41; at = min(row, 41); s.line(at, double=False); time.sleep(0.25); return at
        def menu_of(s, at):
            """the menu of the line at this place in the view: (text, whether it is grey) of its items"""
            x, y, _, _ = W.rect(s.grid); s.mouse(x + 300, y + 25 + 20 * at, right=True); q = until(lambda: next((h for h in W.top(s.pid) if W.cls(h) == '#32768'), None), 3); out = []
            for i in range(C.U.GetMenuItemCount(W.send(q, 0x1E1)) if q else 0):
                b = W.ctypes.create_unicode_buffer(300); h = W.send(q, 0x1E1); C.U.GetMenuStringW(h, i, b, 300, 0x400); state = C.U.GetMenuState(h, i, 0x400)
                if not state & 0x800: out.append((b.value.replace('&', '').split('\t')[0], bool(state & 3)))
            return out
        def list_view(s):
            """the list as it stands, once it is at rest"""
            x, y, r, b = W.rect(s.grid); return F.Picture(*s.still(lambda: W.grab(x, y, min(r - x, 760), b - y)))
    class Maker(M.Maker):
        def save_as(s, p, name): f = f'{s.now}-entered-{name}.png'; open(f'{s.out}\\pictures\\{f}', 'wb').write(M.png(p)); return f
        def offer(s, p, n, label): s.offered.append(dict(picture=s.save_as(p, f'offered-{len(s.offered) + 1:03}'), step=len(s.log) + 1, field=label, choices=n)); return n
        def popup(s): x, y, r, b = W.rect(s.c.list()); return F.Picture(*W.grab(x, y, r - x, b - y)), round((b - y - 2) / 16)
        def choices(s, w, f, label):
            """opens the list of a box, takes a picture of it and closes it: how many choices it has. One with eight lines or more is also gone through, choice by choice"""
            c = s.c; c.at(w, *f[5]); q = until(c.list, 1.5)
            if not q: return 0
            time.sleep(0.15); p, n = s.popup(); inside = p.crop(2, 2, p.w - 4, p.h - 4).rgb; n = 0 if n == 1 and inside == inside[:3] * (len(inside) // 3) else n; C.press('esc'); time.sleep(0.15); until(lambda: not c.list(), 1)      # a list without a choice opens with one empty line
            if n >= 8: ps = c.walk(w, f); p, n = stack(ps), len(ps)
            return s.offer(p, n, label)
        # steps
        def do_set(s, window, tab, row, values):
            """a window filled in and closed with OK. A field that isn't there, is greyed out or doesn't offer the choice is passed over, and that is written down"""
            c = s.c; w = c.open(window, row); table = tab or window; said, entered, passed = [], [], []
            if tab: c.tab(w, tab)
            for label, v in values:
                if label == 'Contact':
                    c.at(w, 538, 140); q = until(lambda: next((x for x in c.windows() if W.text(x) == 'Contact Selection'), None), 3)
                    if not q: passed.append([label, 'no list opens']); continue
                    time.sleep(0.4); s.offer(c.picture(q), None, label); c.contact(v['contact']); time.sleep(0.3); said += c.said(); entered.append([label, v]); s.chosen.append([window, row, label, v['is'], F.word(c.crop(w, M.CONTACT))]); continue
                f = c.field(w, table, label); text = f and f[0] in ('check', 'text', 'area')
                if not f or f[0] == 'off' or text and label not in THIN and c.greyed(w, f) and not time.sleep(0.15) and c.greyed(w, f): passed.append([label, 'greyed out' if f else 'not there']); continue
                if isinstance(v, dict) and 'first' in v:       # the first choice of a list that also takes text. It opens at the number that is there, so the keys go up to its top, and Enter takes what is there
                    c.at(w, *f[5]); q = until(c.list, 1.5)
                    if not q: passed.append([label, 'no list opens']); continue
                    time.sleep(0.15); C.press('pgup', times=45); time.sleep(0.2); p, n = s.popup(); s.offer(p, n, label); C.press('enter'); time.sleep(0.3); said += c.said(); entered.append([label, v, c.text_in(w, f)]); continue
                if (window, label) == ('gpsroam', 'Zone') and isinstance(v, dict) and 'at' in v:      # Home and End only move the text cursor in this list. The first line is clicked, or one of the eight that show, and the arrow keys go on from there
                    c.at(w, *f[5]); q = until(c.list, 1.5)
                    if not q: passed.append([label, 'no list opens']); continue
                    time.sleep(0.15); p, n = s.popup(); s.offer(p, n, label)
                    if v['at'] >= n and n < 8: C.press('esc'); passed.append([label, f'offers {n} choices']); continue
                    c.item(q, v['at'] if v['at'] < n else 0, n); now = c.crop(w, f)
                    for _ in range(v['at'] if v['at'] >= n else 0):
                        C.press('down'); new = c.settle(w, f, now, 0.6)
                        if F.alike(new, now): raise C.Stop('a key was lost in the list of zones')
                        now = new
                    C.press('tab'); time.sleep(0.15); said += c.said(); entered.append([label, v]); s.chosen.append([window, row, label, v['is'], F.word(c.crop(w, f))]); continue
                if isinstance(v, dict) or label in OFFERS and f[0] == 'combo':
                    n = s.choices(w, f, label)
                    if isinstance(v, dict): name = v.get('is'); v = [v['at'], n] if 'at' in v else [CALLS[n].index(v['text']), n] if n in CALLS and v['text'] in CALLS[n] else [n, n]
                    elif isinstance(v, str) and n != len(A.K.CHOICES.get(table, {}).get(label, ())): passed.append([label, f'offers {n} choices']); continue
                    else: name = None
                    if not isinstance(v, str) and not 0 <= v[0] < v[1]:
                        if n >= 8: raise C.Stop(f'{label} has {n} choices only')
                        passed.append([label, f'offers {n} choices']); continue
                else: name = None
                try: said += c.put(w, table, label, v)
                except C.Crash: raise
                except C.Nothing as e: passed.append([label, str(e)]); continue
                except C.Stop as e: raise C.Stop(f'{table}, {label} = {v!a}: {e}')
                entered.append([label, v] + ([c.text] if c.text is not None else [])); f = c.field(w, table, label)
                if name and f and name.isupper(): s.chosen.append([window, row, label, name, F.word(c.crop(w, f))])
            C.press('tab'); time.sleep(0.2); s.save_as(c.picture(w), f'{len(s.log) + 1:02}-{window}'); out = dict(entered=entered, passed_over=passed, said=said)
            try: said += c.ok(w)
            except C.Crash: raise
            except C.Stop as e:                                # the CPS says that it doesn't take what was entered, and the window stays. That is a result: the window is closed without OK, and the line keeps what it had
                if 'stays after OK' not in str(e): raise
                out['refused'] = str(e); c.shut()
            return out
        def do_rows(s, grid, lines):
            """lines of a table inside a window, from the top down. A cell that doesn't offer the choice is passed over"""
            c = s.c; g = M.GRIDS[grid]; w = c.open(g['window']); said, entered, passed = [], [], []; bottom = g['shows']
            if g['tab']: c.at(w, *g['tab']); time.sleep(0.3)
            for line, cells in lines:
                for col, v in cells.items():
                    y, bottom = c.reach(w, g, line, bottom, col); x = g['x'][col]
                    if isinstance(v, str): a, took = c.entry(w, x, y, v, grid == '5tone'); said += a; entered.append([line, col, v, took]); continue
                    c.at(w, x, y); time.sleep(0.1); c.at(w, x, y, double=True); time.sleep(0.3)
                    if isinstance(v, dict) and 'contact' in v:
                        q = until(lambda: next((z for z in c.windows() if W.text(z) == 'Contact Selection'), None), 3)
                        if not q: passed.append([line, col, 'no list opens']); continue
                        time.sleep(0.3); s.offer(c.picture(q), None, f'{col}, line {line}') if not any(o['field'].startswith(col) for o in s.offered) else None; c.contact(v['contact']); entered.append([line, col, v])
                    else:
                        if not until(c.list, 2): passed.append([line, col, 'no list opens']); continue
                        time.sleep(0.15); p, n = s.popup(); s.offer(p, n, f'{col}, line {line}') if isinstance(v, dict) else None; name = v.get('is') if isinstance(v, dict) else None
                        i = v['at'] if isinstance(v, dict) and 'at' in v else TYPES.get(n, []).index(v['type']) if isinstance(v, dict) and v['type'] in TYPES.get(n, []) else n if isinstance(v, dict) else v[0]
                        if i >= n and n < 8 or isinstance(v, list) and n != min(v[1], 8): C.press('esc'); time.sleep(0.2); passed.append([line, col, f'offers {n} choices']); continue
                        if n < 8: c.item(c.list(), i, n)
                        else: C.press('home'); C.press('down', times=i); C.press('enter'); time.sleep(0.1)
                        entered.append([line, col, [i, n], name] if name else [line, col, [i, n]])
                    C.press('tab'); time.sleep(0.15); said += c.said()
            for i, p in enumerate(s.pages(w, g, lines[-1][0])): s.save_as(p, f'{len(s.log) + 1:02}-{grid}-{i + 1}')
            return dict(cells=entered, passed_over=passed, said=said + c.ok(w))
        def edited(s, act):
            """pictures of the list before and after an edit"""
            n = len(s.log) + 1; s.save_as(s.c.list_view(), f'{n:02}-list-before'); r = act(); time.sleep(0.5); r['said'] = s.c.said(); s.save_as(s.c.list_view(), f'{n:02}-list-after'); return r
        def do_keys(s, node, row, *k): s.c.go(node, row); return s.edited(lambda: (C.press(*k), {})[1])
        def do_item(s, node, row, name):
            """an item of the menu of a line. Where the menu doesn't offer it, the keys that it names beside it are pressed instead, and the record says so"""
            c = s.c; at = c.go(node, row)
            def act():
                items = c.menu_of(at); i = next((i for i, (t, grey) in enumerate(items) if t == name and not grey), None)
                if i is None: C.press('esc'); time.sleep(0.3); k = {'Copy': 'c', 'Insert(Paste)': 'i', 'Move Up': 'u', 'Move Down': 'd'}[name]; C.press('ctrl', k); return dict(menu=items, by_keys=f'Ctrl+{k.upper()}')
                for _ in range(i + 1): C.press('down'); time.sleep(0.05)
                C.press('enter'); return dict(menu=items)
            return s.edited(act)
        def do_back(s, kind, gone):
            """exports the codeplug, takes these lines out of one of its lists and imports that list again"""
            d = f'{s.tmp}\\out{s.n}'; q = f'{s.tmp}\\in{s.n}'; s.n += 1; s.c.exports(d); os.makedirs(q); lines = open(f'{d}\\{kind}.CSV', 'rb').read().split(b'\r\n'); left = [x for i, x in enumerate(lines) if not i or x.split(b',')[0].strip(b'"').decode() not in map(str, gone)]
            open(f'{q}\\{kind}.CSV', 'wb').write(b'\r\n'.join(left)); open(q + '\\all.LST', 'w', encoding='cp1252', newline='').write(f'1\r\n{G.FILES.index(kind)},"{kind}.CSV"\r\n'); return dict(lines=[len([x for x in v if x]) - 1 for v in (lines, left)], said=s.c.imports(q + '\\all.LST'))
        def do_lines(s, kind, moves):
            """exports the codeplug and imports one of its lists again with records on other lines: each line that is named goes to the lines behind it, or to none, and whatever else stands there is overwritten. All other lines are written as they were exported"""
            d = f'{s.tmp}\\out{s.n}'; q = f'{s.tmp}\\in{s.n}'; s.n += 1; s.c.exports(d); os.makedirs(q); head, *rest = [x for x in open(f'{d}\\{kind}.CSV', 'rb').read().split(b'\r\n') if x]; new = moved_lines(rest, moves)
            open(f'{q}\\{kind}.CSV', 'wb').write(b'\r\n'.join([head, *new]) + b'\r\n'); open(q + '\\all.LST', 'w', encoding='cp1252', newline='').write(f'1\r\n{G.FILES.index(kind)},"{kind}.CSV"\r\n'); return dict(lines=[len(rest), len(new)], said=s.c.imports(q + '\\all.LST'))
        def do_once_more(s): s.then.append(None); return {}
        def do_then(s, window, tab, row, more=None): s.then.append((window, tab, row, more or {})); return {}
        # after the finished file was opened again
        def took(s, what, *a):
            super().took(what, *a)
            if what == 'open': s.looks, s.grids, s.tables, s.friends = [], {}, [], None; s.steps_trail = s.c.trail; s.c.trail = []; s.look(); s.look_trail = list(s.c.trail)      # sample() says so right after it has opened the file again, before it saves it again and exports it
        def fields(s, w, window, tab, row):
            """the pictures of the fields that are chosen from another list, without a key or click: they are read as text later"""
            labels = {**M.SHOWN, 'alarm': ['Analog Emergency ID', 'Analog Emergency Channel', 'Digital Emergency Channel'], 'Auto repeater': ['Roaming Zone', 'Auto Repeater(UHF)', 'Auto Repeater(VHF)'], 'AM/FM': ['AM/FM Function', 'FM Work Channel', 'AM Work Channel'], 'aprs': [f'Report Channel {i}' for i in range(1, 9)], 'gpsroam': ['Zone'], 'contact': [], 'channel': ['Contact', 'Radio ID', 'Scan List', 'Receive Group List']}.get(tab or window, [])
            for l in labels:
                f = M.CONTACT if l == 'Contact' else s.c.field(w, tab or window, l); s.seen.append([window, tab, row, l, f and f[0], F.word(s.c.crop(w, f)) if f else None])
        def look(s):
            for x in s.then:
                if x is None: s.fresh(); s.c.load(f'{s.out}\\samples\\{s.now}.rdt'); s.c.trail.append(['', 0, 'the file opened once more']); continue
                window, tab, row, more = x; c = s.c; id = s.now; grid = tab if tab in M.GRIDS else None; far = getattr(s, 'want', None) and window == 'digital'; w = c.person(row) if far else c.open(window, row); far and c.trail.append([window, row, 'open']); s.first(id, w, window, '', row, None, 'opened')
                if grid:
                    g = M.GRIDS[grid]; last = more.get('last', g['shows'])
                    if g['tab']: c.at(w, *g['tab']); time.sleep(0.3); s.first(id, w, window, grid, row, None, 'tab')
                    s.pages(w, g, last, lambda lines: s.first(id, w, window, grid, row, None, 'next page', lines)) if last > g['shows'] else None
                elif tab: c.tab(w, tab); s.first(id, w, window, tab, row, None, 'tab')
                if 'no' in more: c.put(w, '5tone', 'Information ID NO.', [more['no'] - 1, 16]); s.first(id, w, window, tab, row, more['no'] - 1, 'record chosen')
                if not grid: s.fields(w, window, tab, row)
                for label in more.get('mark', []):
                    f = c.field(w, tab or window, label); text = c.text_in(w, f); s.marked.append(dict(picture=s.save_as(c.picture(w), f'marked-{len(s.marked) + 1:02}'), window=window, row=row, field=label, copied=text))
                for col, line in more.get('cells', []):        # the same for a cell of a table that shows without keys
                    if line <= g['shows']: C.press('ctrl', 'home'); x, y = g['x'][col], g['y'] + 19 * (line - 1); c.at(w, x, y); c.at(w, x, y, double=True); time.sleep(0.25); C.press('home'); C.press('shift', 'end'); C.clipboard(True); C.press('ctrl', 'c'); time.sleep(0.1); s.marked.append(dict(picture=s.save_as(c.picture(w), f'marked-{len(s.marked) + 1:02}'), window=window, row=line, field=col, copied=C.clipboard()))
                if not c.shut(): raise C.Stop(f'{window} did not close')
        def sample(s, x, base_steps):
            s.then, s.offered, s.seen, s.marked, s.chosen, s.steps_trail = [], [], [], [], [], []; s.now = x['id']; r = None
            s.base(x['base'], base_steps); s.c.trail = []; r = super().sample(x, base_steps); s.now = x['id']; long = any(len(v) > 1000 for st in x['steps'] if st[0] == 'import' for v in st[1].values())
            r.update(offered=s.offered, windows=dict(steps=[q for q in s.steps_trail], opened_again=s.look_trail), marked=s.marked)
            if not r['saved_again_same']:                      # was it a window that was looked at, or the opening alone?
                q = f'{s.tmp}\\alone.rdt'; s.fresh(); s.c.load(f"{s.out}\\samples\\{x['id']}.rdt"); s.c.save(q); r['saved_again_without_windows'] = M.digest(q)['sha256'] == r['sha256']
            words = [n for q in s.chosen for n in [q[3]]] + (M.FIXED + [v[2 if k in ('RadioIDList', 'ContactTalkGroups') else 1] for d in s.lists for k, vs in d.items() if k in ('Zone', 'RoamingZone', 'AutoRepeaterOffsetFrequencys', 'ScanList', 'ReceiveGroupCallList', 'RadioIDList', 'ContactTalkGroups', 'FM') for v in vs] + [c[1] for d in s.lists for c in d.get('Channel', []) if any(q[0] in ('zone', 'scan', 'aprs', 'alarm', 'optional') for q in s.seen)] if any(q[5] for q in s.seen) else [])
            if words and not long: s.learn([t for t in words if t and '\t' not in t and '_' not in t], 20)
            say = lambda k: None if k is None else '' if not k[0] else ' or '.join(sorted(t for t, v in s.words.items() if k in v or k in map(F.clipped, [q for q in v if q[0]]))) or None
            r['read'] = [dict(window=a, tab=b, row=c, field=l, kind=k, text=say(v)) for a, b, c, l, k, v in s.seen]; r['chosen'] = [dict(window=a, row=b, field=l, meant=n, shown=say(v)) for a, b, l, n, v in s.chosen]
            if long: r['long'] = 'the exports are in the archive of the samples only'
            return r
    if any(st[0] == 'long' and 'first' in st[1] for x in A.samples() if x['id'] in argv[4].split(',') for st in x['steps']): drawn, other = M.LONG.lines, importlib.import_module('anytone-rdt-d578uv-fourth').long_lines; M.LONG.lines = lambda spec: other(spec, drawn)
    C.Cps = Cps; M.Maker = Maker; A.S.samples = lambda what: A.samples(); old = sys.argv; sys.argv = [argv[0], *argv[1:4], 'wanted3', 'ids=' + argv[4], argv[5], argv[6], 'all', 'none']      # the record, the pictures and the exports go where those of wanted3 do
    try: M.main()
    finally:
        sys.argv = old; t = argv[3] + '\\table\\'
        if os.path.exists(t + 'wanted3.tsv'): os.replace(t + 'wanted3.tsv', t + f'{NAME}.tsv')
def compare(argv): Q = importlib.import_module('anytone-rdt-d578uv-compare'); Q.FILE = {NAME: NAME}; sys.argv = argv; Q.main()
def main():
    what, *rest = sys.argv[1:]
    if what == 'jobs': print('matrix=' + json.dumps(dict(include=jobs(open(rest[0], encoding='utf-8').read()))))
    else: {'make': make, 'compare': compare}[what]([sys.argv[0], *rest])
if __name__ == '__main__': main()
