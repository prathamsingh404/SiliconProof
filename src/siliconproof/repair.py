import difflib
import json
import time
from pathlib import Path

from .core import Candidate, Check, Contract, Record, dump, register, sha, source
from .pipeline import accepted, evaluate
from .providers import RULES, Provider, Repair, ask
from .runner import Runner
from .trace import replay_rows


def apply(rtl: str, patch: Repair, top: str) -> str:
    if patch.source and not (patch.find or patch.replace):
        new = patch.source
    elif not patch.source and patch.find and rtl.count(patch.find) == 1:
        new = rtl.replace(patch.find, patch.replace)
    else:
        raise ValueError("expected one unique replacement or complete source")
    return source(new, top)


def classify(checks: list[Check]) -> str:
    for x in checks:
        if x.status in ("TIMEOUT", "TOOL_ERROR", "BLOCKED"):
            return "infrastructure"
    for x in checks:
        if x.status == "FAIL":
            return x.stage
    return "accepted" if accepted(checks) else "inconclusive"


class Attempt(Record):
    original: str
    proposed: str | None
    failure: str
    decision: str
    seconds: float
    changed_lines: int
    evidence: str


def feedback(
    c: Contract,
    rtl: str,
    checks: list[Check],
    trace: dict,
    history: list,
    level: int = 7,
    disable: str = "",
) -> str:
    stages = (
        ["lint", "interface"]
        + (["simulation"] if level >= 2 else [])
        + (["bmc", "prove", "cover"] if level >= 3 else [])
    )
    diagnostics = [
        x.model_dump()
        for x in checks
        if x.stage in stages and x.status not in ("PASS", "PROVEN", "BOUNDED_PASS")
    ]
    evidence = {"checks": diagnostics}
    if trace and level >= 4:
        evidence["witness"] = trace[
            "rows" if level == 4 or disable == "compression" else "summary"
        ]
        evidence["failed"] = trace["properties"]
        if level >= 6 and disable != "localization":
            evidence["suspects"] = trace["suspected_lines"]
    if disable != "history":
        evidence["history"] = history
    return (
        "Repair only the RTL. "
        + RULES
        + " Prefer one minimal exact substring replacement. Set source to empty for replacements, or find and replace to empty for full regeneration. Do not modify verification.\nContract:\n"
        + c.model_dump_json()
        + "\nRTL:\n"
        + rtl
        + "\nEvidence:\n"
        + json.dumps(evidence)
    )


def repair(
    root: Path,
    item: Candidate,
    c: Contract,
    gold: str,
    runner: Runner,
    provider: Provider,
    *,
    attempts: int = 5,
    depth: int = 12,
    level: int = 7,
    disable: str = "",
    repeat: int = 2,
) -> tuple[Candidate, list[Check], list[Attempt]]:
    if not 0 <= attempts <= 50 or not 0 <= level <= 7 or repeat < 1:
        raise ValueError("invalid repair bounds")
    records = []
    history = []
    regressions = []
    seen = {item.id}
    checks = evaluate(root, item, c, gold, runner, depth)
    previous = None
    count = 0
    for i in range(1, attempts + 1):
        failure = classify(checks)
        if (
            failure in ("accepted", "inconclusive", "infrastructure")
            or runner.remaining() <= 0
            or level == 0
        ):
            break
        if level == 1 and failure not in ("lint", "interface"):
            break
        if level == 2 and failure not in ("lint", "interface", "simulation"):
            break
        signature = [
            (x.stage, x.details.get("observed")) for x in checks if x.status == "FAIL"
        ]
        count = count + 1 if previous == signature else 1
        previous = signature
        if count > repeat:
            break
        start = time.monotonic()
        job = root / f"attempt-{i}"
        d = root / item.id
        rtl = (d / item.path).read_text()
        trace = (
            json.loads((d / "trace.json").read_text())
            if (d / "trace.json").exists()
            else {}
        )
        if (
            trace
            and level == 7
            and disable != "replay"
            and any(x.stage == "replay" and x.status == "FAIL" for x in checks)
        ):
            rows = replay_rows(c, trace)
            if rows and rows not in regressions:
                regressions.append(rows)
        prompt = feedback(c, rtl, checks, trace, history, level, disable)
        original = item.id
        proposed = None
        delta = []
        try:
            patch = ask(
                job,
                provider,
                prompt,
                Repair,
                min(120, runner.remaining()),
                corrections=0,
            )
            new = apply(rtl, patch, c.module)
            proposed = sha(new)
            delta = list(
                difflib.unified_diff(
                    rtl.splitlines(True), new.splitlines(True), "parent.sv", "design.sv"
                )
            )
            (job / "patch.diff").write_text("".join(delta))
            if proposed in seen and level == 7 and disable != "dedup":
                decision = "duplicate"
            else:
                seen.add(proposed)
                # Ablations retain distinct trials in separate directories.
                if (root / proposed).exists():
                    trial = job / "repeat"
                else:
                    trial = root
                child = register(
                    trial,
                    c,
                    new,
                    original,
                    "repair",
                    i,
                    change=patch.change,
                    attempt=job.name,
                )
                new_checks = evaluate(trial, child, c, gold, runner, depth, regressions)
                decision = classify(new_checks)
                if trial == root:
                    item, checks = child, new_checks
                else:
                    decision = "duplicate-rechecked"
        except (ValueError, TimeoutError) as exc:
            decision = "invalid: " + str(exc)[:180]
        history.append({"decision": decision, "diff": "".join(delta)[:900]})
        records.append(
            Attempt(
                original=original,
                proposed=proposed,
                failure=failure,
                decision=decision,
                seconds=time.monotonic() - start,
                changed_lines=max(
                    0, sum(line.startswith(("+", "-")) for line in delta) - 2
                ),
                evidence=job.name,
            )
        )
        dump(root / "attempts.json", [r.model_dump() for r in records])
    return item, checks, records
