#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# bundle_checker.py <the derivation's bundle> <TASK.md> <new folder>: puts together what the author of the check gets: the open samples, documents, texts and tables of the derivation's bundle, and from this branch the layout, the decoder and the text about its output.
# The derivation's own test, script, reasons and wishes for samples stay out. Nothing about held-back samples goes in.
import hashlib,os,pathlib,re,shutil,sys
P='anytone-rdt-d578uv'; REPO=pathlib.Path(__file__).resolve().parent.parent; NEW=['layout.json','layout.md','decode.py','output.md']; TEXTS=['plan.md','sources.md','survey.md','survey-notes.md','bundle-notes.md','deviations.md']
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main(old,task,out):
    old,out=pathlib.Path(old).resolve(),pathlib.Path(out).resolve(); sums={l[66:]:l[:64] for l in (old/'SHA256SUMS').read_text().splitlines()}; out.mkdir(mode=0o700)
    for n,h in sums.items():
        if n in ('ROLE','TASK.md') or n in [f'{P}-{t}' for t in TEXTS]: continue
        if H(old/n)!=h: raise SystemExit(f'{n} has changed')
        to=out/n; to.parent.mkdir(parents=True,exist_ok=True); shutil.copy(old/n,to)
    for f in TEXTS+NEW: shutil.copy(REPO/f'{P}-{f}',out)
    shutil.copy(task,out/'TASK.md'); (out/'ROLE').write_text('checker-rules\n'); files=sorted(p for p in out.rglob('*') if p.is_file())
    bad=[p.name for p in files if re.search(r'held.*back|(random|edited)-\d|-(analyse|selftest|controls|derivation|samples-wanted)\b',p.name)]
    if bad: raise SystemExit(f'not for this role: {bad[:5]}')
    (out/'SHA256SUMS').write_text(''.join(f'{H(p)}  {p.relative_to(out)}\n' for p in files)); print('files:',len(files),'new:',[str(p.relative_to(out)) for p in files if str(p.relative_to(out)) not in sums])
if __name__=='__main__': os.umask(0o077); main(*sys.argv[1:4])
