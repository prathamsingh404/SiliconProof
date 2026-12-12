# SiliconProof
## Master Engineering Specification, Research Instructions and Implementation Roadmap

---

# 0. Your role and responsibilities

Act as a senior multidisciplinary research engineer with expertise in:

- Digital electronics and computer architecture.
- ASIC and FPGA design.
- Verilog and SystemVerilog.
- Electronic Design Automation (EDA).
- Register Transfer Level (RTL) design.
- Formal hardware verification.
- SAT and SMT solving.
- Logic synthesis.
- Static timing analysis.
- Physical chip design.
- Compiler and program analysis.
- Large language model inference.
- Agentic AI systems.
- Python systems engineering.
- Experimental methodology and reproducible research.

You are responsible for designing and implementing a serious open-source research engineering project named **SiliconProof**.

Do not treat this project as a hackathon submission, college assignment, LLM wrapper, chatbot or superficial proof of concept.

The project should demonstrate technical capabilities relevant to engineering and research teams at organizations such as NVIDIA, Intel, AMD, Qualcomm, Synopsys, Cadence, Google, ChipAgents and other semiconductor engineering companies.

The project is inspired by existing breakthroughs in AI-assisted semiconductor design. Its purpose is to turn established research techniques into a reliable, accessible, independently testable engineering system.

Do not claim that this project invents a fundamentally new algorithm unless a specific contribution is supported by a comprehensive literature review and experimental evidence.

Prioritize correctness, technical depth, reproducibility, maintainability and usefulness over feature count.

---

# 1. Project identity

Project name: SiliconProof

Repository name: silicon-proof

Python package name: siliconproof

Command-line interface: siliconproof

Full project title:

**SiliconProof: Verification-Guided Agentic RTL Design and Hardware Optimization Engine**

Suggested repository description:

> An open-source RTL generation and repair engine combining large language models, formal verification, counterexample-guided debugging, logic synthesis and correctness-preserving hardware optimization.

Primary project categories:

- AI for semiconductor engineering.
- Formal hardware verification.
- AI-assisted EDA.
- Digital hardware design.
- Hardware-aware optimization.
- Research engineering.

---

# 2. Mandatory autonomous development protocol

These instructions apply throughout the entire project, not merely during the initial implementation.

## 2.1 Do not implement everything at once

Divide the project into small, independently testable engineering milestones.

Every milestone must contain:

1. Research.
2. Technical planning.
3. Implementation.
4. Unit testing.
5. Integration testing.
6. Code review.
7. Comparison against the original requirements.
8. Documentation.
9. A decision about whether the implementation is ready to proceed.

Do not generate hundreds of files in the initial implementation.

Do not create entire subsystems that have not been tested against real tools.

Build the smallest functional vertical slice first.

## 2.2 Mandatory reflection checkpoints

After every three to five meaningful implementation tasks, or whenever a subsystem is completed, pause feature development and perform a structured engineering review.

A pause means stopping new implementation to review evidence, not artificially waiting or sleeping.

During each checkpoint:

- Re-read this master specification.
- Read the repository's AGENTS.md.
- Read the current implementation plan.
- Inspect the actual git diff.
- Examine recently modified source files.
- Run the relevant tests.
- Inspect actual EDA tool outputs.
- Confirm that no previous functionality has regressed.
- Identify incorrect assumptions.
- Identify unnecessary abstractions.
- Identify security or isolation weaknesses.
- Identify missing edge cases.
- Compare implemented behavior against the original objective.
- Search official documentation or research papers if a technical uncertainty remains.
- Correct discovered issues before continuing.

Do not continue adding features to a fundamentally broken subsystem.

## 2.3 Research whenever necessary

Whenever encountering an unfamiliar algorithm, unsupported language feature, dependency incompatibility, unexplained synthesis result or formal verification failure:

1. Inspect the official tool documentation.
2. Examine the relevant upstream source code.
3. Search for associated research papers.
4. Inspect upstream issues and discussions where relevant.
5. Build a minimal experiment to validate assumptions.
6. Record the findings.
7. Resume implementation only after obtaining adequate evidence.

Do not rely solely on memorized knowledge when dealing with tool versions, APIs, solver behavior or EDA configuration formats.

Never invent command-line flags, configuration keys, tool capabilities or paper results.

If internet access is unavailable, document the limitation and use locally available documentation. Do not fabricate research findings.

## 2.4 Persistent project memory

Create and maintain the following files:

- AGENTS.md
- docs/MASTER_SPEC.md
- docs/ROADMAP.md
- docs/ARCHITECTURE.md
- docs/RESEARCH_LOG.md
- docs/DEVELOPMENT_LOG.md
- docs/DECISIONS.md
- docs/KNOWN_ISSUES.md
- docs/LIMITATIONS.md
- docs/REQUIREMENTS_TRACEABILITY.md

Store the complete master specification in docs/MASTER_SPEC.md.

Keep AGENTS.md concise. It should direct future Codex sessions to the appropriate project documents and summarize the most important invariants.

Do not repeatedly copy the complete master specification into multiple files.

Maintain DEVELOPMENT_LOG.md with:

- Completed tasks.
- Files changed.
- Commands executed.
- Tests executed.
- Actual results.
- Failed experiments.
- Technical decisions.
- Remaining work.
- Next implementation step.

Maintain a requirements traceability matrix that maps major requirements to implementation files, test cases and completion status.

Before every new development session, read these documents and inspect the current repository state.

Never assume that a task was completed simply because a previous session claimed it was complete.

## 2.5 Definition of done

A feature is considered complete only when:

- Its implementation exists.
- Its expected behavior is documented.
- Its failure modes are handled.
- Relevant tests have been executed.
- Actual tool execution has been demonstrated where required.
- Its limitations are documented.
- There are no known critical regressions.
- It has passed the appropriate engineering review checkpoint.

Mocked tests alone are not sufficient evidence that an EDA integration works.

## 2.6 Handling blockers

If an external dependency is unavailable:

- Identify the exact blocker.
- Record the attempted commands and error messages.
- Consult official documentation.
- Attempt reasonable supported alternatives.
- Continue independently useful development where possible.
- Mark dependent features as blocked, not completed.

Do not spend unlimited time repeatedly attempting the same unsuccessful installation.

Never hide a blocker using fabricated data, silent fallbacks or fake success responses.

---

# 3. The problem SiliconProof solves

Modern LLMs can generate syntactically convincing Verilog code.

However, syntactically correct Verilog is not necessarily correct hardware.

A generated hardware module can:

- Compile successfully but implement incorrect functionality.
- Pass a limited testbench while failing untested scenarios.
- Introduce incorrect reset behavior.
- Infer unintended latches.
- Mishandle signed arithmetic.
- Contain width truncation errors.
- Violate handshake protocols.
- Mishandle simultaneous FIFO reads and writes.
- Lose or duplicate transactions.
- Introduce simulation-synthesis mismatches.
- Contain unreachable states.
- Satisfy weak or vacuous assertions.
- Synthesize successfully but produce inefficient hardware.
- Violate setup or hold timing requirements.
- Change its external behavior during optimization.

Conventional AI generation workflows frequently emphasize whether a design compiles or passes a provided testbench.

SiliconProof must go further.

It should create an evidence-driven engineering workflow in which hardware candidates are accepted only when they satisfy independently enforced verification obligations.

The system must explicitly distinguish:

- Generated.
- Syntactically valid.
- Functionally tested.
- Bounded-model checked.
- Formally proven for specified properties.
- Equivalent to a reference design.
- Synthesizable.
- Physically implemented.
- Timing-compliant under specified constraints.
- Inconclusive.
- Rejected.

These states must never be treated as interchangeable.

---

# 4. Project objectives

## 4.1 Primary objective

Build a local-first, modular engineering engine that can:

1. Accept a hardware specification.
2. Translate it into a structured hardware contract.
3. Identify missing or ambiguous requirements.
4. Generate candidate RTL using an LLM.
5. Validate the module interface.
6. Perform linting.
7. Execute functional simulation.
8. Evaluate independently defined formal properties.
9. Extract counterexamples from failing proofs.
10. Produce targeted RTL repairs.
11. Rerun previous verification checks.
12. Establish logical correctness within a clearly defined scope.
13. Perform logic synthesis.
14. Evaluate hardware implementation quality.
15. Generate optimization candidates.
16. Prove that optimization preserves required behavior.
17. Select valid candidates using configurable engineering objectives.
18. Export reproducible verification evidence.

## 4.2 Secondary objective

Allow users to supply existing Verilog or SystemVerilog modules instead of generating new RTL.

This mode should support:

- RTL verification.
- Existing bug diagnosis.
- Counterexample-guided repair.
- Synthesis analysis.
- Equivalence checking.
- Hardware optimization.

A significant part of the system must remain useful without an LLM.

## 4.3 Long-term objective

Create a research-ready platform that supports experiments comparing:

- Different language models.
- Different RTL generation strategies.
- Simulation-only repair.
- Formal-feedback repair.
- Counterexample compression.
- Candidate localization strategies.
- Verification-aware scheduling.
- Local versus remote inference.
- Correctness-preserving PPA optimization.

Do not attempt to build a replacement for commercial semiconductor design platforms.

---

# 5. Scope and non-goals

## 5.1 Initial supported hardware

Begin with small, synthesizable digital hardware modules.

Support:

- Combinational logic.
- Single-clock sequential logic.
- Synchronous reset.
- Explicitly supported asynchronous reset configurations later.
- Parameterized data widths.
- Finite state machines.
- Counters.
- ALUs.
- Multiplexers.
- Arbiters.
- FIFOs.
- Ready-valid interfaces.
- Small arithmetic pipelines.
- Small communication controllers.

Use a documented synthesizable SystemVerilog subset.

## 5.2 Initially unsupported

Do not initially attempt:

- Entire modern CPUs or GPUs.
- Analog integrated circuits.
- Mixed-signal design.
- Arbitrary multi-clock architectures.
- Clock-domain crossing verification.
- Metastability modeling.
- Full IEEE SystemVerilog language support.
- Arbitrary UVM verification environments.
- Industrial-scale SoCs.
- Proprietary process design kits.
- Commercial EDA tool dependencies.
- Foundry-certified tapeout signoff.
- Training a foundation model from scratch.
- Autonomous fabrication.
- Large-scale distributed agent systems.

Document unsupported features and fail explicitly when encountering them.

---

# 6. Target hardware and development environment

The primary development machine is approximately:

- Windows 11.
- AMD Ryzen 7 260.
- NVIDIA RTX 5050 Laptop GPU.
- 8 GB dedicated VRAM.
- 24 GB DDR5 system RAM.

The project must not require H100, A100 or multi-GPU infrastructure.

