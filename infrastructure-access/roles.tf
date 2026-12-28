# Roles: one for each way a GitHub workflow can start, because that is what its token proves to AWS.

locals {
  repository  = "vishpatel913/weather-classification-python"
  role_prefix = "weather-api-github"

  # Each subject is matched in full, so no other branch, tag or environment can use the role
  role_subjects = {
    pull-request = ["pull_request"]
    main         = ["ref:refs/heads/main"]

    # GitHub ignores case in environment names but AWS does not, so both spellings are allowed.
    # The environment's own rules, a required reviewer and main only, protect this role.
    infrastructure = ["environment:infrastructure", "environment:Infrastructure"]
  }

  role_policies = {
    pull-request-app-read       = { role = "pull-request", policy = "app-read" }
    pull-request-access-read    = { role = "pull-request", policy = "access-read" }
    main-app-read               = { role = "main", policy = "app-read" }
    main-deploy                 = { role = "main", policy = "deploy" }
    infrastructure-app-read     = { role = "infrastructure", policy = "app-read" }
    infrastructure-app-change   = { role = "infrastructure", policy = "app-change" }
    infrastructure-state-change = { role = "infrastructure", policy = "state-change" }
  }
}

data "aws_iam_policy_document" "trust" {
  for_each = local.role_subjects

  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.github.arn]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:sub"
      values   = [for subject in each.value : "repo:${local.repository}:${subject}"]
    }
  }
}

resource "aws_iam_role" "github" {
  for_each = local.role_subjects

  name               = "${local.role_prefix}-${each.key}"
  description        = "GitHub Actions: ${each.key}"
  assume_role_policy = data.aws_iam_policy_document.trust[each.key].json
}

resource "aws_iam_policy" "github" {
  for_each = local.policies

  name        = "${local.role_prefix}-${each.key}"
  description = each.value.description
  policy      = each.value.json
}

resource "aws_iam_role_policy_attachment" "github" {
  for_each = local.role_policies

  role       = aws_iam_role.github[each.value.role].name
  policy_arn = aws_iam_policy.github[each.value.policy].arn
}
