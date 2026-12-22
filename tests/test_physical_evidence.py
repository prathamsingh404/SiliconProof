from pathlib import Path
from types import SimpleNamespace

import pytest

from siliconproof import physical as flow
from siliconproof.core import approved, sha


@pytest.mark.parametrize(
    "case,expected",
    [
        ("no_log", "TOOL_ERROR"),
        ("timeout", "TIMEOUT"),
        ("missing_spef", "UNKNOWN"),
        ("violations", "FAIL"),
        ("negative_hold", "FAIL"),
        ("complete", "PASS"),
    ],
)
def test_route_evidence(tmp_path, monkeypatch, case, expected):
    # Synthetic tool outputs exercise the decision rule without claiming a route.
    spec = Path("examples/counter/spec.json")
    contract, _ = approved(spec)
    monkeypatch.setenv("SP_SKY", str(tmp_path))
    monkeypatch.setenv("SP_ROAD", str(tmp_path))
    assets = {}
    for name in flow.ASSETS:
        (tmp_path / name).write_bytes(name.encode())
        assets[name] = sha(name)
    monkeypatch.setattr(flow, "ASSETS", assets)

    def run(d, args):
        if args[0] == "openroad":
            if case == "timeout":
                return SimpleNamespace(execution="TIMEOUT")
            (d / "routed.def").write_text("COMPONENTS 7 ;")
            (d / "drc.rpt").write_text("")
            if case != "missing_spef":
                (d / "design.spef").write_text("fixture")
            if case != "no_log":
                hold = -0.01 if case == "negative_hold" else 0.01
                count = int(case == "violations")
                (d / "openroad.stdout").write_text(
                    f"worst slack max 0.3\nworst slack min {hold}\n"
                    f"Number of violations = 5\nNumber of violations = {count}\nFLOW_COMPLETE"
                )
        return SimpleNamespace(execution="EXITED", code=0)

    result = flow.physical(
        tmp_path,
        contract,
        spec.with_name("reference.sv").read_text(),
        SimpleNamespace(run=run),
    )
    assert result.status == expected
    if case == "complete":
        assert result.details["placed_components"] == 7
        assert result.details["router_violations"] == 0
