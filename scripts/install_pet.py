#!/usr/bin/env python3
"""Install or verify the bundled Zhengyin Codex pet."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any


SKILL_DIR = Path(__file__).resolve().parents[1]
ASSET_DIR = SKILL_DIR / "assets" / "pet"
ASSET_MANIFEST = ASSET_DIR / "asset-manifest.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as source:
        value = json.load(source)
    if not isinstance(value, dict):
        raise ValueError(f"expected a JSON object in {path}")
    return value


def validate_assets() -> tuple[dict[str, Any], dict[str, Any]]:
    manifest = load_json(ASSET_MANIFEST)
    pet_path = ASSET_DIR / "pet.json"
    sprite_path = ASSET_DIR / "spritesheet.webp"

    for path in (pet_path, sprite_path):
        if not path.is_file():
            raise FileNotFoundError(f"missing bundled asset: {path}")

    pet = load_json(pet_path)
    expected = manifest.get("files", {})
    for filename, path in (("pet.json", pet_path), ("spritesheet.webp", sprite_path)):
        expected_hash = expected.get(filename, {}).get("sha256")
        actual_hash = sha256(path)
        if not expected_hash or actual_hash != expected_hash:
            raise ValueError(
                f"bundled asset hash mismatch for {filename}: "
                f"expected {expected_hash!r}, got {actual_hash}"
            )

    if pet.get("id") != "zhengyin":
        raise ValueError("bundled pet.json must use id 'zhengyin'")
    if pet.get("spriteVersionNumber") != 2:
        raise ValueError("bundled pet.json must use spriteVersionNumber 2")
    if pet.get("spritesheetPath") != "spritesheet.webp":
        raise ValueError("bundled pet.json must point to spritesheet.webp")

    return manifest, pet


def resolve_codex_home(value: str | None) -> Path:
    if value:
        return Path(value).expanduser().resolve()
    configured = os.environ.get("CODEX_HOME")
    if configured:
        return Path(configured).expanduser().resolve()
    return Path.home() / ".codex"


def installed_state(target_dir: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    expected = manifest["files"]
    result: dict[str, Any] = {
        "installed": False,
        "matches": False,
        "target_dir": str(target_dir),
        "files": {},
    }

    matches = True
    for filename in ("pet.json", "spritesheet.webp"):
        path = target_dir / filename
        exists = path.is_file()
        actual_hash = sha256(path) if exists else None
        expected_hash = expected[filename]["sha256"]
        file_matches = exists and actual_hash == expected_hash
        result["files"][filename] = {
            "path": str(path),
            "exists": exists,
            "sha256": actual_hash,
            "expected_sha256": expected_hash,
            "matches": file_matches,
        }
        matches = matches and file_matches

    result["installed"] = all(
        entry["exists"] for entry in result["files"].values()
    )
    result["matches"] = matches
    return result


def atomic_copy(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    file_descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{destination.name}.", dir=destination.parent
    )
    os.close(file_descriptor)
    temporary_path = Path(temporary_name)
    try:
        shutil.copyfile(source, temporary_path)
        os.replace(temporary_path, destination)
    finally:
        temporary_path.unlink(missing_ok=True)


def print_result(value: dict[str, Any]) -> None:
    print(json.dumps(value, ensure_ascii=False, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install or verify the bundled Zhengyin Codex pet."
    )
    parser.add_argument(
        "--codex-home",
        help="Codex data directory. Defaults to CODEX_HOME or ~/.codex.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify the installed package without changing files.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Replace an existing different Zhengyin package.",
    )
    args = parser.parse_args()

    try:
        manifest, _ = validate_assets()
        codex_home = resolve_codex_home(args.codex_home)
        target_dir = codex_home / "pets" / manifest["pet_id"]
        state = installed_state(target_dir, manifest)

        if args.check:
            print_result({"ok": state["matches"], "mode": "check", **state})
            return 0 if state["matches"] else 1

        if state["installed"] and not state["matches"] and not args.force:
            print_result(
                {
                    "ok": False,
                    "mode": "install",
                    "error": "existing Zhengyin package differs; rerun with --force only after user approval",
                    **state,
                }
            )
            return 2

        if not state["matches"]:
            target_dir.mkdir(parents=True, exist_ok=True)
            atomic_copy(ASSET_DIR / "spritesheet.webp", target_dir / "spritesheet.webp")
            atomic_copy(ASSET_DIR / "pet.json", target_dir / "pet.json")

        final_state = installed_state(target_dir, manifest)
        print_result(
            {
                "ok": final_state["matches"],
                "mode": "install",
                "changed": not state["matches"],
                **final_state,
            }
        )
        return 0 if final_state["matches"] else 1
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print_result({"ok": False, "error": str(error)})
        return 1


if __name__ == "__main__":
    sys.exit(main())
