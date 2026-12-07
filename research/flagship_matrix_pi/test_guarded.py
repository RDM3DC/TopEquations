import unittest
import numpy as np
from guarded import topology,outage_risk,guarded_choose,simulate
from marginal import evaluate

class GuardTests(unittest.TestCase):
    def setUp(self):
        self.D,self.v,_=topology(500);n,m=self.D.shape
        self.c=np.ones(m);self.X=np.array([[.2,.1],[.1,-.2]]);self.h=np.linspace(.2,1,m);self.s=np.zeros(n);self.s[0]=1;self.s[-1]=-1
    def test_connected(self):
        for seed in range(500,524):
            D,v,_=topology(seed);self.assertEqual(np.linalg.matrix_rank(D),D.shape[0]-1);self.assertTrue(np.all(np.linalg.norm(v,axis=1)>0))
    def test_exact_outage(self):
        for f in (.1,.5,1.):
            values=[]
            for j in range(len(self.c)):
                h=self.h.copy();h[j]*=f;values.append(evaluate(self.D,self.v,self.c,self.X,h,self.s)[0])
            self.assertAlmostEqual(outage_risk(self.D,self.v,self.c,self.X,self.h,self.s,remaining=f),max(values),places=10)
    def test_bridge_derating(self):
        D=np.array([[1.,0.],[-1.,1.],[0.,-1.]]);v=np.eye(2);c=np.ones(2);h=np.ones(2);s=np.array([1.,0.,-1.]);self.assertAlmostEqual(outage_risk(D,v,c,np.zeros((2,2)),h,s),11.)
    def test_metric(self):
        a=(self.D,self.v,self.c,self.X,self.h,self.s);self.assertAlmostEqual(outage_risk(*a),outage_risk(*a,metric=True),places=12)
    def test_guard(self):
        a=(self.D,self.v,self.c,self.X,self.h,self.s);z,Y,violation,_=guarded_choose(*a,.1)
        self.assertLessEqual(outage_risk(self.D,self.v,z,Y,self.h,self.s),outage_risk(*a)+1e-12);self.assertLessEqual(violation,1e-12)
        self.assertAlmostEqual(z.sum(),self.c.sum());self.assertGreaterEqual(z.min(),.15-1e-12);self.assertLessEqual(np.linalg.norm(Y),.65+1e-12);self.assertLessEqual(abs(z-self.c).sum()/2+np.linalg.norm(Y-self.X),.1+1e-12)
    def test_zero(self):
        z,Y,_,_=guarded_choose(self.D,self.v,self.c,self.X,self.h,self.s,0);np.testing.assert_array_equal(z,self.c);np.testing.assert_array_equal(Y,self.X)
    def test_invalid(self):
        with self.assertRaises(ValueError):outage_risk(self.D,self.v,self.c,self.X,self.h,self.s,remaining=0)
        with self.assertRaises(ValueError):guarded_choose(self.D,self.v,self.c,self.X,self.h,self.s,-1)
    def test_sim_conservation(self):
        for seed in (500,501):
            r=simulate('guard',seed)
            for k in ('budget_error','current_error','power_error','guard_violation'):self.assertLess(r[k],1e-10)
            self.assertGreaterEqual(r['floor'],.15-1e-12);self.assertLessEqual(r['shape_norm'],.65+1e-12);self.assertLessEqual(r['moved']+r['shape_motion'],6+1e-12)
    def test_equivalence(self):
        a,b=simulate('guard',501),simulate('metric_guard',501);np.testing.assert_allclose(list(a.values()),list(b.values()),atol=1e-10)
    def test_deterministic(self):self.assertEqual(simulate('guard',500),simulate('guard',500))
if __name__=='__main__':unittest.main()
