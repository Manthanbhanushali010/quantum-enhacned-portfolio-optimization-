# 🗄️ Database Schema & Caching Strategy Documentation

## 📋 Overview

This document provides comprehensive documentation for the PostgreSQL database schema and Redis caching strategy implemented for the Quantum Portfolio Optimization platform.

## 🏗️ Database Architecture

### Core Components

1. **PostgreSQL Database** - Primary data store for all portfolio, user, and market data
2. **Redis Cache** - High-performance caching layer for real-time data and session management
3. **Alembic Migrations** - Database schema versioning and migration management
4. **Backup & Recovery** - Automated backup procedures and disaster recovery

## 📊 PostgreSQL Database Schema

### Table Structure

#### 1. Core Tables

##### `users`
- **Purpose**: User authentication and management
- **Key Fields**: `id`, `email`, `username`, `hashed_password`, `role`
- **Indexes**: `email`, `username`, `is_active`
- **Constraints**: Unique email/username, role validation

##### `assets`
- **Purpose**: Financial instruments with quantum scores
- **Key Fields**: `symbol`, `name`, `asset_type`, `quantum_score`, `esg_score`
- **Indexes**: `symbol`, `asset_type`, `quantum_score`
- **Constraints**: Unique symbol, asset type validation

##### `portfolios`
- **Purpose**: User portfolio configurations
- **Key Fields**: `user_id`, `name`, `strategy_type`, `risk_tolerance`, `target_return`
- **Indexes**: `user_id`, `strategy_type`, `risk_tolerance`
- **Constraints**: Risk tolerance range (0-1), strategy type validation

##### `allocations`
- **Purpose**: Portfolio asset allocations (current and historical)
- **Key Fields**: `portfolio_id`, `asset_id`, `weight`, `allocation_type`
- **Indexes**: `portfolio_id`, `asset_id`, `effective_date`
- **Constraints**: Weight range (0-1), unique portfolio-asset combinations

#### 2. Quantum Computing Tables

##### `quantum_sessions`
- **Purpose**: Track quantum computing operations
- **Key Fields**: `session_type`, `backend_name`, `qubits_used`, `status`
- **Indexes**: `user_id`, `session_type`, `status`
- **Constraints**: Session type validation, status validation

##### `optimization_runs`
- **Purpose**: Portfolio optimization execution logs
- **Key Fields**: `portfolio_id`, `algorithm_type`, `optimized_weights`, `performance_metrics`
- **Indexes**: `portfolio_id`, `algorithm_type`, `status`
- **Constraints**: Algorithm type validation

#### 3. Market Data Tables

##### `market_data` (Partitioned)
- **Purpose**: Historical market data with monthly partitioning
- **Key Fields**: `asset_id`, `date`, `close_price`, `volume`
- **Indexes**: `asset_id`, `date`, `close_price`
- **Partitioning**: Monthly partitions for performance
- **Constraints**: Required close price, date validation

#### 4. Risk & Performance Tables

##### `risk_metrics`
- **Purpose**: Calculated risk measures for portfolios
- **Key Fields**: `portfolio_id`, `volatility`, `var_95`, `sharpe_ratio`
- **Indexes**: `portfolio_id`, `calculation_date`
- **Constraints**: Unique portfolio-date combinations

##### `performance_metrics`
- **Purpose**: Portfolio performance tracking over time
- **Key Fields**: `portfolio_id`, `date`, `daily_return`, `total_value`
- **Indexes**: `portfolio_id`, `date`, `daily_return`
- **Constraints**: Unique portfolio-date combinations

#### 5. Compliance & Audit Tables

##### `compliance_logs`
- **Purpose**: Regulatory compliance and audit trails
- **Key Fields**: `user_id`, `action_type`, `risk_level`, `compliance_status`
- **Indexes**: `user_id`, `action_type`, `created_at`
- **Constraints**: Risk level validation, compliance status validation

### Database Views

#### `portfolio_summary`
- **Purpose**: Aggregated portfolio information
- **Fields**: Portfolio details, owner, asset count, average quantum score

