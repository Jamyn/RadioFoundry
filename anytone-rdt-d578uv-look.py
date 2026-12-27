# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""look.py <program> <output folder> <what>: opens windows of the CPS one after another and writes them down. It saves nothing. Texts and pictures go to the folder, not to the log."""
import importlib, os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); C = importlib.import_module('anytone-rdt-d578uv-cps')
def menus(c, ids):
    for i in ids:
        c.menu(i); w = c.popup(); c.keep(f'menu-{i}'); print('menu', i, 'window' if w else 'none', 'closed' if c.shut() else 'STILL OPEN')
def tree(c, part, parts):
    nodes = c.nodes(); print('tree items:', len(nodes))
    with open(f'{c.out}/nodes.txt', 'w') as f: f.writelines('.'.join(map(str, p)) + '\n' for p, _ in nodes)
    for n, (p, h) in enumerate(nodes):
        if n % parts != part or p in C.REFUSED_NODES: continue
        name = 'node-' + '-'.join(map(str, p)); c.node(h); time.sleep(0.7); c.keep(name)
        if c.windows(): print(name, 'opens a window', c.shut()); continue
        c.cell(1); w = c.popup(2.5)
        if w: c.keep(name + '-row1')
        print(name, 'row opens a window' if w else '-', c.shut())
import hashlib, glob
def digest(path): d = open(path, 'rb').read(); return f'{len(d)} bytes, SHA-256 {hashlib.sha256(d).hexdigest()}'
def files(since):
    out = []
    for root in ('C:\\Anytone', os.environ['USERPROFILE'] + '\\Documents', os.environ['RUNNER_TEMP'] + '\\x'):
        for d, _, fs in os.walk(root): out += [os.path.join(d, f) for f in fs if os.path.getmtime(os.path.join(d, f)) > since]
    return out
def x_keys(c):
    """which keys work in a combo box and a check box, and whether the clipboard gives the text"""
    c.node(dict(c.nodes())[(0, 0, 8)]); w = c.popup(); c.keep('open')
    for name, x, y in (('time zone', 400, 186), ('mode', 400, 340)):
        c.at(w, x, y); time.sleep(0.4); c.keep(name + '-clicked'); print([(W.cls(t), W.rect(t)) for t in C.W.top(c.pid)])
        C.press('esc'); C.press('home'); time.sleep(0.2); c.keep(name + '-home'); C.press('down', times=2); time.sleep(0.2); c.keep(name + '-down2')
        C.clipboard(True); C.press('ctrl', 'c'); time.sleep(0.2); print(name, 'copied:', C.clipboard() is not None); C.press('end'); time.sleep(0.2); c.keep(name + '-end')
    for name, x in (('tab-1', 60), ('tab-2', 150)): c.at(w, x, 70); time.sleep(0.3); c.keep(name)
def x_text(c):
    """typing into a text box, copying it back, saving, opening and reading again"""
    d = os.environ['RUNNER_TEMP'] + '\\x'; os.makedirs(d, exist_ok=True)
    c.menu(5); c.file(d + '\\a.rdt'); time.sleep(1); c.keep('saved-a'); print('a:', digest(d + '\\a.rdt'), W.text(c.main)[-40:].count('a.rdt'))
    c.node(dict(c.nodes())[(0, 0, 0)]); c.cell(1); w = c.popup(); c.at(w, 100, 43 + 5); c.at(w, 260, 48); C.press('ctrl', 'a'); C.press('home'); C.press('shift', 'end'); C.type_text('PILOT NAME 1'); time.sleep(0.2); c.keep('typed')
    C.press('home'); C.press('shift', 'end'); C.clipboard(True); C.press('ctrl', 'c'); time.sleep(0.2); print('copied back:', C.clipboard() == 'PILOT NAME 1')
    c.at(w, 330, 83); c.keep('checked'); print([(b, W.rect(h)) for h in W.kids(w) for b in [W.text(h)] if 'Button' in W.cls(h)])
    c.button(w, 'OK'); time.sleep(0.5); c.keep('after-ok'); c.shut(); c.menu(5); c.file(d + '\\b.rdt'); time.sleep(1); c.keep('saved-b'); print('b:', digest(d + '\\b.rdt'))
    c.menu(3); time.sleep(0.5); c.keep('before-open'); c.file(d + '\\a.rdt'); time.sleep(2); c.keep('opened-a'); print('alive', c.alive(), U_ok(c))
    c.menu(3); time.sleep(0.5); c.file(d + '\\b.rdt'); time.sleep(2); c.keep('opened-b'); c.menu(5); c.file(d + '\\b2.rdt'); time.sleep(1); print('b2:', digest(d + '\\b2.rdt'))
def U_ok(c): return bool(W.U.IsWindow(c.main))
def x_export(c):
    """what the export writes"""
    d = os.environ['RUNNER_TEMP'] + '\\x'; os.makedirs(d, exist_ok=True); t = time.time(); c.menu(39); w = c.popup(); c.button(w, 'Export All(Default CSV FileName)'); time.sleep(2); c.keep('all')
    if any(W.cls(x) == '#32770' for x in c.windows()): c.file(d + '\\all.csv') ; time.sleep(3); c.keep('all-named')
    c.shut(1); time.sleep(1); c.keep('all-end')
    for f in files(t): print('new file:', os.path.basename(f), os.path.getsize(f))
    for f in files(t):
        if f.lower().endswith(('.csv', '.lst', '.txt')): open(f'{c.out}/export-{os.path.basename(f)}.txt', 'wb').write(open(f, 'rb').read())
def x_pictures(c):
    """looks at the picture windows, one after another, and stops at the first that does not close with its close box"""
    for i in sorted(C.LOOK_ONLY):
        ok = c.look_only(i); print('look only', i, 'closed' if ok else 'NOT CLOSED, stopping'); c.keep(f'after-{i}')
        if not ok: break
def x_new(c):
    c.menu(2); time.sleep(3); print('alive', c.alive(), 'same window', U_ok(c), [(W.cls(t), W.rect(t)) for t in W.top(c.pid)]); W.shot(c.out + '/new.png')
def x_grids(c):
    """the items that did not switch the list"""
    for name, p in (('zone', (0, 0, 1)), ('fm', (0, 0, 5)), ('channel', (0, 0, 0)), ('contact', (0, 1, 1))):
        c.node(dict(c.nodes())[p]); time.sleep(0.8); c.keep(name); c.cell(1); c.popup(2); c.keep(name + '-row'); print(name, [W.text(x) for x in c.windows()]); c.shut()
def x_screen(c):
    print('screen', C.screen(1920, 1080)); c.keep('big'); c.node(dict(c.nodes())[(0, 0, 0)]); c.cell(1); c.popup(); c.keep('big-channel')
def main():
    exe, out, what = sys.argv[1:4]; c = C.Cps(exe, out); print('main window up')
    try:
        if what == 'menus-a': menus(c, (11, 29, 40, 41, 45, 44, 38, 39))
        elif what == 'menus-b': menus(c, (68, 48, 49, 50, 51, 52, 53, 5, 3, 2))
        elif what.startswith('x-'): globals()[what.replace('-', '_')](c)
        elif what.startswith('tree-'): tree(c, *map(int, what.split('-')[1:]))
    except C.Terms as e: print('terms are shown in', e); sys.exit(3)
    except Exception: c.keep('failed'); traceback.print_exc(); sys.exit(1)
    finally: c.close()
if __name__ == '__main__': main()
