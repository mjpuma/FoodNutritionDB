import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/report_model_energy.py"
spec = importlib.util.spec_from_file_location("energy", SCRIPT)
energy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(energy)
factors = json.loads(energy.FACTORS.read_text())

class EnergyTests(unittest.TestCase):
    def test_milled_rice_never_scaled_again(self):
        row = {"crop": "rice_milled", "production_loss_mt": "376958.080186509", "converged": "TRUE"}
        out = energy.annotate(row, "fsc", factors, "production_loss_mt", None)
        self.assertEqual(out["energy_recovery_fraction"], 1)
        self.assertAlmostEqual(out["energy_equivalent_kcal"], 1375896992680.758, places=2)
        self.assertEqual(out["energy_fdc_observation_id"], "1467262")
        self.assertEqual(out["production_loss_mt"], row["production_loss_mt"])

    def test_unqualified_rice_and_failed_run_are_not_converted(self):
        for row in ({"crop":"rice","production_loss_mt":"5"},
                    {"crop":"rice_milled","production_loss_mt":"5","converged":"FALSE"},
                    {"crop":"rice_milled","production_loss_mt":"NaN"}):
            self.assertEqual(energy.annotate(row,"fsc",factors,"production_loss_mt",None)["energy_equivalent_kcal"],"")

    def test_paddy_scenarios_and_uncertainty(self):
        row = {"crop":"rice","variable":"production","technology":"all","value":"9419707.85984558","iso3_clean":"KHM","is_residual":"False"}
        f = lambda r: energy.annotate(r,"watershed",factors,"value","watershed_rice_pilot")
        self.assertAlmostEqual(f(row)["energy_equivalent_kcal"],20972979549946.184,places=1)
        self.assertEqual(f(dict(row,value="0"))["energy_equivalent_kcal"],0)
        self.assertEqual(f(dict(row,iso3_clean="VNM"))["energy_equivalent_kcal"],"")
        self.assertEqual(f(dict(row,is_residual="TRUE"))["energy_status"],"unassigned_boundary_residual")

    def test_agrichter_production_not_loss(self):
        row = {"crop":"wheat","item_code":"15","production_unit":"t","production_t":"14250000","presence":"production_value","role":"national_or_territorial_production_not_an_event_loss"}
        f = lambda r: energy.annotate(r,"agrichter",factors,"production_t",None)
        self.assertEqual(f(row)["energy_equivalent_kcal"],46597500000000)
        self.assertEqual(f(row)["energy_status"],"illustrative_national_production_not_event_loss")
        self.assertEqual(f(dict(row,crop="rice_paddy",item_code="27"))["energy_equivalent_kcal"],"")
        self.assertEqual(f(dict(row,production_unit="kcal"))["energy_equivalent_kcal"],"")

    def test_virtualwater_counts_one_shipment_not_each_water_type(self):
        r = dict(ReporterISO3="USA", PartnerISO3="JPN", cropid="56",year="1998",element="Export Quantity",value="14014029",Extraction_Rate="1",value_primary="14014029000")
        water = [dict(r,Water_Type=t) for t in ("Blue_Irrigated","Green_Irrigated","Green_Rainfed")]
        shipped, = energy.unique_shipments(water)
        self.assertEqual(shipped["source_water_rows"],3)
        out = energy.annotate(shipped, "virtualwater", factors, "value", None)
        self.assertEqual(out["energy_input_t"],14014029)
        self.assertEqual(out["energy_equivalent_kcal"],51151205850000)
        with self.assertRaises(ValueError):
            energy.unique_shipments([*water,water[0]])
        with self.assertRaises(ValueError):
            energy.unique_shipments([dict(water[0],value_primary="1")])

    def test_input_protection_and_units(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d)/"in.csv", Path(d)/"out.csv"
            src.write_text("crop,production_loss_mt\nrice_milled,2\n")
            for target, column in ((src,None),(dst,"production_loss_kcal")):
                with self.assertRaises(ValueError):
                    energy.report("fsc",src,target,column)
            energy.report("fsc",src,dst)
            with dst.open(newline="") as handle:
                row = next(csv.DictReader(handle))
            self.assertEqual(float(row["energy_equivalent_kcal"]),7300000)

if __name__ == "__main__":
    unittest.main()
