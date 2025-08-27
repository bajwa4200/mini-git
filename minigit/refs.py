"""References: HEAD, branches, and symbolic refs."""

from __future__ import annotations

from pathlib import Path

DEFAULT_BRANCH = "main"
HEAD_FILE = Path(".minigit") / "HEAD"
REFS_HEADS = Path(".minigit") / "refs" / "heads"


def head_path(repo_root: Path) -> Path:
    return repo_root / HEAD_FILE


def branch_ref_path(repo_root: Path, branch: str) -> Path:
    return repo_root / REFS_HEADS / branch


def read_head(repo_root: Path) -> tuple[str | None, str | None]:
    """Return (symbolic_ref, commit_hash). Exactly one is set."""
    path = head_path(repo_root)
    if not path.exists():
        return None, None
    content = path.read_text(encoding="utf-8").strip()
    if content.startswith("ref: "):
        return content[5:], None
    return None, content


def read_branch(repo_root: Path, branch: str) -> str | None:
    path = branch_ref_path(repo_root, branch)
    if not path.exists():
        return None
    value = path.read_text(encoding="utf-8").strip()
    return value or None


def write_branch(repo_root: Path, branch: str, commit_hash: str) -> None:
    path = branch_ref_path(repo_root, branch)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(commit_hash + "\n", encoding="utf-8")


def set_head_symbolic(repo_root: Path, ref: str) -> None:
    path = head_path(repo_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"ref: {ref}\n", encoding="utf-8")


def set_head_detached(repo_root: Path, commit_hash: str) -> None:
    path = head_path(repo_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(commit_hash + "\n", encoding="utf-8")


def current_branch(repo_root: Path) -> str | None:
    symbolic, _ = read_head(repo_root)
    if symbolic and symbolic.startswith("refs/heads/"):
        return symbolic.removeprefix("refs/heads/")
    return None


def resolve_head(repo_root: Path) -> str | None:
    symbolic, detached = read_head(repo_root)
    if detached:
        return detached
    if symbolic and symbolic.startswith("refs/heads/"):
        branch = symbolic.removeprefix("refs/heads/")
        return read_branch(repo_root, branch)
    return None


def list_branches(repo_root: Path) -> list[str]:
    heads_dir = repo_root / REFS_HEADS
    if not heads_dir.exists():
        return []
    return sorted(p.name for p in heads_dir.iterdir() if p.is_file())


def init_refs(repo_root: Path, branch: str = DEFAULT_BRANCH) -> None:
    set_head_symbolic(repo_root, f"refs/heads/{branch}")
