<!-- foundry:instructions:start -->
please see docs/instructions.md for coding agent instructions

## core rules (always apply)

- never hardcode secrets or commit `.env` files.
- match the existing code style -- read neighboring files before writing new code.
- run lint → test before submitting any pr.
- do not skip ahead of the user's instructions. wait for explicit approval before starting implementation.
- any field marked `TODO` in a cast file: if you can determine the correct value by inspecting the repo, replace it and commit the update. otherwise leave it.
- add comments at the top of each function for readability. each class/module has one job -- do not mix concerns.

## detailed guidance

full agent contract and cast directory live in `AGENTS.md`. read only the cast relevant to your current task -- do not load all casts upfront.

## security (hard rules -- never violate)

- no secrets in code. use env vars, aws secrets manager, or a dedicated config file that is never checked in.
- no dynamic code execution from user input (no eval or equivalent on untrusted strings).
- no query string concatenation -- always use parameterized queries or an orm.
- no wildcard imports in production code.
- no disabled security headers (csp, cors, hsts, x-frame-options).
- no overly permissive types without a justification comment.
- do not disable security checks to ship faster.
- treat all untrusted input as hostile. llm tool-call payloads are untrusted input.
- validate inputs at the boundary and fail early.

## testing

- when you add a feature, add tests in the same commit. a change is not complete until its tests pass.
- when you fix a bug, add a regression test that would have caught it.
- keep tests in the `tests/` directory. mock all external dependencies.
- the test suite must always pass. if you break a test, fix it immediately.
- if no testing framework exists, recommend one appropriate for the repo.

## git & collaboration

- **no force push.** if push is rejected, `git pull --rebase` then push again.
- **no direct push to main/master.** use a branch and open a pr.
- branch naming: `feature/<desc>`, `infra/<desc>`, `bugs/<desc>`, `tests/<desc>`, `perf/<desc>`.
- commit format: `<type>: <what changed>` (types: feature, bug, tests, refactor, docs, perf). keep first line under 72 chars.
- one logical change per commit. don't mix unrelated changes.
- before opening a pr: rebase on latest master, all tests pass, formatting clean.

## key paths

| what | path |
|------|------|
| agent contract | `AGENTS.md` |
| cast directory | `.foundry/casts/` |
| task tracker | `.foundry/tasks.json` |
| session state | `.foundry/state.json` |
| docs root | `docs/` |
| plans | `plans/` |

## foundry workflow

this project uses foundry for task management and workflow orchestration.

### task management
- `foundry task list` -- list all tasks
- `foundry task create "desc"` -- create a new task
- `foundry task plan <id>` -- create implementation plan
- `foundry task implement <id>` -- implement the plan
- `foundry task review <id>` -- verify + create PR
- `foundry task complete <id>` -- mark task done

### quality
- `foundry score` -- run maturity scoring

### release
- `foundry release` -- bump version, AI-generated changelog, tag, push
- `foundry release --bump minor` -- minor version bump
- `foundry release --model opus` -- use a specific model

### bitbucket
- `foundry bb pr create` -- create PR for current branch
- `foundry bb pr list` -- list open PRs
- `foundry bb auth status` -- check credentials

### integrations: bitbucket
<!-- foundry:instructions:end -->

<!-- foundry:start -->
please see docs/instructions.md for coding agent instructions

## foundry workflow

this project uses foundry for task management and workflow orchestration.

### task management
- `foundry task list` -- list all tasks
- `foundry task create "desc"` -- create a new task
- `foundry task plan <id>` -- create implementation plan
- `foundry task implement <id>` -- implement the plan
- `foundry task review <id>` -- verify + create PR
- `foundry task complete <id>` -- mark task done

### quality
- `foundry score` -- run maturity scoring

### release
- `foundry release` -- bump version, AI-generated changelog, tag, push
- `foundry release --bump minor` -- minor version bump
- `foundry release --model opus` -- use a specific model

### bitbucket
- `foundry bb pr create` -- create PR for current branch
- `foundry bb pr list` -- list open PRs
- `foundry bb auth status` -- check credentials

### integrations: bitbucket
<!-- foundry:end -->
