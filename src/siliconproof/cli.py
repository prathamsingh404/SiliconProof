"""Command line entry point. Every experiment writes into a new run."""

import argparse
import json
import logging
import sys
import uuid
from pathlib import Path

from .benchmark import benchmark
from .core import Check, approved, dump, now, register
from .doctor import discover
from .evidence import read, seal, verify
from .mutations import mutate
from .optimize import optimize
from .physical import physical
from .pipeline import accepted, evaluate
from .providers import Replay, generate, local, propose
from .repair import repair
from .runner import Runner
from .synthesis import equivalence, synth

EXIT = {
    "VERIFIED": 0,
    "IMPLEMENTED": 0,
    "SYNTHESIZED": 0,
    "EQUIVALENT": 0,
    "COMPLETE": 0,
    "REJECTED": 1,
    "INCONCLUSIVE": 2,
    "DEVELOPMENT": 2,
    "BLOCKED": 3,
    "CANCELLED": 130,
}


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="siliconproof",
        description="Collect independent evidence for small RTL designs.",
    )
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("doctor", help="inspect required and optional software")
    sp = sub.add_parser(
        "spec", help="check reviewed input or propose JSON from plain text"
    ).add_subparsers(dest="operation", required=True)
    sp.add_parser("validate").add_argument("spec", type=Path)
    proposal = sp.add_parser("propose")
    proposal.add_argument("description")
    proposal.add_argument("--out", type=Path, required=True)
    for action in ["report", "reproduce", "evidence"]:
        x = sub.add_parser(action)
        if action == "evidence":
            x.add_argument("operation", choices=["verify"])
        x.add_argument("directory", type=Path)
        if action == "reproduce":
            x.add_argument("--out", type=Path, default=Path("runs"))
    for action in [
        "verify",
        "generate",
        "repair",
        "run",
        "synth",
        "equiv",
        "physical",
        "optimize",
        "mutate",
        "benchmark",
    ]:
        x = sub.add_parser(action)
        x.add_argument(
            "--out",
            type=Path,
            default=Path("runs"),
            help="parent directory for a new evidence folder",
        )
        x.add_argument("--verbose", action="store_true")
        if action == "benchmark":
            x.add_argument(
                "--suite", choices=["development", "evaluation"], default="development"
            )
            x.add_argument("--jobs", type=int, choices=range(1, 5), default=2)
            x.add_argument("--study", type=Path, default=Path("research/study.json"))
            continue
        x.add_argument(
            "--spec", type=Path, required=True, help="approved JSON beside oracle.sv"
        )
        x.add_argument(
            "--timeout", type=float, default=45, help="seconds per EDA invocation"
        )
        x.add_argument(
            "--budget", type=float, default=300, help="cumulative run budget in seconds"
        )
        x.add_argument("--depth", type=int, default=12)
        x.add_argument(
            "--max-mb", type=int, default=256, help="per-stage output budget"
        )
        if action not in ("mutate", "generate"):
            x.add_argument("--rtl", type=Path, required=True)
        if action == "verify":
            x.add_argument(
                "--profile", choices=["development", "verified"], default="verified"
            )
        if action in ("generate", "repair"):
            x.add_argument(
                "--replay", type=Path, help="use recorded JSON instead of SP_MODEL"
            )
        if action == "repair":
            x.add_argument("--attempts", type=int, default=5)
            x.add_argument("--level", type=int, choices=range(8), default=7)
            x.add_argument("--repeat", type=int, default=2)
        if action == "equiv":
            x.add_argument("--gold", required=True, type=Path)
        if action == "optimize":
            x.add_argument("--extra", type=Path, action="append", default=[])
            x.add_argument("--routes", type=int, default=0)
    return p


def verdict(checks: list[Check]) -> str:
    if any(x.status in ("BLOCKED", "TOOL_ERROR") for x in checks):
        return "BLOCKED"
    if any(x.status == "FAIL" for x in checks):
        return "REJECTED"
    if any(x.status not in ("PASS", "PROVEN", "BOUNDED_PASS") for x in checks):
        return "INCONCLUSIVE"
    return "COMPLETE"


