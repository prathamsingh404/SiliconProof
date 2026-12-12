module oracle(input logic [3:0] a, input logic [1:0] n, output logic [3:0] y);
assign y = a << n;
endmodule
