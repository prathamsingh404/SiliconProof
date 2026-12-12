module fixed(input logic [3:0] req, output logic [3:0] grant);
assign grant = req & (~req+4'd1);
endmodule
