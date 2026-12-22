import importlib.metadata
import os
import platform
import shutil
import subprocess
from functools import cache

TOOLS = {
    "iverilog": "-V",
    "vvp": "-V",
    "yosys": "-V",
    "verilator": "--version",
    "sby": "--version",
    "z3": "--version",
    "bwrap": "--version",
}
OPTIONAL = {
    "eqy": "--version",
    "boolector": "--version",
    "bitwuzla": "--version",
    "openroad": "-version",
    "librelane": "--version",
    "klayout": "-v",
}


@cache
def version(tool: str) -> str | None:
    binary = shutil.which(tool)
    if tool in TOOLS and tool != "bwrap" and os.getenv("SP_CAD"):
        binary = os.path.join(os.environ["SP_CAD"], "bin", tool)
    if not binary:
        return None
    try:
        p = subprocess.run(
            [binary, (TOOLS | OPTIONAL)[tool]],
            capture_output=True,
            text=True,
            timeout=6,
        )
        return (p.stdout or p.stderr).splitlines()[0] if not p.returncode else None
    except (OSError, IndexError, subprocess.TimeoutExpired):
        return None


def discover() -> dict:
    try:
        cocotb = importlib.metadata.version("cocotb")
    except importlib.metadata.PackageNotFoundError:
        cocotb = None
    return dict(
        configured=hasattr(os, "getuid")
        and os.getuid() != 0
        and all(
            os.path.isfile(os.path.join(os.getenv("SP_CAD", "/nonexistent"), "bin", k))
            for k in TOOLS
            if k != "bwrap"
        ),
        openroad_bindings=os.path.isfile(
            os.path.join(os.getenv("SP_ROAD", "/nonexistent"), "_openroadpy.so")
        ),
        python=platform.python_version(),
        os=platform.platform(),
        cpu_count=os.cpu_count(),
        ram_bytes=(
            os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
            if hasattr(os, "sysconf")
            else None
        ),
        required={k: version(k) for k in TOOLS},
        optional={k: version(k) for k in OPTIONAL} | {"cocotb": cocotb},
        model_endpoint_configured=bool(os.getenv("SP_ENDPOINT")),
    )
