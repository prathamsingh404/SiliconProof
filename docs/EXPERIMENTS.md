# Protocol v1

Before expansion, freeze the partition and budgets in research/study.json.
Each original design has one intended-correct candidate and one deliberately
changed version. Verify both even on negative results. Use fixed seed 42, depth
12 and one trial per deterministic configuration. Compare simulation with BMC
on identical RTL. Synthesize references after acceptance. Check generic netlist
equivalence. Record errors, timeouts, absent stages, elapsed time, artifacts and
numerators over all designs, including failures. Treat the evaluation partition as
a public integration set. Never use its oracle as a model prompt.

* RQ1 and RQ4 compare detection on authored faults and the extra counter controls.
* RQ2 and RQ3 use the same faulty counter and recorded local response across
  feedback policies. These are controller ablations only. Replaying identical
  responses cannot measure how a model reacts to different feedback. Fresh
  paired stochastic trials require separate inference and are outside this run.
* RQ5 and RQ6 use the counter sweep from phase 9. Compare the full Pareto set
  with a one-slot baseline-first screen. Do not extrapolate to larger circuits.

No distributional or superiority claims. Repeated independent samples would be
needed for uncertainty estimates about stochastic models. Lint invalids and tool
failures are distinct from semantic kills. A missing proof is not a failure trace.
