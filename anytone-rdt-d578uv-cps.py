# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Starts the CPS and works it through its windows. Items that read or write a radio, update firmware or talk to a phone are refused by number."""
import ctypes, importlib, json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); W = importlib.import_module('anytone-rdt-d578uv-win'); F = importlib.import_module('anytone-rdt-d578uv-fields'); T = importlib.import_module('anytone-rdt-d578uv-table'); K = importlib.import_module('anytone-rdt-d578uv-choices'); U = W.U
REFUSED = {27, 31, 32, 37, 42, 43, 46, 47}       # Set COM, Read From Radio, Write To Radio, APRS Information Manager, Firmware Upgrade, Boot Image, Standby pictures
LOOK_ONLY = {43, 46, 47}                         # Boot Image, Standby pictures: may be opened to look; nothing in them is pressed
REFUSED_NODES = {'Local Information'}             # it opens the communication port as soon as it is clicked
COMMON = ['Channel', 'Zone', 'Scan List', 'Roaming Channel', 'Roaming Zone', 'FM', 'Auto Repeater Offset Frequencys', 'Device Information', 'Optional Setting', 'Alarm Setting', 'Local Information', 'Hot Key', 'APRS', 'GPS Roaming']
DIGITAL = ['Radio ID List', 'Contact/Talk Groups', 'Prefabricated SMS', 'Receive Group Call List', 'Encryption Code', 'AES Encryption Code', 'ARC4 Encryption Code', 'Digital Contact List', 'Friend List', 'Talk Alias Settings']
ANALOG = ['Analog Address Book', '5Tone Setting', '2Tone Setting', 'DTMF Setting']
def named(paths):
    """the names of the tree items, by their places. Only trees that were seen are known: with 14 items under Common Setting, or 15 when the AM option adds AM Air"""
    kids = lambda p: sum(len(q) == len(p) + 1 and q[:len(p)] == p for q in paths); n = kids((0, 0))
    if n not in (14, 15) or kids((0,)) != 3 or kids((0, 1)) != 10 or kids((0, 2)) != 4 or kids((0, 1, 7)) != 25: raise Stop('another tree')
    common = COMMON[:5] + ['AM Air'] * (n == 15) + COMMON[5:]
    out = {(0, 0, i): t for i, t in enumerate(common)} | {(0, 1, i): t for i, t in enumerate(DIGITAL)} | {(0, 2, i): t for i, t in enumerate(ANALOG)} | {(0, 1, 7, i): f'Digital Contact List {i + 1}' for i in range(25)}
    return {t: p for p, t in out.items()}
TERMS = re.compile(r'licen[sc]e|agreement|terms of|disclaimer|\bi accept\b', re.I)
class KI(ctypes.Structure): _fields_ = [('vk', ctypes.c_ushort), ('scan', ctypes.c_ushort), ('flags', ctypes.c_ulong), ('time', ctypes.c_ulong), ('extra', ctypes.c_size_t)]
class IU(ctypes.Union): _fields_ = [('ki', KI), ('pad', ctypes.c_byte * 32)]
class INPUT(ctypes.Structure): _fields_ = [('type', ctypes.c_ulong), ('u', IU)]
VK = dict(tab=9, enter=13, esc=27, space=32, end=35, home=36, left=37, up=38, right=39, down=40, delete=46, back=8, f2=113, f4=115, ctrl=17, shift=16, alt=18, pgdn=34, pgup=33)
MINE = [None]                                    # the process that input may go to
def guard(x=None, y=None):
    """no click and no key may reach another program"""
    h = U.GetForegroundWindow() if x is None else U.WindowFromPoint(W.T.POINT(x, y))
    if x is None and (not h or W.pid(h) != MINE[0]): h = until(lambda: (lambda g: g if g and W.pid(g) == MINE[0] else None)(U.GetForegroundWindow()), 1.5)
    if not h or W.pid(h) != MINE[0]: raise Stop('input would go to another program')
def type_text(t):
    """types text as Unicode, whatever the keyboard layout"""
    guard(); raw = t.encode('utf-16-le')
    for i in range(0, len(raw), 2):
        for up in (0, 2):
            k = INPUT(type=1); k.u.ki = KI(0, raw[i] | raw[i + 1] << 8, 4 | up, 0, 0); U.SendInput(1, ctypes.byref(k), ctypes.sizeof(k))
        time.sleep(0.004)
def press(*names, times=1):
    """presses keys together: press('ctrl', 'c')"""
    codes = [VK.get(n) or ord(n.upper()) for n in names]
    ext = {33, 34, 35, 36, 37, 38, 39, 40, 46}
    guard()
    for _ in range(times):
        for c in codes: U.keybd_event(c, 0, 1 if c in ext else 0, 0)
        for c in reversed(codes): U.keybd_event(c, 0, 2 | (1 if c in ext else 0), 0)
        time.sleep(0.02)
SIGNS = {'.': 0xBE, '-': 0xBD, ',': 0xBC, ' ': 0x20, '/': 0xBF, '*': (16, 0x38), '#': (16, 0x33)}
def key_text(t):
    """types text with the real keys of a US keyboard: some boxes don't take text that comes as Unicode"""
    guard()
    for ch in t:
        k = SIGNS.get(ch) or (ord(ch.upper()) if ch.isascii() and ch.isalnum() else None)
        if k is None: raise Nothing(f'no key for {ch!a}')
        ks = (k if isinstance(k, tuple) else (16, k) if ch.isupper() else (k,))
        for c in ks: U.keybd_event(c, 0, 0, 0)
        for c in reversed(ks): U.keybd_event(c, 0, 2, 0)
        time.sleep(0.03)
def clipboard(clear=False):
    for _ in range(40):
        if U.OpenClipboard(None): break
        time.sleep(0.02)
    else: raise Stop('clipboard is busy')
    try:
        if clear: U.EmptyClipboard(); return None
        U.GetClipboardData.restype = ctypes.c_void_p; W.K.GlobalLock.restype = ctypes.c_void_p; W.K.GlobalLock.argtypes = W.K.GlobalUnlock.argtypes = [ctypes.c_void_p]
        h = U.GetClipboardData(13)
        if not h: return None
        q = W.K.GlobalLock(h); t = ctypes.wstring_at(q); W.K.GlobalUnlock(h); return t
    finally: U.CloseClipboard()
