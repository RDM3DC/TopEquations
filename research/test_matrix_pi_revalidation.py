import unittest
import numpy as np
from matrix_pi_revalidation import metric,directional_scale,dirichlet,flux_metrics,contraction_margin,winding

class Revalidation(unittest.TestCase):
    def test_flat_recovery(self):
        np.testing.assert_allclose(metric(np.eye(2)),np.eye(2))
        self.assertAlmostEqual(directional_scale(np.eye(2),[3,4]),1)
    def test_isotropic_energy_recovery(self):
        self.assertAlmostEqual(dirichlet(1.7*np.eye(2),[[1,0],[0,1]],[2,3],[.5,2]),1.7*(2*.5**2+3*4)/2)
    def test_hidden_shape(self):
        A=np.diag([2.,.5]);self.assertAlmostEqual(np.linalg.det(A),1)
        self.assertAlmostEqual(directional_scale(A,[1,0]),2);self.assertAlmostEqual(directional_scale(A,[0,1]),.5)
        self.assertAlmostEqual(dirichlet(A,[[1,0]],[1],[1])/dirichlet(A,[[0,1]],[1],[1]),4)
    def test_frame_invariance(self):
        A=np.array([[2.,.2],[0.,.5]]);Q=np.array([[.6,-.8],[.8,.6]])
        np.testing.assert_allclose(metric(Q@A),metric(A))
        self.assertAlmostEqual(directional_scale(A@Q,Q.T@[1,2]),directional_scale(A,[1,2]))
    def test_invalid_metric(self):
        with self.assertRaises(ValueError): metric(np.diag([1.,0.]))
    def test_uniform_area_recovery(self):
        p=np.array([1.,2.,3.]); b=np.array([1,0,1],bool)
        np.testing.assert_allclose(flux_metrics([2,2,2],p,b),[p.sum()**2/(3*(p@p)),4/6,1])
    def test_subdivision_invariance(self):
        np.testing.assert_allclose(flux_metrics([2,3],[4,3],[1,0]),flux_metrics([1,1,3],[2,2,3],[1,1,0]))
    def test_uniform_density(self):
        np.testing.assert_allclose(flux_metrics([1,3,5],[2,6,10],[1,0,1]),[1,6/9,1])
    def test_bounded_support(self):
        self.assertLessEqual(flux_metrics([1,2,7],[2,3,4],[1,0,0])[0],1)
        with self.assertRaises(ValueError): flux_metrics([1,0],[2,3],[1,0])
    def test_contraction_missing_alpha(self):
        self.assertLess(contraction_margin(2,1.5,1),0) # old criterion mu>L would pass
        self.assertGreater(contraction_margin(.5,.75,1),0)
    def test_winding_not_geometric_parity(self):
        t=np.linspace(0,2*np.pi,129);self.assertEqual(winding(np.exp(1j*t)),1)
        self.assertEqual(winding(np.ones(129)),0)
        self.assertEqual(np.sign(np.linalg.det(np.diag([-1.,1.]))),-1)
    def test_closed_scalar_exact_form(self):
        t=np.linspace(0,2*np.pi,129); f=np.log(2+np.sin(t))
        self.assertAlmostEqual(np.diff(f).sum(),0,places=14)
    def test_coherence_odd_multiple(self):
        self.assertAlmostEqual(np.cos(np.pi),-1)
    def test_qwz_threshold(self):
        m=.8;epsilon=np.sqrt(1-abs(m)/2)
        self.assertAlmostEqual(m/(1-epsilon**2),2)
        self.assertNotAlmostEqual(m/(1-(1-(m/2)**2)),2)
    def test_complex_passivity_counterexample(self):
        # positive decay and a phase-pi negative drive can cross real conductance zero
        g=-1+2*np.exp(-1.)
        self.assertLess(g,0);self.assertLess(1/g,0)
    def test_winding_sheet_indices_not_increment(self):
        phases=np.linspace(0,2*np.pi,129); principal=np.angle(np.exp(1j*phases))
        sheet=np.rint((phases-principal)/(2*np.pi)).astype(int)
        self.assertEqual(sheet[-1]-sheet[0],1);self.assertGreater(sheet.sum(),1)
if __name__=='__main__': unittest.main()
