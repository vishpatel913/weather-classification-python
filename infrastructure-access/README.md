# AWS access for GitHub Actions

The roles GitHub workflows use to sign in to AWS. `roles.tf` says who can use each one, and
`policies.tf` says what it can do.

Workflows can't change these roles, so this folder is applied by hand, with an AWS login that can
manage IAM. Pull requests only show the plan.

## Adding a new kind of AWS resource

The deploy is refused if its role has no permission for the resource, so change the role first.

1. In `policies.tf`, add the read actions to `app_read` and the change actions to `app_change`,
   limited to the new resource.
2. Open a pull request and review the `infrastructure-access` plan.
3. Apply it from the repo root, before deploying `infrastructure/`:

   ```bash
   terraform -chdir=infrastructure-access init
   terraform -chdir=infrastructure-access plan -out=tfplan
   terraform -chdir=infrastructure-access apply tfplan
   ```

4. Merge, then deploy and approve:

   ```bash
   gh workflow run infrastructure-deploy.yml --ref main
   ```

Replacing the API or the user pool also needs a change here first, because the roles are limited to the
current ones.

## If a workflow is refused

- **"Not authorized to perform `sts:AssumeRoleWithWebIdentity`"**: the workflow started in a way the role
  doesn't trust, such as from another branch. See `role_subjects` in `roles.tf`.
- **`AccessDenied` on another action**: the role lacks that permission. Follow the steps above.

## If a role is renamed or recreated

Update its GitHub secret, for example:

```bash
terraform -chdir=infrastructure-access output -json role_arns | jq -r '.main' | gh secret set AWS_ROLE_ARN_MAIN
```

The others are `pull-request` (`AWS_ROLE_ARN_PULL_REQUEST`) and `infrastructure`
(`AWS_ROLE_ARN_INFRASTRUCTURE`). `pull-request` needs quotes in jq: `'."pull-request"'`.
