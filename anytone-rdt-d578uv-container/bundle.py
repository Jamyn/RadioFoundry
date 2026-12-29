#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# bundle.py <key.pem> <samples folder> <documents folder> <TASK.md> <new folder>: puts together what the derivation gets: the open samples, the documents, and the texts and tables below.
# <samples folder>/<run>/<archive>/samples.tar.cms are the encrypted archives. A file is taken only if the table on the branch says "same" for it and it has that SHA-256, and never from a job
# that is in the list of files that don't count. Every line of the tables has to be found. Nothing about held-back samples goes in, and no script.
import collections,concurrent.futures as cf,csv,hashlib,io,os,pathlib,re,shutil,subprocess,sys,tarfile,tempfile
P='anytone-rdt-d578uv'; REPO=pathlib.Path(__file__).resolve().parent.parent; TEXTS=['plan.md','sources.md','survey.md','survey-notes.md','bundle-notes.md','deviations.md']
SETS={'main':('main',''),'second':('second',''),'control':('control',''),'main_second':('opened-by-second','second-'),'main_control':('opened-by-control','control-')}
def rows(text): r=list(csv.reader(io.StringIO(text,newline=''),delimiter='\t',quoting=csv.QUOTE_NONE)); return [dict(zip(r[0],x)) for x in r[1:]]
def table(name): return rows((REPO/f'{P}-{name}.tsv').read_text(encoding='utf-8'))
def opened(a,key,tmp):
    """decrypts one archive; gives its job, order, the path of its tar and the lines of its table"""
    to=tmp/(a.parent.name+'-'+a.name+'.tar'); subprocess.run(['openssl','cms','-decrypt','-binary','-inform','DER','-inkey',key,'-in',a/'samples.tar.cms','-out',to],check=True,capture_output=True)
    with tarfile.open(to) as t: return a.name.removeprefix('samples-'),int(a.parent.name),to,rows(t.extractfile('made/table/open.tsv').read().decode('utf-8'))
def place(kind,then,n):
    """(folder, sample) of a file in an archive, or None if it isn't for the bundle"""
    m=re.fullmatch(r'made/(samples|opened)/([^/]+)\.rdt',n)
    if m: return ('samples',m[2]) if m[1]==('opened' if then else 'samples') else None
    m=re.fullmatch(r'made/exports/([^/]+)/[^/]+',n)
    if m: return ('exports',m[1])
    m=re.fullmatch(r'made/records/([^/]+)\.json',n)
    if m: return ('records',m[1])
    m=re.fullmatch(r'made/pictures/([^/]+)\.(png|txt)',n)
    if m: return ('pictures',m[1])
def take(tar,kind,names,want,out):
    """copies the files of these samples; gives what was found, by sample"""
    folder,then=SETS[kind]; got=collections.defaultdict(collections.Counter); left=collections.Counter()
    with tarfile.open(tar) as t:
        for m in t:
            if not m.isfile(): continue
            q=place(kind,then,m.name)
            if not q: continue
            what,s=q
            if what=='pictures':
                full=s; s=next((full[:i] for i in range(len(full),0,-1) if full[:i] in want and (i==len(full) or re.fullmatch(r'-(entered-|table-|friends|stopped-)?.*',full[i:]))),None)
                if s is None: left[(kind,re.sub(r'\d+','N',full))]+=1; continue
            if then and (what in ('records','pictures') or not s.startswith(then)): continue
            if s not in names: continue
            d=t.extractfile(m).read()
            if what=='samples' and hashlib.sha256(d).hexdigest()!=want[s]: raise SystemExit(f'{tar.name}: {s} is another file')
            to=out/folder/what/(f'{s}/{pathlib.PurePosixPath(m.name).name}' if what=='exports' else pathlib.PurePosixPath(m.name).name); to.parent.mkdir(parents=True,exist_ok=True)
            with open(to,'xb') as f: f.write(d)
            got[s][what]+=1
    return got,left
