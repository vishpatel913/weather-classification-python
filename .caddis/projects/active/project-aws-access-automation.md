# Manage AWS access roles through the pipeline

**Status:** Pending
**Type:** Project
**Builder:** owner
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
`oidc-terraform/` is applied by hand and isn't in git. `infrastructure/` already uses S3 state
and GitHub workflows. Current details are in `.caddis/backlog.private.md`.

## Risk
High: IAM, and a mistake can lock the pipeline out. Mitigation: keep a local admin profile as
the way back in, add the new roles before removing the old one, and read every plan.

## Design

| Role | Used by | Can be assumed from | Can do |
| --- | --- | --- | --- |
| plan | pull requests | this repo's pull requests | read only, plus state |
| deploy | image and infrastructure deploys | `main` | manage only this app's named resources |
| access | the access stack | the protected GitHub environment | manage only this project's roles, within a permissions boundary |

The boundary is the important part: no role the pipeline creates or edits can exceed it, and
the pipeline can't change the boundary itself. That change stays a rare manual step.

## Changes
- `oidc-terraform/main.tf` becomes `infrastructure-access/`: provider, roles, policies,
  boundary, S3 backend with its own state key
- `.github/workflows/access.yml` - new. Plan on pull request, apply on merge after approval
- `.github/workflows/infrastructure-*.yml`, `build-and-deploy.yml` - use the new roles
- `.gitignore` - stop ignoring `.terraform.lock.hcl`

## Phases

### Phase 1 - Shared state
Move the stack's state to S3 with locking, from the laptop. Commit no Terraform yet.
**Gate:** `terraform plan` reports no changes, `terraform state list` matches the list before
the move, and the bucket has versioning, encryption and public access blocked.

### Phase 2 - Narrow roles
Write the three roles and the boundary. Apply from the laptop beside the existing role.
**Gate:** no policy statement has a wildcard action such as `iam:*`; IAM Access Analyzer's
policy validation reports no errors or security warnings; a second plan reports no changes.

### Phase 3 - Switch the workflows
Move each workflow to its role and commit the stack, now safe to publish.
**Gate:** a pull request plans, a merge deploys, and `/dev/api/health` returns 200, all without
the old role.

### Phase 4 - Automate and retire
Add `access.yml` behind the protected environment, then remove the old role.
**Gate:** a harmless tag change goes from pull request to approval to applied, and the old
role no longer exists.

## Verification
1. A branch that isn't `main` can't assume the deploy or access role
2. The access role is refused when it tries to edit the boundary
3. `terraform plan` reports no changes in both stacks

## Open Questions
- Apply straight on merge, or wait for approval? Default: wait. It is one click, and GitHub
  offers required reviewers free on public repos.
- Which Terraform version? CI has 1.5.0, the laptop 1.13.1. Default: one recent version pinned
  everywhere, which also brings S3-native state locking.
- Set up Cognito permissions now? Default: add them with the authentication project.
