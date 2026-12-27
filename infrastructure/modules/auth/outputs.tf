output "user_pool_id" {
  description = "Cognito user pool ID"
  value       = aws_cognito_user_pool.main.id
}

output "client_id" {
  description = "Client ID that tokens must be issued for"
  value       = aws_cognito_user_pool_client.main.id
}

output "issuer" {
  description = "URL of the token issuer"
  value       = "https://cognito-idp.${var.aws_region}.amazonaws.com/${aws_cognito_user_pool.main.id}"
}
