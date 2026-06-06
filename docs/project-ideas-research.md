# Open-Source Project Ideas for a Hardware / DFT Engineer

Date: June 6, 2026

## The Recommendation

Build **DFTLint**, an open-source DFT readiness analyzer and scan-chain quality
reporter.

Think of it as **Clang-Tidy plus Codecov for DFT**:

- Run it before scan insertion to find RTL and netlist structures that will cause
  testability problems.
- Run it after scan insertion to audit chain quality, connectivity, balance, and
  clock/reset risks.
- Produce a useful CLI report, machine-readable JSON/SARIF, and a static HTML
  dashboard.
- Add a GitHub Action so every hardware pull request gets a DFT quality check.

This is the best first project because it uses real DFT judgment, has a narrow
and demoable first version, and builds on existing open-source engines instead
of trying to replace commercial ATPG tools.

Working repo name: `dftlint`

One-line pitch:

> Find DFT problems before they become expensive scan-insertion and ATPG
> problems.

## Why This Opportunity Exists

The open-source hardware ecosystem now has increasingly capable engines:

- OpenROAD has a DFT module with scan replacement, scan planning, and scan-chain
  stitching.
- Yosys provides a reusable RTL synthesis framework and intermediate
  representation.
- Verilator exposes JSON that can be used by custom tools.
- Surelog and UHDM expose SystemVerilog parsing and elaboration APIs.
- YosysHQ provides formal, equivalence, and mutation-coverage tools.
- CHIPS Alliance launched the SV Tools Project in March 2026 to make open-source
  SystemVerilog and UVM tooling more coherent.

But the user experience around these engines is still weak. Engineers need
clear reports that answer:

- What is wrong?
- Where is it?
- Why does it matter?
- What should I change?
- Did this pull request make testability better or worse?

### Industry signals

1. OpenROAD says its mission is to reduce cost, expertise, schedule, and risk
   barriers in chip implementation. It reports use in more than 600
   silicon-ready tapeouts.
2. OpenROAD's current DFT documentation explicitly lists missing scan
   optimization, no user-defined scan path, limited existing-port support, and
   one-bit-cell-only support.
3. The open OpenROAD request for broader DFT support asks for scan compression,
   ATPG, fault grading, and a practically usable open-source flow.
4. AUCOHL's Fault proves there is demand for an open-source DFT flow, but some
   bundled ATPG components have non-commercial restrictions.
5. OpenTitan treats fault injection and security-countermeasure verification as
   signoff concerns, including generated test plans and formal checks.
6. OpenHW and RISC-V projects treat reusable, high-quality verification
   infrastructure as a core part of open hardware.

### Key insight

Do not start by building a full ATPG engine.

Start with the missing quality and diagnostics layer around the engines that
already exist. It is easier to ship, easier to demonstrate, useful to more
people, and creates a natural path toward deeper DFT features later.

## Ranked Idea Scorecard

Scoring is 1 to 5. Total is out of 25.

| Rank | Project | DFT fit | Pain | Distinct | Demo | Feasible | Total |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 | DFTLint: DFT readiness and scan QA | 5 | 5 | 4 | 5 | 4 | 23 |
| 2 | TraceDiff: waveform regression triage | 3 | 5 | 4 | 5 | 4 | 21 |
| 3 | FaultBench: RTL fault-injection campaigns | 4 | 5 | 4 | 5 | 3 | 21 |
| 4 | SDC Doctor: timing-constraint quality gate | 3 | 5 | 4 | 4 | 4 | 20 |
| 5 | CDC Atlas: clock/reset crossing explorer | 4 | 5 | 3 | 5 | 3 | 20 |
| 6 | ChainCraft: physical scan-chain optimizer | 5 | 4 | 4 | 4 | 2 | 19 |
| 7 | BoundaryLab: modern boundary-scan workbench | 4 | 4 | 3 | 5 | 3 | 19 |
| 8 | ToggleMap: pull-request power regression map | 2 | 4 | 3 | 5 | 4 | 18 |
| 9 | SecCM Verify: security countermeasure checker | 4 | 4 | 4 | 4 | 2 | 18 |
| 10 | Silicon CI Kit: reusable hardware CI workflows | 3 | 4 | 2 | 5 | 4 | 18 |
| 11 | SV Compatibility Radar: tool support dashboard | 2 | 4 | 2 | 5 | 4 | 17 |
| 12 | LabGrid: FPGA and board-test lab scheduler | 3 | 4 | 3 | 4 | 2 | 16 |

## The Twelve Ideas

### 1. DFTLint

