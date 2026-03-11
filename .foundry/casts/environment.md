# environment contract

- all required configuration keys must be listed in an example file.
  - example env file path: todo
- local dev must not require production secrets.
- if the system depends on external services (db, cache, queues, etc.), provide one of:
  - a single command that starts dependencies locally (containerized or otherwise), or
  - clear setup instructions in the runbook.

| variable | required | description | example |
|----------|----------|-------------|---------|
| todo | | | |

## rules

- never hardcode secrets. never commit `.env`.
- if a required env var is missing, fail loudly -- do not silently default.