## 6.1 Operating system

Use Ubuntu under WSL2 or a native Linux environment as the primary EDA execution environment.

Windows-native installation of every EDA dependency is not a requirement.

Research and verify the current recommended installation methods.

Prefer storing active Linux build files inside the Linux filesystem rather than Windows-mounted directories when filesystem performance matters.

## 6.2 Resource management

EDA tools are primarily CPU- and memory-intensive. Local model inference may use the GPU.

Initial configurable defaults:

- Two concurrent EDA jobs.
- Two to four CPU threads per expensive process.
- Small bounded formal verification depths during development.
- Explicit wall-clock timeouts.
- Limited concurrent model inference.
- Configurable artifact storage limits.
- Optional physical-design execution.

These are starting values, not hard-coded guarantees.

Measure actual resource consumption and adjust defaults based on evidence.

## 6.3 Installation safety

Do not automatically:

- Remove existing software.
- Delete Docker or WSL data.
- Modify system-wide environment configuration.
- Download unnecessarily large model checkpoints.
- Install commercial dependencies.
- Run privileged installation scripts without approval.
- Incur paid API or cloud-compute costs without approval.

Provide documented installation commands and explain required disk space.

The core verification pipeline must work without downloading an LLM.

---

# 7. Mandatory preliminary research

Before implementing the main architecture, conduct a targeted literature review and tool compatibility investigation.

Study the following areas.

## 7.1 AI-based RTL generation

Research:

- VerilogEval.
- VerilogEval v2.
- RTLLM.
- RTLFixer.
- RTL-Repair.
- CirFix.
- VeriGen.
- RTL-Repo.
- TuRTLe.
- RTL-BenchMT.
- REFORGE.
- FormalFixer.
- Open-source LLM-driven formal verification pipelines.
- Relevant recent papers from DAC, ICCAD, DATE, ASP-DAC, ASPLOS and MLCAD.

Sources:

https://github.com/NVlabs/verilog-eval

https://github.com/hkust-zhiyao/RTLLM

https://github.com/HPAI-BSC/turtle

https://github.com/hkust-zhiyao/RTL-BenchMT

https://arxiv.org/abs/2309.07544

https://arxiv.org/abs/2408.11053

https://arxiv.org/abs/2504.01986

https://arxiv.org/abs/2607.28877

https://arxiv.org/abs/2611.33748

https://arxiv.org/abs/2611.24037

Search for additional papers where appropriate.

## 7.2 Formal verification

Understand:

- Hardware transition systems.
- Symbolic execution.
- SAT solving.
- SMT solving.
- Boolean satisfiability.
- Bit-vector reasoning.
- Bounded model checking.
- Temporal induction.
- Property-directed reachability.
- Safety properties.
- Liveness properties.
- Assertions.
- Assumptions.
- Cover properties.
- Counterexamples.
- Vacuous proofs.
- Sequential equivalence.
- Combinational equivalence.
- Initial-state semantics.
- Reset assumptions.
- Two-state versus four-state logic.

## 7.3 Logic synthesis

Understand:

- RTL elaboration.
- Intermediate representations.
- Technology-independent optimization.
- Logic simplification.
- Technology mapping.
- Standard-cell libraries.
- Netlists.
- Combinational paths.
- Register inference.
- Latch inference.
- Memory inference.
- ABC-based logic optimization.
- Design hierarchy.

## 7.4 Physical design

Understand:

- Process design kits.
- Liberty files.
- LEF and DEF.
- Floorplanning.
- Placement.
- Clock tree synthesis.
- Routing.
- Parasitic extraction.
- Static timing analysis.
- Setup and hold slack.
- Design rule checks.
- Layout versus schematic.
- GDSII.
- Estimated dynamic and leakage power.

## 7.5 Research output requirements

Create docs/RESEARCH_LOG.md.

For each important source, record:

- Title.
- Authors.
- Publication date.
- Publication venue or preprint status.
- Source URL.
- Core contribution.
- Available implementation.
- Dependencies.
- Evaluation methodology.
- Relevant findings.
- Limitations.
- Overlap with SiliconProof.
- Potential integration opportunities.

Create docs/RELATED_WORK.md containing a comparative feature matrix.

Explicitly investigate whether our intended contributions are already implemented by REFORGE, FormalFixer, TuRTLe or other recent systems.

If a feature already exists, either reuse it appropriately, compare against it, or explain why an independent implementation is justified.

Respect upstream licenses and citations.

Do not claim novelty based on incomplete research.

---

# 8. Technology stack

## 8.1 Core programming language

Use Python as the primary orchestration language.

Prefer Python 3.11 initially because of ecosystem compatibility, but verify the chosen versions against the actual dependencies.

Do not introduce C++, Rust or another language unless there is a demonstrated technical need.

Use Verilog/SystemVerilog for hardware modules and formal harnesses.

## 8.2 Python libraries

Prefer a small dependency set:

- Pydantic: structured schemas and validation.
- Typer or argparse: command-line interface.
- Rich: terminal reports where useful.
- httpx: model API communication.
- pytest: testing.
- Hypothesis: property-based testing where appropriate.
- NumPy and pandas: optional benchmark analysis.
- Matplotlib: benchmark plots.
- Cocotb: Python-based hardware simulation.

Research version compatibility before pinning.

Avoid unnecessary frameworks.

Do not use LangChain, CrewAI or a large agent framework unless a specific, documented requirement cannot be met with a simple orchestration implementation.

## 8.3 Hardware tools

Core toolchain:

- Icarus Verilog.
- Verilator.
- Yosys.
- SymbiYosys.
- A supported SMT solver such as Z3, Boolector or Bitwuzla.
- EQY or an appropriately validated equivalence-checking backend.
- Cocotb.

Physical-design extension:

- OpenROAD.
- LibreLane or an equivalent supported open-source flow.
- OpenSTA where separately needed.
- SKY130 process design kit.
- KLayout or Magic for optional layout inspection.

## 8.4 LLM backend

Support pluggable providers:

- Ollama.
- LM Studio through a compatible local API.
- OpenAI-compatible API servers.
- Optional remote model APIs.
- Deterministic replay provider for reproducible testing.

Use small coding-oriented language models that fit available hardware.

Start with suitable 1.5B–7B class models using supported quantized configurations where appropriate.

Do not assume every quantized 7B model will fit in 8 GB VRAM at every context length.

Benchmark actual latency and memory usage.

---

# 9. High-level system architecture

Use a modular pipeline with clear trust boundaries.

Conceptual data flow:

    Hardware specification
             |
             v
    Specification ingestion
             |
             v
    Structured hardware contract
             |
             v
    Ambiguity detection
             |
             v
    Approved verification obligations
             |
             v
    RTL generation or imported RTL
             |
             v
    Interface checking
             |
             v
    Lint and elaboration
             |
             v
    Functional simulation
             |
             v
    Formal verification
             |
             v
    Counterexample analysis
             |
             v
    RTL repair and regression verification
             |
             v
    Accepted correctness baseline
             |
             v
    Synthesis
             |
             v
    Equivalence checking
             |
             v
    Physical implementation
             |
             v
    Correctness-preserving optimization
             |
             v
    Evidence packaging and final report

The diagram is conceptual. Actual execution may branch or terminate based on verification results.

The architecture must contain the following logical subsystems:

1. Specification engine.
2. Contract approval engine.
3. Model provider interface.
4. RTL generation engine.
5. Tool execution infrastructure.
6. Interface and lint verification.
7. Functional verification.
8. Formal verification.
9. Counterexample processing.
10. Repair orchestration.
11. Synthesis.
12. Equivalence checking.
13. Physical implementation.
14. Optimization.
15. Benchmarking.
16. Artifact storage.
17. Reporting.

Each subsystem must have a well-defined interface and typed inputs and outputs.

Avoid circular dependencies.

---

# 10. Proposed repository architecture

Use the following as a target architecture, not a requirement to create all files immediately.

Create files only when their functionality is implemented.

    silicon-proof/
    |
    |-- AGENTS.md
    |-- README.md
    |-- LICENSE
    |-- CITATION.cff
    |-- CONTRIBUTING.md
    |-- SECURITY.md
    |-- pyproject.toml
    |-- .gitignore
    |-- .env.example
    |
    |-- src/
    |   `-- siliconproof/
    |       |-- __init__.py
    |       |-- cli.py
    |       |-- config.py
    |       |-- exceptions.py
    |       |
    |       |-- core/
    |       |   |-- models.py
    |       |   |-- pipeline.py
    |       |   |-- state.py
    |       |   |-- workspace.py
    |       |   |-- policies.py
    |       |   `-- artifacts.py
    |       |
    |       |-- specification/
    |       |   |-- schema.py
    |       |   |-- parser.py
    |       |   |-- ambiguity.py
    |       |   |-- approval.py
    |       |   `-- obligations.py
    |       |
    |       |-- llm/
    |       |   |-- base.py
    |       |   |-- registry.py
    |       |   |-- ollama.py
    |       |   |-- openai_compatible.py
    |       |   |-- replay.py
    |       |   |-- prompts.py
    |       |   `-- responses.py
    |       |
    |       |-- generation/
    |       |   |-- generator.py
    |       |   |-- extraction.py
    |       |   |-- validation.py
    |       |   `-- candidates.py
    |       |
    |       |-- eda/
    |       |   |-- runner.py
    |       |   |-- discovery.py
    |       |   |-- iverilog.py
    |       |   |-- verilator.py
    |       |   |-- yosys.py
    |       |   |-- symbiyosys.py
    |       |   |-- eqy.py
    |       |   `-- librelane.py
    |       |
    |       |-- verification/
    |       |   |-- interface.py
    |       |   |-- lint.py
    |       |   |-- simulation.py
    |       |   |-- formal.py
    |       |   |-- equivalence.py
    |       |   |-- regression.py
    |       |   `-- mutation.py
    |       |
    |       |-- counterexamples/
    |       |   |-- trace.py
    |       |   |-- vcd.py
    |       |   |-- normalization.py
    |       |   |-- localization.py
    |       |   |-- compression.py
    |       |   `-- replay.py
    |       |
    |       |-- repair/
    |       |   |-- controller.py
    |       |   |-- diagnosis.py
    |       |   |-- patch.py
    |       |   |-- strategies.py
    |       |   `-- ranking.py
    |       |
    |       |-- synthesis/
    |       |   |-- netlist.py
    |       |   |-- statistics.py
    |       |   `-- constraints.py
    |       |
    |       |-- physical/
    |       |   |-- flow.py
    |       |   |-- metrics.py
    |       |   |-- timing.py
    |       |   `-- reports.py
    |       |
    |       |-- optimization/
    |       |   |-- objectives.py
    |       |   |-- candidates.py
    |       |   |-- pareto.py
    |       |   `-- controller.py
    |       |
    |       |-- benchmarks/
    |       |   |-- registry.py
    |       |   |-- runner.py
    |       |   |-- metrics.py
    |       |   `-- adapters/
    |       |
    |       `-- reporting/
    |           |-- manifest.py
    |           |-- json_report.py
    |           `-- html_report.py
    |
    |-- designs/
    |   |-- combinational/
    |   |-- sequential/
    |   |-- arithmetic/
    |   |-- protocols/
    |   `-- memory/
    |
    |-- benchmarks/
    |   |-- manifests/
    |   |-- development/
    |   |-- evaluation/
    |   `-- third_party/
    |
    |-- experiments/
    |   |-- configs/
    |   |-- scripts/
    |   `-- analysis/
    |
    |-- tests/
    |   |-- unit/
    |   |-- integration/
    |   |-- end_to_end/
    |   |-- regression/
    |   `-- fixtures/
    |
    |-- scripts/
    |   |-- bootstrap.sh
    |   |-- doctor.sh
    |   `-- run_smoke_tests.sh
    |
    |-- configs/
    |   |-- default.toml
    |   |-- local_gpu.toml
    |   `-- physical_sky130.toml
    |
    |-- examples/
    |-- docs/
    |-- results/
    |-- runs/
    |
    `-- .github/
        `-- workflows/
            |-- ci.yml
            `-- eda-integration.yml

