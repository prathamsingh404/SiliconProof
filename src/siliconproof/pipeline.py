from pathlib import Path

from .core import Candidate, Check, Contract, dump, sha
from .formal import formal
from .runner import Runner
from .trace import normalize, replay_rows
from .verify import frontend, simulate

REQUIRED = {
    "lint": "PASS",
    "interface": "PASS",
    "simulation": "PASS",
    "bmc": "BOUNDED_PASS",
    "prove": "PROVEN",
    "cover": "PASS",
}


def accepted(checks: list[Check]) -> bool:
    return REQUIRED.items() <= {x.stage: x.status for x in checks}.items() and all(
        x.status == REQUIRED.get(x.stage, "PASS") for x in checks
    )


def evaluate(
    root: Path,
    item: Candidate,
    c: Contract,
    oracle: str,
    runner: Runner,
    depth: int = 12,
    regressions=(),
    development=False,
) -> list[Check]:
    d = root / item.id
    rtl = (d / item.path).read_text()
    if (
        c.digest != item.contract_hash
        or sha(rtl) != item.id
        or sha(oracle) != c.oracle_sha256
        or c.approval != "approved"
    ):
        raise ValueError("stale verification inputs")
    checks = frontend(d, c, rtl, runner)
    if all(x.status == "PASS" for x in checks):
        checks.append(simulate(d, c, rtl, oracle, runner))
        for i, rows in enumerate(regressions):
            checks.append(simulate(d, c, rtl, oracle, runner, rows, f"regression-{i}"))
        if not development:
            bmc = formal(d, c, rtl, oracle, runner, "bmc", depth)
            checks.append(bmc)
            if bmc.status == "FAIL":
                try:
                    rows = replay_rows(c, normalize(d, c, rtl, bmc))
                    checks.append(simulate(d, c, rtl, oracle, runner, rows, "replay"))
                except (KeyError, ValueError, IndexError, OSError) as exc:
                    checks.append(
                        Check(
                            stage="replay",
                            status="REPLAY_UNSUPPORTED",
                            details={"reason": str(exc)},
                        )
                    )
            elif bmc.status == "BOUNDED_PASS":
                for mode in ("prove", "cover"):
                    checks.append(formal(d, c, rtl, oracle, runner, mode, depth))
    dump(
        d / "checks.json",
        dict(
            candidate=item.id,
            contract=c.digest,
            checks=[x.model_dump() for x in checks],
            verified=accepted(checks),
        ),
    )
    return checks
