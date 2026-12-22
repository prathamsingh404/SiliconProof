import hashlib
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Name = Annotated[str, Field(pattern=r"^[a-zA-Z_][a-zA-Z0-9_]{0,62}$")]
Text = Annotated[str, Field(min_length=1, max_length=4096)]
Status = Literal[
    "PASS",
    "FAIL",
    "PROVEN",
    "BOUNDED_PASS",
    "TIMEOUT",
    "UNKNOWN",
    "TOOL_ERROR",
    "BLOCKED",
    "UNSUPPORTED",
    "NOT_RUN",
    "REPLAY_UNSUPPORTED",
]


def now() -> str:
    return datetime.now(UTC).isoformat()


def sha(data: str | bytes) -> str:
    return hashlib.sha256(data.encode() if isinstance(data, str) else data).hexdigest()


def dump(path: Path, data) -> None:
    path.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class Port(Record):
    direction: Literal["input", "output"]
    width: int = Field(ge=1, le=64)
    signed: bool


class Contract(Record):
    schema_version: Literal[1]
    revision: int = Field(ge=1)
    reason: Text
    design_id: Name
    module: Name
    description: Text
    ports: dict[Name, Port]
    parameters: dict[Name, Annotated[int, Field(gt=0, lt=2**31)]]
    legal: dict[Name, list[int]]
    clock: Literal["posedge clk"] | None
    reset: Literal["sync active-high rst first edge"] | None
    latency: Literal[0, 1]
    initial: Text
    boundaries: Text
    simultaneous: Text
    assumptions: list[Text]
    forbidden: list[Text]
    requirements: dict[
        Annotated[str, Field(pattern=r"^[A-Za-z0-9_]+-REQ-[0-9]{3}$")], Text
    ]
    properties: dict[Name, list[str]]
    cover: Text
    period_ns: float | None = Field(gt=0, allow_inf_nan=False)
    approval: Literal["approved", "review"]
    oracle_sha256: str = Field(pattern="^[0-9a-f]{64}$")

    @model_validator(mode="after")
    def consistent(self):
        if (
            set(self.properties) != {"matches_oracle"}
            or not self.requirements
            or not all(self.properties.values())
            or set(sum(self.properties.values(), [])) != set(self.requirements)
        ):
            raise ValueError("unmapped requirement or property")
        if set(self.legal) != set(self.parameters) or any(
            v not in self.legal[k] or min(self.legal[k]) < 1
            for k, v in self.parameters.items()
        ):
            raise ValueError("illegal parameters")
        if not self.outputs or not self.inputs or len(self.ports) > 64:
            raise ValueError("invalid port set")
        if bool(self.reset) != bool(self.clock) or bool(self.clock) != bool(
            self.latency
        ):
            raise ValueError("unsupported timing")
        for key in ("clk", "rst"):
            if self.clock and self.ports.get(key) != Port(
                direction="input", width=1, signed=False
            ):
                raise ValueError("invalid control")
            if not self.clock and key in self.ports:
                raise ValueError("unexpected control")
        if any(
            k.startswith(("expected_", "sp_"))
            or k in {"dut", "ref_i", "wrapping", "matches_oracle"}
            for k in self.ports
        ):
            raise ValueError("port name collides with harness")
        if set(self.parameters) & set(self.ports):
            raise ValueError("port and parameter names overlap")
        if self.module in ("oracle", "tb", "formal", "gold"):
            raise ValueError("reserved module")
        return self

    @property
    def inputs(self):
        return [
            k for k, v in self.ports.items() if v.direction == "input" and k != "clk"
        ]

    @property
    def outputs(self):
        return [k for k, v in self.ports.items() if v.direction == "output"]

    @property
    def digest(self):
        return sha(json.dumps(self.model_dump(), sort_keys=True))


def approved(spec: Path) -> tuple[Contract, str]:
    c = Contract.model_validate_json(spec.read_bytes())
    oracle = spec.with_name("oracle.sv").read_text()
    if c.approval != "approved" or sha(oracle) != c.oracle_sha256:
        raise ValueError("contract needs review or oracle changed")
    return c, oracle


def source(text: str, top: str) -> str:
    text = text.replace("\r\n", "\n").strip() + "\n"
    if (
        not text.isascii()
        or len(text) > 65536
        or re.search(
            r'[$\x60"\\]|\(\*|translate_off|verilator|synopsys|pragma|\b(initial|force|release|bind|import|assert|assume|cover|restrict|specify|final|defparam|primitive|wait|fork|forever|class|program|interface)\b',
            text,
            re.IGNORECASE,
        )
    ):
        raise ValueError("unsupported source construct")
    stripped = re.sub(r"//[^\n]*|/\*.*?\*/", " ", text, flags=re.DOTALL).strip()
    if (
        not re.fullmatch(
            r"module\s+" + re.escape(top) + r"\b.*\bendmodule", stripped, re.DOTALL
        )
        or len(re.findall(r"\bmodule\b", stripped)) != 1
        or re.search(r"#(?!\s*\(\s*parameter)", stripped)
    ):
        raise ValueError("expected one synthesizable module without delays")
    return text


class Candidate(Record):
    id: str
    parent: str | None
    contract_hash: str
    design_id: str
    created: str
    iteration: int
    method: str
    metadata: dict
    path: str = "design.sv"


def register(
    root: Path,
    c: Contract,
    rtl: str,
    parent: str | None = None,
    method: str = "import",
    iteration: int = 0,
    **metadata,
) -> Candidate:
    rtl = source(rtl, c.module)
    item = Candidate(
        id=sha(rtl),
        parent=parent,
        contract_hash=c.digest,
        design_id=c.design_id,
        created=now(),
        iteration=iteration,
        method=method,
        metadata=metadata,
    )
    d = root / item.id
    d.mkdir(parents=True, exist_ok=False)
    (d / item.path).write_bytes(rtl.encode("utf-8"))
    dump(d / "candidate.json", item.model_dump())
    return item


class Check(Record):
    stage: str
    status: Status
    details: dict = Field(default_factory=dict)
