import unittest
import numpy as np
from anticipatory import History, fixture, powers, objective, robust_choose, simulate
from marginal import evaluate

class AnticipatoryTests(unittest.TestCase):
    def test_prior(self):
        np.testing.assert_allclose(History().predict(),np.ones(6)/6)
    def test_bounded_history(self):
        h=History(window=3)
        for k in range(20):h.observe(k%6)
        self.assertEqual(len(h.events),3)
        self.assertEqual(list(h.events),[(4,5),(5,0),(0,1)])
    def test_prediction(self):
        h=History()
        for k in [0,1,0,1,0]:h.observe(k)
        self.assertAlmostEqual(h.predict()[1],3/8)
        self.assertAlmostEqual(h.predict(False)[1],3/10)
    def test_invalid_state(self):
        with self.assertRaises(ValueError):History().observe(6)
    def test_causality(self):
        a,b=History(),History()
        for k in [2,3,4]:a.observe(k);b.observe(k)
        p=a.predict().copy();b.observe(5)
        np.testing.assert_array_equal(a.predict(),p)
    def test_batched_power(self):
        D,v,h,s,_=fixture(600);c=np.ones(len(v));X=np.diag([.2,-.2])
        p,_,_,r,e=powers(D,v,c,X,h,s)
        np.testing.assert_allclose(p,[evaluate(D,v,c,X,hi,si)[0] for hi,si in zip(h,s)],atol=1e-12)
        self.assertLess(max(r,e),1e-11)
    def test_robust_step(self):
        D,v,h,s,_=fixture(600);c=np.ones(len(v));X=np.zeros((2,2));w=np.ones(6)/6
        z,Y=robust_choose(D,v,c,X,h,s,w,.25)
        move=abs(z-c).sum()/2;xm=np.linalg.norm(Y-X)
        self.assertLessEqual(objective(powers(D,v,z,Y,h,s)[0],w)+.05*move+.20*xm,objective(powers(D,v,c,X,h,s)[0],w)+1e-12)
        self.assertAlmostEqual(z.sum(),c.sum());self.assertGreaterEqual(z.min(),.15);self.assertLessEqual(move+xm,.25+1e-12);self.assertAlmostEqual(np.trace(Y),0.)
    def test_zero_motion(self):
        D,v,h,s,_=fixture(600);c=np.ones(len(v));X=np.zeros((2,2));z,Y=robust_choose(D,v,c,X,h,s,np.ones(6)/6,0)
        np.testing.assert_array_equal(z,c);np.testing.assert_array_equal(Y,X)
    def test_metric(self):
        a,b=simulate('memory',600),simulate('metric_memory',600)
        np.testing.assert_allclose(list(a.values()),list(b.values()),atol=1e-10)
    def test_simulation_invariants(self):
        r=simulate('memory',601)
        self.assertLess(max(r['budget_error'],r['current_error'],r['power_error']),1e-10);self.assertGreaterEqual(r['floor'],.15-1e-12);self.assertLessEqual(r['shape_norm'],.65+1e-12);self.assertLessEqual(r['moved']+r['shape_motion'],12+1e-12);self.assertEqual(r['history_records'],12)
if __name__=='__main__':unittest.main()
