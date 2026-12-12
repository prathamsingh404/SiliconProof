module shifter(input logic [3:0] a, input logic [1:0] n, output logic [3:0] y);
wire [3:0] t = n[0] ? {a[3:1],1'b0} : a;
assign y = n[1] ? {t[1:0],2'b0} : t;
endmodule
