# Add security checks to CI

**Status:** Pending
**Type:** Task
**Builder:** owner

## Goal
Pull requests report known-vulnerable packages, risky Terraform and committed secrets.

## Change
- `.github/workflows/security-checks.yml` - new, on pull requests and weekly, with read-only
  permissions. Three jobs: `pip-audit` on `requirements.txt`, a Terraform scan (Trivy or
  Checkov), and a secret scan (gitleaks)

## Think about first
- Why run weekly as well as on pull requests?
- Which findings should block a merge, and which only warn?
- Why pin third-party actions to a commit rather than a tag?

Expect findings on day one. Record them in `.caddis/backlog.private.md`, not in the pull
request. Logs on a public repo are public too, so run each tool locally first.

## Verify
- A branch pinning a package version with a known vulnerability fails the check
- The same workflow passes once that is reverted

## Summary
- Known security problems are caught before they are merged.
