# contributing

## setup

TODO -- describe how to set up the development environment.

## dev commands

TODO -- list common development commands (build, test, lint, format).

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
