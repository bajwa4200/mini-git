"""Tests for commit workflow."""

from pathlib import Path

import pytest

from minigit import commit, index, objects, refs


def init_repo(path: Path) -> None:
    (path / ".minigit" / "objects").mkdir(parents=True)
    refs.init_refs(path)
    index.save_index(path, {})


def test_create_commit_updates_branch(tmp_path: Path) -> None:
    init_repo(tmp_path)
    blob = objects.write_blob(tmp_path, b"hello")
    index.stage_file(tmp_path, "hello.txt", blob)
    commit_hash = commit.create_commit(tmp_path, "first commit")
    assert refs.read_branch(tmp_path, "main") == commit_hash


def test_iter_log_walks_parents(tmp_path: Path) -> None:
    init_repo(tmp_path)
    for message in ("one", "two"):
        blob = objects.write_blob(tmp_path, message.encode())
        index.stage_file(tmp_path, "file.txt", blob)
        commit.create_commit(tmp_path, message)
    history = commit.iter_log(tmp_path)
    assert [entry["message"] for entry in history] == ["two", "one"]


def test_create_commit_requires_staged_files(tmp_path: Path) -> None:
    init_repo(tmp_path)
    with pytest.raises(ValueError, match="Nothing to commit"):
        commit.create_commit(tmp_path, "empty")
