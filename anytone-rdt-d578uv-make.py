# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""make.py <program> <machine.json> <folder> <open|held|held2|tick|trial|long> <groups, or all, or ids= and names of samples> <part>/<parts> <forward|backward> <all, or how many of each group> <none, or the build that opens the files afterwards>

Makes samples with the CPS. Each sample starts from a baseline file that is opened first, then its steps are done in the windows or by the CPS's import, and it is saved.
Then the baseline is opened, the sample is opened again, saved a second time, exported, and the windows of its steps are read again. A .rdt file is only ever hashed, counted and compared as a whole.
A window or message that isn't expected ends the sample: it is noted as failed, the CPS is started anew and the next sample follows."""
import hashlib, importlib, json, os, re, shutil, subprocess, sys, threading, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); C = importlib.import_module('anytone-rdt-d578uv-cps'); W = C.W; F = C.F; T = C.T; K = C.K; G = importlib.import_module('anytone-rdt-d578uv-lists'); LONG = importlib.import_module('anytone-rdt-d578uv-long')
ALL = ('gps', 'bluetooth', 'record', 'aprs', 'aprsrx', 'am', 'handset')
KEYS = {('aes', 'Encryption Key'), ('arc4', 'Encryption ID'), ('code', 'Encryption Key')}      # their windows open with an empty box, so they can't be read again
GRIDS = {'5tone': dict(window='5tone', tab=None, y=411, shows=7, lines=100, x=dict(id=276, standard=473, time=587, name=681)), '2tone': dict(window='2tone', tab=None, y=103, shows=12, lines=24, x=dict(first=388, second=477, name=566)), '2tone-decode': dict(window='2tone', tab=[320, 44], y=103, shows=12, lines=16, x=dict(first=97, second=180, response=295, name=480)),
    'state': dict(window='hotkey', tab=[401, 43], y=103, shows=24, lines=32, x=dict(text=200)), 'quick': dict(window='hotkey', tab=[140, 43], y=103, shows=4, lines=4, x=dict(type=98, id=174)), 'keys': dict(window='hotkey', tab=[661, 43], y=103, shows=24, lines=24, x=dict(mode=118, menu=194, call=270, object=345, digi=420, content=640))}      # tables inside windows: the middle of the first line and of each column, how many lines show, and how many there are
SHOWN = {'Work Mode': ['Display mode', 'VF/MR(A)', 'MEM Zone(A)', 'VF/MR(B)', 'MEM Zone(B)'], 'Other': ['Priority Zone A', 'Priority Zone B'], 'Power-on': ['Default Startup Channel', 'Startup Zone A', 'Startup Channel A', 'Startup Zone B', 'Startup Channel B'], 'Auto repeater': ['Roaming Zone'], 'AM/FM': ['AM/FM Function', 'FM VFO/MEM', 'FM Work Channel'],
    'channel': ['Contact', 'Radio ID', 'Scan List', 'Receive Group List'], 'zone': ['A Channel', 'B Channel'], 'scan': ['Priority Channel 1', 'Priority Channel 2'], 'group': [], 'roamzone': []}      # the fields of these windows that are chosen from a list and whose text goes into the record
CONTACT = ('button', 458, 133, 160, 15, None)               # the button of the channel window that shows the contact
FIXED = ['Off', 'On', 'None', 'VFO', 'MEM', 'Frequency', 'Channel', 'FM', 'AM(A)', 'Contact 1', 'Channel 1', 'Channel 2', 'Zone 1', 'Zone 2', 'Current Channel'] + [str(i) for i in range(1, 41)]
def digest(path): d = open(path, 'rb').read(); return dict(sha256=hashlib.sha256(d).hexdigest(), size=len(d))
def png(p): return W.png(p.w, p.h, p.rgb)
def record_no(values):
    """which of the 16 information records of 5Tone a step has open at its end, from 0, or None"""
    v = [v for l, v in values if l == 'Information ID NO.']; return None if not v else v[-1][0] if isinstance(v[-1], (list, tuple)) else int(v[-1]) - 1
