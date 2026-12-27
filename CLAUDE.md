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

- Building is shared. Before each task or project phase, ask who writes it, the owner or Claude,
  and recommend one with a short reason: the owner for a new concept worth practising, Claude
  for repetitive, urgent or fiddly work.
- When Claude writes, work in small steps that are easy to review and explain the why. When the
  owner writes, hint and review only. Either way it should help the owner learn Python, DDD,
  Terraform and ML.
- This repo is public. Details of unfixed security gaps go in `.caddis/backlog.private.md`
  (gitignored), never in committed files.
