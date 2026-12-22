"""Run physical evidence checks for the approved example references."""

import argparse
import json
import math
from pathlib import Path

from siliconproof.core import approved
from siliconproof.physical import physical
from siliconproof.runner import Runner


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument("--timeout", type=float, default=45)
    specs = sorted(Path("examples").glob("*/spec.json"))
    if not specs:
        parser.error("run from the project root containing examples")
    parser.add_argument("--only", nargs="+", choices=[s.parent.name for s in specs])
    args = parser.parse_args()
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("timeout must be finite and positive")
    target = args.target
    failed = False
    target.mkdir(parents=True, exist_ok=False)
    for spec in specs:
        name = spec.parent.name
        if args.only and name not in args.only:
            continue
        try:
            c, _ = approved(spec)
            rtl = spec.with_name("reference.sv").read_text()
            result = physical(target / name, c, rtl, Runner(timeout=args.timeout))
            row = {
                "example": name,
                "status": result.status,
                **{
                    key: result.details.get(key)
                    for key in (
                        "area_um2",
                        "setup_ns",
                        "hold_ns",
                        "router_violations",
                        "total_w",
                        "placed_components",
                    )
                },
            }
        except Exception as exc:
            row = {"example": name, "status": "ERROR", "reason": type(exc).__name__}
        row["timeout_s"] = args.timeout
        failed |= row["status"] not in ("PASS", "UNSUPPORTED")
        record = json.dumps(row, allow_nan=False)
        with (target / "summary.jsonl").open("a", encoding="utf-8") as stream:
            stream.write(record + "\n")
        print(record, flush=True)
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
