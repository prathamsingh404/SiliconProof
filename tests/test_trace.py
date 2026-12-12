from pathlib import Path

import pytest

from siliconproof.core import approved
from siliconproof.formal import formal
from siliconproof.runner import Runner
from siliconproof.trace import normalize, replay_rows
from siliconproof.verify import simulate


@pytest.mark.eda
def test_replay(tmp_path):
    d = Path("examples/counter")
    c, g = approved(d / "spec.json")
    bad, good = [(d / (k + ".sv")).read_text() for k in ("faulty", "reference")]
    r = Runner()
    trace = normalize(tmp_path, c, bad, formal(tmp_path, c, bad, g, r, "bmc"))
    assert trace["failure_cycle"] == 6 and trace["suspected_lines"]
    rows = replay_rows(c, trace)
    assert simulate(tmp_path, c, bad, g, r, rows, "bad").status == "FAIL"
    assert simulate(tmp_path, c, good, g, r, rows, "good").status == "PASS"
    trace["rows"][0]["values"]["en"] = "x"
    assert (
        simulate(tmp_path, c, bad, g, r, replay_rows(c, trace)).status
        == "REPLAY_UNSUPPORTED"
    )