def execute(a, root: Path) -> dict:
    op = a.action
    if op == "benchmark":
        data = benchmark(root, a.study, a.suite, a.jobs)
        summary = data["summary"]
        ok = summary["n"] > 0 and all(
            summary[k] == summary["n"]
            for k in (
                "verified",
                "netlist_equivalence",
                "faulty_bmc_fail",
                "faulty_simulation_fail",
                "faulty_replay_fail",
            )
        )
        return dict(status="COMPLETE" if ok else "INCONCLUSIVE", summary=summary)
    if not 1 <= a.depth <= 256:
        raise ValueError("depth must be 1..256")
    c, g = approved(a.spec)
    (root / "spec.json").write_text(c.model_dump_json(indent=2))
    (root / "oracle.sv").write_text(g)
    r = Runner(a.timeout, a.budget, a.max_mb)
    if op == "mutate":
        data = mutate(root, a.spec, r, a.depth)
        complete = "error" not in data and all(
            x["category"] not in ("unresolved", "infrastructure", "invalid")
            for x in data["mutants"]
        )
        return dict(status="COMPLETE" if complete else "INCONCLUSIVE", **data)
    if op in ("generate", "repair"):
        provider = Replay(a.replay) if a.replay else local()
    rtl = (
        generate(root / "generation", c, provider)
        if op == "generate"
        else a.rtl.read_text()
    )
    if op == "optimize":
        result = optimize(
            root, c, rtl, g, r, [f.read_text() for f in a.extra], a.routes, a.depth
        )
        return dict(
            status="COMPLETE"
            if result["front"] and result["baseline"]
            else "INCONCLUSIVE",
            **result,
        )
    if op == "equiv":
        gold = a.gold.read_text()
        ref = register(root, c, gold, method="gold")
        gold_checks = evaluate(root, ref, c, g, r, a.depth)
        if not accepted(gold_checks):
            return dict(
                candidate=ref.id, status=verdict(gold_checks), reason="gold rejected"
            )
    if op == "equiv" and rtl.strip() == gold.strip():
        item, checks = ref, gold_checks
    else:
        metadata = (
            read(sorted((root / "generation").glob("call-*/response.json"))[-1])[
                "metadata"
            ]
            if op == "generate"
            and any((root / "generation").glob("call-*/response.json"))
            else {}
        )
        item = register(
            root, c, rtl, method=op if op == "generate" else "import", model=metadata
        )
        if op == "repair":
            item, checks, attempts = repair(
                root,
                item,
                c,
                g,
                r,
                provider,
                attempts=a.attempts,
                depth=a.depth,
                level=a.level,
                repeat=a.repeat,
            )
        else:
            checks = evaluate(
                root, item, c, g, r, a.depth, development=a.profile == "development"
            )
    d = root / item.id
    text = (d / item.path).read_text()
    more = []
    status = verdict(checks)
    if (
        op == "equiv"
        and all(x.status == "PASS" for x in checks[:2])
        and len(checks) >= 2
    ):
        more.append(equivalence(d, c, text, r, gold, a.depth))
    if accepted(checks) and op in ("run", "synth", "repair", "physical"):
        mapped = synth(d, c, text, r)
        more.append(mapped)
        if mapped.status == "PASS":
            more.append(equivalence(d, c, text, r, depth=a.depth))
            if op == "physical" and more[-1].status == "PROVEN":
                more.append(physical(d, c, text, r))
    if more:
        dump(d / "implementation.json", [x.model_dump() for x in more])
    status = verdict(checks + more)
    if status == "COMPLETE":
        if not accepted(checks):
            status = "DEVELOPMENT" if a.profile == "development" else "INCONCLUSIVE"
        else:
            status = {
                "run": "SYNTHESIZED",
                "synth": "SYNTHESIZED",
                "physical": "IMPLEMENTED",
                "equiv": "EQUIVALENT",
            }.get(op, "VERIFIED")
    data = dict(
        status=status,
        candidate=item.id,
        stages={x.stage: x.status for x in checks + more},
        implementation=[x.model_dump() for x in more],
    )
    if op == "repair":
        data["attempts"] = [x.model_dump() for x in attempts]
    return data


def experiment(a) -> int:
    if getattr(a, "verbose", False):
        logging.basicConfig(level=logging.INFO)
    a.profile = getattr(
        a, "profile", "physical" if a.action == "physical" else "verified"
    )
    root = a.out / ("run-" + uuid.uuid4().hex[:16])
    root.mkdir(parents=True)
    config = {
        k: v for k, v in vars(a).items() if isinstance(v, (str, float, int, bool))
    }
    dump(root / "config.json", config)
    report = dict(action=a.action, started=now(), profile=a.profile)
    try:
        report.update(execute(a, root))
    except KeyboardInterrupt:
        report.update(status="CANCELLED")
    except (ValueError, OSError, KeyError, TimeoutError) as exc:
        report.update(status="BLOCKED", error=str(exc))
    report["finished"] = now()
    seal(root, report, a.profile)
    verify(root)
    print(json.dumps(dict(directory=str(root), **report), indent=2))
    return EXIT[report["status"]]


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.action == "doctor":
            info = discover()
            print(json.dumps(info, indent=2))
            return 0 if all(info["required"].values()) and info["configured"] else 3
        if args.action == "spec":
            if args.operation == "propose":
                args.out.mkdir(parents=True)
                draft = propose(args.out, args.description, local())
                dump(args.out / "draft.json", draft.model_dump())
                print(draft.model_dump_json(indent=2))
            else:
                c, _ = approved(args.spec)
                print(
                    json.dumps(
                        dict(contract=c.digest, design=c.design_id, approval=c.approval)
                    )
                )
            return 0
        if args.action in ("evidence", "report", "reproduce"):
            root = args.directory
            manifest = verify(root)
            if args.action == "report":
                print(
                    json.dumps(
                        {
                            "html": str(root / "report.html"),
                            "report": read(root / "report.json"),
                        }
                    )
                )
            elif args.action == "evidence":
                print(
                    json.dumps({"integrity": "PASS", "files": len(manifest.artifacts)})
                )
            else:
                result = read(root / "report.json")
                candidate = result.get("candidate") or result.get("baseline")
                if not candidate or candidate not in manifest.candidates:
                    raise ValueError("reproduction needs a single selected candidate")
                cfg = read(root / "config.json")
                op = "physical" if result["action"] == "physical" else "run"
                return main(
                    [
                        op,
                        "--spec",
                        str(root / "spec.json"),
                        "--rtl",
                        str(root / candidate / "design.sv"),
                        "--out",
                        str(args.out),
                        "--depth",
                        str(cfg["depth"]),
                    ]
                )
            return 0
        return experiment(args)
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
