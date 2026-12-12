# Requirements traceability • release 0.1.0

Status **tested** applies to the concrete configuration in the evidence column.
**Partial** identifies scope narrower than the long-term specification. This
matrix references sections of [MASTER_SPEC.md](MASTER_SPEC.md). The phase reviews
include negative results and the reasons for proceeding.

|Sections|Implemented in|Evidence|Status and remaining work|
|---|---|---|---|
|0–5, 9–10, 41–43, 48|AGENTS, ROADMAP, ARCHITECTURE, DEVELOPMENT_LOG|Git history and phase decisions|Reviewed local-first scope. Single module and fixed parameter point.|
|6, 8, 14|doctor.py, runner.py, scripts/toolchain.sh, scripts/sky130.sh|test_doctor, test_runner, research/environment.json|Tested Ubuntu 24.04 WSL2, CPU and wall limits. Host namespace policy matters. No universal platform support.|
|7, 31, 47|RESEARCH_LOG, RELATED_WORK, upstream.py|test_benchmark and upstream smoke notes|Partial. Literature and maintained prompt formats reviewed. No external system replication, full venue survey or leaderboard results.|
|11–13|core.py, providers.py, fixtures.py|test_core, test_policy, 24 JSON contracts|Tested schema, digest, oracle and input bounds. Human approval, no semantic consistency guarantee. Draft path requires external review.|
|15–16|providers.py, scripts/infer.py|test_providers, research/live|Ollama and replay tested. Compatible loopback API implemented, live validation pending for other servers. No remote API costs.|
|17–19|verify.py, examples/*/oracle.sv|test_verify and benchmark records|Tested Yosys JSON interfaces, Verilator diagnostics, direct Icarus simulation. No broad parameter sweep, independent Python or Cocotb harness collection.|
|20|formal.py|test_formal, evaluation.json|SMTBMC, induction, PDR, cover. Reset constrained once. Limited vacuity checks, no liveness.|
|21|mutations.py|test_mutations, mutations.json|Four labeled defects and one equivalent counter control. Paired faults for all 24. No universal score for unlabeled survivors.|
|22|trace.py|test_trace, counter-trace.json|SMTBMC VCD, explicit failure frame and Icarus replay. Heuristic localization, no general cone analysis.|
|23|repair.py, pipeline.py|test_repair, test_cli, live decisions|Exact substring or full-source patch, dedup and per-candidate regressions. Single proposal per call. No multi-proposal search.|
|24–25|synthesis.py|test_synthesis, paired studies|Tested generic synthesis, RTL–RTL and RTL–netlist miters. No retiming or post-route equivalence.|
|26–27|physical.py, runner.py|test_physical, research/sky130|Routed SKY130HD and OpenRCX/STA tested. Missing GDS, LVS and external DRC. Router warnings remain.|
|28–29|optimize.py, pipeline.py, cli.py|test_optimize, optimization.json, test_cli|Counter and mux generators, extra proposals, three profiles, budgeted ranking. Limited objective choices and sample size.|
|30|examples, scripts/fixtures.py, arithmetic.py, sequential.py, protocol.py|test_benchmark, development.json, evaluation.json|All 24 tested with one faulty companion each, including a depth-three FIFO, width-one comparator, signed ALU operations and UART.|
|32–33|benchmark.py, scripts/ablate.py, scripts/analyze.py|study.json, summary.json, ablations.json|Partial. Controller modes and ablations tested with one recorded patch. No repeated stochastic model comparison, broad resource profiling or universal rates.|
|34–37|evidence.py, cli.py|test_evidence, test_cli, counter-report.html|Recorded-RTL reproduction for a single selection, evidence checks, static report. Optional dashboard deferred.|
|38–40|tests, .github/workflows/ci.yml, LICENSE, .gitignore|Local pytest, wheel and lint runs in DEVELOPMENT_LOG|Local tests executed. CI status is separate. Original code MIT.|
|44–46|TECHNICAL_REPORT, LIMITATIONS, KNOWN_ISSUES, research|Reproduction appendix and measurement plot|Release scoped to documented experiments. No claims of novelty or tapeout readiness.|
