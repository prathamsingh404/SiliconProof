# Contributing

Read AGENTS.md and the phase reviews first. Keep pull requests small and include
a real failing example and a passing regression for changes to verification.
Document the supported input subset, tool revision, assumptions and limitations.

```bash
source .venv/bin/activate
source scripts/toolchain.sh
ruff format --check src tests scripts
ruff check src tests scripts
pytest -q -m 'not physical'
```

Use a separate reviewed oracle and a behavioral mutation for each new task.
Record negative results. Keep holdout solutions out of prompts. Never add
credentials, model weights, tool installations, raw run directories or third-party
assets without appropriate license review. Original code is distributed under
the MIT license. External tools, datasets, model outputs and platform files
retain applicable upstream terms. See SECURITY.md for the threat model.
