# From contract to evidence

```mermaid
flowchart TD
 S[Human-reviewed JSON and oracle] --> H[Hash and validate]
 P[Local provider or recorded proposal] --> R[Source filter]
 I[Imported RTL] --> R
 H --> C[Immutable candidate]
 R --> C
 C --> V[Verilator lint and Yosys interface]
 V --> T[Icarus simulation]
 V --> F[SBY BMC]
 F -->|witness| W[VCD, replay and localization]
 F -->|bounded pass| A[Induction or PDR and cover]
 W --> D[Bounded repair controller]
 T --> D
 D -->|RTL only| R
 T --> G{All required checks pass}
 A --> G
 G --> Y[Yosys synthesis]
 Y --> E[Cycle equivalence]
 E --> O[Optional SKY130HD]
 E --> B[Pareto selection]
 O --> B
 C --> M[Evidence directory]
 W --> M
 E --> M
 M --> Z[Static report and SHA-256 manifest]
```

## Data ownership

* The caller approves a versioned JSON contract and adjacent independent
  `oracle.sv`. Their content determines the contract digest. The controller
  holds the loaded contract and reference string through each experiment.
* A model receives design intent, candidate source and selected observations.
  It has no write API. Full-source and exact substring changes enter the same
  syntax boundary. The parent directory remains intact.
* Each registered design lives at `RUN/<sha256>/design.sv`. A new experiment
  has a new root. Repaired children refer to their parent by digest. A change
  in requirements requires a new revision, reason and verification run.
* The SBY adapters write trusted scripts and test harnesses per job. Engines
  receive only job files, a read-only toolchain, system runtimes and an empty
  temporary filesystem. Analysis reads tool artifacts after process exit.
* The host compares every observation, checks expected counts and evaluates
  semantic statuses. Early lint failures stop expensive work. A simulation
  mismatch still triggers BMC to collect a witness. Inconclusive proofs and
  execution errors cannot grant acceptance.

## Boundaries by module

|Module|Responsibility|
|---|---|
|core, doctor, runner|Schema, source admission, resource and process accounting|
|verify, formal, trace|Elaboration, simulation, assertion miter, trace replay|
|providers, repair|Structured requests, offline replay, budget and lineage|
|pipeline, mutations|Conjunction of checks and independent fault classification|
|synthesis, physical, optimize|Mapping, observation equivalence, timing, ranking|
|benchmark, upstream|Paired studies and prompt-only external integration|
|evidence, cli|User boundary, summaries, integrity and recorded-RTL reruns|

## Profiles in version 0.1.0

Development mode runs lint, interface and simulation. Exit 2 reflects incomplete
verification. Verified mode requires every entry in `pipeline.REQUIRED` plus
all retained replay regressions. A failed assertion with no replay still fails.
A synthesis run adds structural checks and a second safety proof against the
re-emitted netlist. The physical command additionally requires completion of
routing and timing, nonnegative setup and hold slack, a SPEF file and zero
router-reported violations. This is a single-corner research criterion.

The gold in a comparison must first meet the verification profile. A passing
proof compares every visible output bit in the same observation frame. No
latency compensation or arbitrary state correspondence is inferred. Candidate
quality ranking happens only among eligible rows with all required metrics.
All three physical objectives are minimized by negating setup slack. A larger
positive slack therefore ranks better.