#### `asset_performance`
- **Purpose**: Asset performance metrics
- **Fields**: Current price, daily return, quantum score

### Performance Optimizations

#### Indexing Strategy
- **B-tree Indexes**: Primary keys, foreign keys, frequently queried columns
- **GIN Indexes**: Full-text search on asset names and portfolio names
- **Composite Indexes**: Multi-column queries for performance
- **Partial Indexes**: Active records only (e.g., `is_active = TRUE`)

#### Partitioning Strategy
- **Market Data**: Monthly partitions for efficient querying
- **Benefits**: Faster queries, easier maintenance, better backup strategies

#### Constraints
- **Data Validation**: Check constraints for ranges and valid values
- **Referential Integrity**: Foreign key constraints
- **Uniqueness**: Unique constraints on business keys

## 🔄 Redis Caching Strategy

### Cache Layers

#### 1. Market Data Caching
```python
# Cache real-time market data
cache_manager.cache_market_data("AAPL", {
    "price": 150.25,
    "volume": 1000000,
    "timestamp": "2024-01-01T10:00:00Z"
}, ttl=300)  # 5 minutes
```

**Features**:
- **TTL**: 5 minutes for real-time data
- **History**: Sorted sets for time-series data
- **Compression**: Automatic compression for large datasets

#### 2. Quantum Computation Caching
```python
# Cache quantum optimization results
cache_manager.cache_quantum_result("session_123", {
    "weights": [0.25, 0.20, 0.15, 0.10, 0.20, 0.10],
    "sharpe_ratio": 1.85,
    "execution_time": 15000
}, ttl=3600)  # 1 hour
```

**Features**:
- **TTL**: 1 hour for expensive computations
- **Metadata**: Execution time, algorithm type, parameters
- **Session Tracking**: Active quantum sessions

#### 3. User Session Management
```python
# Cache user session data
cache_manager.cache_user_session("user_123", {
    "preferences": {"theme": "dark", "risk_tolerance": 0.6},
    "last_activity": "2024-01-01T10:00:00Z"
}, ttl=86400)  # 24 hours
```

**Features**:
- **TTL**: 24 hours for user sessions
- **Activity Tracking**: Last activity timestamps
- **Auto-refresh**: Session extension on activity

#### 4. API Response Caching
```python
# Cache API responses
cache_manager.cache_api_response("/api/v1/portfolio/123", {
    "risk_tolerance": 0.6
}, response_data, ttl=1800)  # 30 minutes
```

**Features**:
- **TTL**: 30 minutes for API responses
- **Hash-based Keys**: MD5 hash of endpoint + parameters
- **Automatic Invalidation**: Based on TTL

### Cache Patterns

#### 1. Write-Through Caching
- Data written to both cache and database
- Ensures consistency
- Used for critical data

#### 2. Cache-Aside Pattern
- Application checks cache first
- Falls back to database if cache miss
- Updates cache after database read

#### 3. Time-Based Expiration
- Different TTL for different data types
- Automatic cleanup of expired data
- Configurable retention policies

### Cache Management

#### Health Monitoring
```python
# Check cache health
stats = cache_manager.get_cache_stats()
print(f"Total keys: {stats['total_keys']}")
print(f"Active users: {stats['active_users']}")
```

#### Cleanup Procedures
```python
# Clean up expired sessions
removed = cache_manager.cleanup_expired_sessions()
print(f"Removed {removed} expired sessions")
```

## 🔧 Database Operations

### Migration Management

#### Creating Migrations
```bash
# Generate new migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

#### Migration Best Practices
- **Atomic Changes**: Each migration should be atomic
- **Rollback Support**: Always include downgrade logic
- **Testing**: Test migrations in development first
- **Documentation**: Document complex migrations

### Backup & Recovery

#### Automated Backups
```python
# Create full backup
backup_manager = DatabaseBackupManager(db_config)
backup_path = backup_manager.create_full_backup()

# Create incremental backup
incremental_path = backup_manager.create_incremental_backup()
```

#### Backup Types
1. **Full Backups**: Complete database dump (weekly)
2. **Incremental Backups**: Changes since last backup (daily)
3. **Archival Backups**: Long-term storage (monthly)

#### Recovery Procedures
```python
# Restore from backup
success = backup_manager.restore_backup("backup_file.dump")

