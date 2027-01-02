# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Tests of the scripts that need no CPS and no Windows. The combo box here behaves like those of the CPS: an arrow key past an end leaves the box and the next one changes its neighbour."""
import multiprocessing, importlib, inspect, itertools, os, random, shutil, sys, tempfile, types, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
F = importlib.import_module('anytone-rdt-d578uv-fields')
class U:
    def __getattr__(s, n): return lambda *a: 0
fake = types.ModuleType('anytone-rdt-d578uv-win'); fake.U = U(); fake.T = U(); fake.K = U(); fake.pid = lambda h: 0; sys.modules['anytone-rdt-d578uv-win'] = fake
C = importlib.import_module('anytone-rdt-d578uv-cps')
C.time = types.SimpleNamespace(sleep=lambda s: None, time=lambda n=itertools.count(): next(n) / 100)
class Box(C.Cps):
    """a CPS with one combo box and a neighbour that must not be changed"""
    def __init__(s, choices, held): s.c, s.i, s.lit, s.here, s.neighbour, s.byarrow = choices, held, True, True, 0, False
    def focus(s, w, f): s.here = True; s.lit = False
    def crop(s, w, f):
        t = s.c[s.i].encode()[:20].ljust(20); on = b'\x00\x78\xd4' if s.lit and s.here else b'\xff\xff\xff'
        return F.Picture(20, 12, b''.join((on if x == 32 else bytes((x, x, x))) if y % 2 else on for y in range(12) for x in t))
    def press(s, *names, times=1):
        for _ in range(times):
            k = names[0]; last = len(s.c) - 1
            if not s.here: s.neighbour += 1; continue
            if k in ('up', 'down'):
                j = s.i + (1 if k == 'down' else -1)
                if 0 <= j <= last: s.i = j; s.lit = s.byarrow = True
                else: s.here = False
            elif k == 'end': s.i = last; s.lit = True; s.byarrow = False
            elif k == 'home' and s.byarrow and s.i == last: s.here = False
            elif k == 'home': s.i = 0; s.lit = True
    def pick(s, w, f, i, of):
        if of != len(s.c): raise C.Stop('the list has another length')
        s.i = i
