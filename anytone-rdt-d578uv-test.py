# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Tests of the scripts that need no CPS and no Windows. The combo box here behaves like those of the CPS: Home does nothing on the last choice, and past the end only the highlight goes on and off."""
import importlib, itertools, os, sys, types, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
F = importlib.import_module('anytone-rdt-d578uv-fields')
class U:
    def __getattr__(s, n): return lambda *a: 0
fake = types.ModuleType('anytone-rdt-d578uv-win'); fake.U = U(); fake.K = U(); fake.pid = lambda h: 0; sys.modules['anytone-rdt-d578uv-win'] = fake
C = importlib.import_module('anytone-rdt-d578uv-cps')
C.time = types.SimpleNamespace(sleep=lambda s: None, time=lambda n=itertools.count(): next(n) / 100)
class Box(C.Cps):
    """a CPS with one combo box"""
    def __init__(s, choices, held, toggles=True): s.c, s.i, s.lit, s.toggles = choices, held, True, toggles
    def focus(s, w, f): s.lit = False
    def crop(s, w, f):
        t = s.c[s.i].encode()[:20].ljust(20); on = b'\x00\x78\xd4' if s.lit else b'\xff\xff\xff'
        return F.Picture(20, 2, b''.join(on if x == 32 else bytes((x, x, x)) for x in t) + on * 20)
    def press(s, *names, times=1):
        for _ in range(times):
            k = names[0]; last = len(s.c) - 1
            if k == 'down' and s.i < last: s.i += 1; s.lit = True
            elif k == 'up' and s.i > 0: s.i -= 1; s.lit = True
            elif k in ('up', 'down'): s.lit = not s.lit if s.toggles else s.lit
            elif k == 'home' and s.i < last: s.i = 0; s.lit = True
            elif k == 'home': s.lit = False
class Combos(unittest.TestCase):
    def test_walk_and_choose(s):
        f = ('combo', 0, 0, 20, 2, (0, 0))
        for n in (1, 2, 3, 4, 5, 16, 300):
            for held in {0, 1 % n, n // 2, max(n - 2, 0), n - 1}:
                for toggles in (True, False):
                    b = Box([f'choice {i}' for i in range(n)], held, toggles); C.press = b.press
                    s.assertEqual(len(b.walk(0, f)), n, (n, held, toggles))
                    for i in {0, n // 2, n - 1}: b.choose(0, f, i); s.assertEqual(b.i, i, (n, held, toggles))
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
