module updown(input logic clk, input logic rst, input logic up, input logic en, output logic [3:0] count);
always_ff @(posedge clk)
 if (rst) count <= 0;
 else if (!en) count <= up ? count+4'd1 : count-4'd1;
endmodule
