import argparse
import json

from .doctor import discover


def main() -> int:
    p = argparse.ArgumentParser(prog="siliconproof")
    p.add_argument("action", choices=["doctor"])
    p.parse_args()
    data = discover()
    print(json.dumps(data, indent=2))
    return 0 if all(data["required"].values()) else 3


if __name__ == "__main__":
    raise SystemExit(main())
