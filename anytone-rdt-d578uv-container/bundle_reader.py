#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# bundle_reader.py <derivation's bundle> <RadioFoundry checkout> <TASK.md> <new folder>: puts together what the author of RadioFoundry's reader gets: the frozen format and the texts about it from this branch, the open samples and documents of the derivation's bundle,
# and the copy of RadioFoundry that make_export.py makes from the commit named there, without anything about AnyTone radios. Nothing of the second held-back set, of the check or of the generator goes in.
import hashlib,os,pathlib,re,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
P='anytone-rdt-d578uv'; HERE=pathlib.Path(__file__).resolve().parent; REPO=HERE.parent
FORMAT=['layout.md','layout.json','output.md','decode.py']; TEXTS=['claim.md','plan.md','deviations.md','bundle-notes.md','survey.md','survey-notes.md','sources.md']
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main(old,checkout,task,out):
    old,out=pathlib.Path(old).resolve(),pathlib.Path(out).resolve(); out.mkdir(mode=0o700); (out/'format').mkdir(); (out/'samples').mkdir()
    for f in FORMAT:
        frozen=subprocess.run(['git','-C',str(REPO),'show',f'refs/tags/{P}-layout-frozen-2:{P}-{f}'],check=True,capture_output=True).stdout
        if (REPO/f'{P}-{f}').read_bytes()!=frozen: raise SystemExit(f'{f} is not the frozen one')
    for f in FORMAT+TEXTS: shutil.copy(REPO/f'{P}-{f}',out/'format')
    sums={l[66:]:l[:64] for l in (old/'SHA256SUMS').read_text().splitlines()}
    for n in sums:
        p=pathlib.PurePosixPath(n)
        if len(p.parts)==1 and not re.fullmatch(rf'{P}-hashes-(open|first-set)-\w+\.tsv',n): continue
        to=out/(n if p.parts[0]=='documents' else f'samples/{n}'); to.parent.mkdir(parents=True,exist_ok=True); os.link(old/n,to)
    made=out/'export'; subprocess.run([sys.executable,'-I',str(HERE.parent/f'{P}-reader-export.py'),str(checkout),str(made)],check=True); (made/'tree').rename(out/'radiofoundry')
    if (made/'removed.md').read_bytes()!=(REPO/f'{P}-reader-removed.md').read_bytes(): raise SystemExit('the list of what was removed is another one')
    (made/'removed.md').rename(out/'radiofoundry-removed.md'); shutil.rmtree(made); shutil.copy(task,out/'TASK.md'); (out/'ROLE').write_text('reader\n')
    files=sorted(p for p in out.rglob('*') if p.is_file()); bad=[p.name for p in files if re.search(r'fresh-(random|edited)|held.?back|-(check|expect|analyse|selftest|controls)\b',p.name)]
    if bad: raise SystemExit(f'not for this role: {bad[:5]}')
    with ThreadPoolExecutor(4) as pool: now=list(pool.map(H,files))
    wrong=[p for p,h in zip(files,now) if (n:=str(p.relative_to(out)).removeprefix('samples/')) in sums and p.relative_to(out).parts[0] in ('samples','documents') and sums[n]!=h]
    if wrong: raise SystemExit(f'has changed: {wrong[:5]}')
    (out/'SHA256SUMS').write_text(''.join(f'{h}  {p.relative_to(out)}\n' for h,p in zip(now,files))); print('files:',len(files),'of RadioFoundry:',sum(1 for p in files if 'radiofoundry' in p.relative_to(out).parts))
if __name__=='__main__': os.umask(0o077); main(*sys.argv[1:5])
