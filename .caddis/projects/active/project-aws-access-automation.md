# Narrow the AWS roles and bring them into git

**Status:** Paused before Phase 1. Nothing is built and nothing in AWS has changed (2026-12-27)
**Type:** Project
**Phases:** 3
**Depends on:** None
**Intent:** None

## Pick up here
1. The owner reads this plan, and answers the one question left under Open Questions.
2. Run `/caddis:review project-aws-access-automation`. The first review found 9 blocking problems, and
   this version is the rewrite that answers them, so it needs a second look.
3. Do the owner checks at the start of Phase 1, then `/caddis:execute` Phase 1.

Keep `oidc-terraform/` until Phase 3 is finished: it holds the only copy of that stack's state. It is
untracked, so it exists only on the laptop.

## Goal
GitHub Actions uses roles that can do only their own job, defined in reviewed code with shared state.

## Summary
- Changes to cloud permissions become visible, reviewed and repeatable.
- A mistake or a break-in through one workflow can do much less damage.

**Done when:** every workflow uses a narrow role, the roles are in git, and the old role is gone.

## Learning
- **Practised:** OIDC trust policies, least privilege, remote state, splitting Terraform into stacks
- **Docs:**
  https://docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/configuring-openid-connect-in-amazon-web-services
  and https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_condition-keys.html
- **Think about while reviewing:**
  1. What stops a pipeline that can edit roles from giving itself more access?
  2. If the pipeline loses its role, how do you get back in?
  3. Which jobs need to write to AWS, and which only read?

## Context
- `oidc-terraform/` is applied by hand and isn't in git. It has no backend, provider or version block,
  and its lock file has AWS provider 6.12.0.
- `infrastructure/` uses AWS provider 5 and S3 state without locking. CI and the laptop both use
  Terraform 1.13.1.
- `infrastructure-deploy.yml` plans, saves the plan under `plans/` in the state bucket, waits for
  approval in the `infrastructure` environment, then applies it.
- `infrastructure-plan.yml` runs on pull requests, pushes to `main` and by hand.
- Every workflow reads one role from the `AWS_ROLE_ARN` secret.
- Cognito is live, so the pipeline has to manage it.
- The state bucket isn't managed by Terraform. Private details are in `.caddis/backlog.private.md`.

## Risk
High: IAM, and a mistake can lock the pipeline out. Mitigation: the owner's own AWS login is the way
back in, the new roles are added beside the old one, and the old one goes last.

**Reach:** no application code. All three AWS workflows and both Terraform stacks.

## Design
One role for each way a workflow can start, because that is what GitHub's token proves to AWS. A job
with an `environment:` is identified by that environment, not by its branch. Trust policies match the
whole subject with `StringEquals`, never a wildcard.

| Role | Subject, after `repo:<owner>/<repo>:` | Used by |
| --- | --- | --- |
| pull request | `pull_request` | plans on pull requests |
| main | `ref:refs/heads/main` | image deploys, and the plan before an approval |
| infrastructure | `environment:infrastructure` | the approved apply |

The environment subject says nothing about the branch, so the environment's own rules (a required
reviewer, `main` only) are what protect the infrastructure role.

### What each role needs
| Role | State bucket | Everything else |
| --- | --- | --- |
| pull request | list the bucket; read both state files | read the settings of everything both stacks manage |
| main | the same, plus write and delete the infrastructure lock file, and write `plans/*` | the same reads, plus log in to ECR, push to this repository, and update this function's code |
| infrastructure | read and write the infrastructure state and lock; read and delete `plans/*` | the same reads, plus change this app's resources |

- **Reads for a plan:** ECR repository, lifecycle policy and tags; Lambda function, versions, policy,
  concurrency and code signing; IAM roles, policies, attachments and the OIDC provider; log groups
  and tags; API Gateway `GET`; Cognito pool, MFA settings and client.
- **Actions that can't be limited to one resource (`*`):** `ecr:GetAuthorizationToken`,
  `logs:DescribeLogGroups`, and the log delivery actions that API Gateway access logs need.
- **API Gateway and Cognito** use generated IDs, so the infrastructure role is limited to the current
  API and user pool. Recreating either needs a role change first, which is a useful brake.
- **Lambda's own role:** the infrastructure role may attach only `AWSLambdaBasicExecutionRole`
  (condition on `iam:PolicyARN`), may pass the role only to Lambda (`iam:PassedToService`), and has no
  `iam:PutRolePolicy`. Otherwise it could use the function to gain more access.
- **No role can change the three pipeline roles or the OIDC provider.** The owner applies this stack
  from the laptop after the pull request is reviewed.
- **Saved plans:** the plan job passes the plan's SHA-256 to the apply job, which checks it before
  applying. The image deploy shares the main role, so the bucket alone doesn't prove that the plan is
  the approved one.

## Changes
- `infrastructure-access/` - new, from `oidc-terraform/main.tf`. S3 backend with key
  `states/access.tfstate` and `use_lockfile`, AWS provider `~> 6.0`, Terraform `~> 1.13.1`, the OIDC
  provider and the three roles
