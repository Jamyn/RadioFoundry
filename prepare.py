# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# prepare.py <run folder> <private key> <guide PDF> <out>: the preparer of PLAN.md section 3.
# Decrypts the samples, stops unless GitHub's signature and every hash fit, and writes <out>/open and <out>/held-back.
# It prints counts and names only, never what a file holds.
import csv,hashlib,io,os,re,shutil,subprocess,sys,tempfile,zipfile
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); REPO='Jamyn/RadioFoundry'
HELD={'F','H6'}; OPEN={'A','C','D','E','G','H',*(f'B-{m}' for m in 'DAFM'),*(f'D5-{p}' for p in '123'),*(f'E5-{v}-{m}' for v in 'AB' for m in ('A1','A2','A3','D','F','M'))}
GUIDE='47d9235ed7e8246754f77f4c69a16740d3f8788bfde218bbbdbaac3cab40b408'
TABLES=('manifest','results','provenance'); HELD_NAME=re.compile(r'(?<![\w-])(F[123]-\d\d|H6-\d\d)(?!\d)')
sha=lambda b:hashlib.sha256(b).hexdigest()
def table(b): return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'),newline='')))
def split(hashes):
    """rows of the signed hashes.csv -> {group: {file: sha256}}; every group of the plan must be there, and no other"""
    out={}
    for r in hashes:
        g=out.setdefault(r['Group'],{}); f=r['File']
        if f in g: raise ValueError(f'{r["Group"]}: {f} is listed twice')
        if f.startswith('/') or '..' in f.split('/') or '\\' in f: raise ValueError(f'{r["Group"]}: bad name {f}')
        g[f]=r['SHA-256'].lower()
    if set(out)!=HELD|OPEN: raise ValueError(f'groups differ from the plan: {sorted(set(out)^(HELD|OPEN))}')
    return out
def take(group,listed,blob):
    """the zip of one group -> {file: bytes}; every listed file must be there with its hash, and no file of the CPS may be unlisted"""
    z=zipfile.ZipFile(io.BytesIO(blob)); names={}
    for i in z.infolist():
        n=i.filename.replace('\\','/')
        if n.endswith('/'): continue
        if n in names: raise ValueError(f'{group}: {n} is in the archive twice')
        names[n]=i
    where=lambda f:f if f.endswith('.g77') else 'csv/'+f
    ours={n for n in names if n.endswith('.g77') or (n.startswith('csv/') and n.count('/')==2 and not n.startswith('csv/in-'))}
    extra=ours-{where(f) for f in listed}
    if extra: raise ValueError(f'{group}: not in the signed list: {sorted(extra)[:5]}')
    out={}
    for f,h in listed.items():
        if where(f) not in names: raise ValueError(f'{group}: {f} is missing')
        out[f]=z.read(names[where(f)])
        if sha(out[f])!=h: raise ValueError(f'{group}: {f} has a different hash')
    return out,{t:z.read(names[t+'.csv']) for t in (*TABLES,'windows') if t+'.csv' in names}
def leaks(files):
    """names of held-back samples in the open bundle; PLAN.md is public and may mention them"""
    return [n for n,b in files.items() if n!='PLAN.md' and (HELD_NAME.search(n) or (not n.endswith(('.g77','.pdf')) and HELD_NAME.search(b.decode('utf-8-sig'))))]
def write(root,files):
    for n,b in files.items():
        p=os.path.join(root,n); os.makedirs(os.path.dirname(p),exist_ok=True)
        with open(p,'xb') as f: f.write(b)
    lst=''.join(f'{sha(b)}  {n}\n' for n,b in sorted(files.items())).encode()
    with open(os.path.join(root,'SHA256SUMS'),'xb') as f: f.write(lst)
    return sha(lst)
def git(*a): return subprocess.run(['git','-C',HERE,*a],check=True,capture_output=True).stdout
def main(run,key,guide,out):
    if os.path.exists(out): sys.exit(f'{out} exists already')
    parent=os.path.dirname(os.path.abspath(out))
    if subprocess.run(['git','-C',parent,'rev-parse','--show-toplevel'],capture_output=True).returncode==0: sys.exit('the samples must stay out of git: choose another folder')
    data={t:open(f'{run}/attested/{t}.csv','rb').read() for t in ('hashes',*TABLES)}
    commits={r['Commit'] for r in table(data['provenance'])}
    if len(commits)!=1: sys.exit(f'more than one commit: {commits}')
    commit=commits.pop()
    def signed(t):
        subprocess.run(['gh','attestation','verify',f'{run}/attested/{t}.csv','-R',REPO,'--bundle',f'{run}/attestation.jsonl','--source-digest',commit,'--signer-workflow',f'{REPO}/.github/workflows/samples.yml'],check=True,capture_output=True)
    def group(g):
        blob=subprocess.run(['openssl','cms','-decrypt','-binary','-inform','DER','-in',f'{run}/encrypted-{g}/{g}.zip.cms','-inkey',key],check=True,capture_output=True).stdout
        return take(g,listed[g],blob)
    listed=split(table(data['hashes'])); pdf=open(guide,'rb').read()
    if sha(pdf)!=GUIDE: sys.exit("the guide isn't the one in PLAN.md")
    with ThreadPoolExecutor(8) as ex: list(ex.map(signed,('hashes',*TABLES))); got=dict(zip(listed,ex.map(group,listed)))
    print(f'signature by GitHub for commit {commit}, 4 tables; {len(listed)} groups, {sum(map(len,listed.values()))} files, every hash fits')
    plan=git('show','plan-locked:PLAN.md')
    opened={'PLAN.md':plan,'guide.pdf':pdf,'NOTES.md':open(f'{HERE}/bundle-notes.md','rb').read(),**{t+'.csv':data[t] for t in TABLES}}
    for t in TABLES:
        if HELD&{r['Group'] for r in table(data[t])}: sys.exit(f'{t}.csv has rows of a held-back group')
    held={'PLAN.md':plan}
    for g,(files,tables) in got.items():
        into=held if g in HELD else opened
        into.update({f'{g}/{f}':b for f,b in files.items()})
        if g in HELD: into.update({f'{g}/{t}.csv':b for t,b in tables.items()})     # these tables are in the encrypted archive only
    bad=leaks(opened)
    if bad: sys.exit(f'held-back samples named in the open bundle: {bad[:5]}')
    tmp=tempfile.mkdtemp(prefix='.prepare-',dir=parent)         # 0700, and nothing is left behind after a failure
    try:
        for n,files in (('open',opened),('held-back',held)): print(f'{n}: {len(files)} files, {sum(f.endswith(".g77") for f in files)} .g77, SHA256SUMS {write(f"{tmp}/{n}",files)}')
        os.rename(tmp,out)
    except BaseException: shutil.rmtree(tmp,ignore_errors=True); raise
if __name__=='__main__': main(*sys.argv[1:])
