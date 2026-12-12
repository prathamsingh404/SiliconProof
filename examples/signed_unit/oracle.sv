module oracle(input logic signed [3:0] a, input logic signed [3:0] b, input logic sub, output logic signed [4:0] y);
wire [4:0] x = {a[3],a};
wire [4:0] z = {b[3],b};
assign y = x + (sub ? (~z+5'd1) : z);
endmodule
