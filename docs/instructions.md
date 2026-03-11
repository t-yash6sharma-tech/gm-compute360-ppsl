# coding agent instructions

This file is the primary instruction document for AI coding agents (Claude, Cursor, etc.) working in this repository. It supplements `CLAUDE.md` and `AGENTS.md`.

## project context

- **Repo**: `gm-compute360-ppsl` — GM Compute360 pipeline service
- **Team**: DWH (Data Warehouse), Paytm
- **Language**: Python 3.11
- **Purpose**: Batch pipeline that computes 360-degree Gross Merchandise metrics for merchants

## before you write any code

1. Read `AGENTS.md` for the full agent operating contract.
2. Read the cast relevant to your task under `.foundry/casts/`.
3. Read `CONTRIBUTING.md` for branching, commit, and PR conventions.
4. Check `.foundry/tasks.json` for the current task list and pick up the correct task ID.

## key paths

| what | path |
|------|------|
| agent contract | `AGENTS.md` |
| cast directory | `.foundry/casts/` |
| task tracker | `.foundry/tasks.json` |
| project vision | `.foundry/vision.md` |
| session state | `.foundry/state.json` |
| source code | `src/` |
| tests | `tests/` |
| docs | `docs/` |

## workflow for implementing a task

```
foundry task plan <id>       # create an implementation plan
foundry task implement <id>  # implement the plan
foundry task review <id>     # verify + create PR
foundry task complete <id>   # mark task done
```

Or manually:

1. Create a branch: `feature/<short-description>`
2. Write source code under `src/`, tests under `tests/`
3. Run `make check` — lint and tests must pass
4. Open a PR following the PR checklist in `CONTRIBUTING.md`

## code conventions

- Python 3.11. Line length: 120 characters (enforced by ruff).
- Linting and formatting: `ruff` (see `pyproject.toml` for rule set).
- One class/function per logical concern — no mixed responsibilities.
- Add a docstring or comment at the top of every non-trivial function.
- All new features require tests in `tests/` in the same commit.
- Never hardcode secrets; always use environment variables loaded from `.env` (which is gitignored).

## running quality checks

```bash
make lint       # ruff check
make format     # ruff format + fix
make test       # pytest
make check      # lint + test (required before PR)
make coverage   # coverage report in htmlcov/
```

## environment

Copy `.env.example` to `.env` and populate required values before running any pipeline code locally. The `.env` file is gitignored and must never be committed.

## ci/cd

Bitbucket Pipelines runs lint + test in parallel on every push and every pull request. A PR must pass CI before it can be merged. See `bitbucket-pipelines.yml` for the pipeline definition.

## escalation

If a task requires a decision that changes the data schema, output format, or production pipeline schedule, escalate to the DWH team lead before proceeding.
