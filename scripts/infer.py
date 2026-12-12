"""Offline handoff when the model lives on a different host from EDA tools."""

import sys
from pathlib import Path

from siliconproof.core import approved, dump
from siliconproof.providers import Request, generate, local

if __name__ == "__main__":
    src, d = map(Path, sys.argv[1:])
    d.mkdir(parents=True, exist_ok=False)
    if src.name == "request.json":
        import json

        request = json.loads(src.read_text())
        request.pop("prompt_hash", None)
        dump(
            d / "response.json",
            local().generate(Request.model_validate(request), 120).model_dump(),
        )
    else:
        c, _ = approved(src)
        (d / "design.sv").write_text(generate(d, c, local()))
