# Milestones and release gates

Follow §§41–43 in [the specification](MASTER_SPEC.md). Each row needs real
execution evidence or a recorded dependency blocker. See DEVELOPMENT_LOG for decisions.

|Phase|Acceptance experiment|
|---|---|
|0 Discovery|Inspect upstream sources and simulate a tiny design|
|1 Deterministic|Separate good and faulty counter, mux and ALU, including tool errors|
|2 Formal|Observe BMC, induction, cover and a failing witness|
|3 Trace|Normalize the wrap witness and reproduce against old and corrected RTL|
|4 Models|Validate replay and fresh local structured output in isolation|
|5 Repair|Reject regressions, preserve lineage and recheck the repair|
|6 Strength|Compare simulation kills, solver kills and unresolved cases|
|7 Implementation|Export a real netlist and distinguish equivalent and changed circuits|
|8 Physical|Run SKY130 or document exact dependency failure, keep absent metrics null|
|9 Selection|Compare verified variants with equivalence and explicit objectives|
|10 Study|Predefine splits, run original tasks and ablations, retain failures|
|11 Release|Install a wheel, rerun examples, check integrity and audit scope|

Start with synchronous active-high modulo five. Expand only after reviewing it.
Defer UI and liveness until there is a separately validated need.
