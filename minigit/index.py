"""Staging index for tracked files."""

from __future__ import annotations

import json
from pathlib import Path

INDEX_PATH = Path(".minigit") / "index"


def index_file(repo_root: Path) -> Path:
    return repo_root / INDEX_PATH


def load_index(repo_root: Path) -> dict[str, str]:
    path = index_file(repo_root)
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_index(repo_root: Path, index: dict[str, str]) -> None:
    path = index_file(repo_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(index, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def stage_file(repo_root: Path, rel_path: str, blob_hash: str) -> None:
    index = load_index(repo_root)
    index[rel_path.replace("\\", "/")] = blob_hash
    save_index(repo_root, index)


def remove_from_index(repo_root: Path, rel_path: str) -> None:
    index = load_index(repo_root)
    normalized = rel_path.replace("\\", "/")
    if normalized in index:
        del index[normalized]
        save_index(repo_root, index)


def clear_index(repo_root: Path) -> None:
    save_index(repo_root, {})
