# Verification methodology

## Authoring a task

1. Start from a neighboring example. Choose one module and one fixed parameter
   point. Specify every port, direction, width, signedness and control signal.
   Describe reset, idle values, stalls, conflict priority, latency and arithmetic
   behavior. A clocked fixture observes post-edge state. The latency field is
   the observation convention, not a guarantee of single-cycle transactions.
2. Write an independent module named `oracle` with the same concrete interface.
   Give it a different representation or algorithm wherever possible. In the
   depth-three FIFO the DUT uses circular pointers and the oracle shifts packed
   data. In the multiplier the oracle adds shifted terms. The comparator is
   checked at WIDTH=1. A different width requires a new concrete interface,
   contract and oracle. Other parameter values are outside the result.
3. Map stable requirement IDs to the aggregate `matches_oracle` property.
   A mapping records intent. It cannot establish that the oracle implements
   every English sentence. Manually review the oracle and each cover case.
4. Hash the LF-normalized UTF-8 oracle using SHA-256. Only a reviewer should
   set `approval` to `approved`. Update revision and reason on changes.
   Author a faulty variant and check whether the oracle exposes it. Keep the
   model away from the reference and hidden tests.
5. Validate the specification and run verification. For replay and benchmark
   integration preserve the example naming convention. The fixture compilers
   under scripts regenerate reviewed inputs. They overwrite the generated
   examples, so run them only when intentionally updating benchmark data.

## Simulation

The host enumerates all combinations for combinational inputs up to ten bits.
Other standard runs use 96 deterministic transactions, including maximum values,
zeros and pseudorandom inputs seeded with 42. Sequential stimulus asserts reset
at edges 0, 32 and 66. The trusted testbench samples after nonblocking assignments
settle. The host validates row count, ordering and expected bit strings.
Unknown expected bits make the result inconclusive. Unknown DUT bits mismatch
a concrete oracle. A printed success message cannot satisfy the protocol.

## Formal model

Use only one rising edge and active-high synchronous reset. Inputs are symbolic.
The first frame requires reset. Later frames permit arbitrary reset and data.
Observe sequential outputs from frame one. Compare combinational outputs directly.
The default bound is 12 solver frames. BMC checks for a finite counterexample.
SBY prove uses Z3 induction for simple tasks and ABC PDR for selected stateful
tasks. The PDR frontend maps memories, lowers logic and replaces undefined
constants with unconstrained sequences. This preserves nondeterminism in the
Boolean model. Simulation still follows four-state HDL rules.

The counter adds the invariant count < 5, including during equivalence, and
covers an actual enabled transition from four to zero. FIFO and skid jobs
add occupancy bounds and covers for full stall, full read and simultaneous
transfers. Generic jobs cover all data inputs high with reset released.
Cover is existential. A short unsuccessful search returns UNKNOWN. Safety proofs
are conditional on the initial model and these checks do not establish liveness.

## Reading a failure

For the counter, frame zero samples reset. Five enabled advances produce five
on the faulty output in frame six. The oracle produces zero. The last dummy
SMT step in the VCD is excluded using the failing assertion's logged step.
The replay drives frames zero through five, then compares the resulting state.
Combinational frame-zero diagnostics can omit the step in the final summary.
The parser handles this convention separately. X or Z inputs produce an
unsupported replay. Raw VCDs stay beside the solver logs.

Localization lists assignments to divergent outputs. It does not prove that an
assignment is responsible. A correction must pass all required stages and
replayable historical inputs. An inconclusive step case does not justify an
RTL change.

## Formal versus physical evidence

Post-synthesis equivalence compares the Yosys generic logic to RTL. The physical
flow separately invokes technology mapping with Liberty, ABC and dfflibmap.
There is no separately validated post-route cell-level equivalence proof.
Physical comparisons keep the clock, IO delays, toolchain, platform and activity
convention fixed. Input and output delay are both 0.5 ns. Area is OpenROAD's
reported design area, distinct from the 10,000 µm² die envelope.
