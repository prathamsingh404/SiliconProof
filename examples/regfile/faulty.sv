module regfile(input logic clk, input logic rst, input logic we, input logic wa, input logic ra, input logic [3:0] din, output logic [3:0] dout);
logic [3:0] words [0:1];
always_ff @(posedge clk)
 if (rst) begin words[0]<=0; words[1]<=0; dout<=0; end
 else begin
  if (we) words[wa]<=din;
  dout<=words[~ra];
 end
endmodule
