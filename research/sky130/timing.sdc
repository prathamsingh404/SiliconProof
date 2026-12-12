create_clock -name sys -period 10.0 [get_ports clk]
set_input_delay 0.5 -clock sys [get_ports {rst en}]
set_output_delay 0.5 -clock sys [all_outputs]
