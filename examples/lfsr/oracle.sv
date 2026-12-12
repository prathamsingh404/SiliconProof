module oracle(input logic clk, input logic rst, input logic en, output logic [3:0] state);
always @(posedge clk)
 if(rst) state <= 1;
 else if(en) state <= (state<<1) | (^(state & 4'b1100));
endmodule
