# Manage AWS access roles through the pipeline

**Status:** Pending
**Type:** Project
**Phases:** 4
**Depends on:** None
**Intent:** None

## Goal
Change the roles GitHub Actions uses by merging a reviewed pull request, not by running
Terraform on a laptop.

## Summary
- Changes to cloud permissions become visible, reviewed and repeatable.

**Done when:** a pull request shows the planned permission change, merging it waits for the
owner's approval, and approving applies it.

## Learning
- **Practised:** OIDC trust policies, least privilege, permissions boundaries, remote state,
  splitting Terraform into stacks
- **Docs:**
  https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services
  and https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html
- **Answer before starting:**
  1. What stops a pipeline that can edit roles from giving itself more access?
  2. If the pipeline breaks its own role, how do you get back in?
  3. Which jobs need to write to AWS, and which only read?

## Context
- `oidc-terraform/` is applied by hand and isn't in git. It has no provider or version block, and
  its state is a file on the laptop.
- `infrastructure/` uses S3 state without locking, and Terraform 1.13.1 in CI and on the laptop.
- Infrastructure deploys save their plan in the state bucket, and apply it after approval in the
  `infrastructure` environment.
- Cognito is live, so the pipeline has to manage it from the start.
- Current details are in `.caddis/backlog.private.md`.

## Risk
High: IAM, and a mistake can lock the pipeline out. Mitigation: keep a local admin profile as
the way back in, add the new roles before removing the old one, and read every plan.

## Design
One role for each way a workflow can start, because that is what GitHub's token proves to AWS.
A job with an `environment:` is identified by that environment and no longer by its branch.

| Role | Token subject ends in | Used by | Can do |
| --- | --- | --- | --- |
| pull request | `pull_request` | plans on pull requests | read only, including state |
| main | `ref:refs/heads/main` | image deploys, and the plan before an approval | push images, update the function's code, read, save plans |
| infrastructure | `environment:infrastructure` | the approved apply | manage only this app's named resources |
| access | `environment:access` | the approved apply of this stack | manage only this project's roles, within a permissions boundary |

- **Boundary:** no role the pipeline creates or edits can exceed it, and the pipeline can't change
  the boundary itself. That change stays a rare manual step.
- **Lambda's own role:** the infrastructure role may attach only the basic execution policy to it, so
  it can't use the function to gain more access.
- **State:** each role reaches only the state files it needs. Only `main` can save a plan, so a pull
  request can't replace one that is waiting for approval.

## Changes
- `oidc-terraform/main.tf` becomes `infrastructure-access/`: provider, roles, policies,
  boundary, S3 backend with its own state key
- `infrastructure/main.tf` - turn on S3 state locking
- `.github/workflows/access.yml` - new. Plan on pull request, then plan, approve and apply from
  `main`, the same way as `infrastructure-deploy.yml`
- `.github/workflows/infrastructure-*.yml`, `build-and-deploy.yml` - use the new roles. Pull request
  plans run without a state lock, because their role can't write
- `.github/workflows/security-checks.yml` - scan the new folder too
- `.gitignore` - stop ignoring `.terraform.lock.hcl`, so CI and the laptop use the same provider

## Phases

Phases 1 and 2 run from the laptop. Their code is committed in Phase 3's pull request, once it is
safe to publish.

### Phase 1 - Shared state
Move the stack to `infrastructure-access/` and its state to S3 with locking. Keep a copy of the
local state until Phase 3 is done.
**Gate:** `terraform plan` reports no changes, `terraform state list` matches the list before
the move, and the bucket has versioning, encryption and public access blocked.

### Phase 2 - Narrow roles
Write the four roles and the boundary, and apply them beside the existing role. Use `removed` blocks
so the code forgets the existing role without deleting it: it stays as the fallback until Phase 4.
**Gate:** no policy statement has a wildcard action such as `iam:*`; IAM Access Analyzer's
policy validation reports no errors or security warnings; a second plan reports no changes, and the
existing role still works.

### Phase 3 - Switch the workflows
Move each workflow to its role, and commit the stack.
**Gate:** on the pull request, the plan runs with the pull request role and shows no changes.
**After merging:** the image deploys, an approved infrastructure deploy applies, and
`/dev/api/health` returns 200, all without the old role.

### Phase 4 - Automate and retire
Add `access.yml` and its protected environment, then delete the old role by hand.
**Gate:** the pull request shows the plan for a harmless tag change.
**After merging:** approving it applies the tag, and the old role no longer exists.

## Verification
1. A branch that isn't `main` can't assume the main, infrastructure or access role
2. The access role is refused when it tries to edit the boundary
3. `terraform plan` reports no changes in both stacks

## Open Questions
- Can manual plans from a branch go? Default: yes. Opening a pull request runs the same plan, and
  allowing any branch would need a wider trust rule.

## Decisions
- 2026-12-27: applying waits for approval, as `infrastructure-deploy.yml` does.
- 2026-12-27: Terraform is 1.13.1 everywhere, which supports S3 state locking.
- 2026-12-27: Cognito permissions are included now, because sign-in is already live.
