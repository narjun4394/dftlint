from __future__ import annotations

import json
from typing import Any

from .model import Report
from .rules import RULES


def render_text(report: Report, *, color: bool = False) -> str:
    del color
    counts = report.counts()
    lines = [
        f"DFTLint: {report.top}",
        (
            f"Sequential cells: {report.sequential_cells}  "
            f"Scan cells: {report.scan_cells}  "
            f"Findings: {len(report.findings)} "
            f"({counts['error']} errors, {counts['warning']} warnings)"
        ),
        "",
    ]
    for finding in report.findings:
        location = finding.module
        if finding.cell:
            location += f"/{finding.cell}"
        lines.append(
            f"{finding.severity.name:<7} {finding.rule_id} {location}: {finding.message}"
        )
        if finding.help:
            lines.append(f"          help: {finding.help}")
    if not report.findings:
        lines.append("No findings.")
    return "\n".join(lines) + "\n"


def render_json(report: Report) -> str:
    return json.dumps(report.to_dict(), indent=2) + "\n"


def _sarif_level(severity: str) -> str:
    return {"error": "error", "warning": "warning", "info": "note"}[severity]


def render_sarif(report: Report) -> str:
    rules: list[dict[str, Any]] = []
    for rule_id, rule in RULES.items():
        rules.append(
            {
                "id": rule_id,
                "name": rule["name"],
                "shortDescription": {"text": rule["description"]},
                "defaultConfiguration": {"level": _sarif_level(rule["severity"])},
            }
        )

    results = []
    for finding in report.findings:
        location_text = finding.module + (f"/{finding.cell}" if finding.cell else "")
        result: dict[str, Any] = {
            "ruleId": finding.rule_id,
            "level": _sarif_level(finding.severity.name.lower()),
            "message": {"text": finding.message},
            "locations": [
                {
                    "physicalLocation": {
                        "artifactLocation": {"uri": report.design},
                        "region": {"startLine": 1},
                    },
                    "logicalLocations": [{"fullyQualifiedName": location_text}],
                }
            ],
        }
        if finding.help:
            result["properties"] = {"help": finding.help}
        results.append(result)

    sarif = {
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "version": "2.1.0",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "DFTLint",
                        "informationUri": "https://github.com/narjun4394/dftlint",
                        "rules": rules,
                    }
                },
                "results": results,
            }
        ],
    }
    return json.dumps(sarif, indent=2) + "\n"
