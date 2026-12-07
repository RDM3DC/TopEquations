import unittest
import numpy as np
from coupled import shape_matrix,shape_target,joint_update,graph,solve,simulate

class CoupledTests(unittest.TestCase):
    def test_flat(self):np.testing.assert_allclose(shape_matrix(np.zeros((2,2))),np.eye(2))
    def test_determinant(self):
        X=shape_target(np.zeros((2,2)),np.array([[2.,1.],[1.,-1.]]),1)
        self.assertAlmostEqual(np.trace(X),0);self.assertAlmostEqual(np.linalg.det(shape_matrix(X)),1)
        self.assertLessEqual(np.linalg.norm(X),.65+1e-12)
    def test_metric_control(self):
        X=np.array([[.2,.1],[.1,-.2]]);A=shape_matrix(X);np.testing.assert_allclose(A.T@A,shape_matrix(X,True))
    def test_frame_covariance(self):
        S=np.array([[.3,.1],[.1,-.3]]);Q=np.array([[.6,-.8],[.8,.6]]);Z=np.zeros((2,2))
        np.testing.assert_allclose(shape_target(Z,Q.T@S@Q,.2),Q.T@shape_target(Z,S,.2)@Q,atol=1e-12)
    def test_isotropic_stimulus(self):np.testing.assert_allclose(shape_target(np.zeros((2,2)),np.eye(2),.1),0)
    def test_joint_cap(self):
        c=np.ones(4);X=np.zeros((2,2));d=np.array([.15,.15,.15,3.55]);Y=np.diag([.3,-.3]);a,b=joint_update(c,X,d,Y,.05)
        self.assertAlmostEqual(a.sum(),4);self.assertGreaterEqual(a.min(),.15);self.assertAlmostEqual(abs(a-c).sum()/2+np.linalg.norm(b-X),.05)
    def test_zero_motion(self):
        X=np.zeros((2,2));c=np.ones(4);a,b=joint_update(c,X,[.5,.5,1.5,1.5],np.diag([.2,-.2]),0)
        np.testing.assert_array_equal(a,c);np.testing.assert_array_equal(b,X)
    def test_invalid(self):
        with self.assertRaises(ValueError):shape_matrix(np.eye(2))
        with self.assertRaises(ValueError):joint_update(np.ones(4),np.zeros((2,2)),np.ones(4)*2,np.zeros((2,2)),.05)
    def test_kirchhoff(self):
        D,v=graph();s=np.zeros(9);s[0]=1;s[8]=-1;I,P,res,err=solve(D,np.linalg.norm(v,axis=1),np.ones(len(v)),np.ones(len(v)),s)
        self.assertLess(res,1e-12);self.assertLess(err,1e-12);self.assertGreater(P.sum(),0)
    def test_conservation(self):
        for mode in ('static','frozen','coupled','metric','shape_only','no_memory','frozen_gradient'):
            r=simulate(mode,300)
            for k in ('budget_error','current_error','power_error'):self.assertLess(r[k],1e-12)
            self.assertGreaterEqual(r['floor'],.15-1e-12);self.assertLessEqual(r['shape_norm'],.65+1e-12);self.assertLessEqual(r['moved']+r['shape_motion'],8+1e-12)
    def test_full_conventional_equivalence(self):
        a,b=simulate('coupled',301),simulate('metric',301);np.testing.assert_allclose(list(a.values()),list(b.values()),atol=1e-10)
    def test_refinement(self):self.assertLess(abs(simulate('coupled',302)['mean']-simulate('coupled',302,.05)['mean']),.02)
    def test_determinism(self):self.assertEqual(simulate('coupled',303),simulate('coupled',303))
    def test_static_control(self):
        r=simulate('static',300);self.assertEqual(r['moved'],0);self.assertEqual(r['shape_motion'],0);self.assertEqual(r['energy'],r['total'])
if __name__=='__main__':unittest.main()