**Problem:** Testability problems are often found late, after synthesis or scan
insertion, when they are slower to diagnose and more expensive to fix.

**Build:** Analyze RTL or a synthesized netlist and produce actionable DFT
readiness and scan-quality findings.

**First checks:**

- Flop inventory and scan eligibility
- Non-scan flop classification
- Clock and reset domain inventory
- Uncontrollable clock and reset paths
- Clock-gating test-control checks
- Scan-enable connectivity checks
- Chain-length balance
- Mixed-edge and mixed-clock chain warnings
- Scan input/output connectivity
- Estimated physical wirelength when DEF is available

**Best demo:** Introduce three DFT mistakes into PicoRV32 or Ibex, run DFTLint,
and show exact GitHub annotations plus an HTML report.

**Build on:** Yosys JSON, OpenROAD DFT, OpenDB/DEF, SARIF, Graphviz.

### 2. TraceDiff

**Problem:** When a hardware regression fails, engineers manually inspect large
waveforms to find the first meaningful divergence.

**Build:** Compare two VCD/FST traces, identify the first divergence, rank likely
root-cause signals, and generate a shareable HTML report.

**Differentiator:** Existing waveform viewers display traces. TraceDiff explains
what changed and points reviewers to the likely source cone.

**Best demo:** A passing and failing CPU test where the tool finds the first
wrong architectural event and traces it back to a control signal.

**Build on:** VCD/FST parsers, Verilator JSON, Yosys connectivity, WaveDrom.

### 3. FaultBench

**Problem:** Fault-injection verification is powerful but difficult to configure,
repeat, measure, and review.

**Build:** A campaign manager for RTL fault injection. Users declare targets,
fault models, safety properties, and workloads. FaultBench runs experiments and
reports detection latency, escaped faults, and vulnerable logic.

**Differentiator:** YosysHQ MCY focuses on mutation coverage. FaultBench would
focus on security and safety fault campaigns with explicit threat models and
countermeasure effectiveness.

**Best demo:** Inject faults into a hardened FSM and compare an unhardened and
hardened implementation.

**Build on:** Yosys, MCY concepts, cocotb, Verilator, SymbiYosys.

### 4. SDC Doctor

**Problem:** Weak or incorrect timing constraints can make timing reports look
clean while leaving real paths unconstrained or incorrectly exempted.

**Build:** Parse SDC plus OpenSTA/OpenROAD results and report unconstrained
endpoints, suspicious false paths, broad asynchronous clock groups, missing IO
delays, and constraint changes between pull requests.

**Best demo:** A design that falsely passes timing until SDC Doctor exposes an
unconstrained endpoint.

**Build on:** OpenSTA, OpenROAD, SDC parsing, SARIF.

### 5. CDC Atlas

**Problem:** Clock-domain and reset-domain crossings are difficult to understand,
and commercial CDC tools are expensive.

**Build:** A structural CDC/RDC analyzer with a visual domain map, synchronizer
recognition, waiver files, and focused checks for missing synchronizers,
multi-bit crossings, and reconvergence.

**Risk:** CDC tools become noisy quickly. Start as an explorer and reviewer, not
as a signoff replacement.

**Best demo:** Analyze Caliptra or a small multi-clock SoC and show crossings,
recognized synchronizers, and reviewed waivers.

**Build on:** Yosys or UHDM, graph analysis, formal checks.

### 6. ChainCraft

**Problem:** OpenROAD can stitch scan chains, but scan optimization is currently
listed as not implemented.

**Build:** A physical scan-chain optimization experiment that reduces wirelength
while respecting chain length, clock, edge, and domain constraints.

**Best demo:** Before-and-after scan-chain routes and wirelength metrics in the
OpenROAD GUI.

**Build on:** OpenROAD DFT, OpenDB, placement data.

**Risk:** Harder first contribution because it needs deeper OpenROAD C++ work and
quality-of-results validation across many designs.

### 7. BoundaryLab

**Problem:** Open-source boundary-scan tools exist, but the experience is
fragmented and often tied to old desktop interfaces.

**Build:** A cross-platform browser UI and Python API for JTAG chain discovery,
BSDL visualization, SAMPLE/EXTEST experiments, and board interconnect tests.

**Best demo:** Connect an inexpensive FTDI probe to a development board, discover
the chain, visualize pins, and test an SPI or GPIO connection.

**Build on:** OpenOCD, UrJTAG, PyJTAGBS, BSDL parsing.

### 8. ToggleMap

**Problem:** Engineers usually discover power regressions late, after a larger
implementation run.

**Build:** Compare simulation activity between commits, map toggle changes onto
RTL hierarchy, and comment on pull requests with the largest power-risk changes.

