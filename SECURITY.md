# Security model

Run the orchestrator as an ordinary, dedicated Linux user on an isolated
development system. Treat all RTL, traces and model outputs as untrusted.
The reviewer supplies the contract, oracle, benchmark configuration and trusted
tool paths. Never run shell snippets, Python or build files obtained from a
candidate. A proposed contract is a draft until reviewed.

EDA invocations use fixed argument lists, Bubblewrap namespaces, an empty
environment with selected PATH and thread settings, private temporary space,
read-only runtime and input mounts, no host network, and a writable per-stage
directory. Process groups are killed at the deadline. Limits include 128
processes per UID, 4 GiB virtual memory per process, 64 MiB per file and a
sampled aggregate stage budget. Use separate accounts for multi-user systems.
The controller refuses root execution of EDA jobs. Missing tools or failed
isolation must block verification. Never bypass a namespace failure by removing
the wrapper. See the [Bubblewrap security model](https://github.com/containers/bubblewrap).

Only the host-side provider uses HTTP. Its supported endpoints are loopback.
A loopback server can itself forward requests to a cloud provider. Check its
configuration before sharing proprietary designs. No API keys, vendor accounts
or external endpoints are required. Evidence contains source and prompt text.
Review it before publishing. Avoid adding secrets to inputs.

These controls reduce exposure. They do not defend against every kernel or
compiler vulnerability, filesystem exhaustion or an administrator replacing
trusted tools. The sandbox shares a kernel, system binaries and libraries.
A polling quota can be exceeded briefly. Use a disposable VM for adversarial
material. No hosted multi-tenant service is provided.

Manifests are unsigned. They detect changes relative to a trusted copy.
An attacker can rewrite both evidence and checksums. Independently review
the contract, oracle and provenance before rerunning a package. Never serve
an unreviewed evidence directory as a website.
