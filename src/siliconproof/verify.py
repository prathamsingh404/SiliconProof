import itertools
import json
import random
import re
from pathlib import Path

from .core import Check, Contract, source
from .runner import Runner, outcome


def workspace(root: Path, stage: str, c: Contract, rtl: str, oracle: str = "") -> Path:
    d = root / stage
    d.mkdir(parents=True)
    (d / "design.sv").write_text(source(rtl, c.module))
    if oracle:
        (d / "oracle.sv").write_text(oracle)
    return d


def frontend(root: Path, c: Contract, rtl: str, runner: Runner) -> list[Check]:
    d = workspace(root, "lint", c, rtl)
    # Block references into the testbench and nonstandard clocks.
    clean = re.sub(r"//[^\n]*|/\*.*?\*/", " ", rtl, flags=re.DOTALL)
    if re.search(
        r"\.|\b(?:negedge|always_latch|tri|tran)\b|@(?!\s*(?:\(\s*posedge\s+clk\s*\)|\*|\(\s*\*\s*\)))",
        clean,
    ):
        return [Check(stage="lint", status="UNSUPPORTED")]
    r = runner.run(
        d,
        [
            "verilator",
            "--lint-only",
            "--top-module",
            c.module,
            "-Wall",
            "-Wno-DECLFILENAME",
            "-Wno-fatal",
            "design.sv",
        ],
    )
    issues = re.findall(
        r"^%Warning-([A-Z0-9_]+)",
        (d / r.stderr).read_text(errors="replace"),
        re.MULTILINE,
    )
    critical = [
        k for k in issues if k not in {"UNUSEDSIGNAL", "UNUSEDPARAM", "UNDRIVEN_INFO"}
    ]
    status = outcome(r)
    if r.execution == "EXITED" and (
        critical or any("%Error" in line for line in r.diagnostics)
    ):
        status = "FAIL"
    checks = [
        Check(
            stage="lint",
            status=status,
            details=dict(warnings=issues, diagnostics=r.diagnostics),
        )
    ]
    if status != "PASS":
        return checks
    (d / "interface.ys").write_text(
        f"read_verilog -sv -noautowire design.sv\nhierarchy -check -top {c.module}\nproc\ncheck -assert\nwrite_json interface.json\n"
    )
    r = runner.run(d, ["yosys", "-s", "interface.ys"])
    status = outcome(r)
    details = {}
    if status == "PASS":
        try:
            m = json.loads((d / "interface.json").read_text())["modules"][c.module]
            ports = {
                k: (v["direction"], len(v["bits"]), bool(v.get("signed")))
                for k, v in m["ports"].items()
            }
            params = {
                k: int(v, 2) for k, v in m.get("parameter_default_values", {}).items()
            }
            details = dict(ports=ports, parameters=params)
            if (
                ports
                != {k: (p.direction, p.width, p.signed) for k, p in c.ports.items()}
                or params != c.parameters
                or any("latch" in cell["type"] for cell in m["cells"].values())
            ):
                status = "FAIL"
        except (OSError, ValueError, KeyError):
            status = "TOOL_ERROR"
    return checks + [Check(stage="interface", status=status, details=details)]


def signals(c: Contract, formal=False, other="oracle") -> str:
    lines = []
    for name, p in c.ports.items():
        size = ("signed " if p.signed else "") + (
            f"[{p.width - 1}:0] " if p.width > 1 else ""
        )
        if p.direction == "input":
            lines.append(("input " if formal else "reg ") + size + name + ";")
        else:
            lines.append(f"wire {size}{name}, expected_{name};")
    for top, inst, prefix in [(c.module, "dut", ""), (other, "ref_i", "expected_")]:
        mapping = ", ".join(
            f".{k}({prefix if k in c.outputs else ''}{k})" for k in c.ports
        )
        lines.append(f"{top} {inst}({mapping});")
    return "\n".join(lines)


def vectors(c: Contract, seed: int = 42) -> list[dict[str, int]]:
    keys = c.inputs
    limits = {k: 2 ** c.ports[k].width for k in keys}
    if not c.clock and sum(c.ports[k].width for k in keys) <= 10:
        return [
            dict(zip(keys, v))
            for v in itertools.product(*(range(limits[k]) for k in keys))
        ]
    rng = random.Random(seed)
    rows = []
    for i in range(96):
        row = {
            k: (v - 1 if i < 14 else 0 if i < 22 else rng.randrange(v))
            for k, v in limits.items()
        }
        if c.clock:
            row["rst"] = int(i in (0, 32, 66))
        rows.append(row)
    return rows


def simulate(
    root: Path,
    c: Contract,
    rtl: str,
    oracle: str,
    runner: Runner,
    rows=None,
    stage="simulation",
) -> Check:
    if rows is None:
        rows = vectors(c)
    if (
        not rows
        or any(
            set(row) != set(c.inputs)
            or any(
                type(v) is not int or not 0 <= v < 2 ** c.ports[k].width
                for k, v in row.items()
            )
            for row in rows
        )
        or (c.clock and not rows[0]["rst"])
    ):
        return Check(stage=stage, status="REPLAY_UNSUPPORTED")
    d = workspace(root, stage, c, rtl, oracle)
    lines = ["module tb;", signals(c), "initial begin"]
    if c.clock:
        lines.append("clk=0;")
    for i, row in enumerate(rows):
        lines += [f"{k}={v};" for k, v in row.items()]
        lines.append("#2; clk=1; #2; clk=0; #1;" if c.clock else "#2;")
        names = c.outputs + ["expected_" + k for k in c.outputs]
        lines.append(
            f'$display("ROW {i} '
            + " ".join(["%b"] * len(names))
            + '",'
            + ",".join(names)
            + ");"
        )
    (d / "tb.sv").write_text("\n".join(lines + ["$finish; end endmodule\n"]))
    r = runner.run(
        d,
        [
            "iverilog",
            "-g2012",
            "-s",
            "tb",
            "-o",
            "image",
            "design.sv",
            "oracle.sv",
            "tb.sv",
        ],
    )
    if outcome(r) != "PASS":
        return Check(stage=stage, status=outcome(r))
    r = runner.run(d, ["vvp", "image"])
    if outcome(r) != "PASS":
        return Check(stage=stage, status=outcome(r))
    data = [
        line.split()
        for line in (d / r.stdout).read_text().splitlines()
        if line.startswith("ROW ")
    ]
    n = len(c.outputs)
    if len(data) != len(rows) or any(
        line[:2] != ["ROW", str(i)] or len(line) != 2 * n + 2
        for i, line in enumerate(data)
    ):
        return Check(stage=stage, status="TOOL_ERROR")
    for i, line in enumerate(data):
        if not all(re.fullmatch("[01]+", v) for v in line[2 + n :]):
            return Check(stage=stage, status="UNKNOWN")
        if line[2 : 2 + n] != line[2 + n :]:
            return Check(
                stage=stage,
                status="FAIL",
                details=dict(
                    index=i,
                    observed=line[2 : 2 + n],
                    expected=line[2 + n :],
                    cases=len(rows),
                ),
            )
    return Check(stage=stage, status="PASS", details=dict(cases=len(rows)))
