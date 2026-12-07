import unittest
import numpy as np
from flagship import geometry,step,simulate

class Tests(unittest.TestCase):
    def test_flat(self):
        r,l,o,s=geometry(np.eye(2),np.eye(2));self.assertEqual(r,1);np.testing.assert_allclose(l,1);np.testing.assert_allclose(o,np.eye(2));np.testing.assert_allclose(s,np.eye(2))
    def test_isotropic(self):
        r,l,_,_=geometry(3*np.eye(2),np.eye(2));np.testing.assert_allclose(l,r)
    def test_hidden_shape(self):
        r,l,_,s=geometry(np.diag([2,.5]),np.eye(2));self.assertAlmostEqual(r,1);self.assertAlmostEqual(l[0]/l[1],4);self.assertAlmostEqual(np.linalg.det(s),1)
    def test_rotation(self):
        A=np.array([[2.,.2],[0.,.5]]);Q=np.array([[.6,-.8],[.8,.6]]);np.testing.assert_allclose(geometry(Q@A,np.eye(2))[1],geometry(A,np.eye(2))[1])
    def test_parent_recovery(self):
        g=np.array([1+.2j]);d=np.array([.7]);mu=np.array([.3]);p=np.array([.2]);t=.4
        np.testing.assert_allclose(step(g,d,mu,p,t),np.exp(-mu*t)*g+(1-np.exp(-mu*t))/mu*d*np.exp(1j*p))
    def test_passivity(self):
        g=step(np.ones(2),[1,2],[.5,.7],[np.pi,-np.pi],1,budget=2);self.assertTrue(np.all((1/g).real>0));self.assertAlmostEqual(np.abs(g).sum(),2)
    def test_old_counterexample(self):
        old=-1+2*np.exp(-1);self.assertLess(old,0);self.assertGreater(step([1],[1],[1],[np.pi],1)[0].real,0)
    def test_bad_input(self):
        with self.assertRaises(ValueError):geometry(np.diag([1,0]),np.eye(2))
        with self.assertRaises(ValueError):step([-1],[1],[1],[0],1)
    def test_budget_and_kirchhoff(self):
        for s in ('flat','fixed','rotated','switch'):
            for m in ('scalar','matrix','length','static'):
                r=simulate(m,s);self.assertLess(r['max_budget_error'],1e-12);self.assertLess(r['max_current_error'],1e-12)
    def test_flat_and_rotated_controls(self):
        for s in ('flat','rotated'):
            np.testing.assert_allclose(simulate('matrix',s)['cost'],simulate('scalar',s)['cost'],atol=1e-12)
    def test_fixed_hypothesis(self):
        self.assertLess(simulate('matrix','fixed')['mean_cost'],simulate('scalar','fixed')['mean_cost'])
    def test_conventional_equivalence(self):
        for s in ('flat','fixed','rotated','switch'):
            np.testing.assert_allclose(simulate('matrix',s)['cost'],simulate('length',s)['cost'],atol=1e-12)
    def test_refinement(self):
        a=simulate('matrix','switch',.05)['mean_cost'];b=simulate('matrix','switch',.025)['mean_cost'];self.assertLess(abs(a-b),.005)
if __name__=='__main__':unittest.main()
