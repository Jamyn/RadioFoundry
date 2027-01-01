# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The open sample `late-edited-02`: `edited-02` of the first set made again from its own steps, by each of the three builds. An older picture of line 3 of its Digital Contact List was taken after the script had pressed keys, and shows something else than the export. What does the window show before any key?
The scripts of the other samples are only used here, not changed: this one takes the pictures at once, and opens that window first of all, as soon as the sample is saved again and exported. After that all windows of the steps are opened as in the older sample, this one too: a picture at once, and the older kind of picture after the keys. Last come the lines of AM Air, whose names nobody has looked at in the older sample: a line in front of the last one is missing there.
late.py make <the arguments of make.py>: makes the sample. late.py compare <found> <tables>: puts the tables of the two runners side by side and tells whether each build made the same file as the older one."""
import importlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); OLD = 'edited-02'; ID = 'late-' + OLD; WINDOW = ('digital', 3)
def samples(): return [dict(S.sample('late', OLD, 'new', *next(x for x in S.samples('held') if x['id'] == OLD)['steps']))]
def look(m):
    """the window is opened, a picture, closed with Cancel. No key is pressed in it"""
    window, row = WINDOW; w = m.c.open(window, row); m.first(m.now, w, window, '', row, None, 'opened')
    if not m.c.shut(): raise RuntimeError('the window did not close')
def make(argv):
    M = importlib.import_module('anytone-rdt-d578uv-make'); own = samples()
    class Maker(M.Maker):
        def read_again(s, name):
            if name == ID: look(s); s.more_open = ('', '', ())       # make.py opens every line of AM Air that the export has then, after the windows of the steps, each with a picture at once
            return super().read_again(name)
    old = sys.argv, M.Maker, S.samples; M.Maker = Maker; S.samples = lambda what: own; sys.argv = [argv[0], *argv[1:4], 'wanted3', *argv[5:]]      # the record, the pictures and the exports go where those of wanted3 do
    try: M.main()
    finally:
        sys.argv, M.Maker, S.samples = old; t = argv[3] + '\\table\\'
        if os.path.exists(t + 'wanted3.tsv'): os.replace(t + 'wanted3.tsv', t + 'late.tsv')
def older(tables, rows, here):
    """for each build that made the sample: whether its file is the one that the same build made of the older sample"""
    out = {}
    for build in ('main', 'second', 'control'):
        new, old = (f'{d}/anytone-rdt-d578uv-hashes-{n}-{build}.tsv' for d, n in ((tables, 'late'), (here, 'held-back')))
        if os.path.exists(new): a, b = ({r['sample']: r['sha256'] for r in rows(f)} for f in (new, old)); out[build] = a.get(ID) == b[OLD]
    return out
def compare(argv):
    Q = importlib.import_module('anytone-rdt-d578uv-compare'); Q.FILE = {'late': 'late'}; sys.argv = argv
    try: Q.main()
    finally: [print(f'{ID}, {build}: {"the same file as" if same else "another file than"} {OLD}') for build, same in older(argv[2], Q.rows, Q.HERE).items()]
if __name__ == '__main__': {'make': make, 'compare': compare}[sys.argv[1]]([sys.argv[0], *sys.argv[2:]])
