# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""pilot.py <program> <output folder> <what>: tries the actions that the plan needs. Its files are not samples: it prints their hash and size and deletes them."""
import importlib, os, re, sys, threading, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); L = importlib.import_module('anytone-rdt-d578uv-look'); C = L.C; W = L.W; F = L.F; T = C.T; K = C.K
D = os.environ.get('RUNNER_TEMP', '.') + '\\pilot'
def say(*a): print(*a, flush=True)
def saved(c, name): p = f'{D}\\{name}.rdt'; c.save(p); say(name, L.digest(p)); return p
def exported(c, name):
    c.exports(f'{D}\\{name}'); os.makedirs(f'{c.out}/{name}', exist_ok=True)
    for f in sorted(os.listdir(f'{D}\\{name}')): L.export(f'{D}\\{name}\\{f}', f'{c.out}/{name}/{f}.txt')
def one(c, name, values, row=1):
    """one record or window with these values"""
    w = c.open(name, row)
    for label, v in values:
        said = c.put(w, name, label, v)
        if said: say(name, label, 'says', said)
    c.keep('put-' + name); say(name, row, 'ok', c.ok(w))
def p_records(c):
    """one more record in every list, by window"""
    say('options', c.options(L.ALL)); saved(c, 'start')
    one(c, 'radioid', [('Radio ID', '1234561'), ('Radio ID Name', 'PILOT ID 1')]); one(c, 'contact', [('Name', 'PILOT TG 2'), ('Call Type', 'Private Call'), ('TG/DMR ID', '4660'), ('Call Alert', 'Ring')], 2)
    one(c, 'sms', [('Content', 'Pilot message one')]); one(c, 'code', [('Encryption Id', '1A2B'), ('Encryption Key', '3C4D')]); one(c, 'book', [('Number', '5551'), ('Name', 'PILOT BOOK')])
    one(c, 'digital', [('Name', 'PILOT PERSON'), ('TG/DMR ID', '1234567'), ('City', 'Nowhere'), ('Repeater Number', 'ZZ0ZZZ'), ('State/Prov', 'NoState'), ('Country', 'NoLand'), ('Remarks', 'none')])
    one(c, 'offset', [('Offset Frequency[MHz]', '0.60000')]); one(c, 'fm', [('Frequency[MHz]', '99.50')], 2); one(c, 'am', [('Frequency[MHz]', '120.50000'), ('Name', 'PILOT AIR')], 2)
    one(c, 'roamch', [('Receive Frequency', '441.00000'), ('Transmit Frequency', '446.00000'), ('Name', 'PILOT ROAM')], 2)
    for name in ('zone', 'scan', 'group'):
        w = c.open(name); label = {'zone': 'Zone Name', 'scan': 'Scan List Name', 'group': 'Receive Group Name'}[name]; c.put(w, name, label, 'PILOT ' + name.upper())
        for _ in range(2): c.button(w, '>>')
        time.sleep(0.3); c.keep('put-' + name); say(name, 'ok', c.ok(w))
    p = saved(c, 'records'); exported(c, 'records'); c.load(p); exported(c, 'records-opened'); saved(c, 'records-again')
def p_grid(c):
    """what the lists offer: right click, Delete key, menus"""
    saved(c, 'start'); c.node('Channel'); time.sleep(0.4); c.line(1, double=False); time.sleep(0.3); c.keep('one-click'); x0, y0, _, _ = W.rect(c.grid)
    c.mouse(x0 + 25, y0 + 45, right=True); time.sleep(0.6); c.keep('right-click-number'); C.press('esc'); time.sleep(0.2); c.mouse(x0 + 105, y0 + 45, right=True); time.sleep(0.6); c.keep('right-click-cell'); C.press('esc')
    c.line(2, double=False); C.press('delete'); time.sleep(0.6); c.keep('delete-key'); say('delete key says', [W.text(h) for w in c.windows() for h in W.kids(w)])
def drop(c, w, x, y, name):
    """opens a list box by its arrow and tells what window its list is"""
    before = {h: W.rect(h) for h in W.top(c.pid)}; c.at(w, x, y); time.sleep(0.4); lists = [h for h in W.top(c.pid) if h not in before or before[h] != W.rect(h)]
    say(name, 'opens', [(W.cls(h), W.rect(h)) for h in lists]); W.shot(f'{c.out}/{name}.png'); return lists
