# Sign-in for the API

**Status:** Complete
**Reviewed:** 2026-12-28
**Type:** Project
**Phases:** 3
**Depends on:** None
**Intent:** None

## Goal
Only people we allow can sign in, and the API knows which user each request comes from.

## Summary
- Users sign in before getting forecasts, which later makes personal advice possible.
- The owner decides who can have an account while the app is in development.

**Done when:** a request without a valid token is refused, one with a token works and the API knows who
sent it, only invited people can have an account, and the health check stays open.

## Learning
- **Practised:** JWT claims, Cognito user pools, FastAPI dependencies, testing with dependency overrides
- **Docs:** https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-jwt-authorizer.html
  and https://fastapi.tiangolo.com/tutorial/dependencies/
- **Answer before starting Phase 3:** API Gateway has already checked the token. What could go wrong if
  the app read the `Authorization` header itself without checking it again?

## Context
- Sign-in is live. `infrastructure/modules/auth/` has the Cognito pool and client, and
  `infrastructure/modules/gateway/` has the JWT authorizer. Every route needs a token except
  `GET /api/health`.
- Checked on 2026-12-28 against `dev`: health gives 200, and no token or a made-up one gives 401. Only
  invited people can have an account.
- Before Phase 3, the app didn't know who was calling.
- API Gateway passes the verified claims in the Lambda event, at `requestContext.authorizer.claims`. That
  is payload format 1.0, which the live integration uses. Most examples online show format 2.0, which has
  an extra `jwt` level. Mangum puts that event in `request.scope["aws.event"]`. The
  `sub` claim is the user's ID, and both ID and access tokens have it.
- Locally there is no gateway and no event.
- `add-api-gateway-authorizer` has nothing left to bring over. Notes: `.caddis/backlog.private.md`.

## Risk
High: authentication, and any Terraform change. Mitigation: `dev` only, refusals are tested first, and the
user pool is only updated, never replaced.

**Reach:** the weather routes, their integration tests, and the `auth` module. The response shape doesn't
change.

## Design
- **The gateway checks tokens and the app reads the result.** The app never decodes a token itself, so
  there is one place that decides whether a token is valid.
- **`get_current_user`** is a FastAPI dependency that returns a `CurrentUser` with an `id`, or gives 401. It
  is set on the whole weather router, so a new weather route can't forget it. If the gateway were ever
  misconfigured, the app would still refuse the request.
- **Local development:** `LOCAL_USER_ID` in `.env` stands in for a signed-in user. It is only used when
  there is no Lambda event, so it can't bypass sign-in once deployed, even if it is set there by mistake.
- **Privacy:** never log a token, a claim or an email.

## Changes
- `infrastructure/modules/auth/main.tf` - account rules and deletion protection
- `app/config.py` - `local_user_id`, empty by default
- `app/routers/dependencies.py` - new: `CurrentUser` and `get_current_user`
- `app/routers/v1/weather_router.py` - the dependency on the router
- `tests/conftest.py`, `tests/unit/routers/test_dependencies.py`, `tests/integration/` - a signed-in user
  for the existing tests, and the refusals
- `README.md` - running locally, and calling the deployed API with a test account

## Phases

### Phase 1 - Sign-in at the gateway - DONE (2026-12-27)
Built in `project-terraform-modules`: the user pool, client, authorizer and open health route.

### Phase 2 - Account rules - DONE (2026-12-28)
Suggested: Claude writes it, because it is a few lines of Terraform.
1. Only an admin can create accounts, until the app is ready for other people.
2. Passwords have at least 12 characters, with no rules about symbols or capitals. Length helps more, and
   those rules push people towards predictable passwords.
3. Turn on deletion protection for the user pool.
4. Add the README steps for creating a test account and getting a token.

**Gate:**
- The plan is 0 to add, 1 to change, 0 to destroy, and the change is the user pool. Stop if it says
  "must be replaced", because that deletes every account
- After the approved deploy, `aws cognito-idp sign-up` with the client ID and a 12-character password fails
  with `NotAuthorizedException`
- A test account made with the README steps gets a forecast
- A second plan shows no changes

**Way back:** revert the change and deploy again. Accounts are kept.

### Phase 3 - Know the user - DONE (2026-12-28)
Suggested: the owner writes it, with Claude hinting and reviewing, because dependencies are worth
practising and the later features build on them.
1. Write the tests below first.
2. Add the setting, `CurrentUser` and `get_current_user`, then put it on the weather router.
3. Add the local setup to the README.

**Gate:** the tests pass, lint and format pass, and there are no new type errors. With `LOCAL_USER_ID` set,
the local server gives a forecast. Without it, the server gives 401.
After the deploy, a valid token gives 200 from `dev`, because only that proves the claims are where the app
looks.

**Way back:** revert and merge, which deploys the previous code.

## Tests
Events in the tests use payload format 1.0. `conftest.py` clears `local_user_id` before every test, so a
developer's `.env` can't change the results.
- An event with a `sub` claim gives that user
- An event without claims, or with an empty `sub`, gives 401
- An event without claims gives 401 even when `LOCAL_USER_ID` is set
- No event gives the local user when it is set, and 401 when it isn't
- Each weather route gives 401 without a user, and health gives 200

## Verification
Against `dev`, after the last deploy:
1. No token, a made-up token and an expired token each give 401. Access tokens last 60 minutes
2. A valid token gives 200, and health gives 200 without one
3. `git grep` finds no keys, tokens or passwords in the change

## Out of Scope
- Calls from a web page. A browser's CORS check is refused at the gateway today, which doesn't affect a
  mobile app. Fix it when there is a web app, along with the allowed origins
- Sign-up and sign-in screens, which belong to the app
- Storing anything about users

## Decisions
- 2026-12-27: Cognito instead of an API key. Personal advice needs to know the user, and a key inside a
  mobile app can be extracted.
- 2026-12-28: accounts are invite-only for now (owner). There is no app to sign up from yet, and it keeps
  use and cost under control. Opening it later is a one-line change.
- 2026-12-28: Claude writes Phase 2 (owner).
- 2026-12-28: Claude writes Phase 3 and the owner reviews (owner).

## What Was Built
- Sign-in at the gateway with Cognito, with a health check that stays open.
- Invite-only accounts, passwords of at least 12 characters, and a user pool that can't be deleted by
  mistake.
- `get_current_user`, set on the whole weather router. It returns the user API Gateway verified, or 401.
- `LOCAL_USER_ID`, which stands in for a user on a local server and is ignored once deployed.
- README steps for running locally and for calling the deployed API.
- **Left for after the merge**, as tick boxes on the pull request: a valid token gives 200 and an expired
  one 401 from `dev`. Only the live API proves that the claims are where the app looks.

## Key Files
- `app/routers/dependencies.py` - who the user is
- `infrastructure/modules/auth/main.tf` - who can have an account
- `tests/integration/test_sign_in.py` - a gateway event through the Lambda entry point

## Lessons Learned
- API Gateway has two event formats, and they put the claims in different places. Changing
  `payload_format_version` breaks sign-in unless `dependencies.py` changes with it.
- A handler that needs the user takes `user: Annotated[CurrentUser, Depends(get_current_user)]`. FastAPI
  runs the dependency once per request, even though the router uses it too.
