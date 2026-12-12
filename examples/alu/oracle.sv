module oracle(input logic [3:0] a, input logic [3:0] b, input logic [1:0] op, output logic [3:0] y);
assign y = op == 3 ? a & b : op == 2 ? a ^ b :
                    op == 1 ? a + ~b + 4'd1 : b + a;
endmodule
