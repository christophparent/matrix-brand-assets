#!/usr/bin/env python3
"""Validate the public asset repository without application build tooling."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def main() -> int:
    errors: list[str] = []
    readme = ROOT / "README.md"
    if not readme.is_file():
        errors.append("README.md is missing")
        text = ""
    else:
        text = readme.read_text(encoding="utf-8")

    assets = sorted(ROOT.glob("*.png"))
    if not assets:
        errors.append("no PNG assets found")
    for asset in assets:
        if asset.read_bytes()[:8] != PNG_SIGNATURE:
            errors.append(f"{asset.name} is not a valid PNG")
        if asset.name not in text:
            errors.append(f"{asset.name} is not referenced by README.md")

    for target in re.findall(r"!\[[^]]*\]\(([^)]+)\)", text):
        if "://" not in target and not (ROOT / target.split("#", 1)[0]).is_file():
            errors.append(f"README image target does not exist: {target}")

    if errors:
        print("Asset validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"Validated {len(assets)} PNG assets and README references.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
