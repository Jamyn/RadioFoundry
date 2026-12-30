# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""Samples with a long Digital Contact List. The lines are made where the CPS runs, from a fixed seed, and not kept here as lists. All numbers, names and callsigns are made up; every callsign begins with Q, which no country has."""
import csv, importlib, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); G = importlib.import_module('anytone-rdt-d578uv-lists'); V = importlib.import_module('anytone-rdt-d578uv-values')
LIST = 'DigitalContactList'; HEAD = G.HEAD[LIST]; PAGE = 20000; MOST = 500000                  # the tree of the CPS shows the list in 25 parts of 20000 lines
WIDE = dict(Callsign=8, Name=16, City=15, State=16, Country=16, Remarks=16); LETTERS = V.PLAIN
def spec(seed, n, order='none', texts='mixed', empty=(), private=()): return dict(seed=seed, lines=n, order=order, texts=texts, empty=list(empty), **(dict(private=list(private)) if private else {}))
def lines(q):
    """the lines of a list: q has a seed, how many lines, the order of the numbers (none, up or down), the texts (mixed: from 1 letter to as many as fit, short, or full) and which columns are empty in some lines. No number comes twice, and one line at most is an All Call, since the CPS takes no second one. private: lines that have to be private calls"""
    r = random.Random(f'D578UV long list, {q["seed"]}'); n = q['lines']; numbers = r.sample(range(1, 16776416), n); out = []; all_call = r.randrange(n)
    if q['order'] != 'none': numbers.sort(reverse=q['order'] == 'down')
    must = set(q.get('private', ())); pool = ''.join(r.choices(LETTERS, k=1 << 20)); most = len(pool) - 20
    def text(wide):
        k = wide if q['texts'] == 'full' else r.randint(1, 4 if q['texts'] == 'short' else wide); i = r.randrange(most); t = pool[i:i + k]
        return t if t == t.strip() else t.replace(' ', 'x')
    for i, number in enumerate(numbers):
        call = 'Q' + ''.join(r.choices('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', k=7 if q['texts'] == 'full' else r.randint(2, 7)))
        row = dict(Callsign=call, **{c: text(w) for c, w in WIDE.items() if c != 'Callsign'})
        for c in q['empty']:
            if r.random() < 0.15: row[c] = ''
        kind = 'All Call' if i == all_call else r.choice(('Private Call', 'Private Call', 'Private Call', 'Group Call')); alert = r.choice(('None', 'Online Alert') if kind == 'Group Call' else ('None', 'Ring', 'Online Alert'))
        out.append([str(i + 1), str(number), *(row[c] for c in WIDE), 'Private Call' if i + 1 in must else kind, alert])
    return out
def person(seed, n):
    """the values of a line that is entered by hand, as the window has them"""
    r = random.Random(f'D578UV long list, by hand, {seed}, {n}'); t = lambda k: V.word(r, 2, k)
    return [['Name', t(16)], ['Call Type', ['Group Call', 'Private Call'][n % 2]], ['Call Type', ['Private Call', 'Group Call'][n % 2]], ['TG/DMR ID', str(r.randint(1, 16776415))], ['City', t(15)], ['Repeater Number', f'QX{r.randint(0, 9)}ZZ{r.choice("ABCXYZ")}'], ['State/Prov', t(16)], ['Country', t(16)], ['Remarks', t(16)], ['Call Alert', dict(at=1, text='Online Alert') if n % 2 and n % 3 else 'Online Alert' if n % 3 else dict(at=0, text='None') if n % 2 else 'None']]      # a group call has two choices, not three. The call type is changed twice, since the window of a line that was taken out goes on offering the alerts of the call that was there
WINDOW = {'Name': 'Name', 'Call Type': 'Call Type', 'TG/DMR ID': 'Radio ID', 'City': 'City', 'Repeater Number': 'Callsign', 'State/Prov': 'State', 'Country': 'Country', 'Remarks': 'Remarks', 'Call Alert': 'Call Alert'}      # what the window calls the columns
def edited(rows, step):
    """what a list should be after one edit: a line taken out leaves its number empty, and the others keep theirs; a line that is entered takes the values, also where one was taken out"""
    _, n, what = step; i = next((i for i, r in enumerate(rows) if int(r[0]) >= n), len(rows)); old = rows[i] if i < len(rows) and int(rows[i][0]) == n else None
    if what == 'delete': return rows[:i] + rows[i + (old is not None):]
    new = dict(zip(HEAD, old or [str(n)] + [''] * (len(HEAD) - 1))); new.update({WINDOW[k]: v['text'] if isinstance(v, dict) else v for k, v in what}); return rows[:i] + [[new[c] for c in HEAD]] + rows[i + (old is not None):]