Simplify this structure if fewer modules adequately address the requirements.

Do not create dozens of empty files, redundant classes or placeholder implementations.

---

# 11. Core data models

Establish stable, typed data contracts early.

## 11.1 HardwareContract

Represent approved design intent.

Required information:

- Schema version.
- Unique design identifier.
- Top-level module name.
- Description.
- Clock definitions.
- Reset definitions.
- Ports.
- Parameters.
- Legal parameter configurations.
- Functional requirements.
- Latency requirements.
- Environment assumptions.
- Forbidden behavior.
- Verification obligations.
- Timing constraints.
- Approval status.
- Specification hash.

Each functional requirement must have a stable identifier such as FIFO-REQ-001.

Each formal property must reference the requirement it verifies.

## 11.2 RTLCandidate

Fields should include:

- Candidate identifier.
- Parent candidate identifier.
- Design identifier.
- Source file paths.
- Content hash.
- Contract hash.
- Generation method.
- Model identifier.
- Model configuration.
- Creation timestamp.
- Repair iteration.
- Patch summary.
- Artifact references.

Candidates must be immutable after registration.

Repairs create new candidate versions instead of overwriting previous evidence.

## 11.3 ToolResult

Fields:

- Tool name.
- Tool version.
- Command arguments.
- Execution environment identifier.
- Start and completion timestamps.
- Wall-clock duration.
- Return code.
- Execution status.
- Standard output path.
- Standard error path.
- Produced artifact paths.
- Parsed diagnostics.
- Timeout information.

Distinguish process execution status from semantic verification status.

A successful process exit does not necessarily mean a hardware design passed verification.

## 11.4 VerificationResult

Fields:

- Verification stage.
- Candidate identifier.
- Contract hash.
- Property identifiers.
- Verification method.
- Status.
- Solver name.
- Solver version.
- Bound or induction depth.
- Assumptions.
- Counterexample references.
- Diagnostic references.
- Artifact hashes.

Support statuses such as:

- NOT_RUN
- PASS
- FAIL
- BOUNDED_PASS
- PROVEN
- UNKNOWN
- TIMEOUT
- TOOL_ERROR
- BLOCKED
- UNSUPPORTED
- NOT_APPLICABLE

Never convert UNKNOWN, TIMEOUT or TOOL_ERROR into PASS.

## 11.5 RepairAttempt

Record:

- Original candidate.
- Proposed candidate.
- Failure classification.
- Evidence supplied to the model.
- Prompt hash.
- Model response reference.
- Applied patch.
- Patch size.
- Repair duration.
- Model token usage, where available.
- Verification results.
- Acceptance decision.
- Rejection reason.

## 11.6 PhysicalMetrics

Represent:

- PDK and library.
- Flow version.
- Clock target.
- Analysis corner.
- Placement utilization.
- Standard-cell count.
- Standard-cell area.
- Core area.
- Die area.
- Worst negative slack.
- Total negative slack.
- Setup violations.
- Hold violations.
- Dynamic power estimate.
- Leakage power estimate.
- Total power estimate.
- DRC and LVS results where available.
- Source report references.

Unknown metrics must remain null or explicitly unavailable.

Never fabricate zero values for missing metrics.

---

# 12. Specification ingestion and structured hardware contracts

Implement three input modes.

## Mode A: Structured specification

A JSON or YAML document describing the module.

This is the initial required mode.

## Mode B: Natural language specification

The user supplies a plain-language description.

An LLM translates it into a proposed structured contract.

The proposed contract must be reviewed or explicitly accepted before formal verification claims are produced.

## Mode C: Existing RTL

The user supplies RTL and an independent contract.

The system verifies or repairs the existing implementation.

## 12.1 Example hardware specification

Example:

    schema_version: 1
    design_id: sync_fifo_001
    module: sync_fifo

    parameters:
      DATA_WIDTH: 8
      DEPTH: 4

    clock:
      signal: clk
      edge: rising

    reset:
      signal: rst
      active: high
      synchronous: true

    requirements:
      - id: FIFO-REQ-001
        description: Reset clears occupancy.

      - id: FIFO-REQ-002
        description: Occupancy remains between zero and DEPTH.

      - id: FIFO-REQ-003
        description: Accepted writes are returned in FIFO order.

      - id: FIFO-REQ-004
        description: Output remains stable during backpressure.

The real schema must additionally define complete ports, acceptance conditions, boundary behavior, initial state, latency, legal parameter values and the exact policy for simultaneous reads and writes.

Do not infer unspecified semantics silently.

## 12.2 Ambiguity detection

Identify missing information such as:

- Reset polarity.
- Reset synchronization.
- Whether outputs are registered.
- Exact transaction acceptance conditions.
- Overflow behavior.
- Underflow behavior.
- Signedness.
- Arithmetic overflow policy.
- Output latency.
- Parameter restrictions.
- Behavior during simultaneous events.
- Fairness requirements.

Example ambiguous input:

“Create a FIFO with full and empty flags.”

This is insufficient to establish a complete verification contract.

Determine whether:

- Writes when full are rejected or overwrite data.
- Reads when empty produce a default value or are invalid.
- Read data is combinational or registered.
- A simultaneous read and write is accepted when full.
- A simultaneous read and write is accepted when empty.
- Non-power-of-two depths are supported.

Mark unresolved requirements as needing review.

The model may propose alternative interpretations but must not silently change the specification.

---

# 13. Trusted verification contracts

This is a central architectural requirement.

Separate the system into two conceptual trust domains.

## 13.1 Untrusted proposal domain

Contains:

- LLM-generated RTL.
- LLM-generated repair patches.
- Suggested assertions.
- Suggested specification refinements.
- Model-generated diagnoses.
- Optimization proposals.
- Imported third-party candidate code.

These outputs are proposals, not verification authority.

## 13.2 Controlled verification domain

Contains:

- Approved specification.
- Approved assertions.
- Reference models.
- Regression tests.
- Hidden evaluation tests.
- Tool configuration.
- Verification policies.
- Acceptance logic.
- Recorded evidence.

The RTL generation and repair engines must not be able to modify these artifacts directly.

The verification contract is versioned and content-hashed.

If the specification changes:

1. Create a new contract version.
2. Record the reason.
3. Invalidate previous acceptance decisions that depended on the old contract.
4. Rerun all affected verification stages.

An LLM-generated assertion may be useful, but it is not trusted simply because the assertion compiles.

Do not permit a repair attempt to weaken its own verification obligations.

Examples of prohibited repair behavior:

- Deleting failing assertions.
- Adding assumptions solely to exclude failing behavior.
- Modifying expected test outputs to match incorrect RTL.
- Changing the top-level interface to avoid failures.
- Skipping test cases.
- Altering solver configuration to suppress failures.
- Removing difficult parameter configurations.
- Returning fabricated success messages.

---

# 14. EDA tool execution infrastructure

Build a robust common execution layer before implementing individual EDA adapters.

## 14.1 Tool discovery

Implement a command such as:

    siliconproof doctor

It should detect:

- Python version.
- Operating system.
- Available RAM and CPU information where accessible.
- Icarus Verilog.
- Verilator.
- Yosys.
- SymbiYosys.
- Available SMT solvers.
- EQY.
- Cocotb.
- LibreLane.
- Optional model endpoints.

Report exact versions and capabilities.

Separate required and optional dependencies.

Do not mark the entire system unavailable because the optional physical-design flow is missing.

## 14.2 Tool runner

Use structured subprocess argument lists.

Do not pass LLM-generated commands directly to a shell.

Implement:

- Configurable timeouts.
- Working-directory isolation.
- Environment variable filtering.
- Standard output capture.
- Standard error capture.
- Process-tree termination.
- Resource limits where supported.
- Cancellation.
- Output file limits.
- Deterministic artifact locations.
- Structured exception handling.

Do not use shell=True for untrusted arguments.

Construct EDA scripts using validated internal templates.

Validate filenames, module identifiers and paths before passing them to EDA tools.

## 14.3 Security boundary

Generated RTL must be treated as untrusted executable-like input.

Use isolated tool workspaces or containers for external candidate execution.

Prevent access to:

- API keys.
- SSH keys.
- User documents.
- Unrelated repositories.
- Host filesystem paths.
- Network resources unless explicitly required.

Where supported, run tool processes using:

- Restricted users.
- Read-only trusted input mounts.
- Writable temporary workspaces.
- Disabled network access.
- CPU and memory limits.
- Process-count limits.

Do not expose the Docker socket to candidate execution.

Reject or explicitly review unsupported file operations, arbitrary includes, simulator extensions, DPI interfaces and non-synthesizable constructs.

A temporary directory alone is not a complete security sandbox.

If secure isolation is unavailable, disclose that limitation and restrict execution to trusted local fixtures.

---

# 15. LLM provider architecture

The model backend must be interchangeable.

Define an interface conceptually similar to:

    class LLMProvider(Protocol):
        def generate(self, request: GenerationRequest) -> GenerationResponse:
            ...

Provider responsibilities:

- Accept a structured generation request.
- Submit it to the configured model.
- Apply timeouts.
- Return the original response.
- Return normalized content.
- Record model metadata.
- Record token usage when available.
- Report provider errors.

The orchestration layer must not depend on a specific model provider.

