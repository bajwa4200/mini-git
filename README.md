# MiniGit

A minimal Git-like version control tool implemented in pure Python (stdlib only).

## Features

- `init` — create a new repository (`.minigit/`)
- `add` — stage files into the index
- `commit` — snapshot staged files with SHA256 content-addressed blobs
- `log` — walk commit history
- `branch` — list or create branches
- `checkout` — switch branches or restore a commit
- `diff` — unified diff (working tree or `--staged` vs HEAD)

## Install

```bash
pip install -e ".[dev]"
```

## Usage

```bash
minigit init
echo "hello" > hello.txt
minigit add hello.txt
minigit commit -m "Initial commit"
minigit log
minigit branch feature
minigit checkout feature
minigit diff
```

## Development

```bash
pytest
```

## Layout

```
minigit/
  objects.py   # SHA256 blobs, trees, commits
  index.py     # staging area
  refs.py      # HEAD and branches
  commit.py    # commit creation and restore
  diff.py      # unified diff
  cli.py       # command-line entry point
```

## License

MIT — see [LICENSE](LICENSE).
