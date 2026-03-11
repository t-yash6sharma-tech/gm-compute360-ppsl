# gm-compute360-ppsl

GM Compute360 is a Python pipeline service that computes 360-degree Gross Merchandise (GM) metrics for merchants across Paytm's ecosystem. It is part of the MAP (Merchant Analytics Platform) suite maintained by the DWH team.

## Overview

The service aggregates and computes GM-related metrics — such as transaction volumes, merchant performance indicators, and derived financial signals — and produces output datasets consumed by downstream reporting, scoring, and ML systems.

## Requirements

- Python 3.11 (see `.python-version`)
- `pip` or a compatible package manager

## Setup

```bash
# 1. Clone the repo
git clone git@bitbucket.org:paytmteam/gm-compute360-ppsl.git
cd gm-compute360-ppsl

# 2. Create and activate a virtual environment
python3.11 -m venv .venv
source .venv/bin/activate

# 3. Install the package with dev dependencies
pip install -e ".[dev]"

# 4. Copy the example env file and fill in your values
cp .env.example .env
```

## Usage

```bash
# Lint the codebase
make lint

# Run tests
make test

# Run lint + tests together
make check

# Run tests with coverage report
make coverage

# Auto-format code
make format
```

## Project Structure

```
gm-compute360-ppsl/
├── src/                  # Application source code
├── tests/                # Test suite (mirrors src/ structure)
├── docs/                 # Project documentation
│   └── instructions.md   # Coding agent instructions
├── .foundry/             # Foundry task tracking and config
│   ├── tasks.json
│   ├── vision.md
│   └── casts/            # Behaviour guidelines for AI agents
├── pyproject.toml        # Python project manifest and tool config
├── Makefile              # Common developer commands
├── bitbucket-pipelines.yml  # CI/CD pipeline definition
├── CONTRIBUTING.md       # Development workflow guide
├── CHANGELOG.md          # Version history
└── SECURITY.md           # Security policy
```

## CI/CD

The pipeline runs on every push and pull request via Bitbucket Pipelines (`bitbucket-pipelines.yml`). It executes lint and test steps in parallel using Python 3.11.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full development workflow, branching strategy, commit conventions, and PR checklist.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for release history.

## Security

See [SECURITY.md](SECURITY.md) for the vulnerability reporting policy.
