"""Unified diff generation."""

from __future__ import annotations

import difflib
from pathlib import Path


def unified_diff(
    path: str,
    old_text: str,
    new_text: str,
    *,
    old_label: str = "a",
    new_label: str = "b",
) -> str:
    lines = difflib.unified_diff(
        old_text.splitlines(keepends=True),
        new_text.splitlines(keepends=True),
        fromfile=f"{old_label}/{path}",
        tofile=f"{new_label}/{path}",
        lineterm="",
    )
    return "".join(line if line.endswith("\n") else line + "\n" for line in lines)


def diff_file_maps(
    old_files: dict[str, bytes],
    new_files: dict[str, bytes],
    *,
    old_label: str = "a",
    new_label: str = "b",
) -> str:
    all_paths = sorted(set(old_files) | set(new_files))
    chunks: list[str] = []
    for path in all_paths:
        old_bytes = old_files.get(path, b"")
        new_bytes = new_files.get(path, b"")
        if old_bytes == new_bytes:
            continue
        old_text = old_bytes.decode("utf-8", errors="replace")
        new_text = new_bytes.decode("utf-8", errors="replace")
        chunk = unified_diff(path, old_text, new_text, old_label=old_label, new_label=new_label)
        if chunk:
            chunks.append(chunk)
    return "".join(chunks)


def read_working_tree(repo_root: Path, paths: set[str]) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for rel_path in paths:
        path = repo_root / rel_path
        if path.is_file():
            files[rel_path] = path.read_bytes()
        else:
            files[rel_path] = b""
    return files
