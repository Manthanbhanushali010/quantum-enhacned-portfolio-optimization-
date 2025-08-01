# Quantum Portfolio Optimization Platform - Terraform Variables

variable "aws_region" {
  description = "AWS region for all resources"
  type        = string
  default     = "us-west-2"
}

variable "environment" {
  description = "Environment name (dev, staging, production)"
  type        = string
  default     = "dev"
  
  validation {
    condition     = contains(["dev", "staging", "production"], var.environment)
    error_message = "Environment must be one of: dev, staging, production."
  }
}

variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "quantum-portfolio"
}

variable "cluster_name" {
  description = "EKS cluster name"
  type        = string
  default     = "quantum-portfolio-cluster"
}

variable "domain_name" {
  description = "Domain name for the application"
  type        = string
  default     = "quantumportfolio.com"
}

variable "kubernetes_version" {
  description = "Kubernetes version for EKS cluster"
  type        = string
  default     = "1.28"
}

# VPC Configuration
variable "vpc_cidr" {
  description = "CIDR block for VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "private_subnet_cidrs" {
  description = "CIDR blocks for private subnets"
  type        = list(string)
  default     = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
}

variable "public_subnet_cidrs" {
  description = "CIDR blocks for public subnets"
  type        = list(string)
  default     = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]
}

# Database Configuration
variable "database_name" {
  description = "Database name"
  type        = string
  default     = "quantum_portfolio"
}

variable "database_username" {
  description = "Database master username"
  type        = string
  default     = "quantum_app"
}

variable "database_password" {
  description = "Database master password"
  type        = string
  sensitive   = true
}

variable "rds_instance_class" {
  description = "RDS instance class"
  type        = string
  default     = "db.t3.medium"
}

variable "rds_allocated_storage" {
  description = "RDS allocated storage in GB"
  type        = number
  default     = 100
}

variable "rds_backup_retention_period" {
  description = "RDS backup retention period in days"
  type        = number
  default     = 7
}

variable "rds_backup_window" {
  description = "RDS backup window"
  type        = string
  default     = "03:00-04:00"
}

variable "rds_maintenance_window" {
  description = "RDS maintenance window"
  type        = string
  default     = "sun:04:00-sun:05:00"
}

# Redis Configuration
variable "redis_node_type" {
  description = "ElastiCache Redis node type"
  type        = string
  default     = "cache.t3.micro"
}

variable "redis_num_cache_nodes" {
  description = "Number of cache nodes"
  type        = number
  default     = 1
}

# Monitoring Configuration
variable "alarm_email" {
  description = "Email address for CloudWatch alarms"
  type        = string
  default     = "admin@quantumportfolio.com"
}

# Auto Scaling Configuration
variable "min_capacity" {
  description = "Minimum number of instances"
  type        = number
  default     = 1
}

variable "max_capacity" {
  description = "Maximum number of instances"
  type        = number
  default     = 10
}

variable "desired_capacity" {
  description = "Desired number of instances"
  type        = number
  default     = 2
}

# Security Configuration
variable "enable_encryption" {
  description = "Enable encryption for all resources"
  type        = bool
  default     = true
}

variable "enable_backup" {
  description = "Enable automated backups"
  type        = bool
  default     = true
}

variable "enable_monitoring" {
  description = "Enable detailed monitoring"
  type        = bool
  default     = true
}

# Tags
variable "common_tags" {
  description = "Common tags for all resources"
  type        = map(string)
  default = {
    Project     = "quantum-portfolio-optimization"
    ManagedBy   = "terraform"
    Environment = "dev"
  }
}

# Lambda Configuration
variable "lambda_timeout" {
  description = "Lambda function timeout in seconds"
  type        = number
  default     = 300
}

variable "lambda_memory_size" {
  description = "Lambda function memory size in MB"
  type        = number
  default     = 512
}

# API Gateway Configuration
variable "api_gateway_stage_name" {
  description = "API Gateway stage name"
  type        = string
  default     = "v1"
}

variable "enable_api_gateway_logging" {
  description = "Enable API Gateway logging"
  type        = bool
  default     = true
}

# CloudFront Configuration
variable "cloudfront_price_class" {
  description = "CloudFront price class"
  type        = string
  default     = "PriceClass_100"
  
  validation {
    condition     = contains(["PriceClass_100", "PriceClass_200", "PriceClass_All"], var.cloudfront_price_class)
    error_message = "CloudFront price class must be one of: PriceClass_100, PriceClass_200, PriceClass_All."
  }
}

