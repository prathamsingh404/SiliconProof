module counter(input logic clk, rst, en, output logic [2:0] count);
  always_ff @(posedge clk) begin
    if (rst) count <= 3'd0;
    else if (en) count <= (count == 3'd5) ? 3'd0 : count + 3'd1;
  end
endmodule
