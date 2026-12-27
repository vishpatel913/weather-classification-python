# Split weather into domain, port and adapter

**Status:** Pending
**Type:** Project
**Builder:** owner
**Phases:** 4
**Depends on:** task-hourly-forecast-length.md
**Intent:** None

## Goal
Give the weather code a domain that knows nothing about HTTP or Open-Meteo, so the feel and
clothing rules have a clean place to live.

## Summary
- Nothing changes for API users; this is groundwork for the clothing recommendation.

**Done when:** all three weather endpoints return the same JSON as before, and the weather
rules can be tested without the network.

## Learning
- **Practised:** entities and value objects, ports and adapters, dependency inversion, the
  anti-corruption layer, `typing.Protocol`, the decorator pattern
- **Docs:** https://docs.python.org/3/library/typing.html#typing.Protocol and
  https://www.cosmicpython.com/book/chapter_02_repository.html (a free DDD-in-Python book)
- **Answer before starting:**
  1. If Open-Meteo renamed `temperature_2m`, which files should change? Which change today?
  2. Is a forecast an entity or a value object? What would give it identity?
  3. Which layer should know that data was cached?

## Context
- `app/services/weather/` mixes three jobs: calling Open-Meteo (`api_client.py`), translating
  its JSON (`mappers.py`) and coordinating (`service.py`). The client also owns the cache.
- `app/schemas/weather_data.py` serves as both the domain model and the API response.
- The split was started in files not yet committed: `app/adapters/open_mateo_api/` (its
  `models.py` and `exceptions.py` are exact copies; the new part is a client without the
  cache) and `app/domain/weather_forecast/model.py` (renamed classes, still importing
  `app.schemas`). Commit each file in the phase that starts using it.

## Risk
Medium: it moves the code behind every endpoint. Mitigation: Phase 1 pins the responses
first, and each phase is its own commit.

## Changes

| File | Responsibility |
| --- | --- |
| `app/domain/weather_forecast/model.py` | `WeatherForecast`, `WeatherForecastDaily`, and the metric value objects |
| `app/domain/weather_forecast/ports.py` | New. `ForecastProvider` protocol: current, hourly and daily for a place |
| `app/domain/weather_forecast/exceptions.py` | New. What can go wrong, in domain terms |
| `app/adapters/open_meteo/` | Renamed from `open_mateo_api`. HTTP client, response types and mappers; implements the port |
| `app/adapters/forecast_cache.py` | New. Wraps any `ForecastProvider` and implements the same port |
| `app/services/weather/service.py` | Depends on the port, passed in to its constructor |
| `app/routers/v1/weather_router.py` | Creates the real provider; turns domain models into response schemas |
| `app/services/weather/{api_client,cache,mappers,models,exceptions}.py` | Moved, then deleted |

Reused: the existing mappers, cache logic, `metric_transformers.py` and all test payloads.

## Phases

### Phase 1 - Pin the current behaviour
Extend `tests/integration/` to compare the whole JSON body of `/current`, `/hourly` and
`/daily`, leaving out `timestamp`. No app code changes.
**Gate:** the new tests pass, and `git diff --stat` for the phase shows only `tests/`.

### Phase 2 - A domain that stands alone
Bring the metric value objects into the domain and remove its outward imports. Add a test that
fails if anything in `app/domain` imports `app.schemas`, `app.services`, `app.adapters`,
`app.routers`, `fastapi` or `httpx`.
**Gate:** that test passes, and fails when such an import is added.

### Phase 3 - The Open-Meteo adapter
Rename the folder, move the mappers in, return domain models and translate errors. Point the
service at it and delete the old copies.
**Gate:** Phase 1 tests pass unchanged, and `grep -rn "temperature_2m" app` finds matches only
in `app/adapters/open_meteo/`.

### Phase 4 - The port and the cache
Define `ForecastProvider`, inject it into the service, and move the cache into a wrapper shared
between requests.
**Gate:** service unit tests use a hand-written fake with no `patch`, and an integration test
shows two identical requests make one Open-Meteo call.

## Tests
1. The domain import rule
2. Mapping from Open-Meteo JSON, moved to `tests/unit/adapters/`
3. Cache wrapper: hit, expiry, different place, different length
4. Service with a fake provider

## Verification
1. `venv/bin/python -m pytest` and `venv/bin/python -m pylint app tests` pass
2. `venv/bin/python -m mypy app` reports fewer errors than before the project
3. `python3 .caddis/bin/map.py uses app/domain/weather_forecast/model.py` shows adapters,
   services and routers pointing at the domain

## Open Questions
- Pydantic or frozen dataclasses in the domain? Default: frozen dataclasses. They keep the
  domain free of frameworks and make the difference from API schemas obvious.
- Fix the 502 and 504 status codes here? Default: no, it stays in the backlog.