def paste(t):
    """puts text into the clipboard and presses Ctrl+V: for letters that no key has, in boxes that don't take Unicode"""
    guard(); clipboard(True); raw = t.encode('utf-16-le') + b'\0\0'; W.K.GlobalAlloc.restype = W.K.GlobalLock.restype = ctypes.c_void_p; W.K.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]; W.K.GlobalLock.argtypes = W.K.GlobalUnlock.argtypes = [ctypes.c_void_p]; U.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
    h = W.K.GlobalAlloc(2, len(raw)); ctypes.memmove(W.K.GlobalLock(h), raw, len(raw)); W.K.GlobalUnlock(h)
    for _ in range(40):
        if U.OpenClipboard(None): break
        time.sleep(0.02)
    else: raise Stop('clipboard is busy')
    try: U.SetClipboardData(13, h)
    finally: U.CloseClipboard()
    press('ctrl', 'v'); time.sleep(0.1)
def screen(w, h):
    """asks Windows for a screen of this size; tells the size it has afterwards"""
    b = ctypes.create_string_buffer(220); ctypes.memmove(ctypes.addressof(b) + 68, (220).to_bytes(2, 'little'), 2)
    U.EnumDisplaySettingsW(None, -1, b); ctypes.memmove(ctypes.addressof(b) + 72, (0x180000).to_bytes(4, 'little'), 4)
    ctypes.memmove(ctypes.addressof(b) + 172, w.to_bytes(4, 'little') + h.to_bytes(4, 'little'), 8); r = U.ChangeDisplaySettingsW(b, 0); time.sleep(1); return r, U.GetSystemMetrics(0), U.GetSystemMetrics(1)
class Stop(Exception): pass
class Terms(Stop): pass
class Nothing(Stop): pass                                  # a text box that can't be used now
class Crash(Stop): pass
def until(f, seconds, step=0.1):
    end = time.time() + seconds
    while True:
        r = f()
        if r or time.time() > end: return r
        time.sleep(step)
