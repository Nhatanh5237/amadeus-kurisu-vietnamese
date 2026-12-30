#!/usr/bin/env python3
"""Zero-dependency Release Packager for Amadeus Kurisu — Steins;Gate 0 (v7.4.0).

Builds clean distributable .tar.gz and .zip archives plus SHA256SUMS.txt
inside .data/release/ ready for GitHub Releases without including .git or .data.

Usage:
  python3 scripts/package_release.py
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import sys
import tarfile
import zipfile

REPO = pathlib.Path(__file__).resolve().parent.parent
OUT_DIR = REPO / ".data" / "release"

INCLUDE_ITEMS = [
    "plugin.json",
    "mcp_config.json",
    "hooks.json",
    "install.sh",
    "install.ps1",
    "uninstall.sh",
    "uninstall.ps1",
    "README.md",
    "README.en.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "NOTICE.md",
    "LICENSE",
    "LICENSE-CONTENT",
    "assets",
    "bin",
    "hooks",
    "skills",
    "themes",
]


def collect_files() -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for rel in INCLUDE_ITEMS:
        p = REPO / rel
        if p.is_file():
            files.append(p)
        elif p.is_dir():
            for child in sorted(p.rglob("*")):
                if child.is_file() and child.name != ".DS_Store" and "__pycache__" not in child.parts:
                    files.append(child)
    return files


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    ver = json.loads((REPO / "plugin.json").read_text(encoding="utf-8"))["version"]
    stem = f"amadeus-kurisu-v{ver}"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    files = collect_files()

    tar_path = OUT_DIR / f"{stem}.tar.gz"
    zip_path = OUT_DIR / f"{stem}.zip"

    with tarfile.open(tar_path, "w:gz") as tf:
        for fp in files:
            arcname = f"{stem}/{fp.relative_to(REPO).as_posix()}"
            tf.add(fp, arcname=arcname)

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fp in files:
            arcname = f"{stem}/{fp.relative_to(REPO).as_posix()}"
            zf.write(fp, arcname=arcname)

    checksums = [
        f"{sha256_file(tar_path)}  {tar_path.name}",
        f"{sha256_file(zip_path)}  {zip_path.name}",
    ]
    sums_path = OUT_DIR / "SHA256SUMS.txt"
    sums_path.write_text("\n".join(checksums) + "\n", encoding="utf-8")

    print(f"[PACKAGED] {tar_path.name} ({tar_path.stat().st_size / (1024 * 1024):.2f} MiB)")
    print(f"[PACKAGED] {zip_path.name} ({zip_path.stat().st_size / (1024 * 1024):.2f} MiB)")
    print(f"[PACKAGED] {sums_path.name} ({len(files)} files bundled)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
