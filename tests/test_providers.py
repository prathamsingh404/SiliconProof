import json
from pathlib import Path

import pytest

from siliconproof.core import approved
from siliconproof.providers import Local, Replay, Request, generate


def test_replay(tmp_path):
    d = Path("examples/counter")
    c, _ = approved(d / "spec.json")
    p = tmp_path / "raw.json"
    p.write_text(
        json.dumps(
            dict(
                module="counter",
                source=(d / "reference.sv").read_text(),
                assumptions=[],
                explanation="test",
                limitations=[],
            )
        )
    )
    assert generate(tmp_path / "ok", c, Replay(p)).startswith("module")
    p.write_text("{}")
    with pytest.raises(ValueError):
        generate(tmp_path / "bad", c, Replay(p))
    assert (tmp_path / "bad/call-1/error.json").exists()
    with pytest.raises(ValueError):
        Local("x", "https://remote.invalid").generate(
            Request(prompt="", output_schema={}), 5
        )


def test_filename_does_not_count_as_rtl(tmp_path):
    c, _ = approved(Path("examples/alu/spec.json"))
    with pytest.raises(ValueError):
        generate(tmp_path, c, Replay(Path("research/live/alu-initial.json")))
    assert (tmp_path / "call-1/error.json").exists()
