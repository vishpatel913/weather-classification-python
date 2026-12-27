# Split the Terraform into modules

**Status:** Complete
**Type:** Project
**Phases:** 2
**Depends on:** None
**Intent:** None

## Goal
Make `infrastructure/` easy to read and reuse, without changing anything that is running.

## Summary
- Forecasts work as before for signed-in users. It prepares for separate dev and prod environments.
- Slow requests give up sooner, and a flood of traffic can only cost so much.
- Pull requests with risky infrastructure changes now fail a check.

**Done when:** the modules are live, and Terraform created and destroyed nothing to get there.

## Context
- `infrastructure/main.tf` holds all 13 resources in one 189-line file. State is in S3.
- CI uses Terraform 1.5.0 (`TF_VERSION` in both `infrastructure-*.yml`); the laptop has 1.13.1.
- `infrastructure-plan.yml` plans on pull requests. Applying is manual, through
  `infrastructure-deploy.yml`, which doesn't stop for approval.
- `build-and-deploy.yml` relies on the names of the ECR repository and the Lambda function.

## Risk
Medium: a Terraform change to live resources. If a `moved` block is missing, Terraform would
delete and recreate that resource. Mitigation: never merge or apply Phase 1 unless the plan shows
0 to destroy and nothing to add but the health route.

## Changes

| Module | Resources |
| --- | --- |
| `infrastructure/modules/registry/` | ECR repository, lifecycle policy |
| `infrastructure/modules/lambda/` | function, role, basic policy attachment, log group |
| `infrastructure/modules/gateway/` | API, integration, three routes, JWT authorizer, stage, log group, Lambda permission |
| `infrastructure/modules/auth/` | Cognito user pool and app client |

- `infrastructure/main.tf` - backend, provider and the four module calls
- `infrastructure/moved.tf` - new. One `moved` block per live resource, 16 in all
- `infrastructure/outputs.tf` - same output names, which the deploy workflow reads, plus the
  Cognito ones
- `.github/workflows/infrastructure-*.yml` - `TF_VERSION` 1.13.1, with a matching
  `required_version`

## Phases

### Phase 1 - Restructure only - DONE (2026-12-27)
**Built by:** Claude (owner, 2026-12-27)
**Gate:** `terraform fmt -check -recursive` and `terraform validate` pass, and the plan on the
pull request shows 16 moved, 1 to add (the health route), 0 to destroy. After applying, a second plan shows no
changes and `/dev/api/health` returns 200.

### Phase 2 - Fix what the scan found - DONE (2026-12-27)
**Built by:** shared (owner, 2026-12-27). The owner sets the Lambda timeout and decides which
findings to skip; Claude writes the fixes and skip comments, and removes `--soft-fail`.
Also lowers `weather_api_timeout` in `app/config.py`, so the app can return its own error before
the Lambda is stopped, and caps the Lambda at 10 concurrent executions.
A separate pull request, because this one does change live settings. Go through the Checkov
findings (notes in `.caddis/backlog.private.md`), fix or skip each with a reason, lower the
Lambda timeout from 900 seconds to under API Gateway's 30, and remove `--soft-fail` from
`security-checks.yml`.
**Gate:** the Terraform scan passes without `--soft-fail`, and the plan shows only the intended
changes.

## Verification
1. The outputs are the same before and after
2. The app deploys through `build-and-deploy.yml` after the apply

## Decisions During Build
- 2026-12-27, Phase 1: each module also declares its AWS provider version and has its own
  `variables.tf` and `outputs.tf`. `required_version` is `~> 1.13.1`, so 1.13 patches only.
- 2026-12-27, Phase 1: rehearsed against a local fake AWS (moto). 13 moved, 0 to add,
  0 to destroy, same outputs. Without `moved.tf` the same plan destroys and recreates all 13.
- 2026-12-27, Phase 1: the first real plan showed 9 to destroy. Sign-in from the
  `add-api-gateway-authorizer` branch (commit `9155a65`) was live but never merged. An apply from
  `main` then removed the unused JWT secrets and the health route, and failed before Cognito.
- 2026-12-27, Phase 1: owner chose to keep sign-in. This branch adds the Cognito pool, client,
  authorizer and health route as they were live, and leaves the JWT secrets out because no code
  reads them. Most of Phase 1 of `project-api-authentication` is therefore done here.
- 2026-12-27, Phase 1: rehearsed again from that half-applied state. 16 moved, 1 to add,
  0 to destroy.
- 2026-12-27, Phase 1: applied from the branch, then merged. The owner reported that the plan
  (1 to add, 0 to change, 0 to destroy), the apply, the API and sign-in tests and the checks after
  merging all passed.
- Never apply a commit from before this merge: the old layout would recreate live resources.
- 2026-12-27, Phase 2: the owner agreed to skip 12 of the 13 findings, each with its reason beside the
  resource. The other, a concurrency limit, is set to 10 on this function only.
- 2026-12-27, Phase 2: owner added the app's Open-Meteo timeout to this phase, and chose 10 seconds
  for the app and 25 for the Lambda. Claude made both edits at the owner's request.

## What Was Built
- `infrastructure/` is split into four modules: registry, lambda, gateway and auth. The 16 live
  resources moved without being recreated.
- The Cognito sign-in that was live but unmerged is now in the code, with an open health route.
- Lambda timeout 25 seconds, Open-Meteo timeout 10 seconds, at most 10 Lambda copies at once.
- The Terraform scan fails on new findings. The 12 accepted ones have reasons beside the resource.

**Checks still to come:** the owner closed this just before merging Phase 2. At that point the local
checks had passed, and the Phase 2 pull request plan, apply and live checks had not been reported.

**Done when, not fully met:** nothing live was recreated by the split, but an apply from `main`
deleted the unused JWT secrets and the health route. The route was created again.

## Key Files
- `infrastructure/main.tf`, `infrastructure/moved.tf`, `infrastructure/modules/`
- `app/config.py`
- `.github/workflows/infrastructure-plan.yml`, `infrastructure-deploy.yml`, `security-checks.yml`

## Lessons Learned
- Read the real plan before trusting a rehearsal. The rehearsal copied `main`, and AWS had more.
- Applying an unmerged branch leaves AWS and `main` out of step, and the next apply undoes it.
- The deploy workflow applies without stopping, so the plan has to be read first.
