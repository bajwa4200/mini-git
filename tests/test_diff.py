"""Tests for unified diff output."""

from minigit import diff


def test_unified_diff_shows_changes() -> None:
    output = diff.unified_diff("file.txt", "a\n", "a\nb\n")
    assert "--- a/file.txt" in output
    assert "+++ b/file.txt" in output
    assert "+b" in output


def test_diff_file_maps_reports_modified_file() -> None:
    old = {"x.txt": b"old"}
    new = {"x.txt": b"new"}
    output = diff.diff_file_maps(old, new)
    assert "x.txt" in output
    assert "-old" in output
    assert "+new" in output


def test_diff_file_maps_ignores_identical_files() -> None:
    files = {"same.txt": b"data"}
    assert diff.diff_file_maps(files, files) == ""
