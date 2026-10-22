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

module "novapay_dev" {
  source = "../../"

  environment         = "dev"
  aws_region          = "ap-south-1"
  node_instance_types = ["t3.large"]
  node_desired_size   = 2
  node_min_size       = 1
  node_max_size       = 4
  db_instance_class   = "db.t4g.medium"
}

output "eks_cluster_endpoint" {
  description = "Dev EKS Cluster Endpoint"
  value       = module.novapay_dev.eks_cluster_endpoint
}

output "database_endpoint" {
  description = "Dev PostgreSQL Primary Endpoint"
  value       = module.novapay_dev.database_endpoint
}
