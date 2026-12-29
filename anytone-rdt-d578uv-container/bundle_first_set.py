#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# bundle_first_set.py <old bundle> <bundle and files of bundle_held_back.py: two folders> <new folder> [NAME ...]: an open bundle again, as hard links, with the first set of held-back samples, which is open now (departure 17), as first-set/<build>/{samples,exports,records,pictures}.
# The texts, the layout and the decoder that the old bundle has are taken from this branch as they are now; NAME adds another file of the branch, for example later.md. Nothing of the second set goes in.
import hashlib,os,pathlib,re,shutil,sys
P='anytone-rdt-d578uv'; REPO=pathlib.Path(__file__).resolve().parent.parent; H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=lambda p:[dict(zip(q[0],r)) for q in [[l.split('\t') for l in p.read_text().splitlines()]] for r in q[1:]]
def main(old,held,files,out,*more):
    old,held,files,out=(pathlib.Path(x).resolve() for x in (old,held,files,out)); sums={l[66:]:l[:64] for l in (old/'SHA256SUMS').read_text().splitlines()}; out.mkdir(mode=0o700)
    def put(src,name,link=True):
        to=out/name; to.parent.mkdir(parents=True,exist_ok=True); to.unlink(missing_ok=True); (os.link if link else shutil.copy)(src,to); return to
    for n in sums: put(old/n,n)
    for f in [n for n in sums if '/' not in n and n.startswith(P+'-') and (REPO/n).exists()]+[f'{P}-{m}' for m in more]: sums[f]=H(put(REPO/f,f,False))
    second={r['sha256'] for f in REPO.glob(f'{P}-hashes-held-back-2-*.tsv') for r in rows(f) if not r['sample'].startswith('baseline-')}
    for k in ('main','second','control'):
        want={r['sample']:r['sha256'] for r in rows(REPO/f'{P}-hashes-held-back-{k}.tsv') if not r['sample'].startswith('baseline-')}
        for p in sorted([*(held/'held-back'/k).rglob('*'),*(files/k).rglob('*')]):
            if p.is_dir() or p.stem.startswith('baseline-'): continue
            n=f'first-set/{k}/{p.relative_to(files/k if files in p.parents else held/"held-back"/k)}'; sums[n]=H(put(p,n))
        got={p.stem:sums[f'first-set/{k}/samples/{p.name}'] for p in (out/'first-set'/k/'samples').iterdir()}
        if got!=want: raise SystemExit(f'{k}: not the files of the table')
        t=f'{P}-hashes-first-set-{k}.tsv'; (out/t).write_text(''.join(f'{a}\t{b}\n' for a,b in [('sample','sha256'),*sorted(want.items())])); sums[t]=H(out/t); print(k,len(want))
    bad=[n for n in sums if re.search(r'fresh-|held.?back',n)]+[n for n,h in sums.items() if h in second]
    if bad: raise SystemExit(f'not for an open bundle: {bad[:5]}')
    (out/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(sums.items()))); print('files:',len(sums))
if __name__=='__main__': os.umask(0o077); main(*sys.argv[1:])
