from pathlib import Path

import pytest

from siliconproof.core import approved
from siliconproof.runner import Runner
from siliconproof.synthesis import equivalence, synth


@pytest.mark.eda
@pytest.mark.parametrize("name", ["mux", "counter"])
def test_equivalence(tmp_path, name):
    d = Path("examples") / name
    c, _ = approved(d / "spec.json")
    rtl = (d / "reference.sv").read_text()
    r = Runner()
    check = synth(tmp_path, c, rtl, r)
    assert check.status == "PASS" and check.details["cells"] > 0
    assert equivalence(tmp_path, c, rtl, r).status == "PROVEN"
    assert (
        equivalence(tmp_path, c, (d / "faulty.sv").read_text(), r, rtl).status == "FAIL"
    )
