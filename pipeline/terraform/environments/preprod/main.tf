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

module "novapay_preprod" {
  source = "../../"

  environment         = "preprod"
  aws_region          = "ap-south-1"
  node_instance_types = ["m6i.xlarge"]
  node_desired_size   = 4
  node_min_size       = 3
  node_max_size       = 10
  db_instance_class   = "db.r6g.large"
}

output "eks_cluster_endpoint" {
  description = "Preprod EKS Cluster Endpoint"
  value       = module.novapay_preprod.eks_cluster_endpoint
}

output "database_endpoint" {
  description = "Preprod PostgreSQL Primary Endpoint"
  value       = module.novapay_preprod.database_endpoint
}
