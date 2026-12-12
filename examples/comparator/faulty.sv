module comparator #(parameter integer WIDTH = 1)(input logic [WIDTH-1:0] a, input logic [WIDTH-1:0] b, output logic lt, output logic eq);
assign lt = a > b;
assign eq = a == b;
endmodule
