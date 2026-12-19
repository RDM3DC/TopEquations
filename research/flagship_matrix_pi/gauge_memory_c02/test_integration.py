import unittest
import numpy as np
from integration import Memory, fixture, hamiltonian, projection, simulate
from gauge_memory import gauge_transform

class IntegrationTests(unittest.TestCase):
    def test_memory_off(self):
        m=Memory(3,'off');np.testing.assert_array_equal(m.observe(np.ones(18),np.ones(18),np.ones(18)),0)
    def test_loop_observation_invariance(self):
        rng=np.random.default_rng(2)
        for mode in ('local','global'):
            a,b=Memory(3,mode),Memory(3,mode)
            for _ in range(8):
                p=rng.normal(size=18);g=rng.normal(size=(3,3));theta=np.full(18,.7);L=np.ones(18)
                np.testing.assert_allclose(a.observe(p,theta,L),b.observe(gauge_transform(3,p,g),theta,L),atol=1e-14)
    def test_edge_false_write(self):
        m=Memory(3,'edge');p=np.zeros(18);theta=np.ones(18);L=np.ones(18)
        m.observe(p,theta,L);m.observe(p,theta,L);g=np.zeros((3,3));g[0,0]=1
        self.assertGreater(m.observe(gauge_transform(3,p,g),theta,L).max(),1e-4)
    def test_global_only(self):
        a,b=Memory(3,'local'),Memory(3,'global');p=np.zeros(18);theta=np.ones(18);L=np.ones(18)
        for _ in range(2):a.observe(p,theta,L);b.observe(p,theta,L)
        p[:9].reshape(3,3)[:,-1]=.8
        self.assertLess(a.observe(p,theta,L).max(),1e-14);self.assertGreater(b.observe(p,theta,L).min(),0)
    def test_projection(self):
        x=projection(np.arange(18.),18);self.assertAlmostEqual(x.sum(),18);self.assertGreaterEqual(x.min(),.15)
    def test_hermiticity(self):
        n,h=fixture(1100);g=np.ones(len(h))+1j*np.linspace(0,.2,len(h));H=hamiltonian(n,-1.7,g,h,np.zeros((2,2)),3);np.testing.assert_allclose(H,H.swapaxes(-1,-2).conj())
    def test_paired_trajectory(self):
        for mode in ('off','local','global'):
            a,b=simulate(1100,mode,steps=4),simulate(1100,mode,True,steps=4)
            np.testing.assert_allclose(a['trajectory'],b['trajectory'],atol=1e-10)
    def test_bounds(self):
        a=simulate(1101,'global',True,steps=5)
        self.assertLess(max(a['budget_error'],a['kcl'],a['power_error'],a['hermiticity']),1e-10);self.assertGreaterEqual(a['min_real'],.15-1e-12);self.assertLessEqual(a['max_transfer'],.05+1e-12);self.assertLessEqual(a['max_shape_step'],.05+1e-12);self.assertLessEqual(a['shape_norm'],.35+1e-12)
if __name__=='__main__':unittest.main()
