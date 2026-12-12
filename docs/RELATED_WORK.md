# Feature comparison

See [source notes](RESEARCH_LOG.md) for dates, citations and evaluation scope.
“Unverified” means the comparison does not rely on availability of that feature.

|System|Primary signal|Repair or generation|Relevant overlap|
|---|---|---|---|
|VerilogEval / RTLLM / TuRTLe|Simulation, benchmark-specific checks|Generation evaluation|Task runner and failure taxonomy|
|RTL-Repo / VeriGen|Context or fine tuning|Completion|Alternative generation strategies|
|RTL-BenchMT|Specification ambiguity|Prompt revision|Contract review|
|RTLFixer|Compiler|Syntax repair|Compiler feedback|
|CirFix / RTL-Repair|Simulation or symbolic constraints|Search or synthesis|Localized edits|
|Tran|Formal witnesses|Iterative RTL edits|Open formal stack and vacuity|
|REFORGE|Several checks including synthesis|Structured iterative repair|Evidence, preservation and cost|
|FormalFixer|Intent alignment and FPV|Joint refinement|Diagnosis with counterexamples|
|SiliconProof target|Frozen reviewer obligations|RTL proposals only|Portable local evidence and repeatable rejection tests|

No novelty or superiority claim. Independent implementation allows the same small
fixtures to exercise process isolation, replay, repair and synthesis without
depending on external model services. Comparative reruns against the two November
preprints remain unverified.
