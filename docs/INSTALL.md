# Installation and recovery

## Tested host

Ubuntu 24.04.5 x86-64 under WSL2, Python 3.12.3, 16 logical CPUs visible,
approximately 11.25 GiB RAM visible. Work inside the Linux filesystem when
possible. POSIX process management and namespaces are required. Running the
orchestrator directly from PowerShell is unsupported. A Windows model server
can still participate using file handoff.

The pinned tool archive is about 672 MiB compressed and 2.3 GiB unpacked.
Allow at least 5 GiB for the toolchain, environments and short runs, more if
retaining multiple physical runs. There is no model download during setup.
The optional physical extension needs the 46.5 MB wheel, its unpacked runtime,
and about 15 MB of platform inputs. Each physical job copies the checked files.

## Ubuntu, native or WSL2

Use an ordinary account with access to unprivileged user namespaces. An
administrator can provide these prerequisites if they are absent.

```bash
sudo apt-get update
sudo apt-get install -y python3.12-venv git curl ca-certificates bubblewrap util-linux
git clone https://github.com/prathamsingh404/SiliconProof.git
cd SiliconProof
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install '.[test]'
source scripts/toolchain.sh
siliconproof doctor
pytest -q -m 'not physical'
```

For the tested study dependencies use `python -m pip install -r requirements.lock`
in the venv followed by `python -m pip install --no-deps .`. For just the CLI
use `python -m pip install .`. The wheel contains the Python package. Run the
examples from a checkout because the datasets are repository assets.
The development scripts import the installed package. Use editable installation
or reinstall the wheel after changing source.

The shell helper resolves the Linux archive under
`$HOME/.local/share/siliconproof/oss-cad-suite`. It downloads only if Yosys is
missing, verifies SHA-256, extracts and checks the namespace boundary.
For a new shell, activate the Python environment and source the helper again.
Use a fresh directory for a different tool release. Existing extracted tools
are trusted and not automatically replaced. Never set SP_CAD to your home directory.

The suite's bin directory includes a nonfunctional Bubblewrap placeholder in
this release. The host Bubblewrap must appear first on PATH. Check with
`type -a bwrap` and `bwrap --version`. The runner binds SP_CAD read-only and
selects the tools inside the namespace. Failure to establish a namespace is
a blocker. Use a supported VM or Linux installation instead of disabling
host security policies. A native Windows checkout mounted in WSL can work,
but filesystem traversal is slower. For a cache permission warning run
`pytest -p no:cacheprovider`.

## Optional physical run

```bash
source scripts/sky130.sh
pytest -q -m physical
siliconproof physical --spec examples/counter/spec.json \
  --rtl examples/counter/reference.sv --out "$HOME/sp-runs"
```

The helper installs the verified Python bindings into a separate target and
sets SP_ROAD and SP_SKY. For subsequent shells export those paths directly.
An absent standalone OpenROAD executable is expected in this configuration.
Look for `openroad_bindings` in doctor. The worker uses the system Python in
the namespace and the isolated wheel. Ubuntu 24.04's glibc supports this wheel.
The hardware assets come from the pinned [ORFS platform tree](https://github.com/The-OpenROAD-Project/OpenROAD-flow-scripts/tree/122fe36e0a435d654791eea9ac736360b24ab3b3/flow/platforms).
Its sky130hd RC rules link to sky130hs. The helper resolves the link explicitly.
The adapter checks digests before use. No PDK or external tool binary is vendored.

## Local inference and handoff

The Ollama API defaults to http://127.0.0.1:11434/api/chat. Set SP_MODEL to an
already installed model. For compatible servers set SP_ENDPOINT to the complete
loopback chat completions URL. Compatible servers must support JSON mode.
Ollama was the live-tested provider. The client has no billing or credential path.
Keep the server local. In WSL NAT mode a Windows loopback server may be unreachable.

For a split host, use the model-side machine with Python, Pydantic and HTTPX.
PowerShell example for an existing Ollama model:

```powershell
$env:PYTHONPATH = "src"
$env:SP_MODEL = "your-installed-model"
python scripts/infer.py examples/counter/spec.json runs/windows-generation
```

Then in Linux run `siliconproof verify --spec examples/counter/spec.json --rtl runs/windows-generation/design.sv`.
For a captured repair request use `python scripts/infer.py path/to/request.json runs/new-answer`
on the model host, then pass `--replay runs/new-answer/response.json` to the Linux
repair command. Preserve the prompt and answer for each trial. Generated output
can fail validation, and a failed proposal remains part of the study.
