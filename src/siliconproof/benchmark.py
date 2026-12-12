import json
import re
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .core import approved, dump, register
from .pipeline import accepted, evaluate
from .runner import Runner, volume
from .synthesis import equivalence, synth


def measure(folder: Path, root: Path, config: dict) -> dict:
    c, g = approved(folder / "spec.json")
    r = Runner(config["seconds_per_tool"], config["seconds_per_design"])
    root.mkdir(parents=True, exist_ok=False)
    (root / "spec.json").write_text(c.model_dump_json(indent=2))
    (root / "oracle.sv").write_text(g)
    row = dict(name=c.module, contract=c.digest)
    for kind in ["reference", "faulty"]:
        rtl = (folder / (kind + ".sv")).read_text()
        item = register(root, c, rtl)
        d = root / item.id
        checks = evaluate(root, item, c, g, r, config["depth"])
        row[kind + "_verified"] = accepted(checks)
        if kind == "reference" and accepted(checks):
            s = synth(d, c, rtl, r)
            checks.append(s)
            if s.status == "PASS":
                row["cells"] = s.details["cells"]
                checks.append(equivalence(d, c, rtl, r, depth=config["depth"]))
        if kind == "reference":
            dump(
                d / "implementation.json",
                [
                    x.model_dump()
                    for x in checks
                    if x.stage in ("synthesis", "netlist_equivalence")
                ],
            )
        row[kind] = dict(
            id=item.id,
            results={x.stage: x.status for x in checks},
            details=[x.model_dump() for x in checks],
        )
    row.update(seconds=time.monotonic() - r.start, artifact_bytes=volume(root))
    return row


def aggregate(rows: list[dict]) -> dict:
    times = [r["seconds"] for r in rows if "seconds" in r]

    def count(kind, stage, status):
        return sum(
            r.get(kind, {}).get("results", {}).get(stage) == status for r in rows
        )

    result = {
        "n": len(rows),
        "verified": sum(r.get("reference_verified", False) for r in rows),
        "seconds_mean": statistics.mean(times) if times else None,
        "seconds_median": statistics.median(times) if times else None,
        "seconds_sd": statistics.stdev(times) if len(times) > 1 else None,
    }
    for stage, status in [
        ("lint", "PASS"),
        ("interface", "PASS"),
        ("simulation", "PASS"),
        ("bmc", "BOUNDED_PASS"),
        ("prove", "PROVEN"),
        ("cover", "PASS"),
        ("synthesis", "PASS"),
        ("netlist_equivalence", "PROVEN"),
    ]:
        result[stage] = count("reference", stage, status)
    for stage in ("simulation", "bmc", "replay"):
        result["faulty_" + stage + "_fail"] = count("faulty", stage, "FAIL")
    result["timeouts"] = sum(
        "TIMEOUT" in r.get(k, {}).get("results", {}).values()
        for r in rows
        for k in ("reference", "faulty")
    )
    result["unknown_proofs"] = count("reference", "prove", "UNKNOWN")
    return result


def benchmark(root: Path, config_file: Path, suite: str, jobs: int = 2) -> dict:
    config = json.loads(config_file.read_text())
    rows = []
    names = config[suite]
    if (
        not 1 <= jobs <= 4
        or not isinstance(names, list)
        or len(names) != len(set(names))
        or any(
            not isinstance(k, str) or not re.fullmatch("[a-z][a-z0-9_]{0,62}", k)
            for k in names
        )
    ):
        raise ValueError("invalid worker count or design list")
    if config.get("seed") != 42:
        raise ValueError("study v1 uses stimulus seed 42")
    dump(root / "study.json", config)

    def run_one(name):
        try:
            return measure(
                config_file.parent.parent / "examples" / name, root / name, config
            )
        except (ValueError, OSError, KeyError) as exc:
            return dict(name=name, error=str(exc))

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for row in pool.map(run_one, names):
            rows.append(row)
            dump(
                root / "benchmark.json",
                dict(suite=suite, rows=rows, summary=aggregate(rows)),
            )
    return dict(suite=suite, rows=rows, summary=aggregate(rows))
