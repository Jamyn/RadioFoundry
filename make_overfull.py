# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Copies a CPS export and puts more rows (or members) in one of its lists than any CPS is likely to accept.
import csv, os, shutil, sys
ROWS = {'contacts': ('Contacts.csv', 3000), 'tglists': ('TG_Lists.csv', 300), 'zones': ('Zones.csv', 300), 'dtmf': ('DTMF.csv', 300),
        'aprs': ('APRS.csv', 100), 'channels': ('Channels.csv', 1100), 'tgmembers': ('TG_Lists.csv', 40), 'zonemembers': ('Zones.csv', 90)}

def rows(kind, n, head, first):
    """The rows to write; first is the export's first row, used for the columns that don't matter."""
    if kind == 'contacts': return [[f'C{i:04}', str(100000 + i), 'Group', 'Disabled'] for i in range(1, n + 1)]
    if kind == 'dtmf': return [[f'D{i:04}', f'{i:04}'] for i in range(1, n + 1)]
    if kind == 'aprs': return [[f'A{i:03}', '7', 'WIDE1', '1', 'WIDE2', '1', '0', '15', '', '0', 'False', '0', '0', '', 'False', '0'] + [''] * (len(head) - 16) for i in range(1, n + 1)]
    if kind == 'channels': return [[str(i), f'Ch{i:04}'] + first[2:] for i in range(1, n + 1)]
    if kind in ('tglists', 'zones'): return [[f'L{i:03}', first[1]] + [''] * (len(head) - 2) for i in range(1, n + 1)]
    return [['L001'] + [f"{'C' if kind == 'tgmembers' else 'Ch'}{i:04}" for i in range(1, n + 1)]]

if __name__ == '__main__':
    src, dst, kind = sys.argv[1:]; name, n = ROWS[kind]; shutil.copytree(src, dst)
    def put(file, kind, n):
        with open(f'{src}/{file}', encoding='utf-8-sig', newline='') as f: data = list(csv.reader(f))
        head = data[0]; out = rows(kind, n, head, data[1] if len(data) > 1 else [])
        if kind.endswith('members'):
            stem = 'Contact' if kind == 'tgmembers' else 'Channel'; head = [head[0]] + [f'{stem}{i}' for i in range(1, n + 1)]
        with open(f'{dst}/{file}', 'w', encoding='utf-8', newline='') as f: csv.writer(f).writerows([head] + out)
    if kind == 'tgmembers': put('Contacts.csv', 'contacts', 50)
    if kind == 'zonemembers': put('Channels.csv', 'channels', 100)
    put(name, kind, n)
