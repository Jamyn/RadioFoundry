# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Makes the samples of the rehearsals, of the reserve and of the fourth set, by plan 4. The scripts of the older samples are only used here, not changed.
fourth-make.py jobs <request file>: the list of jobs for the workflow. fourth-make.py make <program> <machine.json> <folder> <set> <build> <names, with commas> <part>/<parts> <forward|backward>: makes samples.
fourth-make.py archive <folder> <file> <order>: writes the SHA-256 and the size of the archive of the samples into the folder's public table.
What is different from the older makers: each sample is saved three times. The first file is the sample. It is opened after a new start and saved again before any window, then exported. anytone-rdt-d578uv-first-pictures.py says from this export which windows are opened. Each gets its first pictures at once, in the samples with an even number from the last window to the first,
and only after all pictures of a window the texts of its boxes are copied, with a word of this script on the clipboard before each. Then the third save: if it is another file than the second, the sample failed, and the public table names the first window after which the file is another. A sample also failed if a box doesn't show what was chosen in it, or can't be copied in three tries.
A try takes the steps of older samples that are open, under names of its own. It counts for nothing, and its files are thrown away."""
import ctypes, hashlib, importlib, json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); F = importlib.import_module('anytone-rdt-d578uv-fourth'); P = importlib.import_module('anytone-rdt-d578uv-first-pictures'); S, T, V = F.S, P.T, P.V
WORD = 'nothing was copied, D578UV'; FRONT = {'optional': 'GPS/Ranging', 'hotkey': 'keys'}      # the script's own word, and the tab that is in front when a window opens
SHOWN = ('(shown only)', '(search)', 'found contacts'); RECORD = ('Information ID', 'Information Function Name', '5TONE Dec Units')      # boxes that hold nothing of a codeplug; and the boxes of 5Tone that belong to the record that is chosen: all others are the same in each, and are copied once
HEAD = ['sample', 'sha256', 'saved_again', 'steps', 'attempt', 'said', 'build', 'program_sha256', 'installer_sha256', 'windows', 'image', 'code_page', 'locale', 'commit', 'run', 'order']; SETS = r'rehearsal4-[1-9]\d*|reserve4-[1-9]\d*|held-back-4|try4'
class Failed(Exception): """the sample failed, and the words say why, without a value: they go into the public table"""
def open_samples():
    """{name: sample} of everything that is open already and has steps"""
    out = {x['id']: x for k in F.OLDER for x in S.samples(k)}; out.update({x['id']: x for m in F.LISTS for x in importlib.import_module('anytone-rdt-d578uv-' + m).samples()}); return out
def samples(set_, names=()):
    """the samples of a set. Those of a try are named in the request, and get a name of their own"""
    if not re.fullmatch(SETS, set_): raise ValueError(set_)
    if set_ == 'try4':
        there = open_samples(); drop = {'then', 'once-more', 'tick', 'after'}; names = [n.removeprefix('try4-') for n in names]
        return [dict(there[n], id='try4-' + n, number=i, situations={}, steps=[st for st in there[n]['steps'] if st[0] not in drop]) for i, n in enumerate(names, 1)]
    if set_.startswith('reserve4-'): return importlib.import_module('anytone-rdt-d578uv-' + set_).samples()
    return F.samples(set_)
def jobs(text):
    """every line: a set, a build, and how many jobs for each runner; then, if only what is missing is asked for, or for a try, names with commas, and forward or backward for one runner only. All lines are for one set"""
    out = []; sets = set()
    for line in text.splitlines():
        if not line.strip() or line.startswith('#'): continue
        set_, build, n, *more = line.split(); one = [q for q in more if q in ('forward', 'backward')]; names = [t for q in more if q not in one for t in q.split(',')]; sets.add(set_)
        if build not in F.BUILDS or len(one) > 1 or set_ == 'try4' and not names or not int(n) > 0: raise ValueError(line)
        xs = samples(set_, names); xs = xs if set_ == 'try4' or set_.startswith('reserve4-') else F.made_by(xs, build); ids = [x['id'] for x in xs]; pick = ids if not names or set_ == 'try4' else names
        if not set(pick) <= set(ids) or len(set(pick)) != len(pick): raise ValueError(line)
        for i in range(int(n)):
            for order in one or ('forward', 'backward'): out.append(dict(name=f'{set_}-{build}-{"again" if names and set_ != "try4" else "all"}-{len(out):02}-{i + 1}of{n}-{order}', set=set_, build=build, ids=','.join(pick), part=f'{i}/{n}', order=order, keep=set_ != 'try4'))
    if len(sets) != 1 or not 0 < len(out) <= 250: raise ValueError(f'{len(out)} jobs of {sorted(sets)}')
    return out
def taken(log):
    """for each step whether the CPS took it, and the boxes that it passed over"""
    return [dict(taken=not q.get('refused'), **(dict(passed=[list(map(str, p)) if isinstance(p, (list, tuple)) else str(p) for p in q['passed_over']]) if q.get('passed_over') else {})) for q in log]
def digest_of(steps): return hashlib.sha256(json.dumps(steps, ensure_ascii=True, sort_keys=True).encode()).hexdigest()
def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def wrong_choice(r):
    """the first box that didn't show what was chosen in it, when OK was pressed. The button Contact gives no text"""
    return next((f'{q["window"]}, {q["field"]}' for q in r.get('chosen', ()) if q['field'] != 'Contact' and (q['shown'] is None or q['meant'] not in q['shown'].split(' or '))), None)
