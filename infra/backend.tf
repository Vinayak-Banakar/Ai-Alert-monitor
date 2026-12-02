terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.74.0"
    }
  }

  backend "s3" {
    bucket       = "ai-alert-monitor-tfstate-413027378758-ap-south-1"
    key          = "ai-alert-monitor/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}