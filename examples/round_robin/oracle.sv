module oracle(input logic clk, input logic rst, input logic [1:0] req, output logic [1:0] grant);
reg last;
always @(posedge clk)
 if(rst) begin last<=1; grant<=0; end
 else case(req)
  0: grant<=0;
  1: begin last<=0; grant<=1; end
  2: begin last<=1; grant<=2; end
  3: begin last<=~last; grant<=last?1:2; end
 endcase
endmodule
