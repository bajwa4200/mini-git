"""Command-line interface for MiniGit."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from minigit import commit, diff, index, objects, refs


def find_repo(start: Path | None = None) -> Path:
    current = (start or Path.cwd()).resolve()
    for path in [current, *current.parents]:
        if (path / ".minigit").is_dir():
            return path
    raise SystemExit("Not a minigit repository (or any parent up to root)")


def cmd_init(args: argparse.Namespace) -> None:
    repo_root = Path.cwd().resolve()
    minigit_dir = repo_root / ".minigit"
    if minigit_dir.exists():
        raise SystemExit("Repository already initialized")
    (minigit_dir / "objects").mkdir(parents=True)
    refs.init_refs(repo_root, branch=args.branch)
    index.save_index(repo_root, {})
    print(f"Initialized empty MiniGit repository in {minigit_dir}")


def cmd_add(args: argparse.Namespace) -> None:
    repo_root = find_repo()
    for file_arg in args.files:
        path = (repo_root / file_arg).resolve()
        if not path.is_file():
            raise SystemExit(f"Path is not a file: {file_arg}")
        rel_path = path.relative_to(repo_root).as_posix()
        blob_hash = objects.write_blob(repo_root, path.read_bytes())
        index.stage_file(repo_root, rel_path, blob_hash)
    print(f"Staged {len(args.files)} file(s)")


def cmd_commit(args: argparse.Namespace) -> None:
    repo_root = find_repo()
    commit_hash = commit.create_commit(repo_root, args.message)
    print(f"[{commit_hash[:7]}] {args.message}")


def cmd_log(args: argparse.Namespace) -> None:
    repo_root = find_repo()
    history = commit.iter_log(repo_root)
    if not history:
        print("No commits yet")
        return
    for entry in history:
        print(f"commit {entry['hash']}")
        print(f"Author: {entry['author']}")
        print(f"Date:   {entry['timestamp']}")
        print()
        print(f"    {entry['message']}")
        print()


def cmd_branch(args: argparse.Namespace) -> None:
    repo_root = find_repo()
    if args.name:
        head = refs.resolve_head(repo_root)
        if not head:
            raise SystemExit("Cannot create branch: no commits yet")
        refs.write_branch(repo_root, args.name, head)
        print(f"Created branch '{args.name}'")
        return
    current = refs.current_branch(repo_root)
    for name in refs.list_branches(repo_root):
        prefix = "* " if name == current else "  "
        print(f"{prefix}{name}")


def cmd_checkout(args: argparse.Namespace) -> None:
    repo_root = find_repo()
    target = args.target
    branch_hash = refs.read_branch(repo_root, target)
    if branch_hash:
        refs.set_head_symbolic(repo_root, f"refs/heads/{target}")
        commit.restore_tree(repo_root, objects.read_commit(repo_root, branch_hash)["tree"])
        index.clear_index(repo_root)
        print(f"Switched to branch '{target}'")
        return

    try:
        commit_obj = objects.read_commit(repo_root, target)
    except FileNotFoundError:
        raise SystemExit(f"Unknown branch or commit: {target}") from None

    refs.set_head_detached(repo_root, target)
    commit.restore_tree(repo_root, commit_obj["tree"])
    index.clear_index(repo_root)
    print(f"Checked out commit {target[:7]}")


def cmd_diff(args: argparse.Namespace) -> None:
    repo_root = find_repo()
    staged = index.load_index(repo_root)
    head = refs.resolve_head(repo_root)

    if head:
        head_tree = objects.read_commit(repo_root, head)["tree"]
        old_files = commit.tree_to_files(repo_root, head_tree)
    else:
        old_files = {}

    if args.staged:
        new_files = {path: objects.read_blob(repo_root, blob_hash) for path, blob_hash in staged.items()}
        old_subset = {path: old_files.get(path, b"") for path in new_files}
        output = diff.diff_file_maps(old_subset, new_files, old_label="HEAD", new_label="index")
    else:
        paths = set(old_files) | set(staged.keys())
        working = diff.read_working_tree(repo_root, paths)
        new_files = {}
        for path in paths:
            if path in staged:
                new_files[path] = objects.read_blob(repo_root, staged[path])
            else:
                new_files[path] = working.get(path, b"")
        output = diff.diff_file_maps(old_files, new_files, old_label="HEAD", new_label="working tree")

    sys.stdout.write(output)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="minigit", description="A minimal Git-like version control tool")
    sub = parser.add_subparsers(dest="command", required=True)

    init_parser = sub.add_parser("init", help="Initialize a new repository")
    init_parser.add_argument("-b", "--branch", default=refs.DEFAULT_BRANCH, help="Initial branch name")
    init_parser.set_defaults(func=cmd_init)

    add_parser = sub.add_parser("add", help="Stage files")
    add_parser.add_argument("files", nargs="+", help="Files to stage")
    add_parser.set_defaults(func=cmd_add)

    commit_parser = sub.add_parser("commit", help="Record staged changes")
    commit_parser.add_argument("-m", "--message", required=True, help="Commit message")
    commit_parser.set_defaults(func=cmd_commit)

    sub.add_parser("log", help="Show commit history").set_defaults(func=cmd_log)

    branch_parser = sub.add_parser("branch", help="List or create branches")
    branch_parser.add_argument("name", nargs="?", help="Branch name to create")
    branch_parser.set_defaults(func=cmd_branch)

    checkout_parser = sub.add_parser("checkout", help="Switch branches or restore commits")
    checkout_parser.add_argument("target", help="Branch name or commit hash")
    checkout_parser.set_defaults(func=cmd_checkout)

    diff_parser = sub.add_parser("diff", help="Show unified diff")
    diff_parser.add_argument("--staged", action="store_true", help="Diff staged changes vs HEAD")
    diff_parser.set_defaults(func=cmd_diff)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
