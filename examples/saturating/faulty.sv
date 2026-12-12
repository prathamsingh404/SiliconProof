module saturating(input logic [3:0] a, input logic [3:0] b, output logic [3:0] y);
wire [4:0] tmp = a + b;
assign y = tmp[4] ? 4'he : tmp[3:0];
endmodule
