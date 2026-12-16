"""FAO Food Balance Sheets Handbook (2001) Annex I energy factors and the model factors derived from them."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "reference_metadata"
ANNEX = json.loads((ROOT / "fao_fbs_handbook_2001_annex1_cereals.json").read_text())
MODEL = json.loads((ROOT / "model_energy_factors_fao_v1.json").read_text())
KCAL = {i["faostat_item_code"]: i["kcal_per_100g"] for i in ANNEX["items"]}

# AgRichter MATLAB original, ancillary/Nutrition_SPAMcrops.xls, "FAO Calorie Content (kcal/100 gram)".
LEGACY_MATLAB = {"WHEA": 334, "RICE": 280, "MAIZ": 356, "BARL": 332,
                 "PMIL": 340, "SMIL": 340, "SORG": 343, "OCER": 347}


class FaoEnergyFactorTests(unittest.TestCase):
    def test_annex_items_unique_and_cited(self):
        codes = [i["faostat_item_code"] for i in ANNEX["items"]]
        self.assertEqual(len(codes), len(set(codes)))
        self.assertTrue(ANNEX["source"]["url"].startswith("https://www.fao.org/"))
        self.assertIn("SUA", ANNEX["rights"])

    def test_model_factors_trace_to_annex(self):
        for section in ("spam_crops", "usda_psd_commodities"):
            for name, f in MODEL[section].items():
                vals = [KCAL[c] for c in f["faostat_item_codes"]]
                if f["method"] == "annex1_item":
                    self.assertEqual(f["kcal_per_100g"], vals[0], name)
                else:
                    mean = sum(vals) / len(vals)
                    self.assertAlmostEqual(f["unrounded_mean"], mean)
                    self.assertLessEqual(abs(f["kcal_per_100g"] - mean), 0.5, name)

    def test_spam_factors_match_legacy_matlab_table(self):
        got = {k: v["kcal_per_100g"] for k, v in MODEL["spam_crops"].items()}
        self.assertEqual(got, LEGACY_MATLAB)

    def test_rice_bases(self):
        self.assertEqual(MODEL["spam_crops"]["RICE"]["mass_basis"], "paddy")
        self.assertEqual(MODEL["usda_psd_commodities"]["Rice"]["mass_basis"], "milled")


if __name__ == "__main__":
    unittest.main()