variable "cloudfront_minimum_protocol_version" {
  description = "CloudFront minimum protocol version"
  type        = string
  default     = "TLSv1.2_2021"
}

# S3 Configuration
variable "s3_versioning" {
  description = "Enable S3 versioning"
  type        = bool
  default     = true
}

variable "s3_encryption" {
  description = "Enable S3 encryption"
  type        = bool
  default     = true
}

variable "s3_lifecycle_rules" {
  description = "S3 lifecycle rules"
  type = list(object({
    id      = string
    enabled = bool
    transition = list(object({
      days          = number
      storage_class = string
    }))
    expiration = object({
      days = number
    })
  }))
  default = [
    {
      id      = "transition-to-ia"
      enabled = true
      transition = [
        {
          days          = 30
          storage_class = "STANDARD_IA"
        },
        {
          days          = 90
          storage_class = "GLACIER"
        }
      ]
      expiration = {
        days = 365
      }
    }
  ]
}

# EKS Node Groups Configuration
variable "eks_node_groups" {
  description = "EKS node groups configuration"
  type = map(object({
    instance_types = list(string)
    capacity_type  = string
    min_size       = number
    max_size       = number
    desired_size   = number
    labels = map(string)
    taints = list(object({
      key    = string
      value  = string
      effect = string
    }))
  }))
  default = {
    general = {
      instance_types = ["t3.medium", "t3.large"]
      capacity_type  = "ON_DEMAND"
      min_size       = 1
      max_size       = 10
      desired_size   = 2
      labels = {
        Environment = "dev"
        NodeGroup   = "general"
      }
      taints = []
    }
    quantum = {
      instance_types = ["c5.large", "c5.xlarge"]
      capacity_type  = "ON_DEMAND"
      min_size       = 1
      max_size       = 5
      desired_size   = 1
      labels = {
        Environment = "dev"
        NodeGroup   = "quantum"
        workload    = "quantum-computing"
      }
      taints = [
        {
          key    = "workload"
          value  = "quantum-computing"
          effect = "NO_SCHEDULE"
        }
      ]
    }
  }
}

# Load Balancer Configuration
variable "alb_internal" {
  description = "Whether the ALB is internal"
  type        = bool
  default     = false
}

variable "alb_idle_timeout" {
  description = "ALB idle timeout in seconds"
  type        = number
  default     = 60
}

variable "alb_enable_deletion_protection" {
  description = "Enable ALB deletion protection"
  type        = bool
  default     = false
}

# CloudWatch Configuration
variable "cloudwatch_log_retention_days" {
  description = "CloudWatch log retention in days"
  type        = number
  default     = 30
}

variable "enable_cloudwatch_alarms" {
  description = "Enable CloudWatch alarms"
  type        = bool
  default     = true
}

# Backup Configuration
variable "backup_retention_days" {
  description = "Backup retention period in days"
  type        = number
  default     = 30
}

variable "cross_region_backup" {
  description = "Enable cross-region backup"
  type        = bool
  default     = false
}

variable "backup_region" {
  description = "Backup region for cross-region backup"
  type        = string
  default     = "us-east-1"
}

# Network Configuration
variable "enable_vpc_flow_logs" {
  description = "Enable VPC flow logs"
  type        = bool
  default     = true
}

variable "enable_nat_gateway" {
  description = "Enable NAT Gateway"
  type        = bool
  default     = true
}

variable "single_nat_gateway" {
  description = "Use single NAT Gateway"
  type        = bool
  default     = false
}

# Security Configuration
variable "enable_vpc_endpoints" {
  description = "Enable VPC endpoints for AWS services"
  type        = bool
  default     = true
}

variable "enable_private_subnets" {
  description = "Enable private subnets"
  type        = bool
  default     = true
}

variable "enable_public_subnets" {
  description = "Enable public subnets"
  type        = bool
  default     = true
}

# Cost Optimization
variable "enable_spot_instances" {
  description = "Enable spot instances for cost optimization"
  type        = bool
  default     = false
}

variable "spot_allocation_strategy" {
  description = "Spot instance allocation strategy"
  type        = string
  default     = "lowest-price"
  
  validation {
    condition     = contains(["lowest-price", "diversified", "capacity-optimized"], var.spot_allocation_strategy)
    error_message = "Spot allocation strategy must be one of: lowest-price, diversified, capacity-optimized."
  }
}

