# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Compares every imported sample with its export, and adds the values read back from windows. quiet: prints counts only.
import csv,json,os,sys
from collections import Counter
from compare import compare,read
HEAD='Sample,File,Row,Name,Test,Field,Baseline,Entered,Exported,Result'.split(',')
root,wpath,result,*quiet=sys.argv[1:]
man={}
for m in read(f'{root}/manifest.csv'): man.setdefault(m['Sample'],[]).append(m)
win={(w['File'],w['Window'],w['Row'],w['Field'],w['Entered']):(w['Shown'],w['Result']) for w in read(wpath)} if os.path.exists(wpath) else {}
res=[]; done=set()
for s in json.load(open(f'{root}/steps.json',encoding='utf-8')):
    n=s.get('compare')
    if not n: continue
    a,b=f"{root}/in-{s.get('input',n)}",f'{root}/{n}'; files=sorted(os.listdir(a)); done.add(n)
    if not os.path.isdir(b): res.append(dict(Sample=n,Result='no export')); continue
    r=compare(man.get(n,[]),{f:read(f'{a}/{f}') for f in files},{f:read(f'{b}/{f}') for f in files if os.path.exists(f'{b}/{f}')},win)
    for x in r: x['Sample']=n
    res+=r
for n,ms in man.items():
    if n not in done: res+=compare(ms,{},{},win)
with open(result,'w',newline='',encoding='utf-8') as o:
    w=csv.DictWriter(o,HEAD,restval='',lineterminator='\r\n'); w.writeheader(); w.writerows(res)
print('results:',', '.join(f'{n} {r}' for r,n in Counter(r['Result'] for r in res).most_common()))
if not quiet:
    for (t,f,r),n in sorted(Counter((x.get('Test',''),x.get('Field',''),x['Result']) for x in res if x['Result'] not in ('same','reformatted')).items()): print(f'  {t} {f}: {n} {r}')
