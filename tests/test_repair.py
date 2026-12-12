from pathlib import Path

import pytest

from siliconproof.core import approved, register
from siliconproof.pipeline import accepted
from siliconproof.providers import Repair, Replay
from siliconproof.repair import apply, repair
from siliconproof.runner import Runner

D = Path("examples/counter")


def test_patch():
    patch = Repair.model_validate_json((D / "repair.json").read_text())
    with pytest.raises(ValueError):
        apply("module counter; endmodule", patch, "counter")


@pytest.mark.eda
def test_repair(tmp_path):
    c, g = approved(D / "spec.json")
    item = register(tmp_path, c, (D / "faulty.sv").read_text())
    child, checks, attempts = repair(
        tmp_path, item, c, g, Runner(), Replay(D / "repair.json")
    )
    assert child.parent == item.id and accepted(checks) and len(attempts) == 1
    assert any(x.stage == "regression-0" for x in checks)
