module popcount(input logic [3:0] bits, output logic [2:0] count);
assign count = {2'b0,bits[0]} + {2'b0,bits[1]} + {2'b0,bits[2]} + {2'b0,bits[3]};
endmodule
