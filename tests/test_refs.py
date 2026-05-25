"""Tests for refs and branches."""

from pathlib import Path

from minigit import refs


def test_init_and_resolve_head(tmp_path: Path) -> None:
    refs.init_refs(tmp_path, branch="main")
    assert refs.current_branch(tmp_path) == "main"
    assert refs.resolve_head(tmp_path) is None


def test_write_and_read_branch(tmp_path: Path) -> None:
    refs.init_refs(tmp_path)
    refs.write_branch(tmp_path, "main", "abc123")
    assert refs.read_branch(tmp_path, "main") == "abc123"
    assert refs.resolve_head(tmp_path) == "abc123"


def test_list_branches(tmp_path: Path) -> None:
    refs.init_refs(tmp_path)
    refs.write_branch(tmp_path, "main", "1")
    refs.write_branch(tmp_path, "dev", "2")
    assert refs.list_branches(tmp_path) == ["dev", "main"]
