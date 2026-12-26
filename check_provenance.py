# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Checks that every file made by the CPS has exactly one line in provenance.csv, with the right hash and no empty cell.
import csv,hashlib,os,sys
def check(rows,files):
    """rows of provenance.csv; files: {name: sha256}. Returns the problems."""
    bad=[]; seen=set()
    for r in rows:
        n=r['File']
        if n in seen: bad.append(f'{n}: listed twice')
        seen.add(n)
        if n not in files: bad.append(f'{n}: no such file')
        elif files[n].lower()!=r['SHA-256'].lower(): bad.append(f'{n}: wrong hash')
        bad+=[f'{n}: {k} is empty' for k,v in r.items() if not v and k!='Input SHA-256']
        if 'import ' in r['Input settings'] and not r['Input SHA-256']: bad.append(f'{n}: no input hash')
    return bad+[f'{n}: not listed' for n in files if n not in seen]
if __name__=='__main__':
    path,saved,exports=sys.argv[1:]; sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
    files={f:sha(f'{saved}/{f}') for f in os.listdir(saved) if f.endswith('.g77')}
    for d in os.listdir(exports):
        if d.startswith('in') or not os.path.isdir(f'{exports}/{d}'): continue   # made by make_csv.py or make_samples.py; their hash is in the Input SHA-256 column
        files.update({f'{d}/{f}':sha(f'{exports}/{d}/{f}') for f in os.listdir(f'{exports}/{d}')})
    bad=check(list(csv.DictReader(open(path,encoding='utf-8-sig',newline=''))),files)
    print('\n'.join(bad) or f'provenance: all {len(files)} files listed, hashes match'); sys.exit(bool(bad))
