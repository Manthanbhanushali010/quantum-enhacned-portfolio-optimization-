# RDS PostgreSQL Module
# Provides managed PostgreSQL database with read replicas and high availability

resource "aws_db_subnet_group" "main" {
  name       = "${var.cluster_name}-rds-subnet-group"
  subnet_ids = var.subnet_ids
  
  tags = {
    Name        = "${var.cluster_name}-rds-subnet-group"
    Environment = var.environment
  }
}

resource "aws_security_group" "rds" {
  name_prefix = "${var.cluster_name}-rds-"
  vpc_id      = var.vpc_id
  
  ingress {
    from_port       = 5432
    to_port         = 5432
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
    Name        = "${var.cluster_name}-rds-sg"
    Environment = var.environment
  }
}

resource "aws_db_parameter_group" "main" {
  family = "postgres14"
  name   = "${var.cluster_name}-rds-parameter-group"
  
  parameter {
    name  = "log_connections"
    value = "1"
  }
  
  parameter {
    name  = "log_disconnections"
    value = "1"
  }
  
  parameter {
    name  = "log_min_duration_statement"
    value = "1000"
  }
  
  parameter {
    name  = "log_statement"
    value = "all"
  }
  
  parameter {
    name  = "shared_preload_libraries"
    value = "pg_stat_statements"
  }
  
  parameter {
    name  = "pg_stat_statements.track"
    value = "all"
  }
  
  tags = {
    Name        = "${var.cluster_name}-rds-parameter-group"
    Environment = var.environment
  }
}

resource "aws_db_option_group" "main" {
  name                     = "${var.cluster_name}-rds-option-group"
  engine_name              = "postgres"
  major_engine_version     = "14"
  
  tags = {
    Name        = "${var.cluster_name}-rds-option-group"
    Environment = var.environment
  }
}

# Main RDS Instance
resource "aws_db_instance" "main" {
  identifier = "${var.cluster_name}-rds-main"
  
  # Engine configuration
  engine         = "postgres"
  engine_version = "14.10"
  instance_class = var.instance_class
  
  # Storage configuration
  allocated_storage     = var.allocated_storage
  max_allocated_storage = var.allocated_storage * 2
  storage_type         = "gp3"
  storage_encrypted    = true
  
  # Database configuration
  db_name  = var.db_name
  username = var.db_username
  password = var.db_password
  port     = 5432
  
  # Network configuration
  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.rds.id]
  publicly_accessible    = false
  
  # Backup configuration
  backup_retention_period = var.backup_retention_period
  backup_window          = var.backup_window
  maintenance_window     = var.maintenance_window
  
  # Performance configuration
  performance_insights_enabled = true
  performance_insights_retention_period = 7
  
  # Monitoring configuration
  monitoring_interval = 60
  monitoring_role_arn = aws_iam_role.rds_monitoring.arn
  
  # Security configuration
  deletion_protection = var.deletion_protection
  skip_final_snapshot = false
  final_snapshot_identifier = "${var.cluster_name}-rds-final-snapshot"
  
  # Parameter and option groups
  parameter_group_name = aws_db_parameter_group.main.name
  option_group_name    = aws_db_option_group.main.name
  
  # Multi-AZ configuration
  multi_az = var.multi_az
  
  # Tags
  tags = {
    Name        = "${var.cluster_name}-rds-main"
    Environment = var.environment
    Type        = "main"
  }
}

# Read Replicas
resource "aws_db_instance" "read_replicas" {
  count = var.read_replicas
  
  identifier = "${var.cluster_name}-rds-replica-${count.index + 1}"
  
  # Replica configuration
  replicate_source_db = aws_db_instance.main.identifier
  
  # Engine configuration
  engine         = "postgres"
  engine_version = "14.10"
  instance_class = var.instance_class
  
  # Storage configuration
  allocated_storage     = var.allocated_storage
  max_allocated_storage = var.allocated_storage * 2
  storage_type         = "gp3"
  storage_encrypted    = true
  
  # Network configuration
  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.rds.id]
  publicly_accessible    = false
  
  # Backup configuration
  backup_retention_period = 0  # Read replicas don't need backups
  skip_final_snapshot     = true
  
  # Performance configuration
  performance_insights_enabled = true
  performance_insights_retention_period = 7
  
  # Monitoring configuration
  monitoring_interval = 60
  monitoring_role_arn = aws_iam_role.rds_monitoring.arn
  
  # Security configuration
  deletion_protection = var.deletion_protection
  
  # Parameter and option groups
  parameter_group_name = aws_db_parameter_group.main.name
  option_group_name    = aws_db_option_group.main.name
  
  # Multi-AZ configuration
  multi_az = var.multi_az
  
  # Tags
  tags = {
    Name        = "${var.cluster_name}-rds-replica-${count.index + 1}"
    Environment = var.environment
    Type        = "replica"
  }
}

