# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
# relay.py <session folder> <repository with origin = the fork> <private key> <samples folder>
# Carries the planner's commits to the fork and brings back what their GitHub runs made. It adds and changes nothing.
# RELAY_BRANCH names another branch of this work, for a planner that must not see what is on the main one. RELAY_FILES is what the names of the planner's files, and its author name, begin with.
# in.git: the planner pushes its branch here. The relay only fetches from it, so nothing in it runs on this PC.
# out.git: the planner can only read it. Branch "output" gets one commit per pushed commit: <commit>/state.txt, and for each run its log, its steps and
# its artifacts. An artifact "view-*" is an encrypted tar that is opened and passed on; "public-*" is passed on as it is. "samples-*" stays encrypted and goes to the
# samples folder; the planner gets only its name, size and SHA-256. A view with a file that isn't text or a picture is held back whole, so no codeplug gets through.
import hashlib,io,json,os,pathlib,re,shutil,subprocess,sys,tarfile,tempfile,time,zipfile
BRANCH=os.environ.get('RELAY_BRANCH','evidence/anytone-rdt-d578uv'); FILES=os.environ.get('RELAY_FILES','anytone-rdt-d578uv'); REPO='Jamyn/RadioFoundry'
PATHS=re.compile(rf'({FILES}[A-Za-z0-9._-]*(/[A-Za-z0-9._ /-]+)?|\.github/workflows/{FILES}[a-z0-9-]*\.yml)')
KEPT=re.compile(r'anytone-rdt-d578uv-(sources|known-material|license)\.md|anytone-rdt-d578uv-cert\.pem|anytone-rdt-d578uv-container/.*')
TEXT={'.md','.txt','.csv','.tsv','.json','.ps1','.py','.sh','.yml','.pem',''}; VIEW={'.txt','.csv','.tsv','.json','.log','.md','.png'}
WORDS=re.compile(rb'PRIVATE KEY|/home/|C:\\Users\\(?!runneradmin)|sk-ant|ghp_|gho_|github_pat_|\bClaude\b|claude\.ai|Co-Authored-By',re.I)
ACTIONS={'actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1','actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9',
    'actions/download-artifact@9000827ccba6bdab643e8b6fd33ac0654aef8333','actions/attest-build-provenance@4d101475d8b20a2381f78447822ac1eab6504dd8'}
EXPRESSION=re.compile(r"(matrix|needs|steps|runner|env|strategy)\.[A-Za-z0-9_.-]+|github\.(sha|run_id|run_number|run_attempt|ref_name|job)|fromJSON\(needs\.[A-Za-z0-9_.-]+\)")
# a job may only see the commit that started it: other branches of this public repository can hold what the planner must not know
REACH=re.compile(rb'\bgit(\.exe)?[\'"]?[\s,]+[\'"]?(fetch|clone|pull|remote|ls-remote|archive|submodule)\b|github\.com|githubusercontent|ghcr\.io|\bgh(\.exe)?\s+(api|repo|run|release)\b|GITHUB_(SERVER_URL|API_URL|REPOSITORY)',re.I)     # a help, not a wall: the commits and logs are read too
SIZE=30_000_000
def strings(x):
    if isinstance(x,dict):
        for k,v in x.items(): yield from strings(k); yield from strings(v)
    elif isinstance(x,list):
        for v in x: yield from strings(v)
    elif isinstance(x,str): yield x
    elif not (x is None or isinstance(x,(bool,int,float))): raise ValueError('type')
def loader():
    """reads plain values as GitHub does (YAML 1.2): only true and false are booleans, so on, yes and no stay text, and there are no dates"""
    import yaml
    class L(yaml.SafeLoader): pass
    L.yaml_implicit_resolvers={}
    for tag,rx,first in (('bool',r'true|True|TRUE|false|False|FALSE','tTfF'),('null',r'~|null|Null|NULL|','~nN'),('int',r'[-+]?[0-9]+|0o[0-7]+|0x[0-9a-fA-F]+','-+0123456789'),('float',r'[-+]?(\.[0-9]+|[0-9]+(\.[0-9]*)?)([eE][-+]?[0-9]+)?','-+0123456789.')):
        L.add_implicit_resolver('tag:yaml.org,2002:'+tag,re.compile(f'^(?:{rx})$'),list(first)+([''] if tag=='null' else []))
    return L
def simple(text):
    """only plain YAML: no tags, anchors, aliases, second documents or keys given twice, which GitHub could read in another way"""
    import yaml
    def walk(n):
        if isinstance(n,yaml.MappingNode):
            k=[a.value for a,_ in n.value]
            if any(not isinstance(a,yaml.ScalarNode) or a.tag!='tag:yaml.org,2002:str' for a,_ in n.value) or len(k)!=len(set(k)) or '<<' in k: return False
            return all(walk(b) for _,b in n.value)
        return all(map(walk,n.value)) if isinstance(n,yaml.SequenceNode) else True
    for e in yaml.parse(text):
        if isinstance(e,yaml.AliasEvent) or getattr(e,'anchor',None) or getattr(e,'tag',None): return False
    return walk(yaml.compose(text,Loader=loader()))
