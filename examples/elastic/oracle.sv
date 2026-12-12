module oracle(input logic clk, input logic rst, input logic vin, input logic [3:0] din, input logic ready, output logic accept, output logic valid, output logic [3:0] dout);
assign accept = ~(valid & ~ready);
always @(posedge clk)
 if (rst) {valid,dout}<=0;
 else if (!(valid && !ready)) {valid,dout}<=vin?{1'b1,din}:0;
endmodule
