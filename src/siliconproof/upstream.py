"""Read prompt fields only. No testbench execution or redistribution."""

import json
from pathlib import Path

from .core import sha

REVISIONS = {
    "verilogeval": "c498220d0a52248f8e3fdffe279075215bde2da6",
    "rtllm": "51ed553d0ffd32797a1a0a13e051656bf302c81f",
    "benchmt": "4a773170f80b80a216a6ecb6b5948f53684eee22",
}


def prompts(root: Path, suite: str) -> list[dict]:
    if suite not in REVISIONS:
        raise ValueError("unsupported benchmark")
    rows = []
    if suite == "benchmt":
        path = root / "datasets/rtllm_v2.1.json"
        for entry in json.loads(path.read_text()):
            rows.append(
                dict(
                    task=entry["design_name"],
                    prompt=entry["design_prompt"],
                    original=entry.get("original_design_prompt"),
                    changed=entry["ambiguity_fixed"],
                )
            )
    else:
        pattern = (
            "dataset_spec-to-rtl/*_prompt.txt"
            if suite == "verilogeval"
            else "**/design_description.txt"
        )
        for f in sorted(root.glob(pattern)):
            if f.is_symlink() or not f.resolve().is_relative_to(root.resolve()):
                raise ValueError("outside dataset")
            rows.append(dict(task=str(f.relative_to(root)), prompt=f.read_text()))
    if not rows:
        raise ValueError("expected a nonempty upstream checkout")
    return [
        dict(
            suite=suite,
            expected_revision=REVISIONS[suite],
            sha256=sha(row["prompt"]),
            **row,
        )
        for row in rows
    ]