# Verify backup integrity
is_valid = backup_manager.verify_backup("backup_file.dump")
```

### Performance Monitoring

#### Query Optimization
- **Slow Query Logging**: Monitor slow queries
- **Index Usage**: Track index effectiveness
- **Connection Pooling**: Optimize connection management

#### Maintenance Tasks
```sql
-- Analyze table statistics
ANALYZE market_data;

-- Vacuum tables
VACUUM ANALYZE portfolios;

-- Reindex tables
REINDEX TABLE assets;
```

## 🚀 Deployment Considerations

### Production Setup

#### Database Configuration
```ini
# postgresql.conf optimizations
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 4MB
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
```

#### Redis Configuration
```ini
# redis.conf optimizations
maxmemory 2gb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
```

### Security Considerations

#### Database Security
- **Connection Encryption**: SSL/TLS for all connections
- **Access Control**: Role-based permissions
- **Audit Logging**: Track all database access
- **Backup Encryption**: Encrypt backup files

#### Cache Security
- **Authentication**: Redis authentication
- **Network Security**: Firewall rules
- **Data Encryption**: Sensitive data encryption
- **Access Logging**: Monitor cache access

### Scalability

#### Horizontal Scaling
- **Read Replicas**: Distribute read load
- **Sharding**: Partition data across databases
- **Cache Clustering**: Redis cluster for high availability

#### Vertical Scaling
- **Resource Optimization**: CPU, memory, storage
- **Connection Pooling**: Efficient connection management
- **Query Optimization**: Index and query tuning

## 📈 Monitoring & Maintenance

### Health Checks
```python
# Database health check
db_healthy = database_manager.health_check()

# Cache health check
cache_healthy = cache_manager.health_check()
```

### Performance Metrics
- **Query Response Times**: Monitor slow queries
- **Cache Hit Rates**: Track cache effectiveness
- **Connection Usage**: Monitor connection pools
- **Storage Usage**: Track database growth

### Maintenance Schedule
- **Daily**: Incremental backups, cache cleanup
- **Weekly**: Full backups, index maintenance
- **Monthly**: Archival backups, performance analysis
- **Quarterly**: Security audits, capacity planning

## 🔍 Troubleshooting

### Common Issues

#### Database Connection Issues
```python
# Check database connectivity
try:
    conn = psycopg2.connect(database_url)
    conn.close()
    print("Database connection successful")
except Exception as e:
    print(f"Database connection failed: {e}")
```

#### Cache Performance Issues
```python
# Monitor cache performance
stats = cache_manager.get_cache_stats()
if stats['total_keys'] > 1000000:
    print("Cache size too large, consider cleanup")
```

#### Migration Failures
```bash
# Check migration status
alembic current

# View migration history
alembic history

