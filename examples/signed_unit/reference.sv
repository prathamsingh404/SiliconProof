module signed_unit(input logic signed [3:0] a, input logic signed [3:0] b, input logic sub, output logic signed [4:0] y);
assign y = sub ? a-b : a+b;
endmodule
