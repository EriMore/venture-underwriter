#!/usr/bin/env python3
"""Register this checkout in Codex's default personal marketplace."""

from __future__ import annotations

import argparse
import json
import shutil
import uuid
from datetime import datetime, timezone
from pathlib import Path


PLUGIN_NAME = "venture-underwriter"


def write_atomic(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(data, indent=2) + "\n").encode("utf-8")
    temporary = path.with_name(f".marketplace.{uuid.uuid4().hex}.tmp")
    try:
        temporary.write_bytes(payload)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def updated_marketplace(data: dict) -> dict:
    if data.get("name") != "personal":
        raise ValueError(f"Refusing to modify marketplace named {data.get('name')!r}; expected 'personal'.")
    data.setdefault("interface", {}).setdefault("displayName", "Personal")
    plugins = data.setdefault("plugins", [])
    entry = {
        "name": PLUGIN_NAME,
        "source": {"source": "local", "path": f"./plugins/{PLUGIN_NAME}"},
        "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
        "category": "Productivity",
    }
    existing = next((index for index, item in enumerate(plugins) if item.get("name") == PLUGIN_NAME), None)
    if existing is None:
        plugins.append(entry)
    else:
        plugins[existing] = entry
    return data


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--marketplace", type=Path, default=Path.home() / ".agents" / "plugins" / "marketplace.json")
    parser.add_argument("--plugin-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    marketplace = args.marketplace.expanduser().resolve()
    plugin_root = args.plugin_root.expanduser().resolve()
    expected_root = (Path.home() / "plugins" / PLUGIN_NAME).resolve()
    if plugin_root != expected_root:
        raise SystemExit(
            f"This personal-marketplace installer expects the checkout at {expected_root}; found {plugin_root}. "
            "Move or clone the repository there before registering it."
        )
    if marketplace.exists():
        data = json.loads(marketplace.read_text(encoding="utf-8"))
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        backup = marketplace.with_name(f"marketplace.{stamp}.bak.json")
        shutil.copy2(marketplace, backup)
        print(f"Backup: {backup}")
    else:
        data = {"name": "personal", "interface": {"displayName": "Personal"}, "plugins": []}
    try:
        data = updated_marketplace(data)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    write_atomic(marketplace, data)
    print(f"Registered {PLUGIN_NAME} in {marketplace}")
    print(f"Next: codex plugin add {PLUGIN_NAME}@personal")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