# Force migration to specific revision
alembic upgrade <revision_id>
```

### Recovery Procedures

#### Database Recovery
1. **Stop Application**: Prevent data corruption
2. **Assess Damage**: Identify affected data
3. **Restore Backup**: Use appropriate backup
4. **Verify Integrity**: Check data consistency
5. **Restart Application**: Resume normal operations

#### Cache Recovery
1. **Clear Cache**: Remove corrupted data
2. **Warm Cache**: Reload frequently accessed data
3. **Monitor Performance**: Track cache effectiveness
4. **Adjust TTL**: Optimize cache retention

## 📚 Additional Resources

### Documentation
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Redis Documentation](https://redis.io/documentation)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)

### Tools
- **pgAdmin**: PostgreSQL administration tool
- **Redis Commander**: Redis management interface
- **pg_stat_statements**: Query performance monitoring

### Best Practices
- **Regular Backups**: Automated backup procedures
- **Performance Monitoring**: Continuous performance tracking
- **Security Updates**: Regular security patches
- **Capacity Planning**: Monitor growth trends

---

This comprehensive database schema and caching strategy provides a robust foundation for the Quantum Portfolio Optimization platform, ensuring high performance, reliability, and scalability. 

## 📋 Overview

This document provides comprehensive documentation for the PostgreSQL database schema and Redis caching strategy implemented for the Quantum Portfolio Optimization platform.

## 🏗️ Database Architecture

### Core Components

1. **PostgreSQL Database** - Primary data store for all portfolio, user, and market data
2. **Redis Cache** - High-performance caching layer for real-time data and session management
3. **Alembic Migrations** - Database schema versioning and migration management
4. **Backup & Recovery** - Automated backup procedures and disaster recovery

## 📊 PostgreSQL Database Schema

### Table Structure

#### 1. Core Tables

##### `users`
- **Purpose**: User authentication and management
- **Key Fields**: `id`, `email`, `username`, `hashed_password`, `role`
- **Indexes**: `email`, `username`, `is_active`
- **Constraints**: Unique email/username, role validation

##### `assets`
- **Purpose**: Financial instruments with quantum scores
- **Key Fields**: `symbol`, `name`, `asset_type`, `quantum_score`, `esg_score`
- **Indexes**: `symbol`, `asset_type`, `quantum_score`
- **Constraints**: Unique symbol, asset type validation

##### `portfolios`
- **Purpose**: User portfolio configurations
- **Key Fields**: `user_id`, `name`, `strategy_type`, `risk_tolerance`, `target_return`
- **Indexes**: `user_id`, `strategy_type`, `risk_tolerance`
- **Constraints**: Risk tolerance range (0-1), strategy type validation

##### `allocations`
- **Purpose**: Portfolio asset allocations (current and historical)
- **Key Fields**: `portfolio_id`, `asset_id`, `weight`, `allocation_type`
- **Indexes**: `portfolio_id`, `asset_id`, `effective_date`
- **Constraints**: Weight range (0-1), unique portfolio-asset combinations

#### 2. Quantum Computing Tables

##### `quantum_sessions`
- **Purpose**: Track quantum computing operations
- **Key Fields**: `session_type`, `backend_name`, `qubits_used`, `status`
- **Indexes**: `user_id`, `session_type`, `status`
- **Constraints**: Session type validation, status validation

##### `optimization_runs`
- **Purpose**: Portfolio optimization execution logs
- **Key Fields**: `portfolio_id`, `algorithm_type`, `optimized_weights`, `performance_metrics`
- **Indexes**: `portfolio_id`, `algorithm_type`, `status`
- **Constraints**: Algorithm type validation

#### 3. Market Data Tables

##### `market_data` (Partitioned)
- **Purpose**: Historical market data with monthly partitioning
- **Key Fields**: `asset_id`, `date`, `close_price`, `volume`
- **Indexes**: `asset_id`, `date`, `close_price`
- **Partitioning**: Monthly partitions for performance
- **Constraints**: Required close price, date validation

#### 4. Risk & Performance Tables

##### `risk_metrics`
- **Purpose**: Calculated risk measures for portfolios
- **Key Fields**: `portfolio_id`, `volatility`, `var_95`, `sharpe_ratio`
- **Indexes**: `portfolio_id`, `calculation_date`
- **Constraints**: Unique portfolio-date combinations

##### `performance_metrics`
- **Purpose**: Portfolio performance tracking over time
- **Key Fields**: `portfolio_id`, `date`, `daily_return`, `total_value`
- **Indexes**: `portfolio_id`, `date`, `daily_return`
- **Constraints**: Unique portfolio-date combinations

#### 5. Compliance & Audit Tables

##### `compliance_logs`
- **Purpose**: Regulatory compliance and audit trails
- **Key Fields**: `user_id`, `action_type`, `risk_level`, `compliance_status`
- **Indexes**: `user_id`, `action_type`, `created_at`
- **Constraints**: Risk level validation, compliance status validation

### Database Views

#### `portfolio_summary`
- **Purpose**: Aggregated portfolio information
- **Fields**: Portfolio details, owner, asset count, average quantum score

#### `asset_performance`
- **Purpose**: Asset performance metrics
- **Fields**: Current price, daily return, quantum score

### Performance Optimizations

#### Indexing Strategy
- **B-tree Indexes**: Primary keys, foreign keys, frequently queried columns
- **GIN Indexes**: Full-text search on asset names and portfolio names
- **Composite Indexes**: Multi-column queries for performance
- **Partial Indexes**: Active records only (e.g., `is_active = TRUE`)

#### Partitioning Strategy
- **Market Data**: Monthly partitions for efficient querying
- **Benefits**: Faster queries, easier maintenance, better backup strategies

#### Constraints
- **Data Validation**: Check constraints for ranges and valid values
- **Referential Integrity**: Foreign key constraints
- **Uniqueness**: Unique constraints on business keys

## 🔄 Redis Caching Strategy

### Cache Layers

#### 1. Market Data Caching
```python
# Cache real-time market data
cache_manager.cache_market_data("AAPL", {
    "price": 150.25,
    "volume": 1000000,
    "timestamp": "2024-01-01T10:00:00Z"
}, ttl=300)  # 5 minutes
```

**Features**:
- **TTL**: 5 minutes for real-time data
- **History**: Sorted sets for time-series data
- **Compression**: Automatic compression for large datasets

#### 2. Quantum Computation Caching
```python
# Cache quantum optimization results
cache_manager.cache_quantum_result("session_123", {
    "weights": [0.25, 0.20, 0.15, 0.10, 0.20, 0.10],
    "sharpe_ratio": 1.85,
    "execution_time": 15000
}, ttl=3600)  # 1 hour
```

**Features**:
- **TTL**: 1 hour for expensive computations
- **Metadata**: Execution time, algorithm type, parameters
- **Session Tracking**: Active quantum sessions

#### 3. User Session Management
```python
# Cache user session data
cache_manager.cache_user_session("user_123", {
    "preferences": {"theme": "dark", "risk_tolerance": 0.6},
    "last_activity": "2024-01-01T10:00:00Z"
}, ttl=86400)  # 24 hours
```

**Features**:
- **TTL**: 24 hours for user sessions
- **Activity Tracking**: Last activity timestamps
- **Auto-refresh**: Session extension on activity

#### 4. API Response Caching
```python
# Cache API responses
cache_manager.cache_api_response("/api/v1/portfolio/123", {
    "risk_tolerance": 0.6
}, response_data, ttl=1800)  # 30 minutes
```

**Features**:
- **TTL**: 30 minutes for API responses
- **Hash-based Keys**: MD5 hash of endpoint + parameters
- **Automatic Invalidation**: Based on TTL

### Cache Patterns

#### 1. Write-Through Caching
- Data written to both cache and database
- Ensures consistency
- Used for critical data

#### 2. Cache-Aside Pattern
- Application checks cache first
- Falls back to database if cache miss
- Updates cache after database read

#### 3. Time-Based Expiration
- Different TTL for different data types
- Automatic cleanup of expired data
- Configurable retention policies

### Cache Management

#### Health Monitoring
```python
# Check cache health
stats = cache_manager.get_cache_stats()
print(f"Total keys: {stats['total_keys']}")
print(f"Active users: {stats['active_users']}")
```

#### Cleanup Procedures
```python
# Clean up expired sessions
removed = cache_manager.cleanup_expired_sessions()
print(f"Removed {removed} expired sessions")
```

## 🔧 Database Operations

### Migration Management

#### Creating Migrations
```bash
# Generate new migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

