# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# combine.py <artifacts> <out>: compares the hashes of the two copies, and joins the tables of all groups.
# Also lists the samples where a value was entered in a window and the saved file is still the one from before.
import csv,os,re,sys
def read(p):
    with open(p,encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
root,out=sys.argv[1:]; os.makedirs(out); groups=sorted({d[len('public-'):-2] for d in os.listdir(root) if d.startswith('public-')}); bad=[]; joined={}; total=0
for g in groups:
    h=[{r['File']:r['SHA-256'] for r in read(p)} if os.path.exists(p) else None for p in (f'{root}/public-{g}-{c}/hashes.csv' for c in (1,2))]
    if None in h: bad.append(f'{g}: a copy is missing'); continue
    diff=sorted(f for f in h[0].keys()|h[1].keys() if h[0].get(f)!=h[1].get(f)); total+=len(h[0]); bad+=[f'{g}: {f} differs' for f in diff]
    print(f'{g}: {len(h[0])} and {len(h[1])} files, {len(diff)} differ')
    joined.setdefault('hashes',[]).extend(dict(Group=g,**{'File':f,'SHA-256':s}) for f,s in h[0].items())
    for t in ('provenance','manifest','results','windows'):
        p=f'{root}/public-{g}-1/{t}.csv'
        if os.path.exists(p): joined.setdefault(t,[]).extend(dict(Group=g,**r) for r in read(p))
def no_effect(g,h,win):
    first={}; out=[]
    for w in win:
        m=re.fullmatch(r'(.+)-base\d+',w['File'])
        if m and w['Field']!='same file as': first[m[1],w['Window'],w['Field']]=w['Shown']
    for w in win:
        m=re.fullmatch(r'(.+)-\d{4}',w['File'])
        if not m or w['File']+'.g77' not in h or w['Result']=='not offered': continue
        base=h.get(m[1]+'-base.g77'); was=first.get((m[1],w['Window'],w['Field']))
        if h[w['File']+'.g77']==base and (w['Result']=='changed' or w['Shown']!=was): out.append(f"{g}: {w['File']} {w['Field']} = {w['Entered']}, shows '{w['Shown']}'")
    return out
none=[]
for g in groups:
    a,b=(f'{root}/public-{g}-1/{t}.csv' for t in ('hashes','windows'))
    if os.path.exists(a) and os.path.exists(b) and os.path.getsize(b)>5: none+=no_effect(g,{r['File']:r['SHA-256'] for r in read(a)},read(b))
print(f'{len(none)} values entered in a window left the file as it was'); print('\n'.join(none))
for t,rows in joined.items():
    if not rows: continue
    with open(f'{out}/{t}.csv','w',encoding='utf-8',newline='') as f: w=csv.DictWriter(f,list(rows[0]),lineterminator='\n'); w.writeheader(); w.writerows(rows)
print(f'{len(groups)} groups, {total} files, {len(bad)} problems'); print('\n'.join(bad[:60])); sys.exit(bool(bad))
