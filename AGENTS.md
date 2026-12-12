# SiliconProof engineering rules

Read docs/MASTER_SPEC.md, ROADMAP, ARCHITECTURE, RESEARCH_LOG, DEVELOPMENT_LOG,
DECISIONS, KNOWN_ISSUES, LIMITATIONS and REQUIREMENTS_TRACEABILITY under docs.
Inspect git status, recent diffs and live tool versions first. Follow the phase order.
Review every subsystem and every 3–5 tasks using §42, recording results and failures.
Treat model and imported RTL as untrusted. Keep tests, properties and policy under
reviewer control. No shell input from candidates. Fail closed without isolation.
Keep bounded passes, proofs, simulation, equivalence and physical results separate.
Run real tools before claiming integration. Preserve negative results and immutable
candidate lineage. Keep secrets, weights, caches and transient runs out of Git.
