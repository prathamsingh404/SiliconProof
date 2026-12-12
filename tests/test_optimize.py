from pathlib import Path

import pytest

from siliconproof.core import approved
from siliconproof.optimize import optimize, pareto
from siliconproof.runner import Runner


def test_pareto():
    rows = [
        dict(id=str(i), eligible=ok, x=x, y=y)
        for i, (ok, x, y) in enumerate(
            [(True, 2, 2), (True, 1, 3), (True, 3, 2), (False, 0, 0), (True, 0, None)]
        )
    ]
    assert pareto(rows, ["x", "y"]) == ["0", "1"]


@pytest.mark.eda
def test_select(tmp_path):
    p = Path("examples/mux")
    c, g = approved(p / "spec.json")
    result = optimize(
        tmp_path,
        c,
        (p / "reference.sv").read_text(),
        g,
        Runner(),
        [(p / "faulty.sv").read_text()],
    )
    assert [r["eligible"] for r in result["rows"]] == [True, True, False]
    assert result["front"]
