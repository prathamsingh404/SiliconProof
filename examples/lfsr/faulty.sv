module lfsr(input logic clk, input logic rst, input logic en, output logic [3:0] state);
always_ff @(posedge clk)
 if (rst) state <= 1;
 else if (en) state <= {state[2:0],state[3]^state[1]};
endmodule
