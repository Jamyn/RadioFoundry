# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""The open samples `allcall-*`: when does an All Call in the Digital Contact List show as `Group Call` without a number, while the export has `All Call` and 16777215? So far only `late-edited-02` had that.
Its contact came by import as a private call with the alert `Ring`, was made an All Call in its window, and then the line in front of it was deleted. Sample a has these steps and nothing else; every other one changes one thing:
b the contact has no alert. c no line is deleted. d the line in front is deleted before the contact is made an All Call. e the All Call came by import, with the alert, and its window isn't opened. f the contact was entered by hand, with the alert, and made an All Call when its window was opened a second time.
b and e have the steps of a in Contact/Talk Groups too, which is another list, b with a private call and e with a group call.
In all of them the file is saved and opened again once more before it is finished, as in `late-edited-02`. Then the window of that contact is the first that is opened; after another start it is the last one.
None of these six shows `Group Call`. What a leaves out of `late-edited-02` is an All Call in Contact/Talk Groups, and in b and e both lists have theirs on line 3; `late-edited-02` has them on line 3 and line 2. Older samples say that this matters, see OLDER in the test.
So in g, h and i the two lists have their All Calls on other lines than each other. Nothing is deleted there, and no contact has an alert:
g both by hand, digital contact 3 and contact 5. h digital contact 3 by hand, contacts 5 and 8 by import, with numbers of their own. i contact 5 by hand, digital contacts 3, 5 and 8 by import: 3 and 5 with numbers of their own, 8 with 16777215.
g, and lines 3 and 8 of i, show `Group Call`. Left open: is it that the contact was made by hand, or the number 16777215 that it gets then? And what does the window show of an alert?
j everything by import: contact 5 with 16777215 and contact 8 with a number of its own; digital contacts 3, 4, 5, 6, 8 and 10 with all four alerts and numbers of their own, but for 10, which has 16777215.
More samples can be added to SAMPLES. They are made by anytone-rdt-d578uv-allcall-make.py."""
import importlib, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); F = importlib.import_module('anytone-rdt-d578uv-asked4'); O = importlib.import_module('anytone-rdt-d578uv-asked5'); S, G, K = F.S, F.G, F.K
put, keys, then, bring, AGAIN, ONCE_MORE = F.put, F.keys, F.then, F.bring, F.AGAIN, O.ONCE_MORE
PEOPLE, TALK = 'Digital Contact List 1', 'Contact/Talk Groups'; FILLED = 33      # that many lines are filled, without a gap, as in late-edited-02
class Made(F.Made):
    """the made-up records of one sample. Names end in Y and a letter that only this sample has; those of asked4-* and asked5-* never do"""
    def __init__(s, x): super().__init__(f'allcall-{x}'); s.x = x; s.r = random.Random(f'D578UV allcall, {x}')
    def name(s, n=4):
        while True:
            t = ''.join(s.r.choice('BDFGKLMNPRSTVZ') + s.r.choice('AEIOU') for _ in range(n - 1)) + 'Y' + 'BCDFGHJKLM'[SAMPLES.index(s.x)]
            if t not in s.used: s.used.add(t); return t
def texts(m, *more): return [('Name', m.name()), *more, ('City', m.name()), ('Repeater Number', f'QQ{m.r.randrange(10)}ZZ{m.r.choice("DEFGHK")}'), ('State/Prov', m.name()), ('Country', m.name()), ('Remarks', m.name())]
ALERTS = {3: 'Ring', 4: 'Online Alert', 5: 'Online Alert', 6: 'None', 8: 'Online Reminder', 10: 'Ring'}      # those of sample j
def all_imported():
    m = Made('j'); people = [m.person(n, *(('All Call', ALERTS[n]) if n in ALERTS else ())) for n in range(1, FILLED + 1)]; talk = [m.contact(n, 'All Call' if n in (5, 8) else 'Group Call') for n in range(1, 13)]; people[9][1] = talk[4][1] = '16777215'
    looks = [then('digital', n) for n in ALERTS] + [then('contact', n) for n in (5, 8, 10)]; return S.sample('allcall', 'j', 'new', bring(DigitalContactList=people, ContactTalkGroups=talk), AGAIN, *looks, ONCE_MORE, *looks[::-1])
def other_lines(x):
    m = Made(x); ids = {'i': (3, 5, 8)}.get(x, ()); tgs = {'h': (5, 8)}.get(x, ()); people = [m.person(n, 'All Call' if n in ids else 'Private Call') for n in range(1, FILLED + 1)]; talk = [m.contact(n, 'All Call' if n in tgs else 'Group Call') for n in range(1, 13)]
    if x == 'i': people[7][1] = '16777215'
    steps = [bring(DigitalContactList=people, ContactTalkGroups=talk), *([put('digital', 3, *texts(m, ('Call Type', 'All Call')))] if x != 'i' else []), *([put('contact', 5, ('Name', m.name()), ('Call Type', 'All Call'))] if x != 'h' else [])]
    looks = [then('digital', n) for n in ids or (3, 4)] + [then('contact', n) for n in tgs or (5, 3)]; return S.sample('allcall', x, 'new', *steps, AGAIN, *looks, ONCE_MORE, *looks[::-1])
def sample(x):
    if x == 'j': return all_imported()
    if x in 'ghi': return other_lines(x)
    m = Made(x); own = {'b': ('Private Call', 'None'), 'e': ('All Call', 'Ring')}.get(x, ('Private Call', 'Ring')); at = FILLED + 1 if x == 'f' else 3; lists = {'DigitalContactList': [m.person(n, *(own if n == at else ())) for n in range(1, FILLED + 1)]}
    if x in 'be': lists['ContactTalkGroups'] = [m.contact(n, *({'b': ('Private Call', 'Ring'), 'e': ('Group Call', 'Online Alert')}[x] if n == 3 else ('Group Call',))) for n in range(1, 13)]
    hand = [] if x == 'e' else [put('digital', at, *texts(m, ('Call Type', 'All Call')))]; gone = [keys(PEOPLE, at - 1, 'delete')]
    if x == 'f': hand.insert(0, put('digital', at, *texts(m, ('Call Type', 'Private Call'), ('TG/DMR ID', m.number()), ('Call Alert', 'Ring'))))
    steps = [bring(**lists), *{'c': hand, 'd': gone + hand}.get(x, hand + gone)]; looks = [then('digital', n) for n in (at, 1, *([4] if at == 3 else []))]
    if x in 'be': steps += [put('contact', 3, ('Name', m.name()), ('Call Type', 'All Call')), keys(TALK, 2, 'delete')]; looks += [then('contact', 3), then('contact', 4)]
    return S.sample('allcall', x, 'new', *steps, AGAIN, *looks, ONCE_MORE, *looks[::-1])
SAMPLES = 'abcdefghij'; GROUPS = {x: None for x in SAMPLES}
def samples(only=None): return [sample(x) for x in SAMPLES if only is None or x in only or f'allcall-{x}' in only]
