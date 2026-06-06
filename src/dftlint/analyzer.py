from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterable

from .config import Config
from .model import Finding, Report, Severity

Bit = int | str

CLOCK_PINS = ("CLK", "CK", "C", "GCLK")
RESET_PINS = ("ARST", "RESET", "RESETN", "RST", "RN", "CDN", "CLR")
SCAN_ENABLE_PINS = ("SE", "SCE", "SCANEN", "SCAN_EN", "SCAN_ENABLE")
SCAN_INPUT_PINS = ("SI", "SCANIN", "SCAN_IN")
OUTPUT_PINS = ("Q", "QN")


def _normal(value: str) -> str:
    return value.lstrip("\\").upper()


def _is_sequential(cell_type: str) -> bool:
    normalized = _normal(cell_type)
    return "DFF" in normalized or "LATCH" in normalized


def _is_scan(cell_type: str) -> bool:
    normalized = _normal(cell_type)
    # Yosys uses $sdff for a synchronous-reset DFF, not a scan DFF.
    return "SCAN" in normalized or ("SDFF" in normalized and not normalized.startswith("$"))


def _pin(connections: dict[str, list[Bit]], candidates: Iterable[str]) -> list[Bit] | None:
    by_name = {_normal(name): bits for name, bits in connections.items()}
    for candidate in candidates:
        if candidate in by_name:
            return by_name[candidate]
    return None


def _first_bit(bits: list[Bit] | None) -> Bit | None:
    return bits[0] if bits else None


def _is_constant(bit: Bit | None) -> bool:
    return isinstance(bit, str) and bit.lower() in {"0", "1", "x", "z"}


class NetIndex:
    def __init__(self, module: dict[str, Any]):
        self.aliases: dict[Bit, set[str]] = {}
        self.port_bits: dict[str, set[Bit]] = {}
        for name, port in module.get("ports", {}).items():
            bits = set(port.get("bits", []))
            self.port_bits[name] = bits
            for bit in bits:
                self.aliases.setdefault(bit, set()).add(name)
        for name, net in module.get("netnames", {}).items():
            for bit in net.get("bits", []):
                self.aliases.setdefault(bit, set()).add(name)

    def names(self, bit: Bit | None) -> set[str]:
        if bit is None:
            return set()
        if _is_constant(bit):
            return {str(bit)}
        return self.aliases.get(bit, {f"<bit {bit}>"})

    def name(self, bit: Bit | None) -> str:
        names = self.names(bit)
        return min(names, key=lambda item: (item.startswith("$"), len(item), item))

    def matches(self, bit: Bit | None, configured_names: Iterable[str]) -> bool:
        return bool(self.names(bit).intersection(configured_names))

    def port_matches(self, bit: Bit | None, port_names: Iterable[str]) -> bool:
        return any(bit in self.port_bits.get(name, set()) for name in port_names)


def _finding(
    rule_id: str,
    severity: Severity,
    message: str,
    module: str,
    *,
    cell: str | None = None,
    net: str | None = None,
    help: str | None = None,
) -> Finding:
    return Finding(rule_id, severity, message, module, cell, net, help)


