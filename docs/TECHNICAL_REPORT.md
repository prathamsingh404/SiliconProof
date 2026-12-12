# SiliconProof • Verification-guided RTL repair on a local workstation

Engineering report, 12 December 2026. Results are scoped to release 0.1.0.

## 1. Abstract

A Python controller evaluated 24 authored RTL designs paired with 24 faulty
versions using simulation, bounded search, unbounded safety reasoning and
equivalence checking. All paired faults were visible in simulation and in BMC.
A separate constructed sequence fault survived simulation and failed BMC.
A local model generated a faulty counter and later proposed a repair that passed
independent checks after targeted prompting. A three-way physical comparison
favored the original counter. The experiment supports local feasibility within
the tested scope. It cannot estimate general model reliability.

## 2. Introduction

An RTL generator can produce a plausible register transfer description without
capturing all edge cases. SiliconProof exposes verification results separately,
with enough information for another engineer to rerun the decisive checks.
The deliverable is an executable experiment and a CLI.

## 3. Motivation

A three-bit register can encode values five through seven. A modulo-five
contract excludes them. A counter can compile, reset and count for several
cycles before exposing an incorrect threshold. A useful controller must
distinguish a failing trace from an unsuccessful solver invocation, reproduce
the defect, and reject regressions introduced during editing.

## 4. Related work

