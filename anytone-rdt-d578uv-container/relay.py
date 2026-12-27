# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# relay.py <session folder> <repository with origin = the fork> <private key> <samples folder>
# Carries the planner's commits to the fork and brings back what their GitHub runs made. It adds and changes nothing.
# in.git: the planner pushes its branch here. The relay only fetches from it, so nothing in it runs on this PC.
# out.git: the planner can only read it. Branch "output" gets one commit per pushed commit: <commit>/state.txt, and for each run its log, its steps and
# its artifacts. An artifact "view-*" is an encrypted tar that is opened and passed on; "public-*" is passed on as it is. "samples-*" stays encrypted and goes to the
# samples folder; the planner gets only its name, size and SHA-256. A view with a file that isn't text or a picture is held back whole, so no codeplug gets through.
import io,json,os,pathlib,re,shutil,subprocess,sys,tarfile,tempfile,time,zipfile
BRANCH='evidence/anytone-rdt-d578uv'; REPO='Jamyn/RadioFoundry'
PATHS=re.compile(r'(anytone-rdt-d578uv[A-Za-z0-9._-]*(/[A-Za-z0-9._ /-]+)?|\.github/workflows/anytone-rdt-d578uv[a-z0-9-]*\.yml)')
KEPT=re.compile(r'anytone-rdt-d578uv-(sources|known-material|license)\.md|anytone-rdt-d578uv-cert\.pem|anytone-rdt-d578uv-container/.*')
TEXT={'.md','.txt','.csv','.tsv','.json','.ps1','.py','.sh','.yml','.pem',''}; VIEW={'.txt','.csv','.tsv','.json','.log','.md','.png'}
WORDS=re.compile(rb'PRIVATE KEY|/home/|C:\\Users\\(?!runneradmin)|sk-ant|ghp_|gho_|github_pat_|\bClaude\b|claude\.ai|Co-Authored-By',re.I)
def git(*a,cwd=None,**k): return subprocess.run(['git','-c','core.hooksPath=/dev/null',*a],cwd=cwd,check=True,capture_output=True,**k).stdout
def workflow(text):
    """why a workflow isn't allowed, or None"""
    import yaml
    try: w=yaml.safe_load(text)
    except yaml.YAMLError: return 'not YAML'
    if not isinstance(w,dict): return 'not a workflow'
    on=w.get('on',w.get(True))
    if not isinstance(on,dict) or set(on)!={'push'} or (on['push'] or {}).get('branches')!=[BRANCH] or not on['push'].get('paths'): return f'it must start only on push, to {BRANCH}, with a list of paths'
    if 'secrets' in text: return 'secrets'
    if w.get('permissions')!={'contents':'read'}: return 'top permissions must be contents: read'
    for n,j in (w.get('jobs') or {}).items():
        if any(k!='contents' and k not in('id-token','attestations') or (k=='contents' and v!='read') for k,v in (j.get('permissions') or {}).items()): return f'permissions of {n}'
        if j.get('runs-on') not in ('windows-2025','ubuntu-24.04'): return f'runs-on of {n}'
        if 'timeout-minutes' not in j: return f'{n} has no timeout-minutes'
        for s in j.get('steps') or [{'uses':'none'}]:
            u=s.get('uses')
            if u and not re.fullmatch(r'actions/[a-z-]+@[0-9a-f]{40}|\./\.github/.*',u): return f'action {u}'
    return None
