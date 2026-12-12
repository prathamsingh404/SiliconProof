from pathlib import Path

from .core import Check, approved, dump, register
from .pipeline import accepted, evaluate
from .runner import Runner


def classify(checks: list[Check]) -> str:
    stages = {x.stage: x.status for x in checks}
    if any(v in ("TIMEOUT", "BLOCKED", "TOOL_ERROR") for v in stages.values()):
        return "infrastructure"
    if stages.get("interface") != "PASS":
        return "invalid"
    sim = stages.get("simulation") == "FAIL"
    formal = "FAIL" in (stages.get("bmc"), stages.get("prove"))
    if sim and formal:
        return "both"
    if formal:
        return (
            "formal_only" if stages.get("simulation") == "PASS" else "formal_detected"
        )
    if sim:
        return "simulation_detected"
    return "survived_observationally_equivalent" if accepted(checks) else "unresolved"


def mutate(root: Path, spec: Path, runner: Runner, depth: int = 12) -> dict:
    c, g = approved(spec)
    reference = spec.with_name("reference.sv").read_text()
    base = register(root, c, reference)
    checks = evaluate(root, base, c, g, runner, depth)
    if not accepted(checks):
        return {
            "error": "unverified reference",
            "checks": [x.model_dump() for x in checks],
        }
    variants = {"faulty": spec.with_name("faulty.sv").read_text()}
    if c.design_id == "counter":
        variants.update(
            reset=reference.replace("if (rst)", "if (rst && !(en && count == 3'd2))"),
            sequence=reference.replace(
                "  always_ff",
                """  logic [4:0] hist;
  always_ff @(posedge clk)
    if (rst) hist <= 0;
    else hist <= {hist[3:0],en};
  always_ff""",
            ).replace("if (en)", "if (en || hist == 5'b10100)"),
            inverted=reference.replace("if (en)", "if (!en)"),
            equivalent=reference.replace("== 3'd4", ">= 3'd4"),
        )
    rows = []
    for name, rtl in variants.items():
        child = register(root, c, rtl, base.id, "mutation", mutation=name)
        checks = evaluate(root, child, c, g, runner, depth)
        rows.append(
            dict(
                name=name,
                candidate=child.id,
                category=classify(checks),
                results={x.stage: x.status for x in checks},
            )
        )
    killed = sum(
        r["category"]
        in ("both", "formal_only", "simulation_detected", "formal_detected")
        for r in rows
    )
    result = dict(
        mutants=rows,
        confirmed_non_equivalent=killed,
        unresolved=sum(r["category"] == "unresolved" for r in rows),
        properties=c.properties,
        guidance="Add replay cases for formal-only detections. Review unresolved proofs before scoring.",
        score=killed / 4
        if c.design_id == "counter"
        and len(rows) == 5
        and all(
            r["category"] not in ("invalid", "infrastructure", "unresolved")
            for r in rows
        )
        else None,
        score_reason="Four intended defects and one equivalent control for the reviewed counter only",
    )
    dump(root / "mutations.json", result)
    return result
