"""Reviewed input data compiler. Never run on provider output."""

import hashlib
import json
from pathlib import Path


def design(
    name,
    inputs,
    outputs,
    description,
    dut,
    oracle,
    mutation,
    *,
    seq=False,
    boundary="All bit patterns legal. Truncate to port width.",
    simultaneous="Evaluate all inputs together.",
    params=None,
    requirements=None,
    cover=None,
):
    folder = Path("examples") / name
    folder.mkdir(parents=True, exist_ok=True)
    ports = {}
    if seq:
        inputs = {"clk": 1, "rst": 1, **inputs}
    for direction, signals in [("input", inputs), ("output", outputs)]:
        for k, w in signals.items():
            ports[k] = dict(direction=direction, width=abs(w), signed=w < 0)
    header = ", ".join(
        f"{p['direction']} logic "
        + ("signed " if p["signed"] else "")
        + (f"[{p['width'] - 1}:0] " if p["width"] > 1 else "")
        + k
        for k, p in ports.items()
    )
    params = params or {}
    paramstr = (
        " #("
        + ", ".join(f"parameter integer {k} = {v}" for k, v in params.items())
        + ")"
        if params
        else ""
    )

    def module(top, body):
        return f"module {top}{paramstr if top == name else ''}({header});\n{body.strip()}\nendmodule\n"

    if name == "comparator":
        param_header = header.replace("logic a,", "logic [WIDTH-1:0] a,").replace(
            "logic b,", "logic [WIDTH-1:0] b,"
        )
    ref = module(name, dut) if dut else (folder / "reference.sv").read_text()
    if name == "comparator":
        ref = ref.replace(header, param_header)
    assert ref.count(mutation[0]) == 1, name
    gold = module("oracle", oracle)
    for file, text in [
        ("oracle", gold),
        ("reference", ref),
        ("faulty", ref.replace(*mutation)),
    ]:
        (folder / (file + ".sv")).write_text(text)
    reqs = {
        f"{name}-REQ-{i:03d}": r
        for i, r in enumerate(requirements or [description, boundary, simultaneous], 1)
    }
    contract = dict(
        schema_version=1,
        design_id=name,
        module=name,
        revision=1,
        reason="Initial reviewed fixture",
        description=description,
        ports=ports,
        parameters=params,
        legal={k: [v] for k, v in params.items()},
        clock="posedge clk" if seq else None,
        reset="sync active-high rst first edge" if seq else None,
        latency=int(seq),
        initial="Ignore outputs until first reset edge" if seq else "Stateless",
        boundaries=boundary,
        simultaneous=simultaneous,
        assumptions=["First sample has rst high, then unrestricted"] if seq else [],
        forbidden=["Observable divergence from specified output sequence"],
        requirements=reqs,
        properties={"matches_oracle": list(reqs)},
        cover=cover
        or ("Reset released with all data inputs high" if seq else "All inputs high"),
        period_ns=10.0 if seq else None,
        approval="approved",
        oracle_sha256=hashlib.sha256(gold.encode()).hexdigest(),
    )
    (folder / "spec.json").write_text(json.dumps(contract, indent=2) + "\n")


design(
    "counter",
    {"en": 1},
    {"count": 3},
    "Enabled unsigned modulo-five counter",
    None,
    """  always @(posedge clk)
    if (rst) count <= 0;
    else count <= (count + {2'b00,en}) % 3'd5;""",
    ("== 3'd4", "== 3'd5"),
    seq=True,
    boundary="Count ranges from 0 to 4. Enabled 4 wraps to 0.",
    simultaneous="Reset dominates enable.",
    requirements=[
        "Reset sets count to zero",
        "Count stays below five",
        "Enable increments counts below four",
        "Disabled holds",
        "Enabled four wraps to zero",
    ],
    cover="Enabled four followed by zero without reset",
)
design(
    "mux",
    {"d": 4, "sel": 2},
    {"y": 1},
    "Select bit sel of d with bit zero least significant.",
    "  assign y = d[sel];",
    "  assign y = |(d & (4'b0001 << sel));",
    ("d[sel]", "d[~sel]"),
)
design(
    "alu",
    {"a": 4, "b": 4, "op": 2},
    {"y": 4},
    "Unsigned 4-bit ALU, op 0 add, 1 subtract, 2 XOR, 3 AND.",
    """  always_comb case (op)
    0: y = a + b;
    1: y = a - b;
    2: y = a ^ b;
    default: y = a & b;
  endcase""",
    """  assign y = op == 3 ? a & b : op == 2 ? a ^ b :
                    op == 1 ? a + ~b + 4'd1 : b + a;""",
    ("a ^ b", "a | b"),
)
