variable "aws_region" {
  description = "AWS deployment region (India data residency: ap-south-1 Mumbai)"
  type        = string
  default     = "ap-south-1"
}

variable "environment" {
  description = "Target environment (dev, staging, preprod, production)"
  type        = string
  default     = "production"
}

variable "vpc_id" {
  description = "VPC ID where resources are deployed"
  type        = string
  default     = "vpc-0123456789abcdef0"
}

variable "private_subnet_ids" {
  description = "List of private subnet IDs for EKS and Redis"
  type        = list(string)
  default     = ["subnet-0a1b2c3d4e5f6g7h8", "subnet-1a2b3c4d5e6f7g8h9", "subnet-2a3b4c5d6e7f8g9h0"]
}

variable "database_subnet_ids" {
  description = "Subnet IDs for RDS database subnet group"
  type        = list(string)
  default     = ["subnet-3a4b5c6d7e8f9g0h1", "subnet-4a5b6c7d8e9f0g1h2"]
}

variable "node_desired_size" {
  type    = number
  default = 6
}

variable "node_min_size" {
  type    = number
  default = 3
}

variable "node_max_size" {
  type    = number
  default = 20
}

variable "node_instance_types" {
  type    = list(string)
  default = ["c6i.2xlarge", "m6i.2xlarge"]
}

variable "db_instance_class" {
  type    = string
  default = "db.r6g.2xlarge"
}

variable "db_username" {
  type      = string
  default   = "novapay_admin"
  sensitive = true
}

variable "db_password" {
  type      = string
  default   = "ChangeMeInProductionVault#2026"
  sensitive = true
}
