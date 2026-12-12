module oracle(input logic [3:0] d, input logic [1:0] sel, output logic y);
assign y = |(d & (4'b0001 << sel));
endmodule
