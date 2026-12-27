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
