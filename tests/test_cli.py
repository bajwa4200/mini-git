"""End-to-end CLI tests."""

import subprocess
import sys
from pathlib import Path


def run_minigit(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "minigit.cli", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_init_add_commit_log(tmp_path: Path) -> None:
    init = run_minigit(tmp_path, "init")
    assert init.returncode == 0
    assert (tmp_path / ".minigit").is_dir()

    sample = tmp_path / "hello.txt"
    sample.write_text("hello\n", encoding="utf-8")

    add = run_minigit(tmp_path, "add", "hello.txt")
    assert add.returncode == 0

    commit = run_minigit(tmp_path, "commit", "-m", "initial")
    assert commit.returncode == 0
    assert "initial" in commit.stdout

    log = run_minigit(tmp_path, "log")
    assert log.returncode == 0
    assert "initial" in log.stdout
    assert "commit " in log.stdout


def test_cli_branch_and_checkout(tmp_path: Path) -> None:
    run_minigit(tmp_path, "init")
    (tmp_path / "a.txt").write_text("a\n", encoding="utf-8")
    run_minigit(tmp_path, "add", "a.txt")
    run_minigit(tmp_path, "commit", "-m", "base")

    branch = run_minigit(tmp_path, "branch", "feature")
    assert branch.returncode == 0

    checkout = run_minigit(tmp_path, "checkout", "feature")
    assert checkout.returncode == 0
    assert "feature" in checkout.stdout

    branches = run_minigit(tmp_path, "branch")
    assert "* feature" in branches.stdout
