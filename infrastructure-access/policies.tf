# Policies: what each role may do, limited to this app's own resources.
# None of them can change the GitHub roles, so a workflow cannot give itself more access.

locals {
  app_name = "t-shirt-weather-api"
  region   = "us-east-1"
  account  = data.aws_caller_identity.current.account_id

  api_id       = split(".", trimprefix(data.terraform_remote_state.app.outputs.api_gateway_url, "https://"))[0]
  user_pool_id = data.terraform_remote_state.app.outputs.cognito_user_pool_id

  state_bucket = "arn:aws:s3:::weather-terraform-state-files"
  app_state    = "${local.state_bucket}/states/terraform.tfstate"
  access_state = "${local.state_bucket}/states/access.tfstate"
  saved_plans  = "${local.state_bucket}/plans/*"

  repository_arn  = "arn:aws:ecr:${local.region}:${local.account}:repository/${local.app_name}"
  function_arn    = "arn:aws:lambda:${local.region}:${local.account}:function:${local.app_name}"
  lambda_role_arn = "arn:aws:iam::${local.account}:role/${local.app_name}-lambda-role"
  user_pool_arn   = "arn:aws:cognito-idp:${local.region}:${local.account}:userpool/${local.user_pool_id}"
  api_arn         = "arn:aws:apigateway:${local.region}::/apis/${local.api_id}"

  log_group_arns = [
    "arn:aws:logs:${local.region}:${local.account}:log-group:/aws/lambda/${local.app_name}",
    "arn:aws:logs:${local.region}:${local.account}:log-group:/aws/apigateway/${local.app_name}",
  ]

  policies = {
    app-read = {
      description = "Read the app's Terraform state and settings, enough to plan"
      json        = data.aws_iam_policy_document.app_read.json
    }
    access-read = {
      description = "Read the GitHub roles and their Terraform state, enough to plan"
      json        = data.aws_iam_policy_document.access_read.json
    }
    deploy = {
      description = "Push an image, update the function's code, and save a plan for approval"
      json        = data.aws_iam_policy_document.deploy.json
    }
    app-change = {
      description = "Change the app's resources"
      json        = data.aws_iam_policy_document.app_change.json
    }
    state-change = {
      description = "Apply a saved plan and update the app's Terraform state"
      json        = data.aws_iam_policy_document.state_change.json
    }
  }
}

# Every role: enough for terraform init and plan in infrastructure/
data "aws_iam_policy_document" "app_read" {
  statement {
    sid       = "ListStateBucket"
    actions   = ["s3:ListBucket"]
    resources = [local.state_bucket]
  }

  statement {
    sid       = "ReadAppState"
    actions   = ["s3:GetObject"]
    resources = [local.app_state]
  }

  statement {
    sid = "ReadRegistry"
    actions = [
      "ecr:DescribeRepositories",
      "ecr:GetLifecyclePolicy",
      "ecr:ListTagsForResource",
    ]
    resources = [local.repository_arn]
  }

  statement {
    sid = "ReadFunction"
    actions = [
      "lambda:GetFunction",
      "lambda:GetFunctionCodeSigningConfig",
      "lambda:GetFunctionConcurrency",
      "lambda:GetFunctionConfiguration",
      "lambda:GetPolicy",
      "lambda:ListTags",
      "lambda:ListVersionsByFunction",
    ]
    resources = [local.function_arn, "${local.function_arn}:*"]
  }

  statement {
    sid = "ReadFunctionRole"
    actions = [
      "iam:GetRole",
      "iam:ListAttachedRolePolicies",
      "iam:ListRolePolicies",
    ]
    resources = [local.lambda_role_arn]
  }

  statement {
    sid       = "ReadLogTags"
    actions   = ["logs:ListTagsForResource"]
    resources = local.log_group_arns
  }

  # AWS only allows this action on every log group. It lists names and settings, not log lines.
  statement {
    sid       = "FindLogGroups"
    actions   = ["logs:DescribeLogGroups"]
    resources = ["*"]
  }

  statement {
    sid       = "ReadApi"
    actions   = ["apigateway:GET"]
    resources = [local.api_arn, "${local.api_arn}/*"]
  }

  statement {
    sid = "ReadUserPool"
    actions = [
      "cognito-idp:DescribeUserPool",
      "cognito-idp:DescribeUserPoolClient",
      "cognito-idp:GetUserPoolMfaConfig",
      "cognito-idp:ListTagsForResource",
    ]
    resources = [local.user_pool_arn]
  }
}

