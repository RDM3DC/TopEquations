import unittest
import numpy as np
from sensitivity import Memory, shape_candidate, simulate
from integration import fixture, hamiltonian
from gauge_memory import gauge_transform
from topological import diagnose

class SensitivityTests(unittest.TestCase):
    def test_off(self):
        a=Memory(3,'off');np.testing.assert_array_equal(a.observe(np.ones(18),np.ones(18),np.ones(18)),0)
    def test_gate_ablation(self):
        a,b=Memory(3,'global'),Memory(3,'unit');p=np.zeros(18);theta=np.full(18,.5);L=np.ones(18)
        for _ in range(2):a.observe(p,theta,L);b.observe(p,theta,L)
        p[0]=.8;ma=a.observe(p,theta,L);mb=b.observe(p,theta,L)
        self.assertGreater(mb.max(),0);np.testing.assert_allclose(ma,mb*np.sin(.5/(2*np.pi))**2)
    def test_zero_drive(self):
        a,b=Memory(3,'global'),Memory(3,'unit');p=np.zeros(18);L=np.ones(18)
        a.observe(p,p,L);b.observe(p,p,L);p[0]=.8
        self.assertEqual(a.observe(p,np.zeros(18),L).max(),0);self.assertGreater(b.observe(p,np.zeros(18),L).max(),0)
    def test_gauge(self):
        rng=np.random.default_rng(7);a,b=Memory(3,'unit'),Memory(3,'unit')
        for _ in range(6):
            p=rng.normal(size=18);g=rng.normal(size=(3,3));theta=np.ones(18);L=np.ones(18)
            x,y=a.observe(p,theta,L),b.observe(gauge_transform(3,p,g),theta,L)
            np.testing.assert_allclose(x,y,atol=1e-12);self.assertTrue(np.all((x>=0)&(x<=1)))
    def test_shape_controller(self):
        n,h=fixture(1200);g=np.ones(len(h),complex);X=np.diag([.24,-.24]);Y=X.copy();Z=shape_candidate(n,-1.7,g,h,X,Y)
        self.assertLessEqual(np.linalg.norm(Z-X),.05+1e-12);self.assertLessEqual(np.linalg.norm(Z),.35+1e-12);self.assertAlmostEqual(np.trace(Z),0.)
        def score(x):
            d=diagnose(hamiltonian(n,-1.7,g,h,x,5),5);return (d['gap'] if d['chern']==-1 else -d['gap'])-.04*np.linalg.norm(x-X)
        self.assertGreaterEqual(score(Z),score(X)-1e-10)
    def test_invariants(self):
        for mode in ('off','global','unit'):
            a=simulate(1200,mode,steps=4,aware=True)
            self.assertLess(max(a['budget_error'],a['kcl'],a['power_error'],a['hermiticity']),1e-10);self.assertGreaterEqual(a['min_real'],.15);self.assertLessEqual(a['max_transfer'],.05+1e-12);self.assertLessEqual(a['max_shape_step'],.05+1e-12);self.assertLessEqual(a['shape_norm'],.35+1e-12)
    def test_paired(self):
        a,b=simulate(1200,'unit',steps=4,aware=True),simulate(1200,'unit',True,steps=4,aware=True)
        np.testing.assert_allclose(a['trajectory'],b['trajectory'],atol=1e-10)
if __name__=='__main__':unittest.main()
