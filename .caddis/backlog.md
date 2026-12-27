# Backlog

Ideas and known work, not yet planned. Top of each list first. To start one:
`/caddis:task <item>` if it is small, `/caddis:project <item>` if not, then delete its line.

Seeded 2026-12-27 from the code on `main`, the uncommitted files, `TODO.md` and the
`add-api-gateway-authorizer` branch. Goals: **PY** Python, **DDD**, **INF** infrastructure,
**ML**, **APP** product.

Security details stay out of this file because the repo is public. They go in
`.caddis/backlog.private.md`, which is gitignored.

## Bugs

- [ ] **PY** `/hourly` ignores `forecast_length` and always asks for 3 days: in `get_hourly_weather`, `DEFAULT_PARAMS` is spread after it. Start with a failing test.
- [ ] **PY** `forecast_length` of 0, -5 or 17 returns 500 instead of 422: the `Query` limits in `weather_router.py` are longitude's (-180 to 180).
- [ ] **PY** The cache never helps between requests: each request creates a new `WeatherService`, so a new cache.
- [ ] **PY** Every upstream failure becomes a 500. Map the existing exception types to 502 and 504.
- [ ] **PY** `normalise_float` clamps instead of normalising: 15 in 0-30 gives 15, not 0.5.
- [ ] **PY** `docker-compose` looks broken (read, not run): `Dockerfile.local` starts `main:app` but the code is at `app.main`, and the health check needs `curl`, which slim images lack.

## Python foundations

- [ ] **PY** Get mypy from 118 errors to 0, then make it a CI check. Good early project: optional values, `TypedDict`, generics.
- [ ] **PY** Make lint a real CI check: committed code scores 10/10 but `continue-on-error` is still on. Add black and isort. Decide whether `.caddis/bin/map.py` (a copied tool) should be linted.
- [ ] **PY** Tidy packaging: `pyproject.toml` has unused Poetry and pylint sections; choose one tool and one source of versions.
- [ ] **PY** Fix the README install command (missing `-r`) and document tests and checks.
- [ ] **PY** Remove dead code: `app/lambda.py`, `app/models/`.
- [ ] **PY** Use timezone-aware datetimes. "The next few hours" depends on it.

## Domain-driven design

- [ ] **DDD** Write the ubiquitous language: forecast, feel, comfort, time window, clothing category. One page, before more code.
- [ ] **DDD** Finish the split already started: one weather domain model, one Open-Meteo adapter, delete the duplicates. Rename `open_mateo_api` to `open_meteo`.
- [ ] **DDD** Point dependencies inwards: `app/domain` imports `app/schemas` today. It should know nothing about the API or Open-Meteo.
- [ ] **DDD** Make temperature, wind speed and similar value objects with units and valid ranges.
- [ ] **DDD** Define a forecast-provider port (`Protocol`) so services can be tested with a fake.

## Feel and clothing

- [ ] **APP** **DDD** Rule-based feel for one moment: temperature, wind, humidity, rain and sun to a category such as cold, cool, mild, warm or hot. This is the baseline any model must beat.
- [ ] **APP** Feel over a time window: worst case, average or change through the day?
- [ ] **APP** Map feel to clothing categories.
- [ ] **APP** `GET /api/v1/recommendation`: location and time window in; feel, clothing and reasons out.
- [ ] **APP** Capture feedback ("too cold", "just right", what I wore). Needs storage and some form of user identity.

## Data and machine learning

- [ ] **ML** Explore `databse-backups.csv`: 50 weather readings labelled with clothing. 23 tshirt, 21 jacket, 4 jumper, 1 hoodie, 1 coat, so too few for most classes. Check units against Open-Meteo's before mixing them.
- [ ] **ML** Decide where data lives and how it is versioned. Rename the file.
- [ ] **ML** Build an evaluation harness: score the rule-based baseline on held-out data.
- [ ] **ML** First model (logistic regression or a small tree) against the baseline, once there is enough data.
- [ ] **ML** Personalise from feedback: start with a simple per-user offset.

## Infrastructure

- [ ] **INF** Review the CI role's AWS permissions. (private notes)
- [ ] **INF** Finish API authentication, starting from the `add-api-gateway-authorizer` branch. (private notes)
- [ ] **INF** Bring `oidc-terraform/` into the repo with remote state. (private notes)
- [ ] **INF** Commit `.terraform.lock.hcl` files; `.gitignore` hides them today.
- [ ] **INF** Lower the Lambda timeout from 900 seconds: API Gateway gives up after 30.
- [ ] **INF** Deploy images by commit SHA, not `latest`, so a rollback is possible.
- [ ] **INF** Add an approval step to the Terraform workflow.
- [ ] **INF** Set CORS origins per environment.
- [ ] **INF** Add security checks to CI: dependency audit, Terraform scan. (`TODO.md`)
- [ ] **INF** Separate dev and prod. (`TODO.md`)

## React Native app

- [ ] **APP** Revise or restart? The old app is React Native 0.62, last touched in November 2020. Suggest a restart, borrowing the design. (`TODO.md`)

## Decide

- [ ] Fold in the `claude-audit` findings. The branch on GitHub is identical to `main`, so they need pushing or finding first.
- [ ] Invariants. Candidates: the domain imports nothing from the API or adapters; tests never call the real Open-Meteo; every quantity carries a unit.
- [ ] Delete old branches: `ls`, `refactor/split-workflows-actions`, `infra/adding-api-key-clean-up`, `setup/infrastructure-oidc`. Check for unmerged work first.
