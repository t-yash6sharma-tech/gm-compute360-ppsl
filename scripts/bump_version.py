#!/usr/bin/env python3
"""Bump VERSION file and update pyproject.toml + CHANGELOG.md.

Usage: python3 scripts/bump_version.py [patch|minor|major]
"""
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent.parent


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def write(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def bump(version: str, part: str) -> str:
    major, minor, patch = (int(x) for x in version.strip().split("."))
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def main() -> None:
    part = sys.argv[1] if len(sys.argv) > 1 else "patch"
    if part not in ("major", "minor", "patch"):
        print(f"ERROR: unknown bump type '{part}'. Use major, minor, or patch.")
        sys.exit(1)

    version_file = ROOT / "VERSION"
    current = version_file.read_text(encoding="utf-8").strip()
    new = bump(current, part)
    today = date.today().isoformat()

    # Update VERSION
    write(version_file, f"{new}\n")

    # Update pyproject.toml
    toml_path = ROOT / "pyproject.toml"
    toml = read(toml_path)
    toml = re.sub(r'^version = "[^"]+"', f'version = "{new}"', toml, count=1, flags=re.MULTILINE)
    write(toml_path, toml)

    # Update CHANGELOG.md — move [unreleased] items under the new version heading
    changelog_path = ROOT / "CHANGELOG.md"
    changelog = read(changelog_path)
    new_heading = f"## [{new}] - {today}"
    changelog = changelog.replace("## [unreleased]", f"## [unreleased]\n\n{new_heading}", 1)
    write(changelog_path, changelog)

    print(f"Bumped {current} → {new}")


if __name__ == "__main__":
    main()
