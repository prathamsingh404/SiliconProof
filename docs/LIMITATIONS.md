# Supported scope and limitations

* Single-module, synthesizable, ASCII Verilog/SystemVerilog subset. Accept
  concrete bit widths through 64 bits and up to 64 ports. No cross-clock,
  asynchronous reset, arbitrary SVA, multi-file hierarchy, behavioral delays,
  external modules, DPI, macros, vendor IP, analog models or UVM. The lexical
  checks are intentionally conservative, including on comments. Elaboration
  and process isolation remain necessary.
* Approval is a local review convention. The trusted reviewer must reconcile
  prose, oracle and obligations. Approval is neither signed nor a language
  understanding proof. The generic harness implements the aggregate output
  property and fixed reset model. Custom assertions and arbitrary assumptions
  in prose are not compiled automatically. A model-proposed specification needs
  manual review, an independent oracle and explicit approval.
* Each contract tests a single elaborated parameter point. No universal
  parameter proof, liveness analysis, fault-free fabrication guarantee, or
  general vacuity detection. Coverage is limited to the implemented covers.
* The runner and benchmark were tested on Ubuntu WSL2. Isolation depends on
  the Linux kernel and installed tools. Resource ceilings are per stage or
  process. The wall budget is checked between dispatches. HTTP timeout,
  filesystem and cleanup overhead may extend elapsed time. Cancellation
  during parallel study collection can wait for active workers to stop.
* VCD normalization targets the tested SMTBMC format. PDR counterexamples
  outside the BMC bound and other witness formats do not automatically become
  simulation regressions. Localization is a source heuristic.
* Loopback Ollama and deterministic replay were exercised. LM Studio and other
  compatible endpoints lack live certification. No remote paid APIs were
  called. Repair proposes one candidate per call. No learned optimizer, general
  AST patcher, multi-model scheduler or autonomous assertion revision.
* Physical evidence stops at routed DEF, extracted SPEF and one TT timing corner.
  No full PDK installation, GDS stream-out, LVS, external DRC deck, antenna
  signoff, post-route equivalence, activity-calibrated power or silicon measurements.
  The ORFS-derived technology inputs are a subset of SKY130HD.
* Public examples are small and hand-authored. External datasets are supported
  for prompt ingestion. Published benchmark leaderboards, broad stochastic
  B0–B7 comparisons, per-token cost-effectiveness, confidence intervals and
  model generalization remain unestablished. See the technical report.
* No GUI service. The static report can be opened directly. No evidence signing,
  multi-user hosting, proof certificate verification or commercial support.
