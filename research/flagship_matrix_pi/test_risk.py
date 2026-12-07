import unittest
import numpy as np
from risk import robust_target,simulate

class Tests(unittest.TestCase):
    def test_symmetry(self): np.testing.assert_allclose(robust_target(np.ones(4)),np.ones(4))
    def test_bounds(self):
        c=robust_target([1,2,3,4]); self.assertAlmostEqual(c.sum(),4);self.assertGreaterEqual(c.min(),.15-1e-12)
    def test_worst_case(self):
        q=np.array([1.,2.,3.,4.]);c=robust_target(q,risk=1)
        self.assertGreaterEqual(q@c-max(q*c),q.sum()-q.max()-1e-12)
    def test_nominal(self): np.testing.assert_allclose(robust_target([1,2,3,4],risk=0),[.15,.15,.15,3.55])
    def test_invalid(self):
        with self.assertRaises(ValueError):robust_target([1,0,1,1])
    def test_conservation(self):
        for p in ('scalar','matrix','risk','risk_metric','risk_no_memory'):
            r=simulate(p,200);self.assertLess(r['budget_error'],1e-12);self.assertLess(r['current_error'],1e-12);self.assertGreaterEqual(r['minimum'],.15-1e-12);self.assertLessEqual(r['moved'],10+1e-12)
    def test_metric_control(self):
        np.testing.assert_allclose(list(simulate('risk',201).values()),list(simulate('risk_metric',201).values()),atol=1e-10)
    def test_refine(self): self.assertLess(abs(simulate('risk',202)['mean']-simulate('risk',202,.025)['mean']),.01)
    def test_determinism(self):self.assertEqual(simulate('risk',203),simulate('risk',203))
if __name__=='__main__':unittest.main()