# Development/Staging Overrides
locals {
  # Override defaults for different environments
  is_production = var.environment == "production"
  is_staging    = var.environment == "staging"
  is_dev        = var.environment == "dev"
  
  # Production-specific settings
  production_settings = {
    rds_instance_class        = "db.r5.large"
    rds_allocated_storage     = 500
    rds_backup_retention_period = 30
    redis_node_type           = "cache.r5.large"
    redis_num_cache_nodes     = 2
    min_capacity              = 2
    max_capacity              = 20
    desired_capacity          = 3
    enable_encryption         = true
    enable_backup             = true
    enable_monitoring         = true
    alb_enable_deletion_protection = true
    cloudwatch_log_retention_days = 90
    backup_retention_days     = 90
    cross_region_backup       = true
  }
  
  # Staging-specific settings
  staging_settings = {
    rds_instance_class        = "db.t3.medium"
    rds_allocated_storage     = 200
    rds_backup_retention_period = 14
    redis_node_type           = "cache.t3.micro"
    redis_num_cache_nodes     = 1
    min_capacity              = 1
    max_capacity              = 10
    desired_capacity          = 2
    enable_encryption         = true
    enable_backup             = true
    enable_monitoring         = true
    alb_enable_deletion_protection = false
    cloudwatch_log_retention_days = 30
    backup_retention_days     = 30
    cross_region_backup       = false
  }
  
  # Development-specific settings
  dev_settings = {
    rds_instance_class        = "db.t3.micro"
    rds_allocated_storage     = 100
    rds_backup_retention_period = 7
    redis_node_type           = "cache.t3.micro"
    redis_num_cache_nodes     = 1
    min_capacity              = 1
    max_capacity              = 5
    desired_capacity          = 1
    enable_encryption         = true
    enable_backup             = false
    enable_monitoring         = false
    alb_enable_deletion_protection = false
    cloudwatch_log_retention_days = 7
    backup_retention_days     = 7
    cross_region_backup       = false
  }
  
  # Select settings based on environment
  environment_settings = local.is_production ? local.production_settings : 
                        local.is_staging ? local.staging_settings : 
                        local.dev_settings
} 

variable "aws_region" {
  description = "AWS region for all resources"
  type        = string
  default     = "us-west-2"
}

variable "environment" {
  description = "Environment name (dev, staging, production)"
  type        = string
  default     = "dev"
  
  validation {
    condition     = contains(["dev", "staging", "production"], var.environment)
    error_message = "Environment must be one of: dev, staging, production."
  }
}

variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "quantum-portfolio"
}

variable "cluster_name" {
  description = "EKS cluster name"
  type        = string
  default     = "quantum-portfolio-cluster"
}

variable "domain_name" {
  description = "Domain name for the application"
  type        = string
  default     = "quantumportfolio.com"
}

variable "kubernetes_version" {
  description = "Kubernetes version for EKS cluster"
  type        = string
  default     = "1.28"
}

# VPC Configuration
variable "vpc_cidr" {
  description = "CIDR block for VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "private_subnet_cidrs" {
  description = "CIDR blocks for private subnets"
  type        = list(string)
  default     = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
}

variable "public_subnet_cidrs" {
  description = "CIDR blocks for public subnets"
  type        = list(string)
  default     = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]
}

# Database Configuration
variable "database_name" {
  description = "Database name"
  type        = string
  default     = "quantum_portfolio"
}

variable "database_username" {
  description = "Database master username"
  type        = string
  default     = "quantum_app"
}

variable "database_password" {
  description = "Database master password"
  type        = string
  sensitive   = true
}

variable "rds_instance_class" {
  description = "RDS instance class"
  type        = string
  default     = "db.t3.medium"
}

variable "rds_allocated_storage" {
  description = "RDS allocated storage in GB"
  type        = number
  default     = 100
}

variable "rds_backup_retention_period" {
  description = "RDS backup retention period in days"
  type        = number
  default     = 7
}

variable "rds_backup_window" {
  description = "RDS backup window"
  type        = string
  default     = "03:00-04:00"
}

variable "rds_maintenance_window" {
  description = "RDS maintenance window"
  type        = string
  default     = "sun:04:00-sun:05:00"
}