def typed(window, tab):
    """the boxes of a window or tab that may take a text, by the tables of this project. Whether one does is seen in the window"""
    name = tab if window == 'optional' else window; q = T.OPTIONAL if window == 'optional' else T.WINDOWS
    return [l for c in q.get(name, {}).values() for l in c.values() if not any(t in l for t in SHOWN) and V.kind(window, tab if window == 'optional' else '', l) in ('text', 'other')] if tab in ('', FRONT.get(window)) or window == 'optional' else []
def maker_of(Maker, M, number):
    """the older maker with what is new. number: {name of a sample: its number}"""
    C, W = M.C, M.W
    def put_word():
        """this script's own word on the clipboard"""
        C.guard(); C.clipboard(True); raw = WORD.encode('utf-16-le') + b'\0\0'; K = W.K; K.GlobalAlloc.restype = K.GlobalLock.restype = ctypes.c_void_p; K.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]; K.GlobalLock.argtypes = K.GlobalUnlock.argtypes = [ctypes.c_void_p]; C.U.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
        h = K.GlobalAlloc(2, len(raw)); ctypes.memmove(K.GlobalLock(h), raw, len(raw)); K.GlobalUnlock(h)
        if not C.until(lambda: C.U.OpenClipboard(None), 1, 0.02): raise C.Stop('clipboard is busy')
        try: C.U.SetClipboardData(13, h)
        finally: C.U.CloseClipboard()
    class Fourth(Maker):
        word = staticmethod(put_word)
        # the older looks at a finished sample: not for these
        def read_again(s, name): return super().read_again(name) if name.startswith('baseline-') else []
        def show(s, name): return []
        def long_after(s, name, folder): r = M.LONG.compare(M.LONG.shown(s.want, {q[1] for q in s.far if q}), f'{folder}\\{M.LONG.LIST}.CSV'); r['friends'] = [q for q in s.far if q]; return r
        def first(s, id, w, window, tab, row, no, after, lines=None):
            super().first(id, w, window, tab, row, no, after, lines)
            if s.pictures: s.pictures[-1]['sha256'] = sha(f"{s.out}/pictures/{s.pictures[-1]['picture']}")
        def open_more(s, id, folder):
            """everything that is seen of a sample, and the third save"""
            s.seen_steps = taken(s.log); r = json.loads(json.dumps(dict(id=id, steps=[dict(step=q['step']) for q in s.log], steps_taken=s.seen_steps))); s.wanted = P.wanted(r, P.export(folder.replace('\\', '/'))); s.copied = []; second = M.digest(f'{s.tmp}\\again.rdt')['sha256']; groups = P.turned(s.wanted, number[id] % 2 == 0)
            for g in groups: s.visit(id, g)
            third = s.saved(); s.saves = [second, third]
            if third != second: raise Failed('the third save is another file: ' + s.search(id, groups, second))
        def saved(s): q = f'{s.tmp}\\third.rdt'; s.c.save(q); return M.digest(q)['sha256']
        def search(s, id, groups, second):
            """the first window after which the file is another. Nobody looks at what is different in it"""
            keep = s.pictures, s.copied; s.fresh(); s.c.load(f'{s.out}\\samples\\{id}.rdt'); s.at_once = False
            try:
                if s.saved() != second: return 'already without a window'
                for g in groups:
                    s.visit(id, g)
                    if s.saved() != second: return 'after ' + g[0][0]
                return 'after no single window'
            finally: s.at_once = True; s.pictures, s.copied = keep
        def visit(s, id, lines):
            """one window: opened, a picture of each tab, record and page that is wanted, then the texts of the boxes, and closed without OK"""
            c = s.c; window, row = lines[0][0], int(lines[0][2]); w = c.person(row) if s.want and window == 'digital' else c.open(window, row); front = FRONT.get(window, ''); span = lambda q: [int(k) for k in q[4].split('-')] if q[4] else None; now = (front, '0' if window == '5tone' else ''); no = lambda q: int(q[3]) if q[3] else None
            if s.want and window == 'friend': c.free()
            todo = [q for q in lines if (q[1], q[3]) == now and (not q[4] or q[4].startswith('1-'))] + [q for q in lines if (q[1], q[3]) != now and (not q[4] or q[4].startswith('1-'))]; further = {}
            if not todo or (todo[0][1], todo[0][3]) != now: raise C.Stop(f'{window}: the picture of the moment when it opens is not on the list')
            for q in lines:
                if q[4] and not q[4].startswith('1-'): further.setdefault(q[1], []).append(q)
            for q in todo:
                how = 'opened' if (q[1], q[3]) == now else s.go(w, window, q[1], no(q)); s.first(id, w, window, q[1], row, no(q), how, span(q))
                if q[1] in further: g = M.GRIDS[q[1] or window]; s.pages(w, g, span(further[q[1]][-1])[1], lambda l, tab=q[1]: s.first(id, w, window, tab, row, None, 'next page', l))
            at = todo[-1][1], todo[-1][3]
            for q in todo:
                fields = [l for l in typed(window, q[1]) if window != '5tone' or q[3] == '0' or l.startswith(RECORD)]
                if not fields: continue
                if (q[1], q[3]) != at: s.go(w, window, q[1], no(q)); at = q[1], q[3]
                s.copy_all(w, window, q[1], row, no(q), fields)
            if not c.shut(): raise C.Stop(f'{window} did not close')
        def go(s, w, window, tab, no):
            """to a tab or a record of an open window; gives the word for what brought the picture up"""
            if no is not None: s.c.put(w, '5tone', 'Information ID NO.', [no, 16]); return 'record chosen'
            g = M.GRIDS.get(tab)
            if g: s.c.at(w, *g['tab']); time.sleep(0.3)
            elif tab: s.c.tab(w, tab)
            else: raise C.Stop(f'{window}: no way back to its first tab')      # only 2Tone has one without a name, and nothing in it takes a text
            return 'tab'
        def copy_all(s, w, window, tab, row, no, labels):
            c = s.c; there = c.labels(w, tab if window == 'optional' else window)
            for l in labels:
                f = there.get(l)
                if not f or f[0] not in ('text', 'area') and not (f[0] == 'combo' and l in T.EDITABLE) or c.greyed(w, f) and not time.sleep(0.15) and c.greyed(w, f): continue
                t = s.copy(w, f, window, l); s.copied.append(dict(window=window, tab=tab, row=row, no=no, lines=None, field=l, **(dict(nothing=True) if t is None else dict(text=t))))
        def copy(s, w, f, window, label):
            """the text of a box, or None if there is nothing to copy. An empty box that doesn't take the focus can't be used: then no key is pressed, since it would go to another box"""
            c = s.c; empty = P.F.word(c.crop(w, f)) == (0, 0, b'')
            if empty and not s.takes_focus(w, f): return None
            for turn in range(3):
                try:
                    s.word(); c.at(w, f[1] + 12, f[2] + 9); area = f[0] == 'area'; C.press('ctrl', 'home') if area else C.press('home'); C.press('ctrl', 'shift', 'end') if area else C.press('shift', 'end'); C.press('ctrl', 'c'); t = C.until(lambda: (q := C.clipboard()) != WORD and (q,), 0.1 if empty else 0.6, 0.03)
                except C.Crash: raise
                except C.Stop: continue                       # somebody else has the clipboard
                if not t:
                    if empty or turn == 2: return None        # the own word is still there
                elif t[0] is not None: return t[0]
            raise Failed(f'a box could not be copied: {window}, {label}')
        def takes_focus(s, w, f):
            """whether a click puts the text cursor into a box. It doesn't blink, so it is in the picture"""
            c = s.c
            for _ in range(2):
                before = c.crop(w, f); c.at(w, f[1] + 12, f[2] + 9); time.sleep(0.05)
                if c.crop(w, f) != before: return True
                C.press('tab'); time.sleep(0.05)              # the cursor may have been there before
            return False
        def sample(s, x, base_steps):
            s.at_once = True; s.copied, s.wanted, s.saves = [], [], []; r = super().sample(x, base_steps); r.update(copied=s.copied, wanted=s.wanted, saved=[r['sha256'], *s.saves], steps_taken=s.seen_steps, situations={k: [i for i in v if s.seen_steps[i]['taken']] for k, v in x['situations'].items()}, number=x['number'])
            bad = P.pictures(r, s.wanted, s.out + '/pictures')
            if bad: raise Failed(f'{len(bad)} first pictures are missing or not as they should be')
            return r
    return Fourth
