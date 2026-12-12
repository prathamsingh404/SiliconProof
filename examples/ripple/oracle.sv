module oracle(input logic [3:0] a, input logic [3:0] b, input logic cin, output logic [4:0] sum);
assign sum = a + b + cin;
endmodule
