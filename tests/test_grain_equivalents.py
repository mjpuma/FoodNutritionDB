import copy
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from foodnutrition.grain_equivalents import CATALOG, export, fsc_tables, load, multiplier, validate


class GrainRegistryTests(unittest.TestCase):
    def test_reference_uses_direction_not_calorie_ratio(self):
        by_code = {row["cropid"]: row for row in load()["items"]}
        self.assertEqual(by_code[20]["candidates"][0]["source_rate"], "0.9085")
        self.assertEqual(by_code[20]["candidates"][0]["factor"], "1.100715465052")
        self.assertEqual(multiplier("multiply", "0.67"), Decimal("0.67"))
        self.assertEqual(multiplier("identity", "1"), Decimal(1))
        self.assertAlmostEqual(100 * float(multiplier("divide", "0.9085")), 110.0715465)
        self.assertEqual(by_code[29]["candidates"], [])
        self.assertEqual(by_code[29]["review"]["status"], "blocked")

    def test_wrong_direction_and_unphysical_values_are_rejected(self):
        d = copy.deepcopy(load())
        bread = next(row for row in d["items"] if row["cropid"] == 20)
        bread["candidates"][0]["factor"] = "0.90"
        with self.assertRaisesRegex(ValueError, "contradicts"):
            validate(d)
        for v in ["NaN", "Inf", "-1", "0"]:
            with self.subTest(v=v), self.assertRaises(ValueError):
                multiplier("divide", v)
        with self.assertRaises(ValueError):
            multiplier("identity", "0.9")

    def test_checked_in_draft_cannot_be_exported_as_approved(self):
        with TemporaryDirectory() as td:
            target = Path(td) / "out"
            with self.assertRaisesRegex(ValueError, "No model-approved factors"):
                export(CATALOG, target)
            self.assertFalse(target.exists())
            r = export(CATALOG, target, allow_review_draft=True)
            self.assertEqual(r["status"], "review_draft")
            self.assertEqual(r["review_counts"]["vetted"], 0)
            self.assertEqual(r["grain_registry_sha256"], hashlib.sha256(CATALOG.read_bytes()).hexdigest())
            for file, digest in r["files"].items():
                self.assertEqual(digest, hashlib.sha256((target / file).read_bytes()).hexdigest())
            with (target/"conversion_review.csv").open() as fp:
                rows = list(csv.DictReader(fp))
                self.assertTrue(all(r["status"] == "blocked" and r["tonne_factor"] == "" for r in rows))
            with self.assertRaises(FileExistsError):
                export(CATALOG, target, allow_review_draft=True)

    def test_reviews_require_traceable_selection_and_generate_both_tables(self):
        d = copy.deepcopy(load())
        bread = next(row for row in d["items"] if row["cropid"] == 20)
        bread["review"].update(status="vetted", reviewed_by="Synthetic test only",
                               reviewed_on="2026-01-01", selected_candidate="not-real")
        with self.assertRaisesRegex(ValueError, "sourced candidate"):
            fsc_tables(d)
        bread["review"]["selected_candidate"] = "legacy-trade-bread-yield"
        factors, reviews = fsc_tables(d)  # Test fixture only; not a scientific approval.
        factor = next(row for row in factors if row["cropid"] == 20)
        review = next(row for row in reviews if row["cropid"] == 20)
        self.assertEqual(factor["tonne_factor"], review["tonne_factor"])
        self.assertEqual(review["operation"], "divide")
        self.assertEqual(review["source_rate"], "0.9085")
        self.assertEqual(review["product_form"], "bread")
        self.assertEqual(review["target_basis"], "wheat_grain_equivalent")

    def test_duplicates_and_primary_exclusions_are_rejected(self):
        d = copy.deepcopy(load())
        d["items"].append(d["items"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            validate(d)
        d = copy.deepcopy(load())
        wheat = next(row for row in d["items"] if row["cropid"] == 15)
        wheat["review"].update(status="excluded",reviewed_by="Synthetic test only",
                                reviewed_on="2026-01-01",source="https://example.com/test")
        with self.assertRaisesRegex(ValueError, "invalid exclusion"):
            validate(d)


if __name__ == "__main__":
    unittest.main()
