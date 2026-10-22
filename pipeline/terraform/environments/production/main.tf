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

module "novapay_production" {
  source = "../../"

  environment         = "production"
  aws_region          = "ap-south-1"
  node_instance_types = ["c6i.2xlarge", "m6i.2xlarge"]
  node_desired_size   = 6
  node_min_size       = 3
  node_max_size       = 20
  db_instance_class   = "db.r6g.2xlarge"
}

output "eks_cluster_endpoint" {
  description = "Production EKS Cluster Endpoint"
  value       = module.novapay_production.eks_cluster_endpoint
}

output "database_endpoint" {
  description = "Production PostgreSQL Primary Endpoint"
  value       = module.novapay_production.database_endpoint
}
