module oracle(input logic clk, input logic rst, input logic start, input logic [7:0] payload, output logic tx, output logic busy);
reg [7:0] saved;
reg [3:0] step;
assign busy = step>0;
assign tx = step==1 ? 0 : (step>=2 && step<=9) ? saved[step[2:0]-3'd2] : 1;
always @(posedge clk)
 if(rst) begin step<=0; saved<=0; end
 else if(step==0) begin
   if(start) begin saved<=payload; step<=1; end
 end else step<=step==10 ? 0 : step+1;
endmodule
