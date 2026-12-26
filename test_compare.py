# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The RadioFoundry Authors
import copy,unittest
from check_provenance import check
from compare import compare
from same_as_run import problems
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
class A(unittest.TestCase):
    H=['Channel Number','Channel Name']
    def rows(self,*n): return [dict(zip(self.H,(str(i),f'Ch{i}'))) for i in n]
    def test_dropped_row(self):
        r=compare([],{'Channels.csv':self.rows(1,2,3,4)},{'Channels.csv':self.rows(1,3,4)}); self.assertEqual({(x['Row'],x['Result']) for x in r},{(2,'untested cell missing')})
    def test_dropped_contact(self):
        c=lambda *n:[{'Contact Name':x,'ID':x} for x in n]; r=compare([],{'Contacts.csv':c('a','b','c')},{'Contacts.csv':c('a','c')}); self.assertEqual({x['Row'] for x in r},{2})
class S(unittest.TestCase):
    def test_every_pair(self):
        import itertools,make_samples as M
        f={'a':list('0123456789'),'b':list('xyz'),'c':list('01'),'d':list('pqrstuv')}; rows=M.pairs(f,13)
        self.assertEqual(rows,M.pairs(f,13)); self.assertLess(len(rows),100)
        for x,y in itertools.combinations(f,2): self.assertEqual({(r[x],r[y]) for r in rows},set(itertools.product(f[x],f[y])))
class R(unittest.TestCase):
    def test_same_as_run(self):
        r=lambda **h:[{'File':f'{k}.g77'.replace('_','-'),'SHA-256':v} for k,v in h.items()]; old=r(A1_1='AB',A1_2='CD',A10_1='EE')
        self.assertEqual(problems(r(A1_1='ab',A1_2='cd'),old,'A1'),[]); self.assertEqual(len(problems(r(A1_1='ab'),old,'A1')),1)
        self.assertEqual(len(problems(r(A1_1='ab',A1_2='xx'),old,'A1')),1); self.assertEqual(len(problems([],[],'A1')),1)
unittest.main()
