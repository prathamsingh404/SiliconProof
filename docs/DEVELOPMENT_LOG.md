
## Milestone 0 • Research and environment

**Original objective** — Research and environment (§41, phase 0).

**Actual implementation and files modified** — project metadata, doctor.py, test_doctor.py, docs and first counter RTL.

**Evidence** — iverilog -g2012, vvp smoke, python -m siliconproof.cli doctor, pytest -q.

**Actual results** — modulo arithmetic printed 0, one test passed with DrvFS cache warning, optional physical tools missing.

**Architecture and correctness review** — discovery only establishes availability.

**Security review** — checked archive digest, ran unprivileged bwrap --unshare-all and SBY version.

**Research review and unnecessary complexity** — OSS suite avoids mismatched distro Yosys/SBY, disable pytest disk cache on DrvFS.

**Requirements review and next decision** — Proceed. Implement deterministic contracts and isolated runner.

## Milestone 1 • Distinguish faulty modules

**Original objective** — Distinguish faulty modules (§41, phase 1).

**Actual implementation and files modified** — core, runner, verify, fixtures, unit and EDA tests.

**Evidence** — pytest -p no:cacheprovider -q and ruff.

**Actual results** — 18 passed, saw structured vvp rows, lint formatting and rule selection adjusted.

**Architecture and correctness review** — Yosys checks actual port shapes and parameter defaults. Cases counted in host, X oracle inconclusive.

**Security review** — readonly HDL mounts, output caps, unprivileged namespaces, no shell.

**Research review and unnecessary complexity** — direct Icarus avoids VPI. Current protocol checks each frozen parameter point separately.

**Requirements review and next decision** — Proceed. Add independent formal miter.

## Milestone 2 • Separate bounded, proof and reachability results

**Original objective** — Separate bounded, proof and reachability results (§41, phase 2).

**Actual implementation and files modified** — formal.py, test_formal.py and type comparison cleanup.

**Evidence** — pytest -p no:cacheprovider -q, SBY smtbmc z3 depth 12 and cover depth 2.

**Actual results** — 23 passed, step 6 failed legal and matches_oracle on faulty counter, short cover UNKNOWN, reference PROVEN.

**Architecture and correctness review** — reset assumed only in first frame, compare every later observation.

**Security review** — SBY inputs readonly, check rc and status and marker.

**Research review and unnecessary complexity** — SBY produces a trailing synthetic smt_step. Use the logged assertion frame for replay.

**Requirements review and next decision** — Proceed. Normalize VCD and check simulation alignment.

## Milestone 3 • Replay a real counterexample

**Original objective** — Replay a real counterexample (§41, phase 3).

**Actual implementation and files modified** — trace.py and test_trace.py.

**Evidence** — pytest -q tests/test_trace.py and inspect trace.json.

**Actual results** — six edges reproduced divergence only on faulty RTL, X input classified unsupported.

**Architecture and correctness review** — match logged failure frame, heuristic assignment candidates included reset and wrap.

**Security review** — only bounded numeric stimulus enters testbench.

**Research review and unnecessary complexity** — Yosys VCD last dummy edge excluded. No general VCD timing inference.

**Requirements review and next decision** — Proceed. Use Windows loopback client and Linux verification separately.
