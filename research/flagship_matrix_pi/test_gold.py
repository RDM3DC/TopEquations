import unittest
import numpy as np
from gold import shape_step,metric_representative,effective_dimension,radial_capacity,plaquette_density

class GoldTests(unittest.TestCase):
    def test_shape_isotropic(self):
        x=shape_step(np.zeros((2,2)),2*np.eye(2),1,.5,1)
        np.testing.assert_allclose(metric_representative(3,x),3*np.eye(2))
    def test_shape_volume(self):
        x=shape_step(np.zeros((2,2)),np.array([[1,.4],[.4,-1]]),1,.5,1)
        self.assertAlmostEqual(np.trace(x),0);self.assertAlmostEqual(np.linalg.det(metric_representative(2,x)),4)
    def test_shape_frame(self):
        S=np.array([[1.,.3],[.3,-1.]]);Q=np.array([[.6,-.8],[.8,.6]])
        A=metric_representative(1,shape_step(np.zeros((2,2)),S,1,.5,1))
        B=metric_representative(1,shape_step(np.zeros((2,2)),Q.T@S@Q,1,.5,1))
        np.testing.assert_allclose(B,Q.T@A@Q)
    def test_dimension(self):
        for beta in (-1.5,0.,2.):
            r=2.;self.assertAlmostEqual(effective_dimension(r,r**(beta+1),(beta+1)*r**beta),beta+2)
    def test_annular_capacity(self):
        for beta in (-1.5,0.,1e-8,2.):
            a,b=1.,3.; cap=radial_capacity(a,b,lambda r:2*np.pi*r**(beta+1))
            exact=2*np.pi/np.log(b/a) if beta==0 else 2*np.pi*beta/(-np.expm1(-beta*np.log(b/a)))
            self.assertAlmostEqual(cap,exact,places=9)
    def test_area_flux(self):
        z=np.exp(1j*np.array([.1,.2,.3,.4]));f,d=plaquette_density(z,2)
        self.assertAlmostEqual(f,1/(2*np.pi));self.assertAlmostEqual(2*d,f)
    def test_gauge(self):
        z=np.exp(1j*np.array([.1,.2,.3,.4]));q=np.exp(1j*np.array([1.,2.,-2.,.5]))
        np.testing.assert_allclose(plaquette_density(q*z*np.conj(np.roll(q,-1)),2),plaquette_density(z,2))
    def test_orientation(self):
        z=np.exp(1j*np.array([.1,.2,.3,.4]));f,d=plaquette_density(z,2)
        np.testing.assert_allclose(plaquette_density(np.conj(z[::-1]),2),[-f,-d])
    def test_invalid(self):
        with self.assertRaises(ValueError):plaquette_density([1,0,1,1],2)
        with self.assertRaises(ValueError):radial_capacity(1,2,lambda r:0)
if __name__=='__main__': unittest.main()
