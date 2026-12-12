module oracle(input logic [3:0] req, output logic [3:0] grant);
assign grant = req[0]?1:req[1]?2:req[2]?4:req[3]?8:0;
endmodule