class Line(str):
    """the number of a line that a box shows instead of a name. The older maker only reads boxes back in which it chose something in capital letters"""
    def isupper(s): return True
def readable(q): return [readable(v) for v in q] if isinstance(q, list) else {k: Line(v) if k == 'is' and isinstance(v, str) and v.isdigit() else readable(v) for k, v in q.items()} if isinstance(q, dict) else q
def run(M, exe, machine, out, set_, build, xs, part, order):
    """the samples of one job, each at most twice, and the tables that anyone may see: no name of a list, no value, only hashes and words for what failed"""
    xs = M.share(xs, tuple(map(int, part.split('/'))), order == 'backward'); C, W = M.C, M.W; print('screen', C.screen(1920, 1080), 'samples', len(xs), flush=True); held = set_ == 'held-back-4'
    m = M.Maker(exe, out); m.quiet = held; rows = []; bad = 0; began = time.time(); tail = [machine.get(k, '') for k in ('build', 'program_sha256', 'installer', 'windows', 'image', 'ansi_code_page', 'system_locale')] + [os.environ.get('GITHUB_SHA', ''), os.environ.get('GITHUB_RUN_ID', ''), order]
    if machine.get('build') != build: raise C.Stop('another build is installed')
    files = lambda id: [f'{d}/{f}' for d, f in [('samples', id + '.rdt'), ('records', id + '.json')] if os.path.exists(f'{out}/{d}/{f}')] + [f'exports/{id}/{f}' for f in (sorted(os.listdir(f'{out}/exports/{id}')) if os.path.isdir(f'{out}/exports/{id}') else ())] + [f'pictures/{f}' for f in sorted(os.listdir(out + '/pictures')) if re.match(re.escape(id) + r'-(first|entered|offered)-', f)]
    def table():
        base = [[f'baseline-{b}', h['sha256'], '', '', 1, ''] for b, (p, h, log) in m.bases.items()]; made = [r[0] for r in rows if r[1] != 'failed']
        for b, (p, h, log) in m.bases.items(): M.shutil.copy(p, f'{out}\\samples\\baseline-{b}.rdt'); dump(f'baseline-{b}', dict(id=f'baseline-{b}', steps=log, **h))
        for name, head, lines in ((set_, HEAD, [q + tail for q in rows + base]), ('contents', ['sample', 'order', 'file', 'sha256'], [[id, order, f, sha(f'{out}/{f}')] for id in made for f in files(id)])):
            with open(f'{out}\\table\\{name}.tsv', 'w', encoding='utf-8', newline='\n') as f: f.write(''.join('\t'.join(map(str, q)) + '\n' for q in [head, *lines]))
    def dump(id, r):
        with open(f'{out}\\records\\{id}.json', 'w', encoding='utf-8') as f: json.dump(r, f, indent=1, ensure_ascii=False)
    def late(): print('stopped by the clock', flush=True); m.c.p.kill() if m.c else None; table(); os._exit(4)
    limit = M.threading.Timer(float(os.environ.get('MINUTES', '110')) * 60, late); limit.daemon = True; limit.start()
    for x in xs:
        why = []
        for attempt in (1, 2):
            try:
                if not m.c: m.start()
                for b in ('new', 'filled') if x['base'] == 'filled' else ('new',): m.base(b, S.BASES[b])
                r = m.sample(dict(x, steps=readable(x['steps'])), S.BASES[x['base']]); r['attempt'] = attempt; box = wrong_choice(r)
                if box: dump(x['id'], r); raise Failed(f'a box did not show what was chosen in it: {box}')
                dump(x['id'], r); rows.append([x['id'], r['sha256'], 'same' if r['saved_again_same'] else 'differs', digest_of(r['steps_taken']), attempt, '; '.join(why)]); print(x['id'], r['sha256'], r['seconds'], len(r['first_pictures']), 'pictures', len(r['copied']), 'texts copied', flush=True)
                if set_.startswith(('try4', 'reserve4')): M.seen(out, x['id'], [], 'long' in r)
                break
            except C.Terms: raise
            except Exception as e:
                said = str(e) if isinstance(e, Failed) else type(e).__name__; why.append(said); print(x['id'], 'failed', attempt, said, flush=True)
                with open(f"{out}\\failed\\{x['id']}-{attempt}.txt", 'w', encoding='utf-8') as f: f.write(M.traceback.format_exc() + '\ndone before:\n' + json.dumps(m.log, ensure_ascii=True)[-6000:])
                W.shot(f"{out}\\failed\\{x['id']}-{attempt}.png")
                for f in files(x['id']): M.shutil.move(f'{out}/{f}', f"{out}/failed/{x['id']}-{attempt}-{f.split('/')[-1]}") if f.startswith('records/') else os.remove(f'{out}/{f}')
                try: m.start()
                except C.Terms: raise
                except Exception: m.c = None
                if attempt == 2: bad += 1; rows.append([x['id'], 'failed', '', '', attempt, '; '.join(why)])
    limit.cancel(); table(); m.c.close() if m.c else None; print('made', len(rows) - bad, 'failed', bad, 'minutes', round((time.time() - began) / 60, 1)); return 1 if bad else 0
