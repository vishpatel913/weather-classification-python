# Separate dev and prod

**Status:** Pending
**Type:** Project
**Phases:** 3
**Depends on:** project-aws-access-automation.md, project-terraform-modules.md
**Intent:** None

## Goal
Try a change in dev, then promote exactly the same build to prod, with a way back.

## Summary
- New versions are tried out before they reach users, and a bad one can be undone quickly.

**Done when:** a merge updates dev, an approval sends that same version to prod, and the
previous version can be restored without rebuilding.

## Learning
- **Practised:** immutable artifacts, Terraform modules and variables, promotion, rollback
- **Docs:** https://docs.aws.amazon.com/lambda/latest/dg/configuration-aliases.html
- **Answer before starting:** why promote an image rather than rebuild it for prod?

## Context
- One environment exists, `dev`, and a push to `main` updates it with the `latest` image tag
- `/dev` is hard-coded in `app/main.py` (`root_path` and Mangum's base path)
- The image policy in `infrastructure/modules/registry/main.tf` keeps 3 images, which limits rollback

## Risk
Medium: Terraform and the deploy path. Mitigation: make dev repeatable before adding prod.

## Changes
- `app/config.py`, `app/main.py` - the stage comes from settings
- `infrastructure/` - per-environment names, state and CORS origins
- `.github/workflows/build-and-deploy.yml` - tag by commit, deploy dev, approve, deploy prod

## Phases

### Phase 1 - Deploy by commit
**Gate:** the running Lambda's image digest matches the tag of the merged commit, and
redeploying the previous tag restores the previous version.

### Phase 2 - Remove dev assumptions
**Gate:** `grep -rn '"/dev"' app` finds only the default setting, and tests pass with another
stage name.

### Phase 3 - Add prod
**Gate:** health returns 200 in both, and both report the same image digest after promotion.

## Verification
1. Merge a visible change, see it in dev only, approve, see it in prod
2. Roll prod back, then forward

## Open Questions
- One AWS account or two? Default: one, with separate names and state. Two is safer but more to
  run for a personal project.
- Create prod now? Default: do Phases 1 and 2, and wait for the app before Phase 3.
