from pathlib import Path

import pytest

from siliconproof.core import approved
from siliconproof.formal import formal
from siliconproof.runner import Runner

pytestmark = pytest.mark.eda


@pytest.mark.parametrize(
    "mode,kind,expected,depth",
    [
        ("prove", "reference", "PROVEN", 12),
        ("bmc", "reference", "BOUNDED_PASS", 12),
        ("cover", "reference", "PASS", 12),
        ("bmc", "faulty", "FAIL", 12),
        ("cover", "reference", "UNKNOWN", 2),
    ],
)
def test_sby(tmp_path, mode, kind, expected, depth):
    d = Path("examples/counter")
    c, g = approved(d / "spec.json")
    x = formal(tmp_path, c, (d / (kind + ".sv")).read_text(), g, Runner(), mode, depth)
    assert x.status == expected, x
    if kind == "faulty":
        assert x.details["traces"]
