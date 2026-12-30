# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""quick.py <machine.json> <view folder> <public folder> <samples folder> <step>: about, or look. The log is public: it gets names of steps, hashes and counts that this script made, and nothing that the CPS said or exported."""
import hashlib, importlib, json, os, re, shutil, sys, threading, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); Q = importlib.import_module('anytone-rdt-quick-cps'); C, W, F, U = Q.C, Q.W, Q.F, Q.U
def digest(path): d = open(path, 'rb').read(); return dict(sha256=hashlib.sha256(d).hexdigest(), size=len(d))
class Job:
    def __init__(s, machine, view, public, samples):
        s.m = json.load(open(machine, encoding='utf-8-sig')); s.key = s.m['key']; s.view, s.public, s.samples = view, public, samples; s.tmp = os.environ['RUNNER_TEMP'] + '\\quick'; s.c = None; s.bad = 0
        for d in (view, public, samples, s.tmp, view + '\\pictures', view + '\\exports'): os.makedirs(d, exist_ok=True)
        s.private = open(view + '/said.txt', 'a', encoding='utf-8')
    def note(s, *a): print(*a, file=s.private, flush=True)
    def tell(s, t): print(t, flush=True); s.note(t); open(f'{s.public}/quick-{s.key}.txt', 'a').write(t + '\n')
    def fresh(s, new=False):
        if s.c: s.c.close()
        s.c = Q.Quick(s.m['program'], s.view + '\\pictures') if not s.c else (s.c.start(), s.c)[1]
        if new: s.c.new()
    def attempt(s, name, f):
        """two tries, each with the CPS started anew when the first one failed"""
        for n in (1, 2):
            try: s.note(f'== {name}, try {n}'); r = f(); s.tell(f'{s.key} {name}: done'); return r
            except C.Terms: s.tell(f'{s.key} {name}: something that looks like terms, stopped'); raise
            except Exception:
                traceback.print_exc(file=s.private); s.private.flush(); s.tell(f'{s.key} {name}: failed, try {n}')
                try: s.c.keep(f'failed-{name}')
                except Exception: pass
                try: s.fresh()
                except Exception: traceback.print_exc(file=s.private)
        s.bad += 1
    def show(s, folder, name):
        """copies an export to the view, as text only"""
        os.makedirs(f'{s.view}\\exports\\{name}', exist_ok=True)
        for f in os.listdir(folder):
            if not f.lower().endswith(('.csv', '.lst')): continue
            d = open(f'{folder}\\{f}', 'rb').read(); open(f'{s.view}\\exports\\{name}\\{f}' + ('.txt' if f.lower().endswith('.lst') else ''), 'wb').write(bytes(b if b in (9, 10, 12, 13) or b > 31 and b != 127 else 63 for b in d))
    # steps
    def about(s): s.fresh(); s.c.look('about', '/Help/About'); s.c.shut(); s.tell(f'{s.key} started: yes')
    def look(s):
        def begin(): s.fresh(); s.c.keep('started'); s.note('title', W.text(s.c.main)); s.note('menu', s.c.ids)
        def options():
            if '/Tool/Options' not in s.c.ids: return s.note('no Options')
            w = s.c.look('options', '/Tool/Options'); s.note('options', s.c.boxes(w, None)); s.c.shut()
        def new():
            s.fresh(True); s.c.keep('new'); d = f'{s.tmp}\\{time.time_ns()}'; os.makedirs(d); s.c.save(d + '\\new.rdt'); a = digest(d + '\\new.rdt'); s.tell(f'{s.key}-new {a["size"]} bytes, SHA-256 {a["sha256"]}'); s.c.exports(d + '\\x'); s.show(d + '\\x', 'new')
            s.fresh(True); s.c.load(d + '\\new.rdt'); s.c.save(d + '\\again.rdt'); b = digest(d + '\\again.rdt'); s.tell(f'{s.key}-new opened and saved again: {"same" if a == b else "not the same"}')
        def imports(): w = s.c.list_window('/Tool/Import'); s.c.keep('import'); s.note('import buttons', [W.text(h) for h in W.kids(w)]); s.c.shut()
        def model():
            w = s.c.look('model', '/Model/Model Information'); s.note('model window', W.text(w))
            for n, f in enumerate(f for f in F.fields(s.c.picture(w)) if f[0] == 'combo'): rows = s.c.walk(w, f); s.note('model choices', n, f, len(rows)); open(f'{s.view}/pictures/model-choices-{n}.png', 'wb').write(Q.sheet(rows))
            s.c.shut()
        s.attempt('start', begin)
        if s.bad: return
        s.attempt('options', options); s.attempt('tree', lambda: s.note('tree items', s.c.tree_sheet('tree'))); s.attempt('new', new); s.attempt('import window', imports); s.attempt('model', model)
def main():
    j = Job(*sys.argv[1:5]); step = sys.argv[5]; print('screen:', C.screen(1920, 1080))
    def late(): j.tell(f'{j.key} stopped by the clock'); W.shot(j.view + '/too-late.png'); j.c and j.c.p.kill(); os._exit(4)
    clock = threading.Timer(int(os.environ.get('QUICK_MINUTES', '20')) * 60, late); clock.daemon = True; clock.start()
    try: getattr(j, step)()
    except C.Terms: sys.exit(3)
    except Exception:
        traceback.print_exc(file=j.private); j.tell(f'{j.key} {step}: failed'); W.shot(j.view + '/failed.png'); sys.exit(1)
    finally:
        j.note('heard', getattr(j.c, 'heard', None))
        if j.c: j.c.close()
    sys.exit(1 if j.bad else 0)
if __name__ == '__main__': main()
