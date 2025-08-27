"""Content-addressed object storage using SHA256."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

OBJECT_TYPES = ("blob", "tree", "commit")


def serialize_object(obj_type: str, data: bytes) -> bytes:
    if obj_type not in OBJECT_TYPES:
        raise ValueError(f"Unknown object type: {obj_type}")
    header = f"{obj_type} {len(data)}\n".encode()
    return header + data


def hash_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def hash_object(obj_type: str, data: bytes | str) -> str:
    if isinstance(data, str):
        data = data.encode()
    return hash_bytes(serialize_object(obj_type, data))


def object_path(repo_root: Path, obj_hash: str) -> Path:
    return repo_root / ".minigit" / "objects" / obj_hash[:2] / obj_hash[2:]


def write_object(repo_root: Path, obj_type: str, data: bytes | str) -> str:
    if isinstance(data, str):
        data = data.encode()
    content = serialize_object(obj_type, data)
    obj_hash = hash_bytes(content)
    path = object_path(repo_root, obj_hash)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_bytes(content)
    return obj_hash


def read_object(repo_root: Path, obj_hash: str) -> tuple[str, bytes]:
    path = object_path(repo_root, obj_hash)
    if not path.exists():
        raise FileNotFoundError(f"Object not found: {obj_hash}")
    raw = path.read_bytes()
    header_end = raw.index(b"\n")
    header = raw[:header_end].decode()
    obj_type, size_str = header.split(" ", 1)
    data = raw[header_end + 1 :]
    if len(data) != int(size_str):
        raise ValueError(f"Corrupt object {obj_hash}: size mismatch")
    return obj_type, data


def read_json_object(repo_root: Path, obj_hash: str) -> tuple[str, Any]:
    obj_type, data = read_object(repo_root, obj_hash)
    return obj_type, json.loads(data.decode())


def write_blob(repo_root: Path, content: bytes | str) -> str:
    if isinstance(content, str):
        content = content.encode()
    return write_object(repo_root, "blob", content)


def read_blob(repo_root: Path, obj_hash: str) -> bytes:
    obj_type, data = read_object(repo_root, obj_hash)
    if obj_type != "blob":
        raise ValueError(f"Expected blob, got {obj_type}")
    return data


def write_tree(repo_root: Path, entries: list[dict[str, str]]) -> str:
    payload = json.dumps({"entries": sorted(entries, key=lambda e: e["path"])}, separators=(",", ":"))
    return write_object(repo_root, "tree", payload)


def read_tree(repo_root: Path, obj_hash: str) -> list[dict[str, str]]:
    obj_type, data = read_json_object(repo_root, obj_hash)
    if obj_type != "tree":
        raise ValueError(f"Expected tree, got {obj_type}")
    return data["entries"]


def write_commit_object(
    repo_root: Path,
    *,
    tree: str,
    parent: str | None,
    message: str,
    author: str,
    timestamp: str,
) -> str:
    payload = json.dumps(
        {
            "tree": tree,
            "parent": parent,
            "message": message,
            "author": author,
            "timestamp": timestamp,
        },
        separators=(",", ":"),
    )
    return write_object(repo_root, "commit", payload)


def read_commit(repo_root: Path, obj_hash: str) -> dict[str, Any]:
    obj_type, data = read_json_object(repo_root, obj_hash)
    if obj_type != "commit":
        raise ValueError(f"Expected commit, got {obj_type}")
    return data
