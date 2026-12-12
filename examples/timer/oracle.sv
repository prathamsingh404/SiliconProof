module oracle(input logic clk, input logic rst, input logic load, input logic [3:0] preset, output logic [3:0] remaining, output logic expired);
always @(posedge clk) remaining <= rst ? 0 : load ? preset : remaining - (remaining>0);
assign expired = ~|remaining;
endmodule
