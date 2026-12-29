# T-Shirt Weather API

An API that turns weather forecasts into how the day will feel and what to wear. It is built with
FastAPI, gets its forecasts from [Open-Meteo](https://open-meteo.com/), and runs on AWS Lambda.

It serves current, hourly and daily forecasts today. Feel and clothing advice are still being built.

## Quick start

You need Python 3.13.

```bash
python3.13 -m venv venv
source venv/bin/activate
python -m pip install -r requirements-dev.txt
```

Weather endpoints need a signed-in user. Nobody can sign in to a local server, so `LOCAL_USER_ID`
stands in for one, and any value works. It has no effect once deployed.

```bash
echo "LOCAL_USER_ID=local-user" >> .env
python -m app.main
```

The server restarts when you change the code. Try it:

- Interactive docs: http://localhost:8080/dev/docs
- A forecast: http://localhost:8080/dev/api/v1/weather/current?latitude=51.5&longitude=-0.1

## Commands

Run these from the repo root with the virtual environment active.

| Task | Command |
| --- | --- |
| Run the server | `python -m app.main` |
| Run the server in Docker (needs `.env`) | `docker compose up --build` |
| Run all tests | `python -m pytest` |
| Run matching tests | `python -m pytest tests/unit -k mappers` |
| Measure test coverage | `python -m pytest --cov=app --cov-report=term-missing` |
| Lint | `python -m pylint app tests` |
| Check import order and style | `python -m ruff check app tests` |
| Fix import order and style | `python -m ruff check --fix app tests` |
| Format | `python -m ruff format app tests` |
| Check formatting | `python -m ruff format --check app tests` |
| Check types | `python -m mypy app` |
| Format Terraform | `terraform fmt -recursive` |

Format after fixing, because the fixes can leave untidy spacing. With the Ruff extension, VS Code formats
and sorts imports when you save.

Pull requests must pass the tests, Ruff and pylint. The type check still reports known errors, so aim to add no
new ones. Pull requests are also scanned for vulnerable packages, insecure configuration and committed
secrets.

## API

Paths start with `/dev/api`, both locally and when deployed.

| Endpoint | Returns |
| --- | --- |
| `GET /health` | Whether the service is up |
| `GET /v1/weather/current` | The weather now, and today's forecast |
| `GET /v1/weather/hourly` | An hour-by-hour forecast, for `forecast_length` days |
| `GET /v1/weather/daily` | A day-by-day forecast, for `forecast_length` days |

Weather endpoints need a `latitude` and `longitude`. `forecast_length` is optional, from 1 to 16. It
defaults to 7 for hourly and 3 for daily.

To create an account and call the deployed API, see [AUTH.md](AUTH.md).

## Project layout

| Folder | What it holds |
| --- | --- |
| `app/` | The API |
| `tests/` | Unit tests, which mirror `app/`, and integration tests, which call the endpoints |
| `infrastructure/` | Terraform for the API: Lambda, API Gateway, Cognito and the image registry |
| `infrastructure-access/` | Terraform for the AWS roles that GitHub Actions uses |
| `.caddis/` | Backlog, project plans and working notes |

[STRUCTURE.md](.caddis/map/STRUCTURE.md) goes into more detail, including where new code goes.

## Deployment

- **App:** merging to `main` runs the checks, then deploys to Lambda.
- **Infrastructure:** pull requests show the Terraform plan. After merging, start the deploy by hand, then
  review its plan and approve it in GitHub:

  ```bash
  gh workflow run infrastructure-deploy.yml --ref main
  ```

- **GitHub's access to AWS:** applied by hand. See the
  [infrastructure-access README](infrastructure-access/README.md).
