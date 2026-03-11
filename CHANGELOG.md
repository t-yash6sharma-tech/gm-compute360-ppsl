# changelog

all notable changes to this project will be documented in this file.
format based on [keep a changelog](https://keepachangelog.com/).

## [unreleased]

## [0.1.0] - 2026-03-11

### added

- initial project scaffolding with foundry agent configuration
- agent operating contract (AGENTS.md) with core rules and cast directory
- foundry cast files for code-style, collaboration, cross-platform, debugging, decisions, documentation, environment, handoff, logging, repo-map, security, testing, and workflow
- project vision, state, people, and task tracking files (.foundry/)
- contributing guide (CONTRIBUTING.md) with setup, dev commands, branching, and rollback procedure
- contributors list (CONTRIBUTORS.md)
- security policy (SECURITY.md)
- version file (VERSION) set to 0.1.0
- README.md with project purpose, setup, usage, and architecture overview
- docs/instructions.md coding agent guide
- pyproject.toml with Python 3.11, setuptools, ruff, and pytest configuration
- Makefile with lint, format, test, coverage, check, and clean targets
- bitbucket-pipelines.yml CI/CD pipeline (lint + test on every push and PR)
- .pre-commit-config.yaml with ruff, pre-commit-hooks, and gitleaks hooks
- .python-version pinned to 3.11
- .env.example with application and Bitbucket configuration template
- scripts/setup.sh one-command environment bootstrap script

### changed

- updated .gitignore with Python, secrets, and development artifact patterns
- filled in code-style cast with Python 3.11 conventions and naming rules