class Combos(unittest.TestCase):
    def test_walk_and_choose(s):
        f = ('combo', 0, 0, 20, 12, (0, 0))
        for n in (1, 2, 3, 4, 5, 16, 300):
            for held in {0, 1 % n, n // 2, max(n - 2, 0), n - 1}:
                b = Box([f'choice {i}' for i in range(n)], held); C.press = b.press
                s.assertEqual(len(b.walk(0, f)), n, (n, held))
                for i in {0, n // 2, n - 1}: b.choose(0, f, i, n); s.assertEqual(b.i, i, (n, held))
                s.assertRaises(C.Stop, b.choose, 0, f, n, n); s.assertEqual((b.neighbour, b.here), (0, True))
    def test_lost_keys(s):
        """when keys are lost, a list box is set rightly or the script stops, but a wrong choice is never left without notice"""
        f = ('combo', 0, 0, 20, 12, (0, 0)); r = random.Random(1); right = stopped = 0
        for n in (9, 40, 256):
            for _ in range(60):
                b = Box([f'choice {i}' for i in range(n)], r.randrange(n)); C.press = lambda *a, **k: None if r.random() < 0.01 else b.press(*a, **k); i = r.randrange(n)
                try: b.choose(0, f, i, n); s.assertEqual(b.i, i); right += 1
                except C.Stop: stopped += 1
                s.assertEqual(b.neighbour, 0)
        s.assertGreater(right, 60); s.assertGreater(stopped, 5)
class Names(unittest.TestCase):
    """texts are told from their pictures, whatever the ink"""
    def draw(s, text, ink, w=90, x0=9):
        r = {ch: random.Random(ord(ch)) for ch in text}; d = [[ink[6]] * (3 * w) for _ in range(20)]
        for i, ch in enumerate(text):
            for y in range(5, 14):
                for k in range(15): d[y][3 * (x0 + 6 * i) + k] = ink[r[ch].randrange(7)]
        return F.Picture(w, 20, bytes(v for row in d for v in row))
    def test_word(s):
        a, b, c = F.INKS; want = F.word(s.draw('SLATE', a)); s.assertEqual(F.word(s.draw('SLATE', b, 120, 40)), want); s.assertEqual(F.word(s.draw('SLATE', c, 70, 20)), want); s.assertNotEqual(F.word(s.draw('STALE', a)), want)
        for ink in F.INKS: s.assertEqual(F.word(s.draw('', ink)), (0, 0, b''))
        p = s.draw('SLATE', a); s.assertIsNone(F.word(F.Picture(p.w, p.h, p.rgb.replace(b'\xff\xff\xff', b'\x00\x78\xd4'))))
class Cursor(unittest.TestCase):
    def test_alike(s):
        def p(cursor, mark=()): return F.Picture(20, 14, b''.join(b'\0\0\0' if x == cursor and y > 1 or (x, y) in mark else b'\xff\xff\xff' for y in range(14) for x in range(20)))
        s.assertTrue(F.alike(p(None), p(5))); s.assertTrue(F.alike(p(3), p(5))); s.assertFalse(F.alike(p(None), p(None, {(4, 4)}))); s.assertFalse(F.alike(p(3), p(5, {(9, y) for y in range(5)})))
class Tree(unittest.TestCase):
    def tree(s, n): return [(0,), (0, 0), (0, 1), (0, 2)] + [(0, 0, i) for i in range(n)] + [(0, 1, i) for i in range(10)] + [(0, 2, i) for i in range(4)] + [(0, 1, 7, i) for i in range(25)]
    def test_names(s):
        s.assertEqual(C.named(s.tree(14))['Local Information'], (0, 0, 10)); s.assertEqual(C.named(s.tree(15))['Local Information'], (0, 0, 11)); s.assertEqual(C.named(s.tree(15))['Optional Setting'], (0, 0, 9))
        for n in (13, 16): s.assertRaises(C.Stop, C.named, s.tree(n))
class Refused(unittest.TestCase):
    def test_gone(s):
        """a window whose button has no text at first, as the CPS is at work; one that goes by itself; one without a button"""
        c = Box(['a'], 0); keep = {k: getattr(C, k) for k in ('U', 'W')}; tick = [0]; pressed = []
        def world(goes, named): tick[0] = 0; pressed.clear(); c.p = types.SimpleNamespace(poll=lambda: None); C.U = types.SimpleNamespace(IsWindow=lambda w: here(goes), IsWindowVisible=lambda w: 1); c.windows = lambda: [1] if here(goes) else []; c.button = lambda w, t: button(named)
        def here(goes): tick[0] += 1; return not pressed and (goes is None or tick[0] < goes)
        def button(named):
            if named is None or tick[0] < named: raise C.Stop('no button Close')
            pressed.append(1)
        C.W = types.SimpleNamespace(send=lambda *a, **k: 0, NoAnswer=TimeoutError); c.main = 0
        try:
            world(None, 600); c.gone(1); s.assertEqual(pressed, [1]); world(3, None); c.gone(1); s.assertEqual(pressed, []); world(700, None); c.gone(1); s.assertEqual(pressed, []); world(None, None)
            with s.assertRaises(C.Stop): c.gone(1)
        finally:
            for k, v in keep.items(): setattr(C, k, v)
    def test_choose_item(s):
        items = [('Copy', False), ('Paste', True), ('Insert(Paste)', False)]; c = Box(['a'], 0); keys = []; keep = C.press; C.press = lambda *a: keys.append(a[0]); c.offers = lambda row: items; c.said = lambda: []
        try:
            c.choose_item(1, 'Insert(Paste)'); s.assertEqual(keys, ['down'] * 3 + ['enter'])
            for x in ('Paste', 'Delete'):
                keys.clear()
                with s.assertRaises(C.Stop): c.choose_item(1, x)
                s.assertEqual(keys, ['esc'])
        finally: C.press = keep
    def test_menu(s):
        b = Box(['x'], 0); b.known = set(range(2, 70)); b.main = 1
        for i in (27, 31, 32, 37, 42, 43, 46, 47, 99): s.assertRaises(C.Stop, b.menu, i)
class Grids(unittest.TestCase):
    def test_grid(s):
        """a line of a table inside a window is found where it shows, also when the table has to scroll for it"""
        M = importlib.import_module('anytone-rdt-d578uv-make')
        for g in M.GRIDS.values():
            for lines in ([1, 2, g['shows']], [2, g['lines']], range(1, g['lines'] + 1), [g['lines']]):
                b = Box(['x'], 0); at = dict(top=1, line=1); old = C.press
                def click(w, x, y, **k): at['line'] = at['top'] + (y - g['y']) // 19
                def key(*n, times=1): s.assertEqual(n, ('down',)); at['line'] += 1; at['top'] = max(at['top'], at['line'] - g['shows'] + 1)
                b.at = click; C.press = key; bottom = g['shows']
                try:
                    for line in lines: y, bottom = b.reach(1, g, line, bottom); b.at(1, 0, y); s.assertEqual(at['line'], line)
                finally: C.press = old
class Pictures(unittest.TestCase):
    def test_not_equal_to_nothing(s): s.assertFalse(F.Picture(1, 1, b'abc') == None); s.assertTrue(F.Picture(1, 1, b'abc') == F.Picture(1, 1, b'abc'))
def all_ok(xs, f): return all(map(f, xs))
def open_there(M):
    """pictures that a test would write are dropped"""
    import io
    png = M.png; M.png = lambda p: b''; M.open = lambda *a, **k: io.BytesIO()
    def back(): M.png = png; del M.open
    return back
def line_marks(a):
    """a long list as marks of its lines without their numbers, how many lines it has, how many of the numbers entered by hand are there already or twice, and, if it has friends, whether they are as the plan says: as many as wanted, near both ends and in every part between, none in a line that is edited"""
    import array
    q, hand, f = a; L = importlib.import_module('anytone-rdt-d578uv-long'); rows = L.lines(q); have = {r[1] for r in rows}; n = len(rows); there = None
    if f: got = sorted(L.pick(rows, f['seed'], f['many'], f['but'])); m = f['many'] - 2; near = max(100, n // 50); there = len(set(got)) == f['many'] and not set(got) & set(f['but']) and got[0] <= near and got[-1] >= n - near and all(100 + (n - 200) * i // m <= k <= 100 + (n - 200) * (i + 1) // m for i, k in enumerate(got[1:-1]))
    return array.array('q', (hash(tuple(r[1:])) for r in rows)), n, len(hand) - len(set(hand) - have), there
class Samples(unittest.TestCase):
    """every sample can be carried out as far as that can be told without the CPS"""
    @classmethod
    def setUpClass(k): k.S = importlib.import_module('anytone-rdt-d578uv-samples'); k.M = importlib.import_module('anytone-rdt-d578uv-make'); k.open, k.held, k.fresh = k.S.samples('open'), k.S.samples('held'), k.S.samples('held2')
    def value(s, name, label, v, where):
        T, K, V = s.S.T, s.S.K, s.S.V; known = {t for c in (T.OPTIONAL.get(name) or T.WINDOWS[name]).values() for t in c.values()}; s.assertIn(label, known, where)
        if isinstance(v, dict): s.assertTrue(isinstance(v['at'], int) if 'at' in v else 0 <= v['any'] < 1.001, where); return
        if isinstance(v, list): s.assertTrue(len(v) == 2 and 0 <= v[0] < v[1], (where, label, v)); return
        c = K.CHOICES.get(name, {}).get(label)
        if isinstance(v, bool): s.assertIn(label, V.TICKS, where)
        elif label in T.EDITABLE and name != 'code': s.assertRegex(v, r'^(D[0-7]{3}[NI]|\d+(\.\d)?)$', where)
        elif isinstance(c, list): s.assertIn(v, c, (where, label))
        else: s.assertIsInstance(v, str, (where, label)); s.assertNotEqual(V.kind('optional' if name in T.OPTIONAL else name, name if name in T.OPTIONAL else '', label), 'tick', (where, label, v))
    def steps(s, x):
        for st in x['steps']:
            f = getattr(s.M.Maker, 'do_' + st[0].replace('-', '_')); inspect.signature(f).bind(None, *st[1:])
            if st[0] == 'window':
                s.assertTrue(st[1] in s.S.T.PLACES and (st[1] != 'optional' or st[2] in s.S.T.OPTIONAL), x['id'])
                for label, v in st[4]: s.value(st[2] or st[1], label, v, x['id'])
            elif st[0] == 'import':
                for n, rows in st[1].items():
                    s.assertTrue(all(len(r) == len(s.S.G.HEAD[n]) and all(isinstance(q, str) for q in r) for r in rows), (x['id'], n)); ''.join(q for r in rows for q in r).encode('cp1252')
            elif st[0] == 'look': s.assertTrue(st[1] in s.S.T.PLACES and (st[1] != 'optional' or st[2] in s.S.T.OPTIONAL), x['id'])
            elif st[0] == 'exchange': s.assertEqual(st[1], 'APRS'); s.assertTrue(len(st) == 2 or s.S.G.HEAD['APRS'].count(st[2]) == 1, x['id'])
            elif st[0] == 'far': s.assertEqual(st[1], 'Channel')
            elif st[0] == 'table':
                g = s.M.GRIDS[st[1]]; s.assertTrue(all(1 <= line <= g['lines'] and cells and set(cells) <= set(g['x']) for line, cells in st[2]) and [line for line, _ in st[2]] == sorted(line for line, _ in st[2]), (x['id'], st[1]))
            elif st[0] == 'menu': s.assertIn(st[1], ('Channel', 'Contact/Talk Groups')); s.assertIn(st[3], ('Copy', 'Insert(Paste)'))
            elif st[0] == 'edit': s.assertIn(st[1], C.COMMON + C.DIGITAL + C.ANALOG + ['AM Air', 'Digital Contact List 1']); s.assertNotIn(st[1], C.REFUSED_NODES)
    def test_all(s):
        ids = [x['id'] for x in s.open + s.held + s.fresh]; s.assertEqual(len(ids), len(set(ids)))
        for x in s.open + s.held + s.fresh + [dict(id=b, steps=v) for b, v in s.S.BASES.items()]: s.steps(x); s.assertRegex(x['id'], r'^[A-Za-z0-9_.-]{1,120}$')
    def test_held_back_is_fixed_and_apart(s):
        s.assertEqual(s.held, importlib.import_module('anytone-rdt-d578uv-samples').samples('held')); s.assertFalse({x['group'] for x in s.held} & {x['group'] for x in s.open}); s.assertEqual(s.fresh, importlib.import_module('anytone-rdt-d578uv-samples').samples('held2')); s.assertEqual([x['id'] for x in s.fresh], ['fresh-' + x['id'] for x in s.held]); s.assertFalse({x['group'] for x in s.fresh} & {x['group'] for x in s.open + s.held})
        for a, b in zip(s.held, s.fresh): s.assertEqual(a['base'], b['base']); s.assertEqual([bool([1 for st in a['steps'] if st[0] == k]) for k in ('band', 'operation', 'friend', 'reopen')], [bool([1 for st in b['steps'] if st[0] == k]) for k in ('band', 'operation', 'friend', 'reopen')])
    def test_second_set_apart(s):
        """the second set that is held back shares no codeplug, no seed, no text of four or more signs with a letter in it and no number of six or more digits with the first set or with any open sample, but for fixed texts, and for call signs and DCS tones, of which there are only 60 and 1024. Values are never printed, only how many"""
        import re
        def texts(q):
            if isinstance(q, str): return set(q.split('|')) | {q}
            return set().union(*map(texts, q.values() if isinstance(q, dict) else q)) if isinstance(q, (dict, list, tuple)) else set()
        P = s.S; H = importlib.import_module('anytone-rdt-d578uv-held-back'); seeds = [[f(n) for f, most in ((w[1], 24), (w[2], 12)) for n in range(1, most + 1)] for w in (H.FIRST, H.SECOND)]; s.assertEqual(len(set(seeds[0] + seeds[1])), 72)
        known = {t for q in P.K.CHOICES.values() for l, c in q.items() for t in [l, *(texts(c) if isinstance(c, list) else ())]} | {t for q in P.COLUMNS.values() for v in q for t in texts(str(v))} | texts([list(map(list, P.V.fields()))]) | texts(P.G.HEAD) | texts([P.G.aprs()]) | {t for e in H.EDITS for t in e} | {'hotkey', 'talker_alias', 'All Checked', 'soft', 'ctrl', 'ZZTEST', 'MADE UP', 'Normal Encryption'}
        def every(xs):
            out = set(); todo = [st[1:] for x in xs for st in x['steps']]
            while todo:
                q = todo.pop()
                if isinstance(q, str): out.add(q)
                elif isinstance(q, dict): todo += q.values()
                elif isinstance(q, (list, tuple)): todo += q
            return out | {t for q in out if '|' in q for t in q.split('|')}
        both = {t for t in every(s.fresh) & every(s.open + s.held) - known if (re.search('[A-Za-z]', t) and len(t) > 3 or re.fullmatch(r'\d{6,}', t)) and not re.fullmatch(r'ZZ\dZZ[A-Z]|D[0-7]{3}[NI]', t)}; s.assertEqual(len(both), 0)
        loads = lambda xs: [st[1] for x in xs for st in x['steps'] if st[0] == 'import']; old = loads(s.open + s.held); s.assertFalse(any(q in old for q in loads(s.fresh)))
    def test_every_field_and_choice(s):
        """every field changes in an open sample that changes nothing else, and in every held-back codeplug or a part of them; every choice of every list is used"""
        fields = {(t or w, l) for w, t, l in s.S.V.fields() if s.S.V.kind(w, t, l) != 'shown'}; got = {x['field'] for x in s.open if x['field']}; used = {}; first, second = set(), set()
        for x in s.open + s.held + s.fresh:
            held = second if x['group'].startswith('fresh') else first
            for st in x['steps']:
                if st[0] == 'import' and 'Channel' in st[1] and x['group'].endswith(('random', 'edited')): held.update(('channel', l) for l in ('Channel Name', 'Receive Frequency', 'Transmit Frequency'))
                if st[0] != 'window': continue
                for l, v in st[4]:
                    if x['group'].endswith(('random', 'edited')): held.add((st[2] or st[1], l))
                    elif isinstance(v, list): used.setdefault((st[2] or st[1], l), set()).add(v[0])
        missing = sorted(fields - got); s.assertLessEqual(set(missing), s.S.NO_SINGLE, missing); s.assertLessEqual(fields - first, s.S.NO_HELD_BACK, sorted(fields - first)); s.assertLessEqual(fields - second, s.S.NO_HELD_BACK, sorted(fields - second))
        for w, tab, row, needs, t, n in s.S.list_boxes(): s.assertLessEqual(set(range(n)), used[(tab or w, t)], (w, tab, t))      # a list can be longer than was thought
    def test_corrected(s):
        """a correction leaves every other sample as it was made in the run of commit 030ebb3, and all samples of both sets that were held back"""
        import hashlib, json
        P = importlib.import_module('anytone-rdt-d578uv-samples'); new, more = P.corrected(); names = {x['id'] for x in more}; late = {x['id'] for x in P.wanted() + P.wanted_again()}; first = [x for x in s.open if x['id'] not in late]; s.assertEqual(s.open[:len(first)], first); h = lambda xs: hashlib.sha256(json.dumps(xs).encode()).hexdigest(); s.assertTrue(all(x['id'] in names for x in first[-len(more):]))
        s.assertEqual(h([x for x in first if x['id'] not in names | set(new)]), 'bd977929cef2b98adda9c9c7e5fc2442b2f4092afb7cfedf93e0cab0eb0f96fe'); s.assertEqual(h(s.held), '216073c1b0cf5692823faf92e347bbc1dc3ed8ee77e65007fcda0e4f72492197'); s.assertEqual(h(s.fresh), '6ba7c2f0c597266ebeece821962bd799f2dcd4b4ed964b7c457050715f234e35'); s.assertEqual(h(P.wanted()), 'd6402cd0a1969ce79861367d221ff42d76dc2fcd044f020a3d39f1db68266be4')      # as made in the run of commit 76bca08
    def test_jobs(s):
        J = importlib.import_module('anytone-rdt-d578uv-jobs'); a = J.jobs('open all all 2 main none\nheld all 6 1 second none'); s.assertEqual(len(a), 6); s.assertEqual([(j['name'], j['samples']) for j in J.jobs('held2 all 6 1 second none')][0], ('held2-second-all-1of1-forward', 'samples-held-back-held2-second-all-1of1-forward')); b = J.jobs('open ids=x-1,y-2 all 1 main none forward\nopen ids=x-1,y-2 all 1 main second'); s.assertEqual([j['name'] for j in b], ['open-main-again-1of1-forward', 'open-main_second-named-1of1-forward', 'open-main_second-named-1of1-backward'])
        for bad in ('open all all 1 main none forward', 'open ids=x all 1 main none sideways', 'open all all 1 other none'):
            with s.assertRaises(ValueError): J.jobs(bad)
    def test_compare(s):
        import contextlib, io, tempfile
        Q = importlib.import_module('anytone-rdt-d578uv-compare'); a, b = 'a' * 64, 'b' * 64
        def run(*tables):
            with tempfile.TemporaryDirectory() as d:
                for name, rs in tables:
                    os.makedirs(f'{d}/in/{name}')
                    with open(f'{d}/in/{name}/open.tsv', 'w') as f: f.write('sample\tsha256\trun\tattempt\n' + ''.join(f'{x}\t{y}\t{name[-1]}\t1\n' for x, y in rs))
                sys.argv = ['', d + '/in', d + '/out']
                with contextlib.redirect_stdout(io.StringIO()), s.assertRaises(SystemExit) as e: Q.main()
                return e.exception.code, {r['sample']: r['result'] for r in Q.rows(f'{d}/out/anytone-rdt-d578uv-hashes-open-test.tsv')}
        old = sys.argv
        try:
            s.assertEqual(run(('public-open-test-all-forward', [('x', a)]), ('public-open-test-all-backward', [('x', a)])), (0, {'x': 'same'})); s.assertEqual(run(('public-open-test-all-forward', [('x', a)]), ('public-open-test-all-backward', [('x', b)])), (1, {'x': 'differs'}))
            s.assertEqual(run(('public-open-test-all-forward', [('x', a)])), (1, {'x': 'missing'})); s.assertEqual(run(('public-open-test-again-forward', [('x', a)])), (0, {'x': 'one runner'})); s.assertEqual(run(('public-open-test-again-forward', [('x', 'failed')])), (1, {'x': 'missing'}))
            two = (('public-open-test-all-forward', [('x', 'failed')]), ('public-open-test-all-backward', [('x', a)])); s.assertEqual(run(*two), (1, {'x': 'failed'})); s.assertEqual(run(*two, ('public-open-test-again-forward', [('x', a)])), (0, {'x': 'same'})); s.assertEqual(run(*two, ('public-open-test-again-forward', [('x', b)])), (1, {'x': 'differs'}))
            s.assertEqual(run(('public-open-test-all-forward', [('x', a)]), ('public-open-test-named-forward', [('x', b)]), ('public-open-test-all-backward', [('x', a)]))[0], 1)
            keep = Q.left_out; Q.left_out = lambda: {('open-test-all-forward', 'x')}
            try: s.assertEqual(run(('public-open-test-all-forward', [('x', b)]), ('public-open-test-all-backward', [('x', a)]), ('public-open-test-again-forward', [('x', a)])), (0, {'x': 'same'}))
            finally: Q.left_out = keep
        finally: sys.argv = old
    def test_left_out(s):
        """the lists of files that don't count name jobs and samples that there are, and each only once"""
        Q = importlib.import_module('anytone-rdt-d578uv-compare'); J = importlib.import_module('anytone-rdt-d578uv-jobs'); no = Q.left_out(); ids = {k: {x['id'] for x in v} for k, v in (('open', s.open), ('held', s.held), ('held2', s.fresh))}; s.assertEqual(len(no), 584)
        for job, sample in no: s.assertRegex(job, r'^(open|held2?)-(main|second|control)-[a-z_]+-\d+of\d+-(forward|backward)$'); s.assertIn(sample, ids[job.split('-')[0]])
    def others(s):
        """what the second and the control build make of the third held-back set"""
        o = importlib.import_module('anytone-rdt-d578uv-held-back-3').OTHERS; return {f'third-{k}-{n:02}' for k, ns in o.items() for n in ns} | {'baseline-new'}
    def test_tables(s):
        """the tables on the branch: every sample is there, both runners made it with the same SHA-256, and that hash is in a table that a run signed"""
        Q = importlib.import_module('anytone-rdt-d578uv-compare'); signed = {}; more = {'baseline-new', 'baseline-filled'}
        for d, _, fs in os.walk(Q.HERE + '/anytone-rdt-d578uv-signed-tables'):
            for f in fs:
                for r in Q.rows(f'{d}/{f}') if 'looks' not in f else []: signed.setdefault((f, r['sample']), set()).update((r['sha256'], r.get('other_sha256')))
        L = importlib.import_module('anytone-rdt-d578uv-late'); late = {b: {r['sample'] for r in Q.rows(f'{Q.HERE}/anytone-rdt-d578uv-hashes-late-{b}.tsv')} for b in L.ALL}      # the older samples are made again in parts: no other names than those that the build has to make
        for b, there in late.items(): s.assertLessEqual({'late-edited-02', 'baseline-new'}, there, b); s.assertLessEqual(there, {'late-' + n for n, builds in L.LATE.items() if b in builds} | more, b)
        asked = importlib.import_module('anytone-rdt-d578uv-asked5'); wanted = [q for t in open(f'{Q.HERE}/anytone-rdt-d578uv-asked5-run.txt', encoding='utf-8') for t in [t.removeprefix('# on their way: ')] if t.strip() and t[0] != '#' for q in t.split()[0].split(',')]; waiting = {x['id'] for x in asked.samples(wanted)} - {r['sample'] for r in Q.rows(f'{Q.HERE}/anytone-rdt-d578uv-hashes-asked5-main.tsv')}      # asked for, and not made yet
        for name, want in (('open-main', {x['id'] for x in s.open} | more), ('held-back-main', {x['id'] for x in s.held} | {'baseline-new'}), ('open-second', None), ('open-control', None), ('open-main_second', None), ('open-main_control', None), ('held-back-second', None), ('held-back-control', None), ('held-back-2-main', {x['id'] for x in s.fresh} | {'baseline-new'}), ('held-back-2-second', None), ('held-back-2-control', None), ('long-main', {x['id'] for x in s.S.samples('long')} | {'baseline-new'}), ('long-second', {'long-070013', 'long-070013-edited', 'baseline-new'}), ('long-control', {'long-070013', 'long-070013-edited', 'baseline-new'}), ('wanted3-main', {x['id'] for x in s.S.samples('wanted3')} | {'baseline-new'}), ('rehearsal3-main', {x['id'] for x in s.S.samples('rehearsal3')} | {'baseline-new'}), ('zonebox-main', {'zonebox-1', 'zonebox-2', 'baseline-new'}), *((f'late-{b}', late[b]) for b in late), ('asked4-main', {x['id'] for x in importlib.import_module('anytone-rdt-d578uv-asked4').samples()} | {'baseline-new'}), ('asked5-main', {x['id'] for x in importlib.import_module('anytone-rdt-d578uv-asked5').samples()} - waiting | {'baseline-new'}), ('allcall-main', {x['id'] for x in importlib.import_module('anytone-rdt-d578uv-allcall').samples()} | {'baseline-new'}), ('held-back-3-main', {x['id'] for x in s.S.samples('held3')} | {'baseline-new'}), ('held-back-3-second', s.others()), ('held-back-3-control', s.others()), ('tick-main', None), ('tick-second', None), ('tick-control', None)):
            f = f'anytone-rdt-d578uv-hashes-{name}.tsv'; rs = Q.rows(f'{Q.HERE}/{f}'); s.assertEqual({r['result'] for r in rs}, {'same'}); s.assertEqual(len(rs), len({r['sample'] for r in rs})); s.assertTrue(want is None or {r['sample'] for r in rs} == want, name)
            for r in rs: s.assertIn(r['sha256'], signed[f, r['sample']])
    def test_wanted_apart(s):
        """the samples that were added late share no codeplug, no seed, no text of four or more signs with a letter in it and no number of six or more digits with the samples that are held back, but for the texts of the baselines and the choices of lists. Values of the held-back samples are never printed"""
        import pathlib, re
        def texts(q):
            if isinstance(q, str): return set(re.split(r'\|', q)) | {q}
            return set().union(*map(texts, q.values() if isinstance(q, dict) else q)) if isinstance(q, (dict, list, tuple)) else set()
        P = s.S; late = [x for x in s.open if x['group'] in ('wanted', 'wanted2')]; s.assertEqual(len(late), 89 + 17); s.assertFalse(any(re.search(r'(random|edited)-\d', x['id']) for x in late)); known = texts(list(P.BASES.values())) | texts(P.K.CHOICES) | texts(P.G.HEAD) | {l for q in P.K.CHOICES.values() for l in q} | texts([list(map(list, P.V.fields()))]) | texts([P.G.aprs()]) | {str(v) for q in P.COLUMNS.values() for v in q} | set(C.COMMON + C.DIGITAL + C.ANALOG) | {'AM Air', 'Digital Contact List 1', 'All Checked'}
        ours, theirs = (({t for x in xs for st in x['steps'] for t in texts(st[1:]) if re.search('[A-Za-z]', t) and len(t) > 3 or re.fullmatch(r'\d{6,}', t)} - known) for xs in (late, s.held)); s.assertEqual(len({t for t in ours & theirs if t not in ('ctrl', 'delete', 'soft', 'talker_alias')}), 0); held = [st[1] for x in s.held for st in x['steps'] if st[0] == 'import']; s.assertFalse(any(st[1] in held for x in late for st in x['steps'] if st[0] == 'import'))
        source = lambda n: set(re.findall(r"f'D578UV [^']*'", pathlib.Path(__file__).with_name(f'anytone-rdt-d578uv-{n}.py').read_text(encoding='utf-8'))); ours = {n: source(n) for n in ('more', 'more2')}; s.assertTrue(all(ours.values()) and source('held-back')); s.assertFalse((ours['more'] | ours['more2']) & source('held-back')); s.assertFalse(ours['more'] & ours['more2'])
    def test_edits_hit(s):
        """every edit of the samples that were added a second time meets a record that is there, and what is looked at comes last"""
        node = {'Zone': 'Zone', 'Scan List': 'ScanList', 'Receive Group Call List': 'ReceiveGroupCallList', 'Roaming Channel': 'RoamingChannel', 'Roaming Zone': 'RoamingZone', 'FM': 'FM', 'AM Air': 'AMAir', 'Radio ID List': 'RadioIDList', 'Contact/Talk Groups': 'ContactTalkGroups', 'Channel': 'Channel'}; late = [x for x in s.open if x['group'] == 'wanted2']; s.assertEqual([sum(x['id'].startswith(f'wanted2-{n:02}') for x in late) for n in (1, 2, 3, 4)], [4, 6, 3, 4])
        for x in late:
            steps = x['steps']; kinds = [st[0] for st in steps]; s.assertEqual((kinds[0], kinds.count('import'), kinds.count('reopen')), ('import', 1, 1)); i = kinds.index('reopen'); j = kinds.index('after'); s.assertEqual(set(kinds[j:]), {'after'}); s.assertLessEqual(set(kinds[i + 1:j]), {'edit', 'menu', 'members'}); s.assertFalse({'edit', 'menu', 'members'} & set(kinds[:i])); there = {n: {int(r[0]) for r in steps[0][1].get(k, [])} for n, k in node.items()}; held = None; count = 0
            s.assertFalse(any({1, 2} & v for n, v in there.items() if n != 'AM Air'))
            for st in steps[i + 1:j]:
                if st[0] == 'edit':
                    _, n, row, *keys = st
                    if keys == ['ctrl', 'v']: s.assertTrue(held == n and row > max(there[n]) and row <= 40, (x['id'], st)); there[n].add(row); held = None
                    else: s.assertIn(row, there[n], (x['id'], st)); there[n].remove(row); held = n if keys == ['ctrl', 'x'] else None; count += 1
                elif st[0] == 'menu': s.assertTrue(st[2] in there['Channel'] if st[3] == 'Copy' else st[2] < 11, (x['id'], st)); count += st[3] == 'Copy'
            if x['id'].startswith('wanted2-04'): s.assertEqual(count, 10)
            for st in steps: s.assertTrue(hasattr(s.M.Maker, 'do_' + st[0].replace('-', '_')), st[0])
    def test_shown(s):
        """a field with the focus is looked at again after Tab; what no known text looks like is told as not read"""
        L = s.M; draw = Names().draw; ink = F.INKS; state = dict(tab=0, box='', shut=0); values = {'Radio ID': ('ID PLUM', 0), 'Scan List': ('', 0), 'Receive Group List': ('NOBODY', 1), 'Contact': ('TG OBOE', 2)}; places = {l: (l,) for l in values}; name = ('name',)
        def crop(w, f):
            if f == name: return draw(state['box'], ink[0], 200)
            l = 'Contact' if f == L.CONTACT else f[1]; t, k = values[l]; p = draw(t, ink[k])
            if l == 'Contact': x = next(x for x in range(p.w) if any(min(p.at(x, y)) < 240 for y in range(p.h))) + 1; p = p.crop(x, 0, p.w - x, p.h)      # a button leaves out the first column
            return F.Picture(p.w, p.h, p.rgb.replace(b'\xff\xff\xff', b'\x00\x78\xd4')) if l == 'Radio ID' and state['tab'] < 2 else p
        c = types.SimpleNamespace(open=lambda *a: 1, tab=lambda *a: 0, picture=lambda w: draw('X', ink[0]), crop=crop, field=lambda w, n, l: name if l == 'Channel Name' else ('off' if l == 'Receive Group List' else 'combo', l), shut=lambda: state.update(shut=state['shut'] + 1), focus=lambda *a: 0, clear=lambda *a: state.update(box=''), text_in=lambda w, f: state['box'])
        m = object.__new__(L.Maker); m.c = c; m.at_once = False; m.words, m.trace = {}, False; m.lists = [{'RadioIDList': [['3', '99', 'ID PLUM', '']], 'ContactTalkGroups': [['8', '77', 'TG OBOE']]}]; m.after = [('channel', '', 11)]; old = (C.press, C.type_text, L.png, L.W, L.FIXED); state['tab'] = 0; m.out = 'x'; import io; L.open = lambda *a: io.BytesIO()
        try:
            C.press = lambda *a, **k: state.update(tab=state['tab'] + 1); C.type_text = lambda t: state.update(box=t); L.png = lambda p: b''; L.FIXED = ['Off', '8']; L.W = types.SimpleNamespace(text=lambda w: 'Channel Information Edit---11'); r, = m.show('z')
        finally:
            C.press, C.type_text, L.png, L.W, L.FIXED = old; del L.open
        again = importlib.import_module('anytone-rdt-d578uv-more2'); s.assertEqual([again.records(11, n)[0][2] for n in (5, 8, 12, 3)], [0, 2, 3, 4])      # CELLO, HARP (line 14), OBOE, TUBA, VIOLIN, as the window shows them
        s.assertEqual(r['fields'], {'Contact': 'TG OBOE', 'Radio ID': 'ID PLUM', 'Scan List': '', 'Receive Group List': None}); s.assertEqual((r['greyed'], r['missing'], state['shut']), (['Receive Group List'], [], 2))
    def test_shares(s):
        for back in (False, True): s.assertEqual(sorted(x['id'] for i in range(7) for x in s.M.share(s.open, (i, 7), back)), sorted(x['id'] for x in s.open))
        last = [[bool([1 for st in x['steps'] if st[0] == 'default-channel']) for x in s.M.share(s.open, (i, 7), back)] for i in range(7) for back in (False, True)]; s.assertTrue(all(q == sorted(q) for q in last) and any(map(any, last)))
    def test_clean(s):
        """the last file that the CPS had open when it is started for a sample is the baseline, not the sample before"""
        did = []; m = object.__new__(s.M.Maker); m.tmp = '.'; m.twice = True; m.fresh = lambda: did.append('start'); m.c = types.SimpleNamespace(load=lambda p: did.append(p), save=lambda p: did.append('save')); old = s.M.digest; right = [False, True]
        try:
            s.M.digest = lambda p: dict(sha256='a' if right.pop(0) else 'b'); m.clean('base', dict(sha256='a')); s.assertEqual(did, ['start', 'base', 'start', 'base', 'save'] * 2); right[:] = [False] * 3
            with s.assertRaises(C.Stop): m.clean('base', dict(sha256='a'))
        finally: s.M.digest = old
    def test_tick(s):
        """the samples about one box: the older ones have their old steps, number 2 has every type and distance both ways, and the looks come in the order that was asked for"""
        import re
        P = s.S; L = importlib.import_module('anytone-rdt-d578uv-looks'); B = L.BOX; xs = P.samples('tick'); ids = [x['id'] for x in xs]; s.assertEqual(ids, ['tick-01-a', 'tick-01-b', 'tick-01-c', 'tick-01-d', 'tick-02', 'tick-03', 'tick-04', 'tick-05', 'tick-06', 'tick-07']); older = {x['id']: x for x in s.open + s.held + s.fresh}; s.assertFalse(set(ids) & set(older))
        for x in xs + P.samples('trial'): s.steps(x); s.assertRegex(x['id'], r'^tick-\d\d(-[a-z]+)?$')
        for x in xs[:4]: s.assertEqual(x['steps'], older[x['like'][1]]['steps']); q = L.entered(x['steps'], x['looks'][0][1]); s.assertEqual(q[B], 'On'); s.assertGreater(abs(float(L.apart(q))), 60)
        lines = [L.entered(xs[4]['steps'], i) for i in range(1, 105)]; far = '0 5 46 47 47.25 47.375 47.4 47.5 48 60 260 300'.split(); s.assertFalse(L.entered(xs[4]['steps'], 105))
        for kind in P.K.CHOICES['channel']['Channel Type']:
            q = [(L.apart(r), r[B]) for r in lines if r['Channel Type'] == kind]; s.assertEqual(sorted(a for a, b in q if b == 'On'), sorted(['+0'] + [z + v for v in far[1:] for z in '+-'])); s.assertEqual([a for a, b in q if b == 'Off'], ['+0', '-48', '-260'])
        s.assertEqual([L.entered(xs[5]['steps'], i)[B] for i in range(1, 7)], ['On'] * 6); cells = {tuple(v for i, v in enumerate(r) if i > 4 and P.G.HEAD['Channel'][i] != B) for r in xs[4]['steps'][0][1]['Channel']}; s.assertEqual(len(cells), 1)      # nothing else is different
        mhz = [float(v) for x in xs[4:] for i in range(1, 105) for r in [L.entered(x['steps'], i)] if r for v in (r['Receive Frequency'], r['Transmit Frequency'])]; s.assertTrue(all(136 <= v <= 174 or 400 <= v <= 480 for v in mhz)); s.assertTrue(all(x['looks'][0][1] == [int(r[0]) for r in x['steps'][0][1]['Channel']] for x in xs[4:]))
        did = []; opened = []; m = types.SimpleNamespace(tmp='t', out='o', c=types.SimpleNamespace(opened=opened, save=lambda p: did.append('save'), load=lambda p: did.append('load ' + p)), fresh=lambda: (did.append('start'), opened.clear()), digest=lambda p: dict(sha256='x', size=1)); i = L.HEAD.index('first'); s.assertEqual(L.HEAD[i:i + 12], ['first', 'half_a_second_later', 'after_tab_1', 'after_tab_2', 'after_tab_3', 'focus_first', 'focus_after_tab_1', 'focus_after_tab_2', 'focus_after_tab_3', 'own_look', 'own_look_after', 'own_look_focus'])
        def make(build, order, x):
            q = L.Looks(m, C, F, build, order); q.begin(x); cells = lambda folder: {str(i): {k: 'x', **r} for i in range(1, 200) for k, r in [('n', L.entered(x['steps'], i))] if r}; L.export = cells
            def look(row, tabs=3, end='close', kind='look'): opened.append(('channel', row)); did.append((row, tabs, end)); q.add(kind, row, ['ticked', 'ticked'] + ['not ticked' if row in (2, 5) and t == 0 else 'ticked' for t in range(tabs)], [], end)
            q.look = look; q.keep = lambda name, rows: did.append(('keep', name, rows)); did.clear(); q.after('file', 'x', 'folder'); return q
        old = L.export
        try:
            make('main', 'forward', xs[0]); s.assertEqual([v if isinstance(v, str) else v[0] if v[0] != 'keep' else v[1] for v in did], ['start', 'load file', 1, 'start', 'load file', 1, 1, 1, 1, did[9][0], 1, 'ok', 'start', 'load file', 1, 'ok-at-once', 'start', 'load file', 1, 'ok-after-1']); s.assertNotEqual(did[9][0], 1); s.assertEqual(did[10], (1, 3, 'ok')); s.assertEqual(did[14], (1, 0, 'ok'))
            for order in ('forward', 'backward'):
                q = make('main', order, xs[4]); rows = [v[0] for v in did if isinstance(v, tuple)]; one = list(range(1, 105)); s.assertEqual(rows[:208], one + one[::-1] if order == 'forward' else one[::-1] + one); s.assertEqual(did.count('start'), 3); more = rows[208:]; s.assertEqual(len(more), 12); s.assertEqual(more[::3], more[2::3]); s.assertLessEqual({2, 5}, set(more)); s.assertEqual(L.missing(q.rows), [2, 5]); s.assertEqual({r['export'] for r in q.rows if r['channel'] in more}, {'On'})
                s.assertEqual([q.rows[i]['channel_before'] for i in (0, 1, 104)], ['none', one[0] if order == 'forward' else 104, 'none']); s.assertEqual((q.rows[104]['looks_before_since_start'], q.rows[104]['looks_before_in_all'], q.rows[-1]['looks_before_since_start']), (0, 1, 2)); s.assertTrue(all(list(r) == L.HEAD for r in q.rows))
            for x in xs:                                      # the windows that the steps open themselves, also of channels whose frequencies no step gives
                q = L.Looks(m, C, F, 'main', 'forward'); q.begin(x); L.export = lambda folder: {}
                for st in x['steps']:
                    if st[0] == 'window' and st[1] == 'channel': opened.append(('channel', st[3])); q.add('own', st[3], [], [], 'OK', ('ticked', 'x', 'y')); s.assertEqual((q.rows[-1]['own_look'], q.rows[-1]['first'], q.rows[-1]['channel'], q.rows[-1]['closed_with']), ('ticked', '', st[3], 'OK'))
                q.exported(q.rows, 'folder')
            make('main', 'forward', xs[-1]); s.assertEqual([v[1] for v in did if isinstance(v, tuple) and v[0] == 'keep'], ['ok', 'ok-at-once', 'ok-after-1']); s.assertEqual(xs[-1]['other'][2], 'Reverse On')
            view = dict(top=1, here=1); shown = []; q = L.Looks(m, C, F, 'main', 'forward'); q.begin(xs[4]); L.export = cells = None
            def press(*k, times=1): view['here'] = 1 if k == ('ctrl', 'home') else view['here'] + times; view['top'] = 1 if view['here'] == 1 else max(view['top'], view['here'] - 40)
            def line(n, double=True): view['here'] = view['top'] + n - 1; shown.append(view['here']) if double else None
            m.c.node, m.c.line, m.c.popup = (lambda n: None), line, lambda: 'w'; keep = C.press, getattr(C.W, 'text', None); C.press = press; C.W.text = lambda w: f'Channel Information Edit---{shown[-1]}'
            try: [q.window(n) for n in (1, 40, 41, 42, 104, 43, 41, 1, 60, 60, 2)]
            finally: C.press = keep[0]; del C.W.text
            s.assertEqual(shown, [1, 40, 41, 42, 104, 43, 41, 1, 60, 60, 2]); L.export = old
            make('second', 'backward', xs[4]); s.assertEqual([v[0] for v in did if isinstance(v, tuple)], one[::-1])
        finally: L.export = old
        J = importlib.import_module('anytone-rdt-d578uv-jobs'); s.assertEqual(J.jobs('tick all all 1 main none')[0]['samples'], 'samples-tick-main-all-1of1-forward')
        with s.assertRaises(ValueError): J.jobs('trial all all 1 main none')
        def window(paper, mark, label):
            d = bytearray(b'\xf0' * (600 * 100 * 3)); at = lambda x, y, v: d.__setitem__(slice((y * 600 + x) * 3, (y * 600 + x) * 3 + 3), bytes((v,) * 3)); [at(L.X + i, L.Y + j, mark if mark and i < 7 and j < 3 else paper) for i in range(9) for j in range(9)]; [at(L.X + 20, L.Y + j, label) for j in range(8)]; return F.Picture(600, 100, bytes(d))
        s.assertEqual([L.box(window(*q), F) for q in ((255, 0, 0), (255, None, 0), (240, 160, 160), (240, None, 160), (255, None, 160))], ['not ticked', 'not ticked', 'greyed out, ticked', 'greyed out, not ticked', 'not read']); s.assertEqual(L.box(window(255, 1, 0), F), 'ticked')
    def test_tick_tables(s):
        """the table of looks: every sample that was asked for by each build, both runners alike, every line in a table that a run signed, and what anytone-rdt-d578uv-tick.md says about when the tick shows holds for every picture"""
        Q = importlib.import_module('anytone-rdt-d578uv-compare'); L = importlib.import_module('anytone-rdt-d578uv-looks'); xs = [x['id'] for x in s.S.samples('tick')]; old = {x['like'][1]: x['id'] for x in s.S.samples('tick') if 'like' in x}; table = lambda n: {r['sample']: r['sha256'] for r in Q.rows(f'{Q.HERE}/anytone-rdt-d578uv-hashes-{n}.tsv')}; made = {b: table(f'tick-{b}') for b in ('main', 'second', 'control')}
        s.assertLessEqual(set(xs), set(made['main'])); before = {**table('held-back-main'), **table('open-main'), **table('held-back-2-main')}; s.assertEqual([before[a] for a in old], [made['main'][b] for b in old.values()]); s.assertTrue(all(made['main'][k] == v for b in ('second', 'control') for k, v in made[b].items() if k in made['main']))
        for b in ('second', 'control'): s.assertLessEqual({i for i in xs if i < 'tick-03' or i == 'tick-07'}, set(made[b]))
        rs = Q.rows(Q.HERE + '/anytone-rdt-d578uv-tick-looks.tsv'); s.assertEqual(list(rs[0]), L.HEAD); s.assertEqual({r['sample'] for r in rs}, set(made['main']) - {'baseline-new'}); signed = {tuple(r.get(k, '') for k in L.HEAD) for d, _, fs in os.walk(Q.HERE + '/anytone-rdt-d578uv-signed-tables') for f in fs if f.endswith('-looks.tsv') for r in Q.rows(f'{d}/{f}')}; s.assertTrue(all(tuple(r.values()) in signed for r in rs))
        i, j = L.HEAD.index('first'), L.HEAD.index('focus_first'); shows, focus = L.HEAD[i:j], [L.HEAD[j]] + L.HEAD[j:j + 4]; fields = {'Receive Frequency', 'Transmit Frequency', 'Correct Frequency[Hz]'}; two = {}; n = 0
        for r in rs:
            s.assertEqual(r['as_entered'], 'yes'); key = tuple(r[k] for k in ('sample', 'build', 'look', 'channel', 'looks_before_in_all', 'own_look_after')); two.setdefault(key, {})[r['runner']] = [r[k] for k in shows + focus + ['own_look', 'own_look_focus', 'export']]; left = False
            for k, name in enumerate(shows):
                if not r[name]: continue
                left = left or k > 1 and r[focus[k - 1]] in fields; there = r['export'] == 'On' and 'Reverse On' not in r['other_settings'] and not (left and r['receive'] != r['transmit']); n += 1; s.assertEqual(r[name], 'ticked' if there else 'not ticked', (r['sample'], r['number'], name))
            if r['look'] == 'another way': n += 1; s.assertEqual(r['own_look'], 'not ticked' if r['receive'] != r['transmit'] and 'click into Channel Name' in r['own_look_after'] else 'ticked')
            if r['look'] == 'compared by the script': n += 1; s.assertEqual(r['own_look'], 'ticked' if r['export'] == 'On' and not (r['receive'] != r['transmit'] and r['own_look_focus'] == 'Transmit Frequency') else 'not ticked')
        s.assertEqual(n, 11750); s.assertTrue(all(len(q) == 2 and q['forward'] == q['backward'] for q in two.values()))
    def test_long(s):
        """the long lists: the same lines from the same seed, no number twice, one All Call, texts that fit, callsigns with Q; the edits; and the way to a line of the list by keys, whatever a page down goes"""
        L = importlib.import_module('anytone-rdt-d578uv-long'); xs = s.S.samples('long') + s.S.samples('longtry'); s.assertEqual(len({x['id'] for x in xs}), len(xs)); wide = [L.WIDE[c] for c in L.WIDE]
        s.assertEqual({q[1] // 1000 for q in L.PLAN}, {30, 40, 50, 60, 65, 66, 70, 100, 150, 200, 300, 500}); s.assertEqual({st[1]['lines'] for x in s.S.samples('long') for st in x['steps'] if st[0] == 'long' and st[1]['lines'] > L.MOST}, {500001})
        for x in xs:
            q = next(st[1] for st in x['steps'] if st[0] == 'long'); small = dict(q, lines=3000); rows = L.lines(small); s.assertEqual(rows, L.lines(small)); s.assertEqual([r[0] for r in rows], [str(i) for i in range(1, 3001)]); ns = [int(r[1]) for r in rows]; s.assertEqual(len(set(ns)), 3000); s.assertTrue(all(0 < n < 16776416 for n in ns)); s.assertEqual(ns == sorted(ns), q['order'] == 'up'); s.assertEqual(ns == sorted(ns)[::-1], q['order'] == 'down')
            s.assertEqual(sum(r[8] == 'All Call' for r in rows), 1); s.assertTrue(all(len(t) <= w and t == t.strip() and (t or c in q['empty']) for r in rows for t, w, c in zip(r[2:8], wide, L.WIDE))); s.assertTrue(all(r[2][:1] in ('Q', '') for r in rows)); s.assertEqual({(r[8], r[9]) for r in rows} >= {(a, b) for a in ('Private Call', 'Group Call') for b in ('None', 'Ring', 'Online Alert') if (a, b) != ('Group Call', 'Ring')}, True); s.assertTrue(all(any(not r[2 + list(L.WIDE).index(c)] for r in rows) for c in q['empty']))
        rows = L.lines(L.spec('t', 70013)); now = rows
        for st in L.edits(70013, 'edited'): now = L.edited(now, st)
        s.assertEqual(len(now), 70013 - 6 + 2); s.assertEqual([r[0] for r in now[-2:]], ['70013', '70014']); s.assertEqual({str(i) for i in range(1, 70015)} - {r[0] for r in now}, {'1', '3', '20001', '45678', '69990'}); s.assertEqual([int(r[0]) for r in now], sorted(int(r[0]) for r in now)); s.assertEqual(len({r[1] for r in now}), 70009); s.assertTrue(all(r[2][:1] == 'Q' for r in now)); gone = {r[1] for r in rows} - {r[1] for r in now}; s.assertEqual(len(gone), 9); s.assertEqual(now[0][3], dict(map(tuple, L.person('edited', 1)))['Name'])
        with tempfile.TemporaryDirectory() as d:
            L.G.write(d, {L.LIST: rows}); r = L.compare(rows, f'{d}/{L.LIST}.CSV'); s.assertTrue(r['same'] and r['numbered'] and r['same_order'] and not r['columns']); r = L.compare(now, f'{d}/{L.LIST}.CSV'); s.assertEqual((r['same'], r['missing'][0], r['other'][0], r['columns']), (False, 5, 9, {'Name': 1}))
        C = importlib.import_module('anytone-rdt-d578uv-cps'); at = [0, 0]; opened = []
        class Fake(C.Cps):
            def __init__(z): z.main, z.opened = 0, []
            def node(z, name): at[0] = (int(name.split()[-1]) - 1) * 20000 + 1
            def free(z): pass
            def shut(z): return True
            def keep(z, n): pass
            def line(z, n, double=True): pass
            def windows(z): return [1]
            def loaded(z): pass
        def press(*k):
            if k == ('enter',): opened.append(at[0])
            at[0] += dict(pgdn=at[1], down=1, up=-1).get(k[-1], 0)
        old = C.press, {n: getattr(C.W, n, None) for n in ('text', 'grab', 'rect')}; C.press = press; shots = iter('abbccccc'); s.assertEqual(Fake().still(lambda: next(shots)), 'b'); C.W.text = lambda w: f'Digital Contact Edit---{at[0]}'; C.W.grab = lambda *a: None; C.W.rect = lambda w: (0, 0, 9, 9)
        try:
            for at[1] in (39, 40, 41):
                for n in (1, 2, 40, 41, 205, 19999, 20000, 20001, 33333, 70008, 500000): Fake().person(n); s.assertEqual(opened[-1], n)
            at[1] = 0
            with s.assertRaises(C.Stop): Fake().person(300)
        finally:
            C.press = old[0]
            for n, f in old[1].items(): delattr(C.W, n) if f is None else setattr(C.W, n, f)
        J = importlib.import_module('anytone-rdt-d578uv-jobs'); s.assertEqual(J.jobs('long ids=long-030017 all 1 main none')[1]['samples'], 'samples-long-main-named-1of1-backward')
        with s.assertRaises(ValueError): J.jobs('longtry all all 1 main none')
    def values(s, xs):
        """how many different values each field, column and cell gets in some samples, by what is entered last"""
        import json
        out = {}; add = lambda k, v: out.setdefault(k, set()).add(json.dumps(v))
        for x in xs:
            last = {}
            for st in x['steps']:
                if st[0] == 'window': last.update({((st[2] or st[1], l), st[3]): v for l, v in st[4]})
                elif st[0] == 'table': last.update({((st[1], c), line): v for line, cells in st[2] for c, v in cells.items()})
                elif st[0] == 'band': add(('Model Information', 'mode'), st[2])
                elif st[0] == 'import' and 'APRS' not in st[1]:
                    for n, rows in st[1].items(): add((n, 'records'), len(rows)); [add((n, h), v) for r in rows for h, v in zip(s.S.G.HEAD[n], r)]
            for (k, _), v in last.items(): add(k, v)
        return out
    ONE = {('Other', 'Language'), ('GPSRoaming', 'records'), ('DigitalContactList', 'Call Type'), *(('Channel', c) for c in ('2TONE Decode', 'AES Digital Encryption', 'ARC4', 'Digital Encryption', 'ex_emg_kind')), *(('ScanList', c) for c in ('Scan Mode', 'Priority Channel Select', 'Priority Channel 1', 'Priority Channel 1 RX Frequency', 'Priority Channel 1 TX Frequency', 'Priority Channel 2', 'Priority Channel 2 RX Frequency', 'Priority Channel 2 TX Frequency', 'Revert Channel', 'Look Back Time A[s]', 'Look Back Time B[s]', 'Dropout Delay Time[s]', 'Dwell Time[s]'))}      # one choice, a fixed number of lines, or columns that the import can't set or that are set in the windows, which count by themselves
    def third(s, xs):
        """what every sample of the third kind has to be"""
        L = importlib.import_module('anytone-rdt-d578uv-long'); Q = importlib.import_module('anytone-rdt-d578uv-third')
        ids = [v for x in xs for st in x['steps'] if st[0] == 'window' and st[1] == '5tone' for l, v in st[4] if l in ('BOT Encode ID', 'EOT Encode ID', 'Information ID')]; s.assertTrue(all(v.isdigit() and all(a != b for a, b in zip(v, v[1:])) for v in ids)); s.assertGreater(len({v[:3] for v in ids}), len(ids) // 2)
        for x in xs:
            s.steps(x); kinds = [st[0] for st in x['steps']]; kind = next(k for k in ('random', 'edited', 'long') if '-' + k in x['id']); s.assertEqual(x['base'], 'new'); s.assertNotIn('default-channel', kinds)
            s.assertEqual((kinds[-1], kinds.count('again')), ('again', 1)); air = next(st[1]['AMAir'] for st in x['steps'] if st[0] == 'import'); s.assertEqual([r[0] for r in air], [str(i) for i in range(1, len(air) + 1)]); s.assertTrue(all(st[3] <= len(air) for st in x['steps'] if st[:2] == ['window', 'am']))
            names = x['steps'][-1][3]; ch = [c for c in next(st[1]['Channel'] for st in x['steps'] if st[0] == 'import') if c[1] in names]; s.assertEqual((len(ch), len(set(names))), (10, 10)); s.assertTrue(all(int(c[0]) > (60 if kind == 'edited' else 3) for c in ch)); at = [next(i for i, st in enumerate(x['steps']) if st[0] == k) for k in ('long', 'long-friend')] if kind == 'long' else []
            if at:
                many = x['steps'][at[1]][1]; hand = {st[1] for st in x['steps'] if st[0] == 'long-line' and isinstance(st[1], int)}; s.assertEqual((at[1] - at[0], set(many['but']), many['many']), (1, hand, 8)); s.assertEqual([st for st in x['steps'][at[1] + 1:] if 'friend' in str(st[:2])], [['long-friend', {'out': [2]}], ['long-line', {'friend': 4}, 'delete']] if hand else [])
            if kind == 'long': q = next(st[1] for st in x['steps'] if st[0] == 'long'); s.assertNotIn('DigitalContactList', x['steps'][0][1]); s.assertTrue(20000 < q['lines'] <= L.MOST)
            if kind == 'edited':
                i = kinds.index('reopen'); s.assertEqual([st[3] for st in x['steps'][i:] if st[0] == 'menu'], ['Copy', 'Insert(Paste)'] * 3); s.assertEqual({st[1] for st in x['steps'][i:] if st[0] == 'menu'}, {'Channel', 'Contact/Talk Groups'}); s.assertEqual(kinds[-3:], ['far', 'window', 'again'])
            if kind == 'random':
                last = next(st for st in x['steps'][::-1] if st[2:3] == ['AM/FM']); s.assertEqual([l for l, _ in last[4]][-1], 'AM/FM Function'); s.assertFalse(any(c.get('call') == [1, 3] and c.get('object') == {'at': 0} for st in x['steps'] if st[:2] == ['table', 'keys'] for _, c in st[2])); s.assertGreaterEqual(sum('content' in c for st in x['steps'] if st[:2] == ['table', 'keys'] for _, c in st[2]), 8); s.assertGreaterEqual(sum(st[:2] == ['window', '5tone'] for st in x['steps']), 3)
            quick, codes = {}, any(st[:2] == ['window', 'dtmf'] for st in x['steps'])
            for st in x['steps']:
                if st[:2] == ['table', 'quick']: quick = {n: q['type'][0] for n, q in st[2]}; s.assertTrue(codes or 1 not in quick.values(), x['id'])
                if st[:2] == ['table', 'keys']: s.assertTrue(all(quick.get(q['object']['at']) for _, q in st[2] if q.get('call') == [1, 3] and 'object' in q), x['id'])
                if st[0] == 'import': s.assertTrue(all(r[2][:1] == 'Q' for r in st[1].get('DigitalContactList', [])), x['id'])
        return Q
    def test_third(s):
        """the way the third set is drawn: what each kind has, at least two values of every field also in the few samples of the other builds, and the channels that are opened again"""
        import re
        seed = lambda kind, n: f'D578UV test {kind} {n}'; Q = importlib.import_module('anytone-rdt-d578uv-third'); xs = Q.set_of('test', seed, range(1, 25), range(1, 13), [(30000, 'none', 'mixed', (), True)]); s.third(xs + s.S.samples('thirdtry') + s.S.samples('rehearsal3')); s.assertEqual(xs, Q.set_of('test', seed, range(1, 25), range(1, 13), [(30000, 'none', 'mixed', (), True)]))
        L = Q.L
        for n in (21000, 36007, 88000, 499995):
            for k in range(20):
                e = Q.long_edits(f'x {k}', n); gone = [st[1] for st in e if st[2] == 'delete']; put = [st[1] for st in e if st[2] != 'delete']; s.assertEqual((len(set(gone)), len(set(put))), (6, 6)); s.assertEqual(put, sorted(put)); s.assertEqual(put[-2:], [n, n + 1]); s.assertEqual([len(st[2]) == 1 and st[1] not in gone for st in e if st[2] != 'delete'].count(True), 1); s.assertEqual(sum(len(st[2]) == 1 for st in e if st[2] != 'delete'), 1); s.assertEqual(len(set(gone) & set(put)), 1); s.assertTrue(all(1 <= at <= n for at in gone + put[:-1]) and set(gone) & set(put) <= {i * L.PAGE for i in range(1, 26)}); s.assertLessEqual(n + 1, L.MOST)
        s.assertEqual({k for k, v in s.values(xs).items() if len(v) < 2} - s.ONE, set()); rows = [[str(n), *['x'] * 52] for n in range(1, 200)]; h = s.S.G.HEAD['Channel']
        for n, r in enumerate(rows): r[h.index('Talk Around(Simplex)')], r[h.index('Reverse')] = ('Off', 'On')[n % 2], ('Off', 'On')[n // 2 % 2]
        ns = Q.channels(rows, 'x', [4, 8]); s.assertEqual(len(ns), 10); s.assertEqual([sum((n - 1) % 4 == k for n in ns) for k in (3, 1, 2, 0)], [4, 3, 2, 1]); s.assertFalse({4, 8} & set(ns)); s.assertEqual(ns, Q.channels(rows, 'x', [4, 8])); s.assertEqual(len(Q.channels(rows[:3], 'x')), 3)
        s.assertEqual(Q.air([['2', 'x'], ['5', 'x'], ['', ''], ['41', 'x']], [5]), [2, 41]); J = importlib.import_module('anytone-rdt-d578uv-jobs'); s.assertEqual([J.jobs(f'{k} all all 1 main none')[0]['samples'] for k in ('held3', 'rehearsal3')], ['samples-held-back-3-main-all-1of1-forward', 'samples-rehearsal3-main-all-1of1-forward'])
    def test_every_combination(s):
        """the random and the long samples of a third set have every combination of channel type, band width, optional signal, squelch mode and tone, and what the other builds make has every value of each"""
        Q = importlib.import_module('anytone-rdt-d578uv-third'); W = Q.W; h = Q.G.HEAD['Channel']; at = [h.index(k) for k in W.settings(W.COMBINATIONS[0])]
        def got(steps): names = steps[-1][3]; return {(*(c[i] for i in at[:3]), W.MODES.index(c[at[3]]), c[at[4]] != 'Off') for st in steps if st[0] == 'import' for c in st[1].get('Channel', []) if c[1] in names}
        a = {n: got(Q.at_random(f'all {n}', n)) for n in range(1, 25)}; b = {n: got(Q.long(f'all {n}', n, 30000, 'none', 'mixed', (), n in (1, 3, 4))) for n in range(1, 9)}; e = {n: got(Q.edited(f'all {n}', n)) for n in range(1, 13)}; s.assertEqual(set().union(*a.values(), *b.values()), set(W.COMBINATIONS)); s.assertEqual(len(W.COMBINATIONS), 320)
        few = set().union(*(a[n] for n in (2, 5, 8, 11, 14, 17, 20, 23)), *(b[n] for n in (1, 3, 4)), *(e[n] for n in range(2, 13, 2))); s.assertEqual([len({q[i] for q in few}) for i in range(5)], [4, 2, 4, 5, 2]); s.assertEqual({(q[0], q[1], q[2]) for q in few}, {q[:3] for q in W.COMBINATIONS}); s.assertEqual({(q[0], q[3]) for q in few}, {(q[0], q[3]) for q in W.COMBINATIONS})
    def test_wanted3(s):
        """the friends are private calls that a search finds alone and whose names differ in their first letter; the channels are all combinations, once plain and once with the rest at random"""
        P = s.S; W = importlib.import_module('anytone-rdt-d578uv-wanted3'); L = W.L; xs = P.samples('wanted3'); s.assertEqual(xs, W.samples()); s.assertEqual(len({x['id'] for x in xs}), 31); s.assertFalse({x['id'] for x in xs} & {x['id'] for x in s.open}); h = P.G.HEAD['Channel']; rows = {}
        for x in xs:
            q = next((st[1] for st in x['steps'] if st[0] == 'long'), None)
            if q and str(q) not in rows:
                all = L.lines(q); f = [all[n - 1] for n in next(st[1]['lines'] for st in x['steps'] if st[0] == 'long-friend')]; rows[str(q)] = f; s.assertTrue(all[-1][0] == str(q['lines']) and len({r[1] for r in all}) == len(all)); s.assertTrue(len({r[3][0].lower() for r in f}) == len(f) and all_ok(f, lambda r: r[8] == 'Private Call' and r[3][0].isalnum() and L.alone(r[1], all)))
                more = L.pick(all, 'a test', 8, [50, 60]); s.assertEqual(more, L.pick(all, 'a test', 8, [50, 60])); s.assertTrue(len(set(more)) == 8 and min(more) <= 100 and max(more) >= len(all) - 100 and all_ok(more, lambda n: all[n - 1][8] == 'Private Call')); s.assertEqual([r[9] for r in L.shown(all[:2], {all[0][1]})], ['Online Reminder' if all[0][9] == 'Online Alert' else all[0][9], all[1][9]])
        s.assertEqual([[int(r[0]) for r in f] for f in rows.values()], [list(W.FAR), list(W.HALF)]); s.assertTrue(all_ok(W.HALF[1:], lambda n: 262144 < n <= 500000)); s.assertEqual([st[1:] for st in xs[2]['steps'][-3:]], [[{'out': [7]}], [{'friend': 3}, 'delete'], [300, 'delete']]); s.assertEqual(W.FAR[7], 131072)
        c = [(c[h.index('Reverse')], c[h.index('CTCSS/DCS Encode')] != 'Off', c[h.index('CTCSS/DCS Decode')] != 'Off', c[h.index('Channel Type')], c[h.index('Optional Signal')], c[h.index('Squelch Mode')]) for y in xs if y['id'].startswith('wanted3-02') and not y['id'].endswith('random') for st in y['steps'] if st[0] == 'import' for c in st[1]['Channel']]; s.assertEqual(len(set(c)), 2 * 2 * 2 * 4 * 4 * 5)
        for x in ('plain', 'random'):
            got = [(c, y) for y in xs if y['id'].endswith(x) for st in y['steps'] if st[0] == 'import' for c in st[1]['Channel']]; s.assertEqual([(*(c[h.index(k)] for k in ('Channel Type', 'Band Width', 'Optional Signal')), W.MODES.index(c[h.index('Squelch Mode')]), c[h.index('CTCSS/DCS Decode')] != 'Off') for c, _ in got], W.COMBINATIONS)
            s.assertTrue(all_ok(got, lambda g: g[0][1] in g[1]['steps'][-1][3] and len(g[0][1]) <= 16 and int(g[0][0]) <= 40 and all_ok(g[0][2:4], lambda v: 400 <= float(v) <= 480)))
    def test_pick_friends(s):
        """friends can be chosen in the long lists of the rehearsal and in sorted ones, whose short numbers are in longer ones; near both ends, and every one found alone"""
        L = importlib.import_module('anytone-rdt-d578uv-long'); S = importlib.import_module('anytone-rdt-d578uv-samples'); own = [(next(st[1] for st in x['steps'] if st[0] == 'long'), next(st[1] for st in x['steps'] if st[0] == 'long-friend')) for x in S.samples('rehearsal3') if x['group'] == 'rehearsal3-long']; s.assertEqual(len(own), 2)
        for q, f in own + [(L.spec('a test', 60000, order), dict(seed='a test', many=8)) for order in ('up', 'down')]: s.picked(L, q, f)
    def picked(s, L, q, f):
        rows = L.lines(q); got = L.pick(rows, f['seed'], f['many'], f.get('but', ())); n = len(rows); s.assertEqual(len(set(got)), f['many']); s.assertFalse(set(got) & set(f.get('but', ()))); s.assertLessEqual(min(got), max(100, n // 50)); s.assertGreaterEqual(max(got), n - max(100, n // 50)); s.assertTrue(all(rows[k - 1][8] == 'Private Call' and L.alone(rows[k - 1][1], rows) for k in got))
    def again(s, looks=(), grids=None, friends=None, tables=(), after=()):
        """opens windows again with a CPS that only writes down what is done with it: (what was done, first_pictures)"""
        import io
        M = s.M; done = []; files = []; clock = M.time; pic = F.Picture(1, 1, b'\0\0\0'); note = lambda what, back=None: lambda *a, **k: (done.append(what), back)[1]; keep = (C.press, {k: getattr(M.W, k, None) for k in ('rect', 'grab', 'text')}); png, M.png = M.png, lambda p: b''
        c = types.SimpleNamespace(open=lambda *a: (done.append('open ' + a[0]), 1)[1], tab=note('tab'), at=note('click'), put=note('record'), shut=note('shut'), picture=note('later picture', pic), crop=note('look', pic), field=lambda *a: None, still=lambda take: (done.append('FIRST'), take())[1])
        c.reach = lambda w, g, line, bottom, col=None: (done.append('keys to the next page'), (g['y'], line))[1]; C.press = note('key'); M.W.rect = lambda w: (0, 0, 1, 1); M.W.grab = lambda *a: (1, 1, b'\0\0\0'); M.W.text = lambda w: 'a title'
        try:
            M.time = types.SimpleNamespace(sleep=lambda n: None, time=clock.time); M.open = lambda f, *a, **k: (files.append(f.split('\\')[-1]), io.BytesIO())[1]; m = M.Maker.__new__(M.Maker); m.c, m.out, m.now, m.at_once, m.pictures, m.watch, m.texts, m.looks, m.grids, m.friends, m.tables, m.after, m.lists, m.words = c, 'out', 'x', True, [], None, {}, list(looks), grids or {}, friends, list(tables), list(after), [], {}
            m.learn = lambda *a: None; m.show('x') if after else m.read_again('x'); s.assertEqual(sorted(q['picture'] for q in m.pictures), sorted(f for f in files if '-first-' in f)); return done, m.pictures
        finally:
            C.press, old = keep; M.png = png; M.time = clock; M.__dict__.pop('open', None)
            for k, v in old.items(): setattr(M.W, k, v) if v else delattr(M.W, k)
    def test_first_pictures(s):
        """in a window that is opened again, everything that comes into view is photographed at once, before anything else is done, and is in the list in order: the window, a tab, a record of 5Tone, and every further page of a long table"""
        pic = F.Picture(1, 1, b'\0\0\0'); brings = ('open', 'tab', 'record', 'keys')
        def right(done, tabs=0):
            for i, q in enumerate(done):
                if q.startswith(brings): s.assertEqual(done[i + 1], 'FIRST', done)
            s.assertEqual(done.count('FIRST'), sum(q.startswith(brings) for q in done) + tabs, done)
        done, ps = s.again(looks=[('channel', '', 7, None, {}), ('optional', 'BT', 1, None, {}), ('5tone', '', 1, 4, {})], friends=pic, tables=[('hotkey', [1, 1], {})]); right(done, 1); s.assertEqual([(p['window'], p['tab'], p['row'], p['no'], p['after']) for p in ps], [('channel', '', 7, None, 'opened'), ('optional', '', 1, None, 'opened'), ('optional', 'BT', 1, None, 'tab'), ('5tone', '', 1, None, 'opened'), ('5tone', '', 1, 4, 'record chosen'), ('friend', '', 1, None, 'opened'), ('hotkey', '', 1, None, 'opened'), ('hotkey', '[1, 1]', 1, None, 'tab')])
        done, ps = s.again(after=[('optional', 'Other', 1), ('channel', '', 3)]); right(done); s.assertEqual([p['after'] for p in ps], ['opened', 'tab', 'opened'])
        done, ps = s.again(grids={'2tone-decode': (15, [pic, pic])}); s.assertEqual(done, ['open 2tone', 'FIRST', 'click', 'FIRST', 'click', 'key', 'later picture', 'keys to the next page', 'FIRST', 'later picture', 'shut']); s.assertEqual([(p['picture'], p['tab'], p['after'], p.get('lines')) for p in ps], [('x-first-001.png', '', 'opened', None), ('x-first-002.png', '2tone-decode', 'tab', None), ('x-first-003.png', '2tone-decode', 'next page', [4, 15])])
        for name, g in s.M.GRIDS.items():                     # every table, filled down to any line
            for last in range(1, g['lines'] + 1):
                done, ps = s.again(grids={name: (last, [])}); right(done, 1 if g['tab'] else 0); s.assertEqual([p['picture'] for p in ps], [f'x-first-{i:03}.png' for i in range(1, len(ps) + 1)]); start = 2 if g['tab'] else 1; seen = set(range(1, g['shows'] + 1)); s.assertTrue(all(p['after'] == 'next page' and p['window'] == g['window'] for p in ps[start:]))
                for p in ps[start:]: a, b = p['lines']; s.assertTrue(b - a + 1 == g['shows'] and a - 1 in seen); seen |= set(range(a, b + 1))
                s.assertTrue(set(range(1, last + 1)) <= seen)
        long = [x for x in s.S.samples('rehearsal3') + s.S.samples('held3') if any(st[0] == 'table' and st[2][-1][0] > s.M.GRIDS[st[1]]['shows'] for st in x['steps'])]; s.assertTrue({'rehearsal3-edited-01', 'rehearsal3-random-01', 'rehearsal3-random-02'} <= {x['id'] for x in long}); s.assertFalse([x['id'] for x in s.S.samples('rehearsal3') + s.S.samples('held3') if any(st[0] == 'after' for st in x['steps'])])
    def test_titles(s):
        """the job for two title bars: nothing below them is ever taken, and nothing but the two pictures stays, also when a window doesn't open"""
        import io
        M, W = s.M, s.M.W; J = importlib.import_module('anytone-rdt-d578uv-jobs'); q = J.jobs('titles all all 1 main none\nheld3 all all 1 main none'); s.assertEqual([j['name'] for j in q], ['titles', 'held3-main-all-1of1-forward', 'held3-main-all-1of1-backward']); s.assertRaises(ValueError, J.jobs, 'titles all all 2 main none')
        keep = {k: getattr(W, k, None) for k in ('rect', 'grab', 'bar')}; old = {k: getattr(M, k) for k in ('os', 'shutil', 'png', 'Maker')}; screen, C.screen = C.screen, lambda *a: None
        def run(height, fails=None):
            took, wrote, gone, rows = [], [], [], []
            def opened(name, row):
                rows.append((name, row))
                if row == fails: raise C.Stop('did not open')
                return 1
            c = types.SimpleNamespace(open=opened, still=lambda take: take(), shut=lambda: None, close=lambda: gone.append('CPS'), p=None); W.rect = lambda w: (100, 50, 700, 900); W.bar = lambda w: height; W.grab = lambda x, y, w, h: (took.append((x, y, w, h)), (w, h, b''))[1]
            M.Maker = lambda *a: types.SimpleNamespace(c=c, fresh=lambda: rows.append('new')); M.os = types.SimpleNamespace(listdir=lambda d: ['look', 'pictures', 'work'], makedirs=lambda *a, **k: None); M.shutil = types.SimpleNamespace(rmtree=lambda d, **k: gone.append(d)); M.png = lambda p: b''; M.open = lambda f, *a: (wrote.append(f), io.BytesIO())[1]
            try: M.titles('exe', 'out'); bad = False
            except C.Stop: bad = True
            return took, wrote, gone, rows, bad
        try:
            took, wrote, gone, rows, bad = run(26); s.assertEqual((took, wrote, rows, bad), ([(100, 50, 600, 26)] * 2, ['out\\look\\title-vfo-a.png', 'out\\look\\title-vfo-b.png'], ['new', ('channel', 4001), ('channel', 4002)], False)); s.assertEqual(gone, ['CPS', 'out\\pictures', 'out\\work'])
            took, wrote, gone, rows, bad = run(26, 4002); s.assertTrue(bad and len(wrote) == 1); s.assertEqual(gone, ['CPS', 'out\\pictures', 'out\\work']); took, wrote, gone, rows, bad = run(400); s.assertTrue(bad and not took and not wrote)
        finally:
            C.screen = screen; M.__dict__.pop('open', None)
            for k, v in old.items(): setattr(M, k, v)
            for k, v in keep.items(): setattr(W, k, v) if v else delattr(W, k)
    def test_slow_list(s):
        """on a slow runner the list still moves when the keys are sent, and a window or its title comes late: the click waits until the lines stand, and the window gets its time"""
        W = s.M.W; keep = {k: getattr(W, k, None) for k in ('text', 'rect', 'grab')}; press, C.press = C.press, lambda *a, **k: done.append('keys'); front = s.S.T.PLACES['channel'][2]; done = []; W.rect = lambda w: (0, 0, 900, 900)
        def opens(moves, late=0, title='---1321'):
            done.clear(); state = dict(grabs=0, asked=0); c = object.__new__(C.Cps); c.moved, c.opened, c.grid = False, [], 1; c.node = c.back = c.free = c.keep = lambda *a, **k: None; c.line = lambda n: done.append(('click', state['grabs'])); c.popup = lambda seconds=6: seconds >= 30
            def grab(*a): state['grabs'] += 1; return min(state['grabs'], moves)
            def text(w): state['asked'] += 1; return front + (title if state['asked'] > late else '')
            W.grab, W.text = grab, text; c.open('channel', 1321); return done[:], state['grabs']
        try:
            for moves in (1, 40, 700): did, grabs = opens(moves); s.assertEqual(did[0], 'keys'); s.assertGreater(did[1][1], moves); s.assertEqual(len(did), 2)
            opens(1, late=20)
            for bad in (dict(moves=10 ** 9), dict(moves=1, title='---1281')):
                with s.assertRaises(C.Stop): opens(**bad)
            s.assertEqual([q for q in done if q == 'keys'], ['keys'])
        finally:
            C.press = press
            for k, v in keep.items(): setattr(W, k, v) if v else delattr(W, k)
    def test_vfo(s):
        """VFO A and VFO B are lines 4001 and 4002 of the export and can be drawn among the channels that are opened again; the title of their window has their name and not the number. Every other far line needs its own number there"""
        Q = importlib.import_module('anytone-rdt-d578uv-third'); h = s.S.G.HEAD['Channel']; rows = []
        for n, name in ((7, 'one'), (4001, 'Channel VFO A'), (4002, 'Channel VFO B')): c = [''] * len(h); c[0], c[1], c[h.index(Q.BOX)], c[h.index('Reverse')] = str(n), name, 'Off', 'Off'; rows.append(c)
        s.assertEqual({n for i in range(60) for n in Q.channels(rows, f'a test {i}')}, {7, 4001, 4002}); W = s.M.W; keep = {k: getattr(W, k, None) for k in ('text', 'rect')}; press, C.press = C.press, lambda *a, **k: None; front = s.S.T.PLACES['channel'][2]; am = s.S.T.PLACES['am'][2]
        def opens(name, row, title):
            c = object.__new__(C.Cps); c.moved, c.opened = False, []; c.node = c.back = c.line = c.free = c.keep = c.rest = lambda *a, **k: None; c.popup = lambda *a: 1; W.text = lambda w: title; W.rect = lambda w: (0, 0, 1, 1)
            try: c.open(name, row); return c.opened == [(name, row)] and c.moved == (row > 41)
            except C.Stop: return False
        try:
            for name, row, title, good in (('channel', 4001, front + '---VFO A', True), ('channel', 4002, front + '---VFO B', True), ('channel', 4001, front + '---VFO B', False), ('channel', 4002, front + '---VFO A', False), ('channel', 4000, front + '---VFO A', False), ('channel', 4000, front + '---4000', True), ('channel', 4001, front + '---4001', False), ('channel', 500, front + '---501', False), ('channel', 500, front + '---500', True), ('am', 4001, am + '---VFO A', False), ('am', 50, am + '---50', True), ('channel', 5, front + '---5', True), ('channel', 5, front + '---3700', False), ('am', 5, am + '---55', False)): s.assertEqual(opens(name, row, title), good, (name, row, title))
        finally:
            C.press = press
            for k, v in keep.items(): setattr(W, k, v) if v else delattr(W, k)
    def test_far_friend(s):
        """a friend of a long list: found, added, taken out again by its place among the names, and its contact deleted"""
        import tempfile
        C, M = importlib.import_module('anytone-rdt-d578uv-cps'), s.M; rows = [[str(n), str(5000 + n), 'Q1', name, '', '', '', '', 'Private Call', 'Online Alert'] for n, name in enumerate(('delta', 'Alpha', 'charlie', 'Bravo'), 1)]; did = []; have = []
        pic = types.SimpleNamespace(w=1, h=1, rgb=b'\0\0\0'); c = types.SimpleNamespace(open=lambda n: 1, free=lambda: None, said=lambda: [], members=lambda w: len(have), far_friend=lambda n: have.append(n), at=lambda w, x, y, **k: did.append(y), button=lambda w, b: have.pop() if b == 'Del' else None, picture=lambda w: pic, crop=lambda w, f: 'looks', ok=lambda w: [], found=pic, person=lambda n: did.append(('line', n)) or 1, shut=lambda: None)
        with tempfile.TemporaryDirectory() as d:
            m = object.__new__(M.Maker); m.c, m.out, m.now, m.want, m.far, m.log, m.times, m.by_hand = c, d, 'x', rows, [], [], [], set(); old = open_there(M); keep = C.press; C.press = lambda *k: did.append(k); M.C.press = C.press
            try:
                r = m.do_long_friend(dict(lines=[1, 2, 3])); s.assertEqual([q[0] for q in r['friends']], ['1', '2', '3']); s.assertEqual(have, ['5001', '5002', '5003']); did.clear(); r = m.do_long_friend(dict(out=[2])); s.assertEqual(did[0], 61 + 17); s.assertEqual([q[0] for q in r['friends']], ['1', '2']); r = m.do_long_line(dict(friend=1), 'delete'); s.assertEqual(r['line'], 2); s.assertEqual([q[0] for q in m.want], ['1', '3', '4'])
            finally: C.press = M.C.press = keep; old()
    def test_third_set(s):
        """the third set that is held back: what the plan says of it, at least two values of every field for every build, nothing shared with a sample that anyone has seen, and no number by hand that its long list has already. Values are never printed, only how many"""
        import re
        P = importlib.import_module('anytone-rdt-d578uv-samples'); H = importlib.import_module('anytone-rdt-d578uv-held-back-3'); B = importlib.import_module('anytone-rdt-d578uv-held-back'); L = H.L; xs = P.samples('held3'); s.third(xs); s.assertEqual(xs, H.samples())
        s.assertEqual([x['id'] for x in xs], [f'third-random-{n:02}' for n in range(1, 25)] + [f'third-edited-{n:02}' for n in range(1, 13)] + [f'third-long-{n:02}' for n in range(1, 9)]); s.assertFalse({x['group'] for x in xs} & {x['group'] for k in ('open', 'held', 'held2', 'tick', 'long', 'rehearsal3', 'wanted3') for x in P.samples(k)})
        for few in (xs, [x for x in xs if int(x['id'][-2:]) in H.OTHERS[x['id'].split('-')[1]]]): s.assertEqual({k for k, v in s.values(few).items() if len(v) < 2} - s.ONE, set())
        s.assertEqual([len(H.OTHERS[k]) for k in ('random', 'edited', 'long')], [8, 6, 3])
        n = sorted(q[0] for q in H.LONG); opened = [x for k in ('long', 'rehearsal3', 'longtry', 'thirdtry', 'wanted3', 'wanted3try') for x in P.samples(k)]; long = lambda ys: [st[1] for x in ys for st in x['steps'] if st[0] == 'long']; s.assertFalse(set(n) & {q['lines'] for q in long(opened)}); s.assertEqual([sum(a < k <= b for k in n) for a, b in ((20000, 50000), (50000, 100000), (100000, 300000), (300000, 490000), (L.MOST - 10, L.MOST - 1))], [2, 2, 2, 1, 1]); s.assertGreaterEqual(sum(q[4] for q in H.LONG), 3)
        def texts(q):
            if isinstance(q, str): return set(q.split('|')) | {q}
            return set().union(*map(texts, q.values() if isinstance(q, dict) else q)) if isinstance(q, (dict, list, tuple)) else set()
        def every(xs):
            out = set(); todo = [st[1:] for x in xs for st in x['steps'] if st[0] not in ('long', 'again')]
            while todo:
                q = todo.pop()
                if isinstance(q, str): out.add(q)
                elif isinstance(q, dict): todo += q.values()
                elif isinstance(q, (list, tuple)): todo += q
            return out | {t for q in out if '|' in q for t in q.split('|')}
        known = {t for q in P.K.CHOICES.values() for l, c in q.items() for t in [l, *(texts(c) if isinstance(c, list) else ())]} | {t for q in P.COLUMNS.values() for v in q for t in texts(str(v))} | texts([list(map(list, P.V.fields()))]) | texts(P.G.HEAD) | texts([P.G.aprs()]) | {t for e in B.EDITS for t in e} | {'hotkey', 'talker_alias', 'All Checked', 'soft', 'ctrl', 'keys', 'quick', '2tone-decode', 'Copy', 'Insert(Paste)', 'ZZTEST', 'MADE UP', 'Normal Encryption'}
        rest = s.open + s.held + s.fresh + P.samples('tick') + opened; both = {t for t in every(xs) & every(rest) - known if (re.search('[A-Za-z]', t) and len(t) > 3 or re.fullmatch(r'\d{6,}', t)) and not re.fullmatch(r'ZZ\dZZ[A-Z]|Q[A-Z]\dZZ[A-Z]|D[0-7]{3}[NI]', t)}; s.assertEqual(len(both), 0)
        qs = long(opened); mine = [(x, q) for x in xs for q in long([x])]
        with multiprocessing.get_context('fork').Pool(os.cpu_count()) as pool: marks = pool.map(line_marks, [(q, (), None) for q in qs] + [(q, [v for st in x['steps'] if st[0] == 'long-line' and st[2] != 'delete' for l, v in st[2] if l == 'TG/DMR ID'], next(st[1] for st in x['steps'] if st[0] == 'long-friend')) for x, q in mine], 1)
        seen = set().union(*(m[0] for m in marks[:len(qs)]))
        for (x, q), (got, count, twice, friends) in zip(mine, marks[len(qs):]): s.assertTrue(seen.isdisjoint(got), x['id']); s.assertEqual((count, twice, friends), (q['lines'], 0, True), x['id']); seen.update(got)
    def test_zonebox(s):
        """the two samples about the zone boxes: zones with gaps and none on line 1, no window confirmed, nothing shared with a sample that is held back; and the tab is photographed as soon as the file is open again, without a key, and closed before anything else is done"""
        import re
        Z = importlib.import_module('anytone-rdt-d578uv-zonebox'); P = s.S; M = s.M; xs = Z.samples(); h = P.G.HEAD['Channel']; s.assertEqual([x['id'] for x in xs], ['zonebox-1', 'zonebox-2']); s.assertEqual(xs, Z.samples()); lines = []; words = []
        for x in xs:
            s.assertEqual([st[0] for st in x['steps']], ['new', 'import']); s.assertEqual(x['base'], 'new'); d = x['steps'][1][1]; s.assertEqual(list(d), ['Channel', 'Zone']); by = {c[1]: c for c in d['Channel']}; s.assertEqual([int(c[0]) for c in d['Channel']], list(range(1, len(by) + 1))); at = [int(z[0]) for z in d['Zone']]; lines.append(at)
            s.assertTrue(at[0] > 1 and len(at) > 3 and at[-1] <= 250 and all_ok(zip(at, at[1:]), lambda q: q[1] - q[0] > 1)); s.assertTrue(all_ok(d['Channel'], lambda c: len(c[1]) <= 16 and all_ok(c[2:4], lambda v: 400 <= float(v) <= 480))); s.assertEqual(len({v for c in d['Channel'] for v in c[2:4]}), 2 * len(by))
            for z in d['Zone']:
                m = z[2].split('|'); s.assertTrue(len(set(m)) == len(m) and len(z[1]) <= 16 and z[11] == '0'); s.assertEqual([z[3], z[4]], ['|'.join(by[c][i] for c in m) for i in (2, 3)])
                for i in (5, 8): s.assertIn(z[i], m); s.assertEqual(z[i:i + 3], by[z[i]][1:4])
            words.append(set(by) | {z[1] for z in d['Zone']})
        s.assertFalse(set(lines[0]) & set(lines[1])); s.assertFalse(words[0] & words[1]); parts = {w for q in words for n in q for w in (n, *n.split()) if len(w) > 3}
        def texts(q): return set(re.split(r'[| ]', q)) | {q} if isinstance(q, str) else set().union(*map(texts, q.values() if isinstance(q, dict) else q)) if isinstance(q, (dict, list, tuple)) else set()
        s.assertEqual(len(parts & texts([x['steps'] for k in ('held', 'held2', 'held3') for x in P.samples(k)])), 0); s.assertFalse({x['id'] for x in xs} & {x['id'] for x in s.open})
        done = []; note = lambda what, back=None: lambda *a, **k: (done.append(' '.join([what, *(q for q in a if isinstance(q, str) and '\\' not in q)])), back)[1]; keep = {k: M.__dict__[k] for k in ('Maker', 'main', 'digest', 'G', 'png', 'shutil')}; text = getattr(M.W, 'text', None); picture = {k: getattr(M.W, k, None) for k in ('rect', 'grab')}; press = C.press; old = sys.argv, P.samples; import io
        def main():
            s.assertEqual(sys.argv, ['x', 'exe', 'machine', 'out', 'wanted3', 'all', '0/1', 'forward', 'all', 'none']); s.assertEqual(P.samples('wanted3'), xs); m = M.Maker.__new__(M.Maker); m.out, m.tmp, m.at_once, m.watch, m.want = 'out', 'out', True, None, None; m.times = []
            m.c = types.SimpleNamespace(main=0, asked_on=[], save=note('save'), load=note('load'), exports=note('export'), open=note('open', 1), tab=lambda w, t: done.append('tab ' + t), shut=note('shut', True), still=lambda take: (done.append('picture'), take())[1])
            m.base = lambda *a: ('path', dict(sha256='0'), None); m.clean = note('clean'); m.step = lambda what, *a: (done.append(what), {})[1]; m.fresh = note('fresh'); m.tones = lambda *a: None; r = m.sample(xs[0], []); s.assertEqual([(q['picture'], q['window'], q['tab'], q['after']) for q in r['first_pictures']], [('zonebox-1-first-001.png', 'optional', '', 'opened'), ('zonebox-1-first-002.png', 'optional', 'Work Mode', 'tab')]); s.assertEqual(r['read_again'], [])
        try:
            C.press = note('KEY'); M.main = main; M.digest = lambda p: dict(sha256='1', size=1); M.png = lambda p: b''; M.G = types.SimpleNamespace(compare=lambda *a: []); M.shutil = types.SimpleNamespace(rmtree=lambda *a, **k: None); M.W.text = lambda w: 'a title'; M.W.rect = lambda w: (0, 0, 1, 1); M.W.grab = lambda *a: (1, 1, b'\0\0\0'); M.open = lambda *a, **k: io.BytesIO(); Z.make(['x', 'exe', 'machine', 'out', 'zonebox', 'all', '0/1', 'forward', 'all', 'none'])
        finally:
            C.press = press; sys.argv, P.samples = old; M.__dict__.update(keep); M.__dict__.pop('open', None)
            for k, v in dict(picture, text=text).items(): setattr(M.W, k, v) if v else delattr(M.W, k)
        s.assertEqual(done, ['clean path', 'new', 'import', 'save', 'fresh', 'load', 'open optional', 'picture', 'tab Work Mode', 'picture', 'shut', 'save', 'export']); s.assertIs(M.Maker, keep['Maker'])
    def test_asked4(s):
        """the samples of the fourth list: what each needs is so, played through again from their steps; no text or number is in two of them; and what the request asks for is shared out"""
        import re, tempfile
        A = importlib.import_module('anytone-rdt-d578uv-asked4'); R = importlib.import_module('anytone-rdt-d578uv-asked4-make'); P = s.S; xs = {x['id'][7:]: x for x in A.samples()}; s.assertEqual([len(A.GROUPS[g][1].split()) for g in A.GROUPS], [4, 11, 10, 4, 8, 10, 15, 4, 8, 6, 4, 5, 2, 12, 6]); s.assertEqual(list(xs.values()), A.samples()); seen = {}
        for k, x in xs.items():
            words = set()
            for st in x['steps']:
                s.assertIn(st[0], ('import', 'set', 'rows', 'item', 'keys', 'reopen', 'then', 'back', 'friend', 'look'))
                if st[0] == 'import':
                    with tempfile.TemporaryDirectory() as d: P.G.write(d, st[1])
                    for n, v in st[1].items(): words |= {t for r in v for c in r for t in str(c).split('|') if n not in ('GPSRoaming', 'APRS') and re.search(r'[A-Z]{6}|^\d{7,8}$', t) and t not in ('GROUP CALL',)}
            kinds = [st[0] for st in x['steps']]; s.assertEqual(kinds[kinds.index('then'):], ['then'] * kinds.count('then'), k); s.assertTrue(kinds.count('reopen') < 2)
            for w in words: s.assertFalse(w in seen, (w, k, seen.get(w))); seen[w] = k
        def play(k, node, name=1):
            """the records on their lines, before and after the edits, and the lines on which Move Down was pressed with what was on it and below it"""
            i = importlib.import_module('anytone-rdt-d578uv-asked4'); lists = {i.CHANNEL: 'Channel', i.CONTACT: 'ContactTalkGroups'}; at = {int(r[0]): r[name] for st in xs[k]['steps'] if st[0] == 'import' for r in st[1].get(lists[node], [])}; first = dict(at); held = None; downs = []
            for st in xs[k]['steps']:
                if st[0] not in ('item', 'keys') or st[1] != node: continue
                n = st[2]
                if st[-1] == 'Copy' or st[-1] == 'x': held = at[n]; at.pop(n) if st[-1] == 'x' else None
                elif st[-1] == 'Insert(Paste)': at = {m + (m >= n): v for m, v in at.items()}; at[n] = '+'
                elif st[-1] == 'v': s.assertNotIn(n, at); at[n] = held
                elif st[-1] == 'delete': at.pop(n)
                else: a, b = (n, n + 1) if st[-1] == 'Move Down' else (n - 1, n); u, v = at.pop(a, None), at.pop(b, None); at.update({m: t for m, t in ((a, v), (b, u)) if t}); downs.append((st[-1], u, v))
            return first, at, downs
        chosen = lambda k, window: [st for st in xs[k]['steps'] if st[0] == 'set' and st[1] == window]; key = lambda k: {n: c for st in xs[k]['steps'] if st[0] == 'rows' and st[1] == 'keys' for n, c in st[2]}; line = lambda at, t: next((n for n, v in at.items() if v == t), None)
        for k in ('a2-a', 'a2-b-1', 'a2-b-2', 'a2-c', 'a2-d', 'a2-e', 'a2-f', 'a2-g-1', 'a2-g-2', 'a2-h', 'a2-i'):
            q = key(k); a, b, _ = play(k, A.CONTACT, 2); s.assertIn(1, q); types = [c['digi'].get('is') or c['digi']['type'] for c in q.values() if 'digi' in c]; s.assertEqual(set(types), {'Off', 'Group Call', 'Person Call', 'All Call', 'Call Tip', 'Hot Text', 'State Information'}, k); s.assertTrue(8 <= len(types) and len(a) == 30)
            kind = {r[2]: r[3] for st in xs[k]['steps'] if st[0] == 'import' for r in st[1].get('ContactTalkGroups', [])}; names = sorted(kind); s.assertEqual(sorted(kind.values()).count('All Call'), 1)
            for c in q.values():
                if c.get('object', {}).get('is', 'Off') != 'Off' and 'digi' in c:
                    s.assertEqual(names[c['object']['contact'] - 1], c['object']['is']); s.assertTrue(c['digi']['is'] not in A.OF or A.OF[c['digi']['is']] == kind[c['object']['is']])
            one = q[1].get('object', {}).get('is') if isinstance(q[1].get('object'), dict) else None; lost = [c['digi']['is'] for c in q.values() if 'digi' in c and c['object']['is'] in a.values() and line(a, c['object']['is']) not in b]
            if k == 'a2-a': s.assertEqual(line(a, one), line(b, one))
            if k[:4] == 'a2-b': s.assertTrue(all(lost.count(t) >= 2 for t in A.OF) and line(a, one) not in b)
            if k == 'a2-c': s.assertTrue(line(b, one) == line(a, one) + 1 and b.get(line(a, one)) not in (None, one))
            if k == 'a2-g-1' or k == 'a2-g-2': gone = [c['digi']['is'] for c in q.values() if 'digi' in c and c['object']['is'] not in b.values()]; s.assertTrue(one not in b.values() and set(A.OF) <= set(gone))
            if k == 'a2-f': far = [c['object']['is'] for c in q.values() if (line(b, c['object']['is']) or 0) > 45]; s.assertTrue(len(far) == 4 and sum(line(a, n) in b for n in far) == 1)
            if k == 'a2-h': s.assertEqual(a, b)
        for k in [k for k in xs if k[:3] in ('a2-', 'a8-') and key(k)]:                      # Off is the first choice for Content, then come the texts in the order of their lines
            lists = {n: v for st in xs[k]['steps'] if st[0] == 'import' for n, v in st[1].items()}; on = {}
            for c in key(k).values():
                if 'content' in c: d = {'Hot Text': 'PrefabricatedSMS', 'State Information': 'HotKey_State'}[c['digi']['is']]; e = sorted(lists[d], key=lambda q: int(q[0]))[c['content']['at'] - 1]; s.assertEqual(e[1], c['content']['is']); s.assertGreater(c['content']['at'], 0); on.setdefault(d, set()).add(int(e[0]))
            if k in ('a8-a', 'a8-b'):
                s.assertEqual([len(on['PrefabricatedSMS']), len(on['HotKey_State'])], [4, 4]); gone = [st[2] for st in xs[k]['steps'] if st[0] == 'keys' and st[1] == 'Prefabricated SMS' and st[-1] in ('delete', 'x')]; s.assertTrue(len(gone) == 3 and set(gone) <= on['PrefabricatedSMS'])
                bare = [n for st in xs[k]['steps'] if st[0] == 'rows' and st[1] == 'state' for n, c in st[2] if c == {'text': ''}]; s.assertTrue(len(bare) == (2 if k == 'a8-b' else 0) and set(bare) <= on['HotKey_State'])
        for k in [k for k in xs if k.startswith('a3-')]:
            a, b, downs = play(k, A.CHANNEL); z = {int(r[0]): r[2].split('|') for r in xs[k]['steps'][0][1]['Zone'] if r[2]}; A_, B_ = ([dict(map(lambda v: (v[0], v[1]), st[4]))[l]['is'] for st in chosen(k, 'zone') if len(st[4]) == 2] for l in ('A Channel', 'B Channel')); s.assertTrue(len(z) == 6 and all(5 <= len(m) <= 20 for m in z.values()) and len(a) == 40 and len(A_) == 4 and len(set(A_ + B_)) == 8)
            for st in chosen(k, 'zone'):
                for l, v in st[4]: s.assertTrue(l == 'Zone Name' or z[st[3]][v['at']] == v['is'])
            s.assertEqual(sum(min(m, key=lambda n: line(a, n)) != m[0] for m in z.values()), 2, k)
            if k[:4] in ('a3-b', 'a3-c'): up = [v for _, u, v in downs if u is None]; s.assertEqual(up, A_[:1] if k[3] == 'b' else B_[:3])
            if k[:4] == 'a3-c': own = [z[st[3]] for st in chosen(k, 'zone')]; at = [sorted(line(a, n) for n in m) for m in own]; s.assertTrue(line(a, B_[0]) == at[0][0] and line(a, B_[1]) == at[1][-1] and at[2][0] < line(a, B_[2]) < at[2][-1])
            if k == 'a3-f': s.assertEqual(set(a.values()) - set(b.values()), {A_[0], B_[1], A_[2], B_[2]})
        for k in ('a4-a', 'a4-b', 'a4-c', 'a4-d'):
            a, b, downs = play(k, A.CHANNEL); P1, P2 = ([st[4][i][1]['is'] for st in chosen(k, 'scan')] for i in (1, 2)); gone = set(a.values()) - set(b.values()); s.assertEqual(len(P1), 5); s.assertTrue(k not in ('a4-a', 'a4-b') or gone == {P1[0], P1[1], P2[2], P2[3]}); s.assertTrue(k != 'a4-b' or {1, max(a)} <= {line(a, n) for n in gone}); s.assertTrue(k != 'a4-c' or downs == [('Move Down', None, P1[0])])
        for k in 'abcdefgh':
            rows = dict(zip('abcdefgh', ['ReceiveGroupCallList'] * 2 + ['Zone'] * 2 + ['ScanList'] * 2 + ['RoamingZone'] * 2))[k]; d = xs[f'a9-{k}']['steps'][0][1]; s.assertEqual(sorted(len([m for m in r[2].split('|') if m]) for r in d[rows]), [0, 1, 1, 1, 2]); s.assertEqual(sum(st[0] == 'then' for st in xs[f'a9-{k}']['steps']), 5)
        many = R.jobs('a1,a2,a3,a7 6\n# x\na4-c,a12 1 forward\n'); s.assertEqual(len(many), 13); s.assertEqual(len({j['name'] for j in many}), 13); s.assertEqual(many[0]['ids'].count(','), 39); s.assertIn('-again-', many[-1]['name']); s.assertRaises(ValueError, R.jobs, 'a1,a99 2'); s.assertRaises(ValueError, R.jobs, 'a1 2 back'); import pathlib; s.assertTrue(R.jobs(pathlib.Path(R.HERE, 'anytone-rdt-d578uv-asked4-run.txt').read_text(encoding='utf-8')))
    def test_asked5(s):
        """the samples of the fifth list, played through again from their steps: the line that a box has chosen is empty afterwards, or has another record, at the place that is asked for; and no text or number is in two samples, nor in one of the fourth list"""
        import re, tempfile
        A = importlib.import_module('anytone-rdt-d578uv-asked5'); Q = importlib.import_module('anytone-rdt-d578uv-asked4-make'); four = importlib.import_module('anytone-rdt-d578uv-asked4'); P = s.S; xs = {x['id'][7:]: x for x in A.samples()}; s.assertEqual(list(xs.values()), A.samples()); s.assertEqual(list(xs), A.ORDER); s.assertFalse([k for k in A.ORDER[100:] if any(st[0] == 'import' for st in xs[k]['steps'])]); seen = {}
        C = importlib.import_module('anytone-rdt-d578uv-choices').CHOICES; picked = [(k, st[1], l, v) for k, x in xs.items() for st in x['steps'] if st[0] == 'set' for l, v in st[4] if isinstance(v, str) and l in C.get(st[1], {})]; s.assertGreater(len(picked), 300)
        for k, w, l, v in picked: s.assertIn(v, C[w][l], (k, w, l))      # a text that the list of the window doesn't have stops the sample on the runner
        long = lambda st: {t for v in st[1].items() if v[0] not in ('GPSRoaming', 'APRS') for r in v[1] for c in r for t in str(c).split('|') if re.search(r'[A-Z]{6}|^\d{7,8}$', t)}
        for x in [*four.samples(), *xs.values()]:
            words = {t for st in x['steps'] if st[0] == 'import' for t in long(st)}
            for w in words: s.assertFalse(w in seen, (w, x['id'], seen.get(w))); seen[w] = x['id']
        node = {v: k for k, v in A.NODES.items()}
        def play(k):
            """{list: {line: name}} before and after everything that comes after the file was opened again"""
            now, first, held, line = {}, None, {}, None
            for st in xs[k]['steps']:
                if st[0] == 'import': now.update({n: {int(r[0]): r[A.NAME.get(n, 1)] for r in v} for n, v in st[1].items()})
                elif st[0] == 'set' and st[1] in ('am', 'contact'): now.setdefault({'am': 'AMAir', 'contact': 'ContactTalkGroups'}[st[1]], {})[st[3]] = dict(map(tuple, st[4]))['Name']
                elif st[0] == 'reopen': first = {n: dict(v) for n, v in now.items()}
                elif st[0] == 'lines': rows = [b'"%d","%s"' % (n, t.encode()) for n, t in sorted(now[st[1]].items())] if st[1] != 'DTMFEncode' and st[1] in now else None; now.update({st[1]: {int(r.split(b',')[0].strip(b'"')): r.split(b'"')[3].decode() for r in Q.moved_lines(rows, st[2])}}) if rows is not None else None
                elif st[0] in ('item', 'keys') and st[1] in node and node[st[1]] in now:
                    L = now[node[st[1]]]; n, do = st[2], st[-1]
                    if do in ('Copy', 'c'): held[st[1]] = L[n]
                    elif do == 'x': held[st[1]] = L.pop(n)
                    elif do == 'v': L[n] = held[st[1]]
                    elif do == 'delete': del L[n]
                    elif do == 'Insert(Paste)': L.update(dict([(m + 1, L.pop(m)) for m in sorted(L, reverse=True) if m >= n])); L[n] = '+'
                    else: a, b = (n, n + 1) if do == 'Move Down' else (n - 1, n); s.assertTrue(a in L or b in L); u, v = L.pop(a, None), L.pop(b, None); L.update({m: t for m, t in ((a, v), (b, u)) if t})
            return first, now
        BOX = {'Scan List': 'ScanList', 'Receive Group List': 'ReceiveGroupCallList', 'Radio ID': 'RadioIDList', 'Contact': 'ContactTalkGroups', 'Roaming Zone': 'RoamingZone', 'FM Work Channel': 'FM', 'AM Work Channel': 'AMAir', 'Auto Repeater(UHF)': 'AutoRepeaterOffsetFrequencys', 'Zone': 'Zone'}; BOX.update({f'{t} {c}': 'Zone' for t in ('Priority Zone', 'Startup Zone') for c in 'AB'}, **{f'MEM Zone({c})': 'Zone' for c in 'AB'}, **{f'Report Channel {i}': 'Channel' for i in range(1, 7)}, **{f'{t} Emergency Channel': 'Channel' for t in ('Analog', 'Digital')})
        chosen = lambda k: {(BOX[l], v['is']) for st in xs[k]['steps'] if st[0] == 'set' and not (st[1] == 'gpsroam' and st[3] == 2) for l, v in st[4] if l in BOX and isinstance(v, dict)}
        for k in [k for k in xs if k[:2] == '1-' and k not in ('1-d1', '1-f1', '1-f2')] + ['11-3a', '11-3b', '11-4a', '11-4b']:
            a, b = play(k); c = chosen(k); part = {'c2-1': 1, 'd2-1': 1, 'e1-1': 1, 'c2-2': 2, 'd2-2': 2, 'e1-2': 2}.get(k[2:]); s.assertGreaterEqual(len(c), 4 if k[2] == 'a' else 2 if k[3] == '4' else 10, k)
            for kind, name in c:
                old = next(n for n, t in a[kind].items() if t == name); low, high = min(a[kind]), max(a[kind]); s.assertGreater(low, 1)
                if part and (part == 1) != (kind == 'Channel'): s.assertEqual(a[kind], b[kind]); continue
                if k[:4] == '11-3': s.assertTrue(b[kind].get(old, name) != name, (k, kind)); continue
                s.assertNotIn(old, b[kind], (k, kind)); left = list(b[kind]) or [0]; near = kind == 'Channel'      # of two channels only one can be the first or the last of all
                s.assertTrue({'a': old < min(left) or near, 'b': min(left) < old < max(left), 'c': old > max(left) or near, 'd': left == [0], 'e': min(left) < old < max(left)}['b' if k[:2] == '11' else k[2]], (k, kind, old, left))
        for k in ('4-a', '4-b', '4-c', '4-d', '4-e', '4-f'):
            a, b = play(k); a, b = a['ContactTalkGroups'], b['ContactTalkGroups']; table = next(dict(map(tuple, st[2])) for st in xs[k]['steps'] if st[0] == 'rows' and st[1] == 'keys'); kind = {r[2]: r[3] for r in xs[k]['steps'][0][1]['ContactTalkGroups']}; line = {t: n for n, t in a.items()}; s.assertEqual((len(a), len(table)), (14, 24)); nine = [table[i]['object']['is'] for i in range(1, 10)]; s.assertEqual(len(set(nine)), 9); lost = [i for i in range(1, 10) if line[nine[i - 1]] not in b]
            s.assertEqual(lost, {'e': [*range(2, 10)], 'f': [2, 3, 5, 6, 8, 9]}.get(k[2], [*range(1, 10)])); s.assertEqual([[table[i]['digi']['is'] for i in range(1, 10)].count(t) for t in A.OF], [3, 3, 3]); s.assertTrue(all(b[line[table[i]['object']['is']]] == table[i]['object']['is'] for i in range(13, 19)))
            for i, c in table.items(): s.assertEqual(sorted(kind)[c['object']['contact'] - 1], c['object']['is']); s.assertTrue(c['digi']['is'] not in A.OF or kind[c['object']['is']] == A.OF[c['digi']['is']])
            if k == '4-c': s.assertIn(min(a), [line[t] for t in nine])
            if k == '4-d': s.assertIn(max(a), [line[t] for t in nine])
            if k == '4-f': s.assertTrue(all(b[line[nine[i]]] != nine[i] for i in (0, 3, 6)))
        for k in ('5-a', '5-b', '5-c', '5-d'):
            a, b = (q['Channel'] for q in play(k)); line = {t: n for n, t in a.items()}; d = xs[k]['steps'][0][1]; own = {w: {int(r[0]): r[2].split('|') for r in d[n]} for w, n in (('zone', 'Zone'), ('scan', 'ScanList'))}; two = {w: [[v for l, v in st[4] if isinstance(v, dict)] + [st[3]] for st in xs[k]['steps'] if st[0] == 'set' and st[1] == w] for w in own}; ins = min(a) + 1
            for w, off in (('zone', 0), ('scan', 2)):
                s.assertEqual([[p['is'] == q['is'] for p, q, _ in two[w]], len(own[w])], [[True] * 3 + [False] * 3, 6]); s.assertTrue(all(own[w][n][v['at'] - off] == v['is'] for p, q, n in two[w] for v in (p, q)))
                for p, q, n in two[w]:
                    for v in (p, q): n0 = line[v['is']]; s.assertNotIn(n0 + (n0 >= ins), b, (k, v['is']))
            if k == '5-c': s.assertEqual([two['zone'][i][0]['is'] for i in (0, 3)], [a[min(a)]] * 2)
            if k == '5-d': s.assertEqual([two['zone'][i][0]['is'] for i in (0, 3)], [a[max(a)]] * 2)
        for k in ('1-f1', '1-f2'):
            st = xs[k]['steps']; one, two = [dict(map(tuple, q[4])) for q in st if q[:2] == ['set', 'dtmf']]; c = [f"M{dict(map(tuple, q[4]))['DTMF ID']['is']}" for q in st if q[:2] == ['set', 'channel']]; now = {**one, **two}; s.assertEqual([now[n] == '' for n in c], [True, False, True, False, True]); s.assertEqual(now[c[1]], one[c[3 if k == '1-f2' else 1]]); s.assertTrue({one[c[i]] for i in (0, 2, 4)} <= set(now.values()) and all(0 < int(n[1:]) < 17 for n in now))
        for k, line in (('vfo-a', 4001), ('vfo-b', 4002)):
            st = xs[k]['steps']; v = {q[3]: dict(map(tuple, q[4])) for q in st if q[:2] == ['set', 'channel']}; s.assertEqual(({c['Channel Type'] for c in v.values()}, set(v)), ({A.ANALOG, A.MIXED_A}, {4001, 4002})); s.assertTrue(all(c['Reverse'] is True and 'Talk Around(Simplex)' not in c for c in v.values())); s.assertEqual(next(q[3] for q in st if q[0] == 'then'), line)
        code = [[c[1] for c in xs['dtmf-a']['steps'][0][1]['DTMFEncode']], [c[1] for c in xs['dtmf-b']['steps'][0][4]]]; s.assertEqual((len(set(code[0] + code[1])), [len(c) for c in code]), (32, [16, 16])); s.assertLessEqual(max(map(len, code[0] + code[1])), 14)
        for k in ('own-a', 'own-b'): st = xs[k]['steps']; d = next(q[1] for q in st if q[0] == 'import'); M_ = next(q[4] for q in st if q[:2] == ['set', 'dtmf']); s.assertTrue(all(min(int(c[0]) for c in d[n]) > 1 for n in ('RadioIDList', '2ToneEncode', '5ToneEncode')) and 'M1' not in dict(map(tuple, M_))); s.assertFalse(any(w in dict(map(tuple, q[4])) for q in st if q[:2] == ['set', 'channel'] for w in ('Radio ID', 'DTMF ID', '2Tone ID', '5Tone ID')))
        numbers = [{c[10] for c in xs[k]['steps'][0][1]['GPSRoaming'][:6]} for k in ('unit-a', 'unit-b')]; feet = {c[10] for x in four.samples() if x['id'] in ('asked4-a14-a', 'asked4-a14-b') for c in x['steps'][0][1]['GPSRoaming'][:6]}; metres = {c[10] for k in ('10-4a', '10-4b') for c in xs[k]['steps'][0][1]['GPSRoaming']}
        for v in numbers: s.assertEqual([len({str(c) for c in v} & {str(c) for c in w}) for w in (feet, metres)], [3, 3])
        for k, n in (('11-7a', 5), ('11-7b', 4)): st = xs[k]['steps']; z = [int(r[0]) for r in st[0][1]['Zone']]; s.assertTrue(len(z) == n and min(z) > 1); s.assertEqual([q for q in st[1:] if q[0] not in ('then', 'once-more')], [] if n == 5 else [['set', 'optional', 'Power-on', 1, [['Default Startup Channel', 'On']]]]); s.assertEqual(next(q[2] for q in st if q[0] == 'then'), 'Power-on')
        for k in ('12-a', '12-b'):                            # what is left of each list is all on one side of the record that a box has chosen, or nothing is left
            st = xs[k]['steps']; b_ = k[-1] == 'b'; a, b = play(k); lists = st[0][1]; L = A.NAME; line = {t: n for n, t in a['Channel'].items()}; gone = set(a['Channel'].values()) - set(b['Channel'].values()); s.assertEqual(len(gone), 3); pick = {l: v['is'] for q in st if q[0] == 'set' for l, v in q[4] if isinstance(v, dict) and 'is' in v and l != 'Scan List'}
            for kind in ('Zone', 'ScanList'): own = {int(r[0]): r[2].split('|') for r in lists[kind]}; lost = [set(m) <= gone for m in own.values()]; s.assertEqual(lost, [True, False, True, False, True], k); s.assertEqual([bool(set(m) & gone) for m in own.values()], lost)
            zone = [r[1] for r in lists['Zone']]; s.assertEqual([zone.index(pick[l]) for l in ('MEM Zone(A)', 'MEM Zone(B)', 'Startup Zone A', 'Startup Zone B')], [4, 4 if b_ else 2, 0, 0]); s.assertEqual([pick[f'Startup Channel {c}'] for c in 'AB'], [lists['Zone'][0][2]] * 2); s.assertEqual(lists['Zone'][0][0] in {str(n) for n in b['Zone']}, not b_)
            scan = [r[1] for r in lists['ScanList']]; i = P.G.HEAD['Channel'].index('Scan List'); s.assertEqual(sorted(r[i] for r in lists['Channel'] if r[i] in scan), sorted([scan[0], scan[2], scan[4]] * 2)); vfo = {q[3]: dict(map(tuple, q[4])) for q in st if q[:2] == ['set', 'channel']}; s.assertEqual([(n, scan.index(v['Scan List']['is'])) for n, v in vfo.items() if 'Scan List' in v], [(4002, 4) if b_ else (4001, 2)])
            kind = {r[1]: r[4] for r in lists['Channel']}; now = {n: kind[t] for n, t in b['Channel'].items()}; d, n = (line[pick[f'{w} Emergency Channel']] for w in ('Digital', 'Analog')); s.assertEqual((now[d], now[n], abs(d - n)), (A.ANALOG, A.DIGITAL, 1)); left = [q for q, t in now.items() if t == A.DIGITAL]; s.assertTrue(len(left) > 2 and (max(left) < d if b_ else min(left) > d)); s.assertTrue(any(q < n for q, t in now.items() if t == A.ANALOG))
            table = next(q[2] for q in st if q[:2] == ['rows', 'keys']); text = {w: {int(r[0]): r[1] for r in lists[n]} for w, n in (('Hot Text', 'PrefabricatedSMS'), ('State Information', 'HotKey_State'))}; chosen_ = {w: [c['content']['is'] for _, c in table if c['digi']['is'] == w] for w in text}; s.assertEqual(chosen_, {w: list(v.values()) for w, v in text.items()}); off = dict(map(tuple, next(q[2] for q in st if q[:2] == ['rows', 'state']))); s.assertEqual((sorted(b['PrefabricatedSMS']), sorted(off)), ([], [*text['State Information']][::3]) if b_ else ([*text['Hot Text']][1:3], [*text['State Information']]))
            s.assertEqual(sum(v.get('Color Code') == '15' and v.get('TX Interrupt') == 'High priority' and v['DMR MODE'] in C['channel']['DMR MODE'][2:] for v in vfo.values()), 1); s.assertEqual(sum(v.get('Band Width') == '25K' and v['Channel Type'] == A.MIXED_A and v['Optional Signal'] != 'Off' for v in vfo.values()), 1)
        for k in ('11-1a', '11-1b'): a, b = play(k); s.assertTrue(len(a['ContactTalkGroups']) == 2 and not set(a['ContactTalkGroups']) & set(b['ContactTalkGroups']))
        for k in ('gap-a', 'gap-b'): a, b = play(k); a, b = a['ContactTalkGroups'], b['ContactTalkGroups']; block = sorted(a)[:14]; s.assertEqual(block, list(range(block[0], block[0] + 14))); s.assertTrue(k == 'gap-b' or b[block[0]] == '+' and all(b[n + 1] == a[n] for n in a)); s.assertTrue(k == 'gap-a' or sum(a.get(n) != b.get(n) for n in a) == 4)
        a, b = (q['Channel'] for q in play('gap-c')); kind = {r[1]: r[4] for r in xs['gap-c']['steps'][0][1]['Channel']}; line = {t: n for n, t in a.items()}; c = [v['is'] for st in xs['gap-c']['steps'] if st[0] == 'set' for l, v in st[4] if isinstance(v, dict) and l in ('Priority Channel 1', 'Analog Emergency Channel', 'Digital Emergency Channel')]; s.assertTrue(len(c) == 6 and all(b[line[t]] != t and kind[b[line[t]]] == kind[t] for t in c))
        for k in 'abcdefgh':
            st = xs[f'2-{k}']['steps']; kind = {r[1]: r[4] for r in st[0][1]['Channel']}; line = {r[1]: int(r[0]) for r in st[0][1]['Channel']}; name = {n: t for t, n in line.items()}; after = dict(kind); after.update({name[q[3]]: q[4][0][1] for q in st if q[0] == 'set' and q[1] == 'channel'}); picks = [[v['is'] for l, v in q[4] if isinstance(v, dict)] for q in st if q[0] == 'set' and q[1] in ('aprs', 'alarm')]; D, N = picks[0] + picks[1][1:], picks[1][:1]; s.assertEqual((len(D), {kind[t] for t in D}, {kind[t] for t in N}), (9, {A.DIGITAL}, {A.ANALOG})); left = sorted(line[t] for t in after if after[t] == A.DIGITAL and kind[t] == A.DIGITAL)
            s.assertTrue(k in 'gh' or all(after[t] != kind[t] for t in D + N)); s.assertTrue(all({'a': n < left[0], 'b': n < left[0], 'c': left[0] < n < left[-1], 'd': left[0] < n < left[-1], 'e': n > left[-1], 'f': n > left[-1]}[k] for n in map(line.get, D)) if k not in 'gh' else len(set(after.values())) == 1)
        for k in 'abc':
            H = P.G.HEAD['Channel']; ch = {int(r[0]): dict(zip(H, r)) for r in xs[f'7-{k}']['steps'][0][1]['Channel']}; f = lambda *c: {tuple(ch[n][q] for q in c) for n in ch}; s.assertEqual((len(ch), len(f('Channel Type', 'DMR MODE', 'Simplex', 'Reverse', 'Talk Around(Simplex)')), len(f('DMR MODE', 'Simplex', 'Color Code'))), (200, 128, 128)); s.assertEqual(sum(c['Receive Frequency'] == c['Transmit Frequency'] for c in ch.values()), 100); seen_ = [st[3] for st in xs[f'7-{k}']['steps'] if st[0] == 'then']
            s.assertTrue(k == 'c' or len({tuple(ch[n][q] for q in ('Channel Type', 'DMR MODE', 'Simplex', 'Reverse')) for n in seen_}) == 64 and {str(c) for c in (0, 2, 4, 5, 7, 8, 10, 12, 15)} <= {ch[n]['Color Code'] for n in seen_ if (ch[n]['DMR MODE'], ch[n]['Simplex']) == ('0', 'Off')})
        s.assertEqual({(r[3], r[4]) for r in xs['8-a']['steps'][0][1]['ContactTalkGroups']}, {(a, b) for a in ('Private Call', 'Group Call', 'All Call') for b in ('None', 'Ring', 'Online Alert')})
        for x in ('4a', '4b'): v = [int(r[10]) for r in xs[f'10-{x}']['steps'][0][1]['GPSRoaming']]; s.assertTrue(len(set(v)) == 32 and 1 <= min(v) and max(v) <= 30000)
        s.assertEqual(Q.moved_lines([b'"3","A"', b'"5","B,5"', b'7,C'], [[3, [4, 5]], [7, []]]), [b'"4","A"', b'"5","A"']); s.assertRaises(ValueError, Q.moved_lines, [b'"3","A"'], [[4, [5]]])
        for x in xs.values():
            for st in x['steps']:
                s.assertIn(st[0], ('import', 'set', 'rows', 'item', 'keys', 'reopen', 'then', 'lines', 'once-more', 'friend', *(('long', 'long-friend') if x['id'] == 'asked5-long-a' else ())))
                if st[0] == 'import':
                    with tempfile.TemporaryDirectory() as d: P.G.write(d, st[1])
                if st[0] == 'rows': s.assertEqual([n for n, _ in st[2]], sorted(n for n, _ in st[2])); s.assertLessEqual(max(n for n, _ in st[2]), s.M.GRIDS[st[1]]['lines'])
        old = Q.A, Q.NAME
        try: Q.A, Q.NAME = A, 'asked5'; many = Q.jobs('1,4 5\n5-a,gap-c 1 forward\n'); s.assertEqual(len(many), 11); s.assertEqual((many[0]['ids'].count(','), many[-1]['ids']), (21, 'asked5-5-a,asked5-gap-c')); s.assertTrue(many[-1]['name'].startswith('asked5-main-again-')); s.assertRaises(ValueError, Q.jobs, '1-a9 1'); import pathlib; s.assertTrue(Q.jobs(pathlib.Path(Q.HERE, 'anytone-rdt-d578uv-asked5-run.txt').read_text(encoding='utf-8')))
        finally: Q.A, Q.NAME = old
    def test_asked4_looks(s):
        """a finished sample of the fourth list is opened, then its windows come up in their order, each is photographed before any key or click, also a tab, a record of 5Tone and a further page, and closed without OK; only then it is saved again and exported"""
        import io
        R = importlib.import_module('anytone-rdt-d578uv-asked4-make'); M = s.M; done = []; pic = F.Picture(1, 1, b'\0\0\0'); note = lambda what, back=None: lambda *a, **k: (done.append(' '.join([what, *(str(q) for q in a if isinstance(q, (str, int)) and '\\' not in str(q))])), back)[1]
        keep = {k: M.__dict__[k] for k in ('Maker', 'main', 'digest', 'G', 'png', 'shutil', 'time')}; low = {k: getattr(M.W, k, None) for k in ('rect', 'grab', 'text')}; cps, press, old, picked = C.Cps, C.press, (sys.argv, s.S.samples), []
        looks = [['then', 'zone', '', 4], ['then', 'optional', 'AM/FM', 1], ['then', '5tone', '', 1, {'no': 5}], ['then', '2tone', '2tone-decode', 1, {'last': 16}], ['then', 'aprs', '', 1, {'mark': ['APRS Map Icon']}]]
        def main():
            s.assertEqual(sys.argv[4:], ['wanted3', 'ids=asked4-a3-a', '0/1', 'forward', 'all', 'none']); s.assertEqual(s.S.samples('wanted3')[0]['id'], 'asked4-a1-a'); c = object.__new__(C.Cps); c.top, moved = None, []; super_node = c.__class__.__mro__[1].node; c.__class__.__mro__[1].node = lambda *a: None; [(c.node(n), moved.append(c.moved), setattr(c, 'moved', far)) for n, far in (('Zone', False), ('Channel', True), ('Zone', False), ('Zone', False), ('Channel', False), ('Channel', False))]; c.__class__.__mro__[1].node = super_node; s.assertEqual(moved, [False, False, True, False, True, False])      # a list that stands further down keeps its place while another one is shown
            m = M.Maker.__new__(M.Maker); m.out = m.tmp = 'out'; m.at_once, m.watch, m.want, m.times, m.words, m.trace = True, None, None, [], {}, False
            m.c = types.SimpleNamespace(main=0, trail=[], asked_on=[], save=note('save'), load=note('load'), exports=note('export'), open=note('open', 1), tab=lambda w, t: done.append('tab ' + t), at=note('click'), put=note('put'), shut=note('shut', True), still=lambda take: (done.append('PICTURE'), take())[1], field=lambda *a: ('text', 0, 0, 1, 1, None), crop=lambda *a: pic, picture=lambda w: pic, text_in=note('mark', '_'), reach=lambda w, g, line, bottom, col=None: (done.append('keys to the next page'), (g['y'], line))[1])
            m.base = lambda *a: ('path', dict(sha256='0'), None); m.clean = note('clean'); m.fresh = note('fresh'); m.tones = lambda *a: None; m.learn = note('learn'); picked.append(m.sample(dict(id='x', base='new', steps=looks), []))
        try:
            C.press = note('KEY'); M.main = main; M.time = types.SimpleNamespace(sleep=lambda n: None, time=C.time.time); M.digest = lambda p: dict(sha256='1', size=1); M.png = lambda p: b''; M.G = types.SimpleNamespace(compare=lambda *a: [], HEAD=M.G.HEAD); M.shutil = types.SimpleNamespace(rmtree=lambda *a, **k: None); M.W.text = lambda w: 'a title'; M.W.rect = lambda w: (0, 0, 1, 1); M.W.grab = lambda *a: (1, 1, b'\0\0\0')
            M.open = R.open = lambda *a, **k: io.BytesIO(); R.make(['x', 'exe', 'machine', 'out', 'asked4-a3-a', '0/1', 'forward'])
        finally:
            C.press, C.Cps = press, cps; sys.argv, s.S.samples = old; M.__dict__.update(keep); M.__dict__.pop('open', None); R.__dict__.pop('open', None)
            for k, v in low.items(): setattr(M.W, k, v) if v else delattr(M.W, k)
        i, j = done.index('load'), len(done) - 1 - done[::-1].index('save'); inside = done[i + 1:j]; s.assertEqual([q for q in inside if q.startswith('open')], ['open zone 4', 'open optional 1', 'open 5tone 1', 'open 2tone 1', 'open aprs 1']); s.assertEqual(inside.count('shut'), 5); s.assertFalse(any('OK' in q for q in done)); s.assertEqual(done[j + 1], 'export')
        for n, q in enumerate(inside):                        # what brings something into view is followed by its picture
            if q.startswith(('open', 'tab', 'put', 'keys')): s.assertEqual(inside[n + 1], 'PICTURE', inside)
        s.assertEqual(inside[inside.index('open zone 4'):][:3], ['open zone 4', 'PICTURE', 'shut']); s.assertGreater(inside.index('mark 1'), len(inside) - 4)
        s.assertEqual([(p['window'], p['tab'], p['after']) for p in picked[0]['first_pictures']], [('zone', '', 'opened'), ('optional', '', 'opened'), ('optional', 'AM/FM', 'tab'), ('5tone', '', 'opened'), ('5tone', '', 'record chosen'), ('2tone', '', 'opened'), ('2tone', '2tone-decode', 'tab'), ('2tone', '2tone-decode', 'next page'), ('aprs', '', 'opened')]); s.assertEqual(picked[0]['marked'][0]['copied'], '_')
    def test_asked5_reports(s):
        """Report Channel 1 to 8: each names another digital channel, and each loses it, in each of the two cases twice by another type and twice by an empty line; afterwards three digital channels are left, all in front of every line that is named, or none, and neither VFO window is one. And the keys of the VFO windows: two values of each box in each of the two"""
        A = importlib.import_module('anytone-rdt-d578uv-asked5'); xs = {x['id'][7:]: x['steps'] for x in A.samples(['rc', 'key'])}; ways = {}
        for k in 'abcdefgh':
            st = xs['rc-' + k]; i = st.index(A.AGAIN); H = s.S.G.HEAD['Channel']; ch = {int(r[0]): r[H.index('Channel Type')] for r in st[0][1]['Channel']}; name = {int(r[0]): r[1] for r in st[0][1]['Channel']}; box = {l: v for q in st[:i] if q[1] == 'aprs' for l, v in q[4]}; offered = sorted(n for n, t in ch.items() if t == A.DIGITAL); s.assertEqual([(q[3], q[4]) for q in st[:i] if q[1] == 'channel'], [(4001, [['Channel Type', A.ANALOG]]), (4002, [['Channel Type', A.ANALOG]])]); s.assertEqual(list(box), [f'Report Channel {n}' for n in range(1, 9)])
            line = {l: offered[v['at'] - 1] for l, v in box.items()}; s.assertEqual({l: name[n] for l, n in line.items()}, {l: v['is'] for l, v in box.items()}); s.assertEqual(len(set(line.values())), 8); now = dict(ch); how = {}
            for q in st[i + 1:]:
                if q[0] == 'keys': s.assertEqual(q[3], 'delete'); del now[q[2]]; how[q[2]] = 'empty'
                elif q[0] == 'set': now[q[3]] = q[4][0][1]; how[q[3]] = q[4][0][1]
            left = [n for n, t in now.items() if t in (A.DIGITAL, A.MIXED_D)]; s.assertEqual(len(left), 3 if k < 'e' else 0); s.assertTrue(all(n < min(line.values()) for n in left)); [ways.setdefault((k < 'e', l, 'empty' if how[n] == 'empty' else 'type'), []).append(how[n]) for l, n in line.items()]; looks = [q for q in st[i:] if q[0] in ('then', 'once-more')]; s.assertEqual((looks[0][1], looks[-1][1]), ('aprs', 'aprs')); s.assertTrue(now)
        s.assertEqual((len(ways), {len(v) for v in ways.values()}), (32, {2})); s.assertEqual({tuple(sorted(v)) for k, v in ways.items() if k[2] == 'type'}, {(A.MIXED_A, A.ANALOG)} if A.MIXED_A < A.ANALOG else {(A.ANALOG, A.MIXED_A)}); seen = {}
        for k in 'abcdef':
            made = [dict(map(tuple, q[4])) for q in xs['key-' + k] if q[0] == 'set' and q[1] in ('aes', 'arc4')]
            for q in xs['key-' + k]:
                if q[0] == 'set' and q[1] == 'channel': l, v = q[4][-1]; seen.setdefault((l, q[3]), []).append(next(iter(made[v['at'] - 1].values())) if made else v['at'])
        s.assertEqual(len(seen), 6); s.assertTrue(all(len(set(v)) == 2 for v in seen.values()), seen); s.assertEqual({l for l, _ in seen}, {'AES Digital Encryption', 'ARC4 Encryption Code', 'Digital Encryption'})
    def test_asked5_long(s):
        """the sample of the step long with both further keys: one line of the first 40 is left out, the one behind it is the only All Call, two more have another call and alert, and all others are as they were drawn; the maker imports that list, no friend is one of these lines, and their windows are opened as lines of a long list, each photographed at once"""
        import io
        A = importlib.import_module('anytone-rdt-d578uv-asked5'); R = importlib.import_module('anytone-rdt-d578uv-asked4-make'); M = s.M; L = M.LONG; x, = A.samples(['long-a']); q, f = x['steps'][0][1], x['steps'][1][1]; (c, *_), (a, *_), (b, *_) = q['first']; plain = {r[0]: r for r in L.lines(q)}; done, got, files = [], [], {}; pic = F.Picture(1, 1, b'\0\0\0')
        note = lambda what, back=None: lambda *v, **k: (done.append(' '.join([what, *(str(t) for t in v if isinstance(t, (str, int)) and '\\' not in str(t))])), back)[1]; keep = {k: M.__dict__[k] for k in ('Maker', 'main', 'digest', 'G', 'png', 'shutil', 'time')}; low = {k: getattr(M.W, k, None) for k in ('rect', 'grab', 'text')}; cps, wait, old, lines = C.Cps, C.Cps.wait, (sys.argv, s.S.samples, R.A, R.NAME), L.lines
        def main():
            m = M.Maker.__new__(M.Maker); m.out = m.tmp = 'out'; m.n = 0; m.quiet = m.at_once = True; m.watch, m.want, m.times, m.words, m.trace = None, None, [], {}, False
            m.c = types.SimpleNamespace(main=0, trail=[], asked_on=[], save=note('save'), load=note('load'), exports=note('export'), imports=lambda p: [], open=note('open', 1), person=note('person', 1), free=lambda: None, far_friend=note('friend'), found=pic, ok=note('ok', []), at=lambda *v: None, shut=note('shut', True), still=lambda take: (done.append('PICTURE'), take())[1], crop=lambda *v: pic, picture=lambda w: pic)
            m.base = lambda *v: ('path', dict(sha256='0'), None); m.clean = m.tones = m.learn = lambda *v: None; m.fresh = note('fresh'); m.long_after = lambda n, e: got.append(m.want) or {}; got.append(m.sample(next(q for q in s.S.samples('') if q['id'] == 'asked5-long-a'), []))
        try:
            M.main = main; M.time = types.SimpleNamespace(sleep=lambda n: None, time=C.time.time); M.digest = lambda p: dict(sha256='1', size=1); M.png = lambda p: b''; M.G = types.SimpleNamespace(compare=lambda *v: [], HEAD=M.G.HEAD, write=lambda d, v: files.update(v)); M.shutil = types.SimpleNamespace(rmtree=lambda *v, **k: None); M.W.text = lambda w: 'a title'; M.W.rect = lambda w: (0, 0, 1, 1); M.W.grab = lambda *v: (1, 1, b'\0\0\0'); M.os.makedirs, mk = (lambda *v, **k: None), M.os.makedirs
            M.open = R.open = lambda *v, **k: io.BytesIO(); R.A, R.NAME = A, 'asked5'; R.make(['x', 'exe', 'machine', 'out', 'asked5-long-a', '0/1', 'forward'])
        finally:
            M.os.makedirs = mk; L.lines = lines; C.Cps = cps; C.Cps.wait = wait; sys.argv, s.S.samples, R.A, R.NAME = old; M.__dict__.update(keep); M.__dict__.pop('open', None); R.__dict__.pop('open', None)
            for k, v in low.items(): setattr(M.W, k, v) if v else delattr(M.W, k)
        want = files[L.LIST]; s.assertIs(got[0], want); now = {r[0]: r for r in want}; s.assertEqual((set(plain) - set(now), set(now) - set(plain), q['out']), ({str(c - 1)}, set(), [c - 1])); s.assertTrue(3 <= a < c < b <= 40); s.assertEqual([r[0] for r in want if r[8] == 'All Call'], [str(c)])
        s.assertEqual([now[str(n)][8:] for n in (c, a, b)], [['All Call', 'Ring'], ['Group Call', 'Ring'], ['Group Call', 'Online Alert']]); s.assertTrue(all_ok(now, lambda n: now[n][:8] == plain[n][:8] and (now[n] == plain[n] or int(n) in (a, b, c) or plain[n][8] == 'All Call'))); s.assertGreater(len(want), L.PAGE)
        friends = [int(r[0]) for r in got[1]['steps'][1]['friends']]; s.assertEqual(len(set(friends)), 8); s.assertFalse(set(friends) & set(f['but'])); s.assertEqual(set(f['but']), {a, b, c - 1, c, c + 1}); i = done.index('load'); s.assertEqual(done[i + 1:i + 13], [t for n in (c, a, b, c + 1) for t in (f'person 1 {n}'.replace(' 1 ', ' '), 'PICTURE', 'shut')]); s.assertEqual([w[:2] for w in got[1]['windows']['opened_again']], [['digital', n] for n in (c, a, b, c + 1)])
        s.assertNotIn(q['lines'], [st[1]['lines'] for k in ('long', 'longtry', 'rehearsal3', 'held3', 'wanted3') for y in s.S.samples(k) for st in y['steps'] if st[0] == 'long'])
    def test_saves(s):
        """the pilot that saves a codeplug several times: a CPS that changes the file only when the window of the list is looked at is told from one that changes it at every opening, and each session starts anew"""
        Q = importlib.import_module('anytone-rdt-d578uv-saves'); s.assertEqual([x['id'] for x in Q.samples()], ['saves-am-a', 'saves-am-b', 'saves-dtmf-a', 'saves-dtmf-b']); s.assertEqual([Q.changed({'a': ['1', '2']}, {'a': ['1', '3', '4']}), Q.changed({'a': ['1']}, {'a': ['1']})], [[['a', 2, [['2', '3'], ['lines', 2, 3]]]], []])
        for id, by_window in (('saves-dtmf-a', True), ('saves-am-b', False)):
            disk, now, done = {}, {}, []; bad = Q.own(id)[0][0]
            class Cps:
                def load(c, p): now['v'] = disk.get(p, 'first') if by_window else 'second'; done.append('load')
                def save(c, p): disk[p] = now['v']
                def open(c, w, row): now['v'] = 'second' if by_window and w == bad else now['v']; return 1
                def tab(c, w, t): pass
                def picture(c, w): return None
                def shut(c): return True
                def ok(c, w): return []
                def exports(c, e): pass
            m = types.SimpleNamespace(out='o', tmp='t', c=Cps(), fresh=lambda: done.append('fresh'), save_as=lambda p, n: n); r = Q.look(m, id, lambda p: dict(sha256=disk.get(p, 'first')), lambda e: {})
            made = {q['save']: q['as_made'] for q in r['saves']}; s.assertEqual(done, ['fresh', 'load'] * len(Q.sessions(id))); s.assertEqual([made[f'alone-{n}'] for n in (1, 2, 3)], [by_window] * 3); s.assertEqual([made['windows-1'], made['windows-2'], made['export-2'], made['others-2']], [by_window, False, by_window, by_window]); s.assertFalse(made['after-1'])
            s.assertTrue(all(q['as_before'] for q in r['saves'] if q['save'] in ('after-1', 'after-2')))
    def test_allcall(s):
        """the samples about the All Call: played through from their steps, the contact in question is an All Call at the end, on the line that is looked at first; each differs from sample a in the one thing that it is there for; and no text or number is in two samples, nor in one that is held back"""
        import pathlib, re
        A = importlib.import_module('anytone-rdt-d578uv-allcall'); R = importlib.import_module('anytone-rdt-d578uv-asked4-make'); P = s.S; xs = {x['id'][8:]: x for x in A.samples()}; s.assertEqual(list(xs.values()), A.samples()); s.assertEqual(list(xs), list(A.SAMPLES)); seen = {}
        def parts(q): return set(re.split(r'[| ]', q)) | {q} if isinstance(q, str) else set().union(*map(parts, q.values() if isinstance(q, dict) else q)) if isinstance(q, (dict, list, tuple)) else set()
        held = parts([x['steps'] for x in [*s.held, *s.fresh, *P.samples('held3')]]); four = parts([x['steps'] for n in ('asked4', 'asked5') for x in importlib.import_module(f'anytone-rdt-d578uv-{n}').samples()])
        def play(k, kind, window, node):
            """what was done to the contact in question: (how it began, its visits, when the line in front was deleted, its line)"""
            steps = xs[k]['steps']; rows = {int(r[0]): list(r) for r in steps[0][1].get(kind, [])}; s.assertEqual(list(rows), list(range(1, len(rows) + 1))); at = next(st[3] for st in steps if st[0] == 'then' and st[1] == window); began = tuple(rows[at][-2:]) if at in rows else None; calls = sum(r[-2] == 'All Call' for r in rows.values()); done = []
            for st in steps[1:steps.index(A.AGAIN)]:
                if st[:2] == ['set', window]: s.assertEqual(st[3], at); s.assertEqual(done.count('deleted'), k == 'd'); v = dict(st[4]); s.assertTrue(list(v)[0] == 'Name' and v['Call Type'] in ('Private Call', 'All Call')); calls += v['Call Type'] == 'All Call'; done.append((v['Call Type'], v.get('Call Alert')))
                elif st[:2] == ['keys', node]: s.assertEqual(st[2:], [at - 1, 'delete']); s.assertIn(at - 1, rows); del rows[at - 1]; done.append('deleted')
            s.assertEqual(calls, 1); return began, done, at
        ring, none, call = ('Private Call', 'Ring'), ('Private Call', 'None'), ('All Call', None); want = dict(a=(ring, [call, 'deleted'], 3), b=(none, [call, 'deleted'], 3), c=(ring, [call], 3), d=(ring, ['deleted', call], 3), e=(('All Call', 'Ring'), ['deleted'], 3), f=(None, [ring, call, 'deleted'], 34))
        for k in want: s.assertEqual(play(k, 'DigitalContactList', 'digital', A.PEOPLE), want[k], k)
        s.assertEqual([k for k in want if 'ContactTalkGroups' in xs[k]['steps'][0][1]], ['b', 'e']); s.assertEqual([play(k, 'ContactTalkGroups', 'contact', A.TALK) for k in 'be'], [(ring, [call, 'deleted'], 3), (('Group Call', 'Online Alert'), [call, 'deleted'], 3)])
        OLDER = {'tick-01-d': (1, 3), 'random-18': (1, 2), 'random-20': (2, 3), 'random-17': (3, 3), 'random-23': (2, 2)}      # the lines of the All Calls by hand in Contact/Talk Groups and then in Digital Contact List. In the first three the second one came out as a group call, and in asked5-8-c, where it is 8 and 19
        from_steps = lambda x: tuple(next(st[3] for st in x['steps'] if st[0] == 'window' and st[1] == w and ['Call Type', [2, 3]] in [list(v) for v in st[4]]) for w in ('contact', 'digital')); before = {x['id']: x for x in [*s.open, *s.held, *P.samples('tick')]}; s.assertEqual({k: from_steps(before[k]) for k in OLDER}, OLDER)
        for k, by_hand, calls in (('g', {'digital': [3], 'contact': [5]}, ({}, {})), ('h', {'digital': [3], 'contact': []}, ({}, {5: 0, 8: 0})), ('i', {'digital': [], 'contact': [5]}, ({3: 0, 5: 0, 8: 1}, {}))):
            steps = xs[k]['steps']; d = steps[0][1]; s.assertEqual({w: [st[3] for st in steps if st[0] == 'set' and st[1] == w and dict(st[4])['Call Type'] == 'All Call'] for w in by_hand}, by_hand); s.assertFalse([st for st in steps if st[0] == 'keys'])
            s.assertEqual(tuple({int(r[0]): int(r[1] == '16777215') for r in d[n] if r[-2] == 'All Call'} for n in ('DigitalContactList', 'ContactTalkGroups')), calls); s.assertEqual({r[-1] for n in d for r in d[n]}, {'None'})
        d = xs['j']['steps'][0][1]; s.assertEqual([st[0] for st in xs['j']['steps'][:3]], ['import', 'reopen', 'then']); calls = {n: {int(r[0]): (r[1] == '16777215', r[-1]) for r in d[n] if r[-2] == 'All Call'} for n in d}; s.assertEqual(calls, {'DigitalContactList': {n: (n == 10, a) for n, a in A.ALERTS.items()}, 'ContactTalkGroups': {5: (True, 'None'), 8: (False, 'None')}}); s.assertEqual({a for _, a in calls['DigitalContactList'].values()}, {'None', 'Ring', 'Online Alert', 'Online Reminder'})
        for k, x in xs.items():
            kinds = [st[0] for st in x['steps']]; s.assertEqual((x['base'], kinds[0], kinds.count('import'), kinds.count('reopen'), kinds.count('once-more')), ('new', 'import', 1, 1, 1)); i = kinds.index('reopen'); s.assertLessEqual(set(kinds[1:i]), {'set', 'keys'}); looks = [st for st in x['steps'][i + 1:]]; n = looks.index(A.ONCE_MORE); s.assertEqual(looks[:n], looks[n + 1:][::-1]); s.assertEqual(looks[0][1], 'digital')
            for st in x['steps']: s.assertTrue(hasattr(s.M.Maker, 'do_' + st[0]) or st[0] in ('set', 'keys', 'then', 'once-more'))
            words = {t for t in parts([st[1] if st[0] == 'import' else st[4] for st in x['steps'] if st[0] in ('import', 'set')]) if re.fullmatch(r'[A-Z]{8}|\d{7,}', t)} - {'16777215'}; s.assertGreater(len(words), 190); s.assertFalse(words & (held | four))
            for w in words: s.assertNotIn(w, seen); seen[w] = k
            for r in x['steps'][0][1]['DigitalContactList']: s.assertRegex(r[2], r'^QQ\dZZ[D-K]$'); s.assertTrue(all(len(t) <= 16 for t in r[2:8]))
        old = R.A, R.NAME
        try: R.A, R.NAME = A, 'allcall'; js = R.jobs(pathlib.Path(R.HERE, 'anytone-rdt-d578uv-allcall-run.txt').read_text(encoding='utf-8')); s.assertLessEqual(len(js), 11); s.assertEqual({j['order'] for j in js}, {'forward', 'backward'}); s.assertTrue(all(j['name'].startswith('allcall-main-') for j in js))
        finally: R.A, R.NAME = old
    def test_late(s):
        """older samples made again for their pictures: the steps of the older ones, by every build that made them and by the maker that made them; the window in question looked at before all others, and every line of AM Air at the end, line 1 too if the export hasn't got it, without a key; and each file compared with the same build's older one"""
        import pathlib
        Q = importlib.import_module('anytone-rdt-d578uv-late'); M = s.M; P = s.S; A = importlib.import_module('anytone-rdt-d578uv-asked4-make'); R = importlib.import_module('anytone-rdt-d578uv-compare'); xs = Q.samples(); s.assertEqual([x['id'] for x in xs], ['late-' + n for n in Q.LATE]); s.assertEqual((len(xs), {b: sum(b in v for v in Q.LATE.values()) for b in Q.ALL}), (183, dict(main=183, second=113, control=113))); held = {x['id']: x for x in s.held}
        old = {x['id']: x for x in [*s.open, *s.held, *s.fresh, *P.samples('rehearsal3'), *P.samples('tick'), *P.samples('held3'), *(x for n in ('asked4', 'asked5') for x in importlib.import_module(f'anytone-rdt-d578uv-{n}').samples())]}; old.update({f'baseline-{b}': dict(steps=[], base=b) for b in ('new', 'filled')}); first = lambda n: (Q.tick_of(n) or [Q.old_name(n)])[0]; s.assertEqual([(x['steps'][:len(old[first(n)]['steps'])], x['base']) for x, n in zip(xs, Q.LATE)], [(old[first(n)]['steps'], old[first(n)]['base']) for n in Q.LATE]); tail = {n: x['steps'][len(old[first(n)]['steps']):] for x, n in zip(xs, Q.LATE)}; s.assertEqual({n for n, v in tail.items() if v}, {f'{t}-{w}' for t in Q.TICKS for w in Q.WAYS}); s.assertEqual([tail['tick-01-b-' + w] for w in Q.WAYS], [[['reopen'], ['restart'], ['new'], ['last'], q] for q in (['window', 'channel', '', 3, []], ['window', 'channel', '', 3, []], ['press', 'channel', '', 3])])
        s.assertEqual({t: next(q[1] for q in old[t]['looks'] if q[0] == 'one') for t in Q.TICKS}, Q.TICKS); s.assertIn(Q.WINDOW, [(st[1], st[3]) for st in held['edited-02']['steps'] if st[0] == 'window'])
        tables = {b: {r['sample'] for t in Q.TABLES if pathlib.Path(f := f'{R.HERE}/anytone-rdt-d578uv-hashes-{t}-{b}.tsv').exists() for r in R.rows(f)} for b in Q.ALL}; s.assertEqual({n: tuple(b for b in Q.ALL if Q.old_name(n) in tables[b]) for n in Q.LATE}, Q.LATE)
        done = []; keep = sys.argv, M.Maker, M.main, P.samples, A.make, M.Maker.read_again, M.Maker.open_more, C.press, A.A, A.NAME
        def main():
            m = M.Maker.__new__(M.Maker); m.pictures = []; m.first = lambda id, w, window, tab, row, no, after: (done.append((id, window, row, after)), m.pictures.append(dict(window=window, row=row))); m.c = types.SimpleNamespace(open=lambda *a: done.append(a), shut=lambda: done.append('shut') or True)
            for n in ('baseline-new', *(x['id'] for x in P.samples('wanted3'))): m.now = n; m.more_open = None; m.pictures.clear(); m.read_again(n); m.open_more(n, 'folder')
        def asked(argv): done.append((argv[1:], [x['id'] for x in A.A.samples()], A.NAME, A.A.S is P, A.A.G is P.G, A.A.K is P.K)); main_ = P.samples; P.samples = lambda what: A.A.samples(); main(); P.samples = main_
        M.Maker.read_again = lambda m, n: done.append('all ' + n); M.main = lambda: (s.assertEqual(sys.argv[4:], ['wanted3', 'ids=' + ids, '0/1', 'forward', 'all', 'none']), main()); A.make = asked; C.press = lambda *a, **k: done.append('KEY'); lines = {}
        def open_more(m, id, folder):
            for n in lines.get(id, ()): m.c.open('am', n); m.first(id, 0, 'am', '', n, None, 'opened'); m.c.shut()
        M.Maker.open_more = open_more; am = lambda id, n: [('am', n), (id, 'am', n, 'opened'), 'shut']
        try:
            ids = 'late-edited-02,late-edit-am-delete-1'; lines = {'late-edited-02': [1, 3], 'late-edit-am-delete-1': [2, 3]}; Q.make(['x', 'exe', 'machine', 'out', ids, '0/1', 'forward'])
            s.assertEqual(done, ['all baseline-new', ('digital', 3), ('late-edited-02', 'digital', 3, 'opened'), 'shut', 'all late-edited-02', *am('late-edited-02', 1), *am('late-edited-02', 3), 'all late-edit-am-delete-1', *am('late-edit-am-delete-1', 2), *am('late-edit-am-delete-1', 3), *am('late-edit-am-delete-1', 1)])
            done.clear(); ids = 'late-asked4-a7-e'; lines = {}; Q.make(['x', 'exe', 'machine', 'out', ids, '0/1', 'backward']); s.assertEqual(done, [(['exe', 'machine', 'out', ids, '0/1', 'backward'], [ids], 'late', True, True, True), 'all baseline-new', 'all ' + ids, *am(ids, 1)])
            s.assertRaises(ValueError, Q.make, ['x', 'exe', 'machine', 'out', 'late-asked4-a7-e,late-edited-08', '0/1', 'forward']); s.assertRaises(ValueError, Q.make, ['x', 'exe', 'machine', 'out', 'late-edited-07', '0/1', 'forward'])
        finally: now = P.samples is keep[3] and M.Maker is keep[1]; sys.argv, M.Maker, M.main, P.samples, A.make, _, _, C.press, A.A, A.NAME = keep; M.Maker.read_again, M.Maker.open_more = keep[5:7]
        s.assertTrue(now); s.assertEqual({Q.maker(n) for n in Q.LATE}, {'make', 'asked'}); js = Q.jobs('main edited-08,asked4-a7-e 3\nsecond rest 1 forward'); s.assertEqual([(j['name'], j['build'], j['ids'], j['part']) for j in js[:3]], [('late-main-all-make-00-1of1-forward', 'main', 'late-edited-08', '0/1'), ('late-main-all-make-01-1of1-backward', 'main', 'late-edited-08', '0/1'), ('late-main-all-asked-02-1of1-forward', 'main', 'late-asked4-a7-e', '0/1')])
        for bad in ('second edited-09 1', 'main edited-07 1', 'third rest 1', '', 'main rest 1 both'): s.assertRaises(ValueError, Q.jobs, bad)
        s.assertTrue(pathlib.Path(f'{R.HERE}/anytone-rdt-d578uv-late-run.txt').exists()); same = Q.older(R.HERE, R.rows, R.HERE); s.assertEqual({v for v in same.values()}, {True}); s.assertLessEqual({(b, ID) for b in Q.ALL for ID in ['late-edited-02']}, set(same))
        with tempfile.TemporaryDirectory() as d:
            for build, sha in (('main', next(r['sha256'] for r in R.rows(f'{R.HERE}/anytone-rdt-d578uv-hashes-held-back-main.tsv') if r['sample'] == 'edited-02')), ('second', '0' * 64)): pathlib.Path(f'{d}/anytone-rdt-d578uv-hashes-late-{build}.tsv').write_text(f'sample\tsha256\nlate-edited-02\t{sha}\n')
            s.assertEqual(Q.older(d, R.rows, R.HERE), {('main', 'late-edited-02'): True, ('second', 'late-edited-02'): False})
    def test_late_after(s):
        """a sample with `after` steps never comes through read_again, and its lines of AM Air are asked for all the same; a baseline gets none"""
        Q = importlib.import_module('anytone-rdt-d578uv-late'); seen = []
        class Old:
            def open_more(m, id, folder): seen.append((id, m.more_open))
        m = Q.maker_of(Old)(); m.pictures = [dict(window='am', row=1)]
        for id in ('late-wanted2-04-b', 'baseline-new'): m.more_open = None; m.open_more(id, 'x')
        s.assertEqual(seen, [('late-wanted2-04-b', ('', '', ())), ('baseline-new', None)]); s.assertEqual([x['id'] for x in Q.samples() if any(st[0] == 'after' for st in x['steps'])], ['late-wanted2-04-b', 'late-wanted-08-e'] if any(st[0] == 'after' for st in Q.samples(['late-wanted-08-e'])[0]['steps']) else ['late-wanted2-04-b'])
    def test_late_told(s):
        """the second request: which windows get a picture besides, by the exports; each opened once, at once, without a key before the picture, and two boxes copied after it"""
        Q = importlib.import_module('anytone-rdt-d578uv-late'); M = s.M; done = []; H = ['No.', 'Channel Name', 'Digital Encryption', 'ARC4']
        files = dict(Channel=[H, ['1', 'A', '3', ''], ['2', 'B', 'Off', '5'], ['9', 'C', '3', '0']], ContactTalkGroups=[['No.', 'Radio ID', 'Name', 'Call Type'], ['1', '5', 'X', 'Group Call'], ['7', '16777215', 'Y', 'All Call']], Zone=[['No.', 'Zone Name'], ['2', 'Z'], ['50', 'Q']]); read = lambda p: files[p.replace('\\', '/').split('/')[-1][:-4]]
        want = [('optional', 'GPS/Ranging', 1, 0), ('aprs', '', 1, 0), ('dtmf', '', 1, 0), ('2tone', '2tone-decode', 1, 16), ('aes', '', 3, 0), ('arc4', '', 5, 0), ('zone', '', 2, 0), ('zone', '', 50, 0), ('contact', '', 7, 0)]; s.assertEqual(Q.told('program-band-01-filled', 'x', read), want); s.assertEqual(Q.told('tick-07-ok', 'x', read), want + [('channel', '', 2, 0)]); s.assertEqual([Q.told(n, 'x', None) for n in Q.JUST], [[('alarm', '', 1, 0)]] + [[('channel', '', 4001, 0), ('channel', '', 4002, 0)]] * 3); s.assertTrue(all(Q.LATE[n] == ('main',) for n in Q.JUST))
        class Old:
            def sample(m, x, b): m.pictures = [dict(window='zone', tab='', row=2), dict(window='2tone', tab='2tone-decode', row=1)]; m.more_open = ('', '', ()); m.open_more(x['id'], 'x'); return dict(id=x['id'])
            def open_more(m, *a): done.append('am')
            def first(m, id, w, window, tab, row, no, after, lines=None): done.append(('picture', window, tab, row, after, lines)); m.pictures.append(dict(window=window, tab=tab, row=row, after=after, **(dict(lines=lines) if lines else {})))
            def pages(m, w, g, last, turned): done.append(('keys', last)); turned([5, 16])
        m = Q.maker_of(Old)(); m.c = types.SimpleNamespace(open=lambda *a: done.append(('open', *a)), at=lambda *a: done.append('click'), tab=lambda *a: done.append('tab'), shut=lambda: done.append('shut') or True, field=lambda w, n, l: l, text_in=lambda w, l: done.append(('copy', l)) or {'APRS Map Icon': '_'}.get(l)); keep = s.S.G.read; s.S.G.read = read
        try: r = m.sample(dict(id='late-tick-07-ok', base='new', steps=[]), [])
        finally: s.S.G.read = keep
        whole = lambda w, n: [('open', w, n), ('picture', w, '', n, 'opened', None), 'shut']; s.assertEqual(done, ['am', ('open', 'optional', 1), ('picture', 'optional', '', 1, 'opened', None), 'tab', ('picture', 'optional', 'GPS/Ranging', 1, 'tab', None), 'shut', ('open', 'aprs', 1), ('picture', 'aprs', '', 1, 'opened', None), ('copy', 'APRS Map Icon'), ('copy', 'APRS Symbol Table'), 'shut', *whole('dtmf', 1), ('open', '2tone', 1), ('picture', '2tone', '', 1, 'opened', None), 'click', ('picture', '2tone', '2tone-decode', 1, 'tab', None), ('keys', 16), ('picture', '2tone', '2tone-decode', 1, 'next page', [5, 16]), 'shut', *whole('aes', 3), *whole('arc4', 5), *whole('zone', 50), *whole('contact', 7), *whole('channel', 2), *whole('am', 1)])
        s.assertEqual(r['copied'], [dict(window='aprs', tab='', row=1, no=None, lines=None, field='APRS Map Icon', text='_'), dict(window='aprs', tab='', row=1, no=None, lines=None, field='APRS Symbol Table', nothing=True)]); done.clear(); s.assertNotIn('copied', m.sample(dict(id='late-edited-09', base='new', steps=[]), [])); s.assertEqual(done, ['am', *whole('am', 1)])
    def test_late_untouched(s):
        """untouched codeplugs: every window that the plan opens in a new sample, each tab, record and page, and every line of every list, the second sample of a pair from the last to the first; only the first picture of a window is taken without a key. And the samples with another mode or setting get the tab Other and the table 2Tone Decode"""
        import csv, tempfile
        Q = importlib.import_module('anytone-rdt-d578uv-late'); P = importlib.import_module('anytone-rdt-d578uv-first-pictures'); T = importlib.import_module('anytone-rdt-d578uv-table'); d = tempfile.mkdtemp(); s.addCleanup(shutil.rmtree, d)
        for k, v in s.S.BASES['filled'][0][1].items():
            if k in s.S.G.HEAD:
                with open(f'{d}/{k}.CSV', 'w', encoding='cp1252', newline='') as f: csv.writer(f).writerows([s.S.G.HEAD[k], *v])
        xs = {x['id'][5:]: x for x in Q.samples()}; s.assertEqual({n: (xs[n]['base'], xs[n]['steps']) for n in Q.EVERY if 'baseline' in n}, {f'baseline-{b}-{k}': (b, []) for b in ('new', 'filled') for k in 'ab'}); s.assertEqual([xs[f'program-band-{n}-model-1-b']['steps'] for n in ('04', '08', '14')], [[['band', 0, k]] for k in (3, 7, 13)])
        a, b = (Q.every(f'baseline-filled-{k}', 'filled', d) for k in 'ab'); s.assertEqual(a, b[::-1]); there = {(w, n): dict(q) for w, n, q in a}; s.assertTrue(all(w in T.PLACES for w, _ in there)); s.assertEqual({t for t, _ in there.items() if t[0] == 'optional'}, {('optional', 1)}); s.assertEqual(set(there['optional', 1]), set(T.OPTIONAL)); s.assertEqual(a[0][2][0][0], 'GPS/Ranging'); s.assertEqual(there['5tone', 1], {'': 15}); s.assertEqual(there['2tone', 1], {'': 24, '2tone-decode': 16}); s.assertEqual(there['hotkey', 1], {'keys': 0, 'quick': 0, 'state': 32}); s.assertEqual([t for t, _ in next(q for w, _, q in a if w == 'hotkey')][0], 'keys')
        lists = s.S.BASES['filled'][0][1]; s.assertEqual({n for w, n in there if w == 'channel'}, {int(c[0]) for c in lists['Channel']} | set(P.R.VFO)); s.assertEqual([{n for w, n in there if w == k} for k in ('scan', 'aes', 'arc4', 'code')], [{1, 2, 3}] * 4); plan = {(q[0], int(q[2]), q[1]) for q in P.wanted(dict(id='x', steps=[], steps_taken=[]), P.export(d))}; s.assertLessEqual(plan, {(w, n, t) for (w, n), q in there.items() for t in q}); s.assertFalse({w for w, _ in there} & {'5tone2', 'state'}); s.assertEqual({w for w, _, _ in Q.every('baseline-new-a', 'new', d)} & {'aes', 'arc4', 'code'}, set())
        read = lambda p: s.S.G.read(p.replace('\\', '/')); s.assertTrue(all(('optional', 'Other', 1, 0) in Q.told(n, d, read) and ('2tone', '2tone-decode', 1, 16) in Q.told(n, d, read) for n in Q.OTHER)); s.assertNotIn(('optional', 'Other', 1, 0), Q.told('program-band-01-filled', d, read)); s.assertEqual([q for q in Q.told('third-edited-01', d, read) if q[0] == 'group'], [('group', '', n, 0) for n in (1, 2, 3)])
        older = {x['id']: x for x in s.open if any(st[0] in ('band', 'mode', 'extended', 'options', 'default-channel', 'operation') for st in x['steps'])}; left = [n for n, x in older.items() if not any(st[0] == 'window' and st[2] == 'Other' for st in x['steps'])]; s.assertLessEqual(set(left), {Q.old_name(n) for n in Q.OTHER}); done = []
        class Old:
            def sample(m, x, b): m.pictures = [dict(window='am', tab='', row=1)]; m.more_open = ('', '', ()); m.open_more(x['id'], d); return dict(id=x['id'])
            def open_more(m, *a): pass
            def first(m, id, w, window, tab, row, no, after, lines=None): done.append((window, tab, row, no, after, lines)); m.pictures.append(dict(window=window, tab=tab, row=row))
            def pages(m, w, g, last, turned): done.append(('keys', last)); turned([5, last])
        m = Q.maker_of(Old)(); m.c = types.SimpleNamespace(open=lambda *v: done.append(('open', *v)), at=lambda *v: done.append('click'), tab=lambda w, t: done.append('tab'), put=lambda *v: done.append('put'), free=lambda: None, shut=lambda: done.append('shut') or True); m.sample(dict(id='late-baseline-filled-b', base='filled', steps=[]), [])
        opened = [q[1:] for q in done if q[0] == 'open']; s.assertEqual(len(opened), len(set(opened))); s.assertEqual(set(opened), set(there) - {('am', 1)}); s.assertEqual(done.count('shut'), len(opened)); s.assertTrue(all(done[i + 1][4] == 'opened' for i, q in enumerate(done) if q[0] == 'open')); s.assertTrue(all(len(done[i + 1]) == 6 and done[i + 1][4] in ('tab', 'record chosen') for i, q in enumerate(done) if q in ('click', 'tab', 'put')))
        s.assertEqual([q[3] for q in done if q[0] == '5tone'], [None, *range(1, 16)]); s.assertEqual([q[1] for q in done if q[0] == 'hotkey'], ['', 'quick', 'state', 'state']); s.assertEqual([q[4:] for q in done if q[0] == '2tone'], [('opened', None), ('next page', [5, 24]), ('tab', None), ('next page', [5, 16])]); s.assertEqual(len([q for q in done if q[0] == 'optional']), len(T.OPTIONAL))
    def test_late_between(s):
        """third-edited-01: an export after the import, after the file was opened again and after each edit of a contact, and in the second sample pictures of the receive groups too; no other sample gets one"""
        Q = importlib.import_module('anytone-rdt-d578uv-late'); did = []; rows = [['No.', 'Name'], ['3', 'A'], ['9', 'B']]
        class Old:
            def step(m, what, *a): return dict(said=[])
        m = Q.maker_of(Old)(); m.out = 'out'; m.c = types.SimpleNamespace(exports=lambda e: did.append(e.split('\\')[-1]), open=lambda *a: did.append(a), shut=lambda: True, picture=lambda w: F.Picture(1, 1, b'\0\0\0')); xs = {x['id'][5:]: x for x in Q.samples(['late-third-edited-01', 'late-third-edited-01-groups', 'late-third-edited-03'])}; keep = s.S.G.read, Q.__dict__.get('open'), s.M.png; s.S.G.read = lambda p: rows; Q.shutil = types.SimpleNamespace(rmtree=lambda *a, **k: None); import io; Q.open = lambda *a: io.BytesIO(); s.M.png = lambda p: b''
        try:
            out = {}
            for n, x in xs.items():
                did.clear(); m.now = 'late-' + n; m.log = []
                for st in x['steps']: m.log.append(m.step(*st))
                out[n] = did[:], [q for q in m.log if 'groups' in q]
        finally: s.S.G.read, _, s.M.png = keep; del Q.open; Q.shutil = shutil
        steps = [st for st in xs['third-edited-01']['steps']]; want = [i + 1 for i, st in enumerate(steps) if i == 1 or st[0] == 'reopen' or st[0] in ('edit', 'menu') and st[1] == 'Contact/Talk Groups']; s.assertEqual(len(want), 5); s.assertEqual(out['third-edited-01'][0], [f'late-third-edited-01-after-step-{n:02}' for n in want]); s.assertEqual([q for q in out['third-edited-01-groups'][0] if isinstance(q, tuple)], [('group', 3), ('group', 9)]); s.assertEqual([q['groups'] for q in out['third-edited-01'][1]], [rows] * 5); s.assertEqual(out['third-edited-03'], ([], []))
    def test_no_real_callsigns(s):
        """callsigns are of forms that aren't issued: with Q or ZZ in front"""
        for x in s.open + s.held + s.fresh:
            for st in x['steps']:
                if st[0] == 'import': s.assertTrue(all(r[2][:1] in 'QZ' for r in st[1].get('DigitalContactList', [])), x['id'])
    def test_steps_that_the_cps_refuses(s):
        """lines that aren't in view, a second All Call in a list of the held-back samples, a number that the address book has already, a function name that can't be typed"""
        P = importlib.import_module('anytone-rdt-d578uv-samples')
        for x in s.open + s.held + s.fresh:
            calls = {}; book = {int(q[0]): int(q[1]) for st in x['steps'] if st[0] == 'import' for q in st[1].get('AnalogAddressBook', []) if q[1].isdigit()}
            for st in x['steps']:
                if st[0] == 'edit': s.assertTrue(1 <= st[2] <= 41, x['id'])
                if st[0] != 'window': continue
                v = dict(map(tuple, ((a, str(b)) for a, b in st[4])))
                if st[1] == 'book' and v.get('Number', '').isdigit() and x['group'].endswith(('random', 'edited')): s.assertFalse(int(v['Number']) in [n for row, n in book.items() if row != st[3]], x['id']); book[st[3]] = int(v['Number'])
                if 'Information Function Name' in v and v['Information Function Name'] != '': s.assertNotIn(v.get('Information Function Option', 'Squelch Off'), ('Squelch Off', '[0, 7]'), x['id'])
                if st[1] in ('contact', 'digital') and v.get('Call Type') in ('All Call', '[2, 3]'): calls[st[1]] = calls.get(st[1], 0) + 1
            if x['group'].endswith(('random', 'edited')): s.assertTrue(all(n < 2 for n in calls.values()), x['id'])
if __name__ == '__main__': unittest.main()
