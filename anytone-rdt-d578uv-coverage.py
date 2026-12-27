# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
"""coverage.py: writes the coverage table, every field of the survey with the open and the held-back samples that hold it. Of the held-back samples only their names are written, not their values."""
import importlib, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); S = importlib.import_module('anytone-rdt-d578uv-samples'); V = S.V; T = S.T
IMPORTED = [('channel', 'Channel Name'), ('channel', 'Receive Frequency'), ('channel', 'Transmit Frequency')]      # fields that the list of channels sets at random for every channel
# columns of the lists that the CPS imports, and tables that aren't fields of a window: what, list or table, columns
TABLES = [('list of channels: every column of the import', 'Channel', None), ('list of radio IDs', 'RadioIDList', None), ('list of contacts and talk groups', 'ContactTalkGroups', None), ('members of a zone, A Channel, Zone Hide', 'Zone', None), ('members of a scan list', 'ScanList', None), ('members of a receive group', 'ReceiveGroupCallList', None),
    ('list of roaming channels', 'RoamingChannel', None), ('members of a roaming zone', 'RoamingZone', None), ('FM list', 'FM', None), ('AM Air list', 'AMAir', None), ('analog address book', 'AnalogAddressBook', None), ('prefabricated messages', 'PrefabricatedSMS', None), ('digital contact list', 'DigitalContactList', None), ('GPS Roaming lines', 'GPSRoaming', None),
    ('5Tone encode table', '5ToneEncode', None), ('2Tone encode table', '2ToneEncode', None), ('Hot Key: State Information', 'HotKey_State', None), ('APRS receive filters (32 lines: on, call sign, SSID)', 'APRS', None)]
CELLS = [('Hot Key: Analog Quick Call', 'hotkey', [140, 43]), ('Hot Key: keys (Mode, Menu, Call Type, Call Object, Digi Call Type, Content)', 'hotkey', [661, 43]), ('2Tone decode table', '2tone', [320, 44]), ('Friend List', 'friend', None)]
def names(ids):
    """names in short: runs of numbers as first..last"""
    out = []; runs = {}
    for i in ids:
        m = re.fullmatch(r'(.*-)(\d+)', i)
        if m: runs.setdefault((m[1], len(m[2])), []).append(int(m[2]))
        else: out.append(i)
    for (p, w), ns in runs.items():
        ns.sort(); i = 0
        while i < len(ns):
            j = i
            while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1: j += 1
            out.append(f'{p}{ns[i]:0{w}}' + (f'..{ns[j]:0{w}}' if j > i else '')); i = j + 1
    return out
def held_by():
    """{field: ids} for the open and for the held-back samples, and the same for lists and tables"""
    fields = ({}, {}); lists = ({}, {}); cells = ({}, {})
    for k, what in enumerate(('open', 'held')):
        for x in S.samples(what):
            for st in x['steps']:
                if st[0] == 'window':
                    for l, _ in st[4]: d = fields[k].setdefault((st[2] or st[1], l), {}); d[x['id']] = 1
                elif st[0] == 'import':
                    for n in st[1]: lists[k].setdefault(n, {})[x['id']] = 1
                    if 'Channel' in st[1]:
                        for f in IMPORTED: fields[k].setdefault(f, {})[x['id']] = 1
                elif st[0] == 'friend': cells[k].setdefault(('friend', 'None'), {})[x['id']] = 1
                elif st[0] == 'cells': cells[k].setdefault((st[1], str(st[2])), {})[x['id']] = 1
    return fields, lists, cells
def line(what, a, b, most=6):
    """one line of the table; the field's own samples come first, and what is left is counted"""
    a = names(sorted(a, key=lambda i: (not i.startswith('single'), i))); return f'| {what} | {", ".join(a[:most])}{f" and {len(a) - most} more" if len(a) > most else ""} | {", ".join(names(b))} |'
def main():
    fields, lists, cells = held_by(); o = ['| Field | Open samples | Held-back samples |', '|---|---|---|']; none = []
    for w, tab, l in V.fields():
        if V.kind(w, tab, l) == 'shown': continue
        a, b = (f.get((tab or w, l), {}) for f in fields); what = f'{tab or T.PLACES[w][0]}{", tab ddd.ddddd" * (w == "gpsdeg")}: {l}'.replace('|', '/')
        o.append(line(what, a, b))
        if not a or not b: none.append(what)
    for what, a, b in [(what, *(d.get(n, {}) for d in lists)) for what, n, _ in TABLES] + [(what, *(d.get((w, str(tab)), {}) for d in cells)) for what, w, tab in CELLS]:
        o.append(line(what, a, b))
        if not a or not b: none.append(what)
    print('\n'.join(o)); print(len(o) - 2, 'lines; not in both:', none, file=sys.stderr)
if __name__ == '__main__': main()
