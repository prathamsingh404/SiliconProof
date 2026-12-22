# SiliconProof

**Verification-Guided Agentic RTL Design and Hardware Optimization Engine**

SiliconProof checks small digital circuits against a reviewer-approved hardware
contract. Import SystemVerilog or ask a local model for a candidate. The command
line tool checks the interface, simulates the design, searches for counterexamples
and attempts a safety proof. A repair creates a new candidate and must survive
the same checks, including regressions extracted from earlier failures.

The fastest way to see what the engine does is to give it a counter that counts
one value too far. You can reproduce the failure, apply a recorded model patch,
prove the corrected behavior and synthesize the result **without a model server
or an API key**.

[Quick start](#quick-start) · [Counter walkthrough](#a-bug-you-can-reproduce) ·
[CLI reference](#command-reference) · [Study results](#what-the-experiments-show) ·
[Architecture](docs/ARCHITECTURE.md) · [Technical report](docs/TECHNICAL_REPORT.md) ·
[Limitations](docs/LIMITATIONS.md)

## What the experiments show

|Question|Observed result|Evidence|
|---|---|---|
|Can the toolchain verify the authored reference designs?|24/24 passed simulation, BMC, safety proof, cover, synthesis and generic netlist equivalence.|[Study summary](research/summary.json)|
|Does it reject deliberately faulty companions?|24/24 failed both simulation and BMC. All 24 witnesses reproduced in Icarus.|[Development](research/development.json) and [evaluation](research/evaluation.json)|
|Does formal checking ever catch something simulation misses?|Yes. An extra counter mutation targeted an enable pattern absent from the seeded test. The solver found it.|[Mutation results](research/mutations.json)|
|Did local generation work?|The revised ALU passed. The mux failed lint. The generated counter compiled but violated wrap-around.|[ALU](research/live/alu-results.json), [mux](research/live/mux-results.json), [counter](research/live/counter-results.json)|
|Could the model fix its faulty counter?|A targeted follow-up produced a one-line patch that passed regression, proof, synthesis and equivalence.|[Patch](research/live/generated-counter/repair.diff) and [decision](research/live/generated-counter/report.json)|
|Did the optimizations improve the counter?|No. The original used 140 µm² of reported design area. Two proven-equivalent variants used 149 and 161 µm².|[Optimization sweep](research/optimization.json)|

These are **local measurements on small, public, authored fixtures**. A passing
safety proof establishes specified properties under recorded assumptions.
The physical run uses one SKY130HD timing corner and estimated activity.
It does not establish fabrication readiness. The model experiments involved
manual prompt refinement and are too small for general success-rate claims.

![Recorded prompt character counts and routed SKY130HD design areas](research/measurements.png)

## Quick start

Use a non-root Linux x86-64 account. The tested environment was Ubuntu 24.04
under WSL2 with Python 3.12.3. Keep build and run directories in the Linux
filesystem for better performance. Allow about 5 GiB for setup and initial
experiments. The optional physical flow and local inference are separate.

### 1. Install the package and tools

The first two commands install Ubuntu prerequisites. Skip them if those packages
are already available. The remaining commands run as an ordinary user.

```bash
sudo apt-get update
sudo apt-get install -y git curl ca-certificates python3.12-venv bubblewrap util-linux

git clone https://github.com/prathamsingh404/SiliconProof.git
cd SiliconProof
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install '.[test]'
source scripts/toolchain.sh
siliconproof doctor
```

The helper downloads the Linux OSS CAD Suite archive for 2026-12-11, checks
its SHA-256 digest and tests user namespaces. It leaves system configuration
alone. In a new terminal, repeat the two `source` commands. The required tools
should show versions and `configured` should be true. Missing optional tools
are expected on the core installation.

If the namespace test fails, check `type -a bwrap`. The genuine host binary
must precede the CAD suite's placeholder script. Follow the
[installation and troubleshooting guide](docs/INSTALL.md) before running
external RTL. The runner refuses to execute EDA jobs as root.

### 2. Verify an existing design

```bash
C=examples/counter
siliconproof spec validate "$C/spec.json"
siliconproof verify --spec "$C/spec.json" --rtl "$C/reference.sv"
```

Look for `VERIFIED` and the separate stages `simulation: PASS`,
`bmc: BOUNDED_PASS`, `prove: PROVEN` and `cover: PASS`. Every experiment prints
the directory containing its evidence. To include synthesis and generic
netlist equivalence use `siliconproof run` with the same arguments.

### 3. Reproduce the recorded repair

This example uses the recorded model response from a real trial. It runs
the EDA tools again locally. Save the returned directory for the next step.

```bash
result=$(siliconproof repair --spec "$C/spec.json" --rtl "$C/faulty.sv" \
  --replay research/live/repair-brief.json --attempts 1)
printf '%s\n' "$result"
RUN=$(printf '%s' "$result" | python -c 'import json,sys; print(json.load(sys.stdin)["directory"])')
siliconproof evidence verify "$RUN"
siliconproof report "$RUN"
siliconproof reproduce "$RUN"
```

Open `$RUN/report.html` in a browser. You can also download the
[example HTML report](research/counter-report.html) or inspect its
[JSON summary](research/counter-report.json). The reproduction command
re-evaluates the selected stored RTL. It does not contact the model.
Rerun the repair command to replay the proposal itself.

## A bug you can reproduce

The [contract](examples/counter/spec.json) specifies a rising-edge clock,
active-high synchronous reset, enable and an unsigned three-bit count. Reset
wins over enable. An enabled count of four must become zero. The reference
model calculates the transition modulo five.

```bash
# Deliberate failure. Expected process exit code 1.
siliconproof verify --spec examples/counter/spec.json \
  --rtl examples/counter/faulty.sv
```

The solver finds the following behavior. The summary below follows the
[recorded witness](research/counter-trace.json). Frame zero has unconstrained
initial outputs. Subsequent rows show state after the preceding edge.

|Frame|Reset|Enable|Observed count|Expected count|
|---:|---:|---:|---:|---:|
|0|1|0|Ignored|Ignored|
|1|0|1|0|0|
|3|0|1|2|2|
|4|0|1|3|3|
|5|0|1|4|4|
|6|0|0|**5**|**0**|

Frame two is omitted by the compact view. The full witness preserves it.
The enable at frame five caused the failing transition. The solver can choose
either enable value in frame six because the mismatch has already occurred.

```diff
-    else if (en) count <= (count == 3'd5) ? 3'd0 : count + 3'd1;
+    else if (en) count <= (count == 3'd4) ? 3'd0 : count + 3'd1;
```

The engine replays the original inputs in Icarus, compares them with the
oracle, preserves the old candidate and checks the new one. It also verifies
that wrap-around is reachable. A short cover search that misses wrap returns
`UNKNOWN`. Try the command below to see an incomplete result.

```bash
# Expected exit 2 because two frames cannot witness the required wrap.
siliconproof verify --spec examples/counter/spec.json \
  --rtl examples/counter/reference.sv --depth 2
```

## How acceptance works

```mermaid
flowchart LR
  A[Approved contract and oracle] --> C[Candidate]
  B[Imported or model RTL] --> C
  C --> D[Lint and interface]
  D --> E[Simulation]
  D --> F[Bounded search]
  F -->|Violation| G[Counterexample]
  G --> H[Replay and repair]
  H -->|New RTL| C
  F -->|Bounded pass| I[Safety proof and cover]
  E --> J{Verified}
  I --> J
  J --> K[Synthesis and equivalence]
  K --> L[Optional physical flow]
```

|Profile or command|Minimum evidence for success|
|---|---|
|`verify --profile development`|Runs lint, interface and simulation. Always exploratory, even if those checks pass.|
|`verify`, `generate`|Approved contract, matching interface, lint, simulation, bounded pass, safety proof and required covers.|
|`repair`|The verified checks plus preserved replay regressions, synthesis and generic equivalence.|
|`run`, `synth`|Verification, Yosys netlist export and a generic netlist equivalence proof.|
|`equiv`|Independently accepted gold and candidate with same-cycle output equivalence.|
|`physical`|Verified implementation plus the configured routing, extraction and timing criteria.|

A solver process that exits successfully is insufficient on its own. The
adapter checks SBY status artifacts. Simulation validates every expected
observation. A timeout, unavailable dependency, missing witness or unknown
proof cannot satisfy the corresponding success requirement.

### Exit codes

|Code|Meaning|
|---:|---|
|0|Requested check, experiment or integrity operation completed successfully.|
|1|A required design check failed.|
|2|Incomplete or exploratory verification. Argument parsing errors also use 2.|
|3|Invalid input, missing dependency, integrity mismatch or execution blocker.|
|130|Interrupted run.|

## Command reference

Use `siliconproof COMMAND --help` for the exact options. Experiments return
JSON and create a fresh directory under `runs/` or the parent given by
`--out`. Use `--verbose` for progress on stderr.

|Command|Purpose|
|---|---|
|`doctor`|Show host capabilities, versions and optional dependencies.|
|`spec validate SPEC`|Validate JSON, approval state and the adjacent oracle hash.|
|`spec propose TEXT --out DIR`|Ask a local model for a review-only draft in a new directory.|
|`generate --spec SPEC [--replay RESPONSE]`|Generate, register and independently check a candidate.|
|`verify --spec SPEC --rtl RTL`|Check existing RTL against the approved contract.|
|`repair --spec SPEC --rtl RTL [--replay RESPONSE]`|Attempt bounded changes and recheck each proposal.|
|`run` or `synth` with `--spec SPEC --rtl RTL`|Check, synthesize, export and prove generic equivalence.|
|`equiv --spec SPEC --gold GOLD --rtl RTL`|Compare the candidate with a checked baseline.|
|`mutate --spec SPEC`|Evaluate reviewed faulty fixtures, detection categories and controls.|
|`physical --spec SPEC --rtl RTL`|Run the optional SKY130HD flow.|
|`optimize --spec SPEC --rtl RTL`|Rank feasible alternatives. Use repeated `--extra` paths and `--routes N`.|
|`benchmark --suite development`|Run a study partition with one to four workers. Default two.|
|`report RUN_DIR`|Check evidence and return the report location and JSON.|
|`evidence verify RUN_DIR`|Check the manifest, digests and selected status relationships.|
|`reproduce RUN_DIR`|Rerun checks for one recorded selection or the optimization baseline.|

Default experiment limits are 45 seconds per tool, 300 seconds cumulative,
256 MiB sampled output per stage and 12 bounded frames. Adjust `--timeout`,
`--budget`, `--max-mb` and `--depth`. Repairs default to five attempts with
a repeated-failure limit of two. A study uses its own configuration file.

## Using a local language model

Set `SP_MODEL` to an already installed Ollama model. The default chat endpoint
is `http://127.0.0.1:11434/api/chat`. Keep inference local and review any
model server's forwarding configuration.

```bash
export SP_MODEL='your-installed-model'
siliconproof generate --spec examples/alu/spec.json
siliconproof repair --spec examples/counter/spec.json \
  --rtl examples/counter/faulty.sv --attempts 3
```

For local OpenAI-compatible servers, set `SP_ENDPOINT` to the full chat
completions URL. Only loopback hosts are accepted. Live testing used Ollama.
The [handoff guide](docs/INSTALL.md#local-inference-and-handoff) covers the case
where the model is on Windows and verification runs in WSL2.

### Recheck an actual generation and repair offline

```bash
siliconproof generate --spec examples/alu/spec.json \
  --replay research/live/alu-response.json

G=research/live/generated-counter
siliconproof repair --spec examples/counter/spec.json \
  --rtl "$G/initial.sv" --replay "$G/response.json" --attempts 1
```

The generated counter initially incremented through five. The follow-up
[request](research/live/generated-counter/request.json) provided a trace and
explicitly suggested a ternary wrap expression. The exact returned edit is
[preserved](research/live/generated-counter/repair.diff). The controller
checks the change independently. This guided result should not be presented
as unsupervised bug repair.

## Original benchmark suite

Each directory in [examples](examples) contains a JSON contract, reference
RTL, independent oracle and a faulty companion. Harnesses and SBY configurations
are generated inside each run to prevent a candidate from selecting checks.

|Family|Designs|
|---|---|
|Combinational|mux, priority_encoder, popcount, comparator, shifter|
|Arithmetic|ripple, lookahead, saturating, signed_unit, alu, multiply|
|Sequential|updown, counter, lfsr, sequence_detector, timer, pwm|
|Protocols|fixed, round_robin, elastic, skid|
|Memory and communication|fifo, regfile, uart|

The FIFO has depth three with two-bit words and explicitly rejects writes while
full even if a read occurs. The skid queue has two entries. The comparator
tests WIDTH=1. The UART emits one 8N1 bit per cycle. No design is claimed
verified across every possible parameter configuration.

```bash
siliconproof benchmark --suite development --jobs 2
siliconproof benchmark --suite evaluation --jobs 2
siliconproof mutate --spec examples/counter/spec.json
siliconproof verify --spec examples/fifo/spec.json --rtl examples/fifo/reference.sv
```

[Study configuration](research/study.json) · [Methodology](docs/EXPERIMENTS.md) ·
[Raw development results](research/development.json) · [Raw evaluation results](research/evaluation.json)

External integrations in [upstream.py](src/siliconproof/upstream.py) extract
prompts from user-supplied VerilogEval, RTLLM and RTL-BenchMT checkouts.
They do not run downloaded testbenches or reproduce upstream scores.
The [technical report](docs/TECHNICAL_REPORT.md) explains the observed tool
failures, changes between runs, and the limits of the replay ablations.

## Physical design and optimization

To run generic synthesis optimization, omit `--routes`. To make the same
physical comparison as the study, install the optional pinned inputs first.

```bash
source scripts/sky130.sh
C=examples/counter
siliconproof physical --spec "$C/spec.json" --rtl "$C/reference.sv"
siliconproof optimize --spec "$C/spec.json" --rtl "$C/reference.sv" \
  --extra "$C/faulty.sv" --routes 3
```

The flow maps logic through Yosys and ABC, builds a floorplan and power grid,
places cells and pins, synthesizes the clock tree, routes, extracts SPEF and
runs timing and power analysis. Outputs include mapped and routed Verilog,
SDC, routed DEF, SPEF, a router report, logs and parsed metrics.

|Variant|Generic cells|Design area|Setup slack|Hold slack|Estimated power|
|---|---:|---:|---:|---:|---:|
|Equality baseline|8|140 µm²|8.89 ns|0.34 ns|38.7 µW|
|Threshold comparison|9|149 µm²|8.87 ns|0.34 ns|38.7 µW|
|Modulo expression|9|161 µm²|8.88 ns|0.34 ns|38.9 µW|

All three used a 10 ns clock, 0.5 ns IO delays, the typical 25 °C / 1.80 V
library and vectorless switching estimates. An incorrect fourth alternative
failed before routing. The first comparison returned UNKNOWN for both variants.
Adding the legal-count invariant as an assertion let induction prove both.
[Initial result](research/optimization-induction-unknown.json) ·
[Final comparison](research/optimization.json) · [OpenROAD log](research/sky130/openroad.stdout)

**Physical scope matters.** The baseline router reported zero remaining
violations but skipped unsupported LEF58 enclosure rules. The project has
no foundry signoff, external DRC deck, GDS stream-out, LVS, or proof of
equivalence for the routed cell netlist. Power is estimated, not measured
on silicon. Generic logic counts and physical areas have different units.

## Evidence layout

```text
run-<id>/
  manifest.json            SHA-256 inventory and run identity
  config.json              selected profile and limits
  environment.json         tool and host information
  spec.json, oracle.sv     frozen verification inputs
  <candidate-sha256>/
    candidate.json         lineage and registration method
    design.sv              normalized proposed RTL
    checks.json            stage results
    lint/ simulation/      frontend diagnostics and sampled rows
    bmc/ prove/ cover/     SBY jobs, VCDs and solver logs
    trace.json             normalized failing witness when available
    synthesis/             generic netlists and structural statistics
    physical/              optional implementation outputs
  attempt-1/               recorded request, response and diff
  report.json              final decision
  report.html              standalone browser-readable report
```

The manifest is unsigned. Integrity checking detects changes relative to
the recorded inventory. It does not authenticate authorship or substitute
for solver execution. Keep private RTL and model prompts out of public logs.
Review [SECURITY.md](SECURITY.md) before processing untrusted designs.

## Development and testing

```bash
python -m pip install -r requirements.lock
python -m pip install -e . --no-deps
ruff format --check src scripts tests
ruff check src scripts tests
pytest -q -m 'not eda and not physical'
pytest -q -m eda
# After configuring SP_SKY and SP_ROAD
pytest -q -m physical
```

The local release audit ran **56 tests** from a Git archive of source
revision `7f0528b`, including the optional physical smoke test. CI jobs are
defined separately in [the workflow](.github/workflows/ci.yml). The extended
and physical jobs are selected by manual workflow dispatch. No public CI
job requires private credentials or model weights.

## Documentation map

|For|Start here|
|---|---|
|Installing and recovering from failures|[Installation](docs/INSTALL.md) · [Known issues](docs/KNOWN_ISSUES.md)|
|Understanding the implementation|[Architecture](docs/ARCHITECTURE.md) · [Verification](docs/VERIFICATION.md) · [Decisions](docs/DECISIONS.md)|
|Reviewing claims and prior work|[Technical report](docs/TECHNICAL_REPORT.md) · [Related work](docs/RELATED_WORK.md) · [Research log](docs/RESEARCH_LOG.md)|
|Auditing scope|[Master specification](docs/MASTER_SPEC.md) · [Traceability](docs/REQUIREMENTS_TRACEABILITY.md) · [Limitations](docs/LIMITATIONS.md)|
|Continuing development|[Roadmap](docs/ROADMAP.md) · [Development log](docs/DEVELOPMENT_LOG.md) · [Contribution guide](CONTRIBUTING.md)|

## License

Original project code is available under the [MIT license](LICENSE).
EDA tools, third-party benchmark data, model assets and technology libraries
remain subject to their respective upstream terms.

## Checking evidence on Windows

Run `python -m pytest -q tests/test_evidence.py` in the development environment. This registers the counter example, verifies the sealed evidence, then changes the design and checks that verification fails. Candidate IDs cover the exact UTF-8 bytes written to disk. Editors that convert line endings after registration will invalidate the evidence.

Hosts without Unix user identification report the CAD environment as unconfigured. Missing system memory information appears as null. Use the supported Linux environment for sandboxed tool runs.

## Separating evidence checks from EDA

The Linux workflow separates Python branch coverage from the sandboxed EDA job. For a local integrity check, run `python -m pytest -q tests/test_evidence.py`. Both tests passed on Windows. A successful integrity check alone cannot certify an RTL implementation.

See the [24-example physical campaign](docs/PHYSICAL_CAMPAIGN.md) for route metrics, timeouts, unsupported examples and reproduction commands.