- `infrastructure/main.tf` - `use_lockfile` in the backend
- `infrastructure/.terraform.lock.hcl` - new to git, as is the one in `infrastructure-access/`
- `.gitignore` - `.terraform*` becomes `.terraform/`, and add `tfplan` and `*.tfplan`
- `.github/workflows/infrastructure-plan.yml` - pull requests only, with the pull request role and
  `-lock=false`. Also plans `infrastructure-access/`
- `.github/workflows/infrastructure-deploy.yml` - main role for `plan`, infrastructure role for
  `apply`, and the SHA-256 check
- `.github/workflows/build-and-deploy.yml` - main role
- `.github/workflows/security-checks.yml` - scan `infrastructure-access/` too
- `.caddis/map/STRUCTURE.md` - `oidc-terraform` becomes `infrastructure-access`

## Phases
Phases 1 and 2 run from the laptop. Their code is committed in Phase 3's pull request, once it no
longer describes the old role. Claude writes, and the owner runs every command that changes AWS.

### Phase 1 - Shared state
Owner checks first:
- [ ] Versioning is on for the state bucket: `aws s3api get-bucket-versioning --bucket <bucket>`
- [ ] The laptop's AWS login can manage IAM without using the GitHub role

Then:
1. Save the output of `terraform state list` in `oidc-terraform/`, and check `terraform plan` there
   shows no changes.
2. Copy `main.tf`, `.terraform.lock.hcl` and `terraform.tfstate` into `infrastructure-access/`. Leave
   the originals alone.
3. Add the backend, provider and version blocks. Use AWS provider 6: going back to 5 can make the
   state unreadable.
4. The owner runs `terraform init -migrate-state` in the new folder.

**Gate:** `terraform plan` in the new folder reports no changes, `terraform state list` matches the
saved list, and the bucket has versioning, encryption and public access blocked.
**Way back:** the original folder still works with its local state.

### Phase 2 - Narrow roles
1. Write the three roles beside the existing one.
2. Use `removed` blocks with `destroy = false` for the old role, its policy and the attachment, so the
   code forgets them without deleting them. They stay live as the fallback.
3. The owner reads the plan and applies it.

**Gate:**
- The plan adds only the new roles and policies, and destroys nothing. A second plan shows no changes
- No policy allows `*` or `<service>:*` as an action
- `aws accessanalyzer validate-policy` reports no errors or security warnings for each policy
- `checkov -d infrastructure-access` passes, with a reason beside each skip
- `aws iam simulate-principal-policy` allows every action listed for each role, and refuses
  `iam:PutRolePolicy` and changes to the pipeline roles

**Way back:** delete the new roles. Nothing uses them yet.

### Phase 3 - Switch the workflows
1. The owner adds three GitHub secrets: `AWS_ROLE_ARN_PULL_REQUEST`, `AWS_ROLE_ARN_MAIN` and
   `AWS_ROLE_ARN_INFRASTRUCTURE`. `AWS_ROLE_ARN` stays for now.
2. Point the workflows at the new roles, and add a `Project` tag to everything in `infrastructure/`
   with `default_tags`. It is a harmless real change that proves the infrastructure role can write.
3. Commit the stack.

**Gate:** on the pull request, both plans run with the pull request role. `infrastructure/` shows only
tag changes and `infrastructure-access/` shows none.

**After merging**, as tick boxes on the pull request:
- [ ] The image deploys with the main role
- [ ] The approved deploy applies the tags, and a second plan shows no changes
- [ ] `/dev/api/health` returns 200, and a signed-in forecast works
- [ ] A workflow on another branch is refused the main and infrastructure roles
- [ ] Then, and only then: delete the old role, its policy `github-actions-terraform-policy` and the
  `AWS_ROLE_ARN` secret, and delete `oidc-terraform/`

**Way back:** point the workflows at `AWS_ROLE_ARN` again. It works until the last tick box.

## Verification
1. No branch except `main` can use the main or infrastructure role
2. `terraform plan` reports no changes in both stacks
3. `git grep` finds no account IDs, keys or role ARNs in the change

## Open Questions
- **Is the `infrastructure` environment set to require the owner's review and allow only `main`?** On
  2026-12-27 a deploy from a branch was refused, which suggests the branch rule works. The reviewer
  still needs confirming.

## Decisions
- 2026-12-27: applying infrastructure waits for approval, as `infrastructure-deploy.yml` does.
- 2026-12-27: Claude writes every phase and the owner reviews. The owner runs every command that
  changes AWS.
- 2026-12-27: Cognito permissions are included now, because sign-in is already live.
- 2026-12-27: plans on `main` move to the deploy workflow only, because `infrastructure-plan.yml` can
  use just one role. Opening a pull request replaces manual plans from a branch.
- 2026-12-27: GitHub can't change these roles (owner). That needs a fourth, powerful role with a
  permissions boundary, its own protected environment and workflow, which adds more risk than it
  saves while the roles rarely change. Look at it again if changing them by hand becomes a chore.
