read_verilog mapped.v
link_design counter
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
