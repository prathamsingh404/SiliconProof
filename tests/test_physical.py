import os
from pathlib import Path

import pytest

from siliconproof.core import approved
from siliconproof.physical import parse, physical
from siliconproof.runner import Runner


def test_missing():
    assert all(x is None for x in parse("").values())


@pytest.mark.physical
@pytest.mark.skipif(
    not os.getenv("SP_ROAD"), reason="needs SKY130 and OpenROAD bindings"
)
def test_route(tmp_path):
    p = Path("examples/counter")
    c, _ = approved(p / "spec.json")
    result = physical(tmp_path, c, (p / "reference.sv").read_text(), Runner())
    assert (
        result.status == "PASS"
        and result.details["area_um2"] > 0
        and result.details["total_w"] > 0
    )