def main(key,samples,documents,task,out):
    out=pathlib.Path(out).resolve(); out.mkdir(mode=0o700); no={(r['job'],r['sample']) for r in table('left-out')}; tables={k:{r['sample']:r for r in table(f'hashes-open-{k}')} for k in SETS}
    bad=[(k,s) for k,t in tables.items() for s,r in t.items() if r['result']!='same']
    if bad: raise SystemExit(f'not the same on both runners: {bad[:5]}')
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp, cf.ProcessPoolExecutor(4) as pool:
        tmp=pathlib.Path(tmp); runs={r['run'] for t in tables.values() for x in t.values() for r in [{'run':y} for y in x['run'].split('/')]}
        jobs=[f.result() for f in [pool.submit(opened,a,key,tmp) for r in sorted(runs) for a in sorted(pathlib.Path(samples,r).glob('samples-open-*'))]]
        jobs.sort(key=lambda j:(j[1],j[0].endswith('backward'),j[0])); mine={}; have=collections.defaultdict(set); skipped=0
        for job,run,tar,lines in jobs:
            kind=job.split('-')[1]; then=SETS[kind][1]
            for r in lines:
                s=r['sample']; q=tables[kind].get(s)
                if (job,s) in no: skipped+=1; continue
                if r['sha256']=='failed' or not q or str(run) not in q['run'].split('/'): continue
                if r['sha256']!=q['sha256']: raise SystemExit(f'{job} in run {run}: {s} differs from the table')
                if then and not s.startswith(then+'opened-'): continue
                if s in have[kind]: continue
                have[kind].add(s); mine.setdefault((tar,kind),set()).add(then+s.removeprefix(then+'opened-') if then else s)
        for k,t in tables.items():
            miss=[s for s in t if s not in have[k] and (not SETS[k][1] or s.startswith(SETS[k][1]+'opened-'))]
            if miss: raise SystemExit(f'{k}: {len(miss)} samples not found, {miss[:5]}')
        want={k:{(SETS[k][1]+s.removeprefix(SETS[k][1]+'opened-') if SETS[k][1] else s):r['sha256'] for s,r in t.items() if not SETS[k][1] or s.startswith(SETS[k][1]+'opened-')} for k,t in tables.items()}
        work=[(k,names,pool.submit(take,tar,k,names,want[k],out)) for (tar,k),names in mine.items()]; left=collections.Counter()
        for k,names,f in work:
            got,l=f.result(); left+=l; need=('samples','exports') if SETS[k][1] else ('samples','exports','records')
            lost=[(s,w) for s in names for w in need if not got[s][w] and not (w!='samples' and s.startswith(SETS[k][1]+'baseline-'))]
            if lost: raise SystemExit(f'{k}: missing {lost[:5]}')
    shutil.copytree(documents,out/'documents'); shutil.copy(task,out/'TASK.md'); (out/'ROLE').write_text('derivation\n')
    for f in TEXTS+[f'hashes-open-{k}.tsv' for k in SETS]: shutil.copy(REPO/f'{P}-{f}',out)
    if (REPO/f'{P}-check-differences.md').exists(): shutil.copy(REPO/f'{P}-check-differences.md',out)      # what the author of the check found in open samples (departure 14)
    files=sorted(p for p in out.rglob('*') if p.is_file()); held={r['sha256'] for k in ('main','second','control') for r in table(f'hashes-held-back-{k}') if not r['sample'].startswith('baseline-')}
    with cf.ThreadPoolExecutor(4) as pool: sums=list(pool.map(lambda p:hashlib.sha256(p.read_bytes()).hexdigest(),files))
    if held&set(sums): raise SystemExit('a held-back sample is in the bundle')
    (out/'SHA256SUMS').write_text(''.join(f'{h}  {p.relative_to(out)}\n' for h,p in zip(sums,files)))
    for k in SETS: print(SETS[k][0],{d.name:sum(1 for _ in d.iterdir()) for d in sorted((out/SETS[k][0]).iterdir())})
    print('files that do not count, skipped:',skipped,'files:',len(files),'pictures of no sample in main, second, control:',{f'{k} {n}':c for (k,n),c in sorted(left.items()) if not SETS[k][1]})
if __name__=='__main__': os.umask(0o077); main(*sys.argv[1:6])
