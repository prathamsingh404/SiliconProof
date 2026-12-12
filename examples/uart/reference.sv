module uart(input logic clk, input logic rst, input logic start, input logic [7:0] payload, output logic tx, output logic busy);
logic [9:0] shift;
logic [3:0] left;
assign tx = shift[0];
assign busy = left!=0;
always_ff @(posedge clk)
 if (rst) begin left<=0; shift<='1; end
 else if (busy) begin
   shift<={1'b1,shift[9:1]};
   left<=left-1'b1;
 end else if (start) begin
   shift<={1'b1,payload,1'b0};
   left<=10;
 end
endmodule