# Pull requests: enough to plan this folder as well
data "aws_iam_policy_document" "access_read" {
  statement {
    sid       = "ReadAccessState"
    actions   = ["s3:GetObject"]
    resources = [local.access_state]
  }

  statement {
    sid = "ReadGitHubRoles"
    actions = [
      "iam:GetRole",
      "iam:ListAttachedRolePolicies",
      "iam:ListRolePolicies",
    ]
    resources = ["arn:aws:iam::${local.account}:role/${local.role_prefix}-*"]
  }

  statement {
    sid       = "ReadGitHubPolicies"
    actions   = ["iam:GetPolicy", "iam:GetPolicyVersion"]
    resources = ["arn:aws:iam::${local.account}:policy/${local.role_prefix}-*"]
  }

  statement {
    sid       = "ReadGitHubLogin"
    actions   = ["iam:GetOpenIDConnectProvider"]
    resources = [aws_iam_openid_connect_provider.github.arn]
  }
}

# Main: deploys the app's image, and makes the plan that waits for approval
data "aws_iam_policy_document" "deploy" {
  # AWS only allows this action on every repository. It gives a login, not access to images.
  statement {
    sid       = "LogInToRegistry"
    actions   = ["ecr:GetAuthorizationToken"]
    resources = ["*"]
  }

  statement {
    sid = "PushImage"
    actions = [
      "ecr:BatchCheckLayerAvailability",
      "ecr:BatchGetImage",
      "ecr:CompleteLayerUpload",
      "ecr:GetDownloadUrlForLayer",
      "ecr:InitiateLayerUpload",
      "ecr:PutImage",
      "ecr:UploadLayerPart",
    ]
    resources = [local.repository_arn]
  }

  statement {
    sid       = "UpdateFunctionCode"
    actions   = ["lambda:UpdateFunctionCode"]
    resources = [local.function_arn]
  }

  statement {
    sid       = "SavePlan"
    actions   = ["s3:PutObject"]
    resources = [local.saved_plans]
  }

  statement {
    sid       = "LockAppState"
    actions   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"]
    resources = ["${local.app_state}.tflock"]
  }
}

# Infrastructure: the state files behind an approved apply
data "aws_iam_policy_document" "state_change" {
  statement {
    sid       = "WriteAppState"
    actions   = ["s3:PutObject"]
    resources = [local.app_state]
  }

  statement {
    sid       = "LockAppState"
    actions   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"]
    resources = ["${local.app_state}.tflock"]
  }

  statement {
    sid       = "UseSavedPlan"
    actions   = ["s3:GetObject", "s3:DeleteObject"]
    resources = [local.saved_plans]
  }
}

