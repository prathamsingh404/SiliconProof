# Research log • 12 December 2026

Reviewed abstracts, tool manuals, local command help and upstream READMEs. Dates
for arXiv links denote initial posting unless a venue is named. Findings below
are authors' reports, independent reproduction is a separate task. A dash in the
code column means implementation availability or compatibility was not verified.

|Source, author, date and venue|Evaluation, dependencies and finding|Boundary and integration decision|Code|
|---|---|---|---|
|[VerilogEval](https://arxiv.org/abs/2309.07544), Liu et al., ICCAD 2023|HDLBits tasks with transient comparisons to gold|Simulation can miss traces. Treat completion separately.|[NVlabs](https://github.com/NVlabs/verilog-eval)|
|[Revisiting VerilogEval](https://arxiv.org/abs/2408.11053), Pinckney et al., Aug 2024 preprint|Prompt variants, instruction tasks, failure categories, Icarus|Prompt sensitivity warrants separate task types. Upstream calls for Icarus 12, local 14 is unsuitable for claiming comparable scores.|same repo c498220d0a52248f8e3fdffe279075215bde2da6|
|[RTLLM](https://arxiv.org/abs/2308.05345), Lu et al., Aug 2023 preprint|Natural language, testbench, human design, synthesis. Syntax, function and quality differ.|v2.1 corrected prompts and tests. Record revision and simulator ports separately.|[HKUST](https://github.com/hkust-zhiyao/RTLLM) 51ed553d0ffd32797a1a0a13e051656bf302c81f|
|[RTLFixer](https://arxiv.org/abs/2311.16543), Tsai et al., Nov 2023 preprint|Compiler feedback and retrieval for syntax repair|Useful compiler baseline. Compilability alone leaves logic errors.|—|
|[CirFix](https://doi.org/10.1145/3503222.3507763), Ahmad et al., ASPLOS 2022|Search over Verilog edits with simulation fitness on faulty designs|Test quality bounds fitness. Preserve supplied buggy/testbench pairs for future comparisons.|—|
|[RTL-Repair](https://kevinlaeufer.com/pdfs/rtl_repair_kevin_laeufer_asplos2024.pdf), Laeufer et al., ASPLOS 2024|Symbolic template repair against traces on defect benchmarks|Templates constrain expressiveness. Compare repair budget and test format before scoring.|[RTL-Repair](https://github.com/ekiwi/rtl-repair)|
|[VeriGen](https://arxiv.org/abs/2308.00708), Thakur et al., Jul 2023 preprint|Verilog fine tuning and functional generation evaluation|Model training is outside scope. Consider a provider baseline.|—|
|[RTL-Repo](https://arxiv.org/abs/2405.17378), Allam and Shalan, May 2024 preprint|Repository context in large-project completion|Single-module tests cannot establish repository-scale performance.|—|
|[TuRTLe](https://arxiv.org/abs/2504.01986), Garcia-Gasulla et al., MLCAD 2025|Unified model benchmarking across datasets using API inference|Use as external evaluator. Avoid pooling unlike tasks.|[BSC](https://github.com/HPAI-BSC/TuRTLe)|
|[RTL-BenchMT](https://github.com/hkust-zhiyao/RTL-BenchMT), Wang et al., DAC 2026|Prompt revisions, Icarus or Cocotb. v2 adds SpecIR and 438 variants.|Keep paired original/revised prompts and inherited licenses. Variants may still be contaminated.|4a773170f80b80a216a6ecb6b5948f53684eee22|
|[Open-Source LLM-Driven Formal Verification](https://arxiv.org/abs/2607.28877), Tran, Jul 2026 preprint|Yosys/SBY/Z3 with generated properties, six tasks. Reports cover vacuity and ambiguity.|Close precedent. Require reviewed properties, explicit cover outcomes and immutable objectives.|—|
|[REFORGE](https://arxiv.org/abs/2611.33748), Hossain et al., Nov 2026 preprint|288 runs, three backends. Separate simulation, formal, preservation, security and synthesis evidence reduces apparent repair rate.|Direct overlap with evidence accumulation. No security scanner equivalence claimed.|—|
|[FormalFixer](https://arxiv.org/abs/2611.24037), Yu and Zhang, Nov 2026 preprint|Intent alignment, counterexample cones and assertion/RTL refinement under FPV|An inconsistent spec may cause failure. Require human approval for a new spec instead of allowing solver-driven relaxation.|—|

## Tool investigation

* [OSS CAD Suite](https://github.com/YosysHQ/oss-cad-suite-build) relocatable
  Linux x64 archive 2026-12-11, 704518106 bytes, 2.3 GiB extracted. SHA-256
  3785d19e74ea2fece2366f6778c313aef08910e5097d9f685ace2b5ab90dcfa9
  checked before extraction. Python 3.12.3 venv resolution recorded in requirements.lock.
* [Icarus](https://steveicarus.github.io/iverilog/usage/command_line_flags.html)
  -g2012 and vvp worked for modulo arithmetic. [Verilator](https://verilator.org/guide/latest/exe_verilator.html)
  lint-only enables diagnostics without a simulator build. 4-state simulation
  can expose uninitialized bits that a two-state solver concretizes.
* [Yosys passes](https://yosyshq.readthedocs.io/projects/yosys/en/latest/cmd/index_passes.html)
  and local help write_json/synth confirm port bits, parameter defaults, hierarchy,
  process lowering and ABC mapping. Infer state before optimizing, check for
  latches and loops. Generic gates and mapped Liberty area have different units.
* [SBY reference](https://yosyshq.readthedocs.io/projects/sby/en/latest/reference.html).
  SMT bit-vector BMC asks if any initial path violates safety in k frames.
  Induction additionally checks a step from arbitrary invariant states. A failed
  step may be unreachable. SAT-based PDR learns clauses excluding bad predecessors.
  Cover seeks an existential witness. Neither cover nor safety proves fairness.
  Sequential equivalence needs a shared reset history and equal observed cycles.
* Physical flow requires compatible Liberty timing arcs and LEF geometry, DEF
  placement/routing, clock tree, extracted parasitics, setup and hold analysis.
  Geometry checks and netlist comparison answer different questions. Default
  switching power is an estimate. See phase 8 for tool-specific scope.

## Additional release review

* [AssertSolver](https://arxiv.org/abs/2503.04057), Jie Zhou et al.,
  6 March 2025 preprint, [IEEE publication](https://ieeexplore.ieee.org/abstract/document/11133324).
  Uses synthetic training cases and error responses for debugging simulation
  assertion failures. Its bug-fixing benchmark motivates classifying failures
  before prompting. Evaluation of the released model and its training stack
  was outside this experiment. No cross-benchmark pass-rate comparison.
* [AssertLLM](https://doi.org/10.1145/3658617.3697756), [Fang et al. preprint](https://arxiv.org/abs/2402.00386),
  ASP-DAC 2025. Multi-LLM processing of specification documents produces
  assertions for evaluation. Candidate assertions could be presented for
  human review. They would require a new contract before controlling a run.
  No dependency on this implementation and no reproduction claim.
* The [Yosys technology mapping manual](https://yosyshq.readthedocs.io/projects/yosys/en/latest/cmd/index_passes_techmap.html),
  installed Yosys help for setundef and the SBY abc adapter confirmed formal
  lowering and support for PDR in prove mode. An induction failure and an
  actual bounded counterexample must be handled separately.
* [OpenROAD](https://openroad.readthedocs.io/), its installed Python binding
  signatures and local help established floorplan, CTS, DRT, extraction and
  reporting commands. [SKY130](https://skywater-pdk.readthedocs.io/en/main/)
  platform files came from the pinned ORFS revision described in INSTALL.
  The archive for OpenROAD Python 0.0.1 used SHA-256
  4f6b8f946720b29e456828880bdacf065f1d543be6e42123159f03e25913acf6.
* Upstream prompt smoke checks read VerilogEval v2 Prob001, RTLLM v2.1
  Arithmetic/Adder/adder_8bit and the 50-entry RTL-BenchMT rtllm_v2.1.json.
  Five records marked ambiguity_fixed. Only prompts and metadata entered the
  adapter. No code, answers or benchmark text redistributed.
