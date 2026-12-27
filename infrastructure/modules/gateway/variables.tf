variable "app_name" {
  description = "Application name, used to name the API and its log group"
  type        = string
}

variable "stage_name" {
  description = "Stage name, which is also the first part of the URL path"
  type        = string
}

variable "lambda_function_name" {
  description = "Function that API Gateway is allowed to call"
  type        = string
}

variable "lambda_invoke_arn" {
  description = "ARN used to call the function"
  type        = string
}

variable "jwt_audience" {
  description = "Client ID that tokens must be issued for"
  type        = string
}

variable "jwt_issuer" {
  description = "URL of the token issuer"
  type        = string
}
