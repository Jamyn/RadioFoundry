# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The kinds of steps that a set of plan 4 can have, each form of it with an open sample that has the same form.
steps-kinds.py write: writes anytone-rdt-d578uv-steps-kinds-4.tsv. The set that it looks at is a throw-away one from a seed that belongs to nothing."""
import importlib, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); F = importlib.import_module('anytone-rdt-d578uv-fourth'); S, L = F.S, F.L; TABLE = 'anytone-rdt-d578uv-steps-kinds-4.tsv'; HEAD = ['kind', 'form', 'sample', 'what']
WHAT = {'again': 'at the end windows of this kind are opened again, drawn from the export with this seed, and those of the channels with these names', 'back': 'export, then import of this list without these lines', 'band': 'the two choices of the band mode',
    'far': 'to the last line of a list, up by so many lines, then these keys', 'friend': 'these DMR IDs are added to the Friend List, then the members at these places are taken out', 'import': 'these lists are imported, each line with all its cells', 'item': 'an item of the menu of a line', 'keys': 'these keys on a line of a list',
    'long': 'a long Digital Contact List, drawn by the function lines of long.py from seed, lines, order, texts and empty, and then imported. first: [line, call type, call alert] for lines that get these two instead of the drawn ones. out: lines that are left out of the import, so their numbers are missing. With first every other All Call of the drawn list becomes a Private Call with the alert None. Example: "first": [[17, "All Call", "Ring"], [4, "Group Call", "Ring"], [27, "Group Call", "Online Alert"]], "out": [16]',
    'long-friend': 'friends from a long list. many, seed and but: so many lines, drawn by the function pick of long.py, none of them in but. out: which of the friends are taken out again, counted from 0 in the order in which they were added', 'long-line': 'one line of a long list: taken out with the Delete key, or its window filled in. friend: the line of this friend, counted from 0',
    'operation': 'a button of a window of the menu', 'press': 'inside a window: [x, y] is a click, type is typed', 'reopen': 'saved and opened again in the same session', 'rows': 'lines of a table in a window', 'set': 'a window filled in and closed with OK. What a field does not take is passed over and written into the record', 'table': 'lines of a table in a window', 'window': 'a window filled in and closed with OK. With soft a field that is greyed out or not there is passed over and written into the record'}
VALUES = {'[place, choices]': 'the choice at a place, counted from 0, of so many', 'text': 'a text that is typed or chosen', 'true or false': 'a tick', '{any}': 'a share of the length of the list of choices. Which one it was is in the export only', '{at}': 'the choice at a place, counted from 0', '{at, is}': 'the choice at a place, counted from 0, and the text that is meant',
    '{at, text}': 'the choice at a place, counted from 0, and its text', '{contact}': 'a contact by its place in the window Contact Selection, counted from 1', '{contact, is}': 'a contact by its place in the window Contact Selection, counted from 1, and its DMR ID'}
def value(v): return 'true or false' if isinstance(v, bool) else 'text' if isinstance(v, str) else '{' + ', '.join(sorted(v)) + '}' if isinstance(v, dict) else '[place, choices]' if isinstance(v, (list, tuple)) and len(v) == 2 and all(type(x) is int for x in v) else f'unknown: {type(v).__name__}'
def forms(st):
    """the forms of one step: one for each form of a value that it has"""
    k, *a = st; fields = lambda q: sorted({value(v) for _, v in q}); keys = lambda q: '{' + ', '.join(sorted(q)) + '}'
    if k in ('set', 'window'): return [f'window, tab, line, [[field, {v}], ...]' + ', soft' * (a[4:] == ['soft']) for v in fields(a[3])]
    if k in ('rows', 'table'): return [f'table, [[line, {{column: {v}}}], ...]' for v in sorted({value(v) for _, q in a[1] for v in q.values()})]
    if k == 'long-line': n = '{friend}' if isinstance(a[0], dict) else 'line'; return [n + ', delete'] if a[1] == 'delete' else [f'{n}, [[field, {v}], ...]' for v in fields(a[1])]
    if k in ('long', 'long-friend'): return [keys(a[0])]
    return [{'import': '{list: [[cell, ...], ...]}', 'item': 'list, line, item', 'keys': 'list, line, key, ...', 'far': 'list, lines up, key, ...', 'back': 'list, [line, ...]', 'band': 'number, number', 'again': 'window, seed, [name, ...]', 'friend': '[DMR ID, ...], [place, ...]', 'operation': 'name, button', 'press': 'window, tab, line, [x, y] or {type}, ...', 'reopen': 'nothing'}.get(k, 'unknown')]
def of(xs):
    """{(kind, form): the first sample that has it}"""
    out = {}
    for x in xs:
        for st in x['steps']:
            for f in forms(st): out.setdefault((st[0], f), x['id'])
    return out
def opened():
    """every sample that anybody may look at, and that isn't thrown away, the newest lists first"""
    return [x for m in F.LISTS[::-1] for x in importlib.import_module('anytone-rdt-d578uv-' + m).samples()] + [x for k in ('rehearsal3', 'wanted3', 'long', 'open', 'tick') for x in S.samples(k)]
def thrown():
    longs = [(20511, 'none', 'mixed', L.ALL_EMPTY, True), (20521, 'down', 'full', (), False), (20523, 'up', 'mixed', L.ALL_EMPTY, True), (20529, 'none', 'short', ('Remarks', 'State'), True), (20047, 'none', 'mixed', (), False), (20551, 'up', 'mixed', (), True), (20563, 'down', 'mixed', (), True), (20071, 'none', 'full', (), False)]
    return F.set_of('throwaway', lambda kind, n: f'the kinds of steps only, {kind}, {n}', longs)
def table(xs, old):
    new, have = of(xs), of(old); out = []
    for k, f in sorted(new): v = next((v for v in VALUES if k in ('set', 'window', 'rows', 'table', 'long-line') and v in f), None); out.append([k, f, have.get((k, f), ''), WHAT[k] + (f'. The value is {VALUES[v]}' if v else '')])
    return out
def main(argv):
    if argv[1:] != ['write']: print(__doc__); return 2
    rs = table(thrown(), opened())
    with open(f'{HERE}/{TABLE}', 'w', encoding='utf-8', newline='\n') as f: f.write(''.join('\t'.join(r) + '\n' for r in [HEAD, *rs]))
    bad = [r[:2] for r in rs if not r[2] or 'unknown' in r[1]]; print(len(rs), 'forms;', 'without an open sample:' if bad else 'each has an open sample', *bad); return 1 if bad else 0
if __name__ == '__main__': sys.exit(main(sys.argv))
