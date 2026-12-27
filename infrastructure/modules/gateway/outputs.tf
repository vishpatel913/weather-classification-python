output "invoke_url" {
  description = "URL of the deployed stage"
  value       = aws_apigatewayv2_stage.api.invoke_url
}
