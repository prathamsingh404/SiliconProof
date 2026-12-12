module alu(input logic [3:0] a, input logic [3:0] b, input logic [1:0] op, output logic [3:0] y);
always_comb case (op)
    0: y = a + b;
    1: y = a - b;
    2: y = a | b;
    default: y = a & b;
  endcase
endmodule
