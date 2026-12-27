output "api_gateway_url" {
  description = "API Gateway endpoint URL"
  value       = module.gateway.invoke_url
}

output "ecr_repository_url" {
  description = "ECR repository URL"
  value       = module.registry.repository_url
}

output "lambda_function_name" {
  description = "Lambda function name"
  value       = module.lambda.function_name
}

output "cognito_user_pool_id" {
  description = "Cognito user pool ID"
  value       = module.auth.user_pool_id
}

output "cognito_client_id" {
  description = "Cognito app client ID"
  value       = module.auth.client_id
}

output "cognito_issuer" {
  description = "Cognito issuer URL"
  value       = module.auth.issuer
}
