"""Generate a single-clock observation miter and dispatch SBY."""

from pathlib import Path

from .core import Check, Contract
from .doctor import version
from .runner import Runner, outcome
from .verify import signals, workspace


def harness(c: Contract, other="oracle") -> str:
    inputs = [k for k, v in c.ports.items() if v.direction == "input"]
    lines = ["module formal(" + ",".join(inputs) + ");", signals(c, True, other)]
    comparison = " && ".join(f"({k} == expected_{k})" for k in c.outputs)
    scenario = " && ".join("&" + k for k in c.inputs if k != "rst") or "1'b1"
    if c.clock:
        lines += [
            "reg sp_past_valid = 0;",
            "always @(posedge clk) sp_past_valid <= 1;",
            "always @* if (!sp_past_valid) assume(rst);",
            f"always @* if (sp_past_valid) begin matches_oracle: assert({comparison}); end",
        ]
        scenario = f"sp_past_valid && !rst && ({scenario})"
        if c.design_id in ("fifo", "skid") and other == "oracle":
            limit = 3 if c.design_id == "fifo" else 2
            lines += [
                f"always @* if(sp_past_valid) begin bounds: assert(level <= {limit}); end",
                f"always @* cover(sp_past_valid && !rst && level=={limit} && !ready && vin);",
                f"always @* cover(sp_past_valid && !rst && level=={limit} && ready);",
                "always @* cover(sp_past_valid && !rst && level==1 && ready && vin && accept);",
            ]
        if c.design_id == "counter":
            lines += [
                "reg wrapping = 0;",
                "always @(posedge clk) wrapping <= sp_past_valid && !rst && en && count==4;",
                "always @* if (sp_past_valid) begin legal: assert(count < 5); end",
            ]
            scenario = "wrapping && count==0"
    else:
        lines.append(f"always @* begin matches_oracle: assert({comparison}); end")
    lines += ["always @* cover(" + scenario + ");", "endmodule"]
    return "\n".join(lines) + "\n"


def formal(
    root: Path,
    c: Contract,
    rtl: str,
    oracle: str,
    runner: Runner,
    mode: str,
    depth: int = 12,
    *,
    stage=None,
    other="oracle",
) -> Check:
    if mode not in {"bmc", "prove", "cover"} or not 1 <= depth <= 256:
        raise ValueError("invalid formal configuration")
    pdr = mode == "prove" and c.design_id in {
        "regfile",
        "sequence_detector",
        "round_robin",
        "elastic",
        "skid",
        "fifo",
        "uart",
        "lfsr",
        "pwm",
        "timer",
        "updown",
    }
    stage = stage or mode
    d = workspace(root, stage, c, rtl, oracle)
    (d / "formal.sv").write_text(harness(c, other))
    (d / "job.sby").write_text(f"""[options]
mode {mode}
depth {depth}

[engines]
{"abc pdr" if pdr else "smtbmc z3"}

[script]
read -formal -sv design.sv oracle.sv formal.sv
prep -top formal
{"memory_map -formal; techmap; setundef -anyseq" if pdr else ""}

[files]
design.sv
oracle.sv
formal.sv
""")
    r = runner.run(d, ["sby", "job.sby"])
    result = outcome(r)
    status = d / "job/status"
    tokens = status.read_text().split() if status.is_file() else []
    raw = tokens[0] if tokens else ""
    traces = [
        str(p.relative_to(root)) for p in sorted(d.glob("job/engine_*/trace*.vcd"))
    ]
    if r.execution == "EXITED":
        result = "TOOL_ERROR"
        if raw == "PASS" and r.code == 0 and (d / "job/PASS").is_file():
            result = {"bmc": "BOUNDED_PASS", "prove": "PROVEN", "cover": "PASS"}[mode]
        elif raw == "FAIL" and r.code == 2 and (d / "job/FAIL").is_file():
            result = "UNKNOWN" if mode == "cover" else "FAIL"
        elif raw in {"UNKNOWN", "TIMEOUT"}:
            result = raw
    return Check(
        stage=stage,
        status=result,
        details=dict(
            mode=mode,
            depth=depth,
            solver=("ABC PDR via " + str(version("yosys"))) if pdr else version("z3"),
            raw=raw,
            traces=traces,
            properties=c.properties,
            assumptions=c.assumptions,
        ),
    )
