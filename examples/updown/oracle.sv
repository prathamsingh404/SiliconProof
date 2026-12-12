module oracle(input logic clk, input logic rst, input logic up, input logic en, output logic [3:0] count);
always @(posedge clk)
 count <= rst ? 0 : count + (!en ? 0 : up ? 1 : 15);
endmodule
