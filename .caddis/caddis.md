<!-- caddis-config: 0.9.2 -->
# Caddis config

## Workflow

- Pause after each phase: yes
- Unreviewed projects: skip

## Commands

| Purpose | Command |
| --- | --- |
| Tests | `venv/bin/python -m pytest` |
| Lint | `venv/bin/python -m pylint app tests` |
| Typecheck | `venv/bin/python -m mypy app` |
| Format check | `venv/bin/python -m ruff format --check app tests` |
| Dev server | `venv/bin/python -m app.main` |

Typecheck starts at 118 errors (2026-12-27); until that is fixed, the gate is "no new errors".

## Layers

Dependencies point inwards: API and adapters depend on the domain, never the reverse.
- API (`app/routers`, `app/schemas`): HTTP in and out, no weather rules
- Services (`app/services`): coordinate a request
- Domain (`app/domain`): what weather, feel and clothing mean. Being built
- Adapters (`app/adapters`): talk to Open-Meteo and later the database. Being built
- Infrastructure (`infrastructure`, `.github`): AWS and pipelines

## Invariants

1. The domain imports nothing from the other layers, FastAPI or httpx.
2. Tests never call the real Open-Meteo.
3. Every weather quantity carries its unit.

## Risk

Medium or higher, whatever the size:
- Auth, IAM, secrets, or any Terraform change
- Migrations, or anything that deletes or rewrites stored data
- Changes to the `/api/v1` request or response shape
- New runtime dependencies

## Commits

- Style: conventional, `<type>(<scope>): <subject>`
- Scopes: api, domain, adapters, services, infra, ci, caddis

## Tests

`tests/unit/` mirrors `app/`; `tests/integration/` calls the endpoints. Mock Open-Meteo with the
`weather_api_mock` fixture.

## Hard stops

- Publishing anything: push, tag, release, deploy. A push to `main` deploys to Lambda
- Any command that changes AWS, including `terraform apply`, `destroy`, `import` and `state`
- Spending money
- Creating, rotating or exposing secrets, including `.env` and Terraform state
- Deleting or overwriting anything outside the repo
- Destructive commands against any shared database
