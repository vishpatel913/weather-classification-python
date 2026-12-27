# Ask for approval before Terraform applies

**Status:** Complete
**Type:** Task
**Built by:** Claude, reviewed by the owner (owner, 2026-12-27)

## Goal
The deploy workflow stops after the plan, and applies exactly that plan once it is approved.

## Change
- GitHub settings - a new `infrastructure` environment, with the owner as required reviewer and
  only `main` allowed to deploy
- `.github/workflows/infrastructure-deploy.yml` - split the one job into `plan` and `apply`.
  `plan` saves its plan file to the private state bucket. `apply` waits for approval, then
  applies that file

## Think about first
- Each job starts on a new machine. What does `apply` have to set up again?
- Why apply the saved plan, rather than plan again after the approval?
- A plan file can hold secrets. Why not a workflow artifact, on a public repo?
- What should happen if two deploys are started at once?

Docs: https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments
and https://developer.hashicorp.com/terraform/tutorials/automation/automate-terraform

## Verify
- A deploy from `main` waits after the plan, and changes nothing until approved
- Rejecting it skips the apply
- Approving it applies the saved plan, and the outputs still print
- A deploy from another branch cannot reach the apply

## Summary
- Nobody can change the live infrastructure without seeing the plan and approving it.

## Outcome
Built 2026-12-27. Saving, fetching and applying a plan worked against a local fake AWS, and Terraform
refused to apply the same plan twice. The owner reported that the test run from the branch passed:
the plan completed and the apply was refused. The approve and reject runs need `main`, so they are
tick boxes on the pull request.