**Best demo:** A small RTL change accidentally increases unnecessary switching,
and ToggleMap highlights the affected hierarchy.

**Build on:** VCD/FST, Yosys hierarchy, OpenSTA/OpenROAD power analysis.

### 9. SecCM Verify

**Problem:** Security countermeasures such as sparse FSMs, redundant counters,
and alert propagation need specialized verification.

**Build:** Detect common security-countermeasure structures and generate or run
focused formal fault-injection checks.

**Best demo:** Verify that injected illegal states always cause an alert within a
configured number of cycles.

**Build on:** OpenTitan's public security design patterns, Yosys, SymbiYosys.

**Risk:** Requires careful threat-model language. It must not claim security
signoff.

### 10. Silicon CI Kit

**Problem:** Every open-source hardware project rebuilds similar CI workflows for
lint, simulation, formal, synthesis, and artifact reporting.

**Build:** Reusable GitHub Actions and result publishers for Verilator, Verible,
Yosys, SymbiYosys, cocotb, and OpenROAD.

**Best demo:** Add one workflow file to a small RTL repo and get PR annotations,
waveform artifacts, synthesis metrics, and formal results.

**Differentiator:** Make results pleasant to review, rather than only wrapping
tool installation.

### 11. SV Compatibility Radar

**Problem:** SystemVerilog support differs across tools, and users struggle to
know which constructs are portable.

**Build:** A searchable dashboard and CI tool that maps a project's language
features against open-source simulator, parser, linter, and synthesis support.

**Build on:** CHIPS Alliance `sv-tests`, Surelog, Verilator, Verible, Synlig.

**Best demo:** Analyze an RTL repository and explain which features prevent it
from working in a selected open-source flow.

### 12. LabGrid

**Problem:** Shared FPGA and board-test labs become unreliable when jobs collide,
boards get stuck, or failures are caused by lab hardware rather than RTL.

**Build:** A lightweight scheduler and health monitor for remote FPGA boards and
JTAG-connected devices.

**Best demo:** Queue jobs from GitHub Actions, reserve a board, recover it after a
failed test, and publish logs plus health history.

**Build on:** OpenOCD, lab USB control, GitHub Actions, existing board scripts.

## DFTLint Product Brief

### Target users

- DFT engineers experimenting with OpenROAD or open-source flows
- RTL designers who need to make blocks scan-friendly
- Physical-design engineers auditing scan-chain quality
- Universities teaching DFT
- Open-source silicon projects that need automated quality gates

### Narrow first version

Input:

- Synthesized Verilog netlist
- Liberty file
- Optional SDC
- Optional DEF
- A small YAML configuration file describing test clocks, scan controls, and
  allowed exclusions

Output:

- Human-readable terminal report
- JSON report for scripting
- SARIF report for GitHub code scanning annotations
- Static HTML report with summaries and diagrams

Initial rule set:

1. List sequential cells and classify scan eligibility.
2. Detect flops whose clocks are not controllable in test mode.
3. Detect resets that cannot be controlled or masked in test mode.
4. Check scan enable, scan input, and scan output connectivity.
5. Report mixed-clock and mixed-edge chain composition.
6. Report chain imbalance.
7. Report excluded or non-scan cells with reasons.
8. With DEF, estimate scan-chain wirelength and highlight outliers.

### Explicitly not in version 1

- ATPG generation
- Scan compression
- Memory BIST
- IEEE 1687 support
- Commercial-tool file-format compatibility
- Signoff claims
- Automatic RTL repair

### Suggested architecture

```text
Verilog + Liberty + SDC + DEF
             |
        Existing parsers
   Yosys JSON / OpenROAD DB
             |
        DFTLint rule engine
             |
   CLI + JSON + SARIF + HTML
             |
       GitHub Action / CI
```

### Eight-week build path

**Week 1:** Repository, examples, netlist ingestion, sequential-cell inventory.

**Week 2:** Clock/reset controllability checks and a useful CLI report.

**Week 3:** Scan-chain model and connectivity checks.

**Week 4:** JSON, SARIF, GitHub Action, and regression tests.

**Week 5:** Static HTML dashboard and chain visualizations.

**Week 6:** Optional DEF ingestion and physical wirelength estimates.

**Week 7:** Run against three public designs and tune false positives.

**Week 8:** Documentation, demo video, release, and upstream discussion.

### Initial GitHub issues

