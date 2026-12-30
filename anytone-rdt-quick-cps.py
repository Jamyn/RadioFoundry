# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Works any of the listed CPS through its windows. Built on the D578UV's script, but menu items are found by their text, and only those in ALLOWED can be used."""
import csv, hashlib, importlib, os, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); C = importlib.import_module('anytone-rdt-d578uv-cps'); W, F, U = C.W, C.F, C.U; until, Stop = C.until, C.Stop
ALLOWED = ('/File/New', '/File/Open', '/File/Save As', '/Model/Model Information', '/Tool/Import', '/Tool/Export', '/Tool/Options', '/Help/About')
ANSWERS = [(r'new version CPS', 'OK'), (r'Current Content have been changed', 'No'), (r'data will be reset', 'OK'), (r'File has been modify', 'No'), (r'Export &?All', 'Yes'), (r'Import From File &?List', 'Yes')]      # questions that are known, with their answers. Boxes with only an OK are noted and closed
def sheet(rows, high=40):
    """pictures below each other, in columns, on one picture"""
    w, h = max(r.w for r in rows), max(r.h for r in rows); blank = b'\xff\0\xff'; cols = [rows[i:i + high] for i in range(0, len(rows), high)]; lines = []
    for r in range(len(cols[0])):
        for y in range(h): lines.append(b'\xff\0\0'.join((k[r].rgb[y * k[r].w * 3:(y + 1) * k[r].w * 3] + blank * (w - k[r].w)) if r < len(k) and y < k[r].h else blank * w for k in cols))
    return W.png(len(lines[0]) // 3, len(lines), b''.join(lines))
class Quick(C.Cps):
    first_state = first_file = None                                         # SHA-256 of what the CPS starts with at first, where File, New does nothing
    annex = True                                               # what to tick if the CPS asks which functions the radio has
    def start(s):
        try: s.begin()
        except Exception:
            W.shot(f'{s.out}/no-start-{time.time_ns()}.png')
            with open(f'{s.out}/no-start.txt', 'a', encoding='utf-8') as f:
                for w in W.top(s.pid, True): f.write(f'{w} {W.cls(w)} {W.text(w)!r} {W.rect(w)} shown {U.IsWindowVisible(w)} menu {len(W.menu(w))} {[(W.cls(h), W.text(h), U.IsWindowVisible(h)) for h in W.kids(w, True)]}\n')
            s.p.kill(); s.p.wait(); raise
    def begin(s):
        s.p = subprocess.Popen([s.exe], cwd=os.path.dirname(s.exe)); s.pid = C.MINE[0] = s.p.pid; s.main = None; s.heard = getattr(s, 'heard', []); s.opened = []; s.tabs_of = None
        def first(): return next((w for w in W.top(s.pid) if W.menu(w)), None) or next((w for w in W.top(s.pid) if W.cls(w) != 'ThunderRT6Main' and W.rect(w)[2] - W.rect(w)[0] > 30), None)
        w = until(first, 60); time.sleep(1.5); w = first()
        if not w: raise Stop('no window')
        if not W.menu(w):
            s.main = w; W.shot(f'{s.out}/start-window.png')
            if 'Annex Function' not in W.text(w): raise Stop(f'the CPS starts with another window: {W.text(w)!a} {[W.text(h) for h in W.kids(w)]!a}')
            s.asked_annex = s.boxes(w, s.annex); W.shot(f'{s.out}/start-annex.png'); s.button(w, 'OK'); s.main = until(lambda: next((w for w in W.top(s.pid) if W.menu(w)), None), 30)
            if not s.main: raise Stop('no main window after the question')
            time.sleep(1.5)
        find = lambda n: next((h for w in W.top(s.pid) if W.menu(w) for h in W.kids(w) if n in W.cls(h)), None)
        s.tree = until(lambda: find('TreeView20'), 30); s.grid = until(lambda: find('FlexGrid'), 10)      # they come some time after the window
        if not s.tree or not s.grid: raise Stop('no tree or no list')
        s.main = next(w for w in W.top(s.pid) if W.menu(w) and s.tree in W.kids(w)); until(s.items_of_menu, 20); time.sleep(0.5)
        if '/File/New' not in s.ids: raise Stop(f'no menu: {W.menu(s.main)!a}')
    def items_of_menu(s):
        s.ids = {}
        for i, t, _ in W.menu(s.main):
            t = t.split(' <')[0].replace('/Tools/', '/Tool/').strip()
            if i: s.ids.setdefault('/Help/About' if t.startswith('/Help/About') else t, i)
        return '/File/New' in s.ids and '/File/Save As' in s.ids and '/Tool/Export' in s.ids
    def windows(s): return [w for w in W.top(s.pid) if w != s.main and W.cls(w) != 'ThunderRT6Main' and W.rect(w)[2] - W.rect(w)[0] > 30]
    def boxes(s, w, on):
        """ticks all boxes of a window, or none; on None only tells which are ticked, from top to bottom"""
        out = []; a, b, _, _ = W.rect(w); s.away(w)
        for f in [f for f in F.fields(s.picture(w)) if f[0] == 'check']:
            x, y = f[1] + f[3] // 2, f[2] + f[4] // 2
            if on is not None and s.ticked(w, x, y) != on: U.SetForegroundWindow(w); U.SetCursorPos(a + x, b + y); time.sleep(0.05); C.guard(a + x, b + y); U.mouse_event(2, 0, 0, 0, 0); U.mouse_event(4, 0, 0, 0, 0); time.sleep(0.3); s.away(w)
            out.append((f[1], f[2], s.ticked(w, x, y)))
            if on is not None and out[-1][2] != on: raise Stop('a box could not be ticked')
        return out
    def away(s, w): U.SetCursorPos(W.rect(w)[0] + 90, W.rect(w)[1] + 12); time.sleep(0.15)
    def menu(s, name):
        if name not in ALLOWED: raise Stop(f'menu item {name} is refused')
        if name not in s.ids: raise Stop(f'no menu item {name}')
        s.free(); W.post(s.main, 0x111, s.ids[name])
    def isfile(s, w): return W.cls(w) == '#32770' and any(W.cls(h) == 'Edit' and U.GetDlgCtrlID(h) in (1001, 1148) for h in W.kids(w))
    def asked(s): return next((x for x in s.windows() if W.cls(x) == '#32770' and not s.isfile(x) and any(W.cls(h) == 'Static' and W.text(h) for h in W.kids(x))), None)
    def answer(s, b, confirm=False):
        """notes a message box and answers it, if its question is known"""
        t = ' '.join(W.text(h) for h in W.kids(b) if W.cls(h) == 'Static').strip(); buttons = [W.text(h).replace('&', '') for h in W.kids(b) if W.cls(h) == 'Button']; s.heard.append(t)
        if C.TERMS.search(t): s.keep('terms'); raise C.Terms(t)
        if re.search('(?i)run-?time error', t): s.keep('crash'); raise C.Crash(t)
        a = 'OK' if buttons == ['OK'] else next((a for q, a in ANSWERS if re.search(q, t) and a in buttons), None)
        if not a and confirm and buttons == ['Yes', 'No'] and t in s.lists_named: a = 'Yes'      # the usual question before all lists are exported or imported, with another caption
        if not a: s.keep('question'); raise Stop(f'the CPS asks: {t!a} {buttons}')
        s.button(b, a); until(lambda: not U.IsWindow(b) or not U.IsWindowVisible(b), 5); return t
    def drive(s, path, done, seconds=300, idle=None, confirm=False, ok=None):
        """goes through what comes up: a file window gets the path once, questions their answers, until a box says what done looks for. idle is done once when nothing has come up for 5 seconds after the path was given"""
        end = time.time() + seconds; quiet = time.time()
        while time.time() < end:
            if not s.alive(): raise C.Crash('the CPS is gone')
            b = s.asked()
            if b:
                t = s.answer(b, confirm and path is None); quiet = time.time()
                if re.search(done, t): return t
            elif path and any(s.isfile(w) for w in s.windows()): s.file(path); path = None; quiet = time.time()
            elif ok and path is None and time.time() - quiet > 12 and not any(s.isfile(w) for w in s.windows()) and ok(): s.heard.append('(nothing was said, but it is done)'); return ''
            elif idle and path is None and time.time() - quiet > 5: idle(); idle = None; quiet = time.time()
            else: time.sleep(0.1)
        s.keep('nothing-more'); raise Stop(f'nothing says {done!a}; heard {s.heard[-3:]!a}')
    def settled(s):
        """answers what is still open and waits until the CPS answers again"""
        while (b := until(s.asked, 1)): s.answer(b)
        s.free()
    def steady(s, seconds=3):
        """waits until the title stays the same: a CPS that was just started opens its last file by itself, and what is asked of it before that is lost"""
        old = None; since = time.time(); end = since + 90
        while time.time() < end:
            s.free(); now = (W.text(s.main), len(s.windows()))
            if now != old: old = now; since = time.time()
            elif time.time() - since > seconds: return
            time.sleep(0.2)
        raise Stop('the title keeps changing')
    def press_esc(s): U.SetForegroundWindow(s.main); time.sleep(0.2); C.press('esc', times=2)
    def ways(s):
        """three ways to File, New: the menu by its number, the menu by its keys, the first icon of the toolbar"""
        def front(): U.SetForegroundWindow(s.main); time.sleep(0.3)
        def keys(): front(); C.press('alt', 'f'); time.sleep(0.4); C.press('n')
        def icon(): front(); x, y, _, _ = W.rect(s.main); s.mouse(x + 27, y + 64)
        return [('ctrl+n', lambda: (front(), C.press('ctrl', 'n'))), ('menu', lambda: s.menu('/File/New')), ('keys', keys), ('icon', icon)]
    def new(s, scratch=None):
        """File, New. It counts only if the CPS asked whether to reset all data, or if the title changed to new.rdt from another one. Gives how it went"""
        if getattr(s, 'nonew', False): return s.start_state(scratch)
        s.steady(); n = len(s.heard); tried = []; order = sorted(s.ways(), key=lambda w: w[0] != getattr(s, 'way', 'menu'))
        for name, way in order:
            old = W.text(s.main); isnew = lambda: 'new.rdt' in W.text(s.main) and 'new.rdt' not in old; tried.append(name)
            try: way()
            except Stop as e: tried[-1] += f' ({e})'; continue
            if until(lambda: s.asked() or isnew(), 6) and s.asked(): s.settled()
            asked = any(re.search('data will be reset', t) for t in s.heard[n:])
            if asked or isnew():
                s.steady(1)
                if s.windows() or 'new.rdt' not in W.text(s.main): s.keep('not-new'); raise Stop('no new codeplug after New')
                s.way = name; return f'File, New by {name}' + ('' if asked else ', the CPS asked nothing')
            if name == 'keys': C.press('esc', times=2)
            if s.windows(): s.keep('after-new'); s.shut()
        if scratch and 'new.rdt' in W.text(s.main): s.save(scratch); return s.new()      # the title can't tell yet, so the codeplug gets another name first
        s.keep('new-does-nothing'); raise Stop(f'File, New does nothing: {tried}')
    def start_state(s, scratch):
        """for a CPS whose File, New does nothing (run 52718500831) and which later starts with the last file (run 52719382738): the codeplug of its first start, saved then and opened again"""
        s.steady(); scratch = scratch or os.path.join(os.environ['TEMP'], f'start-{time.time_ns()}.rdt'); again = Quick.first_file is not None
        if again: copy = os.path.join(os.environ['TEMP'], f'first-{time.time_ns()}.rdt'); shutil.copy(Quick.first_file, copy); s.load(copy); s.steady()
        elif 'new.rdt' not in W.text(s.main): s.keep('not-start'); raise Stop('the CPS did not start with new.rdt')
        s.save(scratch); h = hashlib.sha256(open(scratch, 'rb').read()).hexdigest()
        if not again: Quick.first_file = os.path.join(os.environ['TEMP'], 'first.rdt'); shutil.copy(scratch, Quick.first_file); Quick.first_state = h
        if h != Quick.first_state: raise Stop(f'not the codeplug of the first start: {h}, not {Quick.first_state}')
        return 'the codeplug of the first start of the CPS' + (', saved then and opened again' if again else '') + '; File, New does nothing in this CPS'
    def save(s, path): s.menu('/File/Save As'); s.drive(path, r'(?i)save file ok|file saved', ok=lambda: os.path.exists(path)); s.settled()
    def load(s, path): s.menu('/File/Open'); s.drive(path, r'(?i)load file ok|file (was )?(loaded|opened)|open file ok', ok=lambda: os.path.basename(path) in W.text(s.main)); s.settled()
    def like(s, w, pattern):
        b = next((h for h in W.kids(w) if 'button' in W.cls(h).lower() and re.search(pattern, W.text(h).replace('&', '').strip(), re.I)), None)
        if b is None: s.keep('no-button'); raise Stop(f'no button like {pattern}')
        W.post(b, 0xF5); time.sleep(0.3)
    def list_window(s, name):
        """opens the window of Import or Export; notes before it are answered"""
        s.menu(name)
        def there():
            b = s.asked()
            if b: s.answer(b)
            return next((w for w in s.windows() if W.cls(w) != '#32770'), None)
        w = until(there, 15)
        if not w: s.keep('no-list-window'); raise Stop(f'no window of {name}')
        time.sleep(0.6); return w
    def exports(s, folder):
        os.makedirs(folder); w = s.list_window('/Tool/Export'); s.keep('export') if not getattr(s, 'seen_export', 0) else None; s.seen_export = 1
        s.lists_named = [W.text(h).replace('&', '') for h in W.kids(w)]; s.like(w, r'^export all'); s.drive(folder + '\\all.LST', r'(?i)export(ed|ing)? ?(is )?(complet|success|finish)|exported', confirm=True); s.gone(w)
    def imports(s, lst):
        n = len(s.heard); w = s.list_window('/Tool/Import'); s.lists_named = [W.text(h).replace('&', '') for h in W.kids(w)]; s.like(w, r'^import from file list')
        def go(): s.keep('import-list'); s.like(w, r'^import$')
        s.drive(lst, r'(?i)import(ed|ing)? ?(is )?(complet|success|finish)|imported', 300, go, True); s.gone(w); return s.heard[n:]
    def look(s, name, menu):
        """opens a window of the menu to look at it, and gives it"""
        s.menu(menu); w = until(lambda: next(iter(s.windows()), None), 8); time.sleep(0.6); s.keep(name)
        if not w: raise Stop(f'no window of {menu}')
        if W.cls(w) != '#32770': open(f'{s.out}/window-{name}.png', 'wb').write((lambda p: W.png(p.w, p.h, p.rgb))(s.picture(w)))
        return w
    def tree_sheet(s, name):
        """every item of the tree as it looks, one below the other, and the places in the same order"""
        nodes = s.nodes(); rows = []
        for p, h in nodes: y, height = s.row(h); a, _, b, _ = W.rect(s.tree); rows.append(F.Picture(*W.grab(a, y - height // 2, b - a, height)))
        open(f'{s.out}/{name}.png', 'wb').write(sheet(rows)); open(f'{s.out}/{name}.txt', 'w').write('\n'.join(' '.join(map(str, p)) for p, _ in nodes)); return len(nodes)
def read(path):
    with open(path, encoding='cp1252', errors='replace', newline='') as f: return list(csv.reader(f))