# Redis Configuration
variable "redis_node_type" {
  description = "ElastiCache Redis node type"
  type        = string
  default     = "cache.t3.micro"
}

variable "redis_num_cache_nodes" {
  description = "Number of cache nodes"
  type        = number
  default     = 1
}

# Monitoring Configuration
variable "alarm_email" {
  description = "Email address for CloudWatch alarms"
  type        = string
  default     = "admin@quantumportfolio.com"
}

# Auto Scaling Configuration
variable "min_capacity" {
  description = "Minimum number of instances"
  type        = number
  default     = 1
}

variable "max_capacity" {
  description = "Maximum number of instances"
  type        = number
  default     = 10
}

variable "desired_capacity" {
  description = "Desired number of instances"
  type        = number
  default     = 2
}

# Security Configuration
variable "enable_encryption" {
  description = "Enable encryption for all resources"
  type        = bool
  default     = true
}

variable "enable_backup" {
  description = "Enable automated backups"
  type        = bool
  default     = true
}

variable "enable_monitoring" {
  description = "Enable detailed monitoring"
  type        = bool
  default     = true
}

# Tags
variable "common_tags" {
  description = "Common tags for all resources"
  type        = map(string)
  default = {
    Project     = "quantum-portfolio-optimization"
    ManagedBy   = "terraform"
    Environment = "dev"
  }
}

# Lambda Configuration
variable "lambda_timeout" {
  description = "Lambda function timeout in seconds"
  type        = number
  default     = 300
}

variable "lambda_memory_size" {
  description = "Lambda function memory size in MB"
  type        = number
  default     = 512
}

# API Gateway Configuration
variable "api_gateway_stage_name" {
  description = "API Gateway stage name"
  type        = string
  default     = "v1"
}

variable "enable_api_gateway_logging" {
  description = "Enable API Gateway logging"
  type        = bool
  default     = true
}

# CloudFront Configuration
variable "cloudfront_price_class" {
  description = "CloudFront price class"
  type        = string
  default     = "PriceClass_100"
  
  validation {
    condition     = contains(["PriceClass_100", "PriceClass_200", "PriceClass_All"], var.cloudfront_price_class)
    error_message = "CloudFront price class must be one of: PriceClass_100, PriceClass_200, PriceClass_All."
  }
}

variable "cloudfront_minimum_protocol_version" {
  description = "CloudFront minimum protocol version"
  type        = string
  default     = "TLSv1.2_2021"
}

# S3 Configuration
variable "s3_versioning" {
  description = "Enable S3 versioning"
  type        = bool
  default     = true
}

variable "s3_encryption" {
  description = "Enable S3 encryption"
  type        = bool
  default     = true
}

variable "s3_lifecycle_rules" {
  description = "S3 lifecycle rules"
  type = list(object({
    id      = string
    enabled = bool
    transition = list(object({
      days          = number
      storage_class = string
    }))
    expiration = object({
      days = number
    })
  }))
  default = [
    {
      id      = "transition-to-ia"
      enabled = true
      transition = [
        {
          days          = 30
          storage_class = "STANDARD_IA"
        },
        {
          days          = 90
          storage_class = "GLACIER"
        }
      ]
      expiration = {
        days = 365
      }
    }
  ]
}

# EKS Node Groups Configuration
variable "eks_node_groups" {
  description = "EKS node groups configuration"
  type = map(object({
    instance_types = list(string)
    capacity_type  = string
    min_size       = number
    max_size       = number
    desired_size   = number
    labels = map(string)
    taints = list(object({
      key    = string
      value  = string
      effect = string
    }))
  }))
  default = {
    general = {
      instance_types = ["t3.medium", "t3.large"]
      capacity_type  = "ON_DEMAND"
      min_size       = 1
      max_size       = 10
      desired_size   = 2
      labels = {
        Environment = "dev"
        NodeGroup   = "general"
      }
      taints = []
    }
    quantum = {
      instance_types = ["c5.large", "c5.xlarge"]
      capacity_type  = "ON_DEMAND"
      min_size       = 1
      max_size       = 5
      desired_size   = 1
      labels = {
        Environment = "dev"
        NodeGroup   = "quantum"
        workload    = "quantum-computing"
      }
      taints = [
        {
          key    = "workload"
          value  = "quantum-computing"
          effect = "NO_SCHEDULE"
        }
      ]
    }
  }
}

