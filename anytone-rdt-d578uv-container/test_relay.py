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
      - uses: actions/checkout@'''+'a'*40+'\n'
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
        for a,b in (('contents: read','contents: write'),('windows-2025','self-hosted'),('    timeout-minutes: 5\n',''),('actions/checkout','other/thing'),('a'*40,'v4'),('  push:','  pull_request_target:'),('    paths: [anytone-rdt-d578uv-x.ps1]\n',''),('steps:','env: {A: "${{ secrets.X }}"}\n    steps:'),('    steps:','    permissions: {packages: write}\n    steps:')):
            with s.subTest(b): s.assertIsNotNone(relay.workflow(GOOD.replace(a,b)))
    def test_view(s):
        subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-subj','/CN=t','-keyout',s.r+'/k','-out',s.r+'/c'],check=True,capture_output=True)
        def pack(files):
            b=io.BytesIO()
            with tarfile.open(fileobj=b,mode='w') as t:
                for n,d in files.items(): i=tarfile.TarInfo(n); i.size=len(d); t.addfile(i,io.BytesIO(d))
            return subprocess.run(['openssl','cms','-encrypt','-binary','-aes-256-cbc','-outform','DER',s.r+'/c'],input=b.getvalue(),check=True,capture_output=True).stdout
        to=s.r+'/to'; os.mkdir(to); s.assertIsNone(relay.view(pack({'v/a.txt':b'a','v/b.png':b'\x89PNG\r\n..'}),s.r+'/k',to)); s.assertEqual(sorted(os.listdir(to+'/v')),['a.txt','b.png'])
        to=s.r+'/no'; os.mkdir(to); s.assertIn('x.rdt',relay.view(pack({'v/a.txt':b'a','v/x.rdt':b'r'}),s.r+'/k',to)); s.assertEqual(os.listdir(to),[])
        s.assertIn('name says',relay.view(pack({'v/x.png':b'codeplug'}),s.r+'/k',to)); s.assertEqual(os.listdir(to),[])
unittest.main()
