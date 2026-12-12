module timer(input logic clk, input logic rst, input logic load, input logic [3:0] preset, output logic [3:0] remaining, output logic expired);
always_ff @(posedge clk)
 if (rst) remaining <= 0;
 else if (load) remaining <= preset;
 else if (remaining != 0) remaining <= remaining-4'd1;
assign expired = remaining==0;
endmodule