class Maker:
    def __init__(s, exe, out): s.exe, s.out, s.tmp = exe, out, out + '\\work'; os.makedirs(s.tmp, exist_ok=True); s.bases = {}; s.c = None; s.n = 0; s.usual = False; s.log = []; s.twice = True; s.words = {}; s.trace, s.said = False, []; s.after, s.lists, s.contacts = [], [], []; s.watch = None; s.digest = digest; s.want, s.times = None, []; s.at_once = False; s.more_open = None; s.pictures = []
    def start(s):
        """the CPS as every sample needs it: all annex options on, names not unique allowed, no extended functions"""
        if s.c: s.c.close()
        s.c = C.Cps(s.exe, s.out + '\\pictures'); s.c.options(ALL); s.mode(True); s.extended([]); s.usual = True
    def fresh(s):
        """a CPS that was just started, since New and Open leave something of the codeplug before in it. The options last"""
        if not s.usual or not s.c.alive(): s.start()
        else: s.c.restart()
        s.do_new()                                            # Open alone doesn't clear the AM channels, not even after a new start
    def clean(s, path, want):
        """opens a baseline and makes sure that nothing of an earlier codeplug is in it: saved again it has to have the same SHA-256.
        A CPS that was just started has the last file open, and New and Open leave something of that: BOT Encode ID and EOT Encode ID of 5Tone come back when that window is used, although the baseline still saves the same. So it is started twice, the second time with the baseline as its last file"""
        for _ in range(3):
            for _ in range(2 if s.twice else 1): s.fresh(); s.c.load(path)
            q = s.tmp + '\\check.rdt'; s.c.save(q)
            if digest(q)['sha256'] == want['sha256']: return
        raise C.Stop('the baseline is not clean')
    def step(s, what, *a): return getattr(s, 'do_' + what.replace('-', '_'))(*a)
    # steps: each gives what it entered, and what the CPS said
    def do_import(s, data):
        d = f'{s.tmp}\\in{s.n}'; s.n += 1; os.makedirs(d); G.write(d, data); s.written.append(d); s.lists.append(data); return dict(lists={k: len(v) for k, v in data.items()}, said=s.c.imports(d + '\\all.LST'))
    def took(s, what, since, now=None):
        s.times.append([what, round((now or time.time()) - since)])
        if s.want and not getattr(s, 'quiet', False): print(' ', *s.times[-1], flush=True)
    def do_long(s, spec):
        """a long Digital Contact List: its lines are made here from a seed and imported. The record has the seed, not the lines"""
        C.Cps.wait = 6000; t = time.time(); d = f'{s.tmp}\\in{s.n}'; s.n += 1; os.makedirs(d); s.want = LONG.lines(spec); G.write(d, {LONG.LIST: s.want}); a = time.time(); said = s.c.imports(d + '\\all.LST'); s.took('made', t, a); s.took('import', a); return dict(said=said)
    def do_long_line(s, n, what):
        """one line of the long list, wherever it is: taken out with the Delete key, or its window filled in"""
        c = s.c; t = time.time(); n = int(s.far[n['friend']][0]) if isinstance(n, dict) else n; w = c.person(n); said = []
        if what == 'delete': c.shut(); C.press('delete'); time.sleep(0.5); c.free(); said += c.said()
        else:
            for label, v in what: said += c.put(w, 'digital', label, c.nth(w, 'digital', label, v['at']) if isinstance(v, dict) else v)
            open(f'{s.out}\\pictures\\{s.now}-entered-line-{n}.png', 'wb').write(png(c.picture(w))); said += c.ok(w)
        s.want = LONG.edited(s.want, ['long-line', n, what]); s.by_hand = {r[1] for r in s.want if what != 'delete' and int(r[0]) == n} | (getattr(s, 'by_hand', set()) & {r[1] for r in s.want}); s.took(f'line {n}', t); return dict(line=n, said=said)
    def do_long_friend(s, what):
        """friends in the long list. lines: where they are, or many and seed, from which the lines follow, or out: which of them are taken out again, counted in the order in which they were added"""
        c = s.c; t = time.time(); w = c.open('friend'); c.free(); rows = {int(r[0]): r for r in s.want}; said = []; name = f"{s.out}\\pictures\\{s.now}-entered-friends"
        if 'out' in what:
            for i in what['out']:
                now = sorted((r for r in s.want if r[1] in {q[1] for q in s.far if q}), key=lambda r: r[3].casefold()); c.at(w, 380, 61 + 17 * [r[1] for r in now].index(s.far[i][1])); time.sleep(0.3); before = c.members(w); c.button(w, 'Del'); c.free(); said += c.said()
                if c.members(w) != before - 1: raise C.Stop('no friend was taken out')
                s.far[i] = None
        else:
            for n in what.get('lines') or LONG.pick(s.want, what['seed'], what['many'], what.get('but', ())): c.far_friend(rows[n][1]); s.far.append(rows[n][:4]); open(f'{name}-found-{n}.png', 'wb').write(png(c.found))
        c.at(w, 200, 69); time.sleep(0.2); open(f"{name}-{len([k for k in s.log if k['step'][0] == 'long-friend'])}.png", 'wb').write(png(c.picture(w))); s.friends = c.crop(w, ('', 340, 52, 430, 380, None)); said += c.ok(w); s.took('friends', t); return dict(friends=[q for q in s.far if q], said=said)
    def long_after(s, name, folder):
        """after the sample was opened again and exported: what the export has of the long list, and pictures of its first and last lines and of those entered by hand"""
        r = LONG.compare(LONG.shown(s.want, {q[1] for q in s.far if q}), f'{folder}\\{LONG.LIST}.CSV'); hand = [int(x[0]) for x in s.want if x[1] in s.by_hand]; r['shown'] = []
        for k in dict.fromkeys(r['ends'] + (hand if r['numbered'] else [])):
            t = time.time(); w = s.c.person(k); s.first(name, w, 'digital', '', k, None, 'opened'); p = s.c.picture(w); s.c.shut(); open(f'{s.out}\\pictures\\{name}-after-line-{k}.png', 'wb').write(png(p)); open(f'{s.out}\\pictures\\{name}-after-list-{k}.png', 'wb').write(W.png(*s.c.list_picture)); r['shown'].append([k, round(time.time() - t)])
        return r
    def do_window(s, name, tab, row, values, soft=''):
        c = s.c; w = c.open(name, row); table = tab or name; said = []; entered = []; passed = []; right = {}
        if tab: c.tab(w, tab)
        c.labels(w, table)                                    # a field that the table doesn't have stops the sample
        for label, v in values:
            if soft:
                f = c.field(w, table, label)
                if not f or f[0] == 'off' or (f[0] in ('check', 'text', 'area') and not label.startswith('5TONE Dec') and c.greyed(w, f) and not time.sleep(0.12) and c.greyed(w, f)): passed.append(label); continue
            if isinstance(v, dict): v = c.any(w, table, label, v['any']) if 'any' in v else c.nth(w, table, label, v['at'])
            if v is None: passed.append(label); continue
            try:
                if soft and isinstance(v, list) and v[1] <= 8 and f[0] == 'combo':
                    n = c.count(w, f); v = [v[0] % n, n] if n < 8 else v      # the list has another length now
                said += c.put(w, table, label, v)
            except C.Crash: raise
            except C.Nothing:
                if not soft: raise
                passed.append(label); continue
            except C.Stop as e: raise C.Stop(f'{table}, {label} = {v!a}: {e}')
            entered.append([label, v] + ([c.text] if c.text is not None else [])); f = c.field(w, table, label)
            if f: right[label] = c.crop(w, f)
        no = record_no(values); looks = {}
        if no is not None: said += c.put(w, '5tone', 'Information ID NO.', [no, 16])      # other settings go back to record 1
        for turn in range(2):                                 # a field with the focus looks otherwise, so each is taken twice, with the focus elsewhere
            time.sleep(0.1); C.press('tab'); time.sleep(0.1); p = c.picture(w)
            for label, *_ in entered:
                f = c.field(w, table, label)
                if f: looks.setdefault(label, []).append(p.crop(*f[1:5]))
            if s.watch and name == 'channel' and turn: s.watch.own('fields set by the steps', row, p, 'the fields and two Tabs', 'OK')
        changed = [l for l, q in right.items() if not any(F.alike(q, x) for x in looks.get(l, []))]      # set, but changed again by what was set after it: the value that was entered doesn't count then
        typed = {e[0]: e[2] for e in entered if len(e) > 2 and e[2]}; changed = [l for l in changed if not (l in typed and name != 'gpsroam' and (f := c.field(w, table, l)) and c.text_in(w, f) == typed[l])]      # a text may only look otherwise because it is selected
        open(f'{s.out}\\pictures\\{s.now}-entered-{len(s.looks)}.png', 'wb').write(png(p)); said += c.ok(w)
        s.texts.update({(name, tab, row, no, e[0]): e[2] for e in entered if len(e) > 2}); s.looks.append((name, tab, row, no, looks)); return dict(entered=entered, passed_over=passed, changed=changed, said=said)
    def do_cells(s, name, tab, cells):
        """cells of a table inside a window: tab is where to click first, a cell is x, y and its value"""
        c = s.c; w = c.open(name); said = []
        if tab: c.at(w, *tab); time.sleep(0.3)
        for x, y, v in cells: said += c.cell(w, x, y, v)
        c.at(w, *tab) if tab else None; time.sleep(0.3); looks = {(x, y): c.crop(w, ('', x - 28, y - 6, 56, 13, None)) for x, y, _ in cells}; said += c.ok(w); s.tables.append((name, tab, looks)); return dict(said=said)
    def pages(s, w, g, last, turned=lambda lines: None):
        """pictures of a table inside a window from its first line to the last one that matters. turned is called as soon as the keys have brought another page into view, with its first and last line, before anything else is done"""
        c = s.c; x = next(iter(g['x'].values())); c.at(w, x, g['y']); C.press('ctrl', 'home'); time.sleep(0.25); out = [c.picture(w)]; bottom = g['shows']
        while bottom < last: _, bottom = c.reach(w, g, min(bottom + g['shows'], last), bottom); turned([bottom - g['shows'] + 1, bottom]); time.sleep(0.2); out.append(c.picture(w))
        return out
    def do_table(s, grid, rows):
        """lines of a table inside a window, from the top down: each is its number and the values by column"""
        c = s.c; g = GRIDS[grid]; w = c.open(g['window']); said = []; entered = []; bottom = g['shows']
        if g['tab']: c.at(w, *g['tab']); time.sleep(0.3)
        for line, cells in rows:
            for col, v in cells.items():
                y, bottom = c.reach(w, g, line, bottom, col)
                try: a, took = c.entry(w, g['x'][col], y, v, grid == '5tone')
                except C.Crash: raise
                except C.Stop as e: raise C.Stop(f'{grid}, line {line}, {col} = {v!a}: {e}')
                said += a; entered.append([line, col, v, took])
        looks = s.pages(w, g, rows[-1][0])
        for i, p in enumerate(looks): open(f'{s.out}\\pictures\\{s.now}-entered-{grid}-{i}.png', 'wb').write(png(p))
        said += c.ok(w); s.grids[grid] = (max(rows[-1][0], s.grids.get(grid, (0,))[0]), looks); return dict(cells=entered, said=said)
    def do_after(s, name, tab, row):
        """a window that is only opened when the sample is saved and opened again: its picture is taken, and the text of its chosen fields is read from it"""
        s.after.append((name, tab, row)); return {}
    def do_tick(s, row): s.watch.look(row, kind='look before saving'); return {}
    def do_contact(s, row, i):
        """chooses the contact of a channel: its button opens a window with all contacts"""
        c = s.c; w = c.open('channel', row); c.at(w, 538, 140); C.until(lambda: len(c.windows()) > 1, 3); time.sleep(0.4); W.shot(f'{s.out}\\pictures\\{s.now}-entered-contacts-{row}.png'); c.contact(i); time.sleep(0.3); t = F.word(c.crop(w, CONTACT)); said = c.ok(w); s.contacts.append((row, t)); return dict(said=said)
    def do_members(s, name, row, places):
        """takes members out of a list in its window: each is clicked by its place, then the button << is pressed"""
        c = s.c; w = c.open(name, row); (_, x), top, step, _, _ = T.LINES[name][1]; p = c.picture(w); said = []
        for i in places: c.at(w, x + 10, top + 7 + step * (i - 1)); time.sleep(0.2); c.button(w, '<<'); said += c.said()
        time.sleep(0.2); q = c.picture(w); [open(f'{s.out}\\pictures\\{s.now}-entered-members-{row}-{k}.png', 'wb').write(png(z)) for k, z in (('before', p), ('after', q))]; return dict(said=said + c.ok(w))
    def learn(s, texts, row):
        """types texts into the name of a channel, looks at each and closes the window without OK, so that texts in other boxes can be told from their pictures"""
        new = [t for t in dict.fromkeys(texts) if t and len(t) <= 16 and t not in s.words]
        if not new: return
        c = s.c; w = c.open('channel', row); f = c.field(w, 'channel', 'Channel Name')
        for t in new:
            c.focus(w, f); c.clear(); C.type_text(t); time.sleep(0.08); looks = []
            for way in ('typed', 'pasted'):                   # a text that is typed letter by letter isn't always drawn as one that comes at once: it is copied, and pasted over itself
                for _ in range(8):                            # the clipboard is empty at times
                    back = c.text_in(w, f)
                    if back == t: break
                    time.sleep(0.1)
                if way == 'pasted' and back == t: C.press('ctrl', 'v'); time.sleep(0.08)
                C.press('tab'); time.sleep(0.12); p = c.crop(w, f); q = F.word(p); looks.append((way, back == t, q and q[:2]))
                if s.trace: open(f'{s.out}\\pictures\\word-{t.replace(" ", "_").replace("(", "").replace(")", "")}-{way}.png', 'wb').write(png(p))
                if back == t and q and q[0]: s.words.setdefault(t, set()).add(q)
            if s.trace: s.said.append((t, looks))
        c.shut()
    def show(s, name):
        """the windows of the steps `after`: their pictures, and the text of the fields that are chosen from a list"""
        out = []; c = s.c
        for i, (window, tab, row) in enumerate(s.after):
            w = c.open(window, row); s.first(name, w, window, '', row, None, 'opened'); title = W.text(w)
            if tab: c.tab(w, tab); s.first(name, w, window, tab, row, None, 'tab')
            time.sleep(0.3); p = c.picture(w); open(f'{s.out}\\pictures\\{name}-after-{i:02}.png', 'wb').write(png(p)); got = {}; kinds = {}
            for turn in range(4):                             # the field with the focus is highlighted: move on with Tab
                for l in SHOWN[tab or window]:
                    if got.get(l) is None:
                        f = CONTACT if l == 'Contact' else c.field(w, tab or window, l); kinds[l] = f[0] if f else 'not there'
                        if f: got[l] = F.word(c.crop(w, f))
                if all(got.get(l) is not None for l in SHOWN[tab or window]): break
                C.press('tab'); time.sleep(0.15)
            c.shut(); out.append(dict(window=window, tab=tab, row=row, title=title, picture=f'{name}-after-{i:02}.png', fields=got, greyed=sorted(l for l, k in kinds.items() if k == 'off'), missing=sorted(l for l, k in kinds.items() if k == 'not there')))
        if out:
            s.learn(FIXED + [r[2 if k in ('RadioIDList', 'ContactTalkGroups') else 1] for d in s.lists for k, rows in d.items() if k not in ('RoamingChannel', 'AMAir') for r in rows], 20)
            for q in out: q['fields'] = {l: None if v is None else '' if not v[0] else ' or '.join(t for t, k in s.words.items() if v in k or l == 'Contact' and v in map(F.clipped, k)) or None for l, v in q['fields'].items()}
        return out
    def do_again(s, name, seed, names=()):
        """at the end, windows of this kind are opened again besides those of the steps, drawn from the export, and the channels with these names"""
        s.more_open = (name, seed, names); return {}
    def first(s, id, w, window, tab, row, no, after, lines=None):
        """a picture of a window that was opened again, taken at once: as soon as it is drawn, before any key, click or comparison. It is the one that counts for this window. after: what brought it up, "opened", or the click on a tab, the choice of a record or the keys to the next page of a long table that it needs; lines: the first and the last line of that page"""
        if not s.at_once: return
        x, y, r, b = W.rect(w); p = F.Picture(*s.c.still(lambda: W.grab(x, y, r - x, b - y))); f = f'{id}-first-{len(s.pictures) + 1:03}.png'; open(f'{s.out}\\pictures\\{f}', 'wb').write(png(p)); s.pictures.append(dict(picture=f, title=W.text(w), window=window, tab=tab, row=row, no=no, after=after, **(dict(lines=lines) if lines else {})))
    def open_more(s, id, folder):
        """the windows of `again`: opened, a picture, closed"""
        if not s.more_open: return
        name, seed, names = s.more_open; Q = importlib.import_module('anytone-rdt-d578uv-third'); named = lambda rows, known: [int(c[0]) for c in rows if c[1] in names and int(c[0]) not in known]; drawn = lambda rows, known: Q.channels(rows, seed, [*known, *named(rows, ())]) if name else []
        for k, pick in (('channel', lambda rows, known: sorted({*named(rows, known), *drawn(rows, known)})), ('am', Q.air)):
            for n in pick(G.read(f"{folder}\\{dict(channel='Channel', am='AMAir')[k]}.CSV")[1:], [q[2] for q in s.looks if q[0] == k]): w = s.c.open(k, n); s.first(id, w, k, '', n, None, 'opened'); s.c.shut()
    def do_look(s, name, tab, row):
        """opens a window, takes its picture and closes it without OK. At the end it is opened again"""
        c = s.c; w = c.open(name, row)
        if tab: c.tab(w, tab)
        time.sleep(0.3); open(f'{s.out}\\pictures\\{s.now}-entered-{len(s.looks)}.png', 'wb').write(png(c.picture(w))); c.shut(); s.looks.append((name, tab, row, None, {})); return {}
    def do_exchange(s, kind, column=None, value=None):
        """exports the codeplug and imports one of its lists again, as it is or with one value changed"""
        d = f'{s.tmp}\\out{s.n}'; q = f'{s.tmp}\\in{s.n}'; s.n += 1; s.c.exports(d); os.makedirs(q); a, b = f'{d}\\{kind}.CSV', f'{q}\\{kind}.CSV'; shutil.copy(a, b); old = None
        if column is not None:
            rows = G.read(a); raw = open(a, 'rb').read().decode('cp1252'); lines = raw.split('\r\n'); i = rows[0].index(column); cells = [q for q, _ in re.findall(r'("(?:[^"]|"")*"|[^,"]*)(,|$)', lines[1])][:len(rows[1])]; old = rows[1][i]
            if [x[1:-1].replace('""', '"') if x[:1] == '"' else x for x in cells] != rows[1] or lines[1] != ','.join(cells): raise C.Stop('the export has another form')
            cells[i] = cells[i].replace(old, value) if old else '"' * ('"' in cells[i]) + value + '"' * ('"' in cells[i]); lines[1] = ','.join(cells); open(b, 'wb').write('\r\n'.join(lines).encode('cp1252')); new = G.read(b); diff = [(j, u, v) for r, t in zip(rows, new) for j, (u, v) in enumerate(zip(r, t)) if u != v]
            if diff != [(i, old, value)] and not (old == value and not diff): raise C.Stop(f'more was changed: {diff}')
        open(q + '\\all.LST', 'w', encoding='cp1252', newline='').write(f'1\r\n{G.FILES.index(kind)},"{kind}.CSV"\r\n'); s.written.append(q); return dict(before=old, said=s.c.imports(q + '\\all.LST'))
    def do_far(s, node, up, *keys):
        """goes to the last line of a list, up again by so many lines, and presses keys there"""
        c = s.c; c.node(node); time.sleep(0.3); c.line(1, double=False); time.sleep(0.2); C.press('ctrl', 'end'); time.sleep(0.5); [(C.press('up'), time.sleep(0.1)) for _ in range(up)]; C.press(*keys); time.sleep(0.5); c.moved = True; said = c.said(); W.shot(f'{s.out}\\pictures\\{s.now}-far.png'); return dict(said=said)
    def do_friend(s, numbers, out=()):
        """adds these DMR IDs to the Friend List; then takes out the lines given by their place"""
        c = s.c; w = c.open('friend'); said = []; area = ('', 340, 52, 430, 380, None)
        for n in numbers: said += c.friend(n)
        for i in out: c.at(w, 380, 61 + 17 * i); time.sleep(0.2); c.button(w, 'Del'); said += c.said()
        c.at(w, 200, 69); time.sleep(0.2); looks = {'friends': c.crop(w, area)}; said += c.ok(w); s.friends = looks['friends']; return dict(said=said)
    def do_open(s, name): s.c.load(s.bases[name][0]); return {}
    def do_last(s): s.c.load(s.between); return {}
    def do_edit(s, node, row, *keys): s.c.node(node); time.sleep(0.3); return dict(said=s.c.edit(row, *keys))
    def do_menu(s, node, row, item): s.c.node(node); time.sleep(0.3); return dict(said=s.c.choose_item(row, item))
    def do_press(s, name, tab, row, *presses):
        """buttons and lines inside a window: 'text' presses a button, [x, y] clicks there, {'type': text} types"""
        c = s.c; w = c.open(name, row); said = []
        if tab: c.tab(w, tab)
        for p in presses:
            if isinstance(p, str): c.button(w, p)
            elif isinstance(p, dict):
                for x in p['type']: C.type_text(x); time.sleep(0.12)
            else: c.at(w, *p)
            time.sleep(0.2); said += c.said()
        return dict(said=said + c.ok(w))
    def do_band(s, model, band):
        c = s.c; c.menu(11); w = c.popup(); f = [x for x in F.fields(c.picture(w)) if x[0] == 'combo'][:2]; c.choose(w, f[0], model, 2); C.press('tab'); time.sleep(0.1); c.choose(w, f[1], band, 14); C.press('tab'); time.sleep(0.2); c.button(w, 'OK')
        said = c.box('Frequency data will be cleared.', 'OK'); time.sleep(0.8); return dict(said=[said] + c.said(), title=W.text(c.main))
    def do_operation(s, item, button):
        c = s.c; c.menu(dict(zone_hide=50, talker_alias=51)[item]); w = c.popup(); c.button(w, button); c.button(w, 'Ok'); time.sleep(0.5); said = c.said(); c.shut(); return dict(said=said)
    def do_options(s, names): s.usual = False; return dict(before=s.c.options(names)[0])
    def mode(s, on):
        c = s.c; c.menu(40); w = c.popup(); f = F.fields(c.picture(w))[0]
        if c.ticked(w, f[1] + 4, f[2] + 4) != on: c.at(w, f[1] + 4, f[2] + 4)
        c.button(w, 'OK'); time.sleep(0.3); said = c.said(); c.shut(); return said
    def do_mode(s, on): s.usual = False; return dict(said=s.mode(on))
    def extended(s, on):
        c = s.c; c.menu(41); w = c.popup()
        for i, f in enumerate(F.fields(c.picture(w))):
            if c.ticked(w, f[1] + 4, f[2] + 4) != (i in on): c.at(w, f[1] + 4, f[2] + 4)
        c.button(w, 'OK'); time.sleep(0.3); said = c.said(); c.shut(); return said
    def do_extended(s, on): s.usual = False; return dict(said=s.extended(on))
    def do_default_channel(s, values):
        c = s.c; s.usual = False; c.menu(44); w = c.popup(); said = []
        for label, v in values: said += c.put(w, 'channel', label, v)
        return dict(said=said + c.ok(w))
    def do_new(s):
        """File, New. A CPS that was just started has the last file open; some files count as changed as soon as they are open, then it asks first whether to save them"""
        c = s.c; c.menu(2); w = C.until(lambda: next((x for x in c.windows() if W.cls(x) == '#32770' and any(W.cls(h) == 'Static' and W.text(h) for h in W.kids(x))), None), 20); said = [c.box('Current Content have been changed', 'No')] if w and any('Current Content have been changed' in W.text(h) for h in W.kids(w)) else []; c.asked_on += said
        return dict(said=said + [c.box('All data will be reset', 'OK')])
    def do_restart(s): s.c.restart(); return {}
    def do_reopen(s): s.between = p = f'{s.tmp}\\between{s.n}.rdt'; s.n += 1; s.c.save(p); s.c.load(p); return {}
    # samples
    def base(s, name, steps):
        """makes a baseline once in this job; later it is only opened"""
        if name not in s.bases:
            s.now = 'baseline-' + name; p = f'{s.tmp}\\{name}.rdt'; s.written, s.looks, s.tables, s.friends, s.texts, s.grids = [], [], [], None, {}, {}; s.after, s.lists, s.contacts = [], [], []
            s.fresh()
            if name != 'new': s.clean(*s.bases['new'][:2])
            log = []; s.log = log
            for st in steps: log.append([st, s.step(*st)])
            s.c.save(p); h = digest(p); s.fresh(); s.c.load(p); again = s.read_again('baseline-' + name); bad = [(w['window'], w['row'], l) for w in again for l in w['other'] if (w['window'], l) not in KEYS]
            if bad: raise C.Stop(f'the baseline comes back otherwise: {bad}')
            s.bases[name] = (p, h, log + [again])
        return s.bases[name]
    def sample(s, x, base_steps):
        """makes one sample and reads it back; gives its record"""
        began = time.time(); path, base, _ = s.base(x['base'], base_steps); s.now = x['id']; s.written, s.looks, s.tables, s.friends, s.texts, s.grids = [], [], [], None, {}, {}; s.after, s.lists, s.contacts = [], [], []; s.clean(path, base); s.watch.begin(x) if s.watch else None; s.want, s.by_hand, s.times, s.far = None, set(), [], []; s.more_open = None; s.pictures = []; r = dict(id=x['id'], base=x['base'], base_sha256=base['sha256'], steps=[]); s.c.asked_on.clear()
        c = s.c; s.log = r['steps']
        for st in x['steps']: r['steps'].append(dict(step=st, **s.step(*st)))
        p = f"{s.out}\\samples\\{x['id']}.rdt"; t = time.time(); s.c.save(p); s.took('save', t); r.update(digest(p)); r['like_base'] = r['sha256'] == base['sha256']; title = W.text(s.c.main); made = time.time()
        t = time.time(); s.fresh(); a = time.time(); s.c.load(p); s.took('new start', t, a); s.took('open', a); again = f'{s.tmp}\\again.rdt'; s.c.save(again); r['saved_again'] = digest(again); r['saved_again_same'] = r['saved_again']['sha256'] == r['sha256']; r['title'] = [title.split('[:')[0], W.text(s.c.main).split('[:')[0]]
        e = f"{s.out}\\exports\\{x['id']}"; shutil.rmtree(e, ignore_errors=True); t = time.time(); s.c.exports(e); s.took('export', t); r['asked'] = list(s.c.asked_on); r['import_differs'] = [list(map(ascii, q)) for d in s.written for q in G.compare(d, e)]; s.tones(x['steps'], e); r['read_again'] = s.read_again(x['id']) if not s.after else []; r['shown'] = s.show(x['id']); r['seconds'] = [round(made - began), round(time.time() - made)]
        s.open_more(x['id'], e)
        if s.want: r['long'] = s.long_after(x['id'], e); r['times'] = s.times
        if s.at_once: r['first_pictures'] = s.pictures
        if s.watch: s.look_after(x, r, p, e)
        return r
    def look_after(s, x, r, p, e):
        """the looks of a sample of anytone-rdt-d578uv-tick.py. One that is made again should be the same file as the older one, and it is told whether it is"""
        t = time.time(); Q = importlib.import_module('anytone-rdt-d578uv-compare')
        if x.get('like'):
            what, name = x['like']; r['older'] = next(q['sha256'] for q in Q.rows(f'{Q.HERE}/anytone-rdt-d578uv-hashes-{Q.FILE[what]}-main.tsv') if q['sample'] == name)
            print(x['id'], 'is the same file as the older sample:', r['older'] == r['sha256'], flush=True)
        s.watch.after(p, r['sha256'], e); r.update(looks=s.watch.rows, more=s.watch.extra, looks_said=s.watch.said); r['seconds'].append(round(time.time() - t))
    def tones(s, steps, e):
        """the last DCS codes that were chosen in channel windows have to be those of the export, unless the channel has none now or was moved"""
        want = {}
        for what, *a in steps:
            if what in ('import', 'edit', 'menu', 'far', 'exchange', 'new', 'open', 'last', 'default-channel'): want = {}
            elif what == 'window' and a[0] == 'channel': want.update({(str(a[2]), l): v for l, v in a[3] if l in ('Decode Tone', 'Encode Tone')})
        if not want: return
        rows = G.read(e + '\\Channel.CSV'); head = rows[0]; got = {r[0]: r for r in rows[1:]}
        for (no, l), v in want.items():
            t = got[no][head.index('CTCSS/DCS ' + l[:6])]
            if t.startswith('D') and t != v: raise C.Stop(f'{l} of channel {no}: {t} in the export, not {v}')
    def read_again(s, name):
        """opens the windows of the steps again and tells whether each field looks as it did when it was entered"""
        out = []; done = {}
        for window, tab, row, no, looks in s.looks: done.setdefault((window, tab, row, no), {}).update(looks)
        for i, ((window, tab, row, no), looks) in enumerate(done.items()):
            c = s.c; w = c.open(window, row); s.first(name, w, window, '', row, None, 'opened')
            if tab: c.tab(w, tab); s.first(name, w, window, tab, row, None, 'tab')
            if no is not None: c.put(w, '5tone', 'Information ID NO.', [no, 16]); s.first(name, w, window, tab, row, no, 'record chosen')      # the window opens at record 1
            time.sleep(0.1); left = dict(looks); same = {}; tabs = 0
            for _ in range(2):                                # the field that has the focus looks otherwise: move on with Tab and look again
                for label in list(left):
                    f = c.field(w, tab or window, label)
                    if f and any(F.alike(c.crop(w, f), q) for q in left[label]): same[label] = True; del left[label]
                if not left: break
                C.press('tab'); time.sleep(0.1); tabs += 1
            p = c.picture(w); open(f'{s.out}\\pictures\\{name}-{i}.png', 'wb').write(png(p)); kept = {}
            if s.watch and window == 'channel': s.watch.own('compared by the script', row, p, f'{tabs} Tab' + 's' * (tabs != 1), 'nothing')
            for (a, b, r, m, label), t in s.texts.items():       # texts are also read, as text
                if (a, b, r, m) == (window, tab, row, no):
                    f = c.field(w, tab or window, label); kept[label] = c.text_in(w, f) if f and f[0] in ('text', 'area', 'combo') and not c.greyed(w, f) else None
                    if kept[label] == t and t: left.pop(label, None); same[label] = True
                    elif t and kept[label] is not None: same.pop(label, None); left[label] = 1      # without a text that can be copied the picture decides
            c.shut(); out.append(dict(window=window, tab=tab, row=row, no=no, same=sorted(same), other=sorted(left), texts=kept))
        if s.friends:
            c = s.c; w = c.open('friend'); s.first(name, w, 'friend', '', 1, None, 'opened'); c.at(w, 200, 69); time.sleep(0.2); q = c.crop(w, ('', 340, 52, 430, 380, None)); open(f'{s.out}\\pictures\\{name}-friends.png', 'wb').write(png(q)); same = F.alike(q, s.friends); c.shut(); out.append(dict(window='friend', tab='', row='table', same=['friends'] * same, other=['friends'] * (not same)))
        for grid, (last, looks) in s.grids.items():
            c = s.c; g = GRIDS[grid]; w = c.open(g['window']); s.first(name, w, g['window'], '', 1, None, 'opened')
            if g['tab']: c.at(w, *g['tab']); time.sleep(0.3); s.first(name, w, g['window'], grid, 1, None, 'tab')
            now = s.pages(w, g, last, lambda lines: s.first(name, w, g['window'], grid if g['tab'] else '', 1, None, 'next page', lines)); c.shut(); same = [i for i, (p, q) in enumerate(zip(now, looks)) if F.alike(p, q)]
            for i, p in enumerate(now): open(f'{s.out}\\pictures\\{name}-{grid}-{i}.png', 'wb').write(png(p))
            out.append(dict(window=g['window'], tab=grid, row='table', same=same, other=[i for i in range(len(looks)) if i not in same]))
        for i, (window, tab, looks) in enumerate(s.tables):
            c = s.c; w = c.open(window); s.first(name, w, window, '', 1, None, 'opened')
            if tab: c.at(w, *tab); time.sleep(0.3); s.first(name, w, window, str(tab), 1, None, 'tab')
            same = [k for k, p in looks.items() if F.alike(c.crop(w, ('', k[0] - 28, k[1] - 6, 56, 13, None)), p)]; p = c.picture(w); open(f'{s.out}\\pictures\\{name}-table-{i}.png', 'wb').write(png(p)); c.shut(); out.append(dict(window=window, tab=tab, row='table', same=same, other=[k for k in looks if k not in same]))
        return out
