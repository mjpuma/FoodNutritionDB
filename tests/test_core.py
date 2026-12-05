import unittest
import numpy as np
from foodnutrition.intervals import classify
from foodnutrition.diet import solve

class TestCore(unittest.TestCase):
    def test_missing(self):
        self.assertIsNone(classify(None).lower)
    def test_censored(self):
        self.assertEqual(classify(0,.03).upper,.03)
        self.assertEqual(classify(0,.03,zero_evidence="reviewed").status,"censored")
    def test_zero(self):
        self.assertIsNone(classify(0).lower)
        self.assertEqual(classify(0,zero_evidence="reviewed source row").upper,0)
    def test_invalid(self):
        with self.assertRaises(ValueError): classify(-1)
    def test_robust(self):
        r=solve([1],[[2]],[[3]],[4],[6])
        self.assertTrue(r["success"])
        self.assertAlmostEqual(r["quantity"][0],2)
    def test_infeasible(self):
        self.assertFalse(solve([1],[[2]],[[3]],[4],[5])["success"])
    def test_missing_constraint(self):
        with self.assertRaises(ValueError): solve([1],[[np.nan]],[[3]],[4],[6])
    def test_negative_bounds(self):
        with self.assertRaises(ValueError): solve([1],[[2]],[[3]],[4],[6],[(-1,None)])

if __name__=="__main__": unittest.main()
