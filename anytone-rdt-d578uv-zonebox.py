# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The open samples `zonebox-1` and `zonebox-2`: a codeplug with zones but none on line 1, in which no window was ever confirmed. What do the boxes MEM Zone(A) and MEM Zone(B) of Optional Setting, tab Work Mode, show?
The scripts of the other samples are only used here, not changed: this one adds a look at that tab as soon as the file is open again. All names and numbers are made up.
zonebox.py make <the arguments of make.py>: makes the samples. zonebox.py compare <found> <tables>: puts the tables of the two runners side by side."""
import importlib, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); G = S.G
ZONES = {1: {4: 'KESTREL HILL', 9: 'OTTER CREEK', 15: 'BADGER MOOR', 23: 'HERON POND'}, 2: {17: 'COPPER LANE', 26: 'NICKEL YARD', 40: 'COBALT PIER', 58: 'PEWTER GATE', 142: 'BRONZE ARCH'}}      # the lines of the zones and their names
WORDS = {1: ('ACORN', 'BIRCH', 'CEDAR', 'ELDER', 'HAZEL', 'LARCH', 'MAPLE', 'ROWAN', 'SEDGE', 'THORN'), 2: ('AGATE', 'BERYL', 'CHERT', 'FLINT', 'GARNET', 'JASPER', 'OLIVINE', 'PYRITE', 'QUARTZ', 'SHALE', 'TOPAZ', 'ZIRCON')}
def lists(k):
    """the channels, on the first lines, and the zones, with three to five of them each"""
    r = random.Random(f'D578UV zonebox, {k}'); at = r.sample(range(160200, 191800), 2 * len(WORDS[k])); channels = [G.channel(n, f'ZB {w} {k}', *(f'{at[2 * n - d] / 400:.5f}' for d in (2, 1)), **{'Channel Type': r.choice(('A-Analog', 'D-Digital'))}) for n, w in enumerate(WORDS[k], 1)]; zones = []
    for line, name in ZONES[k].items(): m = r.sample(channels, r.randint(3, 5)); a, b = r.sample(m, 2); zones.append([str(line), name, *('|'.join(c[i] for c in m) for i in (1, 2, 3)), *a[1:4], *b[1:4], '0'])
    return {'Channel': channels, 'Zone': zones}
def samples(): return [S.sample('zonebox', str(k), 'new', ['new'], ['import', lists(k)]) for k in ZONES]
def look(m):
    """Optional Setting is opened, a picture; the tab Work Mode, a picture; closed with Cancel. No key is pressed and nothing is confirmed"""
    w = m.c.open('optional'); m.first(m.now, w, 'optional', '', 1, None, 'opened'); m.c.tab(w, 'Work Mode'); m.first(m.now, w, 'optional', 'Work Mode', 1, None, 'tab')
    if not m.c.shut(): raise RuntimeError('Optional Setting did not close')
def make(argv):
    M = importlib.import_module('anytone-rdt-d578uv-make')
    class Maker(M.Maker):
        def took(s, what, *a):
            super().took(what, *a)
            if what == 'open': look(s)                        # sample() says so right after it has opened the file again, before it saves it again and exports it
    M.Maker = Maker; S.samples = lambda what: samples(); old = sys.argv; sys.argv = [argv[0], *argv[1:4], 'wanted3', *argv[5:]]      # the record, the pictures and the exports go where those of wanted3 do
    try: M.main()
    finally:
        sys.argv = old; t = argv[3] + '\\table\\'
        if os.path.exists(t + 'wanted3.tsv'): os.replace(t + 'wanted3.tsv', t + 'zonebox.tsv')
def compare(argv): Q = importlib.import_module('anytone-rdt-d578uv-compare'); Q.FILE = {'zonebox': 'zonebox'}; sys.argv = argv; Q.main()
if __name__ == '__main__': {'make': make, 'compare': compare}[sys.argv[1]]([sys.argv[0], *sys.argv[2:]])
