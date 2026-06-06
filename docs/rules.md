# Rules

DFTLint's first rules intentionally focus on structural problems that can be
explained clearly. It is a quality gate, not a replacement for production DFT
signoff.

| ID | Default severity | Name | What it detects |
|---|---|---|---|
| DFT001 | error | uncontrolled-clock | Sequential cell clock is not listed as test-controllable |
| DFT002 | warning | uncontrolled-reset | Asynchronous reset is not listed as test-controllable |
| DFT003 | warning | unknown-sequential-interface | Sequential-looking cell has no recognized clock pin |
| DFT004 | error | missing-scan-port | Required top-level scan control or data port is missing |
| DFT005 | warning | non-scan-sequential-cell | Sequential cell is not a recognized scan cell |
| DFT006 | error | tied-scan-control | Scan input or scan enable is missing or tied to a constant |
| DFT007 | warning | mixed-scan-clocks | Scan cells use more than one clock net |
| DFT008 | error | orphan-scan-input | Scan input has no external or scan-cell predecessor |
| DFT009 | error | orphan-scan-output | Scan output has no scan-cell successor or external output |

## Cell Recognition

The MVP recognizes a cell as sequential when its type contains `DFF` or
`LATCH`. It recognizes scan cells when their type contains `SDFF` or `SCAN`.

Recognized pin names:

- Clock: `CLK`, `CK`, `C`, `GCLK`
- Reset: `ARST`, `RESET`, `RESETN`, `RST`, `RN`, `CDN`, `CLR`
- Scan enable: `SE`, `SCE`, `SCANEN`, `SCAN_EN`, `SCAN_ENABLE`
- Scan input: `SI`, `SCANIN`, `SCAN_IN`
- Scan output: `Q`, `QN`

Library-specific cell and pin maps are planned for a later release.
