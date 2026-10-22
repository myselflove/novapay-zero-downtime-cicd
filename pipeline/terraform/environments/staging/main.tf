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
  region = "ap-south-1"
}

module "novapay_staging" {
  source = "../../"

  environment         = "staging"
  aws_region          = "ap-south-1"
  node_instance_types = ["m6i.large"]
  node_desired_size   = 3
  node_min_size       = 2
  node_max_size       = 6
  db_instance_class   = "db.t4g.large"
}

output "eks_cluster_endpoint" {
  description = "Staging EKS Cluster Endpoint"
  value       = module.novapay_staging.eks_cluster_endpoint
}

output "database_endpoint" {
  description = "Staging PostgreSQL Primary Endpoint"
  value       = module.novapay_staging.database_endpoint
}
