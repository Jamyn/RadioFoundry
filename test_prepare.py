# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
import hashlib,io,unittest,zipfile
import prepare as p
def z(files):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as o:
        for n,d in files.items(): o.writestr(n,d)
    return b.getvalue()
def h(d): return hashlib.sha256(d).hexdigest()
GOOD={'a.g77':b'one','csv\\a\\Channels.csv':b'two','csv/in-a/Channels.csv':b'made by our script','steps.json':b'{}','results.csv':b'r'}
LIST={'a.g77':h(b'one'),'a/Channels.csv':h(b'two')}
class T(unittest.TestCase):
    def test_good(self):
        files,tables=p.take('A',LIST,z(GOOD)); self.assertEqual(files,{'a.g77':b'one','a/Channels.csv':b'two'}); self.assertEqual(tables,{'results':b'r'})
    def test_refused(self):
        for change in ({'a.g77':b'other'},{'b.g77':b'unlisted'},{'csv/b/Zones.csv':b'unlisted'}):
            with self.assertRaises(ValueError): p.take('A',LIST,z({**GOOD,**change}))
        with self.assertRaises(ValueError): p.take('A',LIST,z({k:v for k,v in GOOD.items() if k!='a.g77'}))
    def test_groups(self):
        rows=[{'Group':g,'File':'a.g77','SHA-256':'AB'} for g in p.OPEN|p.HELD]; self.assertEqual(len(p.split(rows)),27)
        for bad in (rows[1:],rows+[dict(rows[0],Group='Z')],rows+rows[:1],rows+[dict(rows[0],File='../x')]):
            with self.assertRaises(ValueError): p.split(bad)
    def test_leaks(self):
        self.assertEqual(p.leaks({'PLAN.md':b'F1-01','A/B-1-F-f.g77':b'F1-01','manifest.csv':b'B1-F-f,E1-0029'}),[])
        for n,b in (('A/F1-01.g77',b''),('F2-22/Zones.csv',b''),('manifest.csv',b'x,H6-31,y'),('results.csv',b'F1-01-type3')): self.assertEqual(p.leaks({n:b}),[n])
unittest.main()
