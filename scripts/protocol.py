from sequential import clocked


def queue(name, depth):
    # Two-bit words keep the independent circular-vs-shift proof tractable.
    w = 1 if depth == 2 else 2
    clocked(
        name,
        {"vin": 1, "din": 2, "ready": 1},
        {"accept": 1, "valid": 1, "dout": 2, "level": 2},
        f"{depth}-entry registered ready-valid queue. level counts words. valid if nonempty. dout is oldest or zero. accept while not full. Reset flushes. Hold output under backpressure.",
        f"""logic [1:0] mem [0:{depth - 1}];
logic [{w - 1}:0] rd, wr;
assign valid = level != 0;
assign accept = level < 2'd{depth};
assign dout = valid ? mem[rd] : 2'b0;
wire push = vin && accept;
wire pop = ready && valid;
always_ff @(posedge clk) begin
  if (rst) begin rd<=0; wr<=0; level<=0; end
  else begin
    if (push) begin
      mem[wr]<=din;
      wr <= (wr=={w}'d{depth - 1}) ? 0 : wr+1'b1;
    end
    if (pop) rd <= (rd=={w}'d{depth - 1}) ? 0 : rd+1'b1;
    if (push && !pop) level<=level+1'b1;
    if (pop && !push) level<=level-1'b1;
  end
end""",
        f"""reg [{2 * depth - 1}:0] data;
assign accept = level != {depth};
assign valid = level>0;
assign dout = level==0 ? 0 : data[1:0];
always @(posedge clk)
  if (rst) begin data<=0; level<=0; end
  else case ({{vin && level<{depth}, ready && level>0}})
    2'b01: begin data<=data>>2; level<=level-1; end
    2'b10: begin data[2*level+:2]<=din; level<=level+1; end
    2'b11: begin
      data<=data>>2;
      data[2*(level-1)+:2]<=din;
    end
    default: ;
  endcase""",
        ("mem[wr]<=din", "mem[wr]<=~din")
        if depth == 2
        else ("level < 2'd3", "level < 2'd2"),
        "Reset dominates. Accept both when partially occupied. Full rejects input even during read. Empty rejects read even during write.",
        boundary="No bypass or overwrite. Transfers use pre-edge ready and valid.",
        cover="Reach full, stall, consume and exercise simultaneous transfers.",
    )


queue("skid", 2)
queue("fifo", 3)

clocked(
    "uart",
    {"start": 1, "payload": 8},
    {"tx": 1, "busy": 1},
    "8N1 transmitter, one bit per clock. Idle high. On start emit zero then 8 data bits LSB first then one stop bit. Busy spans all ten bits. Reset aborts to idle.",
    """logic [9:0] shift;
logic [3:0] left;
assign tx = shift[0];
assign busy = left!=0;
always_ff @(posedge clk)
 if (rst) begin left<=0; shift<='1; end
 else if (busy) begin
   shift<={1'b1,shift[9:1]};
   left<=left-1'b1;
 end else if (start) begin
   shift<={1'b1,payload,1'b0};
   left<=10;
 end""",
    """reg [7:0] saved;
reg [3:0] step;
assign busy = step>0;
assign tx = step==1 ? 0 : (step>=2 && step<=9) ? saved[step[2:0]-3'd2] : 1;
always @(posedge clk)
 if(rst) begin step<=0; saved<=0; end
 else if(step==0) begin
   if(start) begin saved<=payload; step<=1; end
 end else step<=step==10 ? 0 : step+1;""",
    ("left<=10", "left<=9"),
    "Ignore start throughout busy including stop. Reset dominates start.",
)
