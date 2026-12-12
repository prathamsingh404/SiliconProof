import json
from pathlib import Path

import pytest

from siliconproof.cli import main
from siliconproof.evidence import verify


@pytest.mark.eda
def test_release(tmp_path, capsys):
    args = [
        "--spec",
        "examples/counter/spec.json",
        "--rtl",
        "examples/counter/faulty.sv",
        "--out",
        str(tmp_path),
    ]
    assert main(["repair", *args, "--replay", "research/live/repair-brief.json"]) == 0
    output = json.loads(capsys.readouterr().out)
    root = Path(output["directory"])
    assert output["stages"]["netlist_equivalence"] == "PROVEN"
    assert verify(root).status == "VERIFIED"
    assert main(["reproduce", str(root), "--out", str(tmp_path)]) == 0
    assert main(["evidence", "verify", str(root)]) == 0
    assert main(["report", str(root)]) == 0
    (root / "oracle.sv").unlink()
    assert main(["evidence", "verify", str(root)]) == 3


@pytest.mark.eda
@pytest.mark.parametrize(
    "kind,flags,rc",
    [
        ("reference", ["--profile", "development"], 2),
        ("faulty", [], 1),
        ("reference", ["--depth", "2"], 2),
        ("reference", ["--budget", "0.0001"], 2),
    ],
)
def test_status(tmp_path, kind, flags, rc):
    assert (
        main(
            [
                "verify",
                "--spec",
                "examples/counter/spec.json",
                "--rtl",
                f"examples/counter/{kind}.sv",
                "--out",
                str(tmp_path),
                *flags,
            ]
        )
        == rc
    )


def test_no_invalid_contract(tmp_path):
    assert main(["spec", "validate", "examples/counter/spec.json"]) == 0
    assert main(["spec", "validate", str(tmp_path / "missing.json")]) == 3


@pytest.mark.eda
def test_model_handoff(tmp_path):
    folder = "research/live/generated-counter/"
    assert (
        main(
            [
                "repair",
                "--spec",
                "examples/counter/spec.json",
                "--rtl",
                folder + "initial.sv",
                "--replay",
                folder + "response.json",
                "--attempts",
                "1",
                "--out",
                str(tmp_path),
            ]
        )
        == 0
    )
    assert (
        main(
            [
                "generate",
                "--spec",
                "examples/alu/spec.json",
                "--replay",
                "research/live/alu-response.json",
                "--out",
                str(tmp_path),
            ]
        )
        == 0
    )
