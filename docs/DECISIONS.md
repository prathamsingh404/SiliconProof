# Decisions

* Begin with Linux x86-64, Python 3.12 on Ubuntu Noble. Use a relocatable OSS CAD
  Suite plus Bubblewrap. Keep the orchestrator and EDA Python environments separate.
* Accept one reviewed design configuration per contract hash. A new parameter
  point needs a separate run. Version and hash the independent oracle as well.
* Use direct self-checking HDL stimulus driven by independent expected values.
  This avoids dependence on simulator-specific Python extension loading.
* Use a single synchronous transition model, observable outputs and reset-first
  traces. No cross-clock, fairness, retiming or signoff claims.
