module oracle(input logic clk, input logic rst, input logic din, output logic hit);
reg [1:0] history;
always @(posedge clk)
 if(rst) begin history<=0; hit<=0; end
 else begin
   hit <= {history,din} == 3'b101;
   history <= {history[0],din};
 end
endmodule