def plain(name,d):
    """why a file isn't the text or picture that its name says, or None. Exports may be in any code page, so only control bytes are refused"""
    if len(d)>SIZE: return f'{name} is over {SIZE} bytes'
    if not name.lower().endswith('.png'): return f'{name} is not text' if re.search(rb'[\x00-\x08\x0b\x0e-\x1f\x7f]',d) else None
    if not d.startswith(b'\x89PNG\r\n\x1a\n'): return f'{name} is not a picture'
    i=8
    while i+12<=len(d):
        n=int.from_bytes(d[i:i+4],'big'); kind=d[i+4:i+8]; i+=n+12
        if kind not in (b'IHDR',b'PLTE',b'IDAT',b'IEND',b'sRGB',b'gAMA',b'pHYs',b'tRNS'): return f'{name} holds more than a picture'
        if kind==b'IEND': break
    return None if i==len(d) and kind==b'IEND' and n==0 else f'{name} holds more than a picture'
def git(*a,cwd=None,**k): return subprocess.run(['git','-c','core.hooksPath=/dev/null',*a],cwd=cwd,check=True,capture_output=True,**k).stdout
def workflow(text):
    """why a workflow isn't allowed, or None"""
    import yaml
    if re.search('secrets',text,re.I): return 'secrets'
    try:
        if not simple(text): return 'only plain YAML: no tags, anchors, aliases or keys given twice'
        w=yaml.load(text,Loader=loader()); list(strings(w))
    except (yaml.YAMLError,ValueError,AttributeError): return 'not plain YAML'
    if not isinstance(w,dict): return 'not a workflow'
    on=w.get('on')
    if not isinstance(on,dict) or set(on)!={'push'} or (on['push'] or {}).get('branches')!=[BRANCH] or not on['push'].get('paths'): return f'it must start only on push, to {BRANCH}, with a list of paths'
    for x in strings(w):                     # the parsed text, so that no escape hides anything
        if re.search(r'secrets|github\s*\.\s*token|github\s*\[|GITHUB_TOKEN|toJSON',x,re.I): return 'secrets or the token'
        if REACH.search(x.encode()): return 'must not reach for a repository'
        for e in re.findall(r'\$\{\{(.*?)\}\}',x,re.S):
            if not EXPRESSION.fullmatch(e.strip()): return f'expression {e.strip()[:60]}'
        if x.count('${{')!=len(re.findall(r'\$\{\{.*?\}\}',x,re.S)): return 'an open expression'
    if w.get('permissions')!={'contents':'read'}: return 'top permissions must be contents: read'
    for n,j in (w.get('jobs') or {}).items():
        if any(k!='contents' and k not in('id-token','attestations') or (k=='contents' and v!='read') for k,v in (j.get('permissions') or {}).items()): return f'permissions of {n}'
        if j.get('runs-on') not in ('windows-2025','ubuntu-24.04'): return f'runs-on of {n}'
        if type(j.get('timeout-minutes')) is not int or not 0<j['timeout-minutes']<=360: return f'{n} has no timeout-minutes from 1 to 360'
        for s in j.get('steps') or [{'uses':'none'}]:
            u=s.get('uses')
            if u and u not in ACTIONS: return f'action {u}'
            if u and u.startswith('actions/checkout@') and s.get('with'): return 'checkout takes the commit that started the run, without options'
        if 'uses' in j: return f'{n} calls another workflow'
    return None
