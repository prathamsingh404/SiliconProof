import json
import re
from collections import Counter
from pathlib import Path

from .core import Check, Contract, dump, sha, source
from .formal import formal
from .runner import Runner, outcome
from .verify import workspace


def synth(root: Path, c: Contract, rtl: str, runner: Runner, noabc=False) -> Check:
    d = workspace(root, "synthesis", c, rtl)
    (d / "synth.ys").write_text(f"""read_verilog -sv -noautowire design.sv
hierarchy -check -top {c.module}
synth -top {c.module} {"-noabc" if noabc else ""}
check -assert
stat
write_json netlist.json
write_verilog -noattr netlist.v
rename {c.module} gold
write_verilog -noattr comparison.v
""")
    r = runner.run(d, ["yosys", "-s", "synth.ys"])
    status = outcome(r)
    stats = {}
    if status == "PASS":
        try:
            m = json.loads((d / "netlist.json").read_text())["modules"][c.module]
            cells = Counter(v["type"] for v in m["cells"].values())

            def count(key):
                return sum(v for k, v in cells.items() if key in k.upper())

            sequential = count("DFF") + count("LATCH") + count("MEM")
            stats = dict(
                wires=len(m["netnames"]),
                cells=sum(cells.values()),
                registers=count("DFF"),
                latches=count("LATCH"),
                memory_cells=count("MEM"),
                combinational=sum(cells.values()) - sequential,
                distribution=dict(cells),
                area_um2=None,
                netlist_hash=sha((d / "netlist.v").read_bytes()),
                library_hash=None,
            )
            if stats["latches"]:
                status = "FAIL"
        except (ValueError, KeyError, OSError):
            status = "TOOL_ERROR"
    dump(d / "stats.json", stats)
    return Check(stage="synthesis", status=status, details=stats)


def equivalence(
    root: Path,
    c: Contract,
    rtl: str,
    runner: Runner,
    gold: str | None = None,
    depth: int = 12,
) -> Check:
    # The caller verifies gold independently. In netlist mode compare the
    # exported Yosys logic under a second top name to its own RTL.
    if gold is None:
        other = (root / "synthesis/comparison.v").read_text()
        stage = "netlist_equivalence"
    else:
        other = re.sub(
            r"\bmodule\s+" + re.escape(c.module) + r"\b",
            "module gold",
            source(gold, c.module),
            count=1,
        )
        stage = "equivalence"
    check = formal(
        root, c, rtl, other, runner, "prove", depth, stage=stage, other="gold"
    )
    return check.model_copy(
        update={
            "details": check.details
            | {
                "comparison_sha256": sha(other),
                "properties": ["equal_outputs_each_observed_cycle"],
            }
        }
    )