def refuse(repo,old,new):
    """why the commits old..new aren't carried, or None"""
    if subprocess.run(['git','merge-base','--is-ancestor',old,new],cwd=repo).returncode: return 'history was changed: only add commits'
    for c in git('rev-list','--reverse',f'{old}..{new}',cwd=repo).decode().split():
        who=git('show','-s','--format=%an <%ae>%n%cn <%ce>%n%B',c,cwd=repo)
        if WORDS.search(who): return f'{c[:12]}: words in the message'
        if set(who.decode().split('\n')[:2])!={'anytone-rdt-d578uv planner <planner@example.invalid>'}: return f'{c[:12]}: author'
        if len(git('show','-s','--format=%P',c,cwd=repo).split())!=1: return f'{c[:12]}: merge'
        for l in git('diff-tree','-r','--no-commit-id','--no-renames','-z','--raw',c,cwd=repo).decode().split('\0:'):
            if not l: continue
            meta,p=l.strip('\0').split('\0')[:2]; mode,blob,how=meta.lstrip(':').split()[1],meta.split()[3],meta.split()[4]
            if not PATHS.fullmatch(p) or '..' in p: return f'{p}: outside the names of this work'
            if KEPT.fullmatch(p): return f'{p}: not the planner\'s file'
            if how=='D': continue
            if mode not in ('100644','100755'): return f'{p}: not a plain file'
            if pathlib.Path(p).suffix.lower() not in TEXT: return f'{p}: only text files'
            d=git('cat-file','blob',blob,cwd=repo)
            if len(d)>5_000_000: return f'{p}: over 5 MB'
            if b'\0' in d: return f'{p}: not text'
            if WORDS.search(d): return f'{p}: words that must not be public'
            if p.startswith('.github/'):
                why=workflow(d.decode())
                if why: return f'{p}: {why}'
    return None
def view(data,key,to):
    """opens one encrypted view into the folder to; returns the reason when it is held back"""
    r=subprocess.run(['openssl','cms','-decrypt','-binary','-inform','DER','-inkey',key],input=data,capture_output=True)
    if r.returncode: return 'could not be decrypted'
    with tarfile.open(fileobj=io.BytesIO(r.stdout)) as t:
        files=[m for m in t if not m.isdir()]
        for m in files:
            if not m.isfile() or pathlib.PurePosixPath(m.name).suffix.lower() not in VIEW: return f'holds {m.name}: only text and pictures are passed on'
        for m in files:
            d=t.extractfile(m).read()
            if m.name.lower().endswith('.png')!=d.startswith(b'\x89PNG\r\n'): return f'{m.name} is not what its name says'
        t.extractall(to,filter='data')
    return None
