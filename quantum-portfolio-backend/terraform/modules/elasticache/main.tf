# ElastiCache Redis Module
# Provides managed Redis cluster for caching and session management

resource "aws_elasticache_subnet_group" "main" {
  name       = "${var.cluster_name}-redis-subnet-group"
  subnet_ids = var.subnet_ids
  
  tags = {
    Name        = "${var.cluster_name}-redis-subnet-group"
    Environment = var.environment
  }
}

resource "aws_security_group" "redis" {
  name_prefix = "${var.cluster_name}-redis-"
  vpc_id      = var.vpc_id
  
  ingress {
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = var.security_groups
  }
  
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
  
  tags = {
    Name        = "${var.cluster_name}-redis-sg"
    Environment = var.environment
  }
}

resource "aws_elasticache_parameter_group" "main" {
  family = "redis7"
  name   = "${var.cluster_name}-redis-parameter-group"
  
  parameter {
    name  = "maxmemory-policy"
    value = "allkeys-lru"
  }
  
  parameter {
    name  = "notify-keyspace-events"
    value = "Ex"
  }
  
  parameter {
    name  = "save"
    value = "900 1 300 10 60 10000"
  }
  
  tags = {
    Name        = "${var.cluster_name}-redis-parameter-group"
    Environment = var.environment
  }
}

# Redis Cluster
resource "aws_elasticache_cluster" "main" {
  cluster_id           = "${var.cluster_name}-redis"
  engine               = "redis"
  node_type            = var.node_type
  num_cache_nodes      = var.num_cache_nodes
  parameter_group_name = aws_elasticache_parameter_group.main.name
  port                 = 6379
  
  # Network configuration
  subnet_group_name          = aws_elasticache_subnet_group.main.name
  security_group_ids         = [aws_security_group.redis.id]
  
  # Security configuration
  at_rest_encryption_enabled = var.at_rest_encryption_enabled
  transit_encryption_enabled = var.transit_encryption_enabled
  
  # Backup configuration
  snapshot_retention_limit = var.snapshot_retention_limit
  snapshot_window         = var.snapshot_window
  
  # Maintenance configuration
  maintenance_window = var.maintenance_window
  
  # Tags
  tags = {
    Name        = "${var.cluster_name}-redis"
    Environment = var.environment
  }
}

# Redis Replication Group (for Multi-AZ)
resource "aws_elasticache_replication_group" "main" {
  count = var.multi_az_enabled ? 1 : 0
  
  replication_group_id          = "${var.cluster_name}-redis-replication"
  replication_group_description = "Redis replication group for ${var.cluster_name}"
  
  node_type = var.node_type
  port      = 6379
  
  # Network configuration
  subnet_group_name          = aws_elasticache_subnet_group.main.name
  security_group_ids         = [aws_security_group.redis.id]
  
  # Security configuration
  at_rest_encryption_enabled = var.at_rest_encryption_enabled
  transit_encryption_enabled = var.transit_encryption_enabled
  
  # Multi-AZ configuration
  automatic_failover_enabled = var.automatic_failover_enabled
  multi_az_enabled          = var.multi_az_enabled
  
  # Node configuration
  num_cache_clusters = var.num_cache_nodes
  
  # Parameter group
  parameter_group_name = aws_elasticache_parameter_group.main.name
  
  # Backup configuration
  snapshot_retention_limit = var.snapshot_retention_limit
  snapshot_window         = var.snapshot_window
  
  # Maintenance configuration
  maintenance_window = var.maintenance_window
  
  # Tags
  tags = {
    Name        = "${var.cluster_name}-redis-replication"
    Environment = var.environment
  }
}

# CloudWatch Alarms for Redis
resource "aws_cloudwatch_metric_alarm" "cpu_utilization" {
  alarm_name          = "${var.cluster_name}-redis-cpu-utilization"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "This metric monitors Redis CPU utilization"
  
  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main.id
  }
  
  alarm_actions = var.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "memory_utilization" {
  alarm_name          = "${var.cluster_name}-redis-memory-utilization"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "DatabaseMemoryUsagePercentage"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = "85"
  alarm_description   = "This metric monitors Redis memory utilization"
  
  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main.id
  }
  
  alarm_actions = var.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "connections" {
  alarm_name          = "${var.cluster_name}-redis-connections"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CurrConnections"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = "1000"
  alarm_description   = "This metric monitors Redis connections"
  
  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main.id
  }
  
  alarm_actions = var.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "cache_hits" {
  alarm_name          = "${var.cluster_name}-redis-cache-hits"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CacheHitRate"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = "0.8"
  alarm_description   = "This metric monitors Redis cache hit rate"
  
  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main.id
  }
  
  alarm_actions = var.alarm_actions
}

