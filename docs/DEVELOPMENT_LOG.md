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

## Milestone 4 • Evaluate a local model independently

**Original objective** — Evaluate a local model independently (§41, phase 4).

**Actual implementation and files modified** — providers.py, scripts/infer.py, pipeline.py and research/live.

**Evidence** — Windows python scripts/infer.py examples/counter/spec.json runs/live-gen then Linux register/evaluate and nine provider/verification tests.

**Actual results** — 9 passed. Existing Q4_K_M 9B generated 416 tokens in 21.37 s, 6148 MiB GPU use snapshot, rejected USEBEFOREDECL.

**Architecture and correctness review** — missing enable and wrap too. Fresh response retained. Avoid inferring a success rate.

**Security review** — loopback only, no credential forwarding or automatic downloads.

**Research review and unnecessary complexity** — [Ollama chat](https://docs.ollama.com/api/chat) and [structured output](https://docs.ollama.com/capabilities/structured-outputs), [compatible endpoint](https://lmstudio.ai/docs/developer/openai-compat) untested.

**Requirements review and next decision** — Proceed. Test constrained repairs.

## Milestone 5 • Constrain repair and preserve regressions

**Original objective** — Constrain repair and preserve regressions (§41, phase 5).

**Actual implementation and files modified** — repair.py, counter replay and research/live requests, responses and decisions.

**Evidence** — pytest tests/test_repair.py, scripts/infer.py runs/request.json and three replay checks.

**Actual results** — two tests passed. Mixed patch rejected, next response hit token limit, manually tightened patch-only prompt produced accepted correction.

**Architecture and correctness review** — successful response replayed without editing the patch. No autonomous success-rate inference.

**Security review** — no user-selected patch paths, hash and interface rechecked.

**Research review and unnecessary complexity** — JSON formatting alone does not ensure consistent fields. Normalized CRLF and recalculated prompt hash on retry.

**Requirements review and next decision** — Proceed. Measure mutations.

## Milestone 6 • Compare mutation detection

**Original objective** — Compare mutation detection (§41, phase 6).

**Actual implementation and files modified** — mutations.py, test_mutations.py, research/mutations.json.

**Evidence** — pytest tests/test_mutations.py, inspected normalized results.

**Actual results** — first reset mutant also failed simulation due to X state. Kept it and added a deliberately uncovered 101000 sequence. Three both, one formal-only and one equivalent control.

**Architecture and correctness review** — sequence chosen after inspecting stimulus, diagnostic example only. Score uses four labeled defects.

**Security review** — mutation source kept separate from oracle.

**Research review and unnecessary complexity** — preserve counter cover and SAT counterexamples. More labels needed elsewhere.

**Requirements review and next decision** — Proceed. Validate synthesis and equivalence.

## Milestone 7 • Export and compare generic netlists

**Original objective** — Export and compare generic netlists (§41, phase 7).

**Actual implementation and files modified** — synthesis.py and test_synthesis.py.

**Evidence** — pytest tests/test_synthesis.py twice and inspect stats.json.

**Actual results** — mux 3 generic cells and counter 8 including 3 registers. Both post-synthesis proofs passed and both faulty designs failed comparison.

**Architecture and correctness review** — same-cycle outputs after shared reset. Internal encoding free. No retiming.

**Security review** — only internally generated Yosys commands.

**Research review and unnecessary complexity** — reuse validated SBY miter, avoid another solver wrapper.

**Requirements review and next decision** — Proceed. Investigate open physical flow.

## Milestone 8 • Route a SKY130 counter

**Original objective** — Route a SKY130 counter (§41, phase 8).

**Actual implementation and files modified** — physical.py, runner.py, scripts/sky130.sh, test_physical.py, research/sky130.

**Evidence** — pytest tests/test_physical.py, Yosys dfflibmap and abc, Python OpenROAD 0.0.1.

**Actual results** — 2 passed. Tcl floorplan caused rc139, direct binding worked. Fixed PDN-1032 with Core. Extracted 17 nets, 140 µm², setup 8.89 ns and hold 0.34 ns slack, vectorless 38.7 µW.

**Architecture and correctness review** — 10 ns TT, 0.5 ns IO. DRT-0349 skipped unsupported enclosures. GDS and LVS absent.

**Security review** — pinned library files, read-only Python wheel mount.

**Research review and unnecessary complexity** — [ORFS platform](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/tree/122fe36e0a435d654791eea9ac736360b24ab3b3/flow/platforms/sky130hd), [OpenROAD](https://openroad.readthedocs.io/) local help and SWIG signatures. Raw log preserves upstream spaces.

**Requirements review and next decision** — Proceed. Restrict comparisons to matching conditions.

## Milestone 9 • Select equivalent feasible designs

**Original objective** — Select equivalent feasible designs (§41, phase 9).

**Actual implementation and files modified** — optimize.py, test_optimize.py, formal.py, research/optimization*.json.

**Evidence** — pytest tests/test_optimize.py and optimize counter with 3 physical slots plus faulty extra.

**Actual results** — 2 tests passed. First two variant equivalences UNKNOWN from failed step. Added assertion of count below five, both then proven. Routed 140,149,161 µm². Baseline dominates.

**Architecture and correctness review** — stronger invariant proved, no added assumptions. Reject faulty before ranking.

**Security review** — only verified candidates go to routing.

**Research review and unnecessary complexity** — induction from arbitrary illegal counter values caused inconclusive comparisons. No general benefit claimed.

**Requirements review and next decision** — Proceed. Expand fixtures and predefine study.

## Milestone 10 • Benchmark original designs and ablate controller feedback

**Original objective** — Benchmark original designs and ablate controller feedback (§41, phase 10).

**Actual implementation and files modified** — scripts fixtures, study.json, benchmark.py, upstream.py, research JSON and analyze.py.

**Evidence** — benchmark development/evaluation, scripts/ablate.py, scripts/analyze.py, pytest benchmark and trace.

**Actual results** — 24/24 references verified with synthesis equivalence, 24/24 authored faults replayed. Initial cover hit SQLite file race. Fixed frame zero parser, width-invalid multiplier mutant, shadowed valid signal and UART index. First runs retained.

**Architecture and correctness review** — ABC PDR for hidden sequential state with formal memory lowering and anyseq undef per Yosys help. Prompt-only smoke on one VerilogEval v2 and one RTLLM file plus 50 BenchMT cases, five marked revised.

**Security review** — never execute downloaded datasets.

**Research review and unnecessary complexity** — First runs diagnose integration issues. Deterministic feedback study is not a model comparison.

**Requirements review and next decision** — Proceed. Build distribution, CLI and evidence validation.

## Milestone 11 • Install and audit the release

**Original objective** — Install and audit the release (§41, phase 11).

**Actual implementation and files modified** — CLI, evidence, tests, CI, installation guide, README, technical report, source and traceability records.

**Evidence** — git archive 7f0528b into a fresh Linux directory, python -m build --wheel, isolated pip install, ruff check and format --check, pytest -q, installed CLI generation and repair replays, evidence verify and reproduce, paired two-worker benchmark, git diff --check and link scan.

**Actual results** — 56 tests passed in 50.42 seconds with physical tools enabled. Before final source-field hardening, 45 then 54 tests passed. The installed counter repair manifest covered 230 files. A separate reproduction passed generic equivalence. Both two-worker partitions completed. Windows mount worked more slowly. Paths returned as model source motivated bounded retry validation. Revised live ALU passed, mux failed lint and counter failed wrap. A manually directed repair of that generated counter passed all rechecks.

**Architecture and correctness review** — All phase acceptance experiments demonstrated at documented scale. Rejected and inconclusive records retained. No statistical model or signoff claim. See REQUIREMENTS_TRACEABILITY for partial objectives.

**Security review** — archive excludes secrets, model weights, tool directories and private WSL helper. Source and reports reviewed for links and private paths. SHA-256 of the master spec matches the supplied attachment.

**Research review and unnecessary complexity** — The bundled bwrap executable was a failing stub. Tested the system binary first and checked the sandbox startup. No dashboard dependency.

**Requirements review and next decision** — Proceed. Release the documented scope. Next research step is repeated fresh model comparisons on previously unseen contracts.

## Physical evidence review

[Campaign results](PHYSICAL_CAMPAIGN.md) retain both time budgets. A missing OpenROAD stdout file no longer hides timeouts or turns an absent log into an exception. Six regression cases exercise this distinction using synthetic outputs. The separate real sandbox run covered the approved references.
