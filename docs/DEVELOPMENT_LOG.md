
## Milestone 0 • Research and environment

**Original objective** — Research and environment (§41, phase 0).

**Actual implementation and files modified** — project metadata, doctor.py, test_doctor.py, docs and first counter RTL.

**Evidence** — iverilog -g2012, vvp smoke, python -m siliconproof.cli doctor, pytest -q.

**Actual results** — modulo arithmetic printed 0, one test passed with DrvFS cache warning, optional physical tools missing.

**Architecture and correctness review** — discovery only establishes availability.

**Security review** — checked archive digest, ran unprivileged bwrap --unshare-all and SBY version.

**Research review and unnecessary complexity** — OSS suite avoids mismatched distro Yosys/SBY, disable pytest disk cache on DrvFS.

**Requirements review and next decision** — Proceed. Implement deterministic contracts and isolated runner.

## Milestone 1 • Distinguish faulty modules

**Original objective** — Distinguish faulty modules (§41, phase 1).

**Actual implementation and files modified** — core, runner, verify, fixtures, unit and EDA tests.

**Evidence** — pytest -p no:cacheprovider -q and ruff.

**Actual results** — 18 passed, saw structured vvp rows, lint formatting and rule selection adjusted.

**Architecture and correctness review** — Yosys checks actual port shapes and parameter defaults. Cases counted in host, X oracle inconclusive.

**Security review** — readonly HDL mounts, output caps, unprivileged namespaces, no shell.

**Research review and unnecessary complexity** — direct Icarus avoids VPI. Current protocol checks each frozen parameter point separately.

**Requirements review and next decision** — Proceed. Add independent formal miter.
