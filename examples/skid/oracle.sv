module oracle(input logic clk, input logic rst, input logic vin, input logic [1:0] din, input logic ready, output logic accept, output logic valid, output logic [1:0] dout, output logic [1:0] level);
reg [3:0] data;
assign accept = level != 2;
assign valid = level>0;
assign dout = level==0 ? 0 : data[1:0];
always @(posedge clk)
  if (rst) begin data<=0; level<=0; end
  else case ({vin && level<2, ready && level>0})
    2'b01: begin data<=data>>2; level<=level-1; end
    2'b10: begin data[2*level+:2]<=din; level<=level+1; end
    2'b11: begin
      data<=data>>2;
      data[2*(level-1)+:2]<=din;
    end
    default: ;
  endcase
endmodule