#### Migration Best Practices
- **Atomic Changes**: Each migration should be atomic
- **Rollback Support**: Always include downgrade logic
- **Testing**: Test migrations in development first
- **Documentation**: Document complex migrations

### Backup & Recovery

#### Automated Backups
```python
# Create full backup
backup_manager = DatabaseBackupManager(db_config)
backup_path = backup_manager.create_full_backup()

# Create incremental backup
incremental_path = backup_manager.create_incremental_backup()
```

#### Backup Types
1. **Full Backups**: Complete database dump (weekly)
2. **Incremental Backups**: Changes since last backup (daily)
3. **Archival Backups**: Long-term storage (monthly)

#### Recovery Procedures
```python
# Restore from backup
success = backup_manager.restore_backup("backup_file.dump")

# Verify backup integrity
is_valid = backup_manager.verify_backup("backup_file.dump")
```

### Performance Monitoring

#### Query Optimization
- **Slow Query Logging**: Monitor slow queries
- **Index Usage**: Track index effectiveness
- **Connection Pooling**: Optimize connection management

#### Maintenance Tasks
```sql
-- Analyze table statistics
ANALYZE market_data;

-- Vacuum tables
VACUUM ANALYZE portfolios;

-- Reindex tables
REINDEX TABLE assets;
```

