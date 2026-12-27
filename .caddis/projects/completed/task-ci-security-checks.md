# Add security checks to CI

**Status:** Complete
**Type:** Task

## Goal
Pull requests report known-vulnerable packages, risky Terraform and committed secrets.

## Change
- `.github/workflows/security-checks.yml` - new, on pull requests and weekly, read-only. Three
  jobs: pip-audit on `requirements.txt`, Checkov on the workflows and Terraform, gitleaks on the
  full history. Terraform findings are report-only until the modules work.

## Think about first
- Why run weekly as well as on pull requests?
- Which findings should block a merge, and which only warn?

Expect findings on day one. Record them in `.caddis/backlog.private.md`, not in the pull
request. Logs on a public repo are public too, so run each tool locally first.

## Verify
- A branch pinning a package version with a known vulnerability fails the check
- The same workflow passes once that is reverted

## Summary
- Known security problems are caught before they are merged.

## Outcome
Merged 2026-12-27. The package check failed on its first run and passed once `fastapi` and
`python-dotenv` were upgraded. The same PR fixed Lambda deploys, which Docker 29 on
`ubuntu-latest` had broken: images now build with `--provenance=false`.
