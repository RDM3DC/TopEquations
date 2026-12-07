import unittest
import numpy as np
from marginal import BASIS,evaluate,sensitivities,choose,simulate
from coupled import graph

class MarginalTests(unittest.TestCase):
    def setUp(self):
        self.D,self.v=graph();self.c=np.linspace(.5,1.5,16);self.X=np.array([[.2,.13],[.13,-.2]]);self.h=np.linspace(.3,1,16);self.s=np.zeros(9);self.s[0]=1;self.s[8]=-1
    def value(self,c,X):return evaluate(self.D,self.v,c,X,self.h,self.s)[0]
    def test_capacity_derivative(self):
        _,g,_=sensitivities(self.D,self.v,self.c,self.X,self.h,self.s);d=np.eye(16)[2]-np.eye(16)[4];h=1e-5
        self.assertAlmostEqual((self.value(self.c+h*d,self.X)-self.value(self.c-h*d,self.X))/(2*h),g@d,places=8)
    def test_shape_derivative(self):
        _,_,g=sensitivities(self.D,self.v,self.c,self.X,self.h,self.s);h=1e-5
        for H in BASIS:self.assertAlmostEqual((self.value(self.c,self.X+h*H)-self.value(self.c,self.X-h*H))/(2*h),np.sum(g*H),places=8)
    def test_metric_derivatives(self):
        a=sensitivities(self.D,self.v,self.c,self.X,self.h,self.s);b=sensitivities(self.D,self.v,self.c,self.X,self.h,self.s,True)
        for x,y in zip(a,b):np.testing.assert_allclose(x,y,atol=1e-12)
    def test_descent_and_bounds(self):
        c,X=choose(self.D,self.v,self.c,self.X,self.h,self.s,.05);m=abs(c-self.c).sum()/2;x=np.linalg.norm(X-self.X)
        self.assertLessEqual(self.value(c,X)+.05*m+.20*x,self.value(self.c,self.X)+1e-12);self.assertLessEqual(m+x,.05+1e-12);self.assertAlmostEqual(c.sum(),self.c.sum());self.assertGreaterEqual(c.min(),.15);self.assertLessEqual(np.linalg.norm(X),.65);self.assertAlmostEqual(np.trace(X),0)
    def test_zero_cap(self):
        c,X=choose(self.D,self.v,self.c,self.X,self.h,self.s,0);np.testing.assert_array_equal(c,self.c);np.testing.assert_array_equal(X,self.X)
    def test_ablation(self):
        self.assertEqual(simulate('capacity',400)['shape_motion'],0);self.assertEqual(simulate('shape',400)['moved'],0)
    def test_conservation(self):
        r=simulate('joint',400)
        for k in ('budget_error','current_error','power_error'):self.assertLess(r[k],1e-12)
        self.assertLessEqual(r['moved']+r['shape_motion'],8+1e-12);self.assertGreaterEqual(r['floor'],.15-1e-12)
    def test_metric_sim(self):
        for seed in (400,401,402,403):
            np.testing.assert_allclose(list(simulate('joint',seed).values()),list(simulate('metric_joint',seed).values()),atol=1e-10)
    def test_refinement(self):self.assertLess(abs(simulate('joint',402)['mean']-simulate('joint',402,.05)['mean']),.03)
    def test_invalid(self):
        with self.assertRaises(ValueError):choose(self.D,self.v,self.c,self.X,self.h,self.s,-1)
if __name__=='__main__':unittest.main()
