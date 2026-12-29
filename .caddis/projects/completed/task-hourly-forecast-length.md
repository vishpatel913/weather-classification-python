# `/hourly` ignores `forecast_length`

**Status:** Complete
**Type:** Task

## Goal
`/api/v1/weather/hourly` requests the number of days the caller asked for, not always 3.

## Change
- `tests/unit/services/test_weather_service.py` - first, a test that fails today: call
  `get_hourly_weather` with a length other than 3 and check what the API client was asked for.
- `app/services/weather/service.py` - `get_hourly_weather` (line 112): fix how `params` is built.

Nothing else changes. Callers are the router and the unit tests.

## Think about first
- When a dict literal sets the same key twice, which value wins? Compare
  `get_daily_weather` with `get_hourly_weather`.
- Why did the existing tests miss this? The response's `forecast_length` comes from the query.
- Why is 3 a poor value to test with?

Docs: https://docs.python.org/3/reference/expressions.html#dictionary-displays and
https://docs.python.org/3/library/unittest.mock.html#unittest.mock.Mock.call_args

## Verify
- The new test fails before the fix, on the number of days, and passes after it
- `venv/bin/python -m pytest` and `venv/bin/python -m pylint app tests` pass
- `venv/bin/python -m mypy app` reports no more than 118 errors

## Summary
- Asking for an hourly forecast of 1 or 7 days now returns that many days.

## Outcome
Completed 2026-12-29. `DEFAULT_PARAMS` was spread after the caller's length and overwrote it, so it now
comes first, as in `get_daily_weather`. The new test failed for 1 and 7 days before the fix.
