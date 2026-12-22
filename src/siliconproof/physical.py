"""Small reproducible OpenROAD SKY130HD study with estimated RC."""

import os
import re
from pathlib import Path

from .core import Check, Contract, dump, sha
from .runner import Runner, outcome
from .verify import workspace

ASSETS = {
    "sky130_fd_sc_hd.tlef": "8e99b4e8b016db0713029ebcae6b2cc2aedd9c2c49682e2f23521dd0b1a2085e",
    "sky130_fd_sc_hd_merged.lef": "44180aaa0068b1fcb0789f128b090304c01ad48f511d3f7afa66c90b3e176ec5",
    "sky130_fd_sc_hd__tt_025C_1v80.lib": "ec0e1067a35c8bf20b11e58d1e8ac53326067e4dac84a125cc1b917a3518d0d9",
}
ASSETS["rcx_patterns.rules"] = (
    "d5bd9b1077ceac9929416abca272a6d52e51cd9a575453a31d129817bb286476"
)
FLOW = """read_verilog mapped.v
link_design @TOP@
read_sdc timing.sdc
initialize_floorplan -die_area {0 0 100 100} -core_area {5 6 95 94} -site unithd
make_tracks
set_routing_layers -signal met1-met5 -clock met2-met5
set_wire_rc -signal -layer met2
set_wire_rc -clock -layer met3
add_global_connection -net VDD -pin_pattern {^(VPWR|VPB)$} -power
add_global_connection -net VSS -pin_pattern {^(VGND|VNB)$} -ground
global_connect
set_voltage_domain -name Core -power VDD -ground VSS
define_pdn_grid -name supply -voltage_domains Core -pins met5
add_pdn_stripe -grid supply -layer met1 -width 0.48 -followpins
add_pdn_stripe -grid supply -layer met4 -width 1.6 -pitch 28 -offset 12
add_pdn_stripe -grid supply -layer met5 -width 1.6 -pitch 28 -offset 12
add_pdn_connect -grid supply -layers {met1 met4}
add_pdn_connect -grid supply -layers {met4 met5}
pdngen
place_pins -hor_layers met3 -ver_layers met2
global_placement -density 0.25
detailed_placement
clock_tree_synthesis -buf_list sky130_fd_sc_hd__clkbuf_4 -root_buf sky130_fd_sc_hd__clkbuf_4
detailed_placement
global_connect
set_propagated_clock [all_clocks]
global_route
estimate_parasitics -global_routing
detailed_route -output_drc drc.rpt
write_def routed.def
define_process_corner -ext_model_index 0 typical
extract_parasitics -ext_model_file rcx.rules
write_spef design.spef
read_spef design.spef
write_verilog routed.v
report_design_area
report_checks -path_delay min_max
report_worst_slack -max
report_worst_slack -min
report_tns -max
report_tns -min
report_power
"""


def parse(log: str) -> dict:
    def metric(pattern):
        m = re.search(pattern + r"\s+([-+0-9.eE]+)", log)
        return float(m[1]) if m else None

    total = re.search(
        r"^Total\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)\s+([\d.eE+-]+)", log, re.M
    )
    return dict(
        area_um2=metric("Design area"),
        setup_ns=metric("worst slack max"),
        hold_ns=metric("worst slack min"),
        tns_ns=metric("tns max"),
        hold_tns_ns=metric("tns min"),
        dynamic_w=float(total[1]) + float(total[2]) if total else None,
        leakage_w=float(total[3]) if total else None,
        total_w=float(total[4]) if total else None,
        lvs=None,
    )


def physical(root: Path, c: Contract, rtl: str, runner: Runner) -> Check:
    if not c.clock or not c.period_ns:
        return Check(stage="physical", status="UNSUPPORTED")
    d = workspace(root, "physical", c, rtl)
    meta = dict(
        process="sky130hd",
        corner="tt_025C_1v80",
        clock_ns=c.period_ns,
        activity="vectorless defaults",
        assets=ASSETS,
        rc="OpenRCX routed SPEF",
    )
    for name, target in zip(
        ASSETS, ["tech.tlef", "cells.lef", "cells.lib", "rcx.rules"]
    ):
        f = Path(os.getenv("SP_SKY", "/nonexistent")) / name
        if (
            not f.is_file()
            or sha(f.read_bytes()) != ASSETS[name]
            or not os.getenv("SP_ROAD")
        ):
            return Check(stage="physical", status="BLOCKED", details=meta)
        (d / target).write_bytes(f.read_bytes())
    (d / "map.ys").write_text(f"""read_verilog -sv -noautowire design.sv
synth -top {c.module} -noabc
dfflibmap -liberty cells.lib
abc -liberty cells.lib
clean
stat -liberty cells.lib
write_verilog -noattr -noexpr -nodec mapped.v
""")
    (
        d / "timing.sdc"
    ).write_text(f"""create_clock -name sys -period {c.period_ns} [get_ports clk]
set_input_delay 0.5 -clock sys [get_ports {{{" ".join(c.inputs)}}}]
set_output_delay 0.5 -clock sys [all_outputs]
""")
    (d / "flow.tcl").write_text(FLOW.replace("@TOP@", c.module))
    status = outcome(runner.run(d, ["yosys", "-s", "map.ys"]))
    if status == "PASS":
        status = outcome(runner.run(d, ["openroad", "flow.tcl"]))
        if status == "PASS":
            output = d / "openroad.stdout"
            log = output.read_text(errors="replace") if output.is_file() else ""
            meta.update(parse(log))
            drc = re.findall(r"Number of violations = (\d+)", log)
            meta["router_violations"] = int(drc[-1]) if drc else None
            meta["warnings"] = sorted(
                set(x for x in log.splitlines() if x.startswith("[WARNING"))
            )
            if (d / "routed.def").exists():
                defs = (d / "routed.def").read_text()
                m = re.search(r"COMPONENTS (\d+) ;", defs)
                meta["placed_components"] = int(m[1]) if m else None
                meta["die_um2"] = 10000
            if "FLOW_COMPLETE" not in log or not (d / "routed.def").is_file():
                status = "TOOL_ERROR"
            elif (
                None in (meta["setup_ns"], meta["hold_ns"])
                or not (d / "drc.rpt").exists()
                or not (d / "design.spef").exists()
                or not drc
            ):
                status = "UNKNOWN"
            elif (
                min(meta["setup_ns"], meta["hold_ns"]) < 0
                or (d / "drc.rpt").read_text().strip()
                or meta["router_violations"] != 0
            ):
                status = "FAIL"
    dump(d / "physical.json", meta)
    return Check(stage="physical", status=status, details=meta)
