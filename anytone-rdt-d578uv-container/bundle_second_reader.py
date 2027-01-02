#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# bundle_second_reader.py <TASK.md> <folder of the check's author for the second reader> <checker's bundle> <new folder>
# Puts together what the second reading program of plan 4 gets: for each set and build the empty form and the pictures that it names, reading.md, and as the end of TASK.md the page about the files. Nothing that somebody has read, no rules or letters of the check, no exports, records or .rdt files.
import csv,hashlib,os,pathlib,re,shutil,sys
P='anytone-rdt-d578uv'; HEAD='picture sha256 window tab row no lines field'.split(); H=lambda p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def main(task,src,bundle,out):
    src,bundle,out=map(pathlib.Path,(src,bundle,out)); out.mkdir(mode=0o700); sums={}
    for form in sorted(src.glob('form-*.tsv')):
        name=re.fullmatch(r'form-([a-z0-9-]+-(main|second|control))\.tsv',form.name)[1]; group,build=name.rsplit('-',1)
        rows=list(csv.reader(open(form,encoding='utf-8',newline=''),delimiter='\t',quoting=csv.QUOTE_NONE))
        if rows[0]!=HEAD or any(len(r)!=len(HEAD) for r in rows): raise SystemExit(f'{name}: not an empty form')
        at=next(d for d in (bundle/f'added-{group}'/build/'pictures',bundle/group/build/'pictures') if d.is_dir()); to=out/name/'pictures'; to.mkdir(parents=True)
        for p,h in sorted({(r[0],r[1]) for r in rows[1:]}):
            if not re.fullmatch(r'[\w.-]+\.png',p) or H(at/p)!=h: raise SystemExit(f'{name}: another picture: {p}')
            os.link(at/p,to/p); sums[to/p]=h
        shutil.copy(form,out/name/'form.tsv'); print(name,len(rows)-1,'places',len(list(to.iterdir())),'pictures')
    shutil.copy(src/'reading.md',out/f'{P}-reading.md'); (out/'TASK.md').write_text(pathlib.Path(task).read_text()+'\n\n'+re.sub(r'^(<!--.*-->\n)+\n*','',(src/'files.md').read_text()).replace('# The files','# Annex: the files',1)); (out/'ROLE').write_text('checker-reading\n')
    fs=sorted(p for p in out.rglob('*') if p.is_file()); (out/'SHA256SUMS').write_text(''.join(f'{sums.get(p) or H(p)}  {p.relative_to(out)}\n' for p in fs))
if __name__=='__main__': os.umask(0o077); main(*sys.argv[1:])
