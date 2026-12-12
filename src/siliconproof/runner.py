"""Linux-only tool boundary. All command arguments come from adapters."""

import logging
import os
import platform
import re
import shutil
import signal
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

from .core import Record, dump, now
from .doctor import TOOLS, version

ROAD_DRIVER = """
from openroad import Tech,Design
tech=Tech()
tech.readLiberty('cells.lib')
tech.readLef('tech.tlef')
tech.readLef('cells.lef')
design=Design(tech)
for line in open('flow.tcl'):
    print(line.strip(),flush=True)
    if line.startswith('initialize_floorplan'):
        from openroad import odb
        f=design.getFloorplan()
        f.initFloorplan(odb.Rect(0,0,100000,100000),odb.Rect(5000,6000,95000,94000),f.findSite("unithd"))
        continue
    if line.startswith("make_tracks"):
        f.makeTracks()
        continue
    if design.evalTclString('catch {'+line+'} msg') != '0':
        raise RuntimeError(design.evalTclString('set msg'))
print('FLOW_COMPLETE')
"""


class ToolResult(Record):
    tool: str
    version: str | None
    argv: list[str]
    environment: str
    started: str
    finished: str
    duration: float
    code: int | None
    execution: str
    stdout: str
    stderr: str
    artifacts: list[str]
    diagnostics: list[str]
    timeout: float


def volume(path: Path) -> int:
    total = 0
    for f in path.rglob("*"):
        try:
            if not f.is_symlink() and f.is_file():
                total += f.stat().st_size
        except FileNotFoundError:
            # SQLite WAL files disappear as SBY closes a transaction.
            continue
    return total


@dataclass
class Runner:
    timeout: float = 45
    budget: float = 300
    max_mb: int = 256
    start: float = field(default_factory=time.monotonic)

    def __post_init__(self):
        if not (
            0 < self.timeout <= 3600
            and 0 < self.budget <= 86400
            and 1 <= self.max_mb <= 4096
        ):
            raise ValueError("invalid budget")

    def remaining(self) -> float:
        return self.budget - (time.monotonic() - self.start)

    def run(self, d: Path, argv: list[str]) -> ToolResult:
        tool = argv[0]
        logging.info("Running %s in %s", tool, d.name)
        road = argv == ["openroad", "flow.tcl"]
        if not road and (tool not in TOOLS or tool == "bwrap"):
            raise ValueError("unsupported tool")
        cad = Path(os.environ.get("SP_CAD", "/nonexistent")).resolve()
        begin = now()
        t = time.monotonic()
        limit = min(self.timeout, self.remaining())
        out, err = tool + ".stdout", tool + ".stderr"
        status = "BLOCKED"
        code = None
        cmd = [
            "prlimit",
            "--as=4294967296",
            "--nproc=128",
            "--fsize=67108864",
            "--core=0",
            shutil.which("bwrap") or "bwrap",
            "--unshare-all",
            "--die-with-parent",
            "--cap-drop",
            "ALL",
            "--ro-bind",
            "/usr/bin",
            "/usr/bin",
            "--ro-bind",
            "/usr/lib",
            "/usr/lib",
            "--ro-bind",
            "/usr/lib64",
            "/usr/lib64",
            "--symlink",
            "usr/bin",
            "bin",
            "--symlink",
            "usr/lib",
            "lib",
            "--symlink",
            "usr/lib64",
            "lib64",
            "--dev",
            "/dev",
            "--proc",
            "/proc",
            "--tmpfs",
            "/tmp",
            "--ro-bind",
            str(cad),
            "/cad",
            "--bind",
            str(d.resolve()),
            "/work",
            "--chdir",
            "/work",
            "--clearenv",
            "--setenv",
            "HOME",
            "/tmp",
            "--setenv",
            "PATH",
            "/cad/bin:/usr/bin:/bin",
            "--setenv",
            "OMP_NUM_THREADS",
            "2",
            "--setenv",
            "LANG",
            "C.UTF-8",
        ]
        for f in d.iterdir():
            if (
                f.suffix
                in (".sv", ".v", ".ys", ".sby", ".tcl", ".sdc", ".lib", ".lef", ".tlef")
                and f.is_file()
            ):
                cmd += ["--ro-bind", str(f.resolve()), "/work/" + f.name]
        if road:
            cmd += [
                "--ro-bind",
                str(Path(os.environ["SP_ROAD"]).resolve()),
                "/road",
                "--setenv",
                "PYTHONPATH",
                "/road",
                "--",
                "/usr/bin/python3",
                "-P",
                "-c",
                ROAD_DRIVER,
            ]
        else:
            cmd += ["--", *argv]
        with (d / out).open("wb") as stdout, (d / err).open("wb") as stderr:
            try:
                if limit <= 0:
                    status = "TIMEOUT"
                elif (
                    (not road and not (cad / "bin" / tool).is_file())
                    or not version("bwrap")
                    or os.getuid() == 0
                ):
                    stderr.write(b"Missing SP_CAD/tool, bwrap or non-root user")
                else:
                    process = subprocess.Popen(
                        cmd,
                        stdout=stdout,
                        stderr=stderr,
                        stdin=subprocess.DEVNULL,
                        start_new_session=True,
                        env={
                            "PATH": "/usr/bin:/bin:"
                            + str(Path(shutil.which("bwrap")).parent)
                        },
                    )
                    try:
                        while process.poll() is None:
                            if time.monotonic() - t > limit:
                                status = "TIMEOUT"
                                break
                            if volume(d) > self.max_mb * 1048576:
                                status = "LIMIT"
                                break
                            time.sleep(0.02)
                        else:
                            status = "EXITED"
                    finally:
                        if process.poll() is None:
                            try:
                                os.killpg(process.pid, signal.SIGKILL)
                            except ProcessLookupError:
                                pass
                        code = process.wait()
                    if volume(d) > self.max_mb * 1048576:
                        status = "LIMIT"
            except OSError as exc:
                stderr.write(str(exc).encode())
        lines = (d / err).read_bytes()[:16384].decode(errors="replace").splitlines()
        if any(line.startswith(("bwrap:", "prlimit:")) for line in lines):
            status = "BLOCKED"
        result = ToolResult(
            tool=tool,
            version="Python openroad 0.0.1" if road else version(tool),
            argv=argv,
            environment=platform.release() + "/bwrap",
            started=begin,
            finished=now(),
            duration=time.monotonic() - t,
            code=code,
            execution=status,
            stdout=out,
            stderr=err,
            artifacts=sorted(
                str(p.relative_to(d)) for p in d.rglob("*") if p.is_file()
            ),
            diagnostics=[
                line
                for line in lines
                if re.search("warning|error|fatal|bwrap", line, re.IGNORECASE)
            ][:20],
            timeout=limit,
        )
        dump(d / (tool + ".json"), result.model_dump())
        return result


def outcome(r: ToolResult) -> str:
    if r.execution == "EXITED":
        return "PASS" if r.code == 0 else "TOOL_ERROR"
    return r.execution if r.execution in ("TIMEOUT", "BLOCKED") else "TOOL_ERROR"