def p_boxes(c):
    """boxes that End and Home don't move: choosing with the mouse in the opened list"""
    c.options(L.ALL)
    def tries(w, name, label, n):
        for i in list(range(n)) + [0]:
            f = c.labels(w, name)[label]; before = c.crop(w, f); q = drop(c, w, *f[5], f'{name.replace("/", "-")}-{label.replace("/", "-")}-{i}')
            if not q: say('no list'); C.press('esc'); continue
            a, b, x, y = W.rect(q[-1]); C.U.SetCursorPos((a + x) // 2 - 10, b + (2 * i + 1) * (y - b) // (2 * n)); time.sleep(0.1); C.guard((a + x) // 2 - 10, b + (2 * i + 1) * (y - b) // (2 * n))
            C.U.mouse_event(2, 0, 0, 0, 0); C.U.mouse_event(4, 0, 0, 0, 0); time.sleep(0.3); say(label, i, 'boxes', c.said(), 'changed', not F.alike(before, c.crop(w, f))); W.shot(f'{c.out}/{name.replace("/", "-")}-{label.replace("/", "-")}-{i}-after.png')
    w = c.open('optional'); c.tab(w, 'AM/FM'); tries(w, 'AM/FM', 'AM/FM Function', 4); c.tab(w, 'Auto repeater'); tries(w, 'Auto repeater', 'Auto Repeater A', 3); c.shut()
    w = c.open('gpsroam'); tries(w, 'gpsroam', 'OnOff', 2); tries(w, 'gpsroam', 'North or South', 2); c.shut(); w = c.open('aprs'); tries(w, 'aprs', 'North or South', 2); tries(w, 'aprs', 'East or West Hemisphere', 2); c.shut()
    w = c.open('channel'); tries(w, 'channel', 'Channel Type', 4)
    for label in ('CTCSS/DCS Decode', 'CTCSS/DCS Encode'): tries(w, 'channel', label, 3)
    c.shut()
def p_model(c):
    """the windows that change model, band, mode and functions: what they offer, whether the file changes, and whether it lasts"""
    say('options at the start', c.options(L.ALL)[0]); saved(c, 'options-all'); c.menu(45); c.popup(); c.keep('options-again'); c.shut(); c.restart(); say('options after a new start', c.options(())[0]); saved(c, 'options-none')
    c.menu(11); w = c.popup()
    for i, y in enumerate((78, 102)): drop(c, w, 398, y, f'model-list-{i}'); C.press('esc')
    c.keep('model'); c.shut(); c.menu(40); w = c.popup(); c.keep('mode'); fs = F.fields(c.picture(w)); say('mode', fs)
    for f in fs[:1]: c.at(w, f[1] + 4, f[2] + 4); c.keep('mode-changed')
    c.button(w, 'OK'); say(c.said()); c.shut(); saved(c, 'mode-changed'); c.menu(41); w = c.popup(); fs = F.fields(c.picture(w)); say('extended', fs)
    for f in fs: c.at(w, f[1] + 4, f[2] + 4)
    c.keep('extended'); c.button(w, 'OK'); say(c.said()); c.shut(); p = saved(c, 'extended-all'); c.restart(); c.menu(40); c.popup(); c.keep('mode-new-start'); c.shut(); c.menu(41); c.popup(); c.keep('extended-new-start'); c.shut(); c.load(p)
    c.menu(40); c.popup(); c.keep('mode-opened'); c.shut(); c.menu(41); c.popup(); c.keep('extended-opened'); c.shut(); saved(c, 'opened-again')
    for i, t in ((50, 'zone-hide'), (51, 'talker-alias')):
        for b in ('All Checked', 'All UNChecked'): c.menu(i); w = c.popup(); c.button(w, b); c.keep(t); c.button(w, 'Ok'); time.sleep(0.5); say(t, b, c.said()); c.shut(); saved(c, t + b.replace(' ', '-'))
    c.menu(44); w = c.popup(); f = F.fields(c.picture(w)); say('default channel', f); c.focus(w, f[0]); C.press('ctrl', 'a'); C.type_text('PILOT DEFAULT'); C.press('tab'); c.keep('default-channel'); say(c.ok(w)); p = saved(c, 'default-channel')
    c.line(3); w = c.popup(); c.keep('channel-3-new'); c.shut(); c.restart(); c.menu(44); w = c.popup(); c.keep('default-new-start'); c.shut(); c.load(p); c.menu(44); w = c.popup(); c.keep('default-opened')
def p_cells(c):
    """grids inside windows: whether a click and typing change a cell"""
    c.options(L.ALL); w = c.open('hotkey'); c.keep('hotkey')
    for x in (401, 661): c.at(w, x, 43); time.sleep(0.3); c.keep(f'hotkey-{x}'); say('hotkey tab', x, F.fields(c.picture(w)))
    c.shut(); w = c.open('optional'); c.tab(w, 'Power-on'); c.keep('power-on')
    f = c.labels(w, 'Power-on')['Power-on Interface']; c.choose(w, f, 1, 3); C.press('tab'); c.keep('power-on-char'); say('power-on', F.fields(c.picture(w))); c.shut()
    for name, tabs in (('2tone', ((320, 44), (110, 44))), ('5tone', ()), ('dtmf', ()), ('aprs', ()), ('gpsroam', ((298, 123), (190, 123)))):
        w = c.open(name); c.keep(name)
        for x, y in tabs: c.at(w, x, y); time.sleep(0.3); c.keep(f'{name}-{x}'); say(name, 'tab', x, F.fields(c.picture(w)))
        for (xs, top, step, n, what) in T.LINES.get(name, []):
            for x in xs: c.at(w, x + 20, top + 8, double=name == '5tone'); time.sleep(0.2); W.shot(f'{c.out}/{name}-{x}-clicked.png'); C.press('ctrl', 'a'); C.type_text('123'); C.press('tab'); time.sleep(0.2); say(name, what, x, c.said())
            c.keep(name + '-typed')
        if name == 'gpsroam': c.shut(); continue
        say(name, c.ok(w)); w = c.open(name); c.keep(name + '-again'); c.shut()
def p_import(c, kind='all'):
    """lists by CSV import: what I write, and what the export then holds"""
    c.options(L.ALL); G = importlib.import_module('anytone-rdt-d578uv-lists'); d = f'{D}\\in'; os.makedirs(d); G.write(d, G.pilot()); say(c.imports(d + '\\all.LST')); c.keep('imported'); p = saved(c, 'imported'); exported(c, 'exported'); c.restart(L.ALL); c.load(p); exported(c, 'opened'); saved(c, 'again')
    for x in G.compare(d, f'{D}\\opened'): say(ascii(x))
def p_others(c):
    """the exports for other programs, and opening a .dcf file"""
    c.options(L.ALL)
    for i in (49, 52, 53):
        c.menu(i); time.sleep(1.5); c.keep(f'menu-{i}'); ws = c.windows(); say(i, [(W.cls(w), W.text(w), [W.text(h) for h in W.kids(w) if 'button' in W.cls(h).lower()]) for w in ws]); c.shut()
def start_filled(c, name='in'):
    c.options(L.ALL); G = importlib.import_module('anytone-rdt-d578uv-lists'); d = f'{D}\\{name}'; os.makedirs(d); G.write(d, G.pilot()); say(c.imports(d + '\\all.LST')); return saved(c, 'filled')
def p_moves(c):
    """delete, copy, cut, paste, insert, move up and down in the lists, by the keys of their own menu"""
    p = start_filled(c)
    for node in ('Channel', 'Zone', 'Scan List', 'Contact/Talk Groups', 'Radio ID List', 'Roaming Channel', 'FM', 'AM Air', 'Prefabricated SMS', 'Digital Contact List 1', 'Analog Address Book', 'Receive Group Call List', 'AES Encryption Code'):
        c.node(node); time.sleep(0.5); n = node.split('/')[0]; c.keep(f'{n}-0')
        for name, row, keys in (('down', 1, ('ctrl', 'd')), ('up', 2, ('ctrl', 'u')), ('copy', 1, ('ctrl', 'c')), ('paste', 6, ('ctrl', 'v')), ('insert', 2, ('ctrl', 'i')), ('cut', 1, ('ctrl', 'x')), ('delete', 2, ('delete',))): say(node, name, c.edit(row, *keys)); c.keep(f'{n}-{name}')
        saved(c, f'moved-{n}'.replace(' ', '-')); c.load(p)
    exported(c, 'end')
def p_filled(c):
    """windows whose choices depend on other lists or settings, on a filled codeplug"""
    start_filled(c)
    for name in ('zone', 'scan', 'channel', 'friend', 'roamzone', 'gpsroam', 'arc4', 'code', 'aes', 'group', 'contact', 'digital', 'am', 'fm', 'roamch', 'offset'):
        w = c.open(name); c.keep(name); fs = F.fields(c.picture(w)); say(name, fs)
        for n, f in enumerate(fs):
            if f[0] == 'combo':
                try: drop(c, w, *f[5], f'{name}-{n:02}'); C.press('esc'); time.sleep(0.1)
                except C.Stop as e: say(name, n, e)
        c.shut()
    w = c.open('optional')
    for tab in ('Work Mode', 'Other', 'Power-on', 'Auto repeater', 'AM/FM', 'GPS/Ranging'):
        c.tab(w, tab); c.keep(tab.replace('/', '-'))
        for label, f in c.labels(w, tab).items():
            if f[0] == 'combo' and label not in C.importlib.import_module('anytone-rdt-d578uv-choices').CHOICES.get(tab, {}): drop(c, w, *f[5], f'{tab}-{label}'.replace('/', '-').replace(' ', '-')); C.press('esc'); time.sleep(0.1)
def p_bands(c, model):
    """model and band: every choice, what changes in the window, and whether the file changes and keeps it"""
    c.options(L.ALL); p0 = saved(c, 'start'); c.menu(11); w = c.popup(); fs = [f for f in F.fields(c.picture(w)) if f[0] == 'combo']; say(fs); c.choose(w, fs[0], int(model), 2); C.press('tab'); time.sleep(0.3); say(c.said()); rows = c.walk(w, fs[1]); say('bands', len(rows)); open(f'{c.out}/bands.png', 'wb').write(L.sheet(rows)); n = len(rows)
    c.shut()
    for i in range(n):
        c.menu(11); w = c.popup(); c.choose(w, fs[0], int(model), 2); C.press('tab'); time.sleep(0.2); c.choose(w, fs[1], i, n); C.press('tab'); time.sleep(0.3); c.keep(f'band-{i}'); c.button(w, 'OK'); time.sleep(0.8); c.keep(f'band-{i}-ok')
        for _ in range(4):
            b = c.asked()
            if not b: break
            say(i, 'box', [W.text(h) for h in W.kids(b)]); yes = next((h for h in W.kids(b) if W.cls(h) == 'Button' and W.text(h).replace('&', '') in ('Yes', 'OK')), None); W.post(yes, 0xF5); time.sleep(0.8)
        time.sleep(0.5); say(i, 'title', W.text(c.main), 'alive', c.alive()); c.keep(f'band-{i}-after'); p = saved(c, f'band-{i}')
        if i % 4 == 1: c.load(p0); say('back', W.text(c.main)); c.load(p); say('again', W.text(c.main)); saved(c, f'band-{i}-again')
def lists(c, w, name, prefix, skip=()):
    """a picture of every opened list of a window, and all choices of the lists with more than 8 lines"""
    for label, f in c.labels(w, name).items():
        if f[0] != 'combo' or label in skip: continue
        t = f'{prefix}-{label}'.replace('/', '-').replace(' ', '-'); q = drop(c, w, *f[5], t); C.press('esc'); time.sleep(0.15)
        if q and W.rect(q[-1])[3] - W.rect(q[-1])[1] >= 130:
            rows = c.walk(w, f); open(f'{c.out}/{t}-all.png', 'wb').write(L.sheet(rows)); say(t, len(rows), 'choices')
def tones_down(c, w, label, first):
    """every choice of a tone list, from this one on, downwards"""
    c.put(w, 'channel', label, first); f = c.field(w, 'channel', label); c.focus(w, f); time.sleep(0.1); C.press('esc'); now = c.crop(w, f); rows = [now]
    while len(rows) < 1200:
        C.press('down'); n = c.settle(w, f, now, 0.4)
        if F.alike(n, now): break
        rows.append(n); now = n
    return rows
def p_analog(c):
    """the analog half of the channel window, on a filled codeplug"""
    start_filled(c); w = c.open('channel', 2); c.put(w, 'channel', 'Channel Type', 'A-Analog')
    for t, first in (('CTCSS', '62.5'), ('DCS', 'D000N')):
        c.put(w, 'channel', 'CTCSS/DCS Decode', t); rows = tones_down(c, w, 'Decode Tone', first); open(f'{c.out}/decode-{t}.png', 'wb').write(L.sheet(rows)); say('decode', t, len(rows)); c.keep('decode-' + t)
    c.shut(); w = c.open('channel', 2); fs = c.labels(w, 'channel')
    for label in ('Squelch Mode', 'Optional Signal', 'PTT ID', 'Scrambler Set', 'Channel Type'):
        for v in ([5, 16] if label == 'Scrambler Set' else range(4)):
            try:
                f = c.field(w, 'channel', label)
                if label == 'Scrambler Set': rows = c.walk(w, f); open(f'{c.out}/scrambler.png', 'wb').write(L.sheet(rows)); say('scrambler', len(rows)); c.choose(w, f, min(v, len(rows) - 1), len(rows))
                else: q = drop(c, w, *f[5], 'x'); n = (W.rect(q[-1])[3] - W.rect(q[-1])[1] - 2) // 16; C.press('esc'); time.sleep(0.1); c.pick(w, c.field(w, 'channel', label), v, n)
                C.press('tab'); time.sleep(0.2); c.keep(f'{label.replace(" ", "-")}-{v}'); say(label, v, 'now greyed', [k for k, x in c.labels(w, 'channel').items() if x[0] == 'off'], c.said())
            except C.Stop as e: say(label, v, e); C.press('esc'); break
    c.shut(); w = c.open('channel', 2); c.put(w, 'channel', 'Optional Signal', '5Tone'); lists(c, w, 'channel', 'five', ('Channel Type', 'CTCSS/DCS Decode', 'CTCSS/DCS Encode', 'Decode Tone', 'Encode Tone'))
    for label, v in (('Decode Tone', '100.0'), ('Encode Tone', 'D131I'), ('Custom CTCSS', '123.4'), ('Compander', True), ('Reverse', True)): say(label, c.put(w, 'channel', label, v))
    c.keep('last'); say('ok says', c.ok(w)); saved(c, 'analog'); exported(c, 'analog-export'); w = c.open('channel', 2); c.keep('last-again')
def p_window2(c):
    """lists and tables that the import didn't take, by window; then how the CPS exports them"""
    start_filled(c); exported(c, 'before'); w = c.open('scan'); c.put(w, 'scan', 'Priority Channel Select', K.CHOICES['scan']['Priority Channel Select'][3]); c.put(w, 'scan', 'Priority Channel 1', (2, 4)); c.put(w, 'scan', 'Priority Channel 2', (3, 4))
    for label, v in (('Look Back Time A[s]', '2.2'), ('Look Back Time B[s]', '3.3'), ('Dropout Delay Time[s]', '0.7'), ('Dwell Time[s]', '4.9'), ('Digi Group Hold Times', '30min'), ('Digi Pri Hold Times', '4s'), ('Revert Channel', 'Last Used')): c.put(w, 'scan', label, v)
    c.keep('scan'); say('scan', c.ok(w))
    for name in ('aes', 'arc4'):
        key = {'aes': 'Encryption Key', 'arc4': 'Encryption ID'}[name]; number = {'aes': 'Encryption Id', 'arc4': 'No.'}[name]
        for row, n in ((1, '5'), (2, '255'), (3, '256'), (4, '999')):
            w = c.open(name, row); out = [c.put(w, name, number, n)]
            for t in ('XYZ-123', '12AB', '0123456789ABCDEF' * 5):
                out.append(c.put(w, name, key, t)); c.focus(w, c.field(w, name, key)); out.append((t, L.copied())); C.press('tab'); time.sleep(0.1); out.append(c.said())
            c.keep(f'{name}-{row}'); say(name, row, n, out, 'ok says', c.ok(w))
        c.keep(f'{name}-list')
    w = c.open('offset'); c.focus(w, F.fields(c.picture(w))[0]); C.press('ctrl', 'a'); C.type_text('7.60000'); C.press('tab'); say('offset', c.ok(w)); w = c.open('offset', 2); c.focus(w, F.fields(c.picture(w))[0]); C.press('ctrl', 'a'); C.type_text('0.6'); C.press('tab'); say('offset', c.ok(w))
    w = c.open('zone'); c.put(w, 'zone', 'B Channel', (1, 2)); say('zone', c.ok(w)); w = c.open('contact', 3); c.keep('contact-3'); c.shut(); w = c.open('group')
    c.button(w, '>>'); c.keep('group'); say('group', c.ok(w)); saved(c, 'windows'); exported(c, 'windows')
def p_hotkey(c):
    """the tables of the Hot Key window, of 2Tone Decode and of the power-on text: what a click on a cell opens"""
    start_filled(c); w = c.open('hotkey')
    def cell(name, x, y, double=False):
        c.at(w, x, y); time.sleep(0.1); c.at(w, x, y, double=True); time.sleep(0.4); W.shot(f'{c.out}/{name}.png'); f = [f for f in F.fields(c.picture(w)) if f[0] == 'combo']; say(name, 'lists', f)
        if f:
            q = drop(c, w, *f[0][5], name + '-list'); C.press('esc'); time.sleep(0.1)
            if q:
                rows = c.walk(w, f[0]); say(name, len(rows), 'choices'); open(f'{c.out}/{name}-all.png', 'wb').write(L.sheet(rows)); C.press('tab'); time.sleep(0.2)
    cell('quick-type', 98, 103); cell('quick-id', 174, 103); c.keep('quick')
    c.at(w, 401, 43); time.sleep(0.3); c.at(w, 200, 103); C.type_text('A' * 50); time.sleep(0.2); C.press('tab'); c.keep('state'); say(c.said()); c.at(w, 661, 43); time.sleep(0.3)
    for i, x in enumerate((118, 194, 270, 345, 420, 495, 640)): cell(f'key-{i}', x, 103)
    c.keep('keys'); cell('mode-call', 118, 122)
    for i, x in enumerate((194, 270, 345, 420, 495, 640)): cell(f'call-{i}', x, 122)
    c.keep('keys-end'); c.at(w, 118, 122, double=True); time.sleep(0.2); C.press('down'); time.sleep(0.3); c.keep('keys-down'); C.type_text('C'); time.sleep(0.3); c.keep('keys-typed'); say(c.ok(w)); w = c.open('2tone'); c.at(w, 320, 44); time.sleep(0.3); c.keep('decode')
    for i, x in enumerate((97, 180, 295, 480)): cell(f'decode-{i}', x, 103); C.press('ctrl', 'a'); C.type_text(('700.5', '1000.0', 'x', 'DEC A')[i]); time.sleep(0.2)
    C.press('tab'); c.keep('decode-typed'); say(c.said(), c.ok(w)); w = c.open('2tone'); c.at(w, 320, 44); time.sleep(0.3); c.keep('decode-again'); c.shut(); w = c.open('optional'); c.tab(w, 'Power-on')
    f = c.labels(w, 'Power-on')['Power-on Interface']; c.choose(w, f, 1, 3); c.at(w, 331, 163); [(C.type_text(x), time.sleep(0.25)) for x in 'PILOT TEXT LONG']; c.keep('power'); c.at(w, 331, 180); [(C.type_text(x), time.sleep(0.25)) for x in 'SECOND']; c.keep('power-2'); c.shut(); saved(c, 'hotkey'); exported(c, 'hotkey')
def p_modelkept(c):
    """whether the CPS keeps the model D578UVII, in the window and in the file"""
    c.options(L.ALL); c.menu(11); w = c.popup(); fs = [f for f in F.fields(c.picture(w)) if f[0] == 'combo']; c.choose(w, fs[0], 1, 2); C.press('tab'); c.choose(w, fs[1], 6, 14); C.press('tab'); c.button(w, 'OK'); c.box('Frequency data will be cleared.', 'OK'); time.sleep(0.6); say(c.said()); p = saved(c, 'model-ii')
    c.menu(11); c.popup(); c.keep('model-after-ok'); c.shut(); c.restart(); c.menu(11); c.popup(); c.keep('model-new-start'); c.shut(); c.load(p); c.menu(11); c.popup(); c.keep('model-opened'); c.shut(); w = c.open('device'); c.keep('device'); fs = F.fields(c.picture(w)); say('device', fs)
    c.shut(); w = c.open('optional'); c.tab(w, 'Other'); c.put(w, 'Other', 'Encryption Type', 'Common'); say(c.ok(w)); w = c.open('channel'); c.keep('common-encryption'); lists(c, w, 'channel', 'common', ('CTCSS/DCS Decode', 'CTCSS/DCS Encode')); c.shut()
DEPENDS = [('optional', 'Work Mode', [[('Display mode', 'Frequency')], [('Choose Working Mode', 'Professional mode')]], 1), ('optional', 'AM/FM', [[('AM/FM Function', 'FM')], [('AM/FM Function', 'AM(A)')], [('AM/FM Function', 'AM(B)')]], 1), ('optional', 'Power Save', [[('Auto Shutdown', '30m')]], 1),
    ('optional', 'Power-on', [[('Default Startup Channel', 'On')]], 1), ('optional', 'GPS/Ranging', [[('GPS', 'On')], [('Get GPS Positioning', 'On')]], 1), ('optional', 'Auto repeater', [[('Auto Repeater A', 'Positive')]], 1), ('optional', 'Other', [[]], 1),
    ('alarm', '', [[]] + [[('Analog Emergency Alarm', v)] for v in K.CHOICES['alarm']['Analog Emergency Alarm']] + [[('Digital Emergency ENI Send Select', 'Assigned Channel'), ('Analog Emergency ENI Send Select', 'Assigned Channel')], [('Digital Emergency ENI Send Select', 'Selected Channel'), ('Analog Emergency ENI Send Select', 'Selected Channel')]], 1),
    ('5tone', '', [[]] + [[('Information Function Option', v)] for v in ('Call All', 'Msg Group')] + [[('Stop Code', 'B')]], 1), ('channel', '', [[], [('APRS Report Type', 'Analog')], [('APRS Report Type', 'Digital')], [('Extend Encryption Type', 'ARC4')], [('Channel Type', 'A+D TX A')], [('Channel Type', 'D+A TX D')]], 1),
    ('channel', '', [[('Channel Type', 'A-Analog')], [('Optional Signal', 'DTMF')], [('Optional Signal', '2Tone')], [('Optional Signal', '5Tone')], [('APRS Report Type', 'Analog')]], 2), ('scan', '', [[('Priority Channel Select', v)] for v in K.CHOICES['scan']['Priority Channel Select']], 1), ('zone', '', [[]], 1), ('gpsroam', '', [[]], 1), ('dtmf', '', [[]], 1), ('aprs', '', [[]], 1)]
def p_depends(c, k):
    """lists that depend on other settings: which are greyed out when, and their choices"""
    start_filled(c)
    for window, tab, settings, row in DEPENDS[int(k)::4]:
        w = c.open(window, row); name = tab or window; seen = set()
        if tab: c.tab(w, tab)
        for n, group in enumerate(settings):
            for label, v in group:
                said = c.put(w, name, label, v)
                if said: say(name, label, v, 'says', said)
            time.sleep(0.2); fs = c.labels(w, name); c.keep(f'{name}-{row}-{n}'.replace('/', '-')); off = {t for t, f in fs.items() if f[0] == 'off'}; say(name, row, group, 'greyed:', sorted(off), 'ticks and texts greyed: see the picture'); known = K.CHOICES.get(name, {})
            for label, f in fs.items():
                if f[0] == 'combo' and not isinstance(known.get(label), list) and label not in seen:
                    seen.add(label); t = f'{name}-{row}-{n}-{label}'.replace('/', '-').replace(' ', '-'); q = drop(c, w, *f[5], t); C.press('esc'); time.sleep(0.15)
                    if q and W.rect(q[-1])[3] - W.rect(q[-1])[1] >= 130 and label not in T.EDITABLE: rows = c.walk(w, f); open(f'{c.out}/{t}-all.png', 'wb').write(L.sheet(rows)); say(t, len(rows), 'choices')
        c.shut()
def p_tones(c):
    """every choice of the two tone lists: up to the first, then down to the last"""
    start_filled(c); w = c.open('channel', 2)
    for label in ('Decode Tone', 'Encode Tone'):
        f = c.field(w, 'channel', label)
        if not f: say(label, 'is not there'); continue
        c.seek(w, f, 0); now = c.crop(w, f); rows = [now]
        while len(rows) < 1300:
            C.press('down'); n = c.settle(w, f, now, 0.4)
            if F.alike(n, now): break
            rows.append(n); now = n
        open(f'{c.out}/{label}.png', 'wb').write(L.sheet(rows)); say(label, len(rows)); c.shut(); w = c.open('channel', 2)
def tried(c, name, f):
    """one step of a pilot: a failure is written down and the next step follows"""
    try: r = f(); say(name, 'done', r if r is not None else ''); return r
    except C.Terms: raise
    except Exception as e:
        say(name, 'FAILED', type(e).__name__, ascii(str(e))); W.shot(f'{c.out}/failed-{name}.png')
        if not c.alive() or not c.shut(): say('new start'); c.restart(L.ALL)
def filled_in(c, name, row, *values):
    """a window with these values, and what the CPS says"""
    w = c.open(name, row); said = []
    for label, v in values: said += c.put(w, name, label, v)
    c.keep(f'{name}-{row}'); return said + c.ok(w)
def p_codes(c):
    """encryption codes, offsets, receive groups and scan lists by window, their export, and whether the CPS takes its own export back"""
    start_filled(c)
    for name, number, key, long in (('aes', 'Encryption Id', 'Encryption Key', 64), ('arc4', 'No.', 'Encryption ID', 10)):
        for row, n, t in ((1, None, '0123456789ABCDEF' * 4), (2, '7', 'FEDCBA9876543210' * 4), (3, '255', '12AB'), (4, '7', 'A' * 64)): tried(c, f'{name}-{row}', lambda: filled_in(c, name, row, *([(number, n)] if n else []), (key, t[:long])))
        c.keep(f'{name}-list')
    for row, v in ((1, '7.60000'), (2, '0.60000'), (3, '1.23456')): tried(c, f'offset-{row}', lambda: filled_in(c, 'offset', row, ('Offset Frequency[MHz]', v)))
    tried(c, 'zone', lambda: filled_in(c, 'zone', 1, ('B Channel', (1, 2))))
    tried(c, 'scan', lambda: filled_in(c, 'scan', 1, ('Priority Channel Select', K.CHOICES['scan']['Priority Channel Select'][3]), ('Priority Channel 1', (2, 4)), ('Priority Channel 2', (3, 4)), ('Revert Channel', 'Last Used'), ('Dwell Time[s]', '4.9')))
    tried(c, 'code', lambda: filled_in(c, 'code', 1, ('Encryption Id', 'BEEF'), ('Encryption Key', 'C0DE')))
    def group(): w = c.open('group'); c.keep('group-before'); c.button(w, '>>'); c.keep('group'); return c.ok(w)
    tried(c, 'group', group); p = saved(c, 'codes'); exported(c, 'codes'); c.load(p); exported(c, 'codes-opened'); G = importlib.import_module('anytone-rdt-d578uv-lists')
    c.menu(2); c.box('All data will be reset', 'OK'); time.sleep(0.5); tried(c, 'own export', lambda: c.imports(f'{D}\\codes\\all.LST')); saved(c, 'own'); exported(c, 'own')
    for x in G.compare(f'{D}\\codes', f'{D}\\own'): say(ascii(x))
def p_cells2(c):
    """the Hot Key table with a key that calls, and quick calls"""
    start_filled(c); w = [c.open('hotkey')]
    def opens(name, x, y):
        c.at(w[0], x, y); time.sleep(0.1); c.at(w[0], x, y, double=True); time.sleep(0.4); q = c.list(); W.shot(f'{c.out}/{name}.png'); r = W.rect(q) if q else None; C.press('esc') if q else None; time.sleep(0.15); return r and (r[3] - r[1] - 2) / 16
    def again(tab=None): w[0] = c.open('hotkey'); c.at(w[0], *tab) if tab else None; time.sleep(0.3)
    for i in range(3): tried(c, f'quick-type-{i}', lambda: c.cell(w[0], 98, 103, (i, 3))) if i else None; tried(c, f'quick-id-{i}', lambda: opens(f'quick-id-{i}', 174, 103)); again() if not c.windows() else None
    if not c.windows(): again()
    c.at(w[0], 661, 43); time.sleep(0.3); tried(c, 'mode', lambda: c.cell(w[0], 118, 103, (0, 2)))
    for k in range(3):
        if not c.windows(): again((661, 43)); c.cell(w[0], 118, 103, (0, 2))
        tried(c, f'type-{k}', lambda: c.cell(w[0], 270, 103, (k, 3))); c.keep(f'type-{k}')
        for i, x in enumerate((345, 420, 495, 640)): tried(c, f'type-{k}-cell-{i}', lambda: opens(f'type-{k}-cell-{i}', x, 103))
    if not c.windows(): again((661, 43))
    c.keep('end'); say(c.ok(w[0])); saved(c, 'cells2'); exported(c, 'cells2')
LONG = [('alarm', 1, [], 'Analog Alarm Time[s]'), ('alarm', 1, [('Analog Emergency Alarm', 'Both')], 'Analog Duration of TX[s]'), ('alarm', 1, [('Analog Emergency Alarm', 'Both')], 'Analog Duration of RX[s]'), ('alarm', 1, [('Analog Emergency Alarm', 'Both'), ('Analog ENI Type Select', 'DTMF')], 'Analog Emergency ID'), ('5tone', 1, [('Stop Code', 'B')], 'Stop Time Length[ms]'),
    ('channel', 2, [('Scrambler Set', 'customize')], 'Custom Scrambler'), ('channel', 2, [('Optional Signal', '2Tone')], '2TONE Decode'), ('channel', 2, [('Optional Signal', 'DTMF')], 'Squelch Mode'), ('channel', 1, [], 'AES Digital Encryption'), ('channel', 1, [('Extend Encryption Type', 'ARC4')], 'ARC4 Encryption Code'), ('channel', 1, [], 'Digital Encryption')]
def p_long(c):
    """the choices of the lists that weren't counted yet; with keys, offsets and the Common encryption type set"""
    start_filled(c)
    for name, key, t in (('aes', 'Encryption Key', '0123456789ABCDEF' * 4), ('arc4', 'Encryption ID', '0123456789'), ('offset', 'Offset Frequency[MHz]', '0.60000')): tried(c, name, lambda: filled_in(c, name, 1, (key, t)))
    def one_list(name, row, before, label):
        w = c.open(name, row)
        for a, v in before: c.put(w, name, a, v)
        f = c.field(w, name, label); t = f'{name}-{label}'.replace('/', '-').replace(' ', '-'); drop(c, w, *f[5], t); C.press('esc'); time.sleep(0.15); rows = c.walk(w, f); open(f'{c.out}/{t}-all.png', 'wb').write(L.sheet(rows)); c.shut(); return len(rows)
    for x in LONG: tried(c, f'{x[0]}-{x[3]}'.replace(' ', '-'), lambda: one_list(*x))
    def repeater():
        w = c.open('optional'); c.tab(w, 'Auto repeater')
        for label in ('Auto Repeater(UHF)', 'Auto Repeater(VHF)'): f = c.field(w, 'Auto repeater', label); drop(c, w, *f[5], label); C.press('esc'); say(label, len(c.walk(w, f)))
        c.shut()
    def common(): w = c.open('optional'); c.tab(w, 'Other'); c.put(w, 'Other', 'Encryption Type', 'Common'); return c.ok(w)
    tried(c, 'repeater', repeater); tried(c, 'common', common); tried(c, 'channel-Digital-Encryption-common', lambda: one_list('channel', 1, [], 'Digital Encryption'))
def counted(kind, n):
    """n made up lines of a list, more than the CPS may hold"""
    G = importlib.import_module('anytone-rdt-d578uv-lists'); i = range(1, n + 1); f = lambda k: f'{400 + k % 6400 / 80:.5f}'
    lines = {'Channel': lambda k: G.channel(k, f'CH {k}', f(k), f(k)), 'RadioIDList': lambda k: [k, 1000000 + k, f'ID {k}', ''], 'ContactTalkGroups': lambda k: [k, k, f'TG {k}', 'Group Call', 'None'], 'AnalogAddressBook': lambda k: [k, 5000 + k, f'BOOK {k}'], 'PrefabricatedSMS': lambda k: [k, f'Message {k}'], 'FM': lambda k: [k, f'{88 + k % 400 / 20:.3f}', 'Add'],
        '5ToneEncode': lambda k: [k, 10000 + k, 'ZVEI1', '70', f'F{k}'], '2ToneEncode': lambda k: [k, f'{600 + k}.0', '700.0', f'T{k}'], 'DTMFEncode': lambda k: [k, 100 + k], 'HotKey_State': lambda k: [k, f'STATE {k}'], 'DigitalContactList': lambda k: [k, 2000000 + k, f'ZZ0ZZ{k % 10}', f'PERSON {k}', 'Nowhere', 'NoState', 'NoLand', '', 'Private Call', 'None'],
        'RoamingChannel': lambda k: [k, f(k), f(k), '1', 'Slot1', f'ROAM {k}'], 'AMAir': lambda k: [k, f'{118 + k % 700 / 40:.4f}', '1', f'AIR {k}']}
    return [list(map(str, lines[kind](k))) for k in i]
MANY = [('Channel', 4001), ('ContactTalkGroups', 10001), ('DigitalContactList', 20001), ('RadioIDList', 260), ('AnalogAddressBook', 300), ('PrefabricatedSMS', 110), ('FM', 110), ('5ToneEncode', 110), ('2ToneEncode', 30), ('DTMFEncode', 20), ('HotKey_State', 40), ('RoamingChannel', 260), ('AMAir', 260)]
def p_many(c, *which):
    """more records than a list may hold, by import: how many the CPS keeps, and how long it takes"""
    G = importlib.import_module('anytone-rdt-d578uv-lists'); c.options(L.ALL)
    for j in map(int, which):
        kind, n = MANY[j]
        def one_kind():
            d = f'{D}\\many{j}'; os.makedirs(d); G.write(d, {kind: counted(kind, n)}); t = time.time(); said = c.imports(d + '\\all.LST', 900); a = time.time(); saved(c, f'many-{kind}'); b = time.time(); c.exports(f'{D}\\many{j}-out'); rows = G.read(f'{D}\\many{j}-out\\{kind}.CSV')
            say(kind, 'written', n, 'exported', len(rows) - 1, 'last', ascii(rows[-1][:4]), 'said', said[:2], len(said), 'seconds', round(a - t), round(b - a), round(time.time() - b)); return len(G.compare(d, f'{D}\\many{j}-out'))
        tried(c, f'many-{kind}', one_kind); c.menu(2); c.box('All data will be reset', 'OK'); time.sleep(0.5)
def p_cross(c, first, other):
    """codeplugs of one build, opened, saved and exported by another build in the same job"""
    import json, shutil, subprocess
    here = os.path.dirname(os.path.abspath(__file__)); start_filled(c); a = saved(c, 'main-filled'); exported(c, 'main-filled'); c.menu(2); c.box('All data will be reset', 'OK'); time.sleep(0.5); saved(c, 'new-after-filled'); c.restart(L.ALL); b = saved(c, 'main-new'); c.close()
    folder = os.path.dirname(c.exe); subprocess.run([folder + '\\unins000.exe', '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART']); say('uninstalled', C.until(lambda: not os.path.exists(c.exe), 90, 0.5)); time.sleep(3); shutil.rmtree('C:\\Anytone', ignore_errors=True)
    r = subprocess.run(['powershell', '-NoProfile', '-File', here + '\\anytone-rdt-d578uv-fetch.ps1', '-Build', other, '-Work', D + '\\get-other', '-Out', f'{c.out}\\other'], capture_output=True, text=True); say('install', r.returncode, ascii(r.stdout[-300:]), ascii(r.stderr[-300:]))
    m = json.load(open(f'{c.out}\\other\\machine.json', encoding='utf-8-sig')); say(m['build'], m['program'], m['program_sha256']); c.exe = m['program']; c.start(); c.options(L.ALL); saved(c, 'other-new'); start_filled(c, 'in-other'); saved(c, 'other-filled'); exported(c, 'other-filled')
    for name, p in (('filled', a), ('new', b)): tried(c, f'open-{name}', lambda: (c.load(p), c.keep(f'opened-{name}'), saved(c, f'other-again-{name}'), exported(c, f'other-again-{name}'))[-1]); say(name, 'opened file unchanged', L.digest(p))
    for w in ('channel', 'optional', 'aprs'): tried(c, f'window-{w}', lambda: (c.labels(c.open(w), 'GPS/Ranging' if w == 'optional' else w), c.keep('window-' + w), c.shut())[1])
WATCH = ['single-channel-Decode_Tone-a', 'single-channel-Decode_Tone-b', 'single-channel-Encode_Tone-a', 'single-channel-Encode_Tone-b', 'single-gpsroam-Latitude_Degree-a', 'single-gpsroam-Latitude_Degree-b', 'single-gpsroam-Longtitude_Degree-a', 'single-gpsroam-Longtitude_Degree-b', 'single-gpsroam-Latitude_Minute-a', 'single-gpsroam-Latitude_Minute-b', 'single-gpsroam-North_or_South-a', 'single-gpsroam-North_or_South-b',
    'single-gpsdeg-Latitude_Degree-a', 'single-gpsdeg-Latitude_Degree-b', 'single-gpsdeg-Longtitude_Degree-a', 'single-gpsdeg-Longtitude_Degree-b', 'single-gpsdeg-North_or_South-a', 'single-gpsdeg-North_or_South-b', 'single-gpsdeg-East_or_West-a', 'single-gpsdeg-East_or_West-b', 'number-gpsdeg-Latitude_Degree-low', 'number-gpsdeg-Latitude_Degree-high', 'number-gpsdeg-Longtitude_Degree-low', 'number-gpsdeg-Longtitude_Degree-high', 'edit-am-delete-1', 'edit-am-delete-2', 'edit-am-delete-3', 'sweep-windows-001', 'sweep-windows-002', 'sweep-windows-003', 'sweep-windows-047', 'sweep-windows-048', 'sweep-windows-049', 'sweep-windows-050', 'sweep-encryption-type-001', 'sweep-encryption-type-002', 'edit-am-cut-2', 'edit-am-delete-1-2', 'edit-am-delete-2-reopened']
def p_watch(c, part, few):
    """samples that failed before, or whose step was changed"""
    p_make(c, 'open', part, few, groups='ids=' + ','.join(WATCH))
def p_sweep(c, part):
    """the sweeps that set many lists at once, to see which choices the CPS doesn't let through"""
    S = importlib.import_module('anytone-rdt-d578uv-samples'); ids = [x['id'] for x in S.samples('open')]; tabs = [i for i in ids if i.startswith(('sweep-tabs', 'sweep-windows', 'sweep-keys'))]; needed = [i for i in ids if i.startswith('sweep-needed')]
    p_make(c, 'open', part, 'all', groups='ids=' + ','.join(needed[::3] + tabs[-10:] + [i for i in ids if i.startswith(('sweep-longest', 'sweep-pause'))][::40]))
def p_make(c, what, part, few, then='none', groups='all'):
    """some samples with the sample maker itself. The files are deleted, the records, exports and pictures are kept"""
    import shutil, subprocess
    c.close(); here = os.path.dirname(os.path.abspath(__file__)); out = D + '\\make'; r = subprocess.run([sys.executable, '-I', here + '\\anytone-rdt-d578uv-make.py', sys.argv[1], f'{c.out}\\machine.json', out, what, groups, part.replace('of', '/'), 'forward', few, then], capture_output=True, text=True, errors='replace', env={**os.environ, 'MINUTES': '44' if what not in ('longtry', 'thirdtry') else '140'}); say(ascii(r.stdout).replace('\\n', '\n')); say(ascii(r.stderr[-1500:]))
    for d in ('records', 'pictures', 'table', 'failed', 'notes'):
        if os.path.isdir(f'{out}\\{d}'): shutil.copytree(f'{out}\\{d}', f'{c.out}/{d}', dirs_exist_ok=True)
    for d, _, fs in os.walk(out + '\\exports') if not os.path.basename(d).startswith('longtry') and 'long' not in groups else ():                # as text only, or they aren't passed on
        to = f'{c.out}/exports/{os.path.basename(d)}'; os.makedirs(to, exist_ok=True); [L.export(f'{d}\\{f}', f'{to}/{f}.txt') for f in sorted(fs)]
    if r.returncode: raise C.Stop('the sample maker ended with an error')
    c.start()
def p_left(c, twice, *names):
    """whether something of a sample is still there in the next one: pairs of samples, made one after the other, with one new start of the CPS between them or with two"""
    M = importlib.import_module('anytone-rdt-d578uv-make'); P = M.importlib.import_module('anytone-rdt-d578uv-samples'); xs = {x['id']: x for x in P.samples('open')}; c.close(); m = M.Maker(sys.argv[1], D + '\\left'); m.twice = twice == 'two'
    n = 0; f = 'single-5tone-'; pairs = {'single': [(f + a, f + b) for a, b in (('BOT_Encode_ID-a', 'Stop_Code-b'), ('BOT_Standard-a', 'First_Tone_Length_After_Stop_ms-b'), ('BOT_Time_Of_Tone_ms-a', 'Side_Tone-b'), ('BOT_Standard-b', 'Side_Tone-a'), ('BOT_Encode_ID-b', 'Auto_Reset_Time_s-b'), ('EOT_Standard-b', 'EOT_Encode_ID-a'), ('EOT_Encode_ID-b', 'Stop_Time_Length_ms-b'))], 'sweep': [('sweep-long-020', 'sweep-long-060')], 'apart': [('single-channel-Channel_Name-b', 'sweep-long-060')],
             'default': [('single-channel-Channel_Name-b', 'program-new-after-new'), ('program-default-channel-filled', 'program-new-after-new')]}
    def folder(k):
        m.out = f'{D}\\left\\{k}'                             # a folder of its own for each sample: the CPS holds on to the last one, so it can't be deleted
        for d in ('samples', 'exports', 'pictures', 'records'): os.makedirs(f'{m.out}\\{d}')
    folder(n); m.start()
    for a, b in pairs[names[0]]:
        for i in (a, b):
            n += 1; folder(n)
            for base in ('new', 'filled'): m.base(base, P.BASES[base])
            r = m.sample(xs[i], P.BASES[xs[i]['base']]); say(i, r['sha256'], 'after', a if i == b else 'another pair', r['seconds'], 'saved again', r['saved_again_same'])
    m.c.close(); c.start()
def p_menus(c, k):
    """what the right click offers in every list, and whether Insert after Copy, Move Up, Move Down and Delete do something there, by their keys and by the menu itself. The filled baseline is opened anew each time"""
    M = importlib.import_module('anytone-rdt-d578uv-make'); P = importlib.import_module('anytone-rdt-d578uv-samples'); c.close(); m = M.Maker(sys.argv[1], D + '\\menus'); os.makedirs(m.out + '\\pictures'); m.start()
    for b in ('new', 'filled'): m.base(b, P.BASES[b])
    def opened(node, row):
        """the menu of a line, as (text, whether it is grey), without the separators"""
        c = m.c; c.node(node); time.sleep(0.3); c.line(row, double=False); time.sleep(0.2); x, y, _, _ = W.rect(c.grid); c.mouse(x + 300, y + 25 + 20 * row, right=True); q = C.until(lambda: next((h for h in W.top(c.pid) if W.cls(h) == '#32768'), None), 3)
        if not q: return []
        h = W.send(q, 0x1E1); out = []
        for i in range(C.U.GetMenuItemCount(h)):
            b = C.W.ctypes.create_unicode_buffer(300); C.U.GetMenuStringW(h, i, b, 300, 0x400); s = C.U.GetMenuState(h, i, 0x400)
            if not s & 0x800: out.append((b.value.replace('&', '').split('\t')[0], bool(s & 3)))
        return out
    def by_menu(node, row, name):
        xs = opened(node, row); i = next((i for i, (t, grey) in enumerate(xs) if t.startswith(name) and not grey), None)
        if i is None: C.press('esc'); time.sleep(0.2); C.press('esc'); return 'not offered'
        for _ in range(i + 1): C.press('down'); time.sleep(0.05)
        W.shot(f'{c.out}/{node.replace("/", "-")}-{name[:9].strip()}.png'); C.press('enter'); time.sleep(0.5); return m.c.said()
    def go(name, f):
        try: f()
        except C.Terms: raise
        except Exception as e: say(name, 'FAILED', type(e).__name__, ascii(str(e))); W.shot(f'{c.out}/failed-{name}.png'); m.start()
    def tells(name, what, f):
        path, base, _ = m.bases['filled']; m.clean(path, base); said = f(); p = f'{D}\\menus\\x.rdt'; m.c.save(p); say(name, what, 'like the baseline' if M.digest(p)['sha256'] == base['sha256'] else 'CHANGED', said or '')
    for name in ('channel', 'zone', 'scan', 'roamch', 'roamzone', 'am', 'fm', 'offset', 'radioid', 'contact', 'sms', 'group', 'code', 'aes', 'arc4', 'digital', 'book')[int(k)::6]:
        node = T.PLACES[name][0]; path, base, _ = m.bases['filled']; m.clean(path, base); say(name, 'offers', opened(node, 2)); W.shot(f'{c.out}/{name}-menu.png'); C.press('esc'); time.sleep(0.2)
        go(name + '-insert', lambda: tells(name, 'copy 1, insert at 2', lambda: [m.do_edit(node, 1, 'ctrl', 'c'), m.do_edit(node, 2, 'ctrl', 'i')])); W.shot(f'{c.out}/{name}-inserted.png')
        for row, what in ((3, 'Move Up'), (1, 'Move Down'), (1, 'Delete')): go(f'{name}-{what}', lambda: tells(name, f'{what} {row} by the menu', lambda: by_menu(node, row, what)))
        go(name + '-insert-menu', lambda: tells(name, 'copy 1, insert at 2 by the menu', lambda: [by_menu(node, 1, 'Copy'), by_menu(node, 2, 'Insert')]))
    m.c.close(); c.start()
def p_picker(c):
    """quick calls, and the window in which the contact of a hot key is chosen"""
    start_filled(c); w = c.open('hotkey'); c.at(w, 140, 43); time.sleep(0.3); c.keep('quick')
    def opens(name, x, y):
        c.at(w, x, y); time.sleep(0.1); c.at(w, x, y, double=True); time.sleep(0.4); q = c.list(); W.shot(f'{c.out}/{name}.png'); r = W.rect(q) if q else None; return r and (r[3] - r[1] - 2) / 16
    n = tried(c, 'quick-type', lambda: opens('quick-type', 98, 103)); C.press('esc')
    for i in range(int(n or 0)): tried(c, f'quick-{i}', lambda: c.cell(w, 98, 103, (i, int(n)))); tried(c, f'quick-id-{i}', lambda: opens(f'quick-id-{i}', 174, 103)); C.press('esc'); time.sleep(0.2)
    if not c.windows(): w = c.open('hotkey')
    c.at(w, 661, 43); time.sleep(0.3); c.cell(w, 118, 103, (0, 2)); c.cell(w, 270, 103, (2, 3)); c.at(w, 345, 103); time.sleep(0.1); c.at(w, 345, 103, double=True); q = c.popup(3, (w,)); c.keep('picker')
    if q: a, b, x, y = W.rect(q); say('picker', W.text(q), W.rect(q), [(W.cls(h), W.rect(h)) for h in W.kids(q)]); g = next(h for h in W.kids(q) if 'Grid' in W.cls(h)); gx, gy, _, _ = W.rect(g); c.mouse(gx + 680, gy + 9, double=True); time.sleep(0.6); c.keep('picked'); say('open', [W.text(h) for h in c.windows()])
    for i, x in enumerate((420, 495, 640)): tried(c, f'digital-{i}', lambda: opens(f'digital-{i}', x, 103)); C.press('esc'); time.sleep(0.2)
    c.keep('end'); say(c.ok(w)); p = saved(c, 'picker'); exported(c, 'picker'); c.load(p); w = c.open('hotkey'); c.keep('again'); c.at(w, 140, 43); c.keep('again-quick'); c.shut()
def p_aes(c):
    """AES keys and their numbers, and what is left of them after opening the file again"""
    start_filled(c)
    for row, n in ((1, '1'), (2, '2'), (3, '7'), (4, '8'), (5, '40'), (6, '255')): tried(c, f'aes-{row}', lambda: filled_in(c, 'aes', row, ('Encryption Id', n), ('Encryption Key', '0123456789ABCDEF' * 4)))
    c.node('AES Encryption Code'); c.keep('aes-list'); p = saved(c, 'aes'); exported(c, 'aes'); c.load(p); c.node('AES Encryption Code'); c.keep('aes-list-opened'); c.node('ARC4 Encryption Code'); c.keep('arc4-list-opened'); saved(c, 'aes-again')
def p_odd(c):
    """fields that came back otherwise: pictures before OK, after OK and after opening the file again"""
    c.options(L.ALL); w = c.open('dtmf'); c.put(w, 'dtmf', 'Auto Reset Time[s]', '250')
    for label, v in (('M1', '123A'), ('M2', '456B'), ('M16', '0'), ('DTMF Self ID', '321'), ('Remotely Kill', '3690'), ('PTT ID Pause Time[s]', K.CHOICES['dtmf']['PTT ID Pause Time[s]'][199])): tried(c, label.replace('/', '-'), lambda: c.put(w, 'dtmf', label, v)); c.keep('dtmf-' + label.split('[')[0].replace(' ', '-'))
    say('ok', c.ok(w)); w = c.open('dtmf'); c.keep('dtmf-again'); c.shut(); p = saved(c, 'odd-dtmf'); c.restart(); c.load(p); w = c.open('dtmf'); c.keep('dtmf-opened'); c.shut(); exported(c, 'odd-dtmf')
    start_filled(c); w = c.open('gpsroam'); tried(c, 'lat', lambda: c.put(w, 'gpsroam', 'Latitude Degree', '66')); c.keep('lat'); tried(c, 'long', lambda: c.put(w, 'gpsroam', 'Longtitude Degree', '164')); c.keep('long'); say('ok', c.ok(w)); w = c.open('gpsroam'); c.keep('lat-again'); c.shut(); saved(c, 'odd-gps'); exported(c, 'odd-gps')
def p_lat(c):
    """ways to give Latitude Degree of GPS Roaming a value that is kept, and which boxes can be read by the clipboard"""
    start_filled(c); minute = lambda w, v: c.put(w, 'gpsroam', 'Latitude Minute', v); degree = lambda w, v: c.put(w, 'gpsroam', 'Latitude Degree', v); deg = ('text', 277, 156, 133, 18, None); other = lambda w: (c.at(w, 298, 123), time.sleep(0.3)); first = lambda w: (c.at(w, 190, 123), time.sleep(0.3))
    def bare(w, i): c.choose(w, c.field(w, 'gpsroam', 'Latitude Degree'), i, 91)
    def typed(w, f, v): c.focus(w, f); c.clear(); C.type_text(v); C.press('tab'); time.sleep(0.2)
    def byclick(w): f = c.field(w, 'gpsroam', 'Latitude Degree'); c.at(w, *f[5]); q = C.until(c.list, 1.5); a, b, x, y = W.rect(q); n = round((y - b - 2) / 16); c.item(q, n - 1, n); C.press('tab'); time.sleep(0.2)
    ways = {'ok-at-once': lambda w: bare(w, 21), 'then-minute': lambda w: (degree(w, '22'), minute(w, '22.22')), 'by-click': byclick, 'other-tab': lambda w: (bare(w, 24), other(w), c.keep('other-after'), first(w)), 'then-side': lambda w: (bare(w, 25), c.put(w, 'gpsroam', 'North or South', 'S')),
            'decimal': lambda w: (other(w), typed(w, deg, '26.50000'), c.keep('decimal-typed'), first(w)), 'decimal-ok': lambda w: (other(w), typed(w, deg, '27.12345')), 'decimal-both': lambda w: (other(w), typed(w, deg, '28.65432'), typed(w, ('text', 277, 220, 133, 18, None), '120.98765')), 'then-radius': lambda w: (bare(w, 29), c.put(w, 'gpsroam', 'Radius', '2900')),
            'decimal-large': lambda w: (other(w), typed(w, deg, '91.5')), 'decimal-letters': lambda w: (other(w), typed(w, deg, 'AB')), 'then-long-minute': lambda w: (bare(w, 30), c.put(w, 'gpsroam', 'Longtitude Minute', '30.30'))}
    for i, (k, f) in enumerate(ways.items()):
        def go():
            w = c.open('gpsroam', 1 + i % 3); said = f(w); c.keep(f'lat-{k}'); r = c.ok(w); w = c.open('gpsroam', 1 + i % 3); c.keep(f'lat-{k}-again'); other(w); c.keep(f'lat-{k}-again-other'); c.shut(); saved(c, 'lat-' + k); exported(c, 'lat-' + k); return [i % 3 + 1, said, r]
        tried(c, k, go)
    w = c.open('channel', 2); c.put(w, 'channel', 'CTCSS/DCS Decode', 'DCS')
    for l in ('Decode Tone', 'Channel Type', 'Transmit Power', 'Correct Frequency[Hz]', 'Scan List'): tried(c, 'read ' + l, lambda: c.text_in(w, c.field(w, 'channel', l)))
    for v in ('D005N', 'D445I', 'D461N', 'D777I', 'D000N'): tried(c, 'tone ' + v, lambda: (c.put(w, 'channel', 'Decode Tone', v), c.text_in(w, c.field(w, 'channel', 'Decode Tone')))[1])
    c.keep('tone'); c.shut()
def p_name(c):
    """when the function name of a 5Tone information record can be typed"""
    c.options(L.ALL); options = K.CHOICES['5tone']['Information Function Option']
    for i, o in enumerate(options):
        def one():
            w = c.open('5tone'); c.put(w, '5tone', 'Information ID', '23456'); c.put(w, '5tone', 'Information Function Option', o); f = c.field(w, '5tone', 'Information Function Name'); say(o, f, 'grey', c.greyed(w, f)); c.focus(w, f); time.sleep(0.2); c.keep(f'name-{i}-focus')
            C.key_text('ADE'); time.sleep(0.2); c.keep(f'name-{i}-keys'); say('now', ascii(c.text_in(w, f))); c.focus(w, f); c.clear(); C.type_text('DEA'); time.sleep(0.2); say('now', ascii(c.text_in(w, f))); c.keep(f'name-{i}-typed'); c.put(w, '5tone', 'Information Function Name', 'ADE') if i % 2 or i == 4 else None; return c.ok(w)
        tried(c, f'name-{i}', one); w = c.open('5tone'); c.keep(f'name-{i}-again'); c.shut()
def p_book(c):
    """which numbers the address book takes by window"""
    c.options(L.ALL)
    for n in ('2147483647', '2147483648', '9999999999', '98765432109876'): tried(c, 'book-' + n, lambda: filled_in(c, 'book', 1, ('Number', n), ('Name', 'BOOK X')))
def p_state(c):
    """what New, Open and a new start leave of the codeplug before"""
    saved(c, 'installed'); c.options(L.ALL); saved(c, 'options'); new = lambda: (c.menu(2), c.box('All data will be reset', 'OK'), time.sleep(0.5)); new(); p = saved(c, 'new'); new(); saved(c, 'new-new'); c.restart(); saved(c, 'restarted'); c.load(p); saved(c, 'restarted-opened')
    start_filled(c); q = saved(c, 'filled-again'); new(); saved(c, 'new-after-filled'); exported(c, 'new-after-filled'); c.load(p); saved(c, 'opened-after-new'); c.load(q); c.load(p); saved(c, 'opened-after-filled'); c.restart(); saved(c, 'restarted-2'); c.load(p); saved(c, 'restarted-opened-2'); c.restart(); new(); saved(c, 'restarted-new'); c.load(p); saved(c, 'restarted-new-opened')
    G = importlib.import_module('anytone-rdt-d578uv-lists'); d = f'{D}\\air'; os.makedirs(d); G.write(d, {'AMAir': [[str(k), f'{118 + k / 40:.4f}', '1', f'AIR {k}'] for k in range(1, 101)]}); c.imports(d + '\\all.LST'); a = saved(c, 'air'); c.restart(); new(); saved(c, 'air-restarted-new'); c.load(p); saved(c, 'air-restarted-new-opened')
def p_friend(c):
    """the Friend List: contacts found and added, saved and opened again"""
    start_filled(c); w = c.open('friend')
    for n in ('1234567', '1234568'): tried(c, f'friend-{n}', lambda: c.friend(n)); c.keep(f'friend-{n}')
    say('ok', c.ok(w)); p = saved(c, 'friend'); exported(c, 'friend'); c.load(p); w = c.open('friend'); c.keep('friend-opened'); c.at(w, 380, 61); time.sleep(0.2); c.button(w, 'Del'); say(c.said()); c.keep('friend-del'); say('ok', c.ok(w)); saved(c, 'friend-deleted')
def p_defaults(c, k):
    """what every list box holds in a new codeplug: one step down, a picture, and a step up again. The picture is then found among those of all choices"""
    c.options(L.ALL); jobs = [('optional', t) for t in T.OPTIONAL] + [(n, '') for n in T.WINDOWS if n not in ('device', 'friend', 'hotkey')]
    for window, tab in jobs[int(k)::4]:
        w = c.open(window); name = tab or window
        if tab: c.tab(w, tab)
        fs = c.labels(w, name); c.keep('default-' + name.replace('/', '-')); done = 0
        for label, f in fs.items():
            if f[0] != 'combo' or label in T.EDITABLE or c.field(w, name, label)[0] != 'combo': continue
            c.focus(w, f); old = c.crop(w, f); C.press('down'); time.sleep(0.08); new = c.crop(w, f); moved = not F.alike(old, new) and F.lit(new); os.makedirs(f'{c.out}/d-{name.replace("/", "-")}', exist_ok=True); open(f'{c.out}/d-{name.replace("/", "-")}/{f[1]}-{f[2]}-{"down" if moved else "last"}.png', 'wb').write(W.png(new.w, new.h, new.rgb))
            C.press('up') if moved else None; time.sleep(0.05); done += 1
            if c.said(): say(name, label, 'a box came up')
        say(name, done); c.shut()
def p_wanted(c, part):
    """the samples of anytone-rdt-d578uv-more.py but for number 8, made once, one part of them in each job; or those with this name"""
    P = importlib.import_module('anytone-rdt-d578uv-samples'); ids = [x['id'] for x in P.wanted()]
    if 'of' in part: i, n = map(int, part.split('of')); ids = [x for x in ids if 'wanted-08' not in x][i::n]
    elif part == 'changed': ids = [x for x in ids if re.match('wanted-16-', x)]
    else: ids = [x for x in ids if x == 'wanted-08-' + part.replace('8', '-8')]
    p_make(c, 'open', '0of1', 'all', groups='ids=' + ','.join(ids))
def p_tick(c, part):
    """the looks at one box of the window Channel: on two channels, or in one of the older samples that is made again"""
    if part == 'lines': return far_lines(c)
    p_make(c, *(('trial', '0of1', 'all') if part == 'small' else ('tick', '0of1', 'all', 'none', 'ids=tick-01-' + part)))
def p_long(c, n):
    """a long Digital Contact List: how long the CPS takes, and how the script gets to its lines"""
    p_make(c, 'longtry', '0of1', 'all', 'none', 'ids=longtry-' + n)
def p_third(c, kind):
    """a try of the third set: one sample of a kind"""
    if kind != 'keys': return p_make(c, 'thirdtry', '0of1', 'all', 'none', 'ids=' + ','.join('thirdtry-' + k for k in dict(low=['edited', *(f'edited_{n}' for n in range(1, 5))], high=[f'edited_{n}' for n in range(5, 9)]).get(kind, [kind])))
    M, P, m = prepared(c, 'keys'); m.clean(*m.bases['new'][:2]); c = m.c; g = M.GRIDS['keys']; steps = next(x for x in P.samples('thirdtry') if x['id'] == 'thirdtry-random')['steps']      # which contact each place of the window Contact Selection gives a hot key
    def choose(first, few):
        w = c.open('hotkey'); c.at(w, *g['tab']); time.sleep(0.3)
        for k in range(1, 25):
            y = g['y'] + 19 * (k - 1); i = first + k - 1
            if k <= few: tried(c, f'{first}-{k}', lambda: (c.entry(w, g['x']['mode'], y, [0, 2]), c.entry(w, g['x']['call'], y, [2, 3]), c.entry(w, g['x']['object'], y, {'contact': i}))); say(first, k, 'place', i)
        W.shot(f'{c.out}/keys-from-{first}.png'); c.at(w, g['x']['object'], g['y'], double=True); time.sleep(0.8); W.shot(f'{c.out}/contacts.png'); c.shut()
    m.do_import(steps[1][1]); Q = importlib.import_module('anytone-rdt-d578uv-more'); [m.step(*st) for st in steps if st[0] == 'window' and st[1] == 'contact']; look = lambda n: (c.open('hotkey'), c.at(c.windows()[0], *g['tab']), time.sleep(0.5), W.shot(f'{c.out}/keys-{n}.png'), c.shut())
    off = {k: v for k, v in Q.analog(0).items() if k != 'object'}; say(ascii(m.do_table('keys', [[n, dict(k)] for n, k in enumerate([Q.menu(8), off, Q.digital(6, 2, 2), off, Q.digital(7, 4, 1), off, Q.menu(2), Q.digital(6, 2, 1), Q.digital(12, 2, 3), off, off, Q.digital(3, 1), Q.menu(3), Q.digital(6, 4, 2)], 1)]))); look(1)
def p_asked(c, kind):
    """a try of the samples wanted3-*"""
    return p_make(c, 'wanted3try', '0of1', 'all', 'none', 'ids=wanted3try-' + kind)
def far_lines(c):
    """ways to open the window of a channel that isn't in view in the list: which window comes up"""
    M, P, m = prepared(c, 'lines'); m.clean(*m.bases['new'][:2]); m.do_import(P.samples('trial')[0]['steps'][0][1]); c = m.c; W = M.W
    def scroll(row): [W.send(c.grid, 0x115, 1) for _ in range(row - 30)]; time.sleep(0.3)
    def down(row): c.line(1, double=False); time.sleep(0.2); C.press('ctrl', 'home'); time.sleep(0.2); C.press('down', times=row - 1); time.sleep(0.4)
    def twice(row): c.line(row, double=False); time.sleep(0.5); c.line(row)
    ways = {'scroll, click, double': lambda n: (scroll(n), twice(30)), 'scroll, double, double': lambda n: (scroll(n), c.line(30), time.sleep(0.3)), 'keys, enter': lambda n: (down(n), W.shot(f'{c.out}/keys-{n}.png'), C.press('enter')), 'keys, space': lambda n: (down(n), C.press('space')), 'keys, double at 41': lambda n: (down(n), c.line(41)), 'keys, double at 40': lambda n: (down(n), c.line(40)), 'first line, scroll, double': lambda n: (c.line(1, double=False), time.sleep(0.3), scroll(n), c.line(30))}
    for name, go in ways.items():
        for row in (35, 60, 104):
            c.node('Channel'); time.sleep(0.4); tried(c, f'{name}, {row}', lambda: go(row)); w = c.popup(2); say(name, row, 'opens', W.text(w) if w else None); c.shut()
def p_again(c, part):
    """the samples of anytone-rdt-d578uv-more2.py, made once, one part of them in each job"""
    P = importlib.import_module('anytone-rdt-d578uv-samples'); i, n = map(int, part.split('of')); p_make(c, 'open', '0of1', 'all', groups='ids=' + ','.join([x['id'] for x in P.wanted_again()][i::n]))
def p_learn(c):
    """how a text looks when it is typed and when it is pasted, for every text that the samples of anytone-rdt-d578uv-more2.py may show"""
    M, P, m = prepared(c, 'learn'); m.trace = True; m.clean(*m.bases['new'][:2]); m.step(*importlib.import_module('anytone-rdt-d578uv-more2').at_random()[0]['steps'][0]); m.after = [('channel', '', 20), ('zone', '', 5), ('zone', '', 12), ('optional', 'Auto repeater', 1), ('optional', 'Work Mode', 1)]
    for q in m.show('learn'): say(q['window'], q['row'], q['fields'])
    for t, q in m.said: say(t, q)
def prepared(c, name):
    """the sample maker with its baselines, for tries that go through its steps"""
    M = importlib.import_module('anytone-rdt-d578uv-make'); P = importlib.import_module('anytone-rdt-d578uv-samples'); c.close(); m = M.Maker(sys.argv[1], D + '\\' + name); m.out = c.out + '\\' + name; [os.makedirs(f'{m.out}\\{d}') for d in ('samples', 'exports', 'pictures', 'records')]; m.now = name; m.start(); m.c.out = c.out
    for b in ('new', 'filled'): m.base(b, P.BASES[b])
    m.now = name; m.written, m.looks, m.tables, m.friends, m.texts, m.grids = [], [], [], None, {}, {}; return M, P, m
def p_tables(c):
    """the tables inside windows: how they scroll, how long they are, what each cell takes, how a line is emptied, and whether a cell can be read by the clipboard"""
    M, P, m = prepared(c, 'tables'); m.clean(*m.bases['new'][:2]); c = m.c; long = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'; digits = '1234567890' * 6
    def opened(grid): g = M.GRIDS[grid]; w = c.open(g['window']); c.at(w, *g['tab']) if g['tab'] else None; time.sleep(0.4); return g, w
    for grid, cols in (('5tone', dict(id=digits, name=long, standard=[14, 15], time=[70, 71])), ('2tone', dict(first='1234.56', second='99999', name=long)), ('2tone-decode', dict(first='1234.56', second='99999', response=[2, 3], name=long)), ('state', dict(text=long))):
        g, w = opened(grid)
        for col, v in cols.items(): tried(c, f'{grid}-{col}', lambda: c.entry(w, g['x'][col], g['y'], v))
        c.at(w, next(iter(g['x'].values())), g['y']); C.clipboard(True); C.press('ctrl', 'c'); time.sleep(0.1); say(grid, 'a cell by the clipboard', ascii(C.clipboard())); c.keep(grid); C.press('ctrl', 'end'); time.sleep(0.4); c.keep(f'{grid}-end')
        if c.windows(): say(tried(c, f'{grid}-ok', lambda: c.ok(w)))
        g, w = opened(grid); c.keep(f'{grid}-again'); y, b = c.reach(w, g, g['shows'] + 3, g['shows']); c.keep(f'{grid}-scrolled'); say(grid, 'line', g['shows'] + 3, 'at', y); tried(c, f'{grid}-far', lambda: c.entry(w, next(iter(g['x'].values())), y, '1000' if grid != 'state' else 'FAR')); c.keep(f'{grid}-far'); c.shut()
    for i, v in enumerate(('0', '1', '99.9', '287.9', '288', '299.9', '300', '3000', '3000.1', '4999', '5000', '5000.5', '9999')):
        g, w = opened('2tone-decode'); tried(c, f'tone-{v}', lambda: c.entry(w, g['x']['first'], g['y'], v)); tried(c, f'tone-{v}-2', lambda: c.entry(w, g['x']['second'], g['y'], v)); c.keep(f'tone-{v}'); say(tried(c, f'tone-{v}-ok', lambda: c.ok(w)))
    for col in ('name', 'second', 'first'):
        g, w = opened('2tone-decode'); tried(c, f'emptied-{col}', lambda: c.entry(w, g['x'][col], g['y'], '')); c.keep(f'emptied-{col}'); tried(c, f'emptied-{col}-ok', lambda: c.ok(w)); g, w = opened('2tone-decode'); c.keep(f'emptied-{col}-again'); c.shut()
def p_encode(c):
    """ways to change a cell in the encode table of 5Tone, and ways to choose a number of AES when others are in use"""
    M, P, m = prepared(c, 'encode'); m.clean(*m.bases['new'][:2]); c = m.c; g = M.GRIDS['5tone']; ways = {'click-type': (lambda w, x, y: c.at(w, x, y), C.type_text), 'click-keys': (lambda w, x, y: c.at(w, x, y), C.key_text), 'double-type': (lambda w, x, y: c.at(w, x, y, double=True), C.type_text), 'double-keys': (lambda w, x, y: c.at(w, x, y, double=True), C.key_text),
        'f2': (lambda w, x, y: (c.at(w, x, y), C.press('f2')), C.key_text), 'enter': (lambda w, x, y: (c.at(w, x, y), C.press('enter')), C.key_text), 'space': (lambda w, x, y: (c.at(w, x, y), C.press('space')), C.key_text), 'twice': (lambda w, x, y: (c.at(w, x, y), time.sleep(0.9), c.at(w, x, y)), C.key_text)}
    for name, (go, put) in list(ways.items())[:0]:
        def f():
            w = c.open('5tone')
            for i, (col, v) in enumerate((('id', '12345'), ('name', 'ABC'), ('standard', None), ('time', None))):
                go(w, g['x'][col], g['y'] + 19 * i); time.sleep(0.4); W.shot(f'{c.out}/way-{name}-{col}.png'); q = c.list()
                if v: put(v); time.sleep(0.3)
                elif q: C.press('down'); C.press('enter')
                say(name, col, 'list', q and W.rect(q))
            C.press('tab'); time.sleep(0.2); c.keep(f'way-{name}'); r = c.ok(w); w = c.open('5tone'); c.keep(f'way-{name}-again'); c.shut(); return r
        tried(c, name, f)
        if not c.windows(): m.clean(*m.bases['new'][:2]); c = m.c
    for row, n in ((1, '5'), (2, '24'), (3, '30')): tried(c, f'aes-{n}', lambda: m.do_window('aes', '', row, [['Encryption Id', n], ['Encryption Key', '0123456789ABCDEF' * 4]]))
    def opened(w, f): c.at(w, *f[5]); C.until(c.list, 1.5); time.sleep(0.2)
    tries = {'type': lambda w, f: (c.focus(w, f), c.clear(), C.type_text('77')), 'keys': lambda w, f: (c.focus(w, f), c.clear(), C.key_text('77')), 'list-down': lambda w, f: (opened(w, f), C.press('home'), C.press('down', times=77), C.press('enter')), 'list-end': lambda w, f: (opened(w, f), C.press('end'), C.press('up', times=178), C.press('enter')), 'list-type': lambda w, f: (opened(w, f), C.key_text('77'), C.press('enter')), 'end': lambda w, f: (c.focus(w, f), C.press('end'), C.press('up', times=178)), 'pages': lambda w, f: (opened(w, f), C.press('pgdn', times=10), C.press('enter'))}
    tried(c, 'aes-30', lambda: m.do_window('aes', '', 3, [['Encryption Id', '30'], ['Encryption Key', '0123456789ABCDEF' * 4]])); tried(c, 'aes-24-77', lambda: m.do_window('aes', '', 2, [['Encryption Id', '77']])); tried(c, 'aes-200', lambda: m.do_window('aes', '', 7, [['Encryption Id', '200'], ['Encryption Key', '0123456789ABCDEF' * 4]])); c.node('AES Encryption Code'); time.sleep(0.3); c.keep('aes-lines')
    w = c.open('5tone')
    for line, col, v in ((1, 'id', '1234567890' * 5), (1, 'name', 'ABCDEFGHIJKLMNOP'), (1, 'standard', [14, 15]), (1, 'time', [70, 71]), (2, 'id', '2468'), (2, 'standard', [3, 15]), (2, 'name', 'abc xyz'), (4, 'id', '1357')): tried(c, f'cell-{line}-{col}', lambda: c.entry(w, g['x'][col], g['y'] + 19 * line - 19, v, True)); W.shot(f'{c.out}/cell-{line}-{col}.png')
    tried(c, 'cells', lambda: c.ok(w)); w = c.open('5tone'); c.keep('cells-again'); c.shut()
    for name, go in list(tries.items())[:0]:
        for row in (1, 4):
            def f(): w = c.open('aes', row); q = c.field(w, 'aes', 'Encryption Id'); go(w, q); time.sleep(0.3); W.shot(f'{c.out}/number-{name}-{row}.png'); a = c.said(); return a, ascii(c.text_in(w, q)), c.said()
            tried(c, f'number-{name}-{row}', f); c.shut()
def p_hotlists(c):
    """what the lists of a hot key offer for each kind of contact, and for an analog call"""
    M, P, m = prepared(c, 'hot'); m.clean(*m.bases['filled'][:2]); c = m.c; xs = {x['id']: x for x in P.wanted()}; st = xs['wanted-04-d']['steps'][0]; m.do_import(st[1]); names = sorted([r[2] for r in P.FILLED['ContactTalkGroups']] + [r[2] for r in st[1]['ContactTalkGroups']]); g = M.GRIDS['keys']; m.step(*xs['wanted-04-a']['steps'][1])
    def drop(w, col, name):
        c.at(w, g['x'][col], g['y']); time.sleep(0.1); c.at(w, g['x'][col], g['y'], double=True); time.sleep(0.4); q = c.list(); c.keep(name); r = W.rect(q) if q else None; C.press('esc'); time.sleep(0.2); return r and (r[3] - r[1] - 2) / 16
    for who in ('PERSON IOTA', 'TG KAPPA', 'ALL DELTA', 'PERSON OMEGA'):
        for k in range(5):
            w = c.open('hotkey'); c.at(w, *g['tab']); time.sleep(0.3); slug = who.replace(' ', '-')
            for col, v in (('mode', [0, 2]), ('call', [2, 3]), ('object', {'contact': names.index(who) + 1})): tried(c, f'{slug}-{k}-{col}', lambda: c.entry(w, g['x'][col], g['y'], v))
            if k == 0: say(who, 'offers', tried(c, f'{slug}-digi', lambda: drop(w, 'digi', f'{slug}-digi')))
            if tried(c, f'{slug}-{k}', lambda: c.entry(w, g['x']['digi'], g['y'], {'at': k})): say(who, k, 'content', tried(c, f'{slug}-{k}-content', lambda: drop(w, 'content', f'{slug}-{k}-content')))
            c.shut()
    w = c.open('hotkey'); c.at(w, *g['tab']); time.sleep(0.3); tried(c, 'analog', lambda: (c.entry(w, g['x']['mode'], g['y'], [0, 2]), c.entry(w, g['x']['call'], g['y'], [1, 3]))); say('analog offers', tried(c, 'analog-object', lambda: drop(w, 'object', 'analog-object'))); c.shut()
def p_offered(c):
    """what the lists that depend on others offer when lines are missing, and whether the text of such a box can be read by the clipboard; Busy Lock/TX Permit for each Channel Type, and Call Alert for each Call Type"""
    M, P, m = prepared(c, 'offered'); xs = {x['id']: x for x in P.wanted()}; c = m.c
    def fields(name, row, tab, labels, note):
        w = c.open(name, row); c.tab(w, tab) if tab else None; time.sleep(0.2); table = tab or name
        for l in labels:
            def f():
                q = c.field(w, table, l); n = c.count(w, q) if q and q[0] == 'combo' else q and q[0]; c.at(w, *q[5]) if q and q[0] == 'combo' else None; time.sleep(0.3); W.shot(f'{c.out}/{note}-{P.slug(l)}.png'); C.press('esc'); time.sleep(0.2); return n, ascii(c.text_in(w, q)) if q and q[0] == 'combo' else None
            tried(c, f'{note} {l}', f)
            if not c.windows(): w = c.open(name, row); c.tab(w, tab) if tab else None
        c.shut()
    m.clean(*m.bases['filled'][:2]); c = m.c; x = xs['wanted-01-a']; m.now = 'offered'
    for st in x['steps'][:13]: m.step(*st)
    fields('channel', 1, '', ('Scan List', 'Receive Group List'), 'gone'); fields('channel', 2, '', ('Scan List', 'Receive Group List'), 'gone-analog'); fields('optional', 1, 'Other', ('Priority Zone A', 'Priority Zone B'), 'gone'); m.do_window('optional', 'Power-on', 1, [['Default Startup Channel', 'On'], ['Startup Zone A', {'at': 1}], ['Startup Zone B', {'at': 2}]])
    fields('optional', 1, 'Power-on', ('Startup Zone A', 'Startup Channel A', 'Startup Zone B', 'Startup Channel B'), 'gone'); m.do_window('optional', 'Work Mode', 1, [['Display mode', 'Frequency']]); fields('optional', 1, 'Work Mode', ('VF/MR(A)', 'MEM Zone(A)', 'VF/MR(B)', 'MEM Zone(B)'), 'gone'); fields('optional', 1, 'Auto repeater', ('Roaming Zone', 'Auto Repeater(UHF)'), 'gone')
    m.clean(*m.bases['new'][:2]); c = m.c; steps = xs['wanted-06-a']['steps']
    for st in steps[:-3]: m.step(*st)
    m.do_window('alarm', '', 1, [['Analog Emergency Alarm', 'Both'], ['Analog ENI Type Select', 'DTMF'], ['Analog Emergency ENI Send Select', 'Assigned Channel'], ['Digital Emergency ENI Send Select', 'Assigned Channel']]); fields('alarm', 1, '', ('Analog Emergency ID', 'Analog Emergency Channel', 'Digital Emergency Channel'), 'gaps'); fields('optional', 1, 'Auto repeater', ('Auto Repeater(UHF)', 'Auto Repeater(VHF)'), 'gaps'); fields('aprs', 1, '', ('Report Channel 1', 'Report Channel 8'), 'gaps')
    w = c.open('aprs'); f = c.field(w, 'aprs', 'Report Channel 1'); rows = tried(c, 'report channels', lambda: c.walk(w, f)); say('report channels', rows and len(rows)); open(f'{c.out}/report-channels.png', 'wb').write(L.sheet(rows)) if rows else None; c.shut()
    for i, kind in enumerate(K.CHOICES['channel']['Channel Type']): m.do_window('channel', '', 1, [['Channel Type', kind]]); fields('channel', 1, '', ('Busy Lock/TX Permit',), f'type-{i}')
    m.step(*xs['wanted-17-window']['steps'][0]); c = m.c
    for i in range(3): m.do_window('digital', '', 2, [['Call Type', [i, 3]]]); fields('digital', 2, '', ('Call Alert',), f'digital-{i}')
def main():
    exe, out, what = sys.argv[1:4]; os.makedirs(out, exist_ok=True); os.makedirs(D, exist_ok=True); sys.stdout = L.Tee(open(out + '/said.txt', 'w', encoding='utf-8')); say('screen:', C.screen(1920, 1080)); c = C.Cps(exe, out)
    def late(): say('too late: stopped by the clock'); W.shot(out + '/too-late.png'); c.p.kill(); os._exit(4)
    clock = threading.Timer(2820 if not what.startswith(('long', 'third')) else 9000, late); clock.daemon = True; clock.start()
    try: globals()['p_' + what.split('-')[0]](c, *what.split('-')[1:])
    except C.Terms as e: say('terms are shown in', e); sys.exit(3)
    except Exception: traceback.print_exc(file=sys.stdout); c.keep('failed'); sys.exit(1)
    finally:
        c.close()
        for d, _, fs in os.walk(D):
            for f in fs: os.remove(os.path.join(d, f))
if __name__ == '__main__': main()
