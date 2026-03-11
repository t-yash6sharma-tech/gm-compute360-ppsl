# vision

## purpose

TODO -- one paragraph describing what this repo does and why it exists.

## principles

TODO -- 3-5 guiding principles for how this project is built. examples:

- correctness over speed -- we'd rather ship something reliable than something fast
- api-first -- every feature is an api before it's a ui
- observable by default -- if it runs, it emits metrics and logs

## milestones

TODO -- ordered list of major goals. each milestone should be a concrete deliverable, not a vague aspiration.

| # | milestone | status | description |
|---|-----------|--------|-------------|
| 1 | TODO | not started | TODO |
| 2 | TODO | not started | TODO |
| 3 | TODO | not started | TODO |

### tech debt

identified during `foundry init`. these are structural improvements that don't add features but improve the codebase health. the setup agent populates this from repo analysis.

| # | item | severity | description |
|---|------|----------|-------------|
| 1 | no README | critical | repo has no README.md -- there is no documentation explaining what the project is, how to set it up, or how to use it |
| 2 | no source code | critical | repo contains only scaffolding files (gitignore, foundry config) but no application source code |
| 3 | no package manifest | high | no package.json, pom.xml, build.gradle, requirements.txt, go.mod, or equivalent -- language and dependencies are undefined |
| 4 | no CI/CD configuration | high | no pipeline configuration found (e.g. bitbucket-pipelines.yml, Jenkinsfile, .github/workflows) |
| 5 | no tests | high | no test files or test framework configuration present |
| 6 | no linting or formatting config | medium | no .eslintrc, .prettierrc, pylintrc, checkstyle, or similar code quality tooling configured |
| 7 | VERSION file is placeholder | low | VERSION file contains only "TODO" -- should be set to an initial version (e.g. 0.1.0) |

severity: `critical`, `high`, `medium`, `low`

## non-goals

TODO -- things this project explicitly does NOT do. helps agents avoid scope creep.

- example: "we do not build a custom auth system -- we use the company SSO"
- example: "we do not support internet explorer"

## tech stack

TODO -- filled by discover stage. languages, frameworks, key dependencies.

| layer | technology |
|-------|-----------|
| language | TODO |
| framework | TODO |
| build tool | TODO |
| test framework | TODO |
| ci/cd | TODO |
