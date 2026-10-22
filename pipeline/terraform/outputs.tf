output "eks_cluster_id" {
  description = "EKS Cluster Name"
  value       = aws_eks_cluster.novapay_eks.name
}

output "eks_cluster_endpoint" {
  description = "EKS Cluster Private API Endpoint"
  value       = aws_eks_cluster.novapay_eks.endpoint
}

output "database_endpoint" {
  description = "PostgreSQL Primary Endpoint"
  value       = aws_db_instance.novapay_postgres.endpoint
}

output "redis_primary_endpoint" {
  description = "ElastiCache Redis Primary Endpoint"
  value       = aws_elasticache_replication_group.novapay_redis.primary_endpoint_address
}

output "kms_key_arn" {
  description = "KMS Banking Encryption Key ARN"
  value       = aws_kms_key.novapay_kms.arn
}