def seen(out, name, more=(), long=False):
    """what whoever plans the samples has to look at: the pictures of a sample, its record and its exports, as text only."""
    to = f'{out}\\look\\{name}'; shutil.rmtree(to, ignore_errors=True); os.makedirs(to)
    for f in os.listdir(out + '\\pictures'):
        if f.startswith((name + '-after-', name + '-entered-', name + '-first-')) or f.startswith((name + '-top-', *(q + '-top-' for q in more))): shutil.copy(f'{out}\\pictures\\{f}', to)
    shutil.copy(f'{out}\\records\\{name}.json', to)
    for f in os.listdir(f'{out}\\exports\\{name}') if not long else (): d = open(f'{out}\\exports\\{name}\\{f}', 'rb').read(); open(f'{to}\\{f}.txt', 'wb').write(bytes(b if b in (9, 10, 12, 13) or b > 31 and b != 127 else 63 for b in d))
def share(samples, part, backward):
    """the samples of one job. The second runner takes them in the opposite order and cut elsewhere, so that what a sample left behind in the CPS can't hide.
    The CPS keeps the settings of Default Channel, also when it is started anew, and later codeplugs that it makes itself get them; so the samples that change them come last"""
    i, n = part; xs = samples[::-1] if backward else samples; return sorted(xs[i::n], key=lambda x: any(st[0] == 'default-channel' for st in x['steps']))
