from pathlib import Path

import pytest

from siliconproof.core import approved, dump, register
from siliconproof.evidence import seal, verify


def test_corruption(tmp_path):
    p = Path("examples/counter")
    c, g = approved(p / "spec.json")
    dump(tmp_path / "spec.json", c.model_dump())
    (tmp_path / "oracle.sv").write_text(g)
    dump(tmp_path / "config.json", {"profile": "development"})
    item = register(tmp_path, c, (p / "reference.sv").read_text())
    seal(
        tmp_path,
        dict(action="verify", status="INCOMPLETE", reason="<script>"),
        "development",
    )
    assert verify(tmp_path).contract == c.digest
    assert "<script>" not in (tmp_path / "report.html").read_text()
    (tmp_path / item.id / item.path).write_text("changed")
    with pytest.raises(ValueError):
        verify(tmp_path)


def test_discovery_without_posix_probes(monkeypatch):
    from siliconproof import doctor

    monkeypatch.delattr(doctor.os, "getuid", raising=False)
    monkeypatch.delattr(doctor.os, "sysconf", raising=False)
    monkeypatch.setattr(doctor, "version", lambda tool: None)
    info = doctor.discover()
    assert info["configured"] is False
    assert info["ram_bytes"] is None
