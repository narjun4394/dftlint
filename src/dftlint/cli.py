from __future__ import annotations

import argparse
from pathlib import Path
import sys

from . import __version__
from .analyzer import analyze_design
from .config import load_config
from .model import Severity
from .reports import render_json, render_sarif, render_text
from .rules import RULES


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dftlint",
        description="Find DFT problems in Yosys JSON netlists.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze = subparsers.add_parser("analyze", help="analyze a Yosys JSON design")
    analyze.add_argument("design", help="path to Yosys JSON")
    analyze.add_argument("--config", help="path to DFTLint TOML configuration")
    analyze.add_argument("--top", help="top module, overriding the configuration")
    analyze.add_argument(
        "--format",
        choices=("text", "json", "sarif"),
        default="text",
        help="report format (default: text)",
    )
    analyze.add_argument("--output", help="write report to this path instead of stdout")
    analyze.add_argument(
        "--fail-on",
        choices=("none", "warning", "error"),
        default="error",
        help="minimum finding severity that causes exit code 1 (default: error)",
    )

    subparsers.add_parser("rules", help="list implemented DFTLint rules")
    return parser


def _run_analyze(args: argparse.Namespace) -> int:
    config = load_config(args.config)
    report = analyze_design(args.design, config, top=args.top)
    renderer = {"text": render_text, "json": render_json, "sarif": render_sarif}[args.format]
    rendered = renderer(report)

    if args.output:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)

    if args.fail_on == "none":
        return 0
    threshold = Severity.parse(args.fail_on)
    return int(any(finding.severity >= threshold for finding in report.findings))


def _run_rules() -> int:
    for rule_id, rule in RULES.items():
        print(f"{rule_id} {rule['severity']:<7} {rule['name']}: {rule['description']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "analyze":
            return _run_analyze(args)
        if args.command == "rules":
            return _run_rules()
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    return 2
