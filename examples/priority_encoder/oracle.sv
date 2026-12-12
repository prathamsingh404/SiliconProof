module oracle(input logic [3:0] req, output logic valid, output logic [1:0] idx);
assign valid = req != 0;
assign idx = {req[3]|req[2], req[3]|(req[1]&~req[2])};
endmodule
