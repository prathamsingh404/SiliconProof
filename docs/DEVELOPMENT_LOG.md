
## Milestone 0 • Research and environment

**Original objective** — Research and environment (§41, phase 0).

**Actual implementation and files modified** — project metadata, doctor.py, test_doctor.py, docs and first counter RTL.

**Evidence** — iverilog -g2012, vvp smoke, python -m siliconproof.cli doctor, pytest -q.

**Actual results** — modulo arithmetic printed 0, one test passed with DrvFS cache warning, optional physical tools missing.

**Architecture and correctness review** — discovery only establishes availability.

**Security review** — checked archive digest, ran unprivileged bwrap --unshare-all and SBY version.

**Research review and unnecessary complexity** — OSS suite avoids mismatched distro Yosys/SBY, disable pytest disk cache on DrvFS.

**Requirements review and next decision** — Proceed. Implement deterministic contracts and isolated runner.
