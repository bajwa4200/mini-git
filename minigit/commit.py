"""Commit creation and history traversal."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from minigit import index, objects, refs


def tree_from_index(repo_root: Path, staged: dict[str, str]) -> str:
    entries = [{"path": path, "hash": blob_hash, "mode": "100644"} for path, blob_hash in staged.items()]
    return objects.write_tree(repo_root, entries)


def create_commit(repo_root: Path, message: str, *, author: str = "MiniGit User") -> str:
    staged = index.load_index(repo_root)
    if not staged:
        raise ValueError("Nothing to commit. Stage files with 'minigit add'.")

    parent = refs.resolve_head(repo_root)
    tree_hash = tree_from_index(repo_root, staged)
    timestamp = datetime.now(timezone.utc).isoformat()
    commit_hash = objects.write_commit_object(
        repo_root,
        tree=tree_hash,
        parent=parent,
        message=message,
        author=author,
        timestamp=timestamp,
    )

    branch = refs.current_branch(repo_root)
    if branch:
        refs.write_branch(repo_root, branch, commit_hash)
    else:
        refs.set_head_detached(repo_root, commit_hash)

    index.clear_index(repo_root)
    return commit_hash


def iter_log(repo_root: Path, start: str | None = None) -> list[dict]:
    commit_hash = start or refs.resolve_head(repo_root)
    history: list[dict] = []
    while commit_hash:
        commit = objects.read_commit(repo_root, commit_hash)
        history.append({"hash": commit_hash, **commit})
        commit_hash = commit.get("parent")
    return history


def tree_to_files(repo_root: Path, tree_hash: str) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for entry in objects.read_tree(repo_root, tree_hash):
        files[entry["path"]] = objects.read_blob(repo_root, entry["hash"])
    return files


def restore_tree(repo_root: Path, tree_hash: str) -> None:
    files = tree_to_files(repo_root, tree_hash)
    for path, content in files.items():
        target = repo_root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
