from pathlib import Path

import pytest

from siliconproof.core import Check
from siliconproof.mutations import classify, mutate
from siliconproof.runner import Runner


def test_infrastructure():
    assert classify([Check(stage="lint", status="BLOCKED")]) == "infrastructure"


@pytest.mark.eda
def test_gap(tmp_path):
    result = mutate(tmp_path, Path("examples/counter/spec.json"), Runner())
    assert [x["category"] for x in result["mutants"]] == [
        "both",
        "both",
        "formal_only",
        "both",
        "survived_observationally_equivalent",
    ]
