# Lambda: the function that runs the API, with its role and logs.

terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# Lambda execution role
resource "aws_iam_role" "lambda_role" {
  name = "${var.app_name}-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "lambda_basic" {
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
  role       = aws_iam_role.lambda_role.name
}

# Lambda function
resource "aws_lambda_function" "api" {
  # checkov:skip=CKV_AWS_50:Logs are enough to follow a single function
  # checkov:skip=CKV_AWS_116:Dead letter queues only apply to asynchronous calls
  # checkov:skip=CKV_AWS_117:Uses no private resources, and a VPC would need paid networking
  # checkov:skip=CKV_AWS_173:Holds no secrets, and AWS encrypts it already
  # checkov:skip=CKV_AWS_272:Lambda does not support code signing for container images
  function_name = var.app_name
  role          = aws_iam_role.lambda_role.arn

  package_type = "Image"
  image_uri    = var.image_uri

  # Seconds. Longer than the app waits for Open-Meteo, so the app can return its own error, and
  # shorter than API Gateway's 30, so a stuck request does not outlive its caller.
  timeout = 25

  # MB. Lambda gives a function more CPU as its memory goes up.
  memory_size = 1024

  # Runs at most 10 copies at once, which caps the cost of a traffic flood.
  # Requests over the limit are refused.
  reserved_concurrent_executions = 10

  environment {
    variables = {
      ENV = "production"
    }
  }

  depends_on = [
    aws_iam_role_policy_attachment.lambda_basic,
    aws_cloudwatch_log_group.lambda_logs,
  ]
}

# CloudWatch Log Group
resource "aws_cloudwatch_log_group" "lambda_logs" {
  # checkov:skip=CKV_AWS_338:Seven days covers recent debugging and keeps storage costs low
  # checkov:skip=CKV_AWS_158:Encrypted by AWS already, and our own key adds cost
  name              = "/aws/lambda/${var.app_name}"
  retention_in_days = 7
}