[REFORGE](https://arxiv.org/abs/2611.33748) already combines structured feedback,
preservation checks and hardware cost. [FormalFixer](https://arxiv.org/abs/2611.24037)
addresses intent mismatch across specifications, assertions and RTL.
[Tran](https://arxiv.org/abs/2607.28877) demonstrates an open-source
counterexample-driven loop. The scope here is a local implementation with a
fixed reviewer-controlled oracle. No algorithmic novelty or direct performance
comparison is claimed. See [the feature comparison](RELATED_WORK.md).

## 5. Problem formulation

Let C be an approved contract and O its deterministic oracle. For each legal
input history u, observable outputs of candidate D and O must agree at every
required frame. Sequential histories start with reset. The feasible set also
requires lint, interface conformity, simulation, cover witnesses and all prior
regressions. For implementation studies require equivalence to an accepted
baseline and to the generic synthesized logic. On feasible physical candidates
minimize the vector (reported design area, vectorless total power, negative
setup slack) under identical constraints.

## 6. System architecture

The [controller](ARCHITECTURE.md) registers content-addressed candidates,
runs isolated EDA processes and stores raw evidence with normalized results.
The model supplies a string or one exact local replacement. It has no role
in determining a successful test or altering reference files.

## 7. Verification model

[Verification methodology](VERIFICATION.md) defines the frame and reset
semantics. Simulation uses exhaustive small combinational inputs or 96 seeded
vectors. The 12-frame BMC result is separate from induction or PDR. A cover
witness demonstrates reachability only for its named scenario. The exported
generic netlist is compared in a separate observation miter.

## 8. Repair methodology

Use diagnosed failure class, selected witness states, suspect assignment lines
and patch history to request a constrained edit. Preserve each response and
attempt. Require a unique replacement or a complete module, re-elaborate and
rerun simulation, stored regressions and formal checks. A new failure cannot
be outweighed by model confidence.

The original hand-authored fault compared count with five. Two local replies
failed validation through mixed patch formats and token exhaustion. A manually
tightened third request returned the correct three-bit threshold. Separately,
the model generated a counter with no wrap logic. A targeted follow-up explicitly
suggested a ternary wrap expression. Its patch replaced one increment with a
conditional assignment and passed verification. This manual hint supplied
useful repair information, so neither experiment measures autonomous accuracy.

## 9. Experimental setup

* Ubuntu 24.04 WSL2 with 16 logical CPUs and approximately 11.25 GiB visible
  memory. Python 3.12.3. [Environment record](../research/environment.json).
* Yosys 0.71+234, Icarus 14 development, Verilator 5.055 development, SBY
  v0.71-7-gb21f778 and Z3 4.15.5. One serial pass per partition followed by
  a two-worker validation. Per-tool timeout 45 seconds, per-design budget 300.
* Windows Ollama, RTX 5050 Laptop GPU, installed Huihui-Qwen3.5-9B GGUF
  Q4_K_M, local digest db670eb52929122b96f7f2f697a51ed54df337b6f2f45f5bcca82ef6ae5575f4.
  Context 4096, output cap 1024, temperature 0, top-p 1, seed 42.
  One device-wide memory snapshot after generation was 6148 MiB. This is
  neither an isolated model measurement nor a sampled peak.
* OpenROAD Python wheel 0.0.1, SKY130HD, typical 25 °C and 1.80 V,
  10 ns period, 0.5 ns IO delays. OpenRCX routed parasitics and vectorless
  power. No activity waveform was applied.

## 10. Results

|Paired endpoint|Development|Evaluation|Combined|
|---|---:|---:|---:|
|Reference lint and interface|12/12|12/12|24/24|
|Reference simulation|12/12|12/12|24/24|
|Reference bounded checks|12/12|12/12|24/24|
|Reference safety proof|12/12|12/12|24/24|
|Reference cover success|12/12|12/12|24/24|
|Reference synthesis and generic equivalence|12/12|12/12|24/24|
|Fault exposed by simulation|12/12|12/12|24/24|
|Fault exposed by BMC|12/12|12/12|24/24|
|Fault reproduced from witness|12/12|12/12|24/24|

[Development](../research/development.json) and [evaluation](../research/evaluation.json)
contain the per-candidate records. Final serial runs had zero timeouts across
48 candidates and zero inconclusive reference proofs across 24 attempts.
Mean paired duration was 5.26 s, median 3.24 s and sample standard deviation
5.58 s across 24 tasks. Artifacts totaled 101,234,951 bytes in the recorded
serial measurement. Runtime, log sizes and solver witnesses can vary.

The [initial development](../research/development-first.json) and
[initial evaluation](../research/evaluation-first.json) runs verified 11/12
and 8/12 references. Those runs uncovered adapter and harness issues, including
a temporary-file race, an internal name collision and undefined AIG inputs.
The final integration results follow corrections. The evaluation split is
therefore unsuitable as untouched evidence of generalization.

The original counter generation failed lint. Original mux and ALU responses
contained paths in place of RTL. With more explicit source instructions and
validation, the new ALU passed 1024 combinations and formal checking, the new
mux used an invalid variable part select, and the new counter passed lint but
failed at wrap. Responses and decisions are in [research/live](../research/live).
Only one of those three revised proposals passed without repair.

|Counter implementation|Generic cells|Design area µm²|Setup slack ns|Estimated total µW|
|---|---:|---:|---:|---:|
|Original equality comparison|8|140|8.89|38.7|
|Greater-than-or-equal threshold|9|149|8.87|38.7|
|Modulo expression|9|161|8.88|38.9|

The original dominated both alternatives on the recorded objectives. A fourth
proposal failed correctness before routing. The original hold slack was 0.34 ns.
The [router log](../research/sky130/openroad.stdout) reports no remaining
router violations and warns about skipped LEF enclosure checks. Small power
differences are subject to reporting precision and switching assumptions.

## 11. Ablations

![Prompt size and routed design area](../research/measurements.png)

* **RQ1 and RQ4.** All primary faults were caught by both methods. An additional
  counter experiment constructed a mutation around an enable subsequence absent
  from the fixed stimulus. Formal checking exposed that fault. Of four labeled
  defects, simulation caught three, BMC caught four and one equivalent control
  survived. This demonstrates a specific blind spot, not a prevalence estimate.
* **RQ2 and RQ3.** In 13 [controller trials](../research/ablations.json), the
  no-repair and compiler-only policies left the functionally faulty candidate
  unchanged. Eleven policies consumed the same one recorded repair and accepted
  it. Raw-state feedback used 5113 prompt characters, structured feedback 3943,
  and localization 4058. Removing compression with localization retained raised
  the prompt to 5228 characters. These are character counts, not inference tokens.
  A one-attempt replay cannot identify the effect of history, deduplication or
  feedback on stochastic repair success.
* **RQ5 and RQ6.** No optimization improved the baseline. A retrospective
  baseline-first one-slot screen retained the same Pareto front as three full
  routes on this example. This cannot establish a general screening policy.

## 12. Limitations

The oracle and its textual traceability can share a specification error. All
proofs are conditional. Simulated and formal unknown-value semantics differ.
Experiments use public small fixtures and one local model. No third-party
leaderboard, tapeout, universal correctness or statistically significant
improvement is claimed. See [scope](LIMITATIONS.md).

## 13. Future work

Run genuinely paired, repeated fresh model trials on held-out contracts. Add
multi-parameter and independent Python models, semantic contract review tools,
more targeted covers and witness formats. Compare routing across activity
traces, libraries and timing corners with appropriate equivalence checks.

## 14. References

Bibliographic notes and primary links are collected in the [research log](RESEARCH_LOG.md).
The [tool installation guide](INSTALL.md) pins the platform sources and explains
the environment used to produce these results.

## 15. Reproducibility appendix

From a clean checkout follow [INSTALL.md](INSTALL.md), install study dependencies,
then use the README counter workflow. For serial study reruns:

```bash
siliconproof benchmark --suite development --jobs 1
siliconproof benchmark --suite evaluation --jobs 1
siliconproof mutate --spec examples/counter/spec.json
python scripts/ablate.py
python scripts/analyze.py
```

The CLI places each new benchmark.json in its own run. The analysis script reads
research/development.json and research/evaluation.json. To analyze a rerun, copy
those new benchmark files into the corresponding paths in a separate checkout.
The plotting script writes summary.json and measurements.png. The ablation
script overwrites ablations.json with fresh replay timings. Use the physical
instructions for the additional three-route comparison. Verification of an
existing checksum manifest is a separate operation from re-executing solvers.
