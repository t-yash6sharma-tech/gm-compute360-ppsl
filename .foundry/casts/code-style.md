# Code Style

## Formatter

- code should be readable with comments at the top of the function for easy understanding and building knowledge base about the repo.

## Language

**Primary Language(s):** Python 3.11

**Framework/Runtime:** Plain Python — no web framework. This is a batch data pipeline service.

**Language-Specific Guidelines:**

- Use `snake_case` for variables, functions, and module names.
- Use `PascalCase` for class names.
- Use `UPPER_SNAKE_CASE` for module-level constants.
- All public functions and classes must have a docstring describing purpose, parameters, and return value.
- Prefer explicit type annotations on all function signatures (`def process(data: list[dict]) -> pd.DataFrame:`).
- Avoid wildcard imports (`from module import *`) — always import explicitly.
- Maximum line length: 120 characters (enforced by `ruff`).
- Import ordering: standard library → third-party → local (enforced by `ruff`'s `I` rules).
- Do not use mutable default arguments (`def f(items=[])` is forbidden — use `None` and assign inside).
- Use `pathlib.Path` instead of `os.path` for filesystem operations.
- Use f-strings for string formatting; avoid `%`-style or `.format()` unless required for compatibility.

## Separation of Concerns

Each class/module has one job. Do not mix concerns.

