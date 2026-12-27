# weather-classification-python

A production weather API that turns live forecasts into how the day will feel and what to wear.
It runs on AWS Lambda (FastAPI, Terraform) and will serve a React Native app first, then other
apps, so keep the API stable, documented and easy to extend.

## Before you start

Read `.caddis/caddis.md` (commands, layers, invariants, risks, hard stops) before planning or
changing anything, and `.caddis/map/STRUCTURE.md` to find where things live.

## How work flows

- Ideas go in `.caddis/backlog.md`. Planned work is in `.caddis/projects/active/` and moves to
  `completed/` when done.
- Small, low-risk change: `/caddis:task`. Anything bigger: `/caddis:project`, then
  `/caddis:review`, then `/caddis:execute`.
- Hold every change to production standard: tested, typed, and safe to deploy, because merging
  to `main` deploys.

## Working together

- The owner is also using this project to learn Python, DDD, Terraform and ML, and writes the
  code in `app/`, `tests/` and `infrastructure/`. Plan, hint and review; write code there only
  when asked, or when a project says `**Builder:** claude`.
- This repo is public. Details of unfixed security gaps go in `.caddis/backlog.private.md`
  (gitignored), never in committed files.