def alone(number, rows): return not any(number in r[1] and number != r[1] for r in rows)      # no other DMR ID has this one in it, so a search finds one contact only
def pick(rows, seed, many, but=()):
    """the lines of so many friends, from the whole length of the list: one near its beginning, one near its end and the others in equal parts between. Private calls only, with first letters that differ, since the CPS shows them by name, and with a DMR ID that no other one has in it, so that a search finds one contact only. In a sorted list the short numbers at one end can all be in longer ones: after 2000 draws in vain it looks twice as far from that end"""
    r = random.Random(f'D578UV friends, {seed}'); n = len(rows); numbers = '|'.join(x[1] for x in rows); ends = [(1, 100), *((100 + (n - 200) * i // (many - 2), 100 + (n - 200) * (i + 1) // (many - 2)) for i in range(many - 2)), (n - 100, n)]; out = []; first = set()
    for a, b in ends:
        for i in range(20001):
            if i == 20000: raise ValueError('no line can be a friend')
            if i and i % 2000 == 0: a, b = (a, 2 * b) if a == 1 else (2 * a - n, b) if b == n else (a, b)
            x = rows[r.randint(a, b) - 1]; k = x[3][:1].lower()
            if x[8] == 'Private Call' and k.isalnum() and k not in first and int(x[0]) not in (*but, *out) and numbers.count(x[1]) == 1: break
        out.append(int(x[0])); first.add(k)
    return r.sample(out, len(out))
def shown(rows, friends):
    """a list as it should be in the export: Online Alert has another name for the contacts that are friends"""
    return [[*r[:9], 'Online Reminder'] if r[1] in friends and r[9] == 'Online Alert' else r for r in rows]
def compare(want, path):
    """what differs between the list that should be there and the export, told by the number of each line: counts, and the first few of each kind"""
    with open(path, encoding='cp1252', errors='replace', newline='') as f: got = list(csv.reader(f))
    head, got = got[0], got[1:]; a = {r[1]: r for r in want}; b = {r[1]: r for r in got if len(r) > 1}; gone = [r[0] for r in want if r[1] not in b]; new = [r[0] for r in got if len(r) < 2 or r[1] not in a]; columns = {}; first = []
    for r in got:
        w = a.get(r[1]) if len(r) > 1 else None
        for j in range(2, len(HEAD)) if w else ():
            v = r[j] if j < len(r) else None
            if v != w[j]:
                columns[HEAD[j]] = columns.get(HEAD[j], 0) + 1
                if columns[HEAD[j]] <= 5: first.append([r[0], HEAD[j], ascii(w[j]), ascii(v)])
    kept = [r[1] for r in want if r[1] in b]; order = [r[1] for r in got if len(r) > 1 and r[1] in a]
    return dict(ends=[int(got[0][0]), int(got[-1][0])], wanted=len(want), exported=len(got), head_same=[c for c in head if c] == HEAD, numbered=[r[0] for r in got] == [r[0] for r in want], same_order=kept == order, missing=[len(gone), gone[:20]], other=[len(new), new[:20]], columns=columns, first=first, same=[r[:len(HEAD)] for r in got] == want)
ALL_EMPTY = tuple(WIDE)
def edits(n, seed):
    """the edits of a list of n lines after it was saved and opened: six lines taken out, at both ends of the list, on both sides of a part of the tree and in the middle; four changed, one of them in one field only; one entered where a line was taken out, and one added at the end"""
    p = lambda k: person(seed, k)
    return [['long-line', k, 'delete'] for k in (n - 23, 45678, 20001, 20000, 3, 1)] + [['long-line', 2, p(1)], ['long-line', 20000, p(2)], ['long-line', 33333, [['Name', 'ONE NAME CHANGED']]], ['long-line', 60000, p(3)], ['long-line', n, p(4)], ['long-line', n + 1, p(5)]]
def others(seed):
    """channels, contacts, zones, scan lists, groups and the other lists at random, without the Digital Contact List"""
    H = importlib.import_module('anytone-rdt-d578uv-held-back'); return ['import', {k: v for k, v in H.lines(random.Random(f'D578UV long list, the other lists, {seed}')).items() if k != LIST}]
PLAN = [('030017', 30017, 'none', 'mixed', ()), ('040000', 40000, 'up', 'mixed', ALL_EMPTY), ('050021', 50021, 'none', 'short', ()), ('060001', 60001, 'up', 'full', ()), ('065003', 65003, 'none', 'mixed', ALL_EMPTY), ('066007', 66007, 'up', 'short', ALL_EMPTY), ('070013', 70013, 'none', 'mixed', ()),
    ('100000', 100000, 'up', 'mixed', ('Remarks', 'State')), ('150029', 150029, 'none', 'mixed', ALL_EMPTY), ('200000', 200000, 'down', 'short', ()), ('300007', 300007, 'none', 'mixed', ()), ('500000', 500000, 'none', 'mixed', ALL_EMPTY), ('500001', 500001, 'up', 'short', ())]      # the last one has one line more than the CPS takes: it drops that line and says nothing
def samples():
    S = importlib.import_module('anytone-rdt-d578uv-samples'); out = [S.sample('long', id, 'new', ['long', spec(id, *q)]) for id, *q in PLAN]
    out.append(S.sample('long', '070013-edited', 'new', ['long', spec('070013', *PLAN[6][1:])], ['reopen'], *edits(70013, 'edited'))); out.append(S.sample('long', '100003-filled', 'new', others('filled'), ['long', spec('filled', 100003, 'none', 'mixed', ALL_EMPTY)])); return out
def trial():
    """tries, not samples: how long the CPS takes, how the edits go, and what it does with one line too many"""
    S = importlib.import_module('anytone-rdt-d578uv-samples'); q = lambda id, *s: S.sample('longtry', id, 'new', *s)
    return [q('100000', ['long', spec('try', 100000, 'none', 'mixed', ALL_EMPTY)]), q('edited', ['long', spec('try', 70011, 'none', 'short')], ['reopen'], *edits(70011, 'try')), q('500000', ['long', spec('try', 500000, 'none', 'mixed')]), q('500001', ['long', spec('try', 500001, 'none', 'short')]), q('600000', ['long', spec('try', 600000, 'none', 'short')])]
