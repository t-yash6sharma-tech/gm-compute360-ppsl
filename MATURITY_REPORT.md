# Repository Maturity Report

**Score**: 98/120 (81.7%, B)
**Date**: 2026-03-12
**Repository**: gm-compute360-ppsl

## Summary

This repository demonstrates strong engineering maturity across nearly all dimensions, earning a solid B grade at the "Mature" level. Key strengths include excellent documentation, robust CI/CD with parallel quality gates, and outstanding AI agent readiness with layered instruction files. The biggest gaps are minor: commit message conventions are not consistently enforced in practice, dependency lock files are not committed, and the sentry-sdk dependency is missing from pyproject.toml.

## Score Breakdown

| Criterion | Score | Confidence | Key Finding |
|-----------|-------|------------|-------------|
| Testing & Quality Assurance | 8/10 | high | Good test-to-source ratio with 80% coverage enforcement; all unit-level, no integration tests |
| Code Hygiene & Maintainability | 9/10 | high | Ruff + mypy strict + pre-commit hooks; only 4 quality suppressions across entire codebase |
| Security Posture | 8/10 | high | Multi-layered secret scanning (gitleaks, detect-private-key, bandit); AWS Secrets Manager integration |
| CI/CD Pipeline | 9/10 | high | 5 parallel quality checks on every push/PR; full Docker+PyPI release automation |
| Infrastructure & Deployment | 8/10 | high | Pinned Docker base image, non-root user, multi-stage build; no IaC in-repo |
| Observability & Reliability | 7/10 | high | Dedicated observability package with structured logging, metrics, and Sentry; sentry-sdk not declared |
| Documentation & Knowledge | 9/10 | high | Comprehensive README, architecture docs, data dictionary, and contributing guide |
| Dependency Management | 8/10 | high | uv.lock committed for reproducibility; Renovate configured for auto-updates |
| Release & Change Management | 8/10 | high | VERSION + CHANGELOG + tag-triggered CI publish; no releases cut yet |
| Git & Collaboration Practices | 7/10 | high | Strong gitlint/pre-commit config but recent commits violate conventions |
| Developer & Agent Experience | 8/10 | high | One-command setup script, comprehensive Makefile; lock files not committed |
| AI Agent Readiness | 9/10 | high | Exceptional multi-layered agent instructions with 14 topic-specific cast files |

## Top Issues

- **[Medium]** Recent commits do not follow the defined commit convention (`<type>: <description>`), suggesting gitlint hooks are not consistently enforced in practice
- **[Medium]** sentry-sdk is lazily imported but not listed in pyproject.toml — no optional extras group or install documentation
- **[Medium]** Dockerfile hardcodes runtime dependencies separately from pyproject.toml, risking version drift between the two sources
- **[Medium]** No committed dependency lock files (requirements.lock, requirements-dev.lock) despite `make lock` target existing
- **[Low]** No integration tests — all tests are unit-level with mocked dependencies
- **[Low]** No staging/production environment progression — master merges go directly to ECR
- **[Low]** structlog is declared as a runtime dependency but never imported in source code
- **[Low]** No ADRs (Architecture Decision Records) for tracking key design decisions
- **[Low]** bandit runs twice in CI security-scan step — first invocation failures are swallowed with `|| true`
- **[Low]** No .env.example file to document required environment variables

## Inconclusive Areas

| Area | What's Likely External |
|------|----------------------|
| Dependency update bot | Renovate/Dependabot may be configured at the Bitbucket workspace level |
| Branch protection | Required reviewers and status checks are configured in Bitbucket UI |
| Slack webhook delivery | Cannot verify integration success from config alone |
| Infrastructure as Code | ECR push suggests external container orchestration (Kubernetes/Terraform in a separate repo) |
| Deployment orchestration | How containers are deployed/scheduled after ECR push is not visible |
| Monitoring & alerting | Datadog dashboards, PagerDuty, Grafana likely managed externally |
| PR templates & CODEOWNERS | Bitbucket manages these via web UI settings |
| External service dependencies | Whether the pipeline requires docker-compose for local dev or uses cloud credentials only |

## Recommendations

### High Priority

1. **Enforce commit message conventions**: Ensure `pre-commit install` is part of onboarding (it's in setup.sh) and make the commitlint CI step a required merge check in Bitbucket. The 5 recent identical "update the foundry fix" commits undermine the well-configured gitlint rules.

2. **Commit dependency lock files**: Run `make lock` and commit the generated lock files. Standardize on one lock mechanism (uv.lock or pip-compile output) for deterministic builds across all environments and CI.

3. **Fix Dockerfile dependency drift**: Replace the hardcoded `pip install` of runtime dependencies in the Dockerfile with `pip install -r requirements.lock` generated from the project's lock file, ensuring Docker builds use the same versions as development.

### Medium Priority

4. **Declare sentry-sdk as optional dependency**: Add an `[observability]` extras group in pyproject.toml so users know how to enable Sentry support (`pip install gm-compute360[observability]`).

5. **Remove unused structlog dependency**: Either remove structlog from pyproject.toml or migrate the custom JsonFormatter to use structlog for its structured logging capabilities.

6. **Add a lightweight integration test**: Create a test that exercises the full `pipeline.run()` path with sample data to complement the existing unit test suite.

7. **Add staging deployment gate**: Introduce environment labels (staging → production) or a manual trigger step before production deployment in the CI pipeline.

8. **Validate the release pipeline end-to-end**: Cut an initial v0.1.0 tag using `make release` and push it to exercise the tag-triggered PyPI publish and Docker push pipeline.

### Low Priority

9. **Add ADRs**: Create a `docs/adr/` directory to record key design decisions (e.g., Python over Spark, output format choices) for future maintainers.

10. **Add an operational runbook**: Create `docs/runbook.md` covering common pipeline failure scenarios, re-run procedures, and escalation paths.

11. **Consolidate bandit CI invocation**: Remove `|| true` from the first bandit run or combine into a single invocation that produces the JSON artifact and fails on findings.

---

## Scoring Cost

| Metric | Value |
|--------|-------|
| Total cost | $2.95 |
| Input tokens | 1,447,521 |
| Output tokens | 28,345 |
| Total tokens | 1,475,866 |
