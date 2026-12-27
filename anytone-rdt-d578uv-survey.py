# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""survey.py <notes> <output>: writes the survey as text from the tables that the sample maker works with, so that the two can't disagree. The notes hold what isn't in the tables."""
import importlib, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); K, T, V = S.K, S.T, S.V
NAMES = {'gpsdeg': 'GPS Roaming, tab ddd.ddddd', 'fm': 'FM', 'am': 'AM Air', 'sms': 'Prefabricated SMS', 'aes': 'AES Encryption Code', 'code': 'Encryption Code', 'arc4': 'ARC4 Encryption Code'}
def short(c):
    """a list of choices with its even runs of numbers written as first, second ... last (how many)"""
    split = lambda t: re.fullmatch(r'(.*?)(-?\d+(?:\.\d+)?)(\D*)', t); out = []; i = 0
    while i < len(c):
        j = i; m = split(c[i])
        if m and i + 1 < len(c) and (n := split(c[i + 1])) and (n[1], n[3]) == (m[1], m[3]):
            step = round(float(n[2]) - float(m[2]), 4); j = i + 1
            while step and j + 1 < len(c) and (n := split(c[j + 1])) and (n[1], n[3]) == (m[1], m[3]) and round(float(n[2]) - float(split(c[j])[2]), 4) == step: j += 1
        if j - i >= 5: out.append(f'{c[i]}, {c[i + 1]} ... {c[j]} ({j - i + 1} choices)'); i = j + 1
        else: out.append(c[i] or '(empty)'); i += 1
    return '; '.join(out)
def field(window, tab, label):
    name = tab or window; k = V.kind(window, tab, label); needs = S.NEEDS.get(name, {}).get(label); when = f' Only when {" and ".join(f"{a} is {b}" for a, b in needs)}.' if needs else ''
    if k == 'shown': return 'shown only, or used to search'
    if k == 'tick': return 'tick box; not ticked in a new codeplug.' + when
    if k == 'list': c = K.CHOICES[name][label]; d = K.DEFAULTS.get(name, {}).get(label); return f'list of {len(c)}: {short(c)}.' + (f' New: {d}.' if d else '') + when
    if k == 'text':
        v = V.TEXTS[name][label]; most = f', up to {v["most"]} characters' if 'most' in v else ''; span = f', from {v["low"]} to {v["high"]}' if 'low' in v and v.get('low') != v.get('high') else ''; return ('text, any letters' if v.get('free') else 'text, checked by the CPS') + most + span + '.' + when
    n = S.filled_counts().get((name, label)); known = S.DEPENDENT.get((name, label)); return 'list that depends on the codeplug or on other settings' + (f': {known}.' if known else f' ({n} choices in the filled baseline).' if n else '.') + when
def main():
    notes, out = sys.argv[1:3]; o = ['<!-- SPDX-License-Identifier: MIT -->', '<!-- Copyright (c) 2026 The RadioFoundry Authors -->', open(notes, encoding='utf-8').read().strip(), '', '## Every field', '']
    seen = {}
    for w, tab, label in V.fields(): seen.setdefault((w, tab), []).append(label)
    for (w, tab), labels in seen.items():
        node, record, title = T.PLACES[w]; o.append(f'### Optional Setting, tab {tab}' if tab else f'### {NAMES.get(w, node)} (window "{title}"{", one for every line of the list" if record else ""})'); o.append('')
        for label in labels: o.append(f'- {label}: {field(w, tab, label)}')
        for _, top, _, n, cols in T.LINES.get(tab or w, []): o.append(f'- table with {n} lines in view: {", ".join(cols)}')
        o.append('')
    open(out, 'w', encoding='utf-8', newline='\n').write('\n'.join(o))
    print(len(o), 'lines')
if __name__ == '__main__': main()
