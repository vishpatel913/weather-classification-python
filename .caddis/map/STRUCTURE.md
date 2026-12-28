<!-- caddis-map commit: 5cb9b9b -->
# weather-classification-python - Structure

> Generated with the Caddis map skill. The graph behind it: `python3 .caddis/bin/map.py`
> `uses <file>`, `deps <file>`, `reach <file>...`, `area <dir>`, `orphans [--json]`.

## Areas

| Area | What it is | Key files |
| --- | --- | --- |
| `app/routers` | HTTP endpoints, and who the signed-in user is | `v1/weather_router.py`, `base_router.py`, `dependencies.py` |
| `app/schemas` | Pydantic request, response and weather models | `weather_data.py`, `api/weather_response.py` |
| `app/services/weather` | Fetches, caches and maps Open-Meteo data | `service.py`, `api_client.py`, `mappers.py` |
| `app/services/classification` | Comfort calculator, a stub | `comfort_calculator/` |
| `app/domain` | Domain model, started, not wired in | `weather_forecast/model.py` |
| `app/adapters` | New Open-Meteo client, started, not wired in | `open_mateo_api/service.py` |
| `app/utils` | Joins metric values with their units | `metric_transformers.py` |
| `tests` | Unit and integration tests | `conftest.py`, `mocks/` |
| `infrastructure` | Terraform for ECR, Lambda, API Gateway, Cognito, logs | `main.tf`, `modules/` |
| `infrastructure-access` | Terraform for the GitHub Actions roles, applied by hand | `roles.tf`, `policies.tf` |
| `.github` | Checks, image deploy, Terraform plan and apply | `workflows/` |

## Entry points

- `app/main.py`: the FastAPI app, and `handler`, which the Lambda image runs
- `python -m app.main`: local server on 8080

## Hubs

`app/schemas/weather_data.py`, `app/services/weather/exceptions.py`, `app/config.py`,
`app/main.py`, `app/services/weather/models.py`.

## Main flows

A forecast request:
1. `app/routers/v1/weather_router.py` checks for a signed-in user (`dependencies.py`), validates the query
   and creates a `WeatherService`
2. `app/services/weather/service.py` builds the Open-Meteo parameters
3. `app/services/weather/api_client.py` checks the cache, or calls Open-Meteo
4. `app/services/weather/mappers.py` turns the JSON into `app/schemas/weather_data.py` models
5. The router wraps them in `WeatherForecastResponse`

A deploy: push to `main` -> `build-and-deploy.yml` -> checks -> image to ECR -> Lambda update.
Terraform is applied by starting `infrastructure-deploy.yml` by hand.

## Where new things go

| Adding | Goes in | Follow the pattern in |
| --- | --- | --- |
| An endpoint | `app/routers/v1/` | `weather_router.py` |
| A response shape | `app/schemas/api/` | `weather_response.py` |
| A unit test | `tests/unit/`, mirroring `app/` | `services/test_weather_mappers.py` |

Domain rules and adapters have no settled pattern yet; see the backlog.

## Gotchas

- `app/adapters/open_mateo_api/` and `app/domain/weather_forecast/` largely duplicate
  `app/services/weather/` and `app/schemas/weather_data.py`. The app uses the older ones.
- `comfort_calculator/factory.py` fails on import: the enum it needs is commented out in
  `app/models/weather_conditions.py`.
- `app/lambda.py` is not what Lambda runs; the Dockerfile uses `app.main.handler`.
