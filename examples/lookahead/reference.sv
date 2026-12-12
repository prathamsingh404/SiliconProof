module lookahead(input logic [3:0] a, input logic [3:0] b, input logic cin, output logic [4:0] sum);
wire [3:0] p = a ^ b;
wire [3:0] g = a & b;
wire c1 = g[0] | (p[0]&cin);
wire c2 = g[1] | (p[1]&g[0]) | ((&p[1:0])&cin);
wire c3 = g[2] | (p[2]&g[1]) | ((&p[2:1])&g[0]) | ((&p[2:0])&cin);
wire c4 = g[3] | (p[3]&g[2]) | ((&p[3:2])&g[1]) | ((&p[3:1])&g[0]) | ((&p)&cin);
assign sum = {c4,p ^ {c3,c2,c1,cin}};
endmodule