# Redis Snapshot for disaster recovery
resource "aws_elasticache_snapshot" "main" {
  replication_group_id = aws_elasticache_cluster.main.id
  snapshot_name        = "${var.cluster_name}-redis-snapshot-${formatdate("YYYY-MM-DD", timestamp())}"
  
  tags = {
    Name        = "${var.cluster_name}-redis-snapshot"
    Environment = var.environment
    Type        = "automated"
  }
}

# Outputs
output "redis_endpoint" {
  description = "Redis endpoint"
  value       = aws_elasticache_cluster.main.cache_nodes[0].address
}

output "redis_port" {
  description = "Redis port"
  value       = aws_elasticache_cluster.main.port
}

output "redis_url" {
  description = "Redis connection URL"
  value       = "redis://${aws_elasticache_cluster.main.cache_nodes[0].address}:${aws_elasticache_cluster.main.port}"
}

output "cluster_id" {
  description = "Redis cluster ID"
  value       = aws_elasticache_cluster.main.id
}

output "cluster_arn" {
  description = "Redis cluster ARN"
  value       = aws_elasticache_cluster.main.arn
}

output "security_group_id" {
  description = "Redis security group ID"
  value       = aws_security_group.redis.id
}

output "subnet_group_name" {
  description = "Redis subnet group name"
  value       = aws_elasticache_subnet_group.main.name
}

output "parameter_group_name" {
  description = "Redis parameter group name"
  value       = aws_elasticache_parameter_group.main.name
}

output "replication_group_endpoint" {
  description = "Redis replication group endpoint"
  value       = var.multi_az_enabled ? aws_elasticache_replication_group.main[0].primary_endpoint_address : null
}

output "replication_group_reader_endpoint" {
  description = "Redis replication group reader endpoint"
  value       = var.multi_az_enabled ? aws_elasticache_replication_group.main[0].reader_endpoint_address : null
} 
# Provides managed Redis cluster for caching and session management

resource "aws_elasticache_subnet_group" "main" {
  name       = "${var.cluster_name}-redis-subnet-group"
  subnet_ids = var.subnet_ids
  
  tags = {
    Name        = "${var.cluster_name}-redis-subnet-group"
    Environment = var.environment
  }
}

resource "aws_security_group" "redis" {
  name_prefix = "${var.cluster_name}-redis-"
  vpc_id      = var.vpc_id
  
  ingress {
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = var.security_groups
  }
  
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
  
  tags = {
    Name        = "${var.cluster_name}-redis-sg"
    Environment = var.environment
  }
}

resource "aws_elasticache_parameter_group" "main" {
  family = "redis7"
  name   = "${var.cluster_name}-redis-parameter-group"
  
  parameter {
    name  = "maxmemory-policy"
    value = "allkeys-lru"
  }
  
  parameter {
    name  = "notify-keyspace-events"
    value = "Ex"
  }
  
  parameter {
    name  = "save"
    value = "900 1 300 10 60 10000"
  }
  
  tags = {
    Name        = "${var.cluster_name}-redis-parameter-group"
    Environment = var.environment
  }
}

# Redis Cluster
resource "aws_elasticache_cluster" "main" {
  cluster_id           = "${var.cluster_name}-redis"
  engine               = "redis"
  node_type            = var.node_type
  num_cache_nodes      = var.num_cache_nodes
  parameter_group_name = aws_elasticache_parameter_group.main.name
  port                 = 6379
  
  # Network configuration
  subnet_group_name          = aws_elasticache_subnet_group.main.name
  security_group_ids         = [aws_security_group.redis.id]
  
  # Security configuration
  at_rest_encryption_enabled = var.at_rest_encryption_enabled
  transit_encryption_enabled = var.transit_encryption_enabled
  
  # Backup configuration
  snapshot_retention_limit = var.snapshot_retention_limit
  snapshot_window         = var.snapshot_window
  
  # Maintenance configuration
  maintenance_window = var.maintenance_window
  
  # Tags
  tags = {
    Name        = "${var.cluster_name}-redis"
    Environment = var.environment
  }
}