1. Define the DFTLint rule schema and finding severity model.
2. Import a synthesized netlist through Yosys JSON.
3. Inventory sequential cells and clock/reset signals.
4. Add rule: sequential cell clock is not test-controllable.
5. Add rule: asynchronous reset is not test-controllable.
6. Add rule: scan chain is unbalanced.
7. Add rule: scan input/output is disconnected.
8. Export findings as JSON.
9. Export findings as SARIF for GitHub.
10. Build a static HTML summary report.
11. Add PicoRV32 example with intentional DFT violations.
12. Add OpenROAD scan-chain import experiment.
13. Add DEF-based scan wirelength estimate.
14. Publish first tagged release.

### GitHub README opening

```markdown
# DFTLint

DFTLint finds testability problems in digital designs before they become
expensive scan-insertion and ATPG problems.

It analyzes synthesized netlists and optional physical-design data, then
produces actionable CLI, JSON, SARIF, and HTML reports for local use and CI.

> Status: early development. DFTLint is a quality and learning tool, not a
> replacement for production DFT signoff.
```

### Success metrics

- A new user can run the first example in under 10 minutes.
- Every finding includes location, explanation, and suggested next action.
- The demo catches at least five intentional DFT problems in a public design.
- The GitHub Action posts useful pull-request annotations.
- At least one OpenROAD, OpenLane, Yosys, or university user tries it and gives
  feedback.

## Best Alternative Paths

Choose **TraceDiff** instead when the goal is maximum GitHub reach across RTL,
verification, FPGA, and DFT engineers.

Choose **FaultBench** instead when the goal is deeper security-verification work
and a stronger research angle.

Choose **ChainCraft** instead when the goal is to contribute directly to
OpenROAD's DFT implementation and work mostly in C++.

## GitHub Launch Strategy

For the chosen project:

1. Publish a narrow, honest README before writing the full tool.
2. Include one animated or screenshot-based demo near the top.
3. Ship a reproducible example using public RTL.
4. Make installation one command or provide a container.
5. Use GitHub Issues as the public roadmap.
6. Label beginner-friendly tasks separately from core algorithm work.
7. Publish machine-readable output so other tools can integrate it.
8. Avoid claiming equivalence to commercial signoff tools.
9. Ask upstream communities for feedback early, with a working demo.
10. Release a small useful version before expanding scope.

## Sources and Expert Projects

- [OpenROAD documentation](https://openroad.readthedocs.io/)
- [OpenROAD DFT documentation and current limitations](https://openroad.readthedocs.io/en/latest/main/src/dft/README.html)
- [OpenROAD DFT insertion request](https://github.com/The-OpenROAD-Project/OpenROAD/issues/2350)
- [OpenROAD DFT design discussion](https://github.com/The-OpenROAD-Project/OpenROAD/discussions/2784)
- [OpenROAD developer guide](https://openroad.readthedocs.io/en/latest/contrib/DeveloperGuide.html)
- [AUCOHL Fault](https://github.com/AUCOHL/Fault)
- [Yosys](https://github.com/YosysHQ/yosys)
- [YosysHQ open-source EDA projects](https://github.com/YosysHQ)
- [YosysHQ Mutation Cover](https://github.com/YosysHQ/mcy)
- [Verilator](https://github.com/verilator/verilator)
- [CHIPS Alliance SV Tools Project announcement](https://www.chipsalliance.org/news/sv-tools-project-launch/)
- [Surelog](https://github.com/chipsalliance/Surelog)
- [CHIPS Alliance sv-tests](https://github.com/chipsalliance/sv-tests)
- [OpenHW Group](https://github.com/openhwgroup)
- [CORE-V-VERIF](https://github.com/openhwgroup/core-v-verif)
- [OpenTitan](https://github.com/lowRISC/opentitan)
- [OpenTitan secure hardware design guidelines](https://opentitan.org/book/doc/security/implementation_guidelines/hardware/)
- [OpenTitan formal fault-injection documentation](https://opentitan.org/book/hw/formal/)
- [OpenTitan signoff checklist](https://opentitan.org/book/doc/project_governance/checklist/index.html)
- [OpenTitan side-channel and fault-injection setup](https://github.com/lowRISC/ot-sca)
- [OpenOCD](https://github.com/openocd-org/openocd)
- [JTAG Boundary Scanner](https://github.com/viveris/jtag-boundary-scanner)

## Decision

The strongest first repository is **DFTLint**.

It starts from your existing expertise, solves a real open-source gap, can ship
in small useful increments, and creates several future branches:

- OpenROAD scan optimization
- DFT constraint checking
- ATPG and fault-coverage integrations
- CDC/RDC analysis
- Physical scan visualization
- Education and training examples

The first milestone should be a CLI that finds clock/reset test-control problems
in a synthesized public RTL design and emits a GitHub-readable report.
