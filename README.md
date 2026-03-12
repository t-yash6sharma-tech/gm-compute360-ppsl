# gm-compute360-ppsl

GM Compute360 is a Python pipeline service that computes 360-degree Gross Merchandise (GM) metrics for merchants across Paytm's ecosystem. It is part of the MAP (Merchant Analytics Platform) suite maintained by the DWH team.

## Overview

The service aggregates and computes GM-related metrics — such as transaction volumes, merchant performance indicators, and derived financial signals — and produces output datasets consumed by downstream reporting, scoring, and ML systems.

## Requirements

- Python 3.11 (see `.python-version`)
- `pip` or a compatible package manager

## Setup

```bash
# Quick setup (recommended)
bash scripts/setup.sh

# Or manually:
git clone git@bitbucket.org:paytmteam/gm-compute360-ppsl.git
cd gm-compute360-ppsl
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

## Usage

```bash
make help          # Show all available commands
make lint          # Lint and format check
make format        # Auto-format code
make test          # Run test suite
make typecheck     # Run mypy type checking
make check         # Run all checks (lint + typecheck + test)
make coverage      # Run tests with coverage report
make audit         # Run dependency vulnerability + SAST scan
make lock          # Generate dependency lock files
make docker        # Build Docker image
make clean         # Remove build artifacts
```

### Running the Pipeline

```bash
# Dry-run (no output written)
python -m gm_compute360 --dry-run

# Full run
PIPELINE_START_DATE=2026-03-01 PIPELINE_END_DATE=2026-03-01 python -m gm_compute360
```

## Project Structure

```
gm-compute360-ppsl/
├── src/gm_compute360/       # Application source code
│   ├── __main__.py          # CLI entry point
│   ├── config.py            # Environment-based configuration
│   ├── pipeline.py          # Core 5-stage pipeline runner
│   └── observability/       # Logging, metrics, errors, retry
├── tests/                   # Test suite
│   ├── test_config.py
│   ├── test_pipeline.py
│   ├── test_main.py
│   └── test_observability.py
├── docs/                    # Project documentation
│   ├── pipeline-architecture.md
│   ├── data-dictionary.md
│   └── instructions.md
├── .foundry/                # Foundry task tracking and config
├── Dockerfile               # Container image definition
├── pyproject.toml           # Python project manifest and tool config
├── Makefile                 # Common developer commands (run `make help`)
├── bitbucket-pipelines.yml  # CI/CD pipeline definition
├── CONTRIBUTING.md          # Development workflow guide
├── CHANGELOG.md             # Version history
└── SECURITY.md              # Security policy
```

## CI/CD

The pipeline runs on every push and pull request via Bitbucket Pipelines (`bitbucket-pipelines.yml`). It runs the following checks in parallel:
- **Lint & Format Check** — ruff check + ruff format --check
- **Type Check** — mypy strict mode
- **Test** — pytest with 80% coverage threshold
- **Security Scan** — gitleaks secret detection, pip-audit vulnerability scan, bandit SAST

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full development workflow, branching strategy, commit conventions, and PR checklist.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for release history.

## Security

See [SECURITY.md](SECURITY.md) for the vulnerability reporting policy.
