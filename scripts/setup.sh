#!/usr/bin/env bash
# One-command environment bootstrap for gm-compute360-ppsl.
# Usage: bash scripts/setup.sh
set -euo pipefail

REQUIRED_PYTHON="3.11"
VENV_DIR=".venv"

echo "==> gm-compute360-ppsl setup"

# ── Python version check ───────────────────────────────────────────────────
if ! command -v python3 &>/dev/null; then
  echo "ERROR: python3 not found. Install Python ${REQUIRED_PYTHON} and retry."
  exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}' | cut -d. -f1,2)
if [[ "${PYTHON_VERSION}" != "${REQUIRED_PYTHON}" ]]; then
  echo "WARNING: Found Python ${PYTHON_VERSION}, expected ${REQUIRED_PYTHON}."
  echo "         Consider using pyenv or asdf to install Python ${REQUIRED_PYTHON}."
fi

# ── Virtual environment ───────────────────────────────────────────────────
if [[ ! -d "${VENV_DIR}" ]]; then
  echo "==> Creating virtual environment in ${VENV_DIR}/"
  python3 -m venv "${VENV_DIR}"
else
  echo "==> Virtual environment already exists at ${VENV_DIR}/ — skipping creation"
fi

# Activate
# shellcheck disable=SC1091
source "${VENV_DIR}/bin/activate"

# ── Dependencies ──────────────────────────────────────────────────────────
echo "==> Installing package with dev dependencies"
pip install --quiet --upgrade pip
pip install --quiet -e ".[dev]"

# ── Pre-commit hooks ──────────────────────────────────────────────────────
echo "==> Installing pre-commit hooks"
pre-commit install --install-hooks

# ── Environment file ─────────────────────────────────────────────────────
if [[ ! -f ".env" ]]; then
  echo "==> Copying .env.example to .env"
  cp .env.example .env
  echo "    ACTION REQUIRED: Open .env and fill in any required values."
else
  echo "==> .env already exists — skipping copy"
fi

echo ""
echo "Setup complete. Activate your environment with:"
echo "  source ${VENV_DIR}/bin/activate"
echo ""
echo "Common commands:"
echo "  make check     # lint + test"
echo "  make test      # run tests"
echo "  make lint      # run linter"
echo "  make coverage  # test with coverage report"
