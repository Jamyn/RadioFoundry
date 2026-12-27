# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""look.py <program> <output folder>: starts the CPS and writes down its main window: menus, controls, tree and toolbar. It opens nothing. The texts go to the folder, not to the log."""
import importlib, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); W = importlib.import_module('anytone-rdt-d578uv-win')
TERMS = ('license', 'licence', 'agreement', 'terms of', 'disclaimer')
def dump(process, name, out):
    with open(f'{out}/{name}.txt', 'w', encoding='utf-8') as f:
        for w in W.top(process):
            for h in [w] + W.kids(w):
                d = W.describe(h); f.write(('TOP ' if h == w else '    ') + repr({k: v for k, v in d.items()}) + '\n')
                if any(t in d['text'].lower() for t in TERMS): print('terms are shown'); W.shot(f'{out}/terms.png'); f.flush(); sys.exit(3)
    W.shot(f'{out}/{name}.png')
def main():
    exe, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); p = subprocess.Popen([exe], cwd=os.path.dirname(exe))
    for i in (3, 6, 6): time.sleep(i); dump(p.pid, f'start-{i}', out)
    print('running:', p.poll() is None, 'windows:', len(W.top(p.pid)), 'screen:', W.U.GetSystemMetrics(0), 'x', W.U.GetSystemMetrics(1))
    for w in W.top(p.pid):
        m = W.menu(w)
        if m:
            with open(f'{out}/menu.txt', 'w', encoding='utf-8') as f: f.writelines(f'{i}\t{s:#x}\t{t}\n' for i, t, s in m)
            print('menu items:', len(m))
    ps = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anytone-rdt-d578uv-tree.ps1')
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps, '-Process', str(p.pid), '-Out', f'{out}/tree.txt'], timeout=240)
    p.kill()
if __name__ == '__main__': main()
