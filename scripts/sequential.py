from fixtures import design


def clocked(
    name,
    inp,
    out,
    desc,
    rtl,
    gold,
    mutation,
    simultaneous="Reset dominates all other inputs.",
    **kw,
):
    design(
        name,
        inp,
        out,
        desc,
        rtl,
        gold,
        mutation,
        seq=True,
        simultaneous=simultaneous,
        **kw,
    )


clocked(
    "updown",
    {"up": 1, "en": 1},
    {"count": 4},
    "Reset to zero. When enabled increment if up, otherwise decrement, modulo 16. Hold when disabled.",
    """always_ff @(posedge clk)
 if (rst) count <= 0;
 else if (en) count <= up ? count+4'd1 : count-4'd1;""",
    """always @(posedge clk)
 count <= rst ? 0 : count + (!en ? 0 : up ? 1 : 15);""",
    ("if (en)", "if (!en)"),
)

clocked(
    "lfsr",
    {"en": 1},
    {"state": 4},
    "Seed 0001 on reset. Shift left on enable inserting XOR of old bits 3 and 2 at bit zero. Hold otherwise.",
    """always_ff @(posedge clk)
 if (rst) state <= 1;
 else if (en) state <= {state[2:0],state[3]^state[2]};""",
    """always @(posedge clk)
 if(rst) state <= 1;
 else if(en) state <= (state<<1) | (^(state & 4'b1100));""",
    ("state[3]^state[2]", "state[3]^state[1]"),
)

clocked(
    "sequence_detector",
    {"din": 1},
    {"hit": 1},
    "Assert hit after sampling 101, allowing overlaps. Reset clears hit and prior history.",
    """logic [1:0] phase;
always_ff @(posedge clk)
 if (rst) begin phase <= 0; hit <= 0; end
 else begin
   hit <= (phase==2 && din);
   if (din) phase <= 1;
   else phase <= phase==1 ? 2 : 0;
 end""",
    """reg [1:0] history;
always @(posedge clk)
 if(rst) begin history<=0; hit<=0; end
 else begin
   hit <= {history,din} == 3'b101;
   history <= {history[0],din};
 end""",
    ("phase==2", "phase==1"),
)

clocked(
    "timer",
    {"load": 1, "preset": 4},
    {"remaining": 4, "expired": 1},
    "Reset clears timer. Load preset, otherwise decrement nonzero remaining. expired indicates zero including after reset.",
    """always_ff @(posedge clk)
 if (rst) remaining <= 0;
 else if (load) remaining <= preset;
 else if (remaining != 0) remaining <= remaining-4'd1;
assign expired = remaining==0;""",
    """always @(posedge clk) remaining <= rst ? 0 : load ? preset : remaining - (remaining>0);
assign expired = ~|remaining;""",
    ("remaining != 0", "remaining == 0"),
    "Reset, then load, then count, in that priority.",
)

clocked(
    "pwm",
    {"duty": 3},
    {"pwm_out": 1, "phase": 3},
    "Modulo-eight phase starts at zero. Register whether old phase is below duty, then increment phase. Reset clears both.",
    """always_ff @(posedge clk) begin
 phase <= rst ? 0 : phase+3'd1;
 pwm_out <= !rst && phase < duty;
end""",
    """always @(posedge clk)
 if(rst) begin phase<=0; pwm_out<=0; end
 else begin phase<=(phase+1)%8; pwm_out<=duty>phase; end""",
    ("phase < duty", "phase <= duty"),
)

design(
    "fixed",
    {"req": 4},
    {"grant": 4},
    "One-hot grant for lowest asserted bit, otherwise zero.",
    "assign grant = req & (~req+4'd1);",
    "assign grant = req[0]?1:req[1]?2:req[2]?4:req[3]?8:0;",
    ("~req+4'd1", "~req+4'd2"),
)

clocked(
    "round_robin",
    {"req": 2},
    {"grant": 2},
    "Registered one-hot two-client grant. Reset clears grant and favors client zero. Prefer the opposite of the last winner on ties. Idle grants zero and preserves priority.",
    """logic prefer_one;
always_ff @(posedge clk)
 if (rst) begin prefer_one<=0; grant<=0; end
 else if(req[0] && (!prefer_one || !req[1])) begin grant<=1; prefer_one<=1; end
 else if(req[1]) begin grant<=2; prefer_one<=0; end
 else grant<=0;""",
    """reg last;
always @(posedge clk)
 if(rst) begin last<=1; grant<=0; end
 else case(req)
  0: grant<=0;
  1: begin last<=0; grant<=1; end
  2: begin last<=1; grant<=2; end
  3: begin last<=~last; grant<=last?1:2; end
 endcase""",
    ("!prefer_one", "prefer_one"),
)

clocked(
    "elastic",
    {"vin": 1, "din": 4, "ready": 1},
    {"accept": 1, "valid": 1, "dout": 4},
    "One-entry ready-valid register. Reset empties and clears data. accept if empty or consumer ready. Store input on accept and vin, zero invalid data. Hold under stall.",
    """assign accept = !valid || ready;
always_ff @(posedge clk)
 if (rst) begin valid<=0; dout<=0; end
 else if(accept) begin valid<=vin; dout<=vin?din:0; end""",
    """assign accept = ~(valid & ~ready);
always @(posedge clk)
 if (rst) {valid,dout}<=0;
 else if (!(valid && !ready)) {valid,dout}<=vin?{1'b1,din}:0;""",
    ("!valid || ready", "!valid && ready"),
    "Reset flushes. Consume and replace in the same cycle when ready.",
)

clocked(
    "regfile",
    {"we": 1, "wa": 1, "ra": 1, "din": 4},
    {"dout": 4},
    "Two 4-bit words, synchronous read returns old data. Reset clears both words and output. Write only if we.",
    """logic [3:0] words [0:1];
always_ff @(posedge clk)
 if (rst) begin words[0]<=0; words[1]<=0; dout<=0; end
 else begin
  if (we) words[wa]<=din;
  dout<=words[ra];
 end""",
    """reg [3:0] lo,hi;
always @(posedge clk) begin
 lo<=rst?0:(we&&!wa)?din:lo;
 hi<=rst?0:(we&&wa)?din:hi;
 dout<=rst?0:ra?hi:lo;
end""",
    ("words[ra]", "words[~ra]"),
    "Reset wins. Read before write on same address.",
)