## 15.1 Model roles

Use distinct prompts for conceptual roles:

- Specification interpreter.
- RTL generator.
- Failure diagnosis assistant.
- Repair proposer.
- Optimization proposer.
- Review assistant.

These roles may use the same underlying model.

Do not create multiple concurrently running models merely to call the architecture multi-agent.

## 15.2 Structured model outputs

For RTL generation, require:

- Top module.
- Source code.
- Assumptions.
- Design explanation.
- Potential limitations.

For repair:

- Failure interpretation.
- Relevant source locations.
- Proposed change.
- Expected behavior.
- Candidate patch or replacement RTL.
- Explicit acknowledgment of uncertainty.

Validate all structured responses.

If invalid, perform a bounded correction attempt.

Do not assume every response is valid JSON or follows the requested format.

## 15.3 Deterministic replay provider

Implement a provider that reads previously recorded model responses.

This should support:

- Offline test execution.
- Regression tests.
- Reproduction of published experiments.
- Debugging failed model sessions.
- Comparison of repair orchestration changes.

Clearly distinguish replayed model responses from fresh model inference.

---

# 16. RTL generation

The generator receives:

- Approved contract.
- Supported SystemVerilog subset.
- Required module interface.
- Clock and reset behavior.
- Functional requirements.
- Coding constraints.
- Optional implementation hints.

The generator returns candidate RTL.

## 16.1 RTL coding rules

Prefer:

- Explicit signal widths.
- Clear signedness.
- Named parameters.
- always_comb for supported combinational logic.
- always_ff for supported sequential logic.
- Blocking assignments for appropriate combinational logic.
- Nonblocking assignments for sequential registers.
- Explicit default assignments.
- Explicit reset behavior.
- Parameter-safe calculations.
- Synthesizable constructs.

Research supported frontend syntax before standardizing on advanced constructs.

Avoid:

- Accidental latches.
- Uninitialized critical state.
- Multiple unintended signal drivers.
- Implicit nets.
- Unnecessary delays.
- Simulation-only system calls in synthesizable modules.
- Arbitrary vendor-specific primitives.
- Hidden verification assumptions inside candidate RTL.

Do not blindly rewrite valid RTL merely because it differs from preferred formatting.

## 16.2 Candidate extraction

Model output may contain Markdown or explanation.

Implement reliable extraction:

1. Identify the expected structured response.
2. Extract source code.
3. Normalize line endings.
4. Validate permitted file names.
5. Confirm that required module definitions exist.
6. Store raw response separately.
7. Register the candidate.

Do not use simplistic regex as the sole SystemVerilog parser.

Where possible, use actual elaboration and tool-generated interface information.

---

# 17. Interface validation

Before simulation or expensive formal verification, confirm that candidate RTL conforms to its approved interface.

Check:

- Top module name.
- Required ports.
- Unexpected ports.
- Port directions.
- Port widths.
- Parameter names.
- Parameter defaults where required.
- Parameter compatibility.
- Clock signal definitions.
- Reset definitions.

For parameterized modules, test representative legal configurations rather than only defaults.

Example:

A FIFO supporting DATA_WIDTH values 1, 8 and 16 and DEPTH values 2, 3, 4 and 8 must not be declared universally verified based on a single configuration.

Report exactly which configurations were tested or proven.

Use trusted elaboration output, such as a validated Yosys representation, where compatible.

---

# 18. Linting and failure classification

Integrate Verilator and Icarus Verilog.

Research the exact supported command-line options.

Identify and normalize diagnostics for:

- Syntax errors.
- Undeclared identifiers.
- Missing modules.
- Invalid assignments.
- Width mismatches.
- Signedness issues.
- Multiple drivers.
- Unused signals.
- Unreachable branches.
- Unintended latches.
- Combinational loops.
- Unsupported language features.
- Parameter elaboration failures.

Define warning severity policies.

Do not treat all warnings as equivalent.

For example:

- An unused signal may be informational.
- An unintended latch can be a correctness issue.
- A width mismatch may be intentional but must be reviewed.

Do not globally disable warnings to make generated RTL appear clean.

Store original tool diagnostics and normalized classifications.

---

# 19. Functional verification

Support independently authored simulation tests.

Use Cocotb where beneficial and direct HDL testbenches where simpler.

## 19.1 Test categories

Implement:

- Directed tests.
- Randomized tests.
- Boundary tests.
- Reset tests.
- Parameterized tests.
- Transaction-sequence tests.
- Regression tests.
- Reference-model comparison.
- Counterexample replay tests.

## 19.2 Reference models

Use simple, independently authored software models.

Examples:

- FIFO: Python deque with explicit acceptance semantics.
- ALU: Python integer arithmetic with bit-width masking.
- Counter: mathematical transition model.
- Arbiter: independent request/grant model.
- Ready-valid pipeline: transaction queue.

Avoid creating the reference model by translating the generated candidate RTL line by line.

The reference model should represent approved behavior independently.

## 19.3 Functional pass conditions

Do not report a pass unless:

- The simulator actually executed.
- Required test cases executed.
- No unexpected fatal errors occurred.
- Structured test results indicate success.
- Required checks were not skipped.

Do not rely on searching logs for the word PASS alone.

Generated HDL or stdout may contain misleading text.

Prefer structured test results and trusted wrapper-side validation.

---

# 20. Formal verification

Integrate Yosys and SymbiYosys using explicitly supported syntax.

Understand the formal frontend's limitations.

Do not assume that the open-source frontend supports arbitrary concurrent SystemVerilog Assertions.

Use supported assertions, assumptions, covers, clocked properties and past-value constructs.

## 20.1 Verification modes

Implement separate support for:

### Bounded model checking

Search for counterexamples up to a configured depth.

A bounded pass must be reported as BOUNDED_PASS.

It is not an unbounded proof.

### Unbounded safety proof

Attempt proof using supported induction or property-directed techniques.

Report PROVEN only when the tool establishes the specified property under documented assumptions.

### Cover analysis

Check whether important scenarios are reachable.

A failed or bounded cover check must not automatically be described as proof of unreachability.

## 20.2 Formal harness generation

For supported design families, create manually reviewed or deterministically generated property templates.

Every harness should document:

- Clock.
- Reset.
- Initial-state semantics.
- Environmental assumptions.
- Checked properties.
- Required parameter configuration.
- Covered scenarios.

Keep formal harnesses separate from generated DUT source where possible.

Example property families:

- Reset correctness.
- State bounds.
- No illegal state transitions.
- Mutual exclusion.
- Request/grant consistency.
- Data preservation.
- Transaction ordering.
- No unintended transaction duplication.
- Backpressure stability.
- Arithmetic equivalence.

## 20.3 Handling assumptions

Assumptions constrain what the formal engine considers possible.

Therefore:

- Every assumption must be justified.
- Every assumption must be mapped to the contract.
- Assumptions must not constrain away legal behavior.
- Assumptions must not depend on an intended result in a way that trivially proves it.
- Environment restrictions must be distinguished from design guarantees.

Do not assume that a successful solver result means the contract was adequately specified.

## 20.4 Proof vacuity

Implement practical vacuity checks.

Examples:

- Can reset be deasserted?
- Can a legal write occur?
- Can a legal read occur?
- Can the FIFO become full?
- Can it transition from full to non-full?
- Can backpressure occur?
- Can the antecedent of a property become true?
- Are assumptions jointly satisfiable?

Use covers and solver-supported checks where available.

Record which vacuity checks were performed.

Do not claim complete vacuity detection.

## 20.5 Liveness and fairness

Initially prioritize safety properties.

Only add liveness or fairness claims when their semantics and solver support are correctly established.

For example, eventual grant behavior requires an appropriate environment model and fairness assumptions.

Do not represent a bounded response-time property as a general unbounded liveness proof.

---

# 21. Verification strength through mutation testing

Implement a mutation-testing subsystem to assess whether verification obligations detect representative defects.

This is one of the important research and engineering components.

## 21.1 Mutation categories

For supported hardware designs, introduce controlled mutations such as:

- Off-by-one comparison.
- Incorrect reset value.
- Inverted control condition.
- Incorrect arithmetic operator.
- Signedness alteration.
- Incorrect bit slice.
- Missing enable condition.
- Incorrect FIFO full calculation.
- Incorrect FIFO empty calculation.
- Pointer update omission.
- Incorrect pointer wrap.
- Incorrect finite state machine transition.
- Incorrect arbitration priority.
- Output instability under backpressure.
- Lost or duplicated transaction.

Use deterministic mutation operators or independently authored faulty fixtures.

## 21.2 Mutation workflow

For every reference design:

1. Verify the original.
2. Generate or load a faulty variant.
3. Run the existing simulation suite.
4. Run formal verification.
5. Record which checks detected the mutation.
6. Classify surviving mutations.
7. Investigate equivalent or invalid mutants.

Do not count non-compiling mutants as evidence that functional assertions are strong.

Separate syntax-detected, simulation-detected and formally detected mutations.

## 21.3 Mutation score

Calculate:

Mutation score = killed valid non-equivalent mutants / total valid non-equivalent mutants.

Because equivalence may be difficult to establish, record unresolved equivalence separately.

Do not classify every surviving mutant as an undetected real bug without investigation.

## 21.4 Verification gap report

Generate a report identifying:

- Properties that detect multiple faults.
- Mutations detected only by formal verification.
- Mutations detected only by simulation.
- Mutations surviving both.
- Weakly covered requirements.
- Suggested new verification obligations.

Any newly proposed obligation requires review before becoming part of the trusted contract.

---

# 22. Counterexample processing engine

A formal counterexample is a concrete trace demonstrating a property violation under the verification model.

Raw solver outputs can be difficult for an LLM or engineer to interpret.

Build a counterexample processing engine.

## 22.1 Inputs

Support verified counterexample formats produced by the selected tools.

These may include:

- VCD.
- Yosys witness formats.
- Generated replay testbenches.
- Structured solver output.

Research actual format support before implementation.

Do not pretend to support a format that has not been tested.

## 22.2 Normalized representation

Convert traces into a structured representation containing:

- Failed property identifier.
- Failure cycle.
- Signal names.
- Signal widths.
- Signal values.
- Unknown values.
- Input transitions.
- Output transitions.
- Relevant internal state when available.
- Reset history.
- Source artifact references.

Preserve unknown and high-impedance values rather than silently coercing them to zero.

## 22.3 Example normalized counterexample

Consider a FIFO that incorrectly permits overflow.

    failed_property: FIFO-REQ-002
    failure_cycle: 5

    cycle  occupancy  write  read  full
    0      0          0      0     0
    1      1          1      0     0
    2      2          1      0     0
    3      3          1      0     0
    4      4          1      0     1
    5      5          1      0     1

    expected:
      occupancy must not exceed DEPTH

    observed:
      occupancy exceeds DEPTH

    suspected_region:
      write acceptance and occupancy update logic

