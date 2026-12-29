# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
import io,os,pathlib,subprocess,tarfile,tempfile,unittest
import relay
WHO=['-c','user.name=anytone-rdt-d578uv planner','-c','user.email=planner@example.invalid','-c','commit.gpgsign=false']
GOOD='''on:
  push:
    branches: [evidence/anytone-rdt-d578uv]
    paths: [anytone-rdt-d578uv-x.ps1]
permissions:
  contents: read
jobs:
  a:
    runs-on: windows-2025
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
      - run: echo ${{ matrix.group }} ${{ github.sha }}
'''.replace('evidence/anytone-rdt-d578uv',relay.BRANCH)
PNG=b'\x89PNG\r\n\x1a\n'+b'\0\0\0\1IHDR1\0\0\0\0'+b'\0\0\0\0IEND\0\0\0\0'
class T(unittest.TestCase):
    def setUp(s):
        s.t=tempfile.TemporaryDirectory(); s.r=s.t.name; relay.git('init','-q','-b','m',s.r); s.old=s.add({'anytone-rdt-d578uv-sources.md':b'x'})
    def tearDown(s): s.t.cleanup()
    def add(s,files,msg='Change',who=WHO):
        for p,d in files.items():
            f=pathlib.Path(s.r,p); f.parent.mkdir(parents=True,exist_ok=True)
            if d is None: f.unlink()
            else: f.write_bytes(d)
        relay.git('add','-A','-f',cwd=s.r); relay.git(*who,'commit','-q','-m',msg,cwd=s.r); return relay.git('rev-parse','HEAD',cwd=s.r).decode().strip()
    def why(s,*a,**k): return relay.refuse(s.r,s.old,s.add(*a,**k))
    def test_carried(s): s.assertIsNone(s.why({'anytone-rdt-d578uv-plan.md':b'plan','anytone-rdt-d578uv-in/a b.csv':b'1','.github/workflows/anytone-rdt-d578uv-x.yml':GOOD.encode()}))
    def test_two_files_one_bad(s): s.assertIn('README',s.why({'anytone-rdt-d578uv-a.md':b'a','README.md':b'b','anytone-rdt-d578uv-z.md':b'z'}))
    def test_paths(s):
        for p in ('README.md','.github/workflows/ci.yml','anytone-rdt-d578uv-sources.md','anytone-rdt-d578uv-container/box.sh','anytone-rdt-d578uv-a.rdt','anytone-rdt-d578uv-a.exe','anytone-rdt-d578uv-a.png'):
            with s.subTest(p): s.assertIsNotNone(s.why({p:b'changed'})); relay.git('reset','-q','--hard',s.old,cwd=s.r)
    def test_words(s):
        for d in (b'BEGIN PRIVATE KEY',b'/home/x',b'\0'):
            with s.subTest(d): s.assertIsNotNone(s.why({'anytone-rdt-d578uv-a.txt':d})); relay.git('reset','-q','--hard',s.old,cwd=s.r)
        s.assertIsNotNone(s.why({'anytone-rdt-d578uv-a.txt':b'a'},msg='By Claude'))
    def test_author(s): s.assertIn('author',s.why({'anytone-rdt-d578uv-a.txt':b'a'},who=['-c','user.name=x','-c','user.email=x@y.z','-c','commit.gpgsign=false']))
    def test_link(s): os.symlink('/etc/passwd',s.r+'/anytone-rdt-d578uv-l.txt'); s.assertIn('plain',relay.refuse(s.r,s.old,s.add({})))
    def test_history(s): a=s.add({'anytone-rdt-d578uv-a.txt':b'a'}); relay.git('reset','-q','--hard',s.old,cwd=s.r); b=s.add({'anytone-rdt-d578uv-b.txt':b'b'}); s.assertIn('history',relay.refuse(s.r,a,b))
    def test_workflow(s):
        s.assertIsNone(relay.workflow(GOOD))
        for a,b in (('contents: read','contents: write'),('windows-2025','self-hosted'),('    timeout-minutes: 5\n',''),('actions/checkout','other/thing'),('3d3c42e5aac5ba805825da76410c181273ba90b1','v7'),('  push:','  pull_request_target:'),('    paths: [anytone-rdt-d578uv-x.ps1]\n',''),('steps:','env: {A: "${{ secrets.X }}"}\n    steps:'),('steps:','env: {A: "${{ s\\u0065crets.X }}"}\n    steps:'),('steps:','env: {A: "${{ SECRETS.X }}"}\n    steps:'),('github.sha','github.token'),('github.sha',"github['token']"),('github.sha','toJSON(github)'),('github.sha','inputs.x'),('echo ${{ matrix.group }}','!!binary JHt7IHNlY3JldHMuWCB9fQ=='),('contents: read','&a contents: read'),('runs-on: windows-2025','runs-on: self-hosted\n    runs-on: windows-2025'),('timeout-minutes: 5','timeout-minutes: 2026-01-01'),('    steps:','    permissions: {packages: write}\n    steps:')):
            with s.subTest(b): s.assertIsNotNone(relay.workflow(GOOD.replace(a,b)))
    def test_other_commits(s):
        s.assertIsNone(s.why({'anytone-rdt-d578uv-y.ps1':b'# digit fetched; curl.exe https://img.yfisher.com/a.zip','anytone-rdt-d578uv-y.md':b'see https://github.com/a/b'}))
        for w in ('ref: main','repository: a/b','fetch-depth: 0'): s.assertIn('checkout',relay.workflow(GOOD.replace('273ba90b1\n','273ba90b1\n        with: {'+w+'}\n')))
        for x in (b'git fetch origin x',b"run(['git', 'clone', u])",b'curl.exe https://raw.githubusercontent.com/a',b'https://github.com/a/b/raw/c',b'gh api repos'): s.assertIn('repository',s.why({'anytone-rdt-d578uv-x.ps1':x}))
    def test_other_commits_escaped(s): s.assertIn('repository',relay.workflow(GOOD.replace('echo ${{ matrix.group }} ${{ github.sha }}','"g\\u0069t fetch origin x"')))
    def test_other_branch(s): s.assertIn('only on push',relay.workflow(GOOD.replace(relay.BRANCH,'evidence/anytone-rdt-d578uv-other')))
    def test_keys_that_look_like_booleans(s):
        job='    runs-on: {}\n    timeout-minutes: 5\n    steps:\n      - run: echo\n'; bad=job.format('self-hosted'); ok=job.format('windows-2025')
        s.assertIsNone(relay.workflow(GOOD+'  yes:\n'+ok+'  on:\n'+ok))
        for t in ('  yes:\n'+bad+'  on:\n'+ok,'  on:\n'+ok+'  yes:\n'+bad,'  true:\n'+ok,'  1:\n'+ok,'  ~:\n'+ok):
            with s.subTest(t[:9]): s.assertIsNotNone(relay.workflow(GOOD+t))
    def many(s,count,listed=None,bad=None):
        import hashlib,io,json,zipfile
        os.makedirs(s.r+'/k',exist_ok=True); r=relay.Relay(s.r,s.r,'none',s.r+'/k'); z=io.BytesIO()
        with zipfile.ZipFile(z,'w') as f: f.writestr('samples.tar.cms',b'x')
        z=z.getvalue(); A=[{'id':k,'name':f'samples-{k}','expired':False,'digest':'sha256:'+('0'*64 if k==bad else hashlib.sha256(z).hexdigest())} for k in range(count)]
        def gh(*a,**_):
            if a[0]=='run': return b'log' if '--log' in a else json.dumps(dict(jobs=[],conclusion='success',url='u',startedAt='a',updatedAt='b')).encode()
            if a[1].endswith('/zip'): return z
            p=int(a[1].split('&page=')[1]); return json.dumps(dict(total_count=listed or count,artifacts=A[(p-1)*100:p*100])).encode()
        r.gh=gh; d=pathlib.Path(s.r,'o'); r.collect('c',{'databaseId':7,'workflowName':'w'},d); return len(os.listdir(s.r+'/k/7')),(d/'7'/'artifacts.txt').read_text().count(': kept')
    def test_more_than_a_page_of_artifacts(s): s.assertEqual((438,438),s.many(438))
    def test_artifacts_missing_from_the_list(s): s.assertRaisesRegex(ValueError,'438 of 440',s.many,438,440)
    def test_damaged_download(s): s.assertRaisesRegex(ValueError,'not what GitHub has',s.many,3,None,1)
    def test_restart_during_a_run(s):
        a=s.add({'anytone-rdt-d578uv-a.txt':b'a'}); b=s.add({'anytone-rdt-d578uv-b.txt':b'b'}); g=s.r+'-hub.git'; relay.git('init','-q','--bare',g); relay.git('remote','add','origin',g,cwd=s.r)
        r=relay.Relay(s.r,s.r,'none',s.r)
        for on_github,first in ((s.old,b),(a,a),(b,b)):
            relay.git('push','-q','-f','origin',f'{on_github}:refs/heads/{relay.BRANCH}',cwd=s.r); s.assertEqual(first,r.due(s.old,b))
    def test_view(s):
        subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-subj','/CN=t','-keyout',s.r+'/k','-out',s.r+'/c'],check=True,capture_output=True)
        def pack(files):
            b=io.BytesIO()
            with tarfile.open(fileobj=b,mode='w') as t:
                for n,d in files.items(): i=tarfile.TarInfo(n); i.size=len(d); t.addfile(i,io.BytesIO(d))
            return subprocess.run(['openssl','cms','-encrypt','-binary','-aes-256-cbc','-outform','DER',s.r+'/c'],input=b.getvalue(),check=True,capture_output=True).stdout
        to=s.r+'/to'; os.mkdir(to); s.assertIsNone(relay.view(pack({'v/a.txt':b'a','v/b.png':PNG,'v/c.csv':b'caf\xe9\r\n'}),s.r+'/k',to)); s.assertEqual(sorted(os.listdir(to+'/v')),['a.txt','b.png','c.csv'])
        to=s.r+'/no'; os.mkdir(to); s.assertIn('x.rdt',relay.view(pack({'v/a.txt':b'a','v/x.rdt':b'r'}),s.r+'/k',to)); s.assertEqual(os.listdir(to),[])
        for n,d in (('x.png',b'codeplug'),('x.png',PNG+b'more'),('x.png',PNG[:-12]+b'\0\0\0\1abCd1\0\0\0\0'+PNG[-12:]),('x.txt',b'a\0b'),('x.csv',b'\x01\x02')):
            with s.subTest(n=n,d=d[:12]): s.assertIsNotNone(relay.view(pack({'v/a.txt':b'a','v/'+n:d}),s.r+'/k',to)); s.assertEqual(os.listdir(to),[])
unittest.main()
