"""Rule catalog exposed by the CLI and report formats."""

RULES = {
    "DFT001": {
        "name": "uncontrolled-clock",
        "severity": "error",
        "description": "A sequential cell clock is not listed as test-controllable.",
    },
    "DFT002": {
        "name": "uncontrolled-reset",
        "severity": "warning",
        "description": "A sequential cell asynchronous reset is not test-controllable.",
    },
    "DFT003": {
        "name": "unknown-sequential-interface",
        "severity": "warning",
        "description": "A sequential cell has no recognized clock pin.",
    },
    "DFT004": {
        "name": "missing-scan-port",
        "severity": "error",
        "description": "A required top-level scan port is missing.",
    },
    "DFT005": {
        "name": "non-scan-sequential-cell",
        "severity": "warning",
        "description": "A sequential cell is not a recognized scan cell.",
    },
    "DFT006": {
        "name": "tied-scan-control",
        "severity": "error",
        "description": "A scan input or scan-enable pin is tied to a constant.",
    },
    "DFT007": {
        "name": "mixed-scan-clocks",
        "severity": "warning",
        "description": "A scan chain uses more than one clock net.",
    },
    "DFT008": {
        "name": "orphan-scan-input",
        "severity": "error",
        "description": "A scan cell input is not driven by a scan input or scan cell.",
    },
    "DFT009": {
        "name": "orphan-scan-output",
        "severity": "error",
        "description": "A scan cell output does not reach another scan cell or scan output.",
    },
}
