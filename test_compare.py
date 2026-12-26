# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
import copy,unittest
from check_provenance import check
from compare import compare
IN={'Channels.csv':[{'Channel Number':'1','Channel Name':'BASE','Tone':'None','TOT':'0'},{'Channel Number':'2','Channel Name':'T1','Tone':'67','TOT':'0'}]}
M=[dict(Sample='s',File='Channels.csv',Row='2',Name='T1',Test='B6',Field='Tone',Baseline='None',Entered='67')]
class T(unittest.TestCase):
    def go(self,edit=lambda c:None):
        got=copy.deepcopy(IN); edit(got['Channels.csv']); return [r['Result'] for r in compare(M,IN,got)]
    def test_same(self): self.assertEqual(self.go(),['same'])
    def test_reformatted(self): self.assertEqual(self.go(lambda c:c[1].update(Tone='\t67.0')),['reformatted'])
    def test_changed(self): self.assertEqual(self.go(lambda c:c[1].update(Tone='69.3')),['changed'])
    def test_dropped(self):
        for v in ('','None'): self.assertEqual(self.go(lambda c:c[1].update(Tone=v)),['dropped'])
    def test_untested_cell(self): self.assertEqual(self.go(lambda c:c[0].update(TOT='15')),['untested cell changed','same'])
    def test_missing_row(self): self.assertIn('missing',self.go(lambda c:c.pop()))
    def test_extra_row(self): self.assertEqual(self.go(lambda c:c.append(dict(c[0]))),['same','extra row'])
    def test_wrong_manifest(self):
        with self.assertRaises(ValueError): compare([dict(M[0],Entered='1')],IN,IN)
class P(unittest.TestCase):
    R={'File':'a.g77','SHA-256':'AB','Input settings':'New; import x','Input SHA-256':'x 1'}
    def test_good(self): self.assertEqual(check([self.R],{'a.g77':'ab'}),[])
    def test_bad(self):
        for rows,files in (([self.R],{'a.g77':'cd'}),([self.R],{}),([],{'a.g77':'ab'}),([self.R]*2,{'a.g77':'ab'}),([dict(self.R,**{'Input SHA-256':''})],{'a.g77':'ab'}),([dict(self.R,**{'Input settings':''})],{'a.g77':'ab'})):
            self.assertEqual(len(check(rows,files)),1)
unittest.main()
