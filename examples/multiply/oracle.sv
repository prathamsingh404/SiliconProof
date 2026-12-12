module oracle(input logic clk, input logic rst, input logic [3:0] a, input logic [3:0] b, output logic [7:0] product);
integer i;
reg [7:0] total;
always @* begin
 total=0;
 for(i=0;i<4;i=i+1) if(b[i]) total=total+(a<<i);
end
always @(posedge clk) product <= rst ? 0 : total;
endmodule
