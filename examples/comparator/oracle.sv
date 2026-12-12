module oracle(input logic a, input logic b, output logic lt, output logic eq);
assign lt = ~a & b;
assign eq = ~(a ^ b);
endmodule
