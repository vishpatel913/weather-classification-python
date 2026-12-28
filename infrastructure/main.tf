terraform {
  # Keep in step with TF_VERSION in .github/workflows/infrastructure-*.yml
  required_version = "~> 1.13.1"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    encrypt      = true
    region       = "us-east-1"
    bucket       = "weather-terraform-state-files"
    key          = "states/terraform.tfstate"
    use_lockfile = true
  }
}

provider "aws" {
  region = var.aws_region

  # Added to every resource that supports tags, to show what belongs to this app
  default_tags {
    tags = {
      Project = var.app_name
    }
  }
}

# resource "aws_s3_bucket" "terraform_statefile_store" {
#   bucket = "weather-terraform-state-files"

#   lifecycle {
#     prevent_destroy = true
#   }
#   versioning {
#     enabled = true
#   }
# }

module "registry" {
  source = "./modules/registry"

  app_name = var.app_name
}

module "lambda" {
  source = "./modules/lambda"

  app_name  = var.app_name
  image_uri = "${module.registry.repository_url}:latest"
}

module "auth" {
  source = "./modules/auth"

  app_name   = var.app_name
  aws_region = var.aws_region
}

module "gateway" {
  source = "./modules/gateway"

  app_name             = var.app_name
  stage_name           = var.environment
  lambda_function_name = module.lambda.function_name
  lambda_invoke_arn    = module.lambda.invoke_arn
  jwt_audience         = module.auth.client_id
  jwt_issuer           = module.auth.issuer
}