This is an illustrative format, not a fabricated experimental result.

## 22.4 Trace compression

Implement deterministic compression strategies:

- Remove irrelevant constant signals from the summarized view.
- Preserve reset behavior.
- Preserve relevant input transitions.
- Preserve the failure cycle.
- Preserve a configurable context window.
- Prioritize signals associated with the failed property.
- Retain raw counterexample artifacts.

Compressed traces are summaries, not replacements for original evidence.

## 22.5 Fault localization

Start with interpretable methods:

- Map failed properties to relevant output signals.
- Inspect source locations reported by tools.
- Identify assignments affecting those signals.
- Use netlist connectivity where feasible.
- Trace backward through relevant logic dependencies.
- Rank candidate source regions.

Do not claim causal fault localization when using simple heuristics.

Distinguish confirmed failing behavior from suspected source locations.

## 22.6 Counterexample-to-simulation replay

Convert feasible concrete formal traces into deterministic simulation regression tests.

For each replay:

- Preserve input values.
- Preserve clock and reset sequencing.
- Preserve relevant event timing.
- Compare against the approved property or reference model.
- Verify that the original candidate fails.
- Verify that the repaired candidate no longer reproduces the failure.

Document differences between formal and simulation semantics.

If a trace cannot be reproduced due to unconstrained initial state, X semantics, abstract memories or internal symbolic variables, report REPLAY_UNSUPPORTED or an equivalent status.

Never silently discard failed replay attempts.

---

# 23. RTL repair engine

The repair controller is responsible for improving a candidate based on verified failure evidence.

Implement a deterministic controller around the model, not an unconstrained autonomous chat loop.

## 23.1 Failure categories

Classify failures into:

- Interface violation.
- Syntax failure.
- Elaboration failure.
- Functional failure.
- Formal property violation.
- Inconclusive proof.
- Synthesis failure.
- Equivalence failure.
- Physical implementation failure.
- Timing violation.
- Invalid specification.
- Environment or dependency failure.

Different failure categories require different strategies.

An induction failure producing UNKNOWN is not necessarily an RTL bug.

A tool installation failure must not be forwarded to the model as a functional design defect.

## 23.2 Repair evidence

Provide the model with:

- Approved contract.
- Original candidate RTL.
- Failed requirement.
- Trusted diagnostic summary.
- Relevant raw diagnostic excerpt.
- Counterexample summary if available.
- Previously attempted patches.
- Relevant regression failures.
- Repair restrictions.

Do not give the model uncontrolled access to evaluation-only or hidden holdout test cases.

## 23.3 Patch strategies

Implement support for:

1. Minimal source patch.
2. Local block replacement.
3. Complete candidate regeneration.
4. Deterministic rule-based repair where justified.

Prefer small targeted patches for localized defects.

Allow regeneration when the design architecture is fundamentally incorrect.

Store every candidate version.

## 23.4 Patch validation

Before executing the repaired design:

- Validate affected file paths.
- Confirm no trusted files were modified.
- Confirm that the external interface is preserved unless a contract revision was explicitly approved.
- Confirm the candidate hash changed.
- Detect duplicate candidates.
- Reject malformed patches.

## 23.5 Repair budget

Every repair run must have explicit limits.

Example starting configuration:

- Maximum repair attempts: 5.
- Maximum candidates per attempt: 2.
- Maximum model response length: configurable.
- Maximum tool runtime: configurable.
- Maximum cumulative runtime: configurable.
- Maximum API expenditure: zero unless explicitly configured.
- Maximum repeated identical failures: configurable.

Allow users to override these budgets.

Do not continue indefinitely.

## 23.6 Repair loop

Conceptual algorithm:

    candidate = initial_candidate
    seen_candidates = set()

    for attempt in repair_budget:
        results = verify(candidate)

        if acceptance_policy_satisfied(results):
            return candidate, results

        if specification_is_ambiguous(results):
            return needs_contract_review

        if failure_is_infrastructure_related(results):
            return blocked

        if results_are_inconclusive(results):
            apply_approved_inconclusive_policy()

        evidence = collect_failure_evidence(results)

        proposals = propose_repairs(candidate, evidence)

        valid_proposals = validate_and_deduplicate(proposals)

        candidate = select_next_candidate(valid_proposals)

    return best_evidenced_candidate_with_incomplete_status

This pseudocode describes the intended control flow.

The actual implementation must handle empty proposal sets, exceptions, multiple failing properties, candidate regressions, cancellation and evidence persistence.

## 23.7 Repair acceptance

A repair is accepted only after rerunning required correctness checks.

A repair that fixes one property while breaking another must be rejected.

Do not use the model's confidence as a correctness metric.

Do not discard previously failing counterexamples after a successful repair.

Add appropriate replayable traces to the regression suite.

---

# 24. Logic synthesis

Integrate Yosys as the initial synthesis backend.

## 24.1 Synthesis workflow

Support:

- Reading synthesizable RTL.
- Hierarchy validation.
- Elaboration.
- Parameter elaboration.
- Process conversion.
- Logic optimization.
- Structural checks.
- Technology-independent synthesis.
- Netlist export.
- Optional standard-cell mapping.

Generate tool scripts from validated configuration templates.

Do not hard-code a single design's module name.

## 24.2 Synthesis metrics

Extract:

- Wire count.
- Cell count.
- Register count.
- Combinational cell count.
- Memory-related structures where available.
- Latch count.
- Cell-type distribution.
- Mapped area when a suitable Liberty library is available.

Distinguish generic Yosys cell counts from technology-mapped physical area.

Do not report generic cell counts as square micrometers.

## 24.3 Synthesis artifacts

Store:

- Synthesis script.
- Full logs.
- JSON netlist where applicable.
- Synthesized Verilog netlist.
- Statistics.
- Tool versions.
- Candidate hash.
- Library hash.

Preserve exact reproducibility information.

---

# 25. Equivalence checking

Equivalence checking is essential to ensure that synthesis and optimization do not alter intended functionality.

Implement an equivalence-checking interface using EQY or an appropriately validated Yosys-based workflow.

## 25.1 Equivalence scenarios

Support where feasible:

- Original RTL versus synthesized netlist.
- Accepted RTL versus optimized RTL.
- Reference RTL versus candidate RTL.
- Candidate before and after structural refactoring.

## 25.2 Important semantics

Correctly handle:

- Initial-state assumptions.
- Reset sequences.
- Undefined and unknown values.
- Combinational versus sequential behavior.
- Parameter configurations.
- External interface mapping.
- Cycle-level latency.

Do not treat two designs as equivalent merely because they produce similar outputs for a small test set.

Do not assume arbitrary retiming or pipeline latency changes preserve cycle-level equivalence.

If a transformation changes latency, it requires a contract that explicitly permits that change and a suitable equivalence relation.

## 25.3 Gold reference selection

Use an independently accepted baseline as the gold reference.

Equivalence to an incorrect gold implementation does not establish correctness against the original specification.

Therefore, establish and record the reference design's verification status first.

## 25.4 Unsupported cases

When equivalence cannot be established:

- Record UNKNOWN or UNSUPPORTED.
- Preserve solver diagnostics.
- Do not promote the candidate as equivalent.
- Allow exploratory output only when explicitly labeled.

---

# 26. Physical implementation

Implement physical design after the core generation and verification pipeline is reliable.

Use LibreLane or a documented compatible OpenROAD-based flow.

Research the current installation procedure and supported PDK versions.

## 26.1 Initial physical target

Use an open SKY130 technology configuration with a compatible standard-cell library.

Freeze:

- PDK revision.
- Library revision.
- Tool versions.
- Flow configuration.
- Clock constraints.
- Timing corners.
- Utilization targets.

Begin with small designs that successfully complete the chosen flow.

Do not require physical implementation for core verification.

## 26.2 Physical stages

Where supported, execute:

1. Technology mapping.
2. Floorplanning.
3. Power distribution.
4. Placement.
5. Clock tree synthesis.
6. Routing.
7. Parasitic extraction.
8. Static timing analysis.
9. Design-rule evaluation.
10. Layout export.

Record stages that were completed and stages that were skipped.

## 26.3 Physical artifacts

Preserve relevant outputs:

- Mapped netlist.
- SDC constraints.
- DEF.
- GDSII where generated.
- Timing reports.
- Area reports.
- Power reports.
- Routing reports.
- DRC results.
- LVS results where available.
- Tool logs.

Do not commit all large physical artifacts into Git.

Provide artifact download or reproduction instructions.

## 26.4 Physical correctness limitations

A completed open-source RTL-to-GDSII flow does not automatically imply that a design is ready for commercial fabrication.

Distinguish:

- Educational physical implementation.
- Research-quality PPA analysis.
- DRC results from a particular flow.
- Foundry-qualified signoff.
- Actual fabricated silicon.

Do not claim tapeout readiness without appropriate evidence.

---

# 27. PPA evaluation

PPA represents power, performance and area.

## 27.1 Power

Extract supported estimates for:

- Dynamic power.
- Leakage power.
- Total power.

Record switching activity assumptions.

Where possible, use documented activity sources.

If vectorless or default activity estimation is used, label it clearly.

Do not describe estimated power as measured silicon power consumption.

## 27.2 Performance

Record:

- Target clock period.
- Worst negative slack.
- Total negative slack.
- Setup violations.
- Hold violations.
- Critical path information.

Only calculate an estimated achievable clock frequency when the methodology is appropriate and documented.

Do not blindly derive maximum clock frequency from an arbitrary timing report.

## 27.3 Area

Distinguish:

- Generic logic cell count.
- Mapped standard-cell area.
- Core area.
- Die area.

Always record units.

## 27.4 Fair comparison

When comparing candidates, preserve:

- Same PDK.
- Same library.
- Same clock target.
- Same timing corners.
- Same relevant input and output constraints.
- Same tool versions.
- Same physical-design configuration unless that configuration is the experiment variable.
- Same activity assumptions for power.

Report failed implementation runs.

Do not compare successful candidates only while omitting failures.

---

# 28. Correctness-preserving optimization

Optimization must occur only after a candidate satisfies its configured correctness acceptance policy.

## 28.1 Optimization candidates

Investigate:

- Boolean simplification.
- Redundant logic elimination.
- Equivalent arithmetic expressions.
- Resource sharing.
- Alternative multiplexer structures.
- Register enable improvements.
- State encoding changes.
- Efficient data-path organization.
- Appropriate synthesis configuration changes.

Start with transformations whose equivalence can be checked.

