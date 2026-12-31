#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# bundle_readings.py <TASK.md> <anytone-rdt-d578uv-reading.md> <new folder> NAME=FORM=PICTURES[=REGEX] ... [--with FILE ...]
# Puts together what a person or a program gets that reads values from pictures (plan 3: "Pictures are read twice, independently"): for each NAME the empty form and the pictures that it names, and the text that says how a value is written down. No rules or letters of the check, no exports,
# The line "# with (edge)" of a form is kept, it tells the reader which section of the text holds.
# no records, no .rdt file, no table, nothing that somebody has read. REGEX takes only the lines of the form whose field it finds. --with: the second reader's own program and its data, to run them.
import csv,hashlib,os,pathlib,re,shutil,sys
P='anytone-rdt-d578uv'; HEAD=['picture','field','text','SHA-256 of the picture']; MARK=['# with (edge)']; H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main(task,how,out,*forms):
    own=forms[forms.index('--with')+1:] if '--with' in forms else (); forms=forms[:forms.index('--with')] if '--with' in forms else forms; out=pathlib.Path(out); out.mkdir(mode=0o700)
    for x in forms:
        name,form,pictures,*only=x.split('=',3)
        if not re.fullmatch(r'[a-z0-9-]+',name): raise SystemExit(f'not a name: {name}')
        with open(form,encoding='utf-8',newline='') as f: rs=list(csv.reader(f,delimiter='\t',quoting=csv.QUOTE_NONE))
        mark=[r for r in rs if r==MARK]; rs=[r for r in rs if r!=MARK]
        if rs[0]!=HEAD or any(len(r)!=4 for r in rs): raise SystemExit(f'{name}: not a form')
        rs=[r for r in rs[1:] if not only or re.search(only[0],r[1])]; to=out/name/'pictures'; to.mkdir(parents=True)
        if any(r[2] for r in rs): raise SystemExit(f'{name}: the form is filled in')
        for p,h in sorted({(r[0],r[3]) for r in rs}):
            src=pathlib.Path(pictures,p+'.png')
            if H(src)!=h: raise SystemExit(f'{name}: another picture: {p}')
            shutil.copy(src,to)
        (out/name/'form.tsv').write_text(''.join('\t'.join(r)+'\n' for r in [HEAD]+mark[:1]+rs),encoding='utf-8',newline=''); print(name,'places to read',len(rs),'pictures',len(list(to.iterdir())))
    shutil.copy(how,out/f'{P}-reading.md'); shutil.copy(task,out/'TASK.md'); (out/'ROLE').write_text('checker-reading\n')
    for f in own:
        if not re.fullmatch(P+r'-read(-[a-z-]+)?\.(py|json)',pathlib.Path(f).name): raise SystemExit(f'not a file of the second reader: {f}')
        shutil.copy(f,out)
    fs=sorted(p for p in out.rglob('*') if p.is_file())
    if bad:=[str(p) for p in fs if not re.search(r'(/pictures/[^/]+\.png|/form\.tsv|/TASK\.md|/ROLE|/'+P+r'-reading\.md|/'+P+r'-read(-[a-z-]+)?\.(py|json))$',str(p))]: raise SystemExit(f'not for this role: {bad[:5]}')
    (out/'SHA256SUMS').write_text(''.join(f'{H(p)}  {p.relative_to(out)}\n' for p in fs))
if __name__=='__main__': os.umask(0o077); main(*sys.argv[1:])
