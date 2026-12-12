"""Inert model responses. No tool calls or path choices are exposed to providers."""

import json
import os
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from urllib.parse import urlparse

import httpx
from pydantic import Field, model_validator

from .core import Contract, Name, Record, Text, dump, sha, source


class Generation(Record):
    module: Name
    source: str = Field(
        min_length=24,
        max_length=65536,
        description="The complete SystemVerilog code from module through endmodule. Never a filename.",
    )
    assumptions: list[Text]
    explanation: Text
    limitations: list[Text]

    @model_validator(mode="after")
    def check_source(self):
        source(self.source, self.module)
        return self


class Repair(Record):
    interpretation: Text
    locations: list[int]
    change: Text
    expected: Text
    uncertainty: Text
    source: str
    find: str
    replace: str


class Request(Record):
    prompt: str
    output_schema: dict


class Response(Record):
    content: str
    raw: dict
    metadata: dict


class Provider(Protocol):
    def generate(self, request: Request, timeout: float) -> Response: ...


@dataclass
class Replay:
    path: Path

    def generate(self, request: Request, timeout: float) -> Response:
        data = json.loads(self.path.read_text())
        return Response(
            content=data.get("content") or json.dumps(data),
            raw=data,
            metadata={"provider": "replay", "record": sha(self.path.read_bytes())},
        )


@dataclass
class Local:
    model: str
    endpoint: str = "http://127.0.0.1:11434/api/chat"
    tokens: int = 1024
    seed: int = 42

    def generate(self, request: Request, timeout: float) -> Response:
        url = urlparse(self.endpoint)
        if (
            url.hostname not in ("localhost", "127.0.0.1", "::1")
            or url.scheme not in ("http", "https")
            or url.username
            or url.query
            or not 1 <= self.tokens <= 8192
        ):
            raise ValueError("expected a local endpoint and bounded output")
        body = dict(
            model=self.model,
            stream=False,
            messages=[dict(role="user", content=request.prompt)],
        )
        ollama = url.path == "/api/chat"
        options = dict(temperature=0, seed=self.seed, top_p=1.0)
        if ollama:
            body.update(
                format=request.output_schema,
                think=False,
                options=options | dict(num_predict=self.tokens, num_ctx=4096),
            )
        else:
            body.update(
                **options,
                max_tokens=self.tokens,
                response_format={"type": "json_object"},
            )
        start = time.monotonic()
        with httpx.stream(
            "POST", self.endpoint, json=body, timeout=timeout, trust_env=False
        ) as resp:
            resp.raise_for_status()
            buf = bytearray()
            for chunk in resp.iter_bytes():
                buf.extend(chunk)
                if len(buf) > 1048576 or time.monotonic() - start > timeout:
                    raise ValueError("provider budget exceeded")
        raw = json.loads(buf)
        content = (raw["message"] if ollama else raw["choices"][0]["message"])[
            "content"
        ]
        return Response(
            content=content,
            raw=raw,
            metadata=dict(
                provider="ollama" if ollama else "compatible",
                model=self.model,
                options=body.get("options", options),
                tokens=raw.get("usage")
                or [raw.get("prompt_eval_count"), raw.get("eval_count")],
                seconds=time.monotonic() - start,
            ),
        )


RULES = """Return JSON only. One synthesizable SystemVerilog module, exact port widths and signedness. No attributes, directives, initial blocks, delays, system tasks, assertions or external modules. Use explicit width constants. Use always_ff @(posedge clk) with synchronous reset for clocked logic and continuous assignments or always_comb for combinational logic."""


def ask(
    d: Path,
    provider: Provider,
    prompt: str,
    kind: type[Record],
    timeout: float = 120,
    corrections: int = 1,
) -> Record:
    deadline = time.monotonic() + timeout
    for i in range(corrections + 1):
        job = d / f"call-{i}"
        job.mkdir(parents=True)
        request = Request(
            prompt=prompt + "\nJSON schema: " + json.dumps(kind.model_json_schema()),
            output_schema=kind.model_json_schema(),
        )
        dump(
            job / "request.json",
            request.model_dump() | {"prompt_hash": sha(request.prompt)},
        )
        if time.monotonic() >= deadline:
            raise TimeoutError("provider deadline")
        try:
            response = provider.generate(request, deadline - time.monotonic())
            dump(job / "response.json", response.model_dump())
            content = response.content.strip()
            fence = re.fullmatch(r"\x60{3}(?:json)?\s*(.*?)\s*\x60{3}", content, re.S)
            return kind.model_validate_json(fence[1] if fence else content)
        except (KeyError, IndexError, ValueError, httpx.HTTPError, OSError) as exc:
            dump(job / "error.json", {"type": type(exc).__name__})
            if i == corrections:
                raise ValueError("invalid response or provider failure") from exc
            prompt += "\nYour previous output was invalid. Return one JSON object conforming to the schema."
    raise ValueError("invalid correction budget")


def generate(d: Path, c: Contract, provider: Provider) -> str:
    if c.approval != "approved":
        raise ValueError("unapproved contract")
    result = ask(
        d,
        provider,
        f"Generate RTL. In the source string write the full code, starting with module {c.module} and ending with endmodule. Never output a file path. "
        + (
            RULES
            if c.clock
            else "This design is purely combinational. Use only the ports in the contract. No clock or reset. Use continuous assignments or always_comb."
        )
        + "\n"
        + c.model_dump_json(),
        Generation,
    )
    if result.module != c.module:
        raise ValueError("wrong module")
    return source(result.source, c.module)


def propose(d: Path, description: str, provider: Provider) -> Contract:
    result = ask(
        d,
        provider,
        "Interpret this specification. Mark ambiguities explicitly in boundaries and simultaneous. Use review and 64 zeros for oracle_sha256. "
        + description,
        Contract,
    )
    return result.model_copy(update={"approval": "review", "oracle_sha256": "0" * 64})


def local() -> Local:
    return Local(os.environ["SP_MODEL"], os.getenv("SP_ENDPOINT", Local.endpoint))