Do not introduce arbitrary pipeline stages or modify observable latency unless permitted by the contract.

## 28.2 Optimization controller

For each candidate:

1. Generate proposed optimization.
2. Validate source changes.
3. Run functional regression.
4. Run required formal properties.
5. Run equivalence checks.
6. Perform synthesis.
7. Evaluate relevant metrics.
8. Run physical implementation if configured.
9. Compare with accepted candidates.
10. Record acceptance or rejection.

An optimization with better area but incorrect behavior must always be rejected.

## 28.3 Multi-objective ranking

Use correctness as a hard constraint, not a weighted preference.

Only compare PPA among candidates satisfying the required correctness and feasibility conditions.

Implement Pareto-front analysis where appropriate.

Example objectives:

- Minimize standard-cell area.
- Minimize estimated power.
- Minimize timing violations.
- Minimize repair cost.

A candidate is Pareto dominated if another comparable candidate is no worse in every selected objective and strictly better in at least one.

Handle missing metrics explicitly.

## 28.4 Cost-aware physical optimization

Physical-design runs can be expensive.

Investigate a staged optimization policy:

- Cheap structural checks.
- Generic synthesis.
- Mapped synthesis.
- Timing estimates.
- Full physical implementation.

Use cheap stages to screen candidates while acknowledging that early metrics are imperfect predictors of post-route results.

Measure whether staged evaluation reduces computation without disproportionately discarding good candidates.

---

# 29. Main pipeline orchestration

Implement a predictable state machine.

Possible candidate states:

    CREATED
    CONTRACT_VALIDATED
    INTERFACE_VALIDATED
    LINT_PASSED
    SIMULATION_PASSED
    FORMAL_BOUNDED_PASS
    FORMAL_PROVEN
    SYNTHESIZED
    EQUIVALENCE_PASSED
    PHYSICALLY_IMPLEMENTED
    ACCEPTED
    REJECTED
    INCONCLUSIVE
    BLOCKED

Do not assume every design must pass through identical stages.

A combinational module may have a different formal workflow from a sequential module.

Represent verification evidence separately so that a single state does not erase prior outcomes.

## 29.1 Acceptance profiles

Support at least three profiles.

### Development

May allow incomplete verification for exploratory debugging.

Must clearly report missing or inconclusive checks.

### Verified

Requires approved contract, interface validity, required simulation checks and proof obligations or other explicitly selected acceptance conditions.

If a required unbounded proof is unknown, the candidate is not accepted under that proof requirement.

### Physical

Requires the selected verified conditions plus synthesis, required equivalence checks and configured physical implementation constraints.

The exact profile requirements must be documented and versioned.

Never present a development-mode candidate as fully verified.

---

# 30. Initial design benchmark suite

Build a carefully selected suite of approximately 24 original or appropriately licensed modules.

Start with a small subset and expand gradually.

## Combinational designs

1. 4-to-1 multiplexer.
2. Priority encoder.
3. Population count.
4. Parameterized comparator.
5. Barrel shifter.

## Arithmetic designs

6. Ripple-carry adder.
7. Carry-lookahead adder.
8. Saturating adder.
9. Signed arithmetic unit.
10. Configurable ALU.
11. Pipelined multiplier.

## Sequential designs

12. Up/down counter.
13. Modulo-N counter.
14. Linear feedback shift register.
15. Sequence detector.
16. Configurable timer.
17. PWM controller.

## Protocol designs

18. Fixed-priority arbiter.
19. Round-robin arbiter.
20. Ready-valid pipeline register.
21. Skid buffer.

## Memory and communication designs

22. Synchronous FIFO.
23. Small register file.
24. UART transmitter.

Only add a module after its contract, reference behavior and verification obligations are adequately specified.

The presence of 24 design directories is not the success criterion.

The quality and correctness of their verification assets matter more.

## 30.1 Mandatory challenging cases

Include configurations that expose common design mistakes:

- Width equal to one.
- Non-power-of-two counter modulus.
- Non-power-of-two FIFO depth.
- Signed and unsigned arithmetic.
- Simultaneous transactions.
- Reset during active operation.
- Continuous backpressure.
- Consecutive maximum-value transactions.
- State transitions at boundary conditions.

## 30.2 Design directory format