def analyze_design(
    design_path: str | Path,
    config: Config | None = None,
    *,
    top: str | None = None,
) -> Report:
    config = config or Config()
    path = Path(design_path)
    with path.open(encoding="utf-8") as design_file:
        design = json.load(design_file)

    modules = design.get("modules")
    if not isinstance(modules, dict) or not modules:
        raise ValueError("input is not a Yosys JSON design with at least one module")

    selected_top = top or config.top
    if selected_top is None:
        selected_top = next(iter(modules)) if len(modules) == 1 else None
    if selected_top is None:
        choices = ", ".join(sorted(modules))
        raise ValueError(f"design has multiple modules; select --top from: {choices}")
    if selected_top not in modules:
        raise ValueError(f"top module {selected_top!r} is not present in the design")

    module = modules[selected_top]
    cells = module.get("cells", {})
    index = NetIndex(module)
    sequential = {
        name: cell for name, cell in cells.items() if _is_sequential(cell.get("type", ""))
    }
    scan = {
        name: cell for name, cell in sequential.items() if _is_scan(cell.get("type", ""))
    }
    findings: list[Finding] = []

    if config.require_scan_ports:
        required_groups = (
            ("scan enable", config.scan_enable_ports),
            ("scan input", config.scan_in_ports),
            ("scan output", config.scan_out_ports),
        )
        ports = module.get("ports", {})
        for label, candidates in required_groups:
            if not any(candidate in ports for candidate in candidates):
                findings.append(
                    _finding(
                        "DFT004",
                        Severity.ERROR,
                        f"Missing required top-level {label} port; expected one of {', '.join(candidates)}.",
                        selected_top,
                        help=f"Add a top-level {label} port or update the configured port names.",
                    )
                )

    for cell_name, cell in sequential.items():
        connections = cell.get("connections", {})
        clock = _first_bit(_pin(connections, CLOCK_PINS))
        reset = _first_bit(_pin(connections, RESET_PINS))

        if clock is None:
            findings.append(
                _finding(
                    "DFT003",
                    Severity.WARNING,
                    f"Sequential cell {cell_name} has no recognized clock pin.",
                    selected_top,
                    cell=cell_name,
                    help="Add the cell interface to DFTLint or normalize it before analysis.",
                )
            )
        elif config.controllable_clocks and not index.matches(
            clock, config.controllable_clocks
        ):
            findings.append(
                _finding(
                    "DFT001",
                    Severity.ERROR,
                    f"Clock {index.name(clock)} on {cell_name} is not test-controllable.",
                    selected_top,
                    cell=cell_name,
                    net=index.name(clock),
                    help="Route the clock through test control or list the controlled net in controllable_clocks.",
                )
            )

        if (
            reset is not None
            and not _is_constant(reset)
            and config.controllable_resets
            and not index.matches(reset, config.controllable_resets)
        ):
            findings.append(
                _finding(
                    "DFT002",
                    Severity.WARNING,
                    f"Reset {index.name(reset)} on {cell_name} is not test-controllable.",
                    selected_top,
                    cell=cell_name,
                    net=index.name(reset),
                    help="Provide a test-mode reset control or list the controlled reset net.",
                )
            )

        if config.require_all_scan and cell_name not in scan:
            findings.append(
                _finding(
                    "DFT005",
                    Severity.WARNING,
                    f"Sequential cell {cell_name} ({cell.get('type')}) is not a recognized scan cell.",
                    selected_top,
                    cell=cell_name,
                    help="Replace it with a scan-capable cell or document the exclusion.",
                )
            )

    scan_clocks: dict[Bit, list[str]] = {}
    scan_inputs: dict[Bit, list[str]] = {}
    scan_outputs: dict[Bit, list[str]] = {}

    for cell_name, cell in scan.items():
        connections = cell.get("connections", {})
        clock = _first_bit(_pin(connections, CLOCK_PINS))
        scan_enable = _first_bit(_pin(connections, SCAN_ENABLE_PINS))
        scan_input = _first_bit(_pin(connections, SCAN_INPUT_PINS))
        scan_output = _first_bit(_pin(connections, OUTPUT_PINS))

        if clock is not None:
            scan_clocks.setdefault(clock, []).append(cell_name)
        if scan_input is not None:
            scan_inputs.setdefault(scan_input, []).append(cell_name)
        if scan_output is not None:
            scan_outputs.setdefault(scan_output, []).append(cell_name)

        for label, bit in (("scan-enable", scan_enable), ("scan-input", scan_input)):
            if bit is None or _is_constant(bit):
                findings.append(
                    _finding(
                        "DFT006",
                        Severity.ERROR,
                        f"{label.capitalize()} on {cell_name} is missing or tied to {bit}.",
                        selected_top,
                        cell=cell_name,
                        net=index.name(bit) if bit is not None else None,
                        help=f"Connect the {label} pin to a controllable scan signal.",
                    )
                )

    if len(scan_clocks) > 1 and not config.allow_mixed_scan_clocks:
        clock_names = ", ".join(index.name(bit) for bit in scan_clocks)
        findings.append(
            _finding(
                "DFT007",
                Severity.WARNING,
                f"Scan cells use multiple clock nets: {clock_names}.",
                selected_top,
                help="Split chains by clock domain or explicitly allow mixed scan clocks.",
            )
        )

    for bit, consumers in scan_inputs.items():
        if _is_constant(bit):
            continue
        if bit not in scan_outputs and not index.port_matches(bit, config.scan_in_ports):
            for cell_name in consumers:
                findings.append(
                    _finding(
                        "DFT008",
                        Severity.ERROR,
                        f"Scan input {index.name(bit)} on {cell_name} has no scan predecessor.",
                        selected_top,
                        cell=cell_name,
                        net=index.name(bit),
                        help="Drive it from a configured scan input port or a preceding scan cell.",
                    )
                )

    for bit, producers in scan_outputs.items():
        if bit not in scan_inputs and not index.port_matches(bit, config.scan_out_ports):
            for cell_name in producers:
                findings.append(
                    _finding(
                        "DFT009",
                        Severity.ERROR,
                        f"Scan output {index.name(bit)} on {cell_name} has no scan successor.",
                        selected_top,
                        cell=cell_name,
                        net=index.name(bit),
                        help="Connect it to a following scan cell or a configured scan output port.",
                    )
                )

    findings.sort(key=lambda item: (-item.severity, item.rule_id, item.cell or ""))
    return Report(
        design=str(path),
        top=selected_top,
        sequential_cells=len(sequential),
        scan_cells=len(scan),
        findings=findings,
        metadata={"modules": len(modules), "cells": len(cells)},
    )