# Redis Replication Group (for Multi-AZ)
resource "aws_elasticache_replication_group" "main" {
  count = var.multi_az_enabled ? 1 : 0
  
  replication_group_id          = "${var.cluster_name}-redis-replication"
  replication_group_description = "Redis replication group for ${var.cluster_name}"
  
  node_type = var.node_type
  port      = 6379
  
  # Network configuration
  subnet_group_name          = aws_elasticache_subnet_group.main.name
  security_group_ids         = [aws_security_group.redis.id]
  
  # Security configuration
  at_rest_encryption_enabled = var.at_rest_encryption_enabled
  transit_encryption_enabled = var.transit_encryption_enabled
  
  # Multi-AZ configuration
  automatic_failover_enabled = var.automatic_failover_enabled
  multi_az_enabled          = var.multi_az_enabled
  
  # Node configuration
  num_cache_clusters = var.num_cache_nodes
  
  # Parameter group
  parameter_group_name = aws_elasticache_parameter_group.main.name
  
  # Backup configuration
  snapshot_retention_limit = var.snapshot_retention_limit
  snapshot_window         = var.snapshot_window
  
  # Maintenance configuration
  maintenance_window = var.maintenance_window
  
  # Tags
  tags = {
    Name        = "${var.cluster_name}-redis-replication"
    Environment = var.environment
  }
}

# CloudWatch Alarms for Redis
resource "aws_cloudwatch_metric_alarm" "cpu_utilization" {
  alarm_name          = "${var.cluster_name}-redis-cpu-utilization"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "This metric monitors Redis CPU utilization"
  
  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main.id
  }
  
  alarm_actions = var.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "memory_utilization" {
  alarm_name          = "${var.cluster_name}-redis-memory-utilization"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "DatabaseMemoryUsagePercentage"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = "85"
  alarm_description   = "This metric monitors Redis memory utilization"
  
  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main.id
  }
  
  alarm_actions = var.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "connections" {
  alarm_name          = "${var.cluster_name}-redis-connections"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CurrConnections"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = "1000"
  alarm_description   = "This metric monitors Redis connections"
  
  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main.id
  }
  
  alarm_actions = var.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "cache_hits" {
  alarm_name          = "${var.cluster_name}-redis-cache-hits"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CacheHitRate"
  namespace           = "AWS/ElastiCache"
  period              = "300"
  statistic           = "Average"
  threshold           = "0.8"
  alarm_description   = "This metric monitors Redis cache hit rate"
  
  dimensions = {
    CacheClusterId = aws_elasticache_cluster.main.id
  }
  
  alarm_actions = var.alarm_actions
}

# Redis Snapshot for disaster recovery
resource "aws_elasticache_snapshot" "main" {
  replication_group_id = aws_elasticache_cluster.main.id
  snapshot_name        = "${var.cluster_name}-redis-snapshot-${formatdate("YYYY-MM-DD", timestamp())}"
  
  tags = {
    Name        = "${var.cluster_name}-redis-snapshot"
    Environment = var.environment
    Type        = "automated"
  }
}

# Outputs
output "redis_endpoint" {
  description = "Redis endpoint"
  value       = aws_elasticache_cluster.main.cache_nodes[0].address
}

output "redis_port" {
  description = "Redis port"
  value       = aws_elasticache_cluster.main.port
}

output "redis_url" {
  description = "Redis connection URL"
  value       = "redis://${aws_elasticache_cluster.main.cache_nodes[0].address}:${aws_elasticache_cluster.main.port}"
}

output "cluster_id" {
  description = "Redis cluster ID"
  value       = aws_elasticache_cluster.main.id
}

output "cluster_arn" {
  description = "Redis cluster ARN"
  value       = aws_elasticache_cluster.main.arn
}

output "security_group_id" {
  description = "Redis security group ID"
  value       = aws_security_group.redis.id
}

output "subnet_group_name" {
  description = "Redis subnet group name"
  value       = aws_elasticache_subnet_group.main.name
}

output "parameter_group_name" {
  description = "Redis parameter group name"
  value       = aws_elasticache_parameter_group.main.name
}

output "replication_group_endpoint" {
  description = "Redis replication group endpoint"
  value       = var.multi_az_enabled ? aws_elasticache_replication_group.main[0].primary_endpoint_address : null
}

output "replication_group_reader_endpoint" {
  description = "Redis replication group reader endpoint"
  value       = var.multi_az_enabled ? aws_elasticache_replication_group.main[0].reader_endpoint_address : null
} 