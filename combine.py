# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# combine.py <artifacts> <out>: compares the hashes of the two copies, and joins the tables of all groups.
import csv,os,sys
def read(p):
    with open(p,encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
root,out=sys.argv[1:]; os.makedirs(out); groups=sorted({d[len('public-'):-2] for d in os.listdir(root) if d.startswith('public-')}); bad=[]; joined={}; total=0
for g in groups:
    h=[{r['File']:r['SHA-256'] for r in read(p)} if os.path.exists(p) else None for p in (f'{root}/public-{g}-{c}/hashes.csv' for c in (1,2))]
    if None in h: bad.append(f'{g}: a copy is missing'); continue
    diff=sorted(f for f in h[0].keys()|h[1].keys() if h[0].get(f)!=h[1].get(f)); total+=len(h[0]); bad+=[f'{g}: {f} differs' for f in diff]
    print(f'{g}: {len(h[0])} and {len(h[1])} files, {len(diff)} differ')
    joined.setdefault('hashes',[]).extend(dict(Group=g,**{'File':f,'SHA-256':s}) for f,s in h[0].items())
    for t in ('provenance','manifest','results'):
        p=f'{root}/public-{g}-1/{t}.csv'
        if os.path.exists(p): joined.setdefault(t,[]).extend(dict(Group=g,**r) for r in read(p))
for t,rows in joined.items():
    if not rows: continue
    with open(f'{out}/{t}.csv','w',encoding='utf-8',newline='') as f: w=csv.DictWriter(f,list(rows[0]),lineterminator='\n'); w.writeheader(); w.writerows(rows)
print(f'{len(groups)} groups, {total} files, {len(bad)} problems'); print('\n'.join(bad[:60])); sys.exit(bool(bad))
