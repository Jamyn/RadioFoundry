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
def access(c, *steps):
    """what the screen reader interface tells about a window"""
    for name, how, arg in steps:
        if how == 'menu': c.menu(arg)
        else: c.node(dict(c.nodes())[arg]); time.sleep(0.7)
        if how == 'row': c.cell(1)
        w = c.popup(); c.keep(name)
        if w: C.access(w, f'{c.out}/access-{name}.txt')
        print(name, bool(w), c.shut())
def main():
    exe, out, what = sys.argv[1:4]; c = C.Cps(exe, out); print('main window up')
    try:
        if what == 'menus-a': menus(c, (11, 29, 40, 41, 45, 44, 38, 39))
        elif what == 'menus-b': menus(c, (68, 48, 49, 50, 51, 52, 53, 5, 3, 2))
        elif what == 'access-a': access(c, ('default', 'menu', 44), ('options', 'menu', 45), ('model', 'menu', 11), ('channel', 'row', (0, 0, 0)))
        elif what == 'access-b': access(c, ('optional', 'node', (0, 0, 8)), ('aprs', 'node', (0, 0, 12)), ('zone', 'row', (0, 0, 1)), ('fm', 'row', (0, 0, 5)))
        elif what.startswith('tree-'): tree(c, *map(int, what.split('-')[1:]))
    except C.Terms as e: print('terms are shown in', e); sys.exit(3)
    except Exception: c.keep('failed'); traceback.print_exc(); sys.exit(1)
    finally: c.close()
if __name__ == '__main__': main()
