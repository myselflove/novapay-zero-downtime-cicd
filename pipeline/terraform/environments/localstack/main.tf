# ==============================================================================
# NovaPay LocalStack Testing Environment
# Enables zero-cost local Terraform testing against simulated AWS services
# ==============================================================================

terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.40"
    }
  }
}

provider "aws" {
  region                      = "ap-south-1"
  access_key                  = "mock_access_key"
  secret_key                  = "mock_secret_key"
  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true

  endpoints {
    kms        = "http://localhost:4566"
    ec2        = "http://localhost:4566"
    eks        = "http://localhost:4566"
    rds        = "http://localhost:4566"
    elasticache = "http://localhost:4566"
    iam        = "http://localhost:4566"
    s3         = "http://localhost:4566"
  }
}

module "novapay_localstack" {
  source = "../../"

  environment         = "localstack"
  aws_region          = "ap-south-1"
  node_instance_types = ["t3.medium"]
  node_desired_size   = 1
  node_min_size       = 1
  node_max_size       = 2
  db_instance_class   = "db.t4g.micro"
}

output "eks_cluster_endpoint" {
  description = "LocalStack EKS Cluster Endpoint"
  value       = module.novapay_localstack.eks_cluster_endpoint
}

output "database_endpoint" {
  description = "LocalStack PostgreSQL Primary Endpoint"
  value       = module.novapay_localstack.database_endpoint
}