Each benchmark design should eventually contain:

    sync_fifo/
    |-- spec.yaml
    |-- reference.sv
    |-- reference_model.py
    |-- test_fifo.py
    |-- formal_harness.sv
    |-- proof.sby
    |-- mutants/
    |-- expected_metadata.json
    `-- README.md

Only trusted benchmark files should be used to establish acceptance criteria.

---

# 31. Existing benchmark integration

Integrate upstream benchmarks incrementally.

## 31.1 VerilogEval

Use the applicable maintained upstream version.

Record:

- Repository commit.
- Benchmark version.
- Task type.
- Prompt construction.
- Simulator version.
- Pass criterion.

Do not directly compare scores from incompatible benchmark versions.

## 31.2 RTLLM

Investigate RTLLM v2.1 and its benchmark corrections.

Port testbenches to open-source simulators only where necessary.

Record any semantic differences introduced during porting.

Do not claim upstream-equivalent scores when the evaluation harness has materially changed.

## 31.3 TuRTLe

Study its benchmark integrations and evaluation approach.

Reuse its existing capabilities where appropriate.

Consider it an external evaluation baseline rather than attempting to recreate all of its features.

## 31.4 RTL-BenchMT

Study its repaired prompts, ambiguity classification and expanded variants.

Use appropriate subsets to investigate specification ambiguity and benchmark contamination risks.

Check dataset licensing before redistribution.

## 31.5 Additional repair baselines

Investigate CirFix and RTL-Repair benchmark formats.

Evaluate REFORGE, FormalFixer and other relevant repair systems where implementations are available and reproducible.

If a baseline is unavailable, document that limitation instead of inventing comparative results.

---

# 32. Experimental methodology

Treat SiliconProof as an experimental engineering platform.

Predefine experiments before running large benchmark suites.

## 32.1 Primary research questions

RQ1:

Does independently enforced formal verification detect defects that survive functional simulation?

RQ2:

Does counterexample-guided repair improve verified repair success under a fixed model-call or runtime budget?

RQ3:

Does structured counterexample compression improve the efficiency of small local language models?

RQ4:

Does mutation testing reveal meaningful weaknesses in approved verification obligations?

RQ5:

Can synthesis-aware optimization improve hardware implementation metrics without altering accepted behavior?

RQ6:

Can a staged optimization pipeline reduce expensive physical-design evaluations while preserving optimization quality?

These are research questions, not predetermined conclusions.

Negative results are acceptable.

## 32.2 Baselines

Implement controlled comparison modes:

B0: One-shot RTL generation.

B1: Generation with compiler feedback.

B2: Generation with simulation feedback.

B3: Generation with formal feedback.

B4: Formal feedback with raw counterexamples.

B5: Formal feedback with structured counterexamples.

B6: Structured feedback with fault localization.

B7: Structured feedback with regression preservation and candidate deduplication.

Use comparable prompts and budgets where appropriate.

Report the cost of every additional subsystem.

## 32.3 Ablation studies

Disable one component at a time:

- Counterexample compression.
- Localization.
- Regression replay.
- Candidate deduplication.
- Repair history.
- Mutation-guided verification strengthening.
- Staged optimization.
- Formal proof gate.

The experimental configuration that omits a correctness gate must be clearly labeled as an evaluation baseline, not a trusted deployment profile.

## 32.4 Dataset separation

Maintain separate development and evaluation design sets.

Do not repeatedly modify the method to improve performance on the final evaluation set.

Keep evaluation-only reference solutions and hidden tests outside generation prompts.

Treat public benchmark contamination as a limitation.

Where feasible, create independently specified parameterized variants and new test cases.

Do not claim that these eliminate all training-data contamination.

## 32.5 Repeated experiments

Run multiple trials for stochastic model configurations.

Record:

- Seed where supported.
- Model identifier.
- Model checkpoint or revision.
- Quantization.
- Temperature.
- Top-p.
- Context length.
- Maximum output tokens.
- Model provider.
- Hardware.
- Tool versions.
- Execution budget.

Report non-determinism honestly.

A seed does not guarantee identical results across every backend.

---

# 33. Evaluation metrics

Implement the following metrics.

## Generation and verification metrics

- Interface compliance rate.
- Syntax pass rate.
- Functional simulation pass rate.
- Bounded-model-check pass rate.
- Unbounded property proof rate.
- Proof inconclusive rate.
- Verification timeout rate.
- Synthesis success rate.
- Equivalence success rate.

Report the denominator for every rate.

## Repair metrics

- Verified repair success rate.
- Average repair attempts.
- Median repair attempts.
- Model calls per accepted repair.
- Tokens per accepted repair.
- Repair wall-clock time.
- Patch size.
- Regression introduction rate.
- Duplicate candidate rate.
- Budget exhaustion rate.

## Verification quality metrics

- Mutation kill rate.
- Simulation-only mutation detection.
- Formal-only mutation detection.
- Surviving mutations.
- Unresolved mutant equivalence.
- Requirement-to-property coverage.
- Cover reachability results.
- Counterexample replay success rate.

## Hardware metrics

- Generic cell count.
- Mapped cell area.
- Estimated dynamic power.
- Estimated leakage power.
- Worst negative slack.
- Total negative slack.
- Timing violation counts.
- Physical implementation success rate.

## System metrics

- CPU memory usage.
- Peak GPU memory where measurable.
- Tool execution time.
- Model inference time.
- Artifact storage consumption.

Do not fabricate measurements that the system cannot reliably obtain.

## Statistical reporting

Use appropriate summaries:

- Counts.
- Means.
- Medians.
- Standard deviations.
- Percentiles.
- Confidence intervals where justified.

Report sample sizes.

Prefer paired comparisons when the same design tasks are evaluated across methods.

Do not cherry-pick successful examples as the only research results.

---

# 34. Artifact and reproducibility architecture

Every run must produce an independently inspectable evidence directory.

Example:

    runs/
      run_2027_001/
        manifest.json
        contract.yaml
        config.toml
        environment.json

        candidates/
          candidate_000/
            design.sv
            metadata.json

          candidate_001/
            design.sv
            patch.diff
            metadata.json

        verification/
          lint/
          simulation/
          formal/
          equivalence/

        counterexamples/
          raw/
          normalized/
          replay/

        synthesis/
        physical/
        optimization/

        report.json
        report.html

## 34.1 Evidence manifest

Include:

- Run identifier.
- Schema version.
- Git commit.
- Candidate hashes.
- Specification hash.
- Verification harness hashes.
- Configuration hashes.
- Tool versions.
- Model metadata.
- Dataset version.
- Hardware details.
- Artifact paths.
- Artifact hashes.
- Final acceptance profile.
- Final status.
- Known limitations.

Use SHA-256 content hashes or an appropriate standard.

Do not describe an unsigned hash manifest as cryptographically authenticated proof of authorship.

The purpose is integrity checking and reproducibility.

## 34.2 Evidence verification

Implement a command such as:

    siliconproof evidence verify runs/<run-id>

It should:

- Validate manifest schema.
- Confirm expected files exist.
- Recalculate hashes.
- Detect missing or modified artifacts.
- Confirm consistency between candidate and verification evidence.

This is an integrity and consistency check.

It does not replace independent solver execution.

## 34.3 Reproduction command

Implement:

    siliconproof reproduce runs/<run-id>

Where practical, rerun selected EDA checks using the stored inputs.

Distinguish:

- Reproduction using recorded RTL.
- Reproduction using replayed model responses.
- Fresh stochastic model generation.

Do not promise identical fresh model output.

---

# 35. Command-line interface

Build a clean and practical CLI.

Proposed commands:

    siliconproof doctor

    siliconproof spec validate <spec>

    siliconproof spec propose <description>

    siliconproof generate <spec>

    siliconproof verify --rtl design.sv --spec spec.yaml

    siliconproof repair --rtl design.sv --spec spec.yaml

    siliconproof synth --rtl design.sv --top design

    siliconproof equiv --gold original.sv --gate optimized.sv

    siliconproof physical --rtl design.sv --config physical.toml

    siliconproof optimize --rtl design.sv --spec spec.yaml

    siliconproof run <spec>

    siliconproof benchmark --suite development

    siliconproof mutate --design sync_fifo

    siliconproof report <run-id>

    siliconproof reproduce <run-directory>

    siliconproof evidence verify <run-directory>

These are proposed interfaces.

Adjust command syntax when implementation requirements justify it, and keep documentation synchronized.

Support:

- Help messages.
- Clear errors.
- Nonzero failure exit codes.
- Machine-readable JSON output.
- Configurable verbosity.
- Configurable output directories.
- Explicit execution budgets.
- Cancellation.
- Stage selection.

Ensure meaningful exit-code distinctions between design failure, incomplete verification and infrastructure failure.

Do not return success exit codes for a failed required verification profile.

---

# 36. Example user workflow

The final system should eventually support a workflow like this.

## Step 1

User provides a specification:

“Generate an 8-bit synchronous FIFO with depth 4, ready-valid interfaces, preserved transaction order and stable read data under backpressure.”

## Step 2

SiliconProof proposes a structured contract.

It identifies any unresolved simultaneous-operation and reset semantics.

The user approves the clarified contract.

## Step 3

The local model generates RTL.

## Step 4

Interface and lint checks execute.

## Step 5

Functional simulation executes against an independent reference model.

## Step 6

Formal verification evaluates occupancy bounds, reset behavior, ordering and handshake-related safety properties.

## Step 7

If a property fails, the tool extracts a real counterexample.

## Step 8

The repair engine proposes a targeted change.

## Step 9

The candidate is independently reverified.

## Step 10

A correctness baseline is established.

## Step 11

Synthesis and equivalence checks execute.

## Step 12

Optional physical implementation produces hardware estimates and layout artifacts.

## Step 13

The final report explains:

- Which properties were checked.
- Which properties were proven.
- Which properties remain inconclusive.
- Which repairs were attempted.
- Which candidates were rejected.
- Which synthesis and physical checks passed.
- What assumptions remain.
- How to reproduce the results.

The report must not simply display “100% correct.”

---

# 37. Reporting and optional user interface

The initial deliverable should be a reliable CLI with reproducible machine-readable reports.

Do not prioritize frontend development before the backend works.

## 37.1 HTML report

Generate a lightweight static HTML report containing:

- Design overview.
- Approved contract.
- Verification matrix.
- Proof obligations.
- Candidate lineage.
- Repair history.
- Counterexample table.
- Source diff.
- Synthesis statistics.
- Equivalence results.
- Physical implementation metrics.
- Artifact references.
- Reproduction instructions.

Escape untrusted source code and diagnostics before inserting them into HTML.

## 37.2 Optional local dashboard

After the core release, consider a small FastAPI and React interface if genuinely useful.

Potential pages:

- Design workspace.
- Verification explorer.
- Counterexample waveform viewer.
- RTL source comparison.
- Synthesis statistics.
- Timing reports.
- Optimization comparison.
- Benchmark results.
- Experiment history.

Use accessible, professional EDA-oriented design.

Prefer:

- Neutral colors.
- Dense but readable technical tables.
- Monospace code views.
- Clear data visualizations.
- Engineering-oriented navigation.

Avoid:

- Unnecessary gradients.
- Neon colors.
- Decorative AI branding.
- Excessive cards.
- Marketing claims.
- Fabricated performance graphs.

The dashboard is optional and must never delay the core verification engine.

---

# 38. Testing strategy

## 38.1 Unit tests

Test:

- Specification validation.
- Contract hashing.
- Candidate registration.
- Status normalization.
- Diagnostic parsing.
- Configuration loading.
- Patch application.
- Candidate deduplication.
- Trace normalization.
- Metric calculation.
- Artifact integrity.
- Pareto ranking.
- Budget enforcement.

## 38.2 Integration tests

Execute real tools on small fixtures.

Required examples:

- Valid RTL passes lint.
- Invalid RTL fails lint.
- Correct ALU passes simulation.
- Incorrect ALU fails simulation.
- Correct counter satisfies a formal property.
- Faulty counter produces a counterexample.
- Correct equivalent circuits pass equivalence.
- Non-equivalent circuits fail equivalence.
- Small valid module produces a synthesis netlist.

Do not substitute mocks for these tests.

Mocks may be used for isolated unit testing.

## 38.3 Negative tests

Ensure rejection of:

- Missing required ports.
- Invalid parameter values.
- Malformed model output.
- Duplicate candidates.
- Non-synthesizable RTL.
- Contradictory contracts.
- Broken reset logic.
- Failed assertions.
- Vacuous or weakly covered property scenarios.
- Unexpected simulator termination.
- Corrupted artifacts.
- Tool timeouts.
- Missing dependencies.
- Invalid paths.
- Malicious or untrusted model-generated commands.
- Fabricated PASS text.

## 38.4 End-to-end tests

At minimum, demonstrate:

- Specification validation.
- Candidate import or generation.
- Simulation.
- Formal checking.
- Counterexample extraction.
- Repair.
- Regression verification.
- Synthesis.
- Final reporting.

The first end-to-end test may use a deterministic replay model provider.

A separate test must demonstrate actual model integration before claiming that LLM repair works.

## 38.5 Continuous integration

Create separate CI jobs for:

- Formatting and linting.
- Python unit tests.
- Small EDA integration tests.
- Optional extended formal tests.
- Optional physical implementation smoke tests.

Do not download large model weights on every commit.

Do not require paid API credentials in public CI.

Pin dependency versions and CI actions appropriately.

---

# 39. Code quality guidelines

The repository must remain understandable to an engineer reviewing it for the first time.

## Python

- Use clear descriptive identifiers.
- Add type hints to public interfaces.
- Keep functions focused.
- Use typed result objects.
- Handle expected errors explicitly.
- Use standard logging.
- Prefer composition over deep inheritance.
- Avoid global mutable state.
- Avoid unnecessary dependency injection frameworks.
- Avoid duplicating business logic.

## RTL

- Use readable module names.
- Use explicit widths.
- Document interface semantics.
- Separate control logic from data paths when appropriate.
- Avoid obscure optimization tricks unless justified.
- Explain non-obvious reset behavior.
- Preserve synthesizability.

## Comments

Comments should explain:

- Why a design decision was made.
- Hardware semantics.
- Verification assumptions.
- Algorithmic limitations.
- Non-obvious compatibility requirements.

Do not comment every obvious line.

Do not generate lengthy generic documentation that says little.

## Architectural discipline

Do not:

- Create a microservice for each subsystem.
- Add Redis without a requirement.
- Add Kubernetes.
- Add a vector database merely because AI is involved.
- Add unnecessary abstractions.
- Create placeholder classes.
- Introduce a database when local manifests are sufficient.
- Write thousands of lines for a small feature.

Start with a modular monolith.

Split components only when evidence supports the need.

---

# 40. Git and repository management

Before any changes:

- Inspect git status.
- Inspect existing files.
- Identify user modifications.
- Preserve unrelated work.

Use small, meaningful commits where local commits are permitted.

Examples:

- add hardware contract schema
- integrate iverilog runner
- add counter verification fixtures
- parse formal counterexamples
- implement bounded repair loop
- add candidate equivalence checks
- record synthesis statistics
- document fifo verification results

Do not fabricate commit history.

Do not backdate commits.

Do not make meaningless commits to increase apparent activity.

Do not force-push, rewrite existing history or push remote changes without authorization.

Do not commit:

- API keys.
- Model weights.
- PDK caches.
- Temporary build files.
- Entire simulator installations.
- Large transient waveform files.
- Unnecessary binaries.
- Private user information.

Provide suitable .gitignore rules.

Check third-party licenses before incorporating code or benchmark assets.

Use an appropriate open-source license for original project code after reviewing dependency obligations.

---

# 41. Phased implementation roadmap

Follow the stages below in order.

Do not skip foundational stages to implement impressive-looking optional features.

## Phase 0 — Research and environment preparation

Tasks:

- Inspect the repository.
- Conduct the initial literature review.
- Investigate upstream implementations.
- Identify overlapping prior work.
- Select compatible toolchain versions.
- Create a minimal project structure.
- Establish project documentation.
- Implement environment discovery.

Acceptance criteria:

- Research findings are documented.
- Tool versions and installation blockers are documented.
- A minimal RTL simulation experiment has executed, or the exact blocker is recorded.

Mandatory review checkpoint.

## Phase 1 — Deterministic verification foundation

Implement:

- HardwareContract schema.
- Candidate schema.
- Workspace management.
- Tool runner.
- Icarus Verilog adapter.
- Yosys adapter.
- Basic linting.
- Independent simulation fixtures.
- Structured result objects.

Initial modules:

- Multiplexer.
- ALU.
- Modulo counter.

Acceptance criteria:

- Correct and incorrect fixtures are distinguished using real tool execution.
- Evidence is stored.
- Tool errors cannot be mistaken for verification success.

Mandatory review checkpoint.

## Phase 2 — Formal verification

Implement:

- SymbiYosys adapter.
- Approved property harnesses.
- BMC execution.
- Safety proof execution.
- Cover execution.
- Result normalization.
- Counterexample artifact storage.

Acceptance criteria:

- At least one correct sequential fixture produces a real proof.
- At least one faulty fixture produces a real counterexample.
- Bounded passes and proofs are differentiated.
- Timeout and unknown states are preserved.

Mandatory review checkpoint.

## Phase 3 — Counterexample analysis

Implement:

- Trace parser.
- Structured trace normalization.
- Failure-cycle detection.
- Trace compression.
- Basic signal localization.
- Replay support.

Acceptance criteria:

- A real formal counterexample can be summarized.
- Raw evidence is preserved.
- Replay succeeds on supported fixtures.
- Unsupported replays are correctly classified.

Mandatory review checkpoint.

## Phase 4 — LLM integration

Implement:

- Provider interface.
- Replay provider.
- One local model backend.
- Structured generation requests.
- RTL response extraction.
- Candidate registration.

Acceptance criteria:

- A local model or configured API generates real candidate RTL.
- The verification engine evaluates it independently.
- Invalid model output is handled safely.
- Model configuration is recorded.

Mandatory review checkpoint.

## Phase 5 — Counterexample-guided repair

Implement:

- Failure classification.
- Repair prompt construction.
- Patch validation.
- Repair controller.
- Candidate lineage.
- Repair budgets.
- Regression replay.

Acceptance criteria:

- Demonstrate repair attempts on representative faulty designs.
- Report actual successes and failures.
- No repair modifies trusted verification files.
- Failed repair attempts remain inspectable.

Mandatory review checkpoint.

## Phase 6 — Verification strength

Implement:

- Mutation operators.
- Mutation benchmark fixtures.
- Property-to-requirement traceability.
- Cover-based vacuity checks.
- Verification weakness reporting.

Acceptance criteria:

- The system distinguishes mutations detected by simulation from mutations detected by formal checks.
- Surviving and unresolved mutants are reported.
- Verification obligations cannot be silently weakened.

Mandatory review checkpoint.

## Phase 7 — Synthesis and equivalence

Implement:

- Technology-independent synthesis.
- Netlist export.
- Structural statistics.
- Equivalence backend.
- Equivalence failure reporting.

Acceptance criteria:

- Synthesis produces a genuine netlist.
- An equivalent fixture passes.
- A deliberately non-equivalent fixture fails.
- The selected reference semantics are documented.

Mandatory review checkpoint.

## Phase 8 — Physical design

Implement:

- Supported SKY130 flow configuration.
- Physical-design adapter.
- Timing report parsing.
- Area report parsing.
- Power estimate parsing.
- Physical artifact storage.

Acceptance criteria:

- At least one small accepted design completes the selected physical flow, or the exact external blocker is documented.
- PPA metrics originate from real reports.
- Missing metrics remain explicitly missing.

Mandatory review checkpoint.

## Phase 9 — Correctness-preserving optimization

Implement:

- Optimization candidate generation.
- Correctness rechecking.
- Equivalence-preserving selection.
- PPA comparison.
- Pareto analysis.
- Budget-aware screening.

Acceptance criteria:

- Multiple optimization candidates are evaluated.
- Incorrect candidates are rejected.
- Accepted candidates have documented correctness evidence.
- No improvement is claimed without actual measurements.

Mandatory review checkpoint.

## Phase 10 — Benchmark expansion and research experiments

Implement:

- Approximately 24 well-verified design tasks.
- Selected upstream benchmark adapters.
- Experimental configuration files.
- Baseline comparison modes.
- Ablation studies.
- Aggregate statistics.
- Reproducible plots.

Acceptance criteria:

- Real benchmark results exist.
- Failures and timeouts are included.
- Experimental methodology is documented.
- Dataset separation is maintained.
- Results can be reproduced with stored inputs.

Mandatory review checkpoint.

## Phase 11 — Release engineering

Implement:

- Stable CLI.
- Installation documentation.
- Static reports.
- Evidence validation.
- Reproduction commands.
- CI improvements.
- Example workflows.
- Technical report.

Acceptance criteria:

- An independent developer can install and run the minimal workflow.
- The README reflects actual implemented capabilities.
- Known limitations are documented.
- The release does not depend on fabricated results or unfinished placeholders.

Final engineering audit.

---

# 42. Mandatory milestone review format

At every engineering checkpoint, produce a review in the following format.

## Milestone

Name and current phase.

## Original objective

What was supposed to be implemented?

## Actual implementation

What exists in the repository?

## Files modified

List meaningful changes.

## Evidence

Which commands and tests were executed?

## Actual results

Record successes, failures, warnings and timeouts.

## Architecture review

Does the implementation preserve the intended boundaries?

## Correctness review

Are there unsupported assumptions, weak checks or semantic errors?

## Security review

Can untrusted input escape the intended execution boundary?

## Research review

Do recent discoveries or upstream documentation require architectural changes?

## Unnecessary complexity

Can the implementation be simplified?

## Requirements review

Which master requirements are complete, incomplete or blocked?

## Next decision

Choose one:

- Proceed.
- Repair current subsystem.
- Conduct additional research.
- Record blocker and continue independent work.

Do not declare a milestone complete merely because a checklist was written.

---

# 43. First vertical-slice project

The first meaningful demonstration should be a small formally verified synchronous counter.

Do not start with a full FIFO or entire chip flow.

Implement a modulo-5 counter with an explicitly defined clock, reset, enable and output width.

Create:

- Approved structured specification.
- Correct reference RTL.
- Incorrect RTL with a wrap-around defect.
- Directed simulation tests.
- Formal harness.
- Bounded-model-checking configuration.
- Unbounded safety proof configuration.
- Cover checks.
- Real counterexample extraction.
- Regression fixture.

Verify:

- Reset returns the counter to the defined state.
- Counter remains within the legal range.
- Counter advances correctly when enabled.
- Counter holds when disabled.
- Counter wraps correctly at the maximum value.
- The wrap-around transition is reachable.

Then integrate a deterministic replay repair proposal.

Confirm that:

1. The faulty candidate fails.
2. The counterexample demonstrates the failure.
3. The repair changes the correct logic.
4. The original regression test now passes.
5. Required formal properties pass.
6. Evidence is preserved.

Once this works, add actual local LLM generation and repair.

Afterward, expand to FIFO designs.

This vertical slice is the foundation for the remainder of SiliconProof.

---

# 44. Final research deliverables

The completed project should eventually contain:

## Software

- Installable Python package.
- Reliable CLI.
- Supported EDA adapters.
- Pluggable model backends.
- Verification pipeline.
- Repair engine.
- Counterexample analysis.
- Mutation analysis.
- Synthesis and equivalence integration.
- Optional physical optimization.
- Reproducible evidence packages.

## Research artifacts

- Benchmark suite.
- Reference implementations.
- Formal harnesses.
- Mutated designs.
- Raw experimental results.
- Analysis scripts.
- Baseline comparisons.
- Ablation studies.
- Reproducibility instructions.

## Documentation

- Technical README.
- Architecture diagrams.
- Installation guide.
- Verification methodology.
- Experiment methodology.
- Related work.
- Security model.
- Known limitations.
- Contribution guide.

## Technical report

Prepare a report with:

1. Abstract.
2. Introduction.
3. Motivation.
4. Related work.
5. Problem formulation.
6. System architecture.
7. Verification model.
8. Repair methodology.
9. Experimental setup.
10. Results.
11. Ablation studies.
12. Limitations.
13. Future work.
14. References.
15. Reproducibility appendix.

Do not invent results or write conclusions before experiments have been executed.

---

# 45. Success criteria

The project is successful if it demonstrates measurable engineering utility.

Potential evidence includes:

- Correctly rejecting designs that pass superficial tests.
- Producing useful formal counterexamples.
- Successfully repairing representative faulty RTL.
- Preserving behavior during optimization.
- Producing reproducible synthesis metrics.
- Detecting weak verification obligations.
- Integrating with real open-source EDA tools.
- Allowing other developers to inspect and reproduce its results.

Do not force the experiments to demonstrate a predetermined improvement percentage.

A robust engineering system with an honest negative research result can still be a valuable contribution.

---

# 46. Prohibited development practices

Never:

- Fabricate tool output.
- Fabricate benchmark results.
- Fabricate proof results.
- Fabricate PPA values.
- Fabricate research citations.
- Claim a successful installation without testing it.
- Hide failed experiments.
- Count timeouts as passes.
- Count bounded checks as unbounded proofs.
- Modify verification requirements to accept faulty RTL.
- Evaluate only favorable examples.
- Compare incompatible hardware metrics.
- Use mock tool adapters as evidence of real integration.
- Claim commercial tapeout readiness without evidence.
- Claim universal formal correctness.
- Claim novelty without adequate prior-work analysis.
- Generate unnecessary code solely to increase repository size.
- Leave critical functions as TODO placeholders while claiming completion.

---

# 47. Official documentation and engineering references

Use current documentation from:

Yosys:

https://yosyshq.readthedocs.io/

SymbiYosys:

https://symbiyosys.readthedocs.io/

EQY:

https://yosyshq.readthedocs.io/projects/eqy/

Verilator:

https://verilator.org/guide/latest/

Icarus Verilog:

https://steveicarus.github.io/iverilog/

Cocotb:

https://docs.cocotb.org/

OpenROAD:

https://openroad.readthedocs.io/

OpenROAD Flow Scripts:

https://openroad-flow-scripts.readthedocs.io/

LibreLane:

https://librelane.readthedocs.io/

OSS CAD Suite:

https://github.com/YosysHQ/oss-cad-suite-build

SKY130:

https://skywater-pdk.readthedocs.io/

Inspect actual tool capabilities and compatible release versions before implementation.

---

# 48. Immediate starting instructions

Begin now.

Your first task is not to generate the entire codebase.

First:

1. Inspect the repository and current working environment.
2. Save this master specification in docs/MASTER_SPEC.md.
3. Create concise persistent AGENTS.md instructions.
4. Research the important upstream tools and recent papers.
5. Produce a related-work feature comparison.
6. Define a realistic initial implementation scope.
7. Create a milestone roadmap with acceptance criteria.
8. Investigate compatible EDA tool installation methods.
9. Implement the smallest project scaffold.
10. Begin the deterministic modulo-counter verification vertical slice.

After these initial tasks, stop feature development for the first engineering review.

Read the master specification again.

Inspect what has actually been implemented.

Run the relevant tests.

Research unresolved technical issues.

Correct architectural or implementation errors.

Then resume the next milestone.

Repeat this process throughout the entire project.

If the current execution session ends, record exactly where development stopped and the next actionable step.

The highest priority is not speed of code generation.

The highest priority is building a correct, technically credible, reproducible and useful semiconductor engineering system.

**Build real engineering, not the appearance of engineering.**
