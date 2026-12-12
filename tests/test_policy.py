import json
from pathlib import Path

import pytest

from siliconproof.benchmark import benchmark
from siliconproof.core import Check, Contract, approved
from siliconproof.pipeline import REQUIRED, accepted


def test_no_silent_property():
    c, _ = approved(Path("examples/counter/spec.json"))
    for k in ("not_checked", "sp_past_valid"):
        with pytest.raises(ValueError):
            Contract.model_validate(
                c.model_dump() | {"properties": {k: list(c.requirements)}}
            )


def test_unsafe_study(tmp_path):
    f = tmp_path / "study.json"
    f.write_text(json.dumps(dict(development=["../escape"])))
    with pytest.raises(ValueError):
        benchmark(tmp_path, f, "development")


@pytest.mark.parametrize(
    "state",
    ["UNKNOWN", "TIMEOUT", "FAIL", "BOUNDED_PASS", "BLOCKED", "NOT_RUN", "TOOL_ERROR"],
)
def test_nonproof(state):
    checks = [
        Check(stage=k, status=state if k == "prove" else v) for k, v in REQUIRED.items()
    ]
    assert not accepted(checks)