def any_of(f, fields): return any(g[1] <= f[1] and g[2] <= f[2] and f[1] + f[3] <= g[1] + g[3] and f[2] + f[4] <= g[2] + g[4] for g in fields)
VFO = {4001: 'VFO A', 4002: 'VFO B'}                         # the last two lines of the list of channels: the export numbers them, the title of the window names them
class Cps:
    wait = 300                                              # seconds for what the CPS does with a whole codeplug; far more for long lists
    def __init__(s, exe, out): s.exe, s.out, s.n, s.asked_on = exe, out, 0, []; U.SetCaretBlinkTime(0xffffffff); os.makedirs(out, exist_ok=True); s.start()
    def start(s):
        s.p = subprocess.Popen([s.exe], cwd=os.path.dirname(s.exe)); s.pid = MINE[0] = s.p.pid
        s.main = until(lambda: next((w for w in W.top(s.pid) if W.menu(w)), None), s.wait)
        if not s.main: raise Stop('no main window')
        s.free(); s.opened = []; s.moved = False; time.sleep(1); s.known = {i for i, _, _ in W.menu(s.main) if i}; s.tabs_of = None
        s.tree = next(h for h in W.kids(s.main) if W.cls(h) == 'TreeView20WndClass'); s.grid = next(h for h in W.kids(s.main) if W.cls(h) == 'MSHFlexGridWndClass')
        nodes = dict(s.nodes()); s.refused = s.label(nodes[named(nodes)['Local Information']])
    def restart(s, options=()):
        s.close(); s.start()
        if options: s.options(options)
    def close(s): s.p.kill(); s.p.wait()
    def windows(s): return [w for w in W.top(s.pid) if w != s.main and W.cls(w) != 'ThunderRT6Main' and W.rect(w)[2] - W.rect(w)[0] > 30]
    def items(s, w): return [W.describe(h) for h in [w] + W.kids(w)]
    def keep(s, name, picture=True):
        """writes down every window and takes a picture"""
        s.n += 1; name = f'{s.n:03}-{name}'; bad = False
        with open(f'{s.out}/{name}.txt', 'w', encoding='utf-8') as f:
            for w in [s.main] + s.windows():
                for d in s.items(w):
                    top = d['h'] == w; x, y, r, b = d['rect']; extra = {k: v for k, v in d.items() if k not in ('h', 'cls', 'id', 'text', 'rect', 'style', 'parent', 'on')}
                    if w == s.main and not top and d['cls'] not in ('ThunderRT6Frame', 'ThunderRT6TextBox'): continue
                    f.write(f"{'== ' if top else '  '}{d['cls']} #{d['id']} {'' if d['on'] else 'off '}({x},{y},{r - x}x{b - y}) {d['text']!r} {extra or ''}\n"); bad |= bool(TERMS.search(d['text']))
        if picture: W.shot(f'{s.out}/{name}.png')
        if bad: raise Terms(name)
    def menu(s, i):
        if i in REFUSED or i not in s.known: raise Stop(f'menu item {i} is refused')
        s.free(); W.post(s.main, 0x111, i)
    def look_only(s, i):
        """opens a picture window, writes it down, and closes it with its own close box. True only if that worked and nothing else came up"""
        if i not in LOOK_ONLY: raise Stop(f'menu item {i} is not for looking')
        if s.windows(): raise Stop('another window is open')
        W.post(s.main, 0x111, i); w = s.popup(); s.keep(f'look-{i}')
        if not w or len(s.windows()) != 1 or W.cls(w) == '#32770': return False
        _, y0, x1, _ = W.rect(w); s.mouse(x1 - 22, y0 + 15); return bool(until(lambda: not s.windows(), 5))
    def popup(s, seconds=6, but=()):
        r = until(lambda: next((w for w in s.windows() if w not in but), None), seconds); time.sleep(0.4); return r
    def shut(s, limit=8):
        """closes every window on top, with Cancel or Exit when there is such a button, and never with Yes or OK"""
        for _ in range(limit):
            ws = s.windows()
            if not ws: return True
            w = next((w for w in ws if U.IsWindowEnabled(w)), ws[0]); buttons = {W.text(h).replace('&', '').strip().lower(): h for h in W.kids(w) if 'button' in W.cls(h).lower()}
            b = next((buttons[t] for t in ('no', 'cancel') if t in buttons), None)
            if b is None and W.cls(w) == '#32770' and len(buttons) == 1: b = next(iter(buttons.values()))
            if b: W.post(b, 0xF5)
            else: W.post(w, 0x10)
            until(lambda: not U.IsWindow(w) or not U.IsWindowVisible(w), 3)
        return not s.windows()
    def nodes(s):
        """the tree as (path, handle), in order, with everything opened"""
        out = []
        def walk(h, path):
            i = 0
            while h: p = path + (i,); out.append((p, h)); c = W.send(s.tree, 0x110A, 4, h); walk(c, p) if c else None; h = W.send(s.tree, 0x110A, 1, h); i += 1
        walk(W.send(s.tree, 0x110A, 0, 0), ()); return out
    def row(s, h):
        """scrolls an item of the tree into view; gives the middle of its line on the screen"""
        W.send(s.tree, 0x1114, 0, h); W.send(s.tree, 0x114, 6, 0); time.sleep(0.1); height = W.send(s.tree, 0x111C); y = 0; v = W.send(s.tree, 0x110A, 5, 0)
        while v and v != h: v = W.send(s.tree, 0x110A, 6, v); y += height
        if not v: raise Stop('tree item not visible')
        return W.rect(s.tree)[1] + y + height // 2, height
    def label(s, h): y, height = s.row(h); return F.Picture(*W.grab(W.rect(s.tree)[0] + 40, y - height // 2 + 1, 130, height - 2))
    def node(s, name):
        """clicks one item of the tree, known by its name. The refused item is also known by how it looks, taken at the start when no option was set"""
        nodes = dict(s.nodes()); path = named(nodes)[name]; h = nodes[path]
        if name in REFUSED_NODES or s.label(h) == s.refused: raise Stop('tree item is refused')
        y, _ = s.row(h); x0, _, x1, _ = W.rect(s.tree); depth = len(path) - 1
        if W.send(s.tree, 0x110A, 9, 0) == h: time.sleep(0.1)
        for x in (30 + 19 * depth, 12 + 19 * depth, 5 + 19 * depth):
            s.mouse(min(x0 + x, x1 - 10), y)
            if until(lambda: W.send(s.tree, 0x110A, 9, 0) == h or s.windows(), 1): time.sleep(0.4); s.loaded(); return
        raise Stop('tree item not selected')
    def loaded(s):
        """while the CPS fills a long list it shows a small window with the progress"""
        if not until(lambda: s.free() or not any(W.text(w) == 'Show Progress' for w in s.windows()), s.wait, 0.3): raise Stop('the list is still being filled')
    def mouse(s, x, y, double=False, right=False):
        U.SetForegroundWindow(s.main if not s.windows() else s.windows()[0]); U.SetCursorPos(x, y); time.sleep(0.05); a, b = (8, 16) if right else (2, 4); guard(x, y)
        for _ in range(2 if double else 1): U.mouse_event(a, 0, 0, 0, 0); U.mouse_event(b, 0, 0, 0, 0); time.sleep(0.03)
    def line(s, row, x=300, double=True):
        x0, y0, _, y1 = W.rect(s.grid)
        if y0 + 45 + 20 * row - 10 > y1: raise Stop(f'line {row} is not in view')
        s.mouse(x, y0 + 45 + 20 * row - 20, double)
    def back(s):
        """a list that was moved stays where it is, also when another one is chosen: goes to its first line"""
        if s.moved: s.line(1, double=False); time.sleep(0.2); press('ctrl', 'home'); time.sleep(0.2); s.rest(); s.moved = False
    def rest(s, seconds=180):
        """waits until a list that the arrow keys move has come to rest: the CPS works off thousands of keys one by one, and answers in between. Its line numbers have to stay the same for a second"""
        s.free(); x, y, _, b = W.rect(s.grid); take = lambda: W.grab(x, y + 30, 130, b - y - 30); end = time.time() + seconds; p = take(); since = time.time()
        while time.time() < since + 1:
            time.sleep(0.1); q = take()
            if q != p: p, since = q, time.time()
            if time.time() > end: raise Stop('the list does not come to rest')
        s.free()
    def edit(s, row, *keys):
        """selects a line of the list and presses keys of its own menu: delete, ctrl+c copy, x cut, v paste, i insert, u move up, d move down"""
        s.back(); s.line(row, double=False); time.sleep(0.2); press(*keys); time.sleep(0.4); return s.said()
    def offers(s, row):
        """opens the menu of a line by a right click: (text, whether it is grey) of its items, without the separators"""
        s.back(); s.line(row, double=False); time.sleep(0.2); x, y, _, _ = W.rect(s.grid); s.mouse(x + 300, y + 25 + 20 * row, right=True); q = until(lambda: next((h for h in W.top(s.pid) if W.cls(h) == '#32768'), None), 3)
        if not q: return []
        h = W.send(q, 0x1E1); out = []
        for i in range(U.GetMenuItemCount(h)):
            b = W.ctypes.create_unicode_buffer(300); U.GetMenuStringW(h, i, b, 300, 0x400); state = U.GetMenuState(h, i, 0x400)
            if not state & 0x800: out.append((b.value.replace('&', '').split('\t')[0], bool(state & 3)))
        return out
    def choose_item(s, row, name):
        """chooses an item of that menu by its text"""
        i = next((i for i, (t, grey) in enumerate(s.offers(row)) if t == name and not grey), None)
        if i is None: press('esc'); time.sleep(0.2); raise Stop(f'the menu of line {row} does not offer {name}')
        for _ in range(i + 1): press('down'); time.sleep(0.05)
        press('enter'); time.sleep(0.5); return s.said()
    def at(s, w, x, y, **k): a, b, _, _ = W.rect(w); s.mouse(a + x, b + y, **k); time.sleep(0.12)
    def button(s, w, name):
        """presses a real button of a window by its text"""
        b = next((h for h in W.kids(w) if 'button' in W.cls(h).lower() and W.text(h).replace('&', '').strip().lower() == name.lower()), None)
        if b is None: raise Stop(f'no button {name}')
        W.post(b, 0xF5); time.sleep(0.3)
    def file(s, path):
        """types the file name into an Open or Save window and presses its first button"""
        find = lambda: next(((x, h) for x in s.windows() if W.cls(x) == '#32770' for h in W.kids(x) if W.cls(h) == 'Edit' and U.GetDlgCtrlID(h) in (1001, 1148)), None)
        r = until(find, 15)
        if not r: raise Stop('no file window')
        time.sleep(0.6); w, e = r
        for _ in range(4):
            a, b, c, d = W.rect(e); s.mouse((a + c) // 2, (b + d) // 2); time.sleep(0.15); press('ctrl', 'a'); type_text(path); time.sleep(0.25)
            if W.text(e) == path: break
        else: raise Stop('the file name could not be typed')
        W.post(next(h for h in W.kids(w) if W.cls(h) == 'Button' and U.GetDlgCtrlID(h) == 1), 0xF5)
        if not until(lambda: not U.IsWindow(w) or not U.IsWindowVisible(w), 15): raise Stop('the file window stays')
    def box(s, text, press_button, seconds=20):
        """waits for a message box that must hold this text, and presses one of its buttons"""
        w = until(lambda: next((x for x in s.windows() if W.cls(x) == '#32770' and any(W.cls(h) == 'Static' and W.text(h) for h in W.kids(x))), None), seconds)
        if not w: raise Stop(f'no message box, expected: {text}')
        said = ' '.join(W.text(h) for h in W.kids(w) if W.cls(h) == 'Static').strip()
        if text not in said: raise Stop(f'another message box, expected: {text}, not {said!a}')
        s.button(w, press_button); until(lambda: not U.IsWindow(w) or not U.IsWindowVisible(w), 5); return said
    def said(s):
        """dismisses every message box and gives their texts. For the survey only"""
        out = []
        for _ in range(6):
            w = next((x for x in s.windows() if W.cls(x) == '#32770'), None)
            if not w: break
            out.append(' '.join(W.text(h) for h in W.kids(w) if W.cls(h) == 'Static').strip()); s.shut_one(w)
        if any('un-time error' in t for t in out): raise Crash(' / '.join(out))      # the CPS closes itself after this
        return out
    def shut_one(s, w):
        b = {W.text(h).replace('&', '').strip().lower(): h for h in W.kids(w) if W.cls(h) == 'Button'}
        t = next((b[k] for k in ('no', 'cancel', 'ok') if k in b), None); W.post(t, 0xF5) if t else W.post(w, 0x10); until(lambda: not U.IsWindow(w) or not U.IsWindowVisible(w), 3)
    def save(s, path): s.menu(5); s.file(path); s.box('Save File OK', 'OK', s.wait)
    def ticked(s, w, x, y):
        """whether the check box around this point has its mark"""
        a, b, _, _ = W.rect(w); p = F.Picture(*W.grab(a + x - 4, b + y - 4, 9, 9)); return sum(p.at(i, j)[0] < 100 for i in range(9) for j in range(9)) >= 6
    def options(s, names):
        """makes exactly these boxes of Tool > Options ticked; tells which were ticked before"""
        where = dict(gps=(50, 63), bluetooth=(50, 95), record=(50, 127), aprs=(50, 159), aprsrx=(50, 191), am=(226, 71), handset=(226, 103))
        s.menu(45); w = s.popup()
        before = [n for n in where if s.ticked(w, *where[n])]
        for n in where:
            if s.ticked(w, *where[n]) != (n in names): s.at(w, *where[n])
        after = [n for n in where if s.ticked(w, *where[n])]
        s.keep('options')
        if set(after) != set(names): raise Stop(f'options are {after}')
        s.button(w, 'OK'); until(lambda: not U.IsWindow(w) or not U.IsWindowVisible(w), 5); return before, s.said()
    def picture(s, w): x, y, r, b = W.rect(w); return F.Picture(*W.grab(x, y, r - x, b - y))
    def still(s, take, seconds=10):
        """a picture as soon as two in a row, a fifth of a second apart, are the same, without any key or click: what the CPS still draws isn't half done then"""
        end = time.time() + seconds; p = take()
        while True:
            time.sleep(0.2); q = take()
            if q == p: return q
            if time.time() > end: raise Stop('the picture does not come to rest')
            p = q
    def crop(s, w, f): a, b, _, _ = W.rect(w); _, x, y, cw, ch, _ = f; return F.Picture(*W.grab(a + x, b + y, cw, ch))
    def focus(s, w, f):
        """goes to a field without changing it"""
        if f[0] == 'combo':
            s.at(w, *f[5]); until(s.list, 1.5)                  # a long list takes time to open, and keys must not go into it
            for i in range(6):
                press('esc') if i < 2 else s.at(w, *f[5])       # Esc doesn't close it when the focus is elsewhere, but its arrow does
                if until(lambda: not s.list(), 0.7) and not until(s.list, 0.05): break
            else: raise Stop('the list stays open')
            time.sleep(0.05)
        elif f[0] in ('text', 'area'): s.at(w, f[1] + f[3] // 2, f[2] + min(f[4] // 2, 12))
        else: raise Stop('not a field to type in')
    def settle(s, w, f, old, seconds=0.25):
        """the field's picture once it is no longer the old one, or the old one after a while"""
        end = time.time() + seconds
        while time.time() < end:
            if not F.alike(s.crop(w, f), old): time.sleep(0.015); return s.crop(w, f)
            time.sleep(0.008)
        return old
    def ends(s, w, f, same=False):
        """pictures of the last and the first choice; stands on the first one then. An arrow key past an end would leave the field and change its neighbour, so none is ever pressed there.
        If both look the same, a key was lost, or the list has one choice only, which is so if same is true"""
        for _ in range(4):
            s.focus(w, f); press('end'); time.sleep(0.12); last = s.crop(w, f); press('home'); time.sleep(0.12); first = s.crop(w, f)
            if same or not F.alike(last, first): return last, first
            time.sleep(0.2)
        raise Stop('the list does not go to its ends')
    def person(s, n):
        """opens the window of line n of the Digital Contact List: the list is shown in parts of 20000 lines, and in a part the line is reached by keys. The title of the window tells the number of its line, so it can't be another one"""
        page = 20000; s.node(f'Digital Contact List {(n - 1) // page + 1}'); s.free(); time.sleep(0.5); s.line(1, double=False); time.sleep(0.3); press('ctrl', 'home'); time.sleep(0.3); base = (n - 1) // page * page; at = base + 1; step = 0
        def number():
            s.loaded(); press('enter'); w = until(lambda: next((x for x in s.windows() if W.text(x) != 'Show Progress'), None), 20); time.sleep(0.4); t = W.text(w) if w else ''
            if not t.startswith('Digital Contact Edit---'): s.keep('stopped-person'); raise Stop(f'the window of line {n} did not open: {t!a}')
            return w, int(t.split('---')[1])
        if n - at > 200:
            press('pgdn'); s.free(); w, k = number(); s.shut(); step = k - at; at = k
            if not 0 < step < 100: raise Stop(f'one page down goes {step} lines')
            for _ in range(5):
                for i in range((n - at) // step): press('pgdn'); s.free() if i % 20 == 19 else None
                s.free(); w, at = number(); s.shut()
                if 0 <= n - at < step: break
        for i in range(abs(n - at)): press('down' if n > at else 'up'); s.free() if i % 20 == 19 else None
        s.free(); time.sleep(0.3); s.list_picture = s.still(lambda: W.grab(*(W.rect(s.main)[:2]), 1900, 1020)); w, at = number()
        if at != n: s.keep('stopped-person'); raise Stop(f'line {at} came up, not {n}')
        s.moved = True; s.opened.append(('digital', n)); U.SetCursorPos(W.rect(w)[0] + 90, W.rect(w)[1] + 12); time.sleep(0.05); return w
    def walk(s, w, f, limit=1300):
        """pictures of every choice of a combo box, from the first to the last"""
        last, now = s.ends(w, f, True); rows = [now]
        while not F.alike(now, last):
            if len(rows) >= limit: raise Stop('the last choice does not come')
            press('down'); n = s.settle(w, f, now)
            if F.alike(n, now): raise Stop(f'stuck at choice {len(rows)}')
            rows.append(n); now = n
        return rows
    def choose(s, w, f, i, of):
        """takes choice i of a list that must have so many: a short one with the mouse in the opened list, a long one with the keyboard"""
        if not 0 <= i < of: raise Stop('no such choice')
        if of > 8:
            last, now = s.ends(w, f); key, n = ('down', i) if i <= of // 2 else ('up', of - 1 - i)
            if key == 'up':
                press('end'); time.sleep(0.12); now = s.crop(w, f)
                if not F.alike(now, last): raise Stop('the last choice does not come')
            for k in range(n):                               # every step has to show
                press(key); new = s.settle(w, f, now, 0.6)
                if F.alike(new, now): raise Stop(f'a key was lost at step {k + 1} of {n}')
                now = new
        else: s.pick(w, f, i, of)
    def tone(s, w, f, value):
        """a DCS code, D000N to D777N, then D000I to D777I. The list may jump back to the code that the channel had, a moment after it came up, so its ends have to look the same twice before the way is counted. The box can't be read by the clipboard; make.py compares the code with the export"""
        for left in range(4, 0, -1):
            try:
                for _ in range(6):
                    a = s.ends(w, f); time.sleep(0.5); b = s.ends(w, f)
                    if F.alike(a[0], b[0]) and F.alike(a[1], b[1]): return s.choose(w, f, int(value[1:4], 8) + 512 * (value[4] == 'I'), 1024)
                raise Stop('the ends of the list change')
            except Crash: raise
            except Stop:
                if left == 1: raise
                time.sleep(0.5)
    def pick(s, w, f, i, of):
        """opens the list and clicks its choice i. A list opens with 8 lines of 16 pixels at most, so its height tells how many choices there are"""
        s.at(w, *f[5]); q = until(s.list, 1.5)
        if not q: raise Nothing('no list opens')
        time.sleep(0.08); s.item(q, i, of)
    def item(s, q, i, of):
        """clicks choice i of an opened list"""
        a, b, x, y = W.rect(q)
        if abs(y - b - 16 * of - 2) > 3: press('esc'); raise Stop(f'the list has {(y - b - 2) / 16} choices, not {of}')
        U.SetCursorPos(x - 24, b + 16 * i + 9); time.sleep(0.06); s.hover(q, i); guard(x - 24, b + 16 * i + 9); U.mouse_event(2, 0, 0, 0, 0); U.mouse_event(4, 0, 0, 0, 0)
        if not until(lambda: not s.list(), 1.5): raise Stop('the list stays open')
        time.sleep(0.08)
    def hover(s, q, i):
        """waits until the line under the mouse is the highlighted one, so that a click takes that one"""
        a, b, x, y = W.rect(q)
        if not until(lambda: F.Picture(*W.grab(a + 2, b + 16 * i + 2, x - a - 22, 14)).rgb.count(b'\x00\x78\xd4') > 200, 1, 0.02): raise Stop(f'line {i + 1} of the list is not highlighted')
    def clear(s, area=False):
        """empties a text box. Boxes that take digits only don't take Ctrl+A, but these keys work in all of them"""
        if area: press('ctrl', 'home'); press('ctrl', 'shift', 'end')
        else: press('home'); press('shift', 'end')
        press('delete')
    def seek(s, w, f, i):
        """takes choice i of a list box that also takes text, where Home and End don't choose: up until nothing moves, then i times down. The one key too many leaves the field, so it is entered again"""
        s.focus(w, f); now = s.crop(w, f)
        for _ in range(1300):
            press('up'); n = s.settle(w, f, now, 0.4)
            if F.alike(n, now): break
            now = n
        s.focus(w, f); time.sleep(0.05); now = s.crop(w, f)
        for k in range(i):
            press('down'); n = s.settle(w, f, now, 0.6)
            if F.alike(n, now) and k: raise Stop(f'the list ends at choice {k}')
            now = n
    def cell(s, w, x, y, value):
        """gives a cell of a table inside a window a value: text is typed, (number, how many) is a choice of the list that a double click opens"""
        s.at(w, x, y); time.sleep(0.1); s.at(w, x, y, double=True); time.sleep(0.25)
        if isinstance(value, dict) and 'contact' in value: s.contact(value['contact'])
        elif isinstance(value, dict):                         # a list whose length depends on the codeplug: a line at this share of it
            q = until(s.list, 1.5)
            if not q: raise Stop('no list in the cell')
            _, a, _, b = W.rect(q); n = round((b - a - 2) / 16); s.item(q, int(value['any'] * n), n)
        elif isinstance(value, (tuple, list)):
            q = until(s.list, 1.5)
            if not q: raise Stop('no list in the cell')
            if value[1] > 8: press('home'); press('down', times=value[0]); press('enter'); time.sleep(0.1)
            else: s.item(q, *value)
        else: s.clear(); type_text(value)
        press('tab'); time.sleep(0.15); return s.said()
    def reach(s, w, g, line, bottom, col=None):
        """brings a line of a table inside a window into view, further down than the one before: (its height in the window, the last line that shows now)"""
        x = g['x'][col or next(iter(g['x']))]; last = g['y'] + 19 * (g['shows'] - 1)
        if line <= bottom: return last - 19 * (bottom - line), bottom
        s.at(w, x, last); time.sleep(0.1)
        for _ in range(line - bottom): press('down'); time.sleep(0.04)
        time.sleep(0.15); return last, line
    def entry(s, w, x, y, value, keys=False):
        """gives a cell of a table a value, like cell, and tells what it took: the text that stands in the cell then, or which choice of how many. The table of 5Tone takes real keys only, and its text can't be read there"""
        s.at(w, x, y); time.sleep(0.1); s.at(w, x, y, double=True); time.sleep(0.25)
        if isinstance(value, dict) and 'contact' in value: s.contact(value['contact']); took = value
        elif isinstance(value, str) and keys: key_text(value); time.sleep(0.05); took = value
        elif isinstance(value, str):
            s.clear(); type_text(value); time.sleep(0.05); press('home'); press('shift', 'end'); clipboard(True); press('ctrl', 'c'); time.sleep(0.08); took = clipboard()
        else:
            q = until(s.list, 1.5)
            if not q: raise Stop('no list in the cell')
            _, a, _, b = W.rect(q); n = round((b - a - 2) / 16); i, of = (value['at'], None) if isinstance(value, dict) else value      # a list shows 8 lines at most
            if of and min(of, 8) != n: raise Stop(f'the list has {n} choices, not {of}')
            if i < 0 and n < 8: i += n
            if n < 8 and not 0 <= i < n: raise Stop(f'the list has {n} choices only')
            if n < 8: s.item(q, i, n)
            else: press('home'); press('down', times=i); press('enter'); time.sleep(0.1)
            took = [i, of or n]
        press('tab'); time.sleep(0.15); return s.said(), took
    def nth(s, w, name, label, i):
        """choice i of a list whose length depends on the codeplug, from the end if i is negative: (number, how many)"""
        f = s.field(w, name, label)
        if not f or f[0] != 'combo': raise Stop(f'{label} is not a list that can be used now')
        n = s.count(w, f)
        if n >= 8: n = len(s.walk(w, f))
        k = i if i >= 0 else n + i
        if not 0 <= k < n: raise Stop(f'{label} has {n} choices only')
        return [k, n]
    def friend(s, number):
        """in the open Friend List window: looks for a DMR ID and takes the contact over"""
        w = s.windows()[0]; s.at(w, 200, 69); s.clear(); type_text(number); time.sleep(0.1); s.button(w, 'Search'); said = s.said(); s.at(w, 80, 172); time.sleep(0.2); s.button(w, 'Add'); return said + s.said()
    def members(s, w):
        """in the open Friend List window: how many friends the list shows, by its picture: dark letters, or the blue of the chosen line"""
        return sum(any(min(p.at(i, j)) < 100 for i in range(p.w) for j in range(p.h)) for p in (s.crop(w, ('', 345, 56 + 17 * k, 30, 12, None)) for k in range(22)))
    def far_friend(s, number):
        """like friend, for a long list, in which the search takes its time: the contact has to be found, and there has to be one friend more afterwards"""
        w = s.windows()[0]; before = s.members(w); s.at(w, 200, 69); s.clear(); type_text(number); time.sleep(0.1); s.button(w, 'Search'); s.free(); time.sleep(0.3); said = s.said()
        if said: raise Stop(f'{number}: {said}')
        s.at(w, 80, 172); time.sleep(0.3); s.found = s.picture(w); s.button(w, 'Add'); s.free(); said = s.said()
        if said or not until(lambda: s.members(w) == before + 1, 10): raise Stop(f'{number} is no friend: {said}, {before} before, {s.members(w)} now')
    def contact(s, i):
        """takes contact number i of the Contact Selection window, which shows them in rows of six; 0 is Off"""
        q = until(lambda: next((x for x in s.windows() if W.text(x) == 'Contact Selection'), None), 3)
        if not q: raise Stop('no window to choose a contact')
        g = next(h for h in W.kids(q) if 'Grid' in W.cls(h)); a, b, _, _ = W.rect(g); time.sleep(0.2); s.mouse(a + 98 + 195 * (i % 6), b + 9 + 20 * (i // 6), double=True)
        if not until(lambda: not U.IsWindow(q) or not U.IsWindowVisible(q), 3): raise Stop('the window to choose a contact stays')
    def list(s): return next((h for h in W.top(s.pid) if W.cls(h).startswith('F3 MdcPopup')), None)
    def tab(s, w, name, bt=True):
        """chooses a tab of Optional Setting. The row of the chosen tab moves to the bottom, the others follow in turn; the window opens at GPS/Ranging"""
        order = ['Work Mode'] + ['BT'] * bt + ['STE', 'AM/FM', 'Power Save', 'Key Function', 'Other', 'Digital Func', 'Power-on', 'Alert Tone', 'Display', 'GPS/Ranging', 'VFO Scan', 'Auto repeater', 'Record', 'Volume/Audio', 'Alert Tone 1']
        rows = [order[i:i + 8] for i in range(0, len(order), 8)]; n = len(rows); find = lambda t: next((r, k.index(t)) for r, k in enumerate(rows) if t in k)
        if getattr(s, 'tabs_of', None) != w: s.tabs_of, s.tab_row = w, find('GPS/Ranging')[0]
        r, i = find(name); up = (r - s.tab_row) % n; bottom = 93 if n == 3 else 73
        s.at(w, 72 + 87 * i + 10 * up, bottom - 20 * up); s.tab_row = r; time.sleep(0.25)
    def open(s, name, row=1):
        """opens a window by its name in the table, for a record by its line in the list"""
        node, record, title = T.PLACES[name]; s.node(node)
        if record:
            time.sleep(0.4)
            s.moved = s.moved or row > 41; s.back()             # 41 lines are in view. To one further down the arrow keys go, and then it is the last one in view
            if row > 41: press('down', times=row - 1); s.rest(); time.sleep(0.4)
            s.moved = row > 41; s.line(min(row, 41))
        w = s.popup(30 if record else 6); want = f'{title}---{VFO.get(row, row) if name == "channel" else row}' if record else title; whole = not record or row > 41 or name in ('channel', 'am')      # on a slow runner a window can take its time
        if not w or not until(lambda: W.text(w) == want if whole else W.text(w).startswith(f'{title}---'), 3): s.keep('stopped-' + name); raise Stop(f'window of {name} did not open')
        s.opened.append((name, row))
        if name == 'gpsdeg': s.at(w, 298, 123); time.sleep(0.3)      # its second tab, with the place in decimal degrees
        U.SetCursorPos(W.rect(w)[0] + 90, W.rect(w)[1] + 12); time.sleep(0.05); return w      # lists mark the line under the mouse, which looks like a field
    def labels(s, w, name):
        """the fields of an open window by their labels; name is a window or a tab of Optional Setting. A field that the table doesn't have stops the script"""
        where = T.OPTIONAL.get(name) or T.WINDOWS[name]; lines = T.LINES.get(name, []); out = {}
        known = lambda f: next((c[y] for x, c in where.items() for y in c if abs(x - f[1]) <= 1 and abs(y - f[2]) <= 1), None); found = F.fields(s.picture(w)); out = {known(f): f for f in found if known(f)}
        for f in found:
            if known(f) or any_of(f, out.values()): continue      # letters of a text can look like a small box inside its field
            if not any(min(xs) - 2 <= f[1] <= max(xs) + 90 and top - 3 <= f[2] <= top + step * (n + 1) for xs, top, step, n, _ in lines): raise Stop(f'unknown field in {name} at {f[1:3]}')
        return out
    def field(s, w, name, label):
        """one field as it is now, looked for at its place only"""
        where = T.OPTIONAL.get(name) or T.WINDOWS[name]; x, y = next((x, y) for x, c in where.items() for y, t in c.items() if t == label); a, b, r, e = W.rect(w); x0, y0 = max(x - 5, 0), max(y - 5, 0)
        for _ in range(4):                                    # a box that is just being drawn doesn't look like one
            p = F.Picture(*W.grab(a + x0, b + y0, min(640, r - a - x0), min(90 if label in T.TALL else 34, e - b - y0)))
            f = next((f for f in F.fields(p) if abs(f[1] + x0 - x) <= 1 and abs(f[2] + y0 - y) <= 1), None)
            if f: break
            time.sleep(0.12)
        return f and (f[0], f[1] + x0, f[2] + y0, f[3], f[4], f[5] and (f[5][0] + x0, f[5][1] + y0))
    def put(s, w, name, label, value):
        """gives a field a value: a choice by its text (or by number, as (number, how many), in lists that depend on others), True or False a tick, a text is typed, also into the list boxes that take text. Gives what the CPS says"""
        s.text = None; f = s.field(w, name, label)
        if not f: raise Stop(f'{name} has no {label} now')
        if f[0] == 'off': raise Stop(f'{label} is greyed out')
        if f[0] == 'check':
            x, y = f[1] + 4, f[2] + 4
            if s.ticked(w, x, y) != value: s.at(w, x, y)
            if s.ticked(w, x, y) != value: raise Nothing(f'{label} could not be ticked')
        elif f[0] == 'combo' and label not in T.EDITABLE:
            if isinstance(value, (tuple, list)): s.choose(w, f, *value)
            else:
                c = K.CHOICES[name][label]; n = len(c)
                if label in K.SHORTER:
                    n = s.count(w, f)
                    if n not in (len(c), K.SHORTER[label]): raise Stop(f'{label} has {n} choices')
                    if n < len(c) and c.index(value): raise Stop(f'{label} has {n} choices only')      # the second one depends on other settings then
                s.choose(w, f, c.index(value), n)
        elif f[0] == 'combo' and name == 'aes': return s.number(w, f, value)
        elif label in ('Decode Tone', 'Encode Tone'): s.tone(w, f, value)
        elif f[0] == 'combo' and isinstance(value, int): s.seek(w, f, value)
        else:
            for way in (type_text, key_text, paste):         # every text is read back at once
                s.at(w, f[1] + 12, f[2] + 9) if f[0] == 'combo' else s.focus(w, f)      # not by the arrow: a list of 1024 tones may open late and take the keys
                s.clear(f[0] == 'area'); before = s.look(w, f)
                try: way(value)
                except Nothing: continue
                time.sleep(0.05); after = s.look(w, f); s.text = s.text_in(w, f)
                if s.text == value or not value.strip() or not F.alike(before, after): break      # a box that can't be used now keeps what it shows
            else: raise Nothing(f'{label} takes nothing')
        if (name, label) == ('gpsroam', 'Latitude Degree'): s.focus(w, s.field(w, name, 'Radius'))      # leaving the minutes, which come next, puts the degrees back to what they were, so the focus must not go there
        else: press('tab')
        time.sleep(0.1); return s.said()
    def count(s, w, f):
        """how many lines an opened list shows: 8 stands for 8 or more"""
        s.at(w, *f[5]); q = until(s.list, 1.5)
        if not q: raise Nothing('no list opens')
        _, b, _, y = W.rect(q); time.sleep(0.08); press('esc'); time.sleep(0.1); return round((y - b - 2) / 16)
    def text_in(s, w, f):
        """the text of a box, by the clipboard"""
        s.at(w, f[1] + 12, f[2] + 9); press('ctrl', 'home') if f[0] == 'area' else press('home'); press('ctrl', 'shift', 'end') if f[0] == 'area' else press('shift', 'end'); clipboard(True); press('ctrl', 'c'); time.sleep(0.08); return clipboard()
    def look(s, w, f):
        """how a box looks with nothing selected and the text cursor at its end"""
        press('ctrl', 'end') if f[0] == 'area' else press('end'); time.sleep(0.08); return s.crop(w, f)
    def number(s, w, f, value):
        """the number of an AES key. The box empties itself when a number is typed, and a number in use brings up a message: the opened list is clicked, then the arrow key goes on, and the box is read"""
        n = int(value); said = []
        if (s.text_in(w, f) or '').strip() == str(n): return said      # it is there already, and choosing it again counts as a repeat
        for first in [k for k in range(min(n, 7), 0, -1)]:   # a number in use brings up a message and turns into Off
            s.at(w, *f[5]); q = until(s.list, 1.5)
            if not q: raise Stop('no list opens')
            time.sleep(0.1); a, b, x, y = W.rect(q)
            try: s.item(q, first, round((y - b - 2) / 16))
            except Stop:
                if not s.asked(): raise
            said += s.said() if s.asked() else []; now = (s.text_in(w, f) or '').strip()
            if now.isdigit(): break
        else: raise Stop('no free number to start from')
        s.focus(w, f)
        for _ in range(abs(n - int(now))): press('down' if n > int(now) else 'up'); time.sleep(0.05); said += s.said() if s.asked() else []
        got = s.text_in(w, f)
        if (got or '').strip() != str(value) and not s.jump(w, f, n): raise Stop(f'the number is {got!a}')
        press('tab'); time.sleep(0.1); return said + s.said()
    def jump(s, w, f, n):
        """the way to a number past those in use: eight at a time in the opened list, then one by one, from each start until no number in use is in the way"""
        for first in range(1, min(n, 7) + 1):
            for pages, times in ((0, 0), ((n - first) // 8, (n - first) % 8)):
                s.at(w, *f[5]); q = until(s.list, 1.5)
                if not q: raise Stop('no list opens')
                time.sleep(0.1); a, b, x, y = W.rect(q)
                if not pages and not times:
                    try: s.item(q, first, round((y - b - 2) / 16))
                    except Stop:                              # a number in use brings up a message
                        if not s.asked(): raise
                else: press('pgdn', times=pages) if pages else None; press('enter'); time.sleep(0.1); s.said(); press('down', times=times) if times else None
                time.sleep(0.15); s.said(); now = (s.text_in(w, f) or '').strip()
                if now == str(n): return True
                if now != str(first): break
        return False
    def greyed(s, w, f):
        """whether a tick or a text box can't be used now: the label right of a tick, or the text in a box, is grey then. An empty box can't tell"""
        a, b, _, _ = W.rect(w); p = F.Picture(*W.grab(a + f[1] + 14, b + f[2] - 2, 40, 13)) if f[0] == 'check' else s.crop(w, f); return F.grey(p)
    def any(s, w, name, label, u):
        """a choice of a list whose length depends on the codeplug, at u of the way through the lines that show: (number, how many), or None if there is nothing to choose"""
        f = s.field(w, name, label)
        if not f or f[0] != 'combo': return None
        s.at(w, *f[5]); q = until(s.list, 1.5)
        if not q: return None
        a, b, x, y = W.rect(q); n = round((y - b - 2) / 16); time.sleep(0.08); press('esc'); time.sleep(0.1)
        if n < 2: return None                               # nothing to choose: the only line is empty or held already
        if n < 8 or (name, label) == ('gpsroam', 'Zone'): return [min(int(u * n), n - 1), n]      # Home and End only move the text cursor in the list of zones, so one of the 8 lines that show is taken
        n = len(s.walk(w, f)); return [min(int(u * n), n - 1), n]
    def ok(s, w):
        """presses OK and waits until the window is gone; gives what the CPS says"""
        s.button(w, 'OK'); until(lambda: not U.IsWindow(w) or not U.IsWindowVisible(w) or len(s.windows()) > 1, 6); said = s.said(); until(lambda: not U.IsWindowVisible(w), 3)
        if U.IsWindow(w) and U.IsWindowVisible(w): raise Stop(f'the window stays after OK, said: {said!a}')
        return said
    def load(s, path):
        s.menu(3); q = until(lambda: next((x for x in s.windows() if W.cls(x) == '#32770' and any(W.text(h) for h in W.kids(x))), None), 15); time.sleep(0.1)
        if q and any('File has been modify' in W.text(h) for h in W.kids(q)): s.asked_on.append(s.box('File has been modify', 'No'))      # some files count as changed as soon as they are open
        s.file(path); s.box('Load File OK', 'OK', s.wait)
    def exports(s, folder):
        """Export All into an empty folder"""
        os.makedirs(folder); s.menu(39); w = s.popup(60); s.button(w, 'Export All(Default CSV FileName)'); s.file(folder + '\\all.LST'); s.box('Export &All', 'Yes'); s.box('Export Complete!', 'OK', s.wait); s.gone(w)
    def imports(s, lst):
        """Import From File List; gives what the CPS says before "Import Complete!\""""
        s.menu(38); s.box('new version CPS', 'OK'); w = s.popup(60); s.button(w, 'Import From File List'); s.file(lst); s.box('Import From File &List', 'Yes'); said = []; full = until(lambda: s.windows() and s.asked(), 5)
        if not full: s.keep('import-list'); s.button(w, 'Import')
        while True:
            b = until(s.asked, s.wait)
            if not b: raise Stop(f'the import says nothing more: {said[-3:]}')
            t = ' '.join(W.text(h) for h in W.kids(b) if W.cls(h) == 'Static').strip(); buttons = [W.text(h).replace('&', '') for h in W.kids(b) if W.cls(h) == 'Button']; said.append(t)
            if len(said) < 4: s.keep('import-box')
            if buttons != ['OK'] or len(said) > 200: raise Stop(f'the import asks: {said[-3:]} {buttons}')
            s.shut_one(b)
            if t == 'Import Complete!': break
        s.gone(w); return said[:-1]
    def asked(s): return next((x for x in s.windows() if W.cls(x) == '#32770'), None)
    def gone(s, w):
        """the export and import windows close themselves, or else are closed with their button"""
        shown = lambda: U.IsWindow(w) and U.IsWindowVisible(w)
        if until(lambda: not shown(), 2) is not True:
            def close():                                     # while the CPS works through thousands of channels its windows give no text, so the button isn't found at once
                if not shown(): return True
                try: s.button(w, 'Close'); return True
                except Stop: return False
            if not until(close, s.wait, 0.5): raise Stop('the window has no button Close')
        if not until(lambda: not s.windows(), s.wait): raise Stop('a window stays open')
        s.free()
    def free(s, seconds=None):
        """waits until the CPS answers again: it doesn't while it is at work"""
        def answers():
            if not s.alive(): raise Stop('the CPS is gone')
            try: W.send(s.main, 0, ms=1000); return True
            except W.NoAnswer: return False
        if not until(answers, seconds or s.wait): raise Stop('the CPS does not answer')
    def alive(s): return s.p.poll() is None
