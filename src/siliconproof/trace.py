"""Interpret the tested Yosys-SMTBMC VCD convention, preserving four-state bits."""

import re
from pathlib import Path

from vcdvcd import VCDVCD

from .core import Check, Contract, dump


def normalize(root: Path, c: Contract, rtl: str, bmc: Check, window: int = 3) -> dict:
    if bmc.stage != "bmc" or bmc.status != "FAIL" or not bmc.details["traces"]:
        raise ValueError("no BMC counterexample")
    path = bmc.details["traces"][0]
    log = (root / "bmc/sby.stdout").read_text()
    failures = re.findall(r"failed assertion formal\.(\w+) .*?step (\d+)", log)
    if not failures and not c.clock and "Checking assertions in step 0" in log:
        failures = [
            (name, "0") for name in re.findall(r"failed assertion formal\.(\w+)", log)
        ]
    if not failures:
        raise ValueError("unsupported assertion log")
    cycle = min(int(k) for _, k in failures)
    vcd = VCDVCD(str(root / path))
    names = [
        k
        for k in vcd.signals
        if k.startswith("formal.")
        and (k.count(".") == 1 or k.startswith("formal.dut."))
    ]
    widths = {k[7:]: int(vcd[k].size) for k in names}
    rows = []
    for t, step in vcd["smt_step"].tv:
        i = int(step, 2)
        if i > cycle:
            break
        values = {k[7:]: vcd[k][t].lower() for k in names}
        rows.append(dict(cycle=i, values=values))
    if len(rows) != cycle + 1:
        raise ValueError("incomplete trace")
    relevant = set(c.inputs + c.outputs + ["expected_" + k for k in c.outputs])
    compact = []
    for i, row in enumerate(rows):
        values = row["values"]
        if (
            i == 0
            or i >= cycle - window
            or any(values[k] != rows[i - 1]["values"][k] for k in c.inputs)
        ):
            compact.append(
                {"cycle": i, **{k: v for k, v in values.items() if k in relevant}}
            )
    last = rows[-1]["values"]
    failed = [k for k in c.outputs if last[k] != last["expected_" + k]]
    suspects = [
        (idx, line.strip())
        for idx, line in enumerate(rtl.splitlines(), 1)
        if any(re.search(r"\b" + k + r"\s*(?:<=|=)", line) for k in failed)
    ]
    result = dict(
        raw=path,
        properties=[k for k, _ in failures],
        failure_cycle=cycle,
        widths=widths,
        rows=rows,
        summary=compact,
        suspected_lines=suspects,
    )
    dump(root / "trace.json", result)
    return result


def replay_rows(c: Contract, trace: dict) -> list[dict[str, int]]:
    # Frame k observes the result of edge k-1 for sequential designs.
    frames = trace["rows"][:-1] if c.clock else trace["rows"]
    try:
        return [{k: int(r["values"][k], 2) for k in c.inputs} for r in frames]
    except (KeyError, ValueError):
        return []
