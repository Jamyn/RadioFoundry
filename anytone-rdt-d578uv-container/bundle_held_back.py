#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# bundle_held_back.py <key.pem> <samples folder> <folder with untouched.json> <TASK.md> <new folder> <new folder for the files> [--first | --rehearsal | --open NAME ...]
# Puts together what the table of expected values is made from: exports, records and pictures of the third set of held-back samples (plan 3), the texts, and the script that makes the table with its data. The .rdt files go into the other folder, never into the bundle.
# It refuses to decrypt anything before the tag of the frozen layout is on GitHub. --first: the same with the first set, which is open now, to try it. --rehearsal: with the open samples rehearsal3-*. --open: with these open samples.
import collections,concurrent.futures as cf,csv,hashlib,io,os,pathlib,re,shutil,subprocess,sys,tarfile,tempfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import bundle as B
P,REPO=B.P,B.REPO; ALL=('main','second','control'); TEXTS=['plan.md','plan-3.md','sources.md','survey.md','survey-notes.md','bundle-notes.md','deviations.md','check-rules.md','expect.py','expect-letters.json','expect-rules.json']; TAG=f'{P}-layout-frozen-3'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def frozen():
    """the tag has to be signed, public, and the same here"""
    far=subprocess.run(['git','-C',REPO,'ls-remote','origin',f'refs/tags/{TAG}'],check=True,capture_output=True,text=True).stdout.split(); here=subprocess.run(['git','-C',REPO,'rev-parse',f'refs/tags/{TAG}'],capture_output=True,text=True).stdout.strip()
    if not far or far[0]!=here or subprocess.run(['git','-C',REPO,'tag','-v',TAG],capture_output=True).returncode: raise SystemExit('the layout is not frozen: no signed public tag '+TAG)
    for f in ('layout.json','layout.md','decode.py','output.md','check.py','expect.py','expect-letters.json','expect-rules.json','check-rules.md','plan-3.md','reading.md','read.py','read-letters.json','container/held_back.sh','container/bundle_held_back.py','container/bundle_readings.py','container/box.sh'):
        if subprocess.run(['git','-C',REPO,'show',f'{TAG}:{P}-{f}'],check=True,capture_output=True).stdout!=(REPO/f'{P}-{f}').read_bytes(): raise SystemExit(f'{f} is not the frozen one')
def opened(a,key,tmp):
    to=tmp/(a.parent.name+'-'+a.name+'.tar'); subprocess.run(['openssl','cms','-decrypt','-binary','-inform','DER','-inkey',key,'-in',a/'samples.tar.cms','-out',to],check=True,capture_output=True)
    with tarfile.open(to) as t:
        names=[n for n in t.getnames() if re.fullmatch(r'made/table/[^/]+\.tsv',n)]
        if len(names)!=1: raise SystemExit(f'{a}: tables {names}')
        return a.name.removeprefix('samples-held-back-').removeprefix('samples-'),int(a.parent.name),to,{r['sample']:r['sha256'] for r in B.rows(t.extractfile(names[0]).read().decode('utf-8'))}
def main(key,samples,untouched,task,out,files,*names):
    first=names==('--first',); trial=names==('--rehearsal',)
    if names and not first and not trial and names[0]!='--open': raise SystemExit(f'unknown: {names[0]}')
    what='held' if first else 'rehearsal3' if trial else 'open' if names else 'held3'; names=set(names[1:]) if what=='open' else None
    if what=='held3': frozen()
    word={'held3':'held-back-3','held':'held-back'}.get(what,what); glob={'held3':'held-back-3','held':'held-back-held'}.get(what,what); KINDS=[k for k in ALL if what!='rehearsal3' or (REPO/f'{P}-hashes-{word}-{k}.tsv').exists()]; out,files=pathlib.Path(out).resolve(),pathlib.Path(files).resolve(); out.mkdir(mode=0o700); files.mkdir(mode=0o700)
    tables={k:{r['sample']:r['sha256'] for r in B.table(f'hashes-{word}-{k}') if r['result']=='same' and (not names or r['sample'] in names)} for k in KINDS}; full={k:B.table(f'hashes-{word}-{k}') for k in KINDS}
    if not names and any(len(tables[k])!=len(full[k]) for k in KINDS): raise SystemExit('a held-back sample is not the same on both runners')
    no={(r['job'],r['sample']) for r in (B.table('left-out' if names else f'left-out-{word}') if names or (REPO/f'{P}-left-out-{word}.tsv').exists() else [])}; runs=sorted({int(p.parent.name[4:]) for p in (REPO/f'{P}-signed-tables').glob(f'run-*/{P}-hashes-{word}-*.tsv') if p.name in {f'{P}-hashes-{word}-{k}.tsv' for k in KINDS}},reverse=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp, cf.ProcessPoolExecutor(4) as pool:
        tmp=pathlib.Path(tmp); arch=[a for r in runs for k in KINDS for a in sorted(pathlib.Path(samples,str(r)).glob(f'samples-{glob}-{k}-*'))]
        jobs=[f.result() for f in [pool.submit(opened,a,key,tmp) for a in arch]]; jobs.sort(key=lambda j:(-j[1],j[0].endswith('backward'),j[0])); mine=collections.defaultdict(set); have={k:set() for k in KINDS}; from_run=collections.Counter()
        for job,run,tar,lines in jobs:                        # the latest run first: its records name only fields that the sample set (departure 6)
            k=job.split('-')[1]
            for s,h in lines.items():
                if s in tables[k] and s not in have[k] and (job,s) not in no and h==tables[k][s]: have[k].add(s); mine[tar,k].add(s); from_run[run,k]+=1
        for k in KINDS:
            if set(tables[k])-have[k]: raise SystemExit(f'{k}: not found {sorted(set(tables[k])-have[k])[:5]}')
        for (tar,k),ns in mine.items():
            got,_=B.take(tar,k,ns,tables[k],out/'held-back')
            lost=[(s,w) for s in ns for w in ('samples','exports','records') if not got[s][w] and not (w!='samples' and s.startswith('baseline-'))]
            if lost: raise SystemExit(f'{k}: missing {lost[:5]}')
    for k in KINDS:
        if (out/'held-back'/k/'samples').exists(): (files/k).mkdir(); shutil.move(out/'held-back'/k/'samples',files/k/'samples')
    for f in TEXTS: shutil.copy(REPO/f'{P}-{f}',out)
    shutil.copy(pathlib.Path(untouched,'untouched.json'),out); shutil.copy(task,out/'TASK.md'); (out/'ROLE').write_text('checker-expect\n'); fs=sorted(p for p in out.rglob('*') if p.is_file())
    sums={p:H(p) for p in fs}; rdt={h for t in tables.values() for h in t.values()}
    bad=[p.name for p in fs if p.suffix=='.rdt' or sums[p] in rdt or re.match(P+r'-(layout|decode|output|analyse|selftest|controls|derivation|check-differences|check-test|check\.py)',p.name)]
    if bad: raise SystemExit(f'not for this role: {bad[:5]}')
    (out/'SHA256SUMS').write_text(''.join(f'{h}  {p.relative_to(out)}\n' for p,h in sums.items()))
    print('from runs:',{f'{r} {k}':n for (r,k),n in sorted(from_run.items())}); print('samples:',{k:len(t) for k,t in tables.items()},'files in the bundle:',len(fs))
if __name__=='__main__': os.umask(0o077); main(*sys.argv[1:])