def refuse(repo,old,new):
    """why the commits old..new aren't carried, or None"""
    if subprocess.run(['git','merge-base','--is-ancestor',old,new],cwd=repo).returncode: return 'history was changed: only add commits'
    for c in git('rev-list','--reverse',f'{old}..{new}',cwd=repo).decode().split():
        who=git('show','-s','--format=%an <%ae>%n%cn <%ce>%n%B',c,cwd=repo)
        if WORDS.search(who): return f'{c[:12]}: words in the message'
        if set(who.decode().split('\n')[:2])!={f'{FILES} planner <planner@example.invalid>'}: return f'{c[:12]}: author'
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
            if not p.endswith('.md') and REACH.search(d): return f'{p}: must not reach for a repository'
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
            why=plain(m.name,d)
            if why: return why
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
    def artifacts(s,i):
        """all of a run's artifacts: GitHub lists at most 100 on a page"""
        found={}; page=0
        while True:
            page+=1; r=json.loads(s.gh('api',f'repos/{REPO}/actions/runs/{i}/artifacts?per_page=100&page={page}'))
            found.update((a['id'],a) for a in r['artifacts'])
            if not r['artifacts'] or len(found)>=r['total_count']: break
        if len(found)!=r['total_count']: raise ValueError(f"{len(found)} of {r['total_count']} artifacts listed")
        return list(found.values())
    def due(s,last,new):
        """after a restart, a commit that is on GitHub already but whose output wasn't brought back comes first"""
        there=git('ls-remote','origin',f'refs/heads/{BRANCH}',cwd=s.repo).decode().split()[0]
        if there in (last,new): return new
        between=git('rev-list',f'{last}..{new}',cwd=s.repo).decode().split()
        return there if there in between else new
    def collect(s,sha,run,d):
        i=str(run['databaseId']); d=d/i; d.mkdir(parents=True)
        j=json.loads(s.gh('run','view',i,'-R',REPO,'--json','jobs,conclusion,url,startedAt,updatedAt')); lines=[f"{run['workflowName']}: {j['conclusion']}",j['url'],f"{j['startedAt']} to {j['updatedAt']}"]
        for x in j['jobs']: lines+=[f"{x['name']}: {x['conclusion']}"]+[f"  {t['name']}: {t['conclusion']}" for t in x['steps']]
        (d/'steps.txt').write_text('\n'.join(lines)+'\n')
        try: (d/'log.txt').write_bytes(s.gh('run','view',i,'-R',REPO,'--log'))
        except subprocess.CalledProcessError as e: (d/'log.txt').write_text('no log\n')
        notes=[]
        for a in s.artifacts(i):
            n=a['name']; to=d/n
            if a['expired'] or not re.fullmatch(r'(view|public|samples)-[A-Za-z0-9._-]+',n): notes.append(f'{n}: not carried, the name must start with view-, public- or samples-'); continue
            whole=s.gh('api',f"repos/{REPO}/actions/artifacts/{a['id']}/zip")
            if a.get('digest') and a['digest']!='sha256:'+hashlib.sha256(whole).hexdigest(): raise ValueError(f'{n}: not what GitHub has')
            z=zipfile.ZipFile(io.BytesIO(whole))
            for f in z.infolist():
                b=z.read(f); base=pathlib.PurePosixPath(f.filename).name
                h=hashlib.sha256(b).hexdigest()
                if n.startswith('samples-'):
                    k=pathlib.Path(s.samples,i,n); k.mkdir(parents=True,exist_ok=True); (k/base).write_bytes(b); notes.append(f'{n}/{base}: kept, {len(b)} bytes, SHA-256 {h}')
                elif n.startswith('view-'):
                    to.mkdir(exist_ok=True); why=view(b,s.key,to); notes.append(f'{n}/{base}: '+(f'held back, {why}' if why else f'passed on, SHA-256 {h}'))
                elif f.is_dir(): pass
                elif pathlib.PurePosixPath(base).suffix.lower() in VIEW and not base.lower().endswith('.png'): 
                    p=(to/f.filename).resolve(); why='path' if not p.is_relative_to(to.resolve()) else plain(base,b)
                    if not why: p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(b)
                    notes.append(f'{n}/{f.filename}: '+(f'held back, {why}' if why else f'passed on, SHA-256 {h}'))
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
        if os.path.isdir(s.out+'/.git') and state.exists(): git('reset','-q','--hard',cwd=s.out); git('clean','-qfdx',cwd=s.out)
        last=state.read_text().strip() if state.exists() else git('rev-parse','HEAD',cwd=s.repo).decode().strip()
        while True:
            try:
                git('fetch','-q','--no-tags',s.s+'/in.git',f'+refs/heads/{BRANCH}:refs/relay/in',cwd=s.repo); new=git('rev-parse','refs/relay/in',cwd=s.repo).decode().strip()
                if new not in (last,refused):
                    new=s.due(last,new); ok=s.carry(last,new); print(time.strftime('%FT%T'),new[:12],'carried' if ok else 'not carried',flush=True)
                    if ok: last=new; state.write_text(last)
                    else: refused=new
            except (subprocess.CalledProcessError,OSError,ValueError,KeyError) as e:
                print(time.strftime('%FT%T'),'error',type(e).__name__,(getattr(e,'stderr',b'') or b'')[-300:],e if not isinstance(e,subprocess.CalledProcessError) else e.cmd[:6],flush=True)
                subprocess.run(['git','reset','-q','--hard'],cwd=s.out); subprocess.run(['git','clean','-qfdx'],cwd=s.out); time.sleep(50)
            time.sleep(10)
if not re.fullmatch(r'evidence/anytone-rdt(-[a-z0-9]+)+',BRANCH) or not re.fullmatch(r'anytone-rdt(-[a-z0-9]+)+',FILES): sys.exit('not a branch or names of this work')
if __name__=='__main__': os.umask(0o077); Relay(*sys.argv[1:5]).loop()