# Infrastructure: the app's resources behind an approved apply
data "aws_iam_policy_document" "app_change" {
  statement {
    sid = "ChangeRegistry"
    actions = [
      "ecr:BatchGetImage",
      "ecr:CreateRepository",
      "ecr:DeleteLifecyclePolicy",
      "ecr:DeleteRepository",
      "ecr:GetDownloadUrlForLayer",
      "ecr:GetRepositoryPolicy",
      "ecr:PutImageScanningConfiguration",
      "ecr:PutImageTagMutability",
      "ecr:PutLifecyclePolicy",
      "ecr:SetRepositoryPolicy",
      "ecr:TagResource",
      "ecr:UntagResource",
    ]
    resources = [local.repository_arn]
  }

  statement {
    sid = "ChangeFunction"
    actions = [
      "lambda:CreateFunction",
      "lambda:DeleteFunction",
      "lambda:DeleteFunctionConcurrency",
      "lambda:PutFunctionConcurrency",
      "lambda:RemovePermission",
      "lambda:TagResource",
      "lambda:UntagResource",
      "lambda:UpdateFunctionCode",
      "lambda:UpdateFunctionConfiguration",
    ]
    resources = [local.function_arn]
  }

  # Only API Gateway can be allowed to call the function
  statement {
    sid       = "AllowApiToCallFunction"
    actions   = ["lambda:AddPermission"]
    resources = [local.function_arn]

    condition {
      test     = "StringEquals"
      variable = "lambda:Principal"
      values   = ["apigateway.amazonaws.com"]
    }
  }

  statement {
    sid = "ChangeFunctionRole"
    actions = [
      "iam:CreateRole",
      "iam:DeleteRole",
      "iam:ListInstanceProfilesForRole",
      "iam:TagRole",
      "iam:UntagRole",
      "iam:UpdateAssumeRolePolicy",
      "iam:UpdateRole",
    ]
    resources = [local.lambda_role_arn]
  }

  # The function's role can only ever be given permission to write logs. Without this limit, the
  # pipeline could give the function more access than the pipeline has, then use it.
  statement {
    sid       = "AttachLoggingPolicyOnly"
    actions   = ["iam:AttachRolePolicy", "iam:DetachRolePolicy"]
    resources = [local.lambda_role_arn]

    condition {
      test     = "ArnEquals"
      variable = "iam:PolicyARN"
      values   = ["arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"]
    }
  }

  statement {
    sid       = "GiveRoleToLambdaOnly"
    actions   = ["iam:PassRole"]
    resources = [local.lambda_role_arn]

    condition {
      test     = "StringEquals"
      variable = "iam:PassedToService"
      values   = ["lambda.amazonaws.com"]
    }
  }

  statement {
    sid = "ChangeLogGroups"
    actions = [
      "logs:CreateLogGroup",
      "logs:DeleteLogGroup",
      "logs:DeleteRetentionPolicy",
      "logs:PutRetentionPolicy",
      "logs:TagResource",
      "logs:UntagResource",
    ]
    resources = concat(local.log_group_arns, [for arn in local.log_group_arns : "${arn}:*"])
  }

  # API Gateway needs these to send its access logs, and AWS only allows them on everything
  statement {
    sid = "DeliverApiLogs"
    actions = [
      "logs:CreateLogDelivery",
      "logs:DeleteLogDelivery",
      "logs:DescribeResourcePolicies",
      "logs:GetLogDelivery",
      "logs:ListLogDeliveries",
      "logs:PutResourcePolicy",
      "logs:UpdateLogDelivery",
    ]
    resources = ["*"]
  }

  # The API itself can be updated but not deleted, because a new one would have a different URL
  statement {
    sid       = "UpdateApi"
    actions   = ["apigateway:PATCH"]
    resources = [local.api_arn]
  }

  statement {
    sid = "ChangeApiParts"
    actions = [
      "apigateway:DELETE",
      "apigateway:PATCH",
      "apigateway:POST",
      "apigateway:PUT",
    ]
    resources = ["${local.api_arn}/*"]
  }

  # Tags have their own address in API Gateway, outside the API they belong to. This covers the tags
  # of every API in the region, but nothing else about them.
  statement {
    sid = "TagApi"
    actions = [
      "apigateway:DELETE",
      "apigateway:POST",
      "apigateway:PUT",
    ]
    resources = ["arn:aws:apigateway:${local.region}::/tags/*"]
  }

  # The user pool can be updated but not deleted, because deleting it deletes every user
  statement {
    sid = "ChangeUserPool"
    actions = [
      "cognito-idp:CreateUserPoolClient",
      "cognito-idp:DeleteUserPoolClient",
      "cognito-idp:SetUserPoolMfaConfig",
      "cognito-idp:TagResource",
      "cognito-idp:UntagResource",
      "cognito-idp:UpdateUserPool",
      "cognito-idp:UpdateUserPoolClient",
    ]
    resources = [local.user_pool_arn]
  }
}
