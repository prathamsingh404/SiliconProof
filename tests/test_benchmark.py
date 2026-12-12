import json
from pathlib import Path

from siliconproof.benchmark import aggregate
from siliconproof.core import approved
from siliconproof.upstream import prompts


def test_partition():
    x = json.loads(Path("research/study.json").read_text())
    names = x["development"] + x["evaluation"]
    assert len(set(names)) == len(names) == 24
    for name in names:
        assert approved(Path("examples") / name / "spec.json")[0].design_id == name


def test_negative_rate():
    row = {"reference": {"results": {"prove": "TIMEOUT"}}}
    assert aggregate([row])["timeouts"] == 1 and aggregate([row])["prove"] == 0


def test_prompt_only(tmp_path):
    (tmp_path / "design_description.txt").write_text("intent")
    (tmp_path / "designer_RTL.v").write_text("holdout")
    assert prompts(tmp_path, "rtllm")[0]["prompt"] == "intent"
