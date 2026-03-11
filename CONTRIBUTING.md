# contributing

## setup

**Prerequisites:** Python 3.11, `pip`, and `git`.

```bash
# 1. Clone the repository
git clone git@bitbucket.org:paytmteam/gm-compute360-ppsl.git
cd gm-compute360-ppsl

# 2. Create a virtual environment and activate it
python3.11 -m venv .venv
source .venv/bin/activate          # macOS/Linux
# .venv\Scripts\activate           # Windows

# 3. Install the package and all dev dependencies in editable mode
pip install -e ".[dev]"

# 4. Set up pre-commit hooks
pre-commit install

# 5. Copy the environment template and fill in any required values
cp .env.example .env
```

## dev commands

All common tasks are wrapped in the `Makefile`:

| command | description |
|---------|-------------|
| `make lint` | Run `ruff check` on `src/` and `tests/` |
| `make format` | Auto-format code and apply ruff fixes |
| `make test` | Run the full test suite with `pytest` |
| `make coverage` | Run tests and produce an HTML coverage report in `htmlcov/` |
| `make check` | Run lint then test (use before opening a PR) |
| `make clean` | Remove `__pycache__`, `.pytest_cache`, `.egg-info`, and `htmlcov/` |

Run `make check` before every pull request to catch issues locally before CI does.

## code style

- Code should be readable with comments at the top of each function for easy understanding.
- Each class/module has one job -- do not mix concerns.
- Match the existing code style: read neighboring files before writing new code.
- Run lint and tests before submitting any PR.

## branching

This repo uses a trunk-based branching strategy on Bitbucket (`paytmteam/gm-compute360-ppsl`). The main branch is `master`.

### branch naming

```
feature/<short-description>
infra/<short-description>
bugs/<short-description>
tests/<short-description>
perf/<short-description>
```

All feature branches start from `master`. Keep your branch up to date:

```bash
git fetch origin
git rebase origin/master
```

### commits

Format: `<type>: <what changed>`

Types: `feature`, `bug`, `tests`, `refactor`, `docs`, `perf`.

Keep the first line under 72 characters. One logical change per commit.

### pull requests

1. Rebase on latest `master` and resolve conflicts locally.
2. All tests pass.
3. Formatting is clean.
4. PR title uses the same format as commit messages (e.g., `feature: add dry-run mode`).
5. PR description includes what changed, why, and how to test it.

**Hard rules:** no force push, no direct push to `master`.

## rollback

This project uses a `git revert` workflow for safe rollbacks. Because this is a batch pipeline (no live user-facing traffic), rolling back means reverting the offending commit(s) and re-running the pipeline for the affected date window.

### reverting a bad commit on master

```bash
# Find the commit hash you want to undo
git log --oneline -10

# Create a revert commit (does not rewrite history)
git revert <commit-hash>

# Push the revert commit — open a PR as normal; do not push directly to master
git push origin feature/revert-<short-description>
```

### reverting a merged PR

```bash
# Revert the merge commit (use -m 1 to keep the mainline parent)
git revert -m 1 <merge-commit-hash>
git push origin feature/revert-<pr-number>
```

### re-running the pipeline after revert

After the revert PR merges, re-trigger the pipeline for the affected date/window via the normal execution mechanism. Verify output datasets match the last known-good run before promoting.

### rules

- **Never use `git reset --hard` on `master`** — this rewrites shared history and breaks other contributors.
- **Never force-push to `master`** — use `git revert` only.
- If a revert is not sufficient (e.g. corrupted output data), escalate to the DWH team lead before taking any destructive action.
