"""Tests for content-addressed object storage."""

from pathlib import Path

import pytest

from minigit import objects


def test_hash_object_is_deterministic() -> None:
    h1 = objects.hash_object("blob", b"hello")
    h2 = objects.hash_object("blob", b"hello")
    assert h1 == h2
    assert len(h1) == 64


def test_write_and_read_blob(tmp_path: Path) -> None:
    blob_hash = objects.write_blob(tmp_path, b"content")
    assert objects.read_blob(tmp_path, blob_hash) == b"content"


def test_write_and_read_tree(tmp_path: Path) -> None:
    entries = [{"path": "a.txt", "hash": "abc", "mode": "100644"}]
    tree_hash = objects.write_tree(tmp_path, entries)
    assert objects.read_tree(tmp_path, tree_hash) == entries


def test_write_and_read_commit(tmp_path: Path) -> None:
    commit_hash = objects.write_commit_object(
        tmp_path,
        tree="treehash",
        parent=None,
        message="init",
        author="tester",
        timestamp="2024-01-01T00:00:00+00:00",
    )
    data = objects.read_commit(tmp_path, commit_hash)
    assert data["message"] == "init"
    assert data["parent"] is None


def test_missing_object_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        objects.read_object(tmp_path, "0" * 64)
