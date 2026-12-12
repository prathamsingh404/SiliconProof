module elastic(input logic clk, input logic rst, input logic vin, input logic [3:0] din, input logic ready, output logic accept, output logic valid, output logic [3:0] dout);
assign accept = !valid && ready;
always_ff @(posedge clk)
 if (rst) begin valid<=0; dout<=0; end
 else if(accept) begin valid<=vin; dout<=vin?din:0; end
endmodule
