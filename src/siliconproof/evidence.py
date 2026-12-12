import hashlib
import html
import json
import re
import subprocess
from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field

from .core import Candidate, Check, Record, approved, dump, now, sha
from .doctor import discover
from .pipeline import accepted

Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


class Manifest(Record):
    schema_version: Literal[1]
    run_id: str
    created: str
    revision: str | None
    profile: str
    status: str
    contract: Digest | None
    candidates: list[Digest]
    artifacts: dict[str, Digest]


def read(path: Path) -> dict:
    return json.loads(path.read_text())


def files(root: Path) -> dict[str, str]:
    artifacts = {}
    for f in sorted(root.rglob("*")):
        if f.is_symlink():
            raise ValueError("linked artifacts unsupported")
        if f.is_dir() or f == root / "manifest.json":
            continue
        if not f.is_file():
            raise ValueError("unexpected artifact type")
        with f.open("rb") as src:
            artifacts[f.relative_to(root).as_posix()] = hashlib.file_digest(
                src, "sha256"
            ).hexdigest()
    return artifacts


def revision() -> str | None:
    try:
        result = subprocess.run(
            ["git", "-c", f"safe.directory={Path.cwd()}", "rev-parse", "HEAD"],
            text=True,
            capture_output=True,
            timeout=3,
        )
        return result.stdout.strip() if result.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def render(root: Path, report: dict) -> str:
    esc = html.escape

    def block(obj):
        return (
            "<pre>"
            + esc(obj if isinstance(obj, str) else json.dumps(obj, indent=2))
            + "</pre>"
        )

    title = esc(report["action"] + " / " + report["status"])
    parts = [
        """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>SiliconProof evidence</title><style>
body{max-width:1050px;margin:auto;padding:2rem;color:#162f40;font:16px/1.5 system-ui}
h1{border-bottom:3px solid #167b70} h2{margin-top:2em}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid #cad6df;padding:.45em;text-align:left}
pre{padding:1rem;background:#f2f6f8;white-space:pre-wrap;overflow-wrap:anywhere}
summary{cursor:pointer;color:#146254}code{overflow-wrap:anywhere}
</style><main><b>SiliconProof · Run evidence</b>""",
        f"<h1>{title}</h1>",
    ]
    parts.append(
        "<p>Scope is limited to recorded configurations and assumptions. A bounded pass applies only to the specified depth.</p>"
    )
    if (root / "spec.json").exists():
        spec = read(root / "spec.json")
        parts.append(
            "<h2>"
            + esc(spec["description"])
            + "</h2><details><summary>Contract, assumptions and obligations</summary>"
            + block(spec)
            + "</details>"
        )
    for f in sorted(root.rglob("candidate.json"), key=lambda p: read(p)["created"]):
        d = f.parent
        item = read(f)
        parts.append(
            "<h2>" + esc(item["method"]) + " · " + esc(item["id"][:12]) + "</h2>"
        )
        parts.append(
            "<details><summary>Lineage and source</summary>"
            + block(item)
            + block((d / "design.sv").read_text())
            + "</details>"
        )
        if (d / "checks.json").exists():
            checks = read(d / "checks.json")["checks"]
            if (d / "implementation.json").exists():
                checks.extend(
                    x for x in read(d / "implementation.json") if x not in checks
                )
            parts.append(
                "<table><tr><th>Stage</th><th>Result</th><th>Evidence</th></tr>"
            )
            for x in checks:
                parts.append(
                    "<tr><td>"
                    + esc(x["stage"])
                    + "</td><td>"
                    + esc(x["status"])
                    + "</td><td><details><summary>Details</summary>"
                    + block(x["details"])
                    + "</details></td></tr>"
                )
            parts.append("</table>")
        if (d / "trace.json").exists():
            t = read(d / "trace.json")
            parts.append(
                "<h3>Witness · " + esc(", ".join(t["properties"])) + "</h3><table>"
            )
            for row in t["summary"]:
                parts.append(
                    "<tr><th>Frame "
                    + str(int(row["cycle"]))
                    + "</th><td><code>"
                    + esc("  ".join(f"{k}={v}" for k, v in row.items() if k != "cycle"))
                    + "</code></td></tr>"
                )
            parts.append("</table>")
    for f in sorted(root.glob("attempt-*/patch.diff")):
        parts.append("<h3>" + esc(f.parent.name) + "</h3>" + block(f.read_text()))
    parts.append(
        "<h2>Decision and metrics</h2>"
        + block(report)
        + "<h2>Reproduction</h2>"
        + block(
            "siliconproof evidence verify RUN_DIR\nsiliconproof reproduce RUN_DIR\nSee manifest.json for individual artifact hashes."
        )
        + "</main></html>"
    )
    return "\n".join(parts)


