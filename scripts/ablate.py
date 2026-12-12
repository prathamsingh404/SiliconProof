"""Run paired controller experiments with one fixed, previously recorded answer."""

import json
import tempfile
import time
from pathlib import Path

from siliconproof.core import approved, dump, register
from siliconproof.pipeline import accepted
from siliconproof.providers import Replay
from siliconproof.repair import repair
from siliconproof.runner import Runner


def trial(level, disable):
    start = time.monotonic()
    d = Path("examples/counter")
    c, g = approved(d / "spec.json")
    root = Path(tempfile.mkdtemp(prefix="sp-ablation-"))
    item = register(root, c, (d / "faulty.sv").read_text())
    _, checks, attempts = repair(
        root,
        item,
        c,
        g,
        Runner(),
        Replay(Path("research/live/repair-brief.json")),
        level=level,
        disable=disable,
        attempts=1,
    )
    prompts = [
        json.loads(p.read_text())["prompt"]
        for p in root.glob("attempt-*/call-*/request.json")
    ]
    return dict(
        level=level,
        disable=disable,
        verified=accepted(checks),
        calls=len(prompts),
        characters=sum(map(len, prompts)),
        seconds=time.monotonic() - start,
        attempts=[a.model_dump() for a in attempts],
        checks={x.stage: x.status for x in checks},
    )


if __name__ == "__main__":
    config = json.loads(Path("research/study.json").read_text())
    trials = []
    for level, disable in [(i, "") for i in config["feedback_levels"]] + [
        (7, k) for k in config["disable"]
    ]:
        trials.append(trial(level, disable))
        dump(Path("research/ablations.json"), trials)
