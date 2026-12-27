# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Tests of the scripts that need no CPS and no Windows. The combo box here behaves like those of the CPS: an arrow key past an end leaves the box and the next one changes its neighbour."""
import importlib, itertools, os, sys, types, unittest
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
    def test_menu(s):
        b = Box(['x'], 0); b.known = set(range(2, 70)); b.main = 1
        for i in (27, 31, 32, 37, 42, 43, 46, 47, 99): s.assertRaises(C.Stop, b.menu, i)
class Pictures(unittest.TestCase):
    def test_not_equal_to_nothing(s): s.assertFalse(F.Picture(1, 1, b'abc') == None); s.assertTrue(F.Picture(1, 1, b'abc') == F.Picture(1, 1, b'abc'))
if __name__ == '__main__': unittest.main()
