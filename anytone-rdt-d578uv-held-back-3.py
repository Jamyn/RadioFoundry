# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The third set of samples that are held back, by anytone-rdt-d578uv-plan-3.md. How they are drawn is in anytone-rdt-d578uv-third.py; here are only the seeds and the lengths of the long lists.
Whoever works out the format, or writes a decoder, neither reads nor runs this file and doesn't see its samples or their values before the check."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); Q = importlib.import_module('anytone-rdt-d578uv-third'); L = importlib.import_module('anytone-rdt-d578uv-long')
AGAIN = {('random', 2): 2, ('random', 5): 2, ('random', 7): 2, ('random', 8): 4, ('random', 11): 5, ('random', 13): 2, ('random', 14): 2, ('random', 17): 3, ('random', 20): 2, ('random', 23): 2, ('edited', 6): 2, ('edited', 10): 2, ('edited', 11): 2, ('long', 1): 2}      # samples that take a later seed; the plan has the two reasons for that
LONG = [(23456, 'none', 'mixed', L.ALL_EMPTY, True), (47111, 'down', 'full', (), False), (68209, 'up', 'mixed', L.ALL_EMPTY, True), (91357, 'none', 'short', ('Remarks', 'State'), True),
    (138017, 'none', 'full', (), False), (262147, 'down', 'mixed', L.ALL_EMPTY, False), (417923, 'none', 'mixed', L.ALL_EMPTY, False), (499993, 'none', 'short', L.ALL_EMPTY, False)]      # lines, their order, texts, columns with empty cells, and whether the list is edited after it was opened again
OTHERS = dict(random=(2, 5, 8, 11, 14, 17, 20, 23), edited=(2, 4, 6, 8, 10, 12), long=(1, 3, 4))      # what the other two builds make
def seed(kind, n): return f'D578UV held back, third set, {kind}, {n}, {AGAIN.get((kind, n), 1)}'
def samples(): return Q.set_of('third', seed, range(1, 25), range(1, 13), LONG)
