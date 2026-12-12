module round_robin(input logic clk, input logic rst, input logic [1:0] req, output logic [1:0] grant);
logic prefer_one;
always_ff @(posedge clk)
 if (rst) begin prefer_one<=0; grant<=0; end
 else if(req[0] && (!prefer_one || !req[1])) begin grant<=1; prefer_one<=1; end
 else if(req[1]) begin grant<=2; prefer_one<=0; end
 else grant<=0;
endmodule
