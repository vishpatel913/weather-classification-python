# Tells Terraform that these resources moved into modules, so it keeps the live ones.
# Without a block, Terraform would delete that resource and create it again.
# Safe to delete once this has been applied.

moved {
  from = aws_ecr_repository.api
  to   = module.registry.aws_ecr_repository.api
}

moved {
  from = aws_ecr_lifecycle_policy.api
  to   = module.registry.aws_ecr_lifecycle_policy.api
}

moved {
  from = aws_iam_role.lambda_role
  to   = module.lambda.aws_iam_role.lambda_role
}

moved {
  from = aws_iam_role_policy_attachment.lambda_basic
  to   = module.lambda.aws_iam_role_policy_attachment.lambda_basic
}

moved {
  from = aws_lambda_function.api
  to   = module.lambda.aws_lambda_function.api
}

moved {
  from = aws_cloudwatch_log_group.lambda_logs
  to   = module.lambda.aws_cloudwatch_log_group.lambda_logs
}

moved {
  from = aws_apigatewayv2_api.api
  to   = module.gateway.aws_apigatewayv2_api.api
}

moved {
  from = aws_apigatewayv2_integration.api
  to   = module.gateway.aws_apigatewayv2_integration.api
}

moved {
  from = aws_apigatewayv2_route.api
  to   = module.gateway.aws_apigatewayv2_route.api
}

moved {
  from = aws_apigatewayv2_route.app_root
  to   = module.gateway.aws_apigatewayv2_route.app_root
}

moved {
  from = aws_apigatewayv2_stage.api
  to   = module.gateway.aws_apigatewayv2_stage.api
}

moved {
  from = aws_cloudwatch_log_group.api_gateway_logs
  to   = module.gateway.aws_cloudwatch_log_group.api_gateway_logs
}

moved {
  from = aws_lambda_permission.api_gateway
  to   = module.gateway.aws_lambda_permission.api_gateway
}

moved {
  from = aws_cognito_user_pool.main
  to   = module.auth.aws_cognito_user_pool.main
}

moved {
  from = aws_cognito_user_pool_client.main
  to   = module.auth.aws_cognito_user_pool_client.main
}

moved {
  from = aws_apigatewayv2_authorizer.jwt
  to   = module.gateway.aws_apigatewayv2_authorizer.jwt
}
