module oracle(input logic clk, input logic rst, input logic we, input logic wa, input logic ra, input logic [3:0] din, output logic [3:0] dout);
reg [3:0] lo,hi;
always @(posedge clk) begin
 lo<=rst?0:(we&&!wa)?din:lo;
 hi<=rst?0:(we&&wa)?din:hi;
 dout<=rst?0:ra?hi:lo;
end
endmodule
