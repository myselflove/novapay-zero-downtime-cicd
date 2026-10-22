# ==============================================================================
# NovaPay Digital Bank - Production Cloud Infrastructure
# Managed Kubernetes (EKS), Aurora PostgreSQL Multi-AZ, ElastiCache Redis Cluster
# Regulatory Compliance: RBI Master Direction on IT Risk, PCI-DSS v4.0
# ==============================================================================

terraform {
  required_version = ">= 1.7.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.40"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.26"
    }
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project            = "NovaPay-Digital-Bank"
      Environment        = var.environment
      RegulatoryScope    = "RBI-PCI-DSS-CDE"
      ManagedBy          = "Terraform"
      DataClassification = "Restricted-Financial"
    }
  }
}

# ------------------------------------------------------------------------------
# 1. KMS Dedicated Banking Encryption Keys
# ------------------------------------------------------------------------------
resource "aws_kms_key" "novapay_kms" {
  description             = "KMS CMK for NovaPay ${var.environment} Envelope Encryption"
  deletion_window_in_days = 30
  enable_key_rotation     = true
}

resource "aws_kms_alias" "novapay_kms_alias" {
  name          = "alias/novapay-${var.environment}-key"
  target_key_id = aws_kms_key.novapay_kms.key_id
}

# ------------------------------------------------------------------------------
# 2. Managed Kubernetes Cluster (Amazon EKS 1.29+)
# ------------------------------------------------------------------------------
resource "aws_eks_cluster" "novapay_eks" {
  name     = "novapay-${var.environment}-cluster"
  role_arn = aws_iam_role.eks_cluster_role.arn
  version  = "1.29"

  vpc_config {
    subnet_ids              = var.private_subnet_ids
    endpoint_private_access = true
    endpoint_public_access  = false # Strict Zero-Trust: No public control plane endpoint in CDE
  }

  encryption_config {
    provider {
      key_arn = aws_kms_key.novapay_kms.arn
    }
    resources = ["secrets"]
  }

  depends_on = [
    aws_iam_role_policy_attachment.eks_cluster_policy
  ]
}

# Node Group with Dedicated Taints for Banking Workloads
resource "aws_eks_node_group" "novapay_nodes" {
  cluster_name    = aws_eks_cluster.novapay_eks.name
  node_group_name = "novapay-${var.environment}-apps"
  node_role_arn   = aws_iam_role.eks_node_role.arn
  subnet_ids      = var.private_subnet_ids

  scaling_config {
    desired_size = var.node_desired_size
    max_size     = var.node_max_size
    min_size     = var.node_min_size
  }

  instance_types = var.node_instance_types
  capacity_type  = "ON_DEMAND" # Production banking forbids SPOT instances for core transaction engines

  labels = {
    workload = "financial-transaction-engine"
    tier     = "application"
  }
}

# ------------------------------------------------------------------------------
# 3. PostgreSQL Database (Multi-AZ RDS with KMS Encryption)
# ------------------------------------------------------------------------------
resource "aws_db_instance" "novapay_postgres" {
  identifier             = "novapay-${var.environment}-db"
  allocated_storage      = 100
  max_allocated_storage  = 1000 # Auto-scaling storage
  engine                 = "postgres"
  engine_version         = "16.1"
  instance_class         = var.db_instance_class
  multi_az               = true # Mandatory High Availability across AZs
  storage_type           = "gp3"
  storage_encrypted      = true
  kms_key_id             = aws_kms_key.novapay_kms.arn
  username               = var.db_username
  password               = var.db_password
  db_subnet_group_name   = aws_db_subnet_group.novapay_db_subnet.name
  vpc_security_group_ids = [aws_security_group.db_sg.id]
  skip_final_snapshot    = var.environment != "production"
  deletion_protection    = var.environment == "production"

  backup_retention_period    = 35 # RBI 35-day continuous backup mandate
  backup_window              = "03:00-04:00"
  maintenance_window         = "Sun:04:30-Sun:05:30"
  auto_minor_version_upgrade = false # Governed upgrades only
}

resource "aws_db_subnet_group" "novapay_db_subnet" {
  name       = "novapay-${var.environment}-db-subnets"
  subnet_ids = var.database_subnet_ids
}

# ------------------------------------------------------------------------------
# 4. Redis Cluster (ElastiCache Redis 7 for Distributed Sessions)
# ------------------------------------------------------------------------------
resource "aws_elasticache_replication_group" "novapay_redis" {
  replication_group_id       = "novapay-${var.environment}-redis"
  description                = "Distributed session cache for zero-downtime blue-green switches"
  engine                     = "redis"
  engine_version             = "7.0"
  node_type                  = "cache.m6g.large"
  num_cache_clusters         = 3
  automatic_failover_enabled = true
  multi_az_enabled           = true
  transit_encryption_enabled = true # TLS 1.3 enforced
  at_rest_encryption_enabled = true
  kms_key_id                 = aws_kms_key.novapay_kms.arn
  subnet_group_name          = aws_elasticache_subnet_group.redis_subnets.name
  security_group_ids         = [aws_security_group.redis_sg.id]
}

resource "aws_elasticache_subnet_group" "redis_subnets" {
  name       = "novapay-${var.environment}-redis-subnets"
  subnet_ids = var.private_subnet_ids
}

# ------------------------------------------------------------------------------
# 5. Security Groups with Least Privilege (Zero-Trust Network Architecture)
# ------------------------------------------------------------------------------
resource "aws_security_group" "db_sg" {
  name        = "novapay-${var.environment}-db-sg"
  description = "Allow inbound PostgreSQL traffic strictly from EKS nodes"
  vpc_id      = var.vpc_id

  ingress {
    description     = "PostgreSQL from EKS node security group only"
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.eks_node_sg.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "redis_sg" {
  name        = "novapay-${var.environment}-redis-sg"
  description = "Allow inbound Redis traffic strictly from EKS nodes"
  vpc_id      = var.vpc_id

  ingress {
    description     = "Redis port 6379 from EKS nodes"
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = [aws_security_group.eks_node_sg.id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_security_group" "eks_node_sg" {
  name        = "novapay-${var.environment}-node-sg"
  description = "EKS node security group"
  vpc_id      = var.vpc_id
}

# ------------------------------------------------------------------------------
# 6. IAM Roles for Service Accounts (IRSA)
# ------------------------------------------------------------------------------
resource "aws_iam_role" "eks_cluster_role" {
  name = "novapay-${var.environment}-eks-cluster-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "eks.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "eks_cluster_policy" {
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSClusterPolicy"
  role       = aws_iam_role.eks_cluster_role.name
}

resource "aws_iam_role" "eks_node_role" {
  name = "novapay-${var.environment}-eks-node-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      }
    ]
  })
}
