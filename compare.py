# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# Fills in what the CPS exported for every value in the manifest, and reports any other cell that changed.
import csv,os,sys
from collections import Counter
from difflib import SequenceMatcher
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

def align(f,rows,got):
    """For each entered row the exported row that belongs to it, or None; then the exported rows that belong to none."""
    if f=='Channels.csv':
        at={}; more=[]
        for g in got: more.append(g) if g['Channel Number'].strip() in at else at.update({g['Channel Number'].strip():g})
        pairs=[at.pop(r['Channel Number'].strip(),None) for r in rows]; return pairs,list(at.values())+more
    if len(rows)==len(got): return list(got),[]
    key=lambda r:(next(iter(r.values())) or '').strip(); pairs=[None]*len(rows); used=set()
    for a,b,n in SequenceMatcher(None,[key(r) for r in rows],[key(g) for g in got],False).get_matching_blocks():
        for k in range(n): pairs[a+k]=got[b+k]; used.add(b+k)
    # a run of unmatched rows between two matches, as long on both sides, is the same rows under changed names
    i=j=0
    while i<len(rows):
        if pairs[i] is not None: j=next(x for x,g in enumerate(got) if g is pairs[i])+1; i+=1; continue
        n=i
        while n<len(rows) and pairs[n] is None: n+=1
        end=next(x for x,g in enumerate(got) if g is pairs[n]) if n<len(rows) else len(got)
        if end-j==n-i:
            for k in range(n-i): pairs[i+k]=got[j+k]; used.add(j+k)
        i=n
    return pairs,[g for i,g in enumerate(got) if i not in used]

def compare(manifest,entered,exported,windows={}):
    """manifest: rows of manifest.csv; entered, exported: {file: rows}. Returns the result rows."""
    out=[]; more=[]; tested={}; sample=manifest[0]['Sample'] if manifest else ''
    for m in manifest:
        if m['File'] not in entered:      # typed into a window, and read back from it
            x=windows.get((m['Sample'],m['File'],m['Row'],m['Field'],m['Entered'])); out.append(dict(m,Exported=x[0] if x else '',Result=x[1] if x else 'missing')); continue
        row=int(m['Row'])-1; key=(m['File'],row,m['Field'])
        if key in tested: raise ValueError(f'listed twice: {key}')
        if entered[m['File']][row][m['Field']]!=m['Entered']: raise ValueError(f'manifest and input differ: {key}')
        tested[key]=m
    for f,rows in entered.items():
        got=exported.get(f,[])
        mine,extra=align(f,rows,got)
        more+=[dict(Sample=sample,File=f,Test='-',Exported=' | '.join(v for v in g.values() if v),Result='extra row' if rows else 'default row kept') for g in extra]
        for i in range(len(rows)):
            for field,v in rows[i].items():
                m=tested.get((f,i,field)); base=m['Baseline'] if m else ''
                if mine[i] is None or field not in mine[i]: r,x='missing',''
                else: x=mine[i][field] or ''; r=verdict(v,x,base)
                if m: out.append(dict(m,Exported=x,Result=r))
                elif r not in ('same','reformatted'): out.append(dict(Sample=sample,File=f,Row=i+1,Name=next(iter(rows[i].values())),Test='-',Field=field,Entered=v,Exported=x,Result='untested cell '+r))
    return out+more

if __name__=='__main__':
    mpath,a,b,result=sys.argv[1:]
    files=sorted(f for f in os.listdir(a) if f.endswith('.csv'))
    res=compare(read(mpath),{f:read(f'{a}/{f}') for f in files},{f:read(f'{b}/{f}') for f in files if os.path.exists(f'{b}/{f}')})
    with open(result,'w',newline='',encoding='utf-8') as o:
        w=csv.DictWriter(o,'Sample,File,Row,Name,Test,Field,Baseline,Entered,Exported,Result'.split(','),restval='',lineterminator='\r\n'); w.writeheader(); w.writerows(res)
    print('results:',', '.join(f'{n} {r}' for r,n in Counter(r['Result'] for r in res).most_common()))
    for r in res:
        if r['Result'] not in ('same','reformatted'): print(f"  {r['File']} row {r['Row']} {r.get('Field','')}: entered {r.get('Entered','')!r}, exported {r['Exported']!r}: {r['Result']}")
