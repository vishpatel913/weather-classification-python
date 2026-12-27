# Sign-in for the API

**Status:** Pending
**Type:** Project
**Builder:** owner
**Phases:** 3
**Depends on:** project-aws-access-automation.md
**Intent:** None

## Goal
Only signed-in users can call the weather API, and each request says who the user is.

## Summary
- Users sign in before getting forecasts, which later makes personal advice possible.

**Done when:** a request without a valid token is refused, one with a token works, and the
health check stays open.

## Learning
- **Practised:** JWTs, Cognito user pools, API Gateway authorizers, FastAPI dependencies
- **Docs:** https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html
- **Answer before starting:** what does an API key tell you that a JWT doesn't, and the reverse?

## Context
The `add-api-gateway-authorizer` branch has a Cognito pool and a JWT authorizer in Terraform.
It is unfinished, and its last commit is only local. Notes: `.caddis/backlog.private.md`.

## Risk
High: authentication. Mitigation: `dev` only, and refusal cases are tested first.

## Changes
- `infrastructure/main.tf`, `outputs.tf` - user pool, client, authorizer, open health route
- `app/routers/` - a dependency that gives handlers the current user

## Phases

### Phase 1 - Salvage the branch
Bring over only what the JWT route needs, onto a fresh branch.
**Gate:** `terraform validate` passes and the plan adds only Cognito and authorizer resources.

### Phase 2 - Protect the routes
**Gate:** against `dev`, no token and an expired token give 401, a valid token gives 200, and
health gives 200 without one.

### Phase 3 - Know the user
Read the user ID from the verified claims API Gateway passes on.
**Gate:** unit tests cover a present and a missing user; local development has a documented way
to run without Cognito.

## Verification
1. The Phase 2 requests, repeated after a fresh deploy
2. `git grep` finds no keys, tokens or passwords in the change

## Open Questions
- Cognito or a plain API key? Default: Cognito. Personal advice needs to know the user, and a
  key inside a mobile app can be extracted.
