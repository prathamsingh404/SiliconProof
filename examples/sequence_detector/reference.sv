module sequence_detector(input logic clk, input logic rst, input logic din, output logic hit);
logic [1:0] phase;
always_ff @(posedge clk)
 if (rst) begin phase <= 0; hit <= 0; end
 else begin
   hit <= (phase==2 && din);
   if (din) phase <= 1;
   else phase <= phase==1 ? 2 : 0;
 end
endmodule
