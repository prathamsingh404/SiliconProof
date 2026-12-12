module oracle(input logic [3:0] bits, output logic [2:0] count);
integer i;
always @* begin
  count=0;
  for(i=0;i<4;i=i+1) if(bits[i]) count=count+1;
end
endmodule
