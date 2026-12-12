module priority_encoder(input logic [3:0] req, output logic valid, output logic [1:0] idx);
assign valid = |req;
assign idx = req[3] ? 3 : req[2] ? 2 : req[1] ? 1 : 0;
endmodule
