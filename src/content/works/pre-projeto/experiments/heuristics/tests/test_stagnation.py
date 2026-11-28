import unittest
from model import Model
from test_solver import tiny
from stagnation import detect,recover,action_catalog,choose,build_request


class StagnationTests(unittest.TestCase):
    def setUp(self):
        self.model=Model(tiny()); self.initial=self.model.solve(2,gap=0)['x']

    def test_trigger_only_complete_round(self):
        c=detect(self.model,self.initial,seconds=1,block=1)
        self.assertEqual(c['status'],'stagnation')
        self.assertEqual(c['trigger']['round'],1)
        self.assertEqual(len(c['history']),2)
        self.assertTrue(c['validation']['valid'])

    def test_timeout_not_stagnation(self):
        c=detect(self.model,self.initial,seconds=1e-12,block=1)
        self.assertIsNone(c['trigger'])
        self.assertEqual(c['status'],'time_limit')

    def test_improvement_before_trigger(self):
        x=self.initial.copy()
        for key in [('x','C1','G1',1),('I','C1','G1',1),('I','C1','G1',2)]:
            x[self.model.index[key]]+=5
        c=detect(self.model,x,seconds=1,block=1)
        self.assertEqual(c['trigger']['round'],2)
        self.assertAlmostEqual(c['validation']['objective'],70)

    def test_one_callback_and_validated_id(self):
        c=detect(self.model,self.initial,seconds=1,block=1)
        calls=[]
        def callback(request):
            calls.append(request)
            return {'action_id':request['actions'][0]['id']}
        r=recover(self.model,c,callback,seconds=0.03)
        self.assertEqual(len(calls),1)
        self.assertIsNone(r['selection_error'])
        self.assertTrue(r['validation']['valid'])
        self.assertLessEqual(sum(h['phase']=='intervention' for h in r['history']),1)

    def test_invalid_response_safe(self):
        c=detect(self.model,self.initial,seconds=1)
        r=recover(self.model,c,lambda _: {'action_id':'does_not_exist'},seconds=0.02)
        self.assertIsNotNone(r['selection_error'])
        self.assertTrue(r['validation']['valid'])
        self.assertFalse(any(h['phase']=='intervention' for h in r['history']))

    def test_policy_catalog_and_seed(self):
        c=detect(self.model,self.initial,seconds=1)
        q=build_request(self.model,c,action_catalog(self.model))
        self.assertEqual(choose('random',q,42),choose('random',q,42))
        for policy in ['random','adaptive']:
            self.assertIn(choose(policy,q)['action_id'],[a['id'] for a in q['actions']])


if __name__=='__main__': unittest.main()
