#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# bundle_readings.py <bundle of bundle_held_back.py> <folder of "held_back.sh table"> <TASK.md> <new folder>
# Puts together what a person gets who reads values from pictures: for each build the form with the places to read and all pictures of the samples that it names, the rules of the check and the survey. No exports, no records, no .rdt file, no table.
import csv,hashlib,os,pathlib,re,shutil,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bundle import P
KINDS=('main','second','control'); H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main(held,table,task,out):
    held,table,out=map(pathlib.Path,(held,table,out)); out.mkdir(mode=0o700); n={}
    for k in KINDS:
        src=held/'held-back'/k; (out/k/'pictures').mkdir(parents=True); form=table/'work'/k/'to-read.tsv'; shutil.copy(form,out/k)
        with open(form,encoding='utf-8',newline='') as f: rs=list(csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE))
        samples={p.name for p in (src/'exports').iterdir()}; mine=set()
        for r in rs:
            if r['text']: raise SystemExit(f'{k}: the form is filled in')
            if H(src/'pictures'/(r['picture']+'.png'))!=r['SHA-256 of the picture']: raise SystemExit(f'{k}: another picture: {r["picture"]}')
            mine.add(max((s for s in samples if r['picture'].startswith(s+'-')),key=len))
        for p in sorted((src/'pictures').iterdir()):
            if any(p.name.startswith(s+'-') for s in mine): shutil.copy(p,out/k/'pictures')
        n[k]=(len(rs),len(mine),len(list((out/k/'pictures').iterdir())))
    for f in ('check-rules.md','survey.md'): shutil.copy(held/f'{P}-{f}',out)
    shutil.copy(task,out/'TASK.md'); (out/'ROLE').write_text('checker-reading\n'); fs=sorted(p for p in out.rglob('*') if p.is_file())
    if bad:=[p.name for p in fs if not re.search(r'(\.png|/to-read\.tsv|/TASK\.md|/ROLE|-check-rules\.md|-survey\.md)$',str(p))]: raise SystemExit(f'not for this role: {bad[:5]}')
    (out/'SHA256SUMS').write_text(''.join(f'{H(p)}  {p.relative_to(out)}\n' for p in fs)); print('places to read, samples, pictures:',n)
if __name__=='__main__': os.umask(0o077); main(*sys.argv[1:])
