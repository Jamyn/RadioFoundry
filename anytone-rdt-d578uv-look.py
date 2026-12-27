# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""look.py <program> <output folder> <what>: opens windows of the CPS one after another and writes them down. It saves nothing. Texts and pictures go to the folder, not to the log."""
import importlib, os, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); C = importlib.import_module('anytone-rdt-d578uv-cps'); W = C.W; F = C.F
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
def folder(): d = os.environ['RUNNER_TEMP'] + '\\x'; os.makedirs(d, exist_ok=True); return d
def channel(c, row=1): c.node(dict(c.nodes())[(0, 0, 0)]); c.cell(row); return c.popup()
def x_text(c):
    """typing into a text box, copying it back, saving, opening and reading again"""
    d = folder(); c.save(d + '\\a.rdt'); print('a:', digest(d + '\\a.rdt')); c.save(d + '\\a2.rdt'); print('a2:', digest(d + '\\a2.rdt'))
    w = channel(c); c.at(w, 260, 45); C.press('ctrl', 'a'); C.clipboard(True); C.press('ctrl', 'c'); time.sleep(0.2); print('copied: ctrl+a', C.clipboard() == 'Channel 1')
    C.type_text('PILOT NAME 1'); time.sleep(0.2); C.press('ctrl', 'a'); C.clipboard(True); C.press('ctrl', 'c'); time.sleep(0.2); print('copied back:', C.clipboard() == 'PILOT NAME 1'); c.at(w, 326, 81); c.keep('typed')
    c.button(w, 'OK'); time.sleep(0.7); c.keep('after-ok'); print('box:', c.said()); c.save(d + '\\b.rdt'); print('b:', digest(d + '\\b.rdt'))
    c.menu(3); time.sleep(0.7); c.keep('before-open'); c.file(d + '\\a.rdt'); time.sleep(2); c.keep('opened-a'); print('box:', c.said(), 'alive', c.alive()); c.save(d + '\\a3.rdt'); print('a3:', digest(d + '\\a3.rdt'))
    c.menu(3); c.file(d + '\\b.rdt'); time.sleep(2); print('box:', c.said()); w = channel(c); c.keep('opened-b'); c.shut(); c.save(d + '\\b2.rdt'); print('b2:', digest(d + '\\b2.rdt'))
def x_export(c):
    """what the export writes"""
    d = folder(); c.save(d + '\\a.rdt'); c.menu(39); w = c.popup(); c.button(w, 'Export All(Default CSV FileName)'); c.file(d + '\\all.LST'); c.box('Export &All', 'Yes'); time.sleep(5); c.keep('all'); print('box:', c.said()); c.shut()
    for f in sorted(os.listdir(d)): print('new file:', f, os.path.getsize(d + '\\' + f))
    for f in os.listdir(d):
        if f.lower().endswith(('.csv', '.lst')): open(f'{c.out}/export-{f}.txt', 'wb').write(open(d + '\\' + f, 'rb').read())
    c.menu(38); c.box('new version CPS', 'OK'); c.popup(); c.keep('import')
def x_grids(c):
    """the items that did not switch the list"""
    for name, p in (('zone', (0, 0, 1)), ('fm', (0, 0, 5)), ('channel', (0, 0, 0)), ('contact', (0, 1, 1))):
        c.node(dict(c.nodes())[p]); time.sleep(0.8); c.keep(name); c.cell(1); c.popup(3); c.keep(name + '-row'); print(name, [W.text(x) for x in c.windows()]); c.shut()
