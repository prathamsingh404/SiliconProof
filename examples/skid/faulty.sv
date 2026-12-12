module skid(input logic clk, input logic rst, input logic vin, input logic [1:0] din, input logic ready, output logic accept, output logic valid, output logic [1:0] dout, output logic [1:0] level);
logic [1:0] mem [0:1];
logic [0:0] rd, wr;
assign valid = level != 0;
assign accept = level < 2'd2;
assign dout = valid ? mem[rd] : 2'b0;
wire push = vin && accept;
wire pop = ready && valid;
always_ff @(posedge clk) begin
  if (rst) begin rd<=0; wr<=0; level<=0; end
  else begin
    if (push) begin
      mem[wr]<=~din;
      wr <= (wr==1'd1) ? 0 : wr+1'b1;
    end
    if (pop) rd <= (rd==1'd1) ? 0 : rd+1'b1;
    if (push && !pop) level<=level+1'b1;
    if (pop && !push) level<=level-1'b1;
  end
end
endmodule
