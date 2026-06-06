from pathlib import Path
import unittest

from dftlint import analyze_design, load_config
from dftlint.analyzer import _is_scan


ROOT = Path(__file__).parents[1]


class AnalyzerTests(unittest.TestCase):
    def analyze_example(self, name: str):
        example = ROOT / "examples" / name
        return analyze_design(example / "design.json", load_config(example / "config.toml"))

    def test_good_scan_chain_has_no_findings(self):
        report = self.analyze_example("good_scan")

        self.assertEqual(report.sequential_cells, 2)
        self.assertEqual(report.scan_cells, 2)
        self.assertEqual(report.findings, [])

    def test_broken_scan_chain_reports_expected_rule_families(self):
        report = self.analyze_example("broken_scan")
        rule_ids = {finding.rule_id for finding in report.findings}

        self.assertEqual(report.sequential_cells, 2)
        self.assertEqual(report.scan_cells, 1)
        self.assertTrue(
            {"DFT001", "DFT002", "DFT004", "DFT005", "DFT006", "DFT009"}
            <= rule_ids
        )

    def test_report_is_serializable(self):
        report = self.analyze_example("broken_scan")
        serialized = report.to_dict()

        self.assertEqual(serialized["top"], "broken_scan")
        self.assertGreater(serialized["summary"]["error"], 0)
        self.assertIsInstance(serialized["findings"], list)

    def test_yosys_synchronous_reset_dff_is_not_mistaken_for_scan(self):
        self.assertFalse(_is_scan("$sdff"))
        self.assertFalse(_is_scan("$_SDFF_PP0_"))
        self.assertTrue(_is_scan("SDFF_X1"))
        self.assertTrue(_is_scan("SCAN_DFF"))


if __name__ == "__main__":
    unittest.main()
