from pathlib import Path

from .core import Contract, dump, register, sha, source
from .physical import physical
from .pipeline import accepted, evaluate
from .runner import Runner
from .synthesis import equivalence, synth


def pareto(rows: list[dict], objectives: list[str]) -> list[str]:
    if not objectives:
        raise ValueError("empty objective set")
    valid = [
        r
        for r in rows
        if r["eligible"] and all(r.get(k) is not None for k in objectives)
    ]

    def dominates(a, b):
        return all(a[k] <= b[k] for k in objectives) and any(
            a[k] < b[k] for k in objectives
        )

    return [r["id"] for r in valid if not any(dominates(s, r) for s in valid)]


def proposals(c: Contract, rtl: str) -> list[str]:
    values = []
    if c.design_id == "counter":
        values = [
            rtl.replace("== 3'd4", ">= 3'd4"),
            rtl.replace(
                "(count == 3'd4) ? 3'd0 : count + 3'd1", "(count + 3'd1) % 3'd5"
            ),
        ]
    if c.design_id == "mux":
        values = [
            rtl.replace(
                "d[sel]", "sel[1] ? (sel[0] ? d[3] : d[2]) : (sel[0] ? d[1] : d[0])"
            )
        ]
    return [v for v in values if v != rtl]


def optimize(
    root: Path,
    c: Contract,
    rtl: str,
    oracle: str,
    r: Runner,
    extras=(),
    physical_budget: int = 0,
    depth: int = 12,
) -> dict:
    if not 0 <= physical_budget <= 32:
        raise ValueError("bad route budget")
    rows = []
    baseline = None
    for i, text in enumerate([rtl, *proposals(c, rtl), *extras]):
        if i and (not baseline or r.remaining() <= 0):
            break
        row = {"id": sha(text), "eligible": False, "index": i}
        rows.append(row)
        try:
            text = source(text, c.module)
            item = register(
                root, c, text, baseline, "optimization" if i else "baseline"
            )
        except (ValueError, FileExistsError) as exc:
            row["reason"] = type(exc).__name__
            continue
        d = root / item.id
        row["id"] = item.id
        checks = evaluate(root, item, c, oracle, r, depth)
        ok = accepted(checks)
        if ok and i:
            checks.append(equivalence(d, c, text, r, rtl, depth))
            ok = checks[-1].status == "PROVEN"
        if ok:
            mapped = synth(d, c, text, r)
            checks.append(mapped)
            ok = mapped.status == "PASS"
            if ok:
                row["cells"] = mapped.details["cells"]
                checks.append(equivalence(d, c, text, r, depth=depth))
                ok = checks[-1].status == "PROVEN"
        if not i and ok:
            baseline = item.id
        row.update(eligible=ok, checks={x.stage: x.status for x in checks})
        dump(d / "implementation.json", [x.model_dump() for x in checks])
    objectives = ["cells"]
    if physical_budget:
        objectives = ["area_um2", "total_w", "negative_setup_slack_ns"]
        ranked = sorted(
            (x for x in rows if x["eligible"]),
            key=lambda x: (x["index"] != 0, x["cells"]),
        )
        for i, row in enumerate(ranked):
            row["eligible"] = False
            if i >= physical_budget or r.remaining() <= 0:
                row["physical"] = "NOT_RUN"
                continue
            d = root / row["id"]
            result = physical(d, c, (d / "design.sv").read_text(), r)
            row.update(physical=result.status, eligible=result.status == "PASS")
            if row["eligible"]:
                row.update(
                    area_um2=result.details["area_um2"],
                    total_w=result.details["total_w"],
                    negative_setup_slack_ns=-result.details["setup_ns"],
                )
    report = dict(
        objectives=objectives,
        front=pareto(rows, objectives),
        rows=rows,
        baseline=baseline,
    )
    dump(root / "optimization.json", report)
    return report
