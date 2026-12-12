from siliconproof.doctor import discover


def test_dependencies():
    data = discover()
    assert "sby" in data["required"] and "openroad" in data["optional"]
