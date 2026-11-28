import copy
import unittest
import numpy as np
from model import Model
from heuristics import relax_and_fix,fix_and_optimize


def tiny():
    return {'sets':{'C':['C1'],'G':['G1'],'M':['M1'],'O':['O1'],
                        'S':['STANDARD'],'T':[1,2]},
            'parameters':{'initial_inventory':0,'K':1,'Z':0.1,'r':{'C1':1},
                'F':{'M1':1},'VO':{'M1':1},
                'capacity':[{'g':'G1','Cap':10}],
                'production':[{'c':'C1','g':'G1','P':2,'H':1,'E':1}],
                'revenue':[{'c':'C1','s':'STANDARD','R':10}],
                'distribution':[{'g':'G1','m':'M1','o':'O1','s':'STANDARD','W':1}],
                'demand':[{'c':'C1','m':'M1','t':t,'D':5,'Q':5} for t in (1,2)]}}


class SolverTests(unittest.TestCase):
    def test_known_optimum(self):
        m=Model(tiny()); r=m.solve(5,gap=0)
        self.assertTrue(m.check(r['x'])['valid'])
        self.assertAlmostEqual(r['objective'],70)

    def test_heuristics_and_partitions(self):
        for axis in ('periods','cards','plants'):
            m=Model(tiny()); r=relax_and_fix(m,5,axis,1)
            self.assertTrue(r['validation']['valid'])
            f=fix_and_optimize(m,r['x'],5,axis,1,passes=2)
            self.assertTrue(f['validation']['valid'])
            self.assertGreaterEqual(f['validation']['objective'],r['validation']['objective']-1e-6)
            groups=m.partitions(axis,1)
            self.assertEqual(sum(map(len,groups)),len(set().union(*groups)))

    def test_infeasible(self):
        i=tiny(); i['parameters']['capacity'][0]['Cap']=1
        m=Model(i)
        self.assertEqual(m.solve(5)['status'],'infeasible')
        self.assertIsNone(relax_and_fix(m,5)['x'])
        with self.assertRaises(ValueError): fix_and_optimize(m,None,5)

    def test_lot_inventory_and_delay(self):
        i=tiny(); p=i['parameters']; p['F']['M1']=0; p['VO']['M1']=0
        p['capacity'][0]['Cap']=5; p['K']=0
        p['demand'][0].update(D=8,Q=8); p['demand'][1].update(D=2,Q=2)
        m=Model(i); r=m.solve(5,gap=0)
        self.assertTrue(m.check(r['x'])['valid'])
        # 10*10 revenue -20 production -10 freight -3 delayed units*1 penalty.
        self.assertAlmostEqual(r['objective'],67)
        p['K']=1
        self.assertEqual(Model(i).solve(5)['status'],'infeasible')

    def test_invalid_candidate_and_operator_link(self):
        m=Model(tiny()); x=m.solve(5)['x']
        bad=x.copy(); bad[m.index['l','O1','M1',1]]=0
        self.assertIn('inactive_carrier',m.check(bad)['errors'])
        bad=x.copy(); bad[m.index['x','C1','G1',1]]+=0.5
        self.assertFalse(m.check(bad)['valid'])
        bad=x.copy(); bad[0]=np.nan
        self.assertFalse(m.check(bad)['valid'])

    def test_terminal_window(self):
        m=Model(tiny())
        self.assertTrue(all(k[6]>=k[7] and k[6]<=2 for k in m.keys if k[0]=='a'))

    def test_fo_really_improves(self):
        m=Model(tiny()); x=m.solve(5)['x']
        # Feasible but expensive: produce five surplus units, hold until the end.
        x[m.index['x','C1','G1',1]]+=5
        x[m.index['I','C1','G1',1]]+=5
        x[m.index['I','C1','G1',2]]+=5
        self.assertTrue(m.check(x)['valid'])
        out=fix_and_optimize(m,x,5,block=1)
        self.assertAlmostEqual(out['validation']['objective'],70)
        self.assertTrue(any(h['accepted'] for h in out['history']))


if __name__=='__main__': unittest.main()
