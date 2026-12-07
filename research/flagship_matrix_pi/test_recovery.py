import unittest
import numpy as np
from recovery import fixture,score,candidates,choose,simulate
from recovery_certificate import certificate
from topological import blocks,grid,assemble,diagnose

class RecoveryTests(unittest.TestCase):
    def test_fixture(self):
        h=fixture(800);np.testing.assert_array_equal(h,fixture(800));self.assertTrue(np.all((h[:9]>=.45)&(h[:9]<=.60)));self.assertTrue(np.all((h[9:]>=.95)&(h[9:]<=1)))
    def test_signed_objective(self):
        self.assertEqual(score(dict(gap=.2,chern=0),True),-.2);self.assertEqual(score(dict(gap=.2,chern=-1),True),.2);self.assertEqual(score(dict(gap=.2,chern=None),True),-.2);self.assertEqual(score(dict(gap=.2,chern=0),False),.2)
    def test_candidate_bounds(self):
        c=np.ones(18);X=np.diag([.45,-.45]);
        for z,Y in candidates(c,X):
            self.assertAlmostEqual(z.sum(),18);self.assertGreaterEqual(z.min(),.15);self.assertLessEqual(abs(z-c).sum()/2+np.linalg.norm(Y-X),.25+1e-12);self.assertLessEqual(np.linalg.norm(Y),.65+1e-12);self.assertAlmostEqual(np.trace(Y),0)
    def test_capacity_only(self):
        X=np.zeros((2,2));self.assertTrue(all(np.array_equal(Y,X) for _,Y in candidates(np.ones(18),X,capacity_only=True)))
    def test_zero_motion(self):
        c=np.ones(18);X=np.zeros((2,2));z,Y=choose(blocks(3,grid(5)),c,X,fixture(800),'joint',0);np.testing.assert_array_equal(z,c);np.testing.assert_array_equal(Y,X)
    def test_actual_recovery(self):
        r=simulate(800,'joint');self.assertTrue(r['eligible'] and r['recovered']);self.assertLessEqual(r['moved']+r['shape_motion'],2+1e-12);self.assertLess(r['budget_error'],1e-12)
    def test_control_failure(self):self.assertFalse(simulate(800,'gap')['recovered'])
    def test_metric_control(self):
        a,b=simulate(801,'joint'),simulate(801,'metric');np.testing.assert_allclose(a['capacity'],b['capacity']);np.testing.assert_allclose(a['shape'],b['shape']);self.assertAlmostEqual(a['final'][1]['gap'],b['final'][1]['gap'])
    def test_uniform_certificate(self):
        c=np.ones(18);X=np.zeros((2,2));self.assertEqual(certificate(c,X,c)['chern'],-1);self.assertAlmostEqual(certificate(c,X,c)['gap_lower_bound'],.6);self.assertEqual(certificate(c,X,np.r_[np.ones(9)*.5,np.ones(9)])['chern'],0)
    def test_certificate_conservative(self):
        r=simulate(800,'joint');v=certificate(r['capacity'],r['shape'],fixture(800));self.assertEqual(v['chern'],-1);self.assertLessEqual(v['gap_lower_bound'],r['final'][1]['gap']+1e-12)
    def test_inconclusive_bound(self):
        h=np.ones(18);h[0]=.01;self.assertIsNone(certificate(np.ones(18),np.zeros((2,2)),h)['chern'])
if __name__=='__main__':unittest.main()