# Load Balancer Configuration
variable "alb_internal" {
  description = "Whether the ALB is internal"
  type        = bool
  default     = false
}

variable "alb_idle_timeout" {
  description = "ALB idle timeout in seconds"
  type        = number
  default     = 60
}

variable "alb_enable_deletion_protection" {
  description = "Enable ALB deletion protection"
  type        = bool
  default     = false
}

# CloudWatch Configuration
variable "cloudwatch_log_retention_days" {
  description = "CloudWatch log retention in days"
  type        = number
  default     = 30
}

variable "enable_cloudwatch_alarms" {
  description = "Enable CloudWatch alarms"
  type        = bool
  default     = true
}

# Backup Configuration
variable "backup_retention_days" {
  description = "Backup retention period in days"
  type        = number
  default     = 30
}

variable "cross_region_backup" {
  description = "Enable cross-region backup"
  type        = bool
  default     = false
}

variable "backup_region" {
  description = "Backup region for cross-region backup"
  type        = string
  default     = "us-east-1"
}

# Network Configuration
variable "enable_vpc_flow_logs" {
  description = "Enable VPC flow logs"
  type        = bool
  default     = true
}

variable "enable_nat_gateway" {
  description = "Enable NAT Gateway"
  type        = bool
  default     = true
}

variable "single_nat_gateway" {
  description = "Use single NAT Gateway"
  type        = bool
  default     = false
}

# Security Configuration
variable "enable_vpc_endpoints" {
  description = "Enable VPC endpoints for AWS services"
  type        = bool
  default     = true
}

variable "enable_private_subnets" {
  description = "Enable private subnets"
  type        = bool
  default     = true
}

variable "enable_public_subnets" {
  description = "Enable public subnets"
  type        = bool
  default     = true
}

# Cost Optimization
variable "enable_spot_instances" {
  description = "Enable spot instances for cost optimization"
  type        = bool
  default     = false
}

variable "spot_allocation_strategy" {
  description = "Spot instance allocation strategy"
  type        = string
  default     = "lowest-price"
  
  validation {
    condition     = contains(["lowest-price", "diversified", "capacity-optimized"], var.spot_allocation_strategy)
    error_message = "Spot allocation strategy must be one of: lowest-price, diversified, capacity-optimized."
  }
}

# Development/Staging Overrides
locals {
  # Override defaults for different environments
  is_production = var.environment == "production"
  is_staging    = var.environment == "staging"
  is_dev        = var.environment == "dev"
  
  # Production-specific settings
  production_settings = {
    rds_instance_class        = "db.r5.large"
    rds_allocated_storage     = 500
    rds_backup_retention_period = 30
    redis_node_type           = "cache.r5.large"
    redis_num_cache_nodes     = 2
    min_capacity              = 2
    max_capacity              = 20
    desired_capacity          = 3
    enable_encryption         = true
    enable_backup             = true
    enable_monitoring         = true
    alb_enable_deletion_protection = true
    cloudwatch_log_retention_days = 90
    backup_retention_days     = 90
    cross_region_backup       = true
  }
  
  # Staging-specific settings
  staging_settings = {
    rds_instance_class        = "db.t3.medium"
    rds_allocated_storage     = 200
    rds_backup_retention_period = 14
    redis_node_type           = "cache.t3.micro"
    redis_num_cache_nodes     = 1
    min_capacity              = 1
    max_capacity              = 10
    desired_capacity          = 2
    enable_encryption         = true
    enable_backup             = true
    enable_monitoring         = true
    alb_enable_deletion_protection = false
    cloudwatch_log_retention_days = 30
    backup_retention_days     = 30
    cross_region_backup       = false
  }
  
  # Development-specific settings
  dev_settings = {
    rds_instance_class        = "db.t3.micro"
    rds_allocated_storage     = 100
    rds_backup_retention_period = 7
    redis_node_type           = "cache.t3.micro"
    redis_num_cache_nodes     = 1
    min_capacity              = 1
    max_capacity              = 5
    desired_capacity          = 1
    enable_encryption         = true
    enable_backup             = false
    enable_monitoring         = false
    alb_enable_deletion_protection = false
    cloudwatch_log_retention_days = 7
    backup_retention_days     = 7
    cross_region_backup       = false
  }
  
  # Select settings based on environment
  environment_settings = local.is_production ? local.production_settings : 
                        local.is_staging ? local.staging_settings : 
                        local.dev_settings
} 