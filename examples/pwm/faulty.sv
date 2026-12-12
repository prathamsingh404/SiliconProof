module pwm(input logic clk, input logic rst, input logic [2:0] duty, output logic pwm_out, output logic [2:0] phase);
always_ff @(posedge clk) begin
 phase <= rst ? 0 : phase+3'd1;
 pwm_out <= !rst && phase <= duty;
end
endmodule
