import sys, os, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from features import *
from synthetic import synthetic_cut_trace

class TestFeatures(unittest.TestCase):
    def test_wrap(self):
        self.assertEqual(wrap_deg(190), -170); self.assertEqual(wrap_deg(-190), 170); self.assertEqual(wrap_deg(45), 45)
    def test_alignment(self):
        self.assertAlmostEqual(alignment(10, 10), 1.0); self.assertAlmostEqual(alignment(0, 180), -1.0, places=6)
        self.assertAlmostEqual(alignment(0, 90), 0.0, places=6)
    def test_synthetic_skill_ordering(self):
        hi = attempt_features(synthetic_cut_trace(skill=0.95))
        lo = attempt_features(synthetic_cut_trace(skill=0.15))
        self.assertGreaterEqual(hi["n_cuts"], 1); self.assertGreaterEqual(lo["n_cuts"], 1)
        self.assertLess(hi["misalignment_integral_deg_s"], lo["misalignment_integral_deg_s"])
        self.assertGreater(hi["speed_retention"], lo["speed_retention"])
        self.assertLess(hi["hip_flip_cost"], lo["hip_flip_cost"])
    def test_latency_none_when_never_aligned(self):
        tr = [{"x":i,"y":0,"s":5,"a":0,"o":90,"dir":0} for i in range(10)]
        self.assertIsNone(hip_flip_latency(tr, 0))
    def test_no_cut(self):
        tr = synthetic_cut_trace(cut_angle=0)
        self.assertEqual(attempt_features(tr)["n_cuts"], 0)
    def test_icc_perfect_and_noise(self):
        self.assertGreater(icc_1_1([[1,1.1,0.9],[5,5.1,4.9],[9,9.1,8.9]]), 0.9)
        self.assertLess(icc_1_1([[1,9,5],[5,1,9],[9,5,1]]), 0.2)
    def test_pearson_and_ci(self):
        xs=list(range(20)); ys=[2*x+1 for x in xs]
        self.assertAlmostEqual(pearson(xs,ys),1.0)
        lo,hi=bootstrap_ci(xs,ys,n=200); self.assertLessEqual(lo,1.0); self.assertGreater(hi,0.9)
    def test_zscore_by_group(self):
        rows=[{"v":10,"g":"WR"},{"v":20,"g":"WR"},{"v":100,"g":"OL"},{"v":100,"g":"OL"}]
        z=zscore_by_group(rows,"v","g"); self.assertLess(z[0],0); self.assertGreater(z[1],0); self.assertEqual(z[2],0.0)
    def test_curvature_straight(self):
        tr=[{"x":i,"y":0,"s":5,"a":0,"o":0,"dir":0} for i in range(5)]
        self.assertEqual(curvature(tr,2),0.0)
if __name__=="__main__": unittest.main()

class TestNoOrientation(unittest.TestCase):
    def test_real_schema_trace(self):
        tr=[{"x":i*0.5,"y":0,"s":5,"a":1,"dir":0} for i in range(10)]+[{"x":5,"y":(i)*0.5,"s":4,"a":2,"dir":90} for i in range(10)]
        f=attempt_features_no_orientation(tr)
        self.assertGreaterEqual(f["n_cuts"],1); self.assertIsNotNone(f["speed_retention"])
        self.assertEqual(attempt_features_no_orientation([])["n_cuts"],0)