TABS = [(x, 50) for x in (82, 169, 256, 343, 430, 519, 606, 697)] + [(x, 70) for x in (70, 157, 247, 332, 421, 507, 596, 685)]
ALL = ('gps', 'bluetooth', 'record', 'aprs', 'aprsrx', 'am', 'handset')
def sheet(rows, columns_of=40):
    """pictures of equal size below each other, in columns"""
    w, h = rows[0].w, rows[0].h; cols = [rows[i:i + columns_of] for i in range(0, len(rows), columns_of)]; blank = b'\xff\0\xff' * w; lines = []
    for r in range(len(cols[0])):
        for y in range(h): lines.append(b'\xff\0\0'.join(k[r].rgb[y * w * 3:(y + 1) * w * 3] if r < len(k) else blank for k in cols))
    return W.png(len(lines[0]) // 3, len(lines), b''.join(lines))
def settle(c, w, f, old, seconds=0.25):
    """the field's picture, once it is no longer the old one, or after a while"""
    end = time.time() + seconds
    while time.time() < end:
        n = c.crop(w, f)
        if n != old: time.sleep(0.012); return c.crop(w, f)
        time.sleep(0.008)
    return old
def walk(c, w, f, limit=1300):
    """every choice of a combo box as pictures, and which one it held; it is set back at the end"""
    c.at(w, f[1], f[2]); time.sleep(0.15); C.press('esc'); time.sleep(0.15); first = c.crop(w, f); C.press('end'); last = settle(c, w, f, first); C.press('home'); now = settle(c, w, f, last); rows = [now]
    while len(rows) < limit:
        C.press('down'); n = settle(c, w, f, now)
        if n == now: break
        rows.append(n); now = n
    held = rows.index(first) if first in rows else -1; C.press('home'); C.press('down', times=max(held, 0)); time.sleep(0.1); return rows, held, rows[-1] == last, c.crop(w, f) == first
def probe(c, w, f):
    """what a text box keeps of long, wrong and foreign input, in the box and after leaving it"""
    a, b = f[1] + f[3] // 2, f[2] + f[4] // 2; out = []
    def read(): C.press('ctrl', 'a'); C.clipboard(True); C.press('ctrl', 'c'); time.sleep(0.06); return C.clipboard()
    c.at(w, a, b); first = read(); out.append(('start', first))
    for name, t in (('digits', '1234567890' * 4), ('letters', 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnop'), ('signs', '.,-+*#/@ _;:"\'()<>&%'), ('accents', '\u00e9\u00df\u00d1\u0416\u4e2d\u0395')):
        c.at(w, a, b); C.press('ctrl', 'a'); C.press('delete'); C.type_text(t); time.sleep(0.05); got = read(); C.press('tab'); time.sleep(0.12); boxes = c.said(); c.at(w, a, b); boxes += c.said(); out.append((name, got, 'left', read(), boxes))
    C.press('ctrl', 'a'); C.press('delete'); C.type_text(first or ''); C.press('tab'); time.sleep(0.1); out.append(('end', c.said())); return out
def survey(c, w, name, texts=True):
    p = c.picture(w); fs = F.fields(p); open(f'{c.out}/{name}.png', 'wb').write(W.png(p.w, p.h, p.rgb))
    with open(f'{c.out}/{name}.txt', 'w', encoding='utf-8') as o:
        o.write(f'{W.text(w)!r} {W.rect(w)} {len(fs)} fields\n')
        for n, f in enumerate(fs):
            try:
                if f[0] == 'combo':
                    rows, held, ends, back = walk(c, w, f); o.write(f'{n} {f} choices={len(rows)} held={held} end={ends} back={back}\n'); open(f'{c.out}/{name}-{n:03}.png', 'wb').write(sheet(rows))
                elif f[0] in ('text', 'area') and texts: o.write(f'{n} {f} {probe(c, w, f)}\n')
                else: o.write(f'{n} {f}\n')
            except C.Stop as e: o.write(f'{n} {f} stopped: {e}\n')
            boxes = c.said()
            if boxes: o.write(f'    said: {boxes}\n')
            o.flush()
    print('surveyed', name, len(fs), 'fields')
PLACES = {'channel': ((0, 0, 0), 1), 'scan': ((0, 0, 2), 1), 'roamch': ((0, 0, 3), 1), 'offset': ((0, 0, 6), 1), 'alarm': ((0, 0, 9), 0), 'aprs': ((0, 0, 12), 0), 'gpsroam': ((0, 0, 13), 1), 'radioid': ((0, 1, 0), 1), 'contact': ((0, 1, 1), 1),
    'sms': ((0, 1, 2), 1), 'group': ((0, 1, 3), 1), 'code': ((0, 1, 4), 1), 'aes': ((0, 1, 5), 1), 'arc4': ((0, 1, 6), 1), 'digital': ((0, 1, 7, 0), 1), 'friend': ((0, 1, 8), 0), 'alias': ((0, 1, 9), 0), 'book': ((0, 2, 0), 1), '5tone': ((0, 2, 1), 0),
    '2tone': ((0, 2, 2), 0), 'dtmf': ((0, 2, 3), 0), 'zone': ((0, 0, 1), 1), 'fm': ((0, 0, 5), 1), 'roamzone': ((0, 0, 4), 1)}
def place(c, name):
    node, row = PLACES[name]; c.node(dict(c.nodes())[node])
    if row: time.sleep(0.4); c.cell(row)
    w = c.popup()
    if not w: raise C.Stop('no window')
    return w
def s_windows(c, *names):
    for name in names:
        try: survey(c, place(c, name), name, texts=name not in ('friend',))
        except C.Stop as e: print('not surveyed', name, e); c.keep('stopped-' + name)
        c.shut()
def s_tabs(c, a, b):
    c.node(dict(c.nodes())[(0, 0, 8)]); w = c.popup()
    for i in range(int(a), int(b)): c.at(w, *TABS[i]); time.sleep(0.3); survey(c, w, f'tab-{i:02}')
def main():
    exe, out, what = sys.argv[1:4]; print('screen:', C.screen(1920, 1080)); c = C.Cps(exe, out); print('main window up')
    try:
        if what.startswith('x-'): globals()[what.replace('-', '_')](c)
        elif what.startswith('s-'): print('options:', c.options(ALL)); c.keep('main'); globals()['s_' + what.split('-')[1]](c, *what.split('-')[2:])
    except C.Terms as e: print('terms are shown in', e); sys.exit(3)
    except Exception: c.keep('failed'); traceback.print_exc(); sys.exit(1)
    finally: c.close()
if __name__ == '__main__': main()
