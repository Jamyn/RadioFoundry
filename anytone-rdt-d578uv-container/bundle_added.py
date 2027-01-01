#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# bundle_added.py <old bundle> <key.pem> <samples folder> <TASK.md> <new folder> <branch or commit with the tables> KIND[,KIND] [FILE ...]
# An open bundle again, as hard links, with open samples that were made later: added-KIND/<build>/{samples,exports,records,pictures}, for example KIND tick, long or rehearsal3. Their tables, <P>-hashes-KIND-<build>.tsv, and the FILEs are read from the named commit, or from this
# branch if they are only here. Texts that aren't named as a FILE stay as they are in the old bundle. A file is taken only if the table says "same" and it has that SHA-256. No sample of the third held-back set may be in it, but for the folders that bundle_opened_sets.py put into the old bundle, unchanged; and no script of the samples.
# Samples of the first two sets are open since their checks. tick-01-c and -d are the same files as two of the second set.
import collections,hashlib,os,pathlib,re,shutil,subprocess,sys,tarfile,tempfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bundle as B
P,REPO=B.P,B.REPO; H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main(old,key,samples,task,out,commit,kinds,*more):
    old,out=pathlib.Path(old).resolve(),pathlib.Path(out).resolve(); sums={l[66:]:l[:64] for l in (old/'SHA256SUMS').read_text().splitlines()}; out.mkdir(mode=0o700)
    opened={n:h for n,h in sums.items() if re.match(r'(second|third)-set(-check)?/|'+P+r'-hashes-(second|third)-set-',n)}
    def text(n):
        r=subprocess.run(['git','-C',REPO,'show',f'{commit}:{P}-{n}'],capture_output=True); return r.stdout if not r.returncode else (REPO/f'{P}-{n}').read_bytes()
    def put(src,name):
        to=out/name; to.parent.mkdir(parents=True,exist_ok=True); os.link(src,to)
    for n in sums:
        if n not in ('ROLE','TASK.md') and '/' in n: put(old/n,n)
    for n in [x for x in sums if '/' not in x and x.startswith(P+'-')]+[f'{P}-{m}' for m in more]:
        d=text(n.removeprefix(P+'-')) if n.removeprefix(P+'-') in more else (old/n).read_bytes(); (out/n).write_bytes(d); sums[n]=hashlib.sha256(d).hexdigest()
    for kind in kinds.split(','):
        if not re.fullmatch(r'[a-z0-9]+',kind) or re.search('held|third',kind): raise SystemExit(f'not an open kind: {kind}')
        for k in ('main','second','control'):
            try: t=text(f'hashes-{kind}-{k}.tsv')
            except FileNotFoundError: print(kind,k,'no table'); continue
            (out/f'{P}-hashes-{kind}-{k}.tsv').write_bytes(t); sums[f'{P}-hashes-{kind}-{k}.tsv']=hashlib.sha256(t).hexdigest()
            rows=[r for r in B.rows(t.decode('utf-8')) if not r['sample'].startswith('baseline-')]; bad=[r['sample'] for r in rows if r['result']!='same' or not r['sample'].startswith(kind+'-')]
            if bad: raise SystemExit(f'{kind} {k}: not usable {bad[:5]}')
            want={r['sample']:r['sha256'] for r in rows}; run={r['sample']:r['run'].split('/') for r in rows}; have=set()
            for a in sorted({a for r in rows for y in r['run'].split('/') for a in pathlib.Path(samples,y).glob(f'samples-{kind}-{k}-*')},key=lambda a:(a.name.endswith('backward'),str(a))):
                with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
                    tar=pathlib.Path(tmp,a.name+'.tar'); subprocess.run(['openssl','cms','-decrypt','-binary','-inform','DER','-inkey',key,'-in',a/'samples.tar.cms','-out',tar],check=True,capture_output=True); names=set()
                    with tarfile.open(tar) as f:
                        for m in f:
                            q=re.fullmatch(r'made/samples/([^/]+)\.rdt',m.name)
                            if q and q[1] in want and q[1] not in have and a.parent.name in run[q[1]] and hashlib.sha256(f.extractfile(m).read()).hexdigest()==want[q[1]]: names.add(q[1])
                    if names:
                        got,_=B.take(tar,k,names,want,out/f'added-{kind}'); have|=names
                        lost=[s for s in names if not got[s]['exports']]
                        if lost: print(kind,k,'without exports:',lost[:5])
            if set(want)-have: raise SystemExit(f'{kind} {k}: not found {sorted(set(want)-have)[:5]}')
            print(kind,k,len(have))
        for p in (out/f'added-{kind}').rglob('*'):
            if p.is_file(): sums[str(p.relative_to(out))]=H(p)
    shutil.copy(task,out/'TASK.md'); shutil.copy(old/'ROLE',out/'ROLE'); sums['TASK.md'],sums['ROLE']=H(out/'TASK.md'),H(out/'ROLE')
    held={r['sha256'] for r in [x for c in (commit,'HEAD') for n in subprocess.run(['git','-C',REPO,'ls-tree','--name-only',c],check=True,capture_output=True,text=True).stdout.split() if re.search(r'-hashes-held-back-3-',n) for x in B.rows(subprocess.run(['git','-C',REPO,'show',f'{c}:{n}'],check=True,capture_output=True).stdout.decode())] if not r['sample'].startswith('baseline-')}
    bad=[n for n,h in sums.items() if opened.get(n)!=h and (h in held or re.search(r'fresh-|third-|held.?back',n) or n.endswith('.py') and not re.search(r'-decode\.py$',n))]
    if bad: raise SystemExit(f'not for an open bundle: {bad[:5]}')
    (out/'SHA256SUMS').write_text(''.join(f'{h}  {n}\n' for n,h in sorted(sums.items()))); print('files:',len(sums))
if __name__=='__main__': os.umask(0o077); main(*sys.argv[1:])
