import unittest
import numpy as np
from topological import (bloch,grid,blocks,assemble,diagnose,bloch_diagnostic,fhs,metric,gradient,gap,update,simulate,BASIS)

class TopologyTests(unittest.TestCase):
    def test_clean_phases(self):
        for m,C in [(-3,0),(-1,-1),(1,1),(3,0)]:
            self.assertEqual(bloch_diagnostic(m,20)['chern'],C)
            for q in (5,9):
                self.assertEqual(diagnose(assemble(blocks(4,grid(q)),m,np.ones(32),np.zeros((2,2)),np.ones(32)),q)['chern'],C)
    def test_sampled_closures(self):
        for m in (-2,0,2):
            self.assertIsNone(bloch_diagnostic(m,20)['chern'])
            self.assertIsNone(diagnose(assemble(blocks(4,grid(5)),m,np.ones(32),np.zeros((2,2)),np.ones(32)),5)['chern'])
    def test_hermiticity(self):
        B=blocks(3,grid(3));H=assemble(B,-1,np.linspace(.6,1.4,18),np.diag([.2,-.2]),np.linspace(.1,1,18))
        np.testing.assert_allclose(H,H.swapaxes(-1,-2).conj())
    def test_clean_spectrum(self):
        n=3;th=np.array([[.37,.81]]);H=assemble(blocks(n,th),-1,np.ones(18),np.zeros((2,2)),np.ones(18))[0]
        exact=np.concatenate([np.linalg.eigvalsh(bloch((2*np.pi*i+th[0,0])/n,(2*np.pi*j+th[0,1])/n,-1)) for i in range(n) for j in range(n)])
        np.testing.assert_allclose(np.linalg.eigvalsh(H),np.sort(exact),atol=1e-12)
    def test_occupied_gauge(self):
        q=5;H=assemble(blocks(3,grid(q)),-1,np.ones(18),np.zeros((2,2)),np.ones(18));_,U=np.linalg.eigh(H);U=U[:,:,:9];rng=np.random.default_rng(8)
        Q=np.linalg.qr(rng.normal(size=(q*q,9,9))+1j*rng.normal(size=(q*q,9,9)))[0]
        np.testing.assert_allclose(fhs(U,q),fhs(U@Q,q),atol=1e-12)
    def test_metric_equivalence(self):
        X=np.array([[.2,.13],[.13,-.2]]);np.testing.assert_allclose(metric(X),metric(X,True),atol=1e-12)
    def test_gradient(self):
        B=blocks(3,np.array([[.33,.74],[.83,.41]]));rng=np.random.default_rng(12);c=rng.uniform(.7,1.3,18);h=rng.uniform(.4,1,18);X=np.array([[.13,.09],[.09,-.13]])
        _,gc,gx=gradient(B,-1,c,X,h);d=np.eye(18)[1]-np.eye(18)[2];eps=1e-5
        self.assertAlmostEqual((gap(B,-1,c+eps*d,X,h)-gap(B,-1,c-eps*d,X,h))/(2*eps),gc@d,places=6)
        for S in BASIS:self.assertAlmostEqual((gap(B,-1,c,X+eps*S,h)-gap(B,-1,c,X-eps*S,h))/(2*eps),np.sum(gx*S),places=6)
    def test_budget_and_acceptance(self):
        B=blocks(3,grid(2));c=np.ones(18);h=np.ones(18);h[[1,5]]=.08;X=np.zeros((2,2));z,Y=update(B,-1,c,X,h,1-h,'memory');cm=abs(z-c).sum()/2;xm=np.linalg.norm(Y-X)
        self.assertAlmostEqual(z.sum(),18);self.assertGreaterEqual(z.min(),.15);self.assertLessEqual(cm+xm,.25+1e-12);self.assertLessEqual(np.linalg.norm(Y),.35+1e-12);self.assertAlmostEqual(np.trace(Y),0)
        self.assertGreaterEqual(gap(B,-1,z,Y,h)-.01*cm-.04*xm,gap(B,-1,c,X,h)-1e-10)
    def test_no_motion(self):
        B=blocks(3,grid(2));c=np.ones(18);X=np.zeros((2,2));z,Y=update(B,-1,c,X,c,c,'joint',0);np.testing.assert_array_equal(z,c);np.testing.assert_array_equal(Y,X)
    def test_invalid(self):
        with self.assertRaises(ValueError):metric(np.eye(2))
        with self.assertRaises(ValueError):assemble(blocks(3,grid(2)),-1,np.ones(18),np.zeros((2,2)),np.zeros(18))
    def test_seeded_recovery(self):
        a=simulate(700,'memory');self.assertLess(a['budget_error'],1e-12);self.assertGreaterEqual(a['floor'],.15-1e-12);self.assertLessEqual(a['moved']+a['shape_motion'],2.25+1e-12);self.assertTrue(all(e['consistent'] for e in a['episodes']))
if __name__=='__main__':unittest.main()
