variable "app_name" {
  description = "Application name, used to name the user pool and client"
  type        = string
}

variable "aws_region" {
  description = "AWS region, which is part of the issuer URL"
  type        = string
}