## 🚀 Deployment Considerations

### Production Setup

#### Database Configuration
```ini
# postgresql.conf optimizations
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 4MB
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
```

#### Redis Configuration
```ini
# redis.conf optimizations
maxmemory 2gb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
```

### Security Considerations

#### Database Security
- **Connection Encryption**: SSL/TLS for all connections
- **Access Control**: Role-based permissions
- **Audit Logging**: Track all database access
- **Backup Encryption**: Encrypt backup files

#### Cache Security
- **Authentication**: Redis authentication
- **Network Security**: Firewall rules
- **Data Encryption**: Sensitive data encryption
- **Access Logging**: Monitor cache access

### Scalability

#### Horizontal Scaling
- **Read Replicas**: Distribute read load
- **Sharding**: Partition data across databases
- **Cache Clustering**: Redis cluster for high availability

#### Vertical Scaling
- **Resource Optimization**: CPU, memory, storage
- **Connection Pooling**: Efficient connection management
- **Query Optimization**: Index and query tuning

## 📈 Monitoring & Maintenance

### Health Checks
```python
# Database health check
db_healthy = database_manager.health_check()

# Cache health check
cache_healthy = cache_manager.health_check()
```

### Performance Metrics
- **Query Response Times**: Monitor slow queries
- **Cache Hit Rates**: Track cache effectiveness
- **Connection Usage**: Monitor connection pools
- **Storage Usage**: Track database growth

### Maintenance Schedule
- **Daily**: Incremental backups, cache cleanup
- **Weekly**: Full backups, index maintenance
- **Monthly**: Archival backups, performance analysis
- **Quarterly**: Security audits, capacity planning

## 🔍 Troubleshooting

### Common Issues

#### Database Connection Issues
```python
# Check database connectivity
try:
    conn = psycopg2.connect(database_url)
    conn.close()
    print("Database connection successful")
except Exception as e:
    print(f"Database connection failed: {e}")
```

#### Cache Performance Issues
```python
# Monitor cache performance
stats = cache_manager.get_cache_stats()
if stats['total_keys'] > 1000000:
    print("Cache size too large, consider cleanup")
```

#### Migration Failures
```bash
# Check migration status
alembic current

# View migration history
alembic history

# Force migration to specific revision
alembic upgrade <revision_id>
```

### Recovery Procedures

#### Database Recovery
1. **Stop Application**: Prevent data corruption
2. **Assess Damage**: Identify affected data
3. **Restore Backup**: Use appropriate backup
4. **Verify Integrity**: Check data consistency
5. **Restart Application**: Resume normal operations

#### Cache Recovery
1. **Clear Cache**: Remove corrupted data
2. **Warm Cache**: Reload frequently accessed data
3. **Monitor Performance**: Track cache effectiveness
4. **Adjust TTL**: Optimize cache retention

## 📚 Additional Resources

### Documentation
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Redis Documentation](https://redis.io/documentation)
- [Alembic Documentation](https://alembic.sqlalchemy.org/)

### Tools
- **pgAdmin**: PostgreSQL administration tool
- **Redis Commander**: Redis management interface
- **pg_stat_statements**: Query performance monitoring

### Best Practices
- **Regular Backups**: Automated backup procedures
- **Performance Monitoring**: Continuous performance tracking
- **Security Updates**: Regular security patches
- **Capacity Planning**: Monitor growth trends

---

This comprehensive database schema and caching strategy provides a robust foundation for the Quantum Portfolio Optimization platform, ensuring high performance, reliability, and scalability. 