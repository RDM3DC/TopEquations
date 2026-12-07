import unittest
import numpy as np
from reserve import reserve_update, simulate

class Tests(unittest.TestCase):
    def test_floor_budget(self):
        c=reserve_update([1]*4,[0,0,0,1],.15,4,100)
        np.testing.assert_allclose(c,[.15,.15,.15,3.55]); self.assertAlmostEqual(c.sum(),4)
    def test_transfer_limit(self):
        c=reserve_update([1]*4,[0,0,0,1],.15,4,.1)
        self.assertAlmostEqual(abs(c-1).sum()/2,.1)
    def test_zero_transfer(self):
        np.testing.assert_array_equal(reserve_update([1]*4,[0,0,0,1],.15,4,0),[1]*4)
    def test_invalid(self):
        for target in ([0]*4,[-1,0,0,1],[1,2]):
            with self.assertRaises(ValueError): reserve_update([1]*4,target,.15,4,1)
    def test_infeasible(self):
        with self.assertRaises(ValueError): reserve_update([1]*4,[1]*4,1,4,1)
    def test_conservation(self):
        for p in ('static','scalar','matrix','metric','greedy'):
            r=simulate(p,100);self.assertLess(r['budget_error'],1e-12);self.assertLess(r['current_error'],1e-12);self.assertGreaterEqual(r['minimum'],.15-1e-12);self.assertLessEqual(r['moved'],8+1e-12)
    def test_standard_equivalence(self):
        for s in (100,101,102):
            a,b=simulate('matrix',s),simulate('metric',s)
            np.testing.assert_allclose(list(a.values()),list(b.values()),atol=1e-12)
    def test_determinism(self):
        self.assertEqual(simulate('matrix',101),simulate('matrix',101))
    def test_refinement(self):
        a,b=simulate('matrix',101),simulate('matrix',101,dt=.025)
        self.assertLess(abs(a['mean']-b['mean']),.01)
    def test_static(self):
        self.assertEqual(simulate('static',100)['moved'],0)

if __name__=='__main__': unittest.main()
