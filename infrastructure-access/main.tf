terraform {
  # Keep in step with TF_VERSION in .github/workflows/infrastructure-*.yml
  required_version = "~> 1.13.1"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }

  # Shares the bucket with infrastructure/, but has its own state file so that the app's
  # pipeline never writes to the state that defines its permissions
  backend "s3" {
    encrypt      = true
    region       = "us-east-1"
    bucket       = "weather-terraform-state-files"
    key          = "states/access.tfstate"
    use_lockfile = true
  }
}

provider "aws" {
  region = "us-east-1"
}

resource "aws_iam_openid_connect_provider" "github" {
  url            = "https://token.actions.githubusercontent.com"
  client_id_list = ["sts.amazonaws.com"]
}

data "aws_caller_identity" "current" {}

# The app's API and user pool have generated IDs, so they come from the app's own state
data "terraform_remote_state" "app" {
  backend = "s3"

  config = {
    region = "us-east-1"
    bucket = "weather-terraform-state-files"
    key    = "states/terraform.tfstate"
  }
}