# IAM Role for RDS Monitoring
resource "aws_iam_role" "rds_monitoring" {
  name = "${var.cluster_name}-rds-monitoring-role"
  
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "monitoring.rds.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "rds_monitoring" {
  role       = aws_iam_role.rds_monitoring.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonRDSEnhancedMonitoringRole"
}

# CloudWatch Alarms for RDS
resource "aws_cloudwatch_metric_alarm" "cpu_utilization" {
  alarm_name          = "${var.cluster_name}-rds-cpu-utilization"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "This metric monitors RDS CPU utilization"
  
  dimensions = {
    DBInstanceIdentifier = aws_db_instance.main.identifier
  }
  
  alarm_actions = var.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "free_storage_space" {
  alarm_name          = "${var.cluster_name}-rds-free-storage-space"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "FreeStorageSpace"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = "1000000000"  # 1 GB in bytes
  alarm_description   = "This metric monitors RDS free storage space"
  
  dimensions = {
    DBInstanceIdentifier = aws_db_instance.main.identifier
  }
  
  alarm_actions = var.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "database_connections" {
  alarm_name          = "${var.cluster_name}-rds-database-connections"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "DatabaseConnections"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "This metric monitors RDS database connections"
  
  dimensions = {
    DBInstanceIdentifier = aws_db_instance.main.identifier
  }
  
  alarm_actions = var.alarm_actions
}

# RDS Event Subscription
resource "aws_db_event_subscription" "main" {
  name      = "${var.cluster_name}-rds-events"
  sns_topic = var.sns_topic_arn
  
  source_type = "db-instance"
  source_ids  = [aws_db_instance.main.id]
  
  event_categories = [
    "availability",
    "deletion",
    "failover",
    "failure",
    "low storage",
    "maintenance",
    "notification",
    "read replica",
    "recovery",
    "restoration"
  ]
  
  tags = {
    Name        = "${var.cluster_name}-rds-events"
    Environment = var.environment
  }
}

# RDS Snapshot for disaster recovery
resource "aws_db_snapshot" "main" {
  db_instance_identifier = aws_db_instance.main.identifier
  db_snapshot_identifier = "${var.cluster_name}-rds-snapshot-${formatdate("YYYY-MM-DD", timestamp())}"
  
  tags = {
    Name        = "${var.cluster_name}-rds-snapshot"
    Environment = var.environment
    Type        = "automated"
  }
}

# Outputs
output "cluster_endpoint" {
  description = "RDS cluster endpoint"
  value       = aws_db_instance.main.endpoint
}

output "cluster_identifier" {
  description = "RDS cluster identifier"
  value       = aws_db_instance.main.identifier
}

output "cluster_arn" {
  description = "RDS cluster ARN"
  value       = aws_db_instance.main.arn
}

output "read_replica_endpoints" {
  description = "Read replica endpoints"
  value       = aws_db_instance.read_replicas[*].endpoint
}

output "security_group_id" {
  description = "RDS security group ID"
  value       = aws_security_group.rds.id
}

output "subnet_group_name" {
  description = "RDS subnet group name"
  value       = aws_db_subnet_group.main.name
}

output "parameter_group_name" {
  description = "RDS parameter group name"
  value       = aws_db_parameter_group.main.name
}

output "option_group_name" {
  description = "RDS option group name"
  value       = aws_db_option_group.main.name
} 
# Provides managed PostgreSQL database with read replicas and high availability

resource "aws_db_subnet_group" "main" {
  name       = "${var.cluster_name}-rds-subnet-group"
  subnet_ids = var.subnet_ids
  
  tags = {
    Name        = "${var.cluster_name}-rds-subnet-group"
    Environment = var.environment
  }
}

resource "aws_security_group" "rds" {
  name_prefix = "${var.cluster_name}-rds-"
  vpc_id      = var.vpc_id
  
  ingress {
    from_port       = 5432
    to_port         = 5432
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
    Name        = "${var.cluster_name}-rds-sg"
    Environment = var.environment
  }
}

resource "aws_db_parameter_group" "main" {
  family = "postgres14"
  name   = "${var.cluster_name}-rds-parameter-group"
  
  parameter {
    name  = "log_connections"
    value = "1"
  }
  
  parameter {
    name  = "log_disconnections"
    value = "1"
  }
  
  parameter {
    name  = "log_min_duration_statement"
    value = "1000"
  }
  
  parameter {
    name  = "log_statement"
    value = "all"
  }
  
  parameter {
    name  = "shared_preload_libraries"
    value = "pg_stat_statements"
  }
  
  parameter {
    name  = "pg_stat_statements.track"
    value = "all"
  }
  
  tags = {
    Name        = "${var.cluster_name}-rds-parameter-group"
    Environment = var.environment
  }
}

resource "aws_db_option_group" "main" {
  name                     = "${var.cluster_name}-rds-option-group"
  engine_name              = "postgres"
  major_engine_version     = "14"
  
  tags = {
    Name        = "${var.cluster_name}-rds-option-group"
    Environment = var.environment
  }
}

# Main RDS Instance
resource "aws_db_instance" "main" {
  identifier = "${var.cluster_name}-rds-main"
  
  # Engine configuration
  engine         = "postgres"
  engine_version = "14.10"
  instance_class = var.instance_class
  
  # Storage configuration
  allocated_storage     = var.allocated_storage
  max_allocated_storage = var.allocated_storage * 2
  storage_type         = "gp3"
  storage_encrypted    = true
  
  # Database configuration
  db_name  = var.db_name
  username = var.db_username
  password = var.db_password
  port     = 5432
  
  # Network configuration
  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.rds.id]
  publicly_accessible    = false
  
  # Backup configuration
  backup_retention_period = var.backup_retention_period
  backup_window          = var.backup_window
  maintenance_window     = var.maintenance_window
  
  # Performance configuration
  performance_insights_enabled = true
  performance_insights_retention_period = 7
  
  # Monitoring configuration
  monitoring_interval = 60
  monitoring_role_arn = aws_iam_role.rds_monitoring.arn
  
  # Security configuration
  deletion_protection = var.deletion_protection
  skip_final_snapshot = false
  final_snapshot_identifier = "${var.cluster_name}-rds-final-snapshot"
  
  # Parameter and option groups
  parameter_group_name = aws_db_parameter_group.main.name
  option_group_name    = aws_db_option_group.main.name
  
  # Multi-AZ configuration
  multi_az = var.multi_az
  
  # Tags
  tags = {
    Name        = "${var.cluster_name}-rds-main"
    Environment = var.environment
    Type        = "main"
  }
}

# Read Replicas
resource "aws_db_instance" "read_replicas" {
  count = var.read_replicas
  
  identifier = "${var.cluster_name}-rds-replica-${count.index + 1}"
  
  # Replica configuration
  replicate_source_db = aws_db_instance.main.identifier
  
  # Engine configuration
  engine         = "postgres"
  engine_version = "14.10"
  instance_class = var.instance_class
  
  # Storage configuration
  allocated_storage     = var.allocated_storage
  max_allocated_storage = var.allocated_storage * 2
  storage_type         = "gp3"
  storage_encrypted    = true
  
  # Network configuration
  db_subnet_group_name   = aws_db_subnet_group.main.name
  vpc_security_group_ids = [aws_security_group.rds.id]
  publicly_accessible    = false
  
  # Backup configuration
  backup_retention_period = 0  # Read replicas don't need backups
  skip_final_snapshot     = true
  
  # Performance configuration
  performance_insights_enabled = true
  performance_insights_retention_period = 7
  
  # Monitoring configuration
  monitoring_interval = 60
  monitoring_role_arn = aws_iam_role.rds_monitoring.arn
  
  # Security configuration
  deletion_protection = var.deletion_protection
  
  # Parameter and option groups
  parameter_group_name = aws_db_parameter_group.main.name
  option_group_name    = aws_db_option_group.main.name
  
  # Multi-AZ configuration
  multi_az = var.multi_az
  
  # Tags
  tags = {
    Name        = "${var.cluster_name}-rds-replica-${count.index + 1}"
    Environment = var.environment
    Type        = "replica"
  }
}

# IAM Role for RDS Monitoring
resource "aws_iam_role" "rds_monitoring" {
  name = "${var.cluster_name}-rds-monitoring-role"
  
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "monitoring.rds.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "rds_monitoring" {
  role       = aws_iam_role.rds_monitoring.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonRDSEnhancedMonitoringRole"
}

# CloudWatch Alarms for RDS
resource "aws_cloudwatch_metric_alarm" "cpu_utilization" {
  alarm_name          = "${var.cluster_name}-rds-cpu-utilization"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "CPUUtilization"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "This metric monitors RDS CPU utilization"
  
  dimensions = {
    DBInstanceIdentifier = aws_db_instance.main.identifier
  }
  
  alarm_actions = var.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "free_storage_space" {
  alarm_name          = "${var.cluster_name}-rds-free-storage-space"
  comparison_operator = "LessThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "FreeStorageSpace"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = "1000000000"  # 1 GB in bytes
  alarm_description   = "This metric monitors RDS free storage space"
  
  dimensions = {
    DBInstanceIdentifier = aws_db_instance.main.identifier
  }
  
  alarm_actions = var.alarm_actions
}

resource "aws_cloudwatch_metric_alarm" "database_connections" {
  alarm_name          = "${var.cluster_name}-rds-database-connections"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = "2"
  metric_name         = "DatabaseConnections"
  namespace           = "AWS/RDS"
  period              = "300"
  statistic           = "Average"
  threshold           = "80"
  alarm_description   = "This metric monitors RDS database connections"
  
  dimensions = {
    DBInstanceIdentifier = aws_db_instance.main.identifier
  }
  
  alarm_actions = var.alarm_actions
}

# RDS Event Subscription
resource "aws_db_event_subscription" "main" {
  name      = "${var.cluster_name}-rds-events"
  sns_topic = var.sns_topic_arn
  
  source_type = "db-instance"
  source_ids  = [aws_db_instance.main.id]
  
  event_categories = [
    "availability",
    "deletion",
    "failover",
    "failure",
    "low storage",
    "maintenance",
    "notification",
    "read replica",
    "recovery",
    "restoration"
  ]
  
  tags = {
    Name        = "${var.cluster_name}-rds-events"
    Environment = var.environment
  }
}

# RDS Snapshot for disaster recovery
resource "aws_db_snapshot" "main" {
  db_instance_identifier = aws_db_instance.main.identifier
  db_snapshot_identifier = "${var.cluster_name}-rds-snapshot-${formatdate("YYYY-MM-DD", timestamp())}"
  
  tags = {
    Name        = "${var.cluster_name}-rds-snapshot"
    Environment = var.environment
    Type        = "automated"
  }
}

# Outputs
output "cluster_endpoint" {
  description = "RDS cluster endpoint"
  value       = aws_db_instance.main.endpoint
}

output "cluster_identifier" {
  description = "RDS cluster identifier"
  value       = aws_db_instance.main.identifier
}

output "cluster_arn" {
  description = "RDS cluster ARN"
  value       = aws_db_instance.main.arn
}

output "read_replica_endpoints" {
  description = "Read replica endpoints"
  value       = aws_db_instance.read_replicas[*].endpoint
}

output "security_group_id" {
  description = "RDS security group ID"
  value       = aws_security_group.rds.id
}

output "subnet_group_name" {
  description = "RDS subnet group name"
  value       = aws_db_subnet_group.main.name
}

output "parameter_group_name" {
  description = "RDS parameter group name"
  value       = aws_db_parameter_group.main.name
}

output "option_group_name" {
  description = "RDS option group name"
  value       = aws_db_option_group.main.name
} 