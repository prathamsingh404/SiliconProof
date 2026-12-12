module counter (
    input  logic        clk,
    input  logic        rst,
    input  logic        en,
    output logic [2:0]  count
);

    always_ff @(posedge clk) begin
        if (rst) begin
            count <= 3'b000;
        end else if (en) begin
            count <= count + 1;
        end
    end

endmodule
