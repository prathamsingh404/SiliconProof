from pathlib import Path

import pytest

from siliconproof.core import approved
from siliconproof.runner import Runner
from siliconproof.verify import frontend, simulate

pytestmark = pytest.mark.eda


@pytest.mark.parametrize("name", ["mux", "counter", "alu"])
@pytest.mark.parametrize("kind", ["faulty", "reference"])
def test_verification(tmp_path, name, kind):
    d = Path("examples") / name
    c, g = approved(d / "spec.json")
    rtl = (d / (kind + ".sv")).read_text()
    r = Runner()
    assert [x.status for x in frontend(tmp_path, c, rtl, r)] == ["PASS", "PASS"]
    assert simulate(tmp_path, c, rtl, g, r).status == (
        "PASS" if kind == "reference" else "FAIL"
    )


@pytest.mark.parametrize(
    "body", ["bad syntax", "input logic d, output logic y); assign y=d; //"]
)
def test_lint(tmp_path, body):
    c, _ = approved(Path("examples/mux/spec.json"))
    assert (
        frontend(tmp_path, c, f"module mux({body}\nendmodule", Runner())[-1].status
        == "FAIL"
    )
