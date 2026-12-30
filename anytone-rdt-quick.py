# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""quick.py <machine.json> <view folder> <public folder> <samples folder> <step>: about, look, or make (which also opens the windows of the tree). The log is public: it gets names of steps, hashes and counts that this script made, and nothing that the CPS said or exported."""
import csv, hashlib, importlib, json, os, re, shutil, sys, threading, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); Q = importlib.import_module('anytone-rdt-quick-cps'); L = importlib.import_module('anytone-rdt-quick-lists'); C, W, F, U = Q.C, Q.W, Q.F, Q.U
def digest(path): d = open(path, 'rb').read(); return dict(sha256=hashlib.sha256(d).hexdigest(), size=len(d))
LOCAL = {'91aeed29d51849f15d0ab7540ca67203f806c80a459b44ed28743e82764bb1c1', '07f62a9c03b0c55b89856eb2777879eb61deed4f7cff13f5d0fce5114b0c7e7f'}      # how the label Local Information is drawn in the tree: SHA-256 of its picture, the second one in the D868UV's font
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
        s.c.nonew = s.key.startswith('d878uv')      # not d878s-303, whose New works
        if new: s.c.new(f'{s.tmp}\\scratch-{time.time_ns()}.rdt')
    def attempt(s, name, f):
        """two tries, each with the CPS started anew when the first one failed"""
        for n in (1, 2):
            try: s.note(f'== {name}, try {n}'); r = f(); s.tell(f'{s.key} {name}: done'); return r
            except C.Terms: s.tell(f'{s.key} {name}: something that looks like terms, stopped'); raise
            except Exception:
                traceback.print_exc(file=s.private); s.note('heard', getattr(s.c, 'heard', None)); s.private.flush(); s.tell(f'{s.key} {name}: failed, try {n}')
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
    def import_window(s): w = s.c.list_window('/Tool/Import'); s.c.keep('import'); s.note('import buttons', [W.text(h) for h in W.kids(w)]); s.c.shut()
    def model(s):
        """what else the model window offers. Nothing is taken over: it is closed with Cancel"""
        w = s.c.look('model', '/Model/Model Information'); s.note('model window', W.text(w))
        for n, f in enumerate(f for f in F.fields(s.c.picture(w)) if f[0] == 'combo'): rows = s.c.walk(w, f); s.note('model choices', n, f, len(rows)); open(f'{s.view}/pictures/model-choices-{n}.png', 'wb').write(Q.sheet(rows))
        s.c.shut()
    def look(s):
        def begin(): s.fresh(); s.c.keep('started'); s.note('title', W.text(s.c.main)); s.note('menu', s.c.ids)
        def options():
            if '/Tool/Options' not in s.c.ids: return s.note('no Options')
            w = s.c.look('options', '/Tool/Options'); s.note('options', s.c.boxes(w, None)); s.c.shut()
        def new():
            s.fresh(True); s.c.keep('new'); d = f'{s.tmp}\\{time.time_ns()}'; os.makedirs(d); s.c.save(d + '\\new.rdt'); a = digest(d + '\\new.rdt'); s.tell(f'{s.key}-new {a["size"]} bytes, SHA-256 {a["sha256"]}'); s.c.exports(d + '\\x'); s.show(d + '\\x', 'new')
            s.fresh(True); s.c.load(d + '\\new.rdt'); s.c.save(d + '\\again.rdt'); b = digest(d + '\\again.rdt'); s.tell(f'{s.key}-new opened and saved again: {"same" if a == b else "not the same"}')
        s.attempt('start', begin)
        if s.bad: return
        s.attempt('options', options); s.attempt('tree', lambda: s.note('tree items', s.c.tree_sheet('tree'))); s.attempt('new', new); s.attempt('import window', s.import_window); s.attempt('model', s.model)
    # making the files
    def write(s, folder, export, data):
        """the lines as CSV files with the heads of the CPS's own export, and a list of them like its own"""
        os.makedirs(folder); lst = open(export + '\\all.LST', encoding='cp1252').read().splitlines()[1:]; keep = []
        for x in lst:
            m = re.match(r'\s*\d+\s*,\s*"([^"]+)"', x); n = m and os.path.splitext(m[1])[0]
            if n not in data: continue
            keep.append(x); head = open(f'{export}\\{m[1]}', encoding='cp1252', errors='replace', newline='').read().split('\n')[0].rstrip('\r')      # as it is: some heads aren't well formed
            with open(f'{folder}\\{m[1]}', 'w', encoding='cp1252', newline='') as f: f.write(head + '\r\n'); csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator='\r\n').writerows(data[n])
        with open(folder + '\\all.LST', 'w', encoding='cp1252', newline='') as f: f.write(f'{len(keep)}\r\n' + ''.join(x + '\r\n' for x in keep))
        if len(keep) != len(data): raise C.Stop('a list is not in the export')
        return folder + '\\all.LST'
    def back(s, data, folder):
        """what came back otherwise than it was imported: list, line, column, imported, exported"""
        out = []
        for n, rows in data.items():
            f = next(x for x in os.listdir(folder) if os.path.splitext(x)[0] == n); head, *got = Q.read(f'{folder}\\{f}')
            if len(got) != len(rows): out.append([n, 'lines', '', len(rows), len(got)])
            byno = {r[0]: r for r in got if r} if L.norm(head[0]) in ('no', 'dtmfid', 'key', 'id') else dict(enumerate(got))
            for i, r in enumerate(rows):
                g = byno.get(r[0]) if i not in byno else byno[i]
                if g is None: out.append([n, r[0], '', 'line', 'missing']); continue
                out += [[n, r[0], h or f'column {i + 1}', a, b] for i, (h, a, b) in enumerate(zip(head, r, g + [''] * len(r))) if a != b]
        return out
    def file(s, kind, data=None, few=False):
        """makes one file, opens it after a new start, saves it again, exports it and writes its record"""
        name = f'{s.key}-{kind}'; d = f'{s.tmp}\\{kind}-{time.time_ns()}'; os.makedirs(d); path = f'{d}\\{name}.rdt'; s.fresh(); s.c.heard = []; how = s.c.new(d + '\\scratch.rdt'); notes = []; said = []
        if data:
            rows, notes = data; said = s.c.imports(s.write(d + '\\in', s.export, rows))
        s.c.keep(f'{name}-entered'); s.c.save(path); a = digest(path)
        asked = s.c.heard; s.fresh(True); s.c.load(path); s.c.keep(f'{name}-opened'); s.c.save(d + '\\again.rdt'); b = digest(d + '\\again.rdt'); s.c.exports(d + '\\out'); lists = {}
        for f in sorted(os.listdir(d + '\\out')):
            if f.lower().endswith('.csv'): lists[os.path.splitext(f)[0]] = Q.read(f'{d}\\out\\{f}')
        if kind == 'new': s.export = d + '\\out'; s.heads = {n: (r[0], r[1:]) for n, r in lists.items() if r}
        if not data and hasattr(s, 'first'): s.note('lists with another number of lines than in new', {n: (s.first.get(n), len(r) - 1) for n, r in lists.items() if s.first.get(n) != len(r) - 1})
        if kind == 'new': s.first = {n: len(r) - 1 for n, r in lists.items()}
        differs = s.back(rows, d + '\\out') if data else []; counts = {n: len(r) - 1 for n, r in lists.items()}
        record = dict(file=name + '.rdt', key=s.key, **a, made=how + (', then the lists under entered were imported' if data else ''), entered={n: [s.heads[n][0]] + r for n, r in rows.items()} if data else {}, notes=notes, said=said, asked=[x[:60] for x in asked], came_back=lists, lines=counts, differs=differs, saved_again=b, saved_again_same=a == b, options=s.ticks, title=s.title, machine=s.m)
        for sub in ('exports', 'records', 'opened'): os.makedirs(f'{s.samples}\\{sub}', exist_ok=True)
        shutil.copy(path, s.samples); shutil.copytree(d + '\\out', f'{s.samples}\\exports\\{name}', dirs_exist_ok=True)
        if a != b: shutil.copy(d + '\\again.rdt', f'{s.samples}\\opened\\{name}.rdt')
        for to in (s.samples, s.view): os.makedirs(to + '\\records', exist_ok=True); json.dump(record, open(f'{to}\\records\\{name}.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        s.show(d + '\\out', name)
        row = [s.key, name + '.rdt', str(a['size']), a['sha256'], 'yes' if a == b else 'no', '; '.join(f'{n} {c}' for n, c in counts.items()), s.m['run'], str(len(differs))]
        open(f'{s.public}/quick-{s.key}.tsv', 'a').write('\t'.join(row) + '\n'); s.tell(f'{name} {a["size"]} bytes, SHA-256 {a["sha256"]}, saved again: {"same" if a == b else "not the same"}, values that came back otherwise: {len(differs)}')
    def settings(s):
        """the title and which boxes of Tool > Options are ticked, from top to bottom"""
        s.fresh(); s.title = W.text(s.c.main); s.c.tree_sheet('tree'); s.ticks = getattr(s.c, 'asked_annex', None) and {'asked at the first start': s.c.asked_annex} or {}
        if '/Tool/Options' in s.c.ids: w = s.c.look('options', '/Tool/Options'); s.ticks['Tool > Options, boxes as (x, y, ticked)'] = s.c.boxes(w, None); s.c.shut()
    def make(s):
        s.title, s.ticks = '', {}; s.attempt('settings', s.settings); s.attempt('new', lambda: s.file('new'))
        if not hasattr(s, 'heads'): return
        if s.key == 'd168uv-105': s.attempt('new-none', s.none); s.attempt('options again', s.ticked)      # before anything is imported: File, New leaves the lines of four lists, even after a new start
        for kind in ('small', 'more'):
            todo = [L.lines(s.heads, kind, 'VHF' in s.title)]; todo.append(L.fewer(*todo[0])); todo[0] = L.without_refused(*todo[0]) if s.key in ('d890uv-105', 'maverick-105') else todo[0]; s.attempt(kind, lambda: s.file(kind, todo.pop(0)))
        s.attempt('windows', s.windows); s.attempt('import window', s.import_window); s.attempt('model', s.model); shutil.copytree(s.view + '\\pictures', s.samples + '\\pictures', dirs_exist_ok=True)
    def trynew(s):
        """does File, New clear the codeplug in a CPS that says nothing about it? By whole files: is what is saved after New the same as what the CPS starts with?"""
        s.settings(); s.fresh(); c = s.c; c.steady(); d = f'{s.tmp}\\trynew'; os.makedirs(d); c.save(d + '\\start.rdt'); h0 = digest(d + '\\start.rdt'); c.exports(d + '\\x'); s.export = d + '\\x'
        s.heads = {os.path.splitext(f)[0]: (r[0], r[1:]) for f in os.listdir(s.export) if f.lower().endswith('.csv') for r in [Q.read(f'{s.export}\\{f}')] if r}
        c.imports(s.write(d + '\\in', s.export, L.lines(s.heads, 'small', True)[0])); c.save(d + '\\small.rdt'); h1 = digest(d + '\\small.rdt')
        for i, (name, _) in enumerate(c.ways()):
            s.fresh(); c.steady(); c.load(d + '\\small.rdt'); c.steady(); n = len(c.heard)
            try: dict(c.ways())[name]()
            except C.Stop as e: s.note(name, repr(e)); continue
            time.sleep(4); c.keep(f'trynew-{i}'); s.note(name, 'heard', c.heard[n:], 'title', W.text(c.main)); c.settled(); c.press_esc(); c.shut(); c.save(f'{d}\\after-{i}.rdt'); h = digest(f'{d}\\after-{i}.rdt')
            s.tell(f'{s.key} New by {name}: ' + ('the same as at the start' if h == h0 else 'unchanged' if h == h1 else 'something else'))
    def none(s):
        """the same as KEY-new with every box of Options empty"""
        s.fresh(); w = s.c.look('options-before', '/Tool/Options'); s.c.boxes(w, False); s.c.keep('options-none'); s.c.button(w, 'OK'); s.c.settled(); before = s.ticks, s.title, s.heads, s.export
        try: s.settings(); s.file('new-none')
        finally: s.ticks, s.title, s.heads, s.export = before
    def ticked(s): s.fresh(); w = s.c.look('options-again', '/Tool/Options'); s.c.boxes(w, True); s.c.keep('options-all'); s.c.button(w, 'OK'); s.c.settled(); s.note('ticks after new-none', s.ticks)
    def windows(s):
        """opens every item of the tree once in a new codeplug, and the first line of its list, for a picture. Local Information opens the port, so exactly one item has to look like it, or nothing is clicked"""
        done = getattr(s, 'seen', set()); s.seen = done; s.fresh(True); c = s.c; nodes = c.nodes(); by = dict(nodes); looks = {p: c.label(h) for p, h in nodes}
        found = [p for p, k in looks.items() if hashlib.sha256(k.rgb).hexdigest() in LOCAL]
        if len(found) != 1 or found[0][:2] != (0, 0) or len(found[0]) != 3: raise C.Stop(f'Local Information was found at {found}')
        path = found[0]; c.refused = looks[path]
        for p, h in nodes:
            if p in done or p == path or any(q[:len(p)] == p and len(q) > len(p) for q in by) or p[-1] and sum(q[:-1] == p[:-1] for q in by if len(q) == len(p) > 3) > 4: continue
            done.add(p); name = 'window-' + '-'.join(map(str, p[1:])); s.note('item', p)
            if c.label(h) == c.refused: continue
            try:
                y, _ = c.row(h); x0, _, x1, _ = W.rect(c.tree); depth = len(p) - 1
                for x in (30 + 19 * depth, 12 + 19 * depth, 5 + 19 * depth):
                    c.mouse(min(x0 + x, x1 - 10), y)
                    if C.until(lambda: W.send(c.tree, 0x110A, 9, 0) == h or c.windows(), 1): break
                w = C.until(lambda: next(iter(c.windows()), None), 1.2); time.sleep(0.4); W.shot(f'{s.view}/pictures/{name}.png')
                if not w: c.line(1); w = C.until(lambda: next(iter(c.windows()), None), 2); time.sleep(0.4); w and W.shot(f'{s.view}/pictures/{name}-line-1.png')
                s.note('   ', repr(W.text(w)) if w else 'no window'); c.asked() and s.note('    box', [W.text(k) for k in W.kids(c.asked())])
                if not c.shut() or not c.alive(): raise C.Stop('a window stays open')
            except Exception as e: s.note('    failed:', repr(e)); s.tell(f'{s.key} window {name}: failed'); s.fresh(True); c = s.c; by = dict(c.nodes()); return s.windows()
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
