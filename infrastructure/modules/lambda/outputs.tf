output "function_name" {
  description = "Lambda function name"
  value       = aws_lambda_function.api.function_name
}

output "invoke_arn" {
  description = "ARN that API Gateway uses to call the function"
  value       = aws_lambda_function.api.invoke_arn
}
