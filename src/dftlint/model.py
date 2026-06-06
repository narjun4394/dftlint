from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import IntEnum
from typing import Any


class Severity(IntEnum):
    INFO = 1
    WARNING = 2
    ERROR = 3

    @classmethod
    def parse(cls, value: str) -> "Severity":
        try:
            return cls[value.upper()]
        except KeyError as exc:
            choices = ", ".join(item.name.lower() for item in cls)
            raise ValueError(f"unknown severity {value!r}; choose from {choices}") from exc


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: Severity
    message: str
    module: str
    cell: str | None = None
    net: str | None = None
    help: str | None = None

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["severity"] = self.severity.name.lower()
        return result


@dataclass
class Report:
    design: str
    top: str
    sequential_cells: int
    scan_cells: int
    findings: list[Finding] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def counts(self) -> dict[str, int]:
        return {
            severity.name.lower(): sum(
                finding.severity == severity for finding in self.findings
            )
            for severity in Severity
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "design": self.design,
            "top": self.top,
            "summary": {
                "sequential_cells": self.sequential_cells,
                "scan_cells": self.scan_cells,
                "findings": len(self.findings),
                **self.counts(),
            },
            "metadata": self.metadata,
            "findings": [finding.to_dict() for finding in self.findings],
        }
