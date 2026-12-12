import pytest

from siliconproof.runner import Runner, outcome


@pytest.mark.eda
def test_tools(tmp_path, monkeypatch):
    assert outcome(Runner().run(tmp_path, ["yosys", "-V"])) == "PASS"
    assert outcome(Runner(timeout=0.00001).run(tmp_path, ["yosys", "-V"])) == "TIMEOUT"
    monkeypatch.delenv("SP_CAD")
    assert outcome(Runner().run(tmp_path, ["yosys", "-V"])) == "BLOCKED"


def test_limits():
    with pytest.raises(ValueError):
        Runner(timeout=0)
