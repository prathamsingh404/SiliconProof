module oracle(input logic clk, input logic rst, input logic en, output logic [2:0] count);
always @(posedge clk)
    if (rst) count <= 0;
    else count <= (count + {2'b00,en}) % 3'd5;
endmodule
