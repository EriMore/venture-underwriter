import importlib.util
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
SCRIPT = ROOT / "skills" / "underwrite-startup" / "scripts" / "underwriting_cli.py"
SPEC = importlib.util.spec_from_file_location("underwriting_cli", SCRIPT)
underwriting = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(underwriting)


class UnderwritingCliTests(unittest.TestCase):
    def fixture(self, name):
        return json.loads((FIXTURES / name).read_text(encoding="utf-8"))

    def test_startup_case_contract(self):
        errors, warnings = underwriting.validate_case(self.fixture("minimal-case.json"), strict=True)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)

    def test_score_is_confidence_adjusted(self):
        result = underwriting.score_model(self.fixture("scorecard.json"))
        self.assertLess(result["confidence_adjusted_score_0_to_5"], result["raw_weighted_score_0_to_5"])
        self.assertNotEqual(result["analytical_band"], "fatal_gate_fail")

    def test_required_gate_overrides_score_band(self):
        model = self.fixture("scorecard.json")
        model["gates"][0]["status"] = "fail"
        self.assertEqual(underwriting.score_model(model)["analytical_band"], "fatal_gate_fail")

    def test_returns_reconcile(self):
        result = underwriting.returns_model(self.fixture("scenarios.json"))
        self.assertGreater(result["expected_proceeds"], 0)
        self.assertAlmostEqual(result["expected_gross_moic"], result["expected_proceeds"] / result["probability_weighted_invested_capital"], places=5)

    def test_probability_must_sum_to_one(self):
        model = self.fixture("scenarios.json")
        model["scenarios"][0]["probability"] = 0.5
        with self.assertRaises(underwriting.UnderwritingError):
            underwriting.returns_model(model)

    def test_waterfall_reconciles_to_exit_value(self):
        result = underwriting.waterfall_model(self.fixture("waterfall.json"))
        self.assertAlmostEqual(result["reconciled_total"], result["exit_equity_value"], places=2)

    def test_cohort_retention(self):
        result = underwriting.cohorts_model(FIXTURES / "cohorts.csv")
        self.assertEqual(result["rows"][1]["retention"], 0.8)
        self.assertEqual(result["warnings"], [])

    def test_evidence_audit(self):
        result = underwriting.evidence_audit(self.fixture("evidence.json"), date(2026, 8, 10))
        self.assertEqual(result["finding_counts"], {})


if __name__ == "__main__":
    unittest.main()