class Relay:
    def __init__(s,session,repo,key,samples): s.s,s.repo,s.key,s.samples=map(os.path.abspath,(session,repo,key,samples)); s.out=s.s+'/relay-out'
    def setup(s):
        if not os.path.isdir(s.s+'/in.git'):
            git('init','-q','--bare','-b',BRANCH,s.s+'/in.git'); git('push','-q',s.s+'/in.git',f'HEAD:refs/heads/{BRANCH}',cwd=s.repo)
            git('init','-q','--bare','-b','output',s.s+'/out.git'); git('clone','-q',s.s+'/out.git',s.out)
            for k,v in {'user.name':'relay','user.email':'relay@example.invalid','commit.gpgsign':'false'}.items(): git('config',k,v,cwd=s.out)
    def give(s,sha):
        git('add','-A','-f',cwd=s.out); git('commit','-q','-m',f'output of {sha}',cwd=s.out); git('push','-q','origin','HEAD:output',cwd=s.out)
    def gh(s,*a,**k): return subprocess.run(['gh',*a],check=True,capture_output=True,**k).stdout
    def runs(s,sha): return json.loads(s.gh('run','list','-R',REPO,'-c',sha,'--json','databaseId,workflowName,status,conclusion'))
    def collect(s,sha,run,d):
        i=str(run['databaseId']); d=d/i; d.mkdir(parents=True)
        j=json.loads(s.gh('run','view',i,'-R',REPO,'--json','jobs,conclusion,url,startedAt,updatedAt')); lines=[f"{run['workflowName']}: {j['conclusion']}",j['url'],f"{j['startedAt']} to {j['updatedAt']}"]
        for x in j['jobs']: lines+=[f"{x['name']}: {x['conclusion']}"]+[f"  {t['name']}: {t['conclusion']}" for t in x['steps']]
        (d/'steps.txt').write_text('\n'.join(lines)+'\n')
        try: (d/'log.txt').write_bytes(s.gh('run','view',i,'-R',REPO,'--log'))
        except subprocess.CalledProcessError as e: (d/'log.txt').write_text('no log\n')
        notes=[]
        for a in json.loads(s.gh('api',f'repos/{REPO}/actions/runs/{i}/artifacts?per_page=100'))['artifacts']:
            n=a['name']; to=d/n
            if a['expired'] or not re.fullmatch(r'(view|public|samples)-[A-Za-z0-9._-]+',n): notes.append(f'{n}: not carried, the name must start with view-, public- or samples-'); continue
            z=zipfile.ZipFile(io.BytesIO(s.gh('api',f"repos/{REPO}/actions/artifacts/{a['id']}/zip")))
            for f in z.infolist():
                b=z.read(f); base=pathlib.PurePosixPath(f.filename).name
                import hashlib; h=hashlib.sha256(b).hexdigest()
                if n.startswith('samples-'):
                    k=pathlib.Path(s.samples,i,n); k.mkdir(parents=True,exist_ok=True); (k/base).write_bytes(b); notes.append(f'{n}/{base}: kept, {len(b)} bytes, SHA-256 {h}')
                elif n.startswith('view-'):
                    to.mkdir(exist_ok=True); why=view(b,s.key,to); notes.append(f'{n}/{base}: '+(f'held back, {why}' if why else f'passed on, SHA-256 {h}'))
                elif f.is_dir(): pass
                elif pathlib.PurePosixPath(base).suffix.lower() in VIEW and not base.lower().endswith('.png'): p=to/f.filename; assert '..' not in f.filename; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(b); notes.append(f'{n}/{f.filename}: passed on, SHA-256 {h}')
                else: notes.append(f'{n}/{f.filename}: held back, only text is allowed in a public artifact')
        (d/'artifacts.txt').write_text('\n'.join(notes or ['none'])+'\n')
    def carry(s,old,new):
        d=pathlib.Path(s.out,new[:12]); d.mkdir()
        why=refuse(s.repo,old,new)
        if why: (d/'state.txt').write_text(f'not carried: {why}\n'); s.give(new[:12]); return False
        git('push','-q','origin',f'{new}:refs/heads/{BRANCH}',cwd=s.repo)
        t=time.time(); r=[]
        while time.time()-t<45 and not r: time.sleep(5); r=s.runs(new)
        while r and any(x['status']!='completed' for x in r): time.sleep(10); r=s.runs(new)
        for x in r: s.collect(new,x,d)
        (d/'state.txt').write_text(f'carried, {len(r)} runs\n'); s.give(new[:12]); return True
    def loop(s):
        s.setup(); state=pathlib.Path(s.s,'relay-last'); refused=None
        last=state.read_text().strip() if state.exists() else git('rev-parse','HEAD',cwd=s.repo).decode().strip()
        while True:
            try:
                git('fetch','-q','--no-tags',s.s+'/in.git',f'+refs/heads/{BRANCH}:refs/relay/in',cwd=s.repo); new=git('rev-parse','refs/relay/in',cwd=s.repo).decode().strip()
                if new not in (last,refused):
                    ok=s.carry(last,new); print(time.strftime('%FT%T'),new[:12],'carried' if ok else 'not carried',flush=True)
                    if ok: last=new; state.write_text(last)
                    else: refused=new
            except (subprocess.CalledProcessError,OSError,ValueError,KeyError) as e:
                print(time.strftime('%FT%T'),'error',type(e).__name__,(getattr(e,'stderr',b'') or b'')[-300:],e if not isinstance(e,subprocess.CalledProcessError) else e.cmd[:6],flush=True)
                subprocess.run(['git','reset','-q','--hard'],cwd=s.out); subprocess.run(['git','clean','-qfdx'],cwd=s.out); time.sleep(50)
            time.sleep(10)
if __name__=='__main__': os.umask(0o077); Relay(*sys.argv[1:5]).loop()
