import unittest
import numpy as np
from gauge_memory import loops,gauge_transform,compact_residual,LoopMemory,benchmark


class GaugeTests(unittest.TestCase):
    def test_flat(self):np.testing.assert_allclose(loops(3,np.zeros(18)),1)
    def test_random_gauge(self):
        rng=np.random.default_rng(6);a=rng.normal(size=32);g=rng.normal(size=(4,4))
        np.testing.assert_allclose(loops(4,a),loops(4,gauge_transform(4,a,g)),atol=1e-12)
    def test_flux_product(self):
        a=np.random.default_rng(7).normal(size=32);self.assertAlmostEqual(abs(np.prod(loops(4,a)[:-2])-1),0.,places=12)
    def test_local(self):
        a=np.zeros(18);a[0]=.8;self.assertEqual(np.count_nonzero(abs(np.angle(loops(3,a)[:-2]))>1e-10),2)
    def test_holonomy(self):
        a=np.zeros(18);a[:9].reshape(3,3)[:,-1]=.8;z=loops(3,a);np.testing.assert_allclose(z[:-2],1,atol=1e-12);self.assertAlmostEqual(np.angle(z[-2]),.8)
    def test_alias(self):
        a=np.zeros(18);a[0]=2*np.pi;np.testing.assert_allclose(loops(3,a),1,atol=1e-12)
    def test_affine_phase(self):np.testing.assert_allclose(compact_residual(np.exp(.8j),np.exp(.4j),1),0,atol=1e-12)
    def test_branch(self):self.assertAlmostEqual(float(compact_residual(np.exp(-3.1j),np.exp(3.1j))), (2*np.pi-6.2)/np.pi)
    def test_ema(self):
        m=LoopMemory(3);a=np.zeros(18);m.advance(a,.1);m.advance(a,.1);a[0]=.8;u,M=m.advance(a,.1);np.testing.assert_allclose(M,(1-np.exp(-.2))*u);self.assertTrue(np.all((M>=0)&(M<=1)));self.assertEqual(m.local_edge_memory().shape,(18,))
    def test_invalid(self):
        with self.assertRaises(ValueError):LoopMemory(2)
        with self.assertRaises(ValueError):LoopMemory(3).advance(np.zeros(18),0)
        with self.assertRaises(ValueError):loops(3,np.zeros(17))
    def test_benchmark(self):
        rows=benchmark();self.assertEqual(len(rows),96)
        for r in rows:
            self.assertLess(r['gauge_error'],1e-12);g=r['gauged'];s=r['scenario']
            if s in ('pure_gauge','alias'):self.assertLess(max(g['plaquette'],g['holonomy']),1e-12)
            if s=='local_kick':self.assertGreater(g['plaquette'],.1)
            if s=='flat_holonomy':self.assertLess(g['plaquette'],1e-12);self.assertGreater(g['holonomy'],.1)


if __name__=='__main__':unittest.main()
