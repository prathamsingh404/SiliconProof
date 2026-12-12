module oracle(input logic clk, input logic rst, input logic [2:0] duty, output logic pwm_out, output logic [2:0] phase);
always @(posedge clk)
 if(rst) begin phase<=0; pwm_out<=0; end
 else begin phase<=(phase+1)%8; pwm_out<=duty>phase; end
endmodule