def make(argv):
    exe, machine, out, set_, build, ids, part, order = argv[1:9]; ids = ids.split(','); own = [x for x in samples(set_, ids) if x['id'] in ids]
    if {x['id'] for x in own} != set(ids): raise ValueError('a name that this set has not')
    M = importlib.import_module('anytone-rdt-d578uv-make'); R = importlib.import_module('anytone-rdt-d578uv-asked4-make'); keep = sys.argv, M.Maker, M.main, M.LONG.lines, S.samples; code = []
    for d in ('samples', 'records', 'exports', 'pictures', 'table', 'failed', 'notes', 'look'): os.makedirs(f'{out}\\{d}', exist_ok=True)
    with open(machine, encoding='utf-8-sig') as f: info = json.load(f)
    M.Maker = maker_of(M.Maker, M, {x['id']: x['number'] for x in own}); M.LONG.lines = lambda spec: F.long_lines(spec, keep[3]); M.main = lambda: code.append(run(M, exe, info, out, set_, build, own, part, order))      # the maker of the fourth list lays its own steps over this one and calls main
    try: R.make([argv[0], exe, machine, out, ','.join(ids), part, order])
    finally: sys.argv, M.Maker, M.main, M.LONG.lines, S.samples = keep
    return code[0]
def archive(argv):
    folder, path, order = argv[1:4]
    with open(f'{folder}/archives.tsv', 'w', encoding='utf-8', newline='\n') as f: f.write(f'archive\torder\tsha256\tbytes\n{os.path.basename(path)}\t{order}\t{sha(path)}\t{os.path.getsize(path)}\n')
    return 0
def main():
    what, *rest = sys.argv[1:]
    if what == 'jobs':
        with open(rest[0], encoding='utf-8') as f: print('matrix=' + json.dumps(dict(include=jobs(f.read()))))
        return 0
    return {'make': make, 'archive': archive}[what]([sys.argv[0], *rest])
if __name__ == '__main__': sys.exit(main())
