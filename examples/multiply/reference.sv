module multiply(input logic clk, input logic rst, input logic [3:0] a, input logic [3:0] b, output logic [7:0] product);
always_ff @(posedge clk)
  product <= rst ? 8'd0 : a*b;
endmodule
