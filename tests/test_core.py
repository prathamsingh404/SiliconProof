from pathlib import Path

import pytest

from siliconproof.core import Contract, approved, register, source

SPEC = Path("examples/counter/spec.json")


def test_contract(tmp_path):
    c, _ = approved(SPEC)
    rtl = SPEC.with_name("reference.sv").read_text()
    item = register(tmp_path, c, rtl)
    assert item.contract_hash == c.digest
    with pytest.raises(FileExistsError):
        register(tmp_path, c, rtl)
    for change in (
        {"reset": None},
        {"parameters": {"N": 0}},
        {"properties": {}},
        {"approval": "maybe"},
    ):
        with pytest.raises(ValueError):
            Contract.model_validate(c.model_dump() | change)
    assert Contract.model_validate(c.model_dump() | {"revision": 2}).digest != c.digest


@pytest.mark.parametrize(
    "bad",
    [
        '$display("PASS");',
        "initial x=0;",
        chr(96) + 'include "abc"',
        "assume(0);",
        "(* blackbox *)",
        "endmodule module fake;",
    ],
)
def test_untrusted(bad):
    with pytest.raises(ValueError):
        source("module counter; " + bad + " endmodule", "counter")
