#!/usr/bin/env python3
"""Verify that Compile Startup Case and Venture Underwriter share one contract."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compile-root", type=Path, required=True)
    parser.add_argument("--venture-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    compile_schema = args.compile_root.resolve() / "skills" / "compile-startup-case" / "assets" / "startup-case.schema.json"
    venture_schema = args.venture_root.resolve() / "skills" / "underwrite-startup" / "assets" / "startup-case.schema.json"
    missing = [str(path) for path in (compile_schema, venture_schema) if not path.is_file()]
    if missing:
        raise SystemExit("Missing contract file(s): " + ", ".join(missing))
    compile_hash = digest(compile_schema)
    venture_hash = digest(venture_schema)
    print(f"compile={compile_hash}")
    print(f"venture={venture_hash}")
    if compile_hash != venture_hash:
        raise SystemExit("INCOMPATIBLE: startup-case schemas differ")
    print("COMPATIBLE: startup-case schemas are byte-identical")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