def seal(root: Path, report: dict, profile: str) -> Manifest:
    dump(root / "environment.json", discover())
    dump(root / "report.json", report)
    (root / "report.html").write_text(render(root, report))
    contract = (
        approved(root / "spec.json")[0].digest
        if (root / "spec.json").exists()
        else None
    )
    m = Manifest(
        schema_version=1,
        run_id=root.name,
        created=now(),
        revision=revision(),
        profile=profile,
        status=report["status"],
        contract=contract,
        candidates=sorted(read(p)["id"] for p in root.rglob("candidate.json")),
        artifacts=files(root),
    )
    dump(root / "manifest.json", m.model_dump())
    return m


def verify(root: Path) -> Manifest:
    if (root / "manifest.json").is_symlink():
        raise ValueError("invalid manifest")
    m = Manifest.model_validate_json((root / "manifest.json").read_bytes())
    if m.artifacts != files(root):
        raise ValueError("missing, changed or unexpected artifacts")
    report = read(root / "report.json")
    if (
        report["status"] != m.status
        or read(root / "config.json")["profile"] != m.profile
    ):
        raise ValueError("report mismatch")
    contract = (
        approved(root / "spec.json")[0].digest
        if (root / "spec.json").exists()
        else None
    )
    if contract != m.contract:
        raise ValueError("contract mismatch")
    ids = []
    for p in root.rglob("candidate.json"):
        item = Candidate.model_validate_json(p.read_bytes())
        d = p.parent
        if (
            item.path != "design.sv"
            or d.name != item.id
            or sha((d / "design.sv").read_bytes()) != item.id
        ):
            raise ValueError("candidate mismatch")
        local_contract = contract
        if not contract and (d.parent / "spec.json").exists():
            local_contract = approved(d.parent / "spec.json")[0].digest
        if local_contract and item.contract_hash != local_contract:
            raise ValueError("stale candidate")
        ids.append(item.id)
        if item.parent and item.parent not in m.candidates:
            raise ValueError("missing parent")
        if (d / "checks.json").exists():
            result = read(d / "checks.json")
            checks = [Check.model_validate(x) for x in result["checks"]]
            if (
                result["contract"] != item.contract_hash
                or result["candidate"] != item.id
                or accepted(checks) != result["verified"]
            ):
                raise ValueError("verification mismatch")
            for check in checks:
                if not re.fullmatch("[a-z0-9_-]+", check.stage):
                    raise ValueError("bad stage")
                dut = d / check.stage / "design.sv"
                if (
                    check.status in {"PROVEN", "PASS", "BOUNDED_PASS"}
                    and check.stage not in {"interface"}
                    and not dut.is_file()
                ):
                    raise ValueError("missing successful stage input")
                if check.stage in {"bmc", "prove", "cover"} and check.status in {
                    "PROVEN",
                    "PASS",
                    "BOUNDED_PASS",
                }:
                    if not (dut.parent / "job/PASS").is_file() or (
                        dut.parent / "job/status"
                    ).read_text().split()[:1] != ["PASS"]:
                        raise ValueError("solver status mismatch")
                if dut.exists() and sha(dut.read_bytes()) != item.id:
                    raise ValueError("verification input mismatch")
    if m.status in {"VERIFIED", "EQUIVALENT", "IMPLEMENTED", "SYNTHESIZED"}:
        key = report.get("candidate", "")
        if key not in ids or not read(root / key / "checks.json")["verified"]:
            raise ValueError("unverified final candidate")
        if m.status != "VERIFIED":
            extra = read(root / key / "implementation.json")
            statuses = {x["stage"]: x["status"] for x in extra}
            required = (
                {"equivalence": "PROVEN"}
                if m.status == "EQUIVALENT"
                else {"synthesis": "PASS", "netlist_equivalence": "PROVEN"}
            )
            if m.status == "IMPLEMENTED":
                required["physical"] = "PASS"
            if not required.items() <= statuses.items():
                raise ValueError("incomplete implementation evidence")
    if sorted(ids) != m.candidates or (
        report.get("candidate") and report["candidate"] not in ids
    ):
        raise ValueError("candidate index mismatch")
    return m