def some(samples, few):
    """so many samples of each group, spread evenly over it"""
    if few == 'all': return samples
    groups = {}; n = int(few)
    for x in samples: groups.setdefault(x['group'], []).append(x)
    return [x for xs in groups.values() for i, x in enumerate(xs) if len(xs) <= n or i in {(2 * j + 1) * len(xs) // (2 * n) for j in range(n)}]
def notes(r):
    """what of a sample came back otherwise than it was entered, for whoever checks the samples"""
    texts = [(e[0], e[1], e[2], kept) for s in r['steps'] if s.get('entered') for e in {e[0]: e for e in s['entered']}.values() if len(e) > 2 for kept in [next((w['texts'].get(e[0]) for w in r['read_again'] if [w['window'], w['tab'], w['row']] == s['step'][1:4] and w.get('no') == record_no(s['step'][4]) and e[0] in w.get('texts', {})), None)] if not e[1] == e[2] == kept]
    cells = [e for s in r['steps'] for e in s.get('cells', ()) if isinstance(e[2], str) and e[2] != e[3]]
    said = [s.get('said') for s in r['steps'] if s.get('said')]; other = [(w['window'], w['tab'], w['row'], w['other']) for w in r['read_again'] if w['other']]; passed = [(s['step'][1:4], s['passed_over']) for s in r['steps'] if s.get('passed_over')]; changed = [(s['step'][1:4], s['changed']) for s in r['steps'] if s.get('changed')]
    shown = [(q['title'], q['tab'], q['fields'], q['greyed'], q['missing']) for q in r.get('shown', [])]
    return [f'{r["id"]}\t{k}\t{ascii(v)}' for k, v in (('shown', shown), ('said', said), ('asked', r['asked']), ('text: field, typed, taken, kept', texts), ('table: line, column, typed, taken', cells), ('other', other), ('import', r['import_differs'][:60]), ('passed', passed), ('changed before OK', changed), ('long list', r.get('long')), ('times', r.get('times')), ('like the baseline', r['like_base']), ('saved again', None if r['saved_again_same'] else 'differs')) if v]
def other_build(m, then, out):
    """takes the CPS off with its own uninstaller, installs another build, opens every file with it and saves it again. Gives rows for the table"""
    m.c.close(); here = os.path.dirname(os.path.abspath(__file__)); subprocess.run([os.path.join(os.path.dirname(m.exe), 'unins000.exe'), '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART'])
    if not C.until(lambda: not os.path.exists(m.exe), 90, 0.5): raise C.Stop('the first build is still there')
    time.sleep(3); shutil.rmtree('C:\\Anytone', ignore_errors=True); r = subprocess.run(['powershell', '-NoProfile', '-File', here + '\\anytone-rdt-d578uv-fetch.ps1', '-Build', then, '-Work', m.tmp + '\\get', '-Out', out + '\\notes\\' + then], capture_output=True, text=True)
    if r.returncode: raise C.Stop('the other build was not installed')
    machine = json.load(open(f'{out}\\notes\\{then}\\machine.json', encoding='utf-8-sig')); m.exe = machine['program']; m.usual = False; rows = []; os.makedirs(f'{out}\\opened', exist_ok=True)
    for f in sorted(os.listdir(out + '\\samples')):
        p = f'{out}\\samples\\{f}'; before = digest(p); q = f'{out}\\opened\\{then}-{f}'
        try:
            m.fresh(); m.c.load(p); m.c.save(q); after = digest(q); rows.append([f'{then}-opened-{f[:-4]}', 'build', after['sha256'], after['size'], f[:-4], 1, 'same' if after == before else 'differs']); m.c.exports(f'{out}\\exports\\{then}-{f[:-4]}')
            if digest(p) != before: raise C.Stop('opening changed the file itself')
        except C.Terms: raise
        except Exception: open(f'{out}\\failed\\{then}-{f}.txt', 'w', encoding='utf-8').write(traceback.format_exc()); rows.append([f'{then}-opened-{f[:-4]}', 'build', 'failed', '', f[:-4], 1, '']); m.c.close(); m.usual = False; m.start()
        print(*rows[-1][:3], flush=True)
    return rows, machine
def titles(exe, out):
    """no samples: the title bars of the windows of VFO A and VFO B in a new codeplug, cut out of the picture that a window that is opened again gets, and nothing else. What the CPS leaves besides is taken away, also if it goes wrong"""
    def clear(): [shutil.rmtree(f'{out}\\{d}', ignore_errors=True) for d in os.listdir(out) if d != 'look']
    def late(): print('stopped by the clock', flush=True); m.c.p.kill() if m.c else None; clear(); os._exit(4)
    os.makedirs(out + '\\look', exist_ok=True); C.screen(1920, 1080); m = Maker(exe, out); limit = threading.Timer(1500, late); limit.daemon = True; limit.start()
    try:
        m.fresh()
        for row, name in C.VFO.items():
            w = m.c.open('channel', row); x, y, r, b = W.rect(w); h = W.bar(w)
            if not 15 < h < 45: raise C.Stop(f'a title bar {h} high')
            p = F.Picture(*m.c.still(lambda: W.grab(x, y, r - x, h))); m.c.shut(); open(f"{out}\\look\\title-{name.lower().replace(' ', '-')}.png", 'wb').write(png(p)); print('title bar of line', row, 'taken', p.w, p.h, flush=True)
    finally:
        limit.cancel(); m.c.close() if m.c else None; clear()
def main():
    if sys.argv[4] == 'titles': return titles(sys.argv[1], sys.argv[3])
    exe, machine, out, what, groups, part, order, few, then = sys.argv[1:10]; machine = json.load(open(machine, encoding='utf-8-sig')); P = importlib.import_module('anytone-rdt-d578uv-samples'); xs = P.samples(what); part = tuple(map(int, part.split('/')))
    if groups.startswith('ids='): xs = [x for x in xs if x['id'] in groups[4:].split(',')]
    elif groups != 'all': xs = [x for x in xs if x['group'] in groups.split(',')]
    xs = share(some(xs, few), part, order == 'backward')
    for d in ('samples', 'exports', 'pictures', 'records', 'table', 'failed', 'notes'): os.makedirs(f'{out}\\{d}', exist_ok=True)
    print('screen', C.screen(1920, 1080), 'samples', len(xs), flush=True); m = Maker(exe, out); bad = 0; rows, looks = [], []; m.quiet = what.startswith('held'); full = what in ('open', 'tick', 'trial', 'long', 'longtry', 'rehearsal3', 'thirdtry', 'wanted3', 'wanted3try'); m.at_once = what in ('held3', 'rehearsal3', 'thirdtry', 'wanted3', 'wanted3try'); began = time.time(); note = open(f'{out}\\notes\\notes.txt', 'w', encoding='utf-8')
    head = ['sample', 'group', 'sha256', 'size', 'baseline', 'attempt', 'saved_again', 'build', 'program_sha256', 'installer_sha256', 'windows', 'image', 'code_page', 'locale', 'commit', 'run', 'order']
    tail = [machine.get(k, '') for k in ('build', 'program_sha256', 'installer', 'windows', 'image', 'ansi_code_page', 'system_locale')] + [os.environ.get('GITHUB_SHA', ''), os.environ.get('GITHUB_RUN_ID', ''), order]; show = (lambda r: r) if full else (lambda r: [r[0], r[2]])
    if what in ('tick', 'trial'): L = importlib.import_module('anytone-rdt-d578uv-looks'); m.watch = L.Looks(m, C, F, machine['build'], order)
    def table():
        base = []
        for b, (p, h, log) in m.bases.items(): base.append([f'baseline-{b}', 'baseline', h['sha256'], h['size'], b, 1, '']); json.dump(dict(id=f'baseline-{b}', steps=log, **h), open(f'{out}\\records\\baseline-{b}.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False); shutil.copy(p, f'{out}\\samples\\baseline-{b}.rdt')
        with open(f'{out}\\table\\{what}.tsv', 'w', encoding='utf-8', newline='\n') as f:
            for r in [head] + [q + tail for q in rows + base]: f.write('\t'.join(map(str, show(r))) + '\n')
        if m.watch:
            with open(f'{out}\\table\\{what}-looks.tsv', 'w', encoding='utf-8', newline='\n') as f: f.write('\t'.join(L.HEAD) + '\n' + ''.join('\t'.join(str(r[k]) for k in L.HEAD) + '\n' for r in looks))
    def save(x, r): json.dump(r, open(f"{out}\\records\\{x['id']}.json", 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    def late(): print('stopped by the clock', flush=True); m.c.p.kill(); table(); os._exit(4)
    limit = threading.Timer(float(os.environ.get('MINUTES', '110')) * 60, late); limit.daemon = True; limit.start()
    for x in xs:
        for attempt in (1, 2):
            try:
                if not m.c: m.start()
                for b in ('new', 'filled') if x['base'] == 'filled' else ('new',): m.base(b, P.BASES[b])
                r = m.sample(x, P.BASES[x['base']]); r['attempt'] = attempt; save(x, r); seen(out, x['id'], [q['id'] for q in r.get('more', [])], 'long' in r) if r['shown'] or m.watch or what in ('rehearsal3', 'wanted3') or 'long' in r and full else None; rows.append([x['id'], x['group'], r['sha256'], r['size'], r['base'], attempt, 'same' if r['saved_again_same'] else 'differs']); rows += [[q['id'], x['group'], q['sha256'], q['size'], x['id'], attempt, q['saved_again']] for q in r.get('more', [])]; looks += r.get('looks', []); print(x['id'], r['sha256'], *((r['size'], r['seconds']) if full else (r['seconds'],)), *(('the long list came back ' + ('as it should' if r['long']['same'] else 'otherwise'),) if 'long' in r and not full else ()), flush=True)
                if full: note.write(''.join(n + '\n' for n in notes(r))); note.flush()
                break
            except C.Terms: raise
            except Exception as e:
                t = traceback.format_exc(); open(f"{out}\\failed\\{x['id']}-{attempt}.txt", 'w', encoding='utf-8').write(t + '\ndone before:\n' + json.dumps(m.log, ensure_ascii=True)[-6000:]); W.shot(f"{out}\\failed\\{x['id']}-{attempt}.png"); print(x['id'], 'failed', attempt, type(e).__name__, flush=True)
                for id in [x['id']] + [q['id'] for q in (m.watch.extra if m.watch else [])] + ([m.watch.id] if m.watch else []):
                    if os.path.exists(q := f'{out}\\samples\\{id}.rdt'): os.remove(q)
                    shutil.rmtree(f'{out}\\exports\\{id}', ignore_errors=True)
                try: m.start()
                except C.Terms: raise
                except Exception: m.c = None
                if attempt == 2: bad += 1; rows.append([x['id'], x['group'], 'failed', '', x['base'], attempt, ''])
    table()
    if then != 'none' and m.c: more, _ = other_build(m, then, out); bad += sum(r[2] == 'failed' for r in more); rows += more; table()
    m.c.close() if m.c else None; note.close(); print('made', len(rows) - bad, 'failed', bad, 'minutes', round((time.time() - began) / 60, 1)); sys.exit(1 if bad else 0)
if __name__ == '__main__': main()
