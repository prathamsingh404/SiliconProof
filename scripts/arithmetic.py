from fixtures import design

design(
    "priority_encoder",
    {"req": 4},
    {"valid": 1, "idx": 2},
    "Highest asserted bit index, zero and invalid for empty input.",
    """assign valid = |req;
assign idx = req[3] ? 3 : req[2] ? 2 : req[1] ? 1 : 0;""",
    """assign valid = req != 0;
assign idx = {req[3]|req[2], req[3]|(req[1]&~req[2])};""",
    ("req[3] ? 3", "req[3] ? 2"),
)

design(
    "popcount",
    {"bits": 4},
    {"count": 3},
    "Number of asserted input bits, zero to four.",
    """assign count = {2'b0,bits[0]} + {2'b0,bits[1]} + {2'b0,bits[2]} + {2'b0,bits[3]};""",
    """integer i;
always @* begin
  count=0;
  for(i=0;i<4;i=i+1) if(bits[i]) count=count+1;
end""",
    ("bits[3]", "bits[2]"),
)

design(
    "comparator",
    {"a": 1, "b": 1},
    {"lt": 1, "eq": 1},
    "Unsigned less-than and equality. WIDTH=1.",
    """assign lt = a < b;
assign eq = a == b;""",
    """assign lt = ~a & b;
assign eq = ~(a ^ b);""",
    ("a < b", "a > b"),
    params={"WIDTH": 1},
)
design(
    "shifter",
    {"a": 4, "n": 2},
    {"y": 4},
    "Logical left shift by n. Drop high bits and zero fill.",
    """wire [3:0] t = n[0] ? {a[2:0],1'b0} : a;
assign y = n[1] ? {t[1:0],2'b0} : t;""",
    "assign y = a << n;",
    ("a[2:0]", "a[3:1]"),
)
ab = {"a": 4, "b": 4}
add = {"a": 4, "b": 4, "cin": 1}
design(
    "ripple",
    add,
    {"sum": 5},
    "Unsigned exact sum including carry input.",
    """wire [4:0] c;
assign c[0] = cin;
for (genvar i=0; i<4; i=i+1) begin : ripple_bit
  assign sum[i] = a[i] ^ b[i] ^ c[i];
  assign c[i+1] = (a[i]&b[i]) | (c[i]&(a[i]^b[i]));
end
assign sum[4] = c[4];""",
    "assign sum = a + b + cin;",
    ("c[0] = cin", "c[0] = ~cin"),
)
design(
    "lookahead",
    add,
    {"sum": 5},
    "Unsigned exact sum including carry input with parallel carries.",
    """wire [3:0] p = a ^ b;
wire [3:0] g = a & b;
wire c1 = g[0] | (p[0]&cin);
wire c2 = g[1] | (p[1]&g[0]) | ((&p[1:0])&cin);
wire c3 = g[2] | (p[2]&g[1]) | ((&p[2:1])&g[0]) | ((&p[2:0])&cin);
wire c4 = g[3] | (p[3]&g[2]) | ((&p[3:2])&g[1]) | ((&p[3:1])&g[0]) | ((&p)&cin);
assign sum = {c4,p ^ {c3,c2,c1,cin}};""",
    "assign sum = a + b + cin;",
    ("g[3] |", "g[3] &"),
)
design(
    "saturating",
    ab,
    {"y": 4},
    "Unsigned add clamped at fifteen.",
    """wire [4:0] tmp = a + b;
assign y = tmp[4] ? 4'hf : tmp[3:0];""",
    "assign y = a > (15-b) ? 15 : a+b;",
    ("4'hf", "4'he"),
    boundary="Clamp overflow to 15.",
)
design(
    "signed_unit",
    {"a": -4, "b": -4, "sub": 1},
    {"y": -5},
    "Exact signed two's complement a minus b when sub, otherwise a plus b.",
    """assign y = sub ? a-b : a+b;""",
    """wire [4:0] x = {a[3],a};
wire [4:0] z = {b[3],b};
assign y = x + (sub ? (~z+5'd1) : z);""",
    ("a-b", "b-a"),
)
design(
    "multiply",
    ab,
    {"product": 8},
    "Register the unsigned product every edge. Reset clears product.",
    """always_ff @(posedge clk)
  product <= rst ? 8'd0 : a*b;""",
    """integer i;
reg [7:0] total;
always @* begin
 total=0;
 for(i=0;i<4;i=i+1) if(b[i]) total=total+(a<<i);
end
always @(posedge clk) product <= rst ? 0 : total;""",
    ("a*b", "{4'b0,a}+{4'b0,b}"),
    seq=True,
    simultaneous="Reset dominates sampling.",
)
