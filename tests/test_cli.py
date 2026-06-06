from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json
import tempfile
import unittest

from dftlint.cli import main


ROOT = Path(__file__).parents[1]


class CliTests(unittest.TestCase):
    def arguments(self, example: str) -> list[str]:
        directory = ROOT / "examples" / example
        return [
            "analyze",
            str(directory / "design.json"),
            "--config",
            str(directory / "config.toml"),
        ]

    def test_good_example_exits_cleanly(self):
        with redirect_stdout(StringIO()):
            exit_code = main(self.arguments("good_scan"))

        self.assertEqual(exit_code, 0)

    def test_broken_example_fails_on_error(self):
        with redirect_stdout(StringIO()):
            exit_code = main(self.arguments("broken_scan"))

        self.assertEqual(exit_code, 1)

    def test_json_output_file(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory) / "report.json"
            args = self.arguments("broken_scan") + [
                "--format",
                "json",
                "--output",
                str(output),
                "--fail-on",
                "none",
            ]

            exit_code = main(args)
            report = json.loads(output.read_text(encoding="utf-8"))

        self.assertEqual(exit_code, 0)
        self.assertEqual(report["top"], "broken_scan")


if __name__ == "__main__":
    unittest.main()
