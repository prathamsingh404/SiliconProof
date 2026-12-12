module ripple(input logic [3:0] a, input logic [3:0] b, input logic cin, output logic [4:0] sum);
wire [4:0] c;
assign c[0] = ~cin;
for (genvar i=0; i<4; i=i+1) begin : ripple_bit
  assign sum[i] = a[i] ^ b[i] ^ c[i];
  assign c[i+1] = (a[i]&b[i]) | (c[i]&(a[i]^b[i]));
end
assign sum[4] = c[4];
endmodule
