# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Fills in what the CPS exported for every value in the manifest, and reports any other cell that changed.
import csv,os,sys
from collections import Counter
from decimal import Decimal,InvalidOperation

def read(path):
    with open(path,encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))

def number(s):
    try: return Decimal(s)
    except InvalidOperation: return None

def verdict(entered,exported,baseline):
    """same, reformatted (same value, written differently), dropped (blank or back to the baseline) or changed"""
    if exported==entered: return 'same'
    a,b=entered.strip(),exported.strip()
    if a==b or (number(a) is not None and number(a)==number(b)): return 'reformatted'
    return 'dropped' if b in ('',baseline.strip()) else 'changed'

def compare(manifest,entered,exported):
    """manifest: rows of manifest.csv; entered, exported: {file: rows}. Returns the result rows."""
    out=[]; tested={}
    for m in manifest:
        row=int(m['Row'])-1; key=(m['File'],row,m['Field'])
        if key in tested: raise ValueError(f'listed twice: {key}')
        if entered[m['File']][row][m['Field']]!=m['Entered']: raise ValueError(f'manifest and input differ: {key}')
        tested[key]=m
    for f,rows in entered.items():
        got=exported.get(f,[])
        for i in range(max(len(rows),len(got))):
            if i>=len(rows): out.append(dict(File=f,Row=i+1,Test='-',Exported=' | '.join(v for v in got[i].values() if v),Result='extra row')); continue
            for field,v in rows[i].items():
                m=tested.get((f,i,field)); base=m['Baseline'] if m else ''
                if i>=len(got) or field not in got[i]: r,x='missing',''
                else: x=got[i][field] or ''; r=verdict(v,x,base)
                if m: out.append(dict(m,Exported=x,Result=r))
                elif r not in ('same','reformatted'): out.append(dict(File=f,Row=i+1,Name=next(iter(rows[i].values())),Test='-',Field=field,Entered=v,Exported=x,Result='untested cell '+r))
    return out

if __name__=='__main__':
    mpath,a,b,result=sys.argv[1:]
    files=sorted(f for f in os.listdir(a) if f.endswith('.csv'))
    res=compare(read(mpath),{f:read(f'{a}/{f}') for f in files},{f:read(f'{b}/{f}') for f in files if os.path.exists(f'{b}/{f}')})
    with open(result,'w',newline='',encoding='utf-8') as o:
        w=csv.DictWriter(o,'Sample,File,Row,Name,Test,Field,Baseline,Entered,Exported,Result'.split(','),restval='',lineterminator='\r\n'); w.writeheader(); w.writerows(res)
    print('results:',', '.join(f'{n} {r}' for r,n in Counter(r['Result'] for r in res).most_common()))
    for r in res:
        if r['Result'] not in ('same','reformatted'): print(f"  {r['File']} row {r['Row']} {r.get('Field','')}: entered {r.get('Entered','')!r}, exported {r['Exported']!r}: {r['Result']}")
