from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import tomllib


@dataclass(frozen=True)
class Config:
    top: str | None = None
    controllable_clocks: frozenset[str] = field(default_factory=frozenset)
    controllable_resets: frozenset[str] = field(default_factory=frozenset)
    scan_enable_ports: tuple[str, ...] = ("scan_enable",)
    scan_in_ports: tuple[str, ...] = ("scan_in",)
    scan_out_ports: tuple[str, ...] = ("scan_out",)
    require_scan_ports: bool = False
    require_all_scan: bool = False
    allow_mixed_scan_clocks: bool = False


def _strings(table: dict, key: str, default: tuple[str, ...] = ()) -> tuple[str, ...]:
    value = table.get(key, default)
    if not isinstance(value, list | tuple) or not all(
        isinstance(item, str) for item in value
    ):
        raise ValueError(f"{key} must be an array of strings")
    return tuple(value)


def load_config(path: str | Path | None) -> Config:
    if path is None:
        return Config()

    with Path(path).open("rb") as config_file:
        data = tomllib.load(config_file)

    design = data.get("design", {})
    test = data.get("test", {})
    if not isinstance(design, dict) or not isinstance(test, dict):
        raise ValueError("[design] and [test] must be TOML tables")

    top = design.get("top")
    if top is not None and not isinstance(top, str):
        raise ValueError("design.top must be a string")

    return Config(
        top=top,
        controllable_clocks=frozenset(_strings(test, "controllable_clocks")),
        controllable_resets=frozenset(_strings(test, "controllable_resets")),
        scan_enable_ports=_strings(test, "scan_enable_ports", ("scan_enable",)),
        scan_in_ports=_strings(test, "scan_in_ports", ("scan_in",)),
        scan_out_ports=_strings(test, "scan_out_ports", ("scan_out",)),
        require_scan_ports=bool(test.get("require_scan_ports", False)),
        require_all_scan=bool(test.get("require_all_scan", False)),
        allow_mixed_scan_clocks=bool(test.get("allow_mixed_scan_clocks", False)),
    )
