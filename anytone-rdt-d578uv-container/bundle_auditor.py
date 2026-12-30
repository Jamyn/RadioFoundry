#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# bundle_auditor.py <derivation's bundle> <held-back bundle> <held-back files> <folder of untouched.json> <readings.tsv> <readings-first-set.tsv> <allowed signers> <TASK.md> <new folder> [<folder with later/>]: puts together what the auditor gets:
# later/, if given, has what was made after the first audit: more samples, the reader, and the text that goes with it. Otherwise:
# this branch as a git repository with its tags, every sample of both held-back sets and all open ones, and the three inputs of the check that aren't published. The samples' SHA-256 are compared with the tables on the branch by the auditor, not here.
import hashlib,os,pathlib,re,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
P='anytone-rdt-d578uv'; REPO=pathlib.Path(__file__).resolve().parent.parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def link(old,new): new.parent.mkdir(parents=True,exist_ok=True); os.link(old,new)
def main(opened,held,files,untouched,readings,first,signers,task,out,later=None):
    opened,held,files,out=[pathlib.Path(x).resolve() for x in (opened,held,files,out)]; out.mkdir(mode=0o700)
    git=lambda *a:subprocess.run(['git',*a],check=True,capture_output=True,text=True).stdout
    if git('-C',str(REPO),'status','--porcelain'): raise SystemExit('the branch has changes that are not committed')
    git('init','-q','--bare',str(out/'repository.git')); git('-C',str(out/'repository.git'),'fetch','-q','--no-tags',str(REPO),f'HEAD:refs/heads/evidence/{P}',f'refs/tags/{P}-*:refs/tags/{P}-*')
    git('-C',str(out/'repository.git'),'symbolic-ref','HEAD',f'refs/heads/evidence/{P}'); shutil.rmtree(out/'repository.git/hooks',ignore_errors=True)
    for p in opened.rglob('*'):
        if p.is_file() and p.name not in ('ROLE','TASK.md','SHA256SUMS'): link(p,out/'open'/p.relative_to(opened))
    for p in (held/'held-back').rglob('*'):
        if p.is_file(): link(p,out/'held-back-2'/p.relative_to(held/'held-back'))
    for p in files.rglob('*.rdt'): link(p,out/'held-back-2'/p.relative_to(files))
    for p in pathlib.Path(later).resolve().rglob('*') if later else ():
        if p.is_file(): link(p,out/'later'/p.relative_to(pathlib.Path(later).resolve()))
    (out/'not-published').mkdir()
    for a,b in ((pathlib.Path(untouched,'untouched.json'),'untouched.json'),(readings,'readings.tsv'),(first,'readings-first-set.tsv')): shutil.copy(a,out/'not-published'/b)
    shutil.copy(signers,out/'allowed_signers'); shutil.copy(task,out/'TASK.md'); (out/'ROLE').write_text('auditor\n')
    if any(re.search(rb'PRIVATE KEY-----',p.read_bytes()) for p in out.glob('*') if p.is_file()): raise SystemExit('a private key')
    all_=sorted(p for p in out.rglob('*') if p.is_file())
    with ThreadPoolExecutor(4) as pool: sums=list(pool.map(H,all_))
    (out/'SHA256SUMS').write_text(''.join(f'{h}  {p.relative_to(out)}\n' for h,p in zip(sums,all_))); print('files:',len(all_),'commit:',git('-C',str(REPO),'rev-parse','HEAD').strip())
if __name__=='__main__': os.umask(0o077); main(*sys.argv[1:11])
