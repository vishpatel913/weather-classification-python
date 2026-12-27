<!-- caddis-config: 0.9.2 -->
# Caddis config

> Every Caddis skill reads this file. Change it with `/caddis:config` or by hand. Caddis
> updates never overwrite it.

## About

A personal project for learning professional Python, domain-driven design, Terraform/AWS and
machine learning. The product: live weather in, a prediction of how the day (or the next few
hours) will feel, and a category of clothing out, served to a React Native app. Learning
matters more than speed.

## Owner

Vish. Decisions in projects are tagged (owner, YYYY-MM-DD).

## Workflow

- Pause after each phase: yes
- Unreviewed projects: skip
- Merge by rule: none
- Build panel: on

## Commands

Run from the repo root. Checked on 2026-12-27 unless noted.

| Purpose | Command |
| --- | --- |
| Tests | `venv/bin/python -m pytest` |
| Lint | `venv/bin/python -m pylint app tests` |
| Typecheck | `venv/bin/python -m mypy app` |
| Format check | `venv/bin/python -m black --check app tests` |
| Import order | `venv/bin/python -m isort --check --profile black app tests` |
| Dev server | `venv/bin/python -m app.main` (not checked; serves on 8080) |
| Install | `venv/bin/python -m pip install -r requirements-dev.txt` (not checked) |

Known failures on 2026-12-27: typecheck (118 errors) and import order. Until the backlog
items fixing them are done, the gate for those two is "no new errors".

## Stack

- Python 3.13, FastAPI, Pydantic 2, httpx, structlog; Mangum adapts it to Lambda
- pytest with respx for HTTP mocks
- Terraform (CI uses 1.5.0), AWS provider 5: Lambda from an ECR image, API Gateway v2, CloudWatch
- GitHub Actions, reaching AWS through OIDC

## Layers

- API: `app/routers/`, `app/schemas/`
- Application services: `app/services/`
- Domain: `app/domain/` (started, not wired in)
- Adapters: `app/adapters/` (started, not wired in)
- Infrastructure: `infrastructure/`, `oidc-terraform/`
- CI: `.github/`

## Invariants

<!-- None stated in the repo yet. Candidates are under "Decide" in backlog.md. -->

## Risk

Medium or higher, whatever the size:
- Auth, permissions, IAM policies, secrets
- Any Terraform change
- Schema or data migrations, or anything that deletes or rewrites stored data
- Changes to the `/api/v1` request or response shape
- New runtime dependencies (they go in the Lambda image)
- Anything that can break an Invariant

## Docs

| Doc | Path |
| --- | --- |
| Setup | `README.md` |
| Backlog | `.caddis/backlog.md` |
| Codebase map | `.caddis/map/STRUCTURE.md` |

## Commits

- Style: conventional, `<type>(<scope>): <subject>` (new; older history is free-form)
- Types: feat, fix, refactor, perf, test, docs, chore, ci
- Scopes: api, domain, adapters, services, infra, ci, caddis
- Trailers: `Co-Authored-By` allowed
- `.caddis/` in git: yes

## Tests

- `tests/unit/` mirrors `app/`; `tests/integration/` calls the endpoints through `TestClient`
- Shared fixtures in `tests/conftest.py`, payloads in `tests/mocks/`
- Mock Open-Meteo with the `weather_api_mock` respx fixture; never call the real API
- Priorities: domain rules, then mapping of API data, then endpoint contracts

## Hard stops

`/caddis:build` runs unattended and stops only for these:
- Publishing anything: push, tag, release, deploy, upload. A push to `main` deploys to Lambda
- Any command that changes AWS, including `terraform apply`, `destroy`, `import` and `state`
- Spending money or signing up for a paid service
- Creating, rotating or exposing secrets or signing keys, including `.env` and Terraform state
- Deleting or overwriting anything outside the repo
- Destructive commands against any shared database or environment: drop, truncate, reset,
  bulk delete, or migrations anywhere but a local database
