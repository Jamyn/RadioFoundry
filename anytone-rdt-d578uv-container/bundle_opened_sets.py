#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# bundle_opened_sets.py <old bundle> <TASK.md> <new folder> [second=FOLDER] [third=FOLDER] [third=FOLDER:no-files] [text:NAME ...] [PATH=FILE ...]
# An open bundle again, as hard links, with sets that were held back and are open since their check (departures 17, 23 and 29), as <set>-set/<build>/{samples,exports,records,pictures}. FOLDER is what bundle_held_back.py made: bundle/held-back/<build> and files/<build>.
# :no-files leaves the .rdt files out. text:NAME takes a file of this branch as it is now, and replaces one of the same name. PATH=FILE adds a file that isn't on the branch, for example the values that differ. Every file is compared with the public table of its set. Nothing of a later set goes in.
import hashlib,json,os,pathlib,re,shutil,sys
P='anytone-rdt-d578uv'; REPO=pathlib.Path(__file__).resolve().parent.parent; H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest(); SETS={'second':('2','fresh-'),'third':('3','third-')}
rows=lambda p:[dict(zip(q[0],r)) for q in [[l.split('\t') for l in p.read_text().splitlines()]] for r in q[1:]]
def main(old,task,out,*more):
    old,out=pathlib.Path(old).resolve(),pathlib.Path(out).resolve(); sums={l[66:]:l[:64] for l in (old/'SHA256SUMS').read_text().splitlines()}; out.mkdir(mode=0o700); own=set()
    def put(src,name,link=False):
        to=out/name; to.parent.mkdir(parents=True,exist_ok=True); to.unlink(missing_ok=True); (os.link if link else shutil.copy)(src,to); sums[name]=H(to)
    for n,h in list(sums.items()):
        if n in ('ROLE','TASK.md'): continue
        put(old/n,n,'/' in n)
        if sums[n]!=h: raise SystemExit(f'{n} has changed')
    for a in more:
        k,v=a.split(':',1) if a.startswith('text:') else a.split('=',1)
        if k=='text': put(REPO/f'{P}-{v}',f'{P}-{v}'); continue
        if k not in SETS: put(pathlib.Path(v),k); own.add(k); continue
        number,first=SETS[k]; files=not v.endswith(':no-files'); d=pathlib.Path(v.removesuffix(':no-files')).resolve()
        for b in ('main','second','control'):
            want={r['sample']:r['sha256'] for r in rows(REPO/f'{P}-hashes-held-back-{number}-{b}.tsv') if not r['sample'].startswith('baseline-')}
            if not want or [s for s in want if not s.startswith(first)]: raise SystemExit(f'{k} {b}: not the names of this set')
            for part,src in [(x,d/'bundle/held-back'/b/x) for x in ('exports','records','pictures')]+[('samples',d/'files'/b/'samples')]*files:
                for p in sorted(src.rglob('*')):
                    if p.is_file() and not p.relative_to(src).parts[0].startswith('baseline-'): put(p,f'{k}-set/{b}/{part}/{p.relative_to(src)}',True)
            got={p.stem:json.loads(p.read_text('utf-8-sig')).get('sha256','').lower() for p in (out/f'{k}-set'/b/'records').glob('*.json')}
            if got!=want or files and {p.stem:H(p) for p in (out/f'{k}-set'/b/'samples').iterdir()}!=want: raise SystemExit(f'{k} {b}: not the files of the table')
            t=f'{P}-hashes-{k}-set-{b}.tsv'; (out/t).write_text(''.join(f'{x}\t{y}\n' for x,y in [('sample','sha256'),*sorted(want.items())])); sums[t]=H(out/t); print(k,b,len(want),'with files' if files else 'without files')
    shutil.copy(old/'ROLE',out/'ROLE'); shutil.copy(task,out/'TASK.md'); sums['ROLE'],sums['TASK.md']=H(out/'ROLE'),H(out/'TASK.md')
    bad=[n for n in sums if re.search(r'held.?back|fourth',n) or re.search(r'(^|/)(fresh|third)-(random|edited|long)-',n) and not re.match(r'(second|third)-set/',n)]
    if bad: raise SystemExit(f'not for an open bundle: {bad[:5]}')
    (out/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(sums.items()))); print('files:',len(sums),'own:',len(own))
if __name__=='__main__': os.umask(0o077); main(*sys.argv[1:])
