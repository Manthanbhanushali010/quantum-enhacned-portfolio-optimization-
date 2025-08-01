-- Quantum Portfolio Optimization Database Schema
-- PostgreSQL 14+ compatible

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "btree_gin";

-- ============================================================================
-- CORE TABLES
-- ============================================================================

-- Users table for authentication and user management
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    role VARCHAR(50) DEFAULT 'user' CHECK (role IN ('user', 'admin', 'quantum_analyst')),
    preferences JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP WITH TIME ZONE
);

-- Assets table for financial instruments
CREATE TABLE assets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    asset_type VARCHAR(50) NOT NULL CHECK (asset_type IN ('stock', 'bond', 'etf', 'crypto', 'commodity', 'forex')),
    sector VARCHAR(100),
    market_cap DECIMAL(20,2),
    quantum_score DECIMAL(5,4) DEFAULT 0.0,
    volatility DECIMAL(10,6),
    beta DECIMAL(10,6),
    sharpe_ratio DECIMAL(10,6),
    esg_score DECIMAL(5,4),
    is_active BOOLEAN DEFAULT TRUE,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Portfolios table for user portfolios
CREATE TABLE portfolios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    strategy_type VARCHAR(50) DEFAULT 'quantum_optimized' CHECK (strategy_type IN ('classical', 'quantum_optimized', 'hybrid', 'esg_focused')),
    risk_tolerance DECIMAL(3,2) DEFAULT 0.5 CHECK (risk_tolerance >= 0.0 AND risk_tolerance <= 1.0),
    target_return DECIMAL(5,4) DEFAULT 0.08,
    esg_weight DECIMAL(3,2) DEFAULT 0.3 CHECK (esg_weight >= 0.0 AND esg_weight <= 1.0),
    total_value DECIMAL(15,2) DEFAULT 0.0,
    currency VARCHAR(3) DEFAULT 'USD',
    is_active BOOLEAN DEFAULT TRUE,
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Portfolio allocations (current and historical)
CREATE TABLE allocations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    asset_id UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    weight DECIMAL(8,6) NOT NULL CHECK (weight >= 0.0 AND weight <= 1.0),
    quantity DECIMAL(15,6),
    value DECIMAL(15,2),
    allocation_type VARCHAR(50) DEFAULT 'current' CHECK (allocation_type IN ('current', 'target', 'historical')),
    source VARCHAR(50) DEFAULT 'manual' CHECK (source IN ('manual', 'quantum_optimization', 'rebalancing', 'import')),
    effective_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(portfolio_id, asset_id, allocation_type, effective_date)
);

-- ============================================================================
-- QUANTUM COMPUTING TABLES
-- ============================================================================

-- Quantum sessions for tracking quantum computing operations
CREATE TABLE quantum_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    session_type VARCHAR(50) NOT NULL CHECK (session_type IN ('optimization', 'risk_calculation', 'prediction', 'backtesting')),
    backend_name VARCHAR(100) DEFAULT 'aer_simulator',
    qubits_used INTEGER,
    shots INTEGER DEFAULT 1000,
    execution_time_ms INTEGER,
    status VARCHAR(50) DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'completed', 'failed', 'cancelled')),
    error_message TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE
);

-- Optimization runs for tracking quantum optimization executions
CREATE TABLE optimization_runs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    quantum_session_id UUID REFERENCES quantum_sessions(id) ON DELETE SET NULL,
    algorithm_type VARCHAR(50) NOT NULL CHECK (algorithm_type IN ('qaoa', 'vqe', 'quantum_annealing', 'hybrid', 'classical')),
    objective_function VARCHAR(100) DEFAULT 'sharpe_ratio',
    constraints JSONB DEFAULT '{}',
    parameters JSONB DEFAULT '{}',
    initial_weights JSONB,
    optimized_weights JSONB,
    performance_metrics JSONB,
    execution_time_ms INTEGER,
    convergence_iterations INTEGER,
    status VARCHAR(50) DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'completed', 'failed', 'cancelled')),
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE
);

-- ============================================================================
-- MARKET DATA TABLES
-- ============================================================================

-- Market data table (partitioned by date for performance)
CREATE TABLE market_data (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    open_price DECIMAL(15,6),
    high_price DECIMAL(15,6),
    low_price DECIMAL(15,6),
    close_price DECIMAL(15,6) NOT NULL,
    volume BIGINT,
    adjusted_close DECIMAL(15,6),
    dividend_amount DECIMAL(10,4) DEFAULT 0.0,
    split_ratio DECIMAL(10,6) DEFAULT 1.0,
    source VARCHAR(50) DEFAULT 'yahoo_finance',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
) PARTITION BY RANGE (date);

-- Create partitions for market data (monthly partitions)
CREATE TABLE market_data_2024_01 PARTITION OF market_data FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
CREATE TABLE market_data_2024_02 PARTITION OF market_data FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');
CREATE TABLE market_data_2024_03 PARTITION OF market_data FOR VALUES FROM ('2024-03-01') TO ('2024-04-01');
CREATE TABLE market_data_2024_04 PARTITION OF market_data FOR VALUES FROM ('2024-04-01') TO ('2024-05-01');
CREATE TABLE market_data_2024_05 PARTITION OF market_data FOR VALUES FROM ('2024-05-01') TO ('2024-06-01');
CREATE TABLE market_data_2024_06 PARTITION OF market_data FOR VALUES FROM ('2024-06-01') TO ('2024-07-01');
CREATE TABLE market_data_2024_07 PARTITION OF market_data FOR VALUES FROM ('2024-07-01') TO ('2024-08-01');
CREATE TABLE market_data_2024_08 PARTITION OF market_data FOR VALUES FROM ('2024-08-01') TO ('2024-09-01');
CREATE TABLE market_data_2024_09 PARTITION OF market_data FOR VALUES FROM ('2024-09-01') TO ('2024-10-01');
CREATE TABLE market_data_2024_10 PARTITION OF market_data FOR VALUES FROM ('2024-10-01') TO ('2024-11-01');
CREATE TABLE market_data_2024_11 PARTITION OF market_data FOR VALUES FROM ('2024-11-01') TO ('2024-12-01');
CREATE TABLE market_data_2024_12 PARTITION OF market_data FOR VALUES FROM ('2024-12-01') TO ('2025-01-01');

-- ============================================================================
-- RISK AND PERFORMANCE TABLES
-- ============================================================================

-- Risk metrics table for storing calculated risk measures
CREATE TABLE risk_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    calculation_date DATE NOT NULL,
    volatility DECIMAL(10,6),
    var_95 DECIMAL(10,6),
    var_99 DECIMAL(10,6),
    cvar_95 DECIMAL(10,6),
    cvar_99 DECIMAL(10,6),
    sharpe_ratio DECIMAL(10,6),
    sortino_ratio DECIMAL(10,6),
    max_drawdown DECIMAL(10,6),
    beta DECIMAL(10,6),
    alpha DECIMAL(10,6),
    treynor_ratio DECIMAL(10,6),
    information_ratio DECIMAL(10,6),
    quantum_enhanced_metrics JSONB,
    calculation_method VARCHAR(50) DEFAULT 'classical' CHECK (calculation_method IN ('classical', 'quantum_enhanced', 'hybrid')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(portfolio_id, calculation_date)
);

-- Performance metrics for tracking portfolio performance over time
CREATE TABLE performance_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    total_value DECIMAL(15,2),
    daily_return DECIMAL(10,6),
    cumulative_return DECIMAL(10,6),
    benchmark_return DECIMAL(10,6),
    excess_return DECIMAL(10,6),
    tracking_error DECIMAL(10,6),
    information_ratio DECIMAL(10,6),
    quantum_score DECIMAL(5,4),
    rebalancing_needed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(portfolio_id, date)
);

-- ============================================================================
-- COMPLIANCE AND AUDIT TABLES
-- ============================================================================

-- Compliance logs for regulatory and audit purposes
CREATE TABLE compliance_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    portfolio_id UUID REFERENCES portfolios(id) ON DELETE SET NULL,
    action_type VARCHAR(100) NOT NULL,
    action_description TEXT,
    ip_address INET,
    user_agent TEXT,
    risk_level VARCHAR(20) DEFAULT 'low' CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    compliance_status VARCHAR(50) DEFAULT 'compliant' CHECK (compliance_status IN ('compliant', 'warning', 'violation', 'pending_review')),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

-- Users indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_active ON users(is_active) WHERE is_active = TRUE;

-- Assets indexes
CREATE INDEX idx_assets_symbol ON assets(symbol);
CREATE INDEX idx_assets_type ON assets(asset_type);
CREATE INDEX idx_assets_sector ON assets(sector);
CREATE INDEX idx_assets_active ON assets(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_assets_quantum_score ON assets(quantum_score DESC);

-- Portfolios indexes
CREATE INDEX idx_portfolios_user_id ON portfolios(user_id);
CREATE INDEX idx_portfolios_strategy ON portfolios(strategy_type);
CREATE INDEX idx_portfolios_active ON portfolios(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_portfolios_risk_tolerance ON portfolios(risk_tolerance);

-- Allocations indexes
CREATE INDEX idx_allocations_portfolio_id ON allocations(portfolio_id);
CREATE INDEX idx_allocations_asset_id ON allocations(asset_id);
CREATE INDEX idx_allocations_type ON allocations(allocation_type);
CREATE INDEX idx_allocations_effective_date ON allocations(effective_date);
CREATE INDEX idx_allocations_portfolio_asset ON allocations(portfolio_id, asset_id);

-- Market data indexes (on each partition)
CREATE INDEX idx_market_data_asset_date ON market_data(asset_id, date);
CREATE INDEX idx_market_data_date ON market_data(date);
CREATE INDEX idx_market_data_close_price ON market_data(close_price);

-- Quantum sessions indexes
CREATE INDEX idx_quantum_sessions_user_id ON quantum_sessions(user_id);
CREATE INDEX idx_quantum_sessions_type ON quantum_sessions(session_type);
CREATE INDEX idx_quantum_sessions_status ON quantum_sessions(status);
CREATE INDEX idx_quantum_sessions_created_at ON quantum_sessions(created_at);

-- Optimization runs indexes
CREATE INDEX idx_optimization_runs_portfolio_id ON optimization_runs(portfolio_id);
CREATE INDEX idx_optimization_runs_algorithm ON optimization_runs(algorithm_type);
CREATE INDEX idx_optimization_runs_status ON optimization_runs(status);
CREATE INDEX idx_optimization_runs_created_at ON optimization_runs(created_at);

-- Risk metrics indexes
CREATE INDEX idx_risk_metrics_portfolio_id ON risk_metrics(portfolio_id);
CREATE INDEX idx_risk_metrics_date ON risk_metrics(calculation_date);
CREATE INDEX idx_risk_metrics_method ON risk_metrics(calculation_method);

-- Performance metrics indexes
CREATE INDEX idx_performance_metrics_portfolio_id ON performance_metrics(portfolio_id);
CREATE INDEX idx_performance_metrics_date ON performance_metrics(date);
CREATE INDEX idx_performance_metrics_return ON performance_metrics(daily_return);

-- Compliance logs indexes
CREATE INDEX idx_compliance_logs_user_id ON compliance_logs(user_id);
CREATE INDEX idx_compliance_logs_portfolio_id ON compliance_logs(portfolio_id);
CREATE INDEX idx_compliance_logs_action_type ON compliance_logs(action_type);
CREATE INDEX idx_compliance_logs_created_at ON compliance_logs(created_at);
CREATE INDEX idx_compliance_logs_status ON compliance_logs(compliance_status);

-- Full-text search indexes
CREATE INDEX idx_assets_name_gin ON assets USING gin(to_tsvector('english', name));
CREATE INDEX idx_portfolios_name_gin ON portfolios USING gin(to_tsvector('english', name));

-- ============================================================================
-- TRIGGERS FOR UPDATED_AT TIMESTAMPS
-- ============================================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_assets_updated_at BEFORE UPDATE ON assets FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_portfolios_updated_at BEFORE UPDATE ON portfolios FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_market_data_updated_at BEFORE UPDATE ON market_data FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================================

-- Portfolio summary view
CREATE VIEW portfolio_summary AS
SELECT 
    p.id,
    p.name,
    p.strategy_type,
    p.risk_tolerance,
    p.target_return,
    p.total_value,
    p.currency,
    u.username as owner,
    COUNT(DISTINCT a.asset_id) as num_assets,
    AVG(ass.quantum_score) as avg_quantum_score,
    p.created_at
FROM portfolios p
JOIN users u ON p.user_id = u.id
LEFT JOIN allocations a ON p.id = a.portfolio_id AND a.allocation_type = 'current'
LEFT JOIN assets ass ON a.asset_id = ass.id
WHERE p.is_active = TRUE
GROUP BY p.id, p.name, p.strategy_type, p.risk_tolerance, p.target_return, p.total_value, p.currency, u.username, p.created_at;

-- Asset performance view
CREATE VIEW asset_performance AS
SELECT 
    a.id,
    a.symbol,
    a.name,
    a.asset_type,
    a.quantum_score,
    md.close_price as current_price,
    md.date as price_date,
    LAG(md.close_price) OVER (PARTITION BY a.id ORDER BY md.date) as prev_price,
    (md.close_price - LAG(md.close_price) OVER (PARTITION BY a.id ORDER BY md.date)) / 
    LAG(md.close_price) OVER (PARTITION BY a.id ORDER BY md.date) as daily_return
FROM assets a
JOIN market_data md ON a.id = md.asset_id
WHERE a.is_active = TRUE;

-- ============================================================================
-- FUNCTIONS FOR DATA MAINTENANCE
-- ============================================================================

-- Function to create new market data partitions
CREATE OR REPLACE FUNCTION create_market_data_partition(partition_date DATE)
RETURNS VOID AS $$
DECLARE
    partition_name TEXT;
    start_date DATE;
    end_date DATE;
BEGIN
    partition_name := 'market_data_' || to_char(partition_date, 'YYYY_MM');
    start_date := date_trunc('month', partition_date);
    end_date := start_date + interval '1 month';
    
    EXECUTE format('CREATE TABLE IF NOT EXISTS %I PARTITION OF market_data FOR VALUES FROM (%L) TO (%L)',
                   partition_name, start_date, end_date);
END;
$$ LANGUAGE plpgsql;

-- Function to clean old market data (keep last 5 years)
CREATE OR REPLACE FUNCTION clean_old_market_data()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM market_data WHERE date < CURRENT_DATE - INTERVAL '5 years';
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- GRANTS AND PERMISSIONS
-- ============================================================================

-- Create application user (adjust as needed)
-- CREATE USER quantum_app WITH PASSWORD 'secure_password';
-- GRANT CONNECT ON DATABASE quantum_portfolio TO quantum_app;
-- GRANT USAGE ON SCHEMA public TO quantum_app;
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO quantum_app;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO quantum_app;

-- ============================================================================
-- COMMENTS FOR DOCUMENTATION
-- ============================================================================

COMMENT ON TABLE users IS 'User accounts and authentication information';
COMMENT ON TABLE assets IS 'Financial instruments with quantum scores and metadata';
COMMENT ON TABLE portfolios IS 'User portfolios with optimization settings';
COMMENT ON TABLE allocations IS 'Portfolio asset allocations (current and historical)';
COMMENT ON TABLE quantum_sessions IS 'Quantum computing session tracking';
COMMENT ON TABLE optimization_runs IS 'Portfolio optimization execution logs';
COMMENT ON TABLE market_data IS 'Historical market data (partitioned by date)';
COMMENT ON TABLE risk_metrics IS 'Calculated risk measures for portfolios';
COMMENT ON TABLE performance_metrics IS 'Portfolio performance tracking over time';
COMMENT ON TABLE compliance_logs IS 'Regulatory compliance and audit trails';

COMMENT ON COLUMN assets.quantum_score IS 'Quantum-enhanced scoring for asset selection (0-1 scale)';
COMMENT ON COLUMN portfolios.strategy_type IS 'Portfolio optimization strategy type';
COMMENT ON COLUMN portfolios.risk_tolerance IS 'Risk tolerance level (0-1 scale)';
COMMENT ON COLUMN portfolios.esg_weight IS 'ESG factor weight in optimization (0-1 scale)';
COMMENT ON COLUMN quantum_sessions.backend_name IS 'Quantum backend used (aer_simulator, ibm_quantum, etc.)';
COMMENT ON COLUMN optimization_runs.algorithm_type IS 'Optimization algorithm used';
COMMENT ON COLUMN risk_metrics.quantum_enhanced_metrics IS 'JSON object containing quantum-enhanced risk calculations'; 
-- PostgreSQL 14+ compatible

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "btree_gin";

-- ============================================================================
-- CORE TABLES
-- ============================================================================

-- Users table for authentication and user management
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    role VARCHAR(50) DEFAULT 'user' CHECK (role IN ('user', 'admin', 'quantum_analyst')),
    preferences JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP WITH TIME ZONE
);

-- Assets table for financial instruments
CREATE TABLE assets (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    symbol VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    asset_type VARCHAR(50) NOT NULL CHECK (asset_type IN ('stock', 'bond', 'etf', 'crypto', 'commodity', 'forex')),
    sector VARCHAR(100),
    market_cap DECIMAL(20,2),
    quantum_score DECIMAL(5,4) DEFAULT 0.0,
    volatility DECIMAL(10,6),
    beta DECIMAL(10,6),
    sharpe_ratio DECIMAL(10,6),
    esg_score DECIMAL(5,4),
    is_active BOOLEAN DEFAULT TRUE,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Portfolios table for user portfolios
CREATE TABLE portfolios (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    strategy_type VARCHAR(50) DEFAULT 'quantum_optimized' CHECK (strategy_type IN ('classical', 'quantum_optimized', 'hybrid', 'esg_focused')),
    risk_tolerance DECIMAL(3,2) DEFAULT 0.5 CHECK (risk_tolerance >= 0.0 AND risk_tolerance <= 1.0),
    target_return DECIMAL(5,4) DEFAULT 0.08,
    esg_weight DECIMAL(3,2) DEFAULT 0.3 CHECK (esg_weight >= 0.0 AND esg_weight <= 1.0),
    total_value DECIMAL(15,2) DEFAULT 0.0,
    currency VARCHAR(3) DEFAULT 'USD',
    is_active BOOLEAN DEFAULT TRUE,
    settings JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Portfolio allocations (current and historical)
CREATE TABLE allocations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    asset_id UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    weight DECIMAL(8,6) NOT NULL CHECK (weight >= 0.0 AND weight <= 1.0),
    quantity DECIMAL(15,6),
    value DECIMAL(15,2),
    allocation_type VARCHAR(50) DEFAULT 'current' CHECK (allocation_type IN ('current', 'target', 'historical')),
    source VARCHAR(50) DEFAULT 'manual' CHECK (source IN ('manual', 'quantum_optimization', 'rebalancing', 'import')),
    effective_date TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(portfolio_id, asset_id, allocation_type, effective_date)
);

-- ============================================================================
-- QUANTUM COMPUTING TABLES
-- ============================================================================

-- Quantum sessions for tracking quantum computing operations
CREATE TABLE quantum_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    session_type VARCHAR(50) NOT NULL CHECK (session_type IN ('optimization', 'risk_calculation', 'prediction', 'backtesting')),
    backend_name VARCHAR(100) DEFAULT 'aer_simulator',
    qubits_used INTEGER,
    shots INTEGER DEFAULT 1000,
    execution_time_ms INTEGER,
    status VARCHAR(50) DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'completed', 'failed', 'cancelled')),
    error_message TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE
);

-- Optimization runs for tracking quantum optimization executions
CREATE TABLE optimization_runs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    quantum_session_id UUID REFERENCES quantum_sessions(id) ON DELETE SET NULL,
    algorithm_type VARCHAR(50) NOT NULL CHECK (algorithm_type IN ('qaoa', 'vqe', 'quantum_annealing', 'hybrid', 'classical')),
    objective_function VARCHAR(100) DEFAULT 'sharpe_ratio',
    constraints JSONB DEFAULT '{}',
    parameters JSONB DEFAULT '{}',
    initial_weights JSONB,
    optimized_weights JSONB,
    performance_metrics JSONB,
    execution_time_ms INTEGER,
    convergence_iterations INTEGER,
    status VARCHAR(50) DEFAULT 'pending' CHECK (status IN ('pending', 'running', 'completed', 'failed', 'cancelled')),
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE
);

-- ============================================================================
-- MARKET DATA TABLES
-- ============================================================================

-- Market data table (partitioned by date for performance)
CREATE TABLE market_data (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    open_price DECIMAL(15,6),
    high_price DECIMAL(15,6),
    low_price DECIMAL(15,6),
    close_price DECIMAL(15,6) NOT NULL,
    volume BIGINT,
    adjusted_close DECIMAL(15,6),
    dividend_amount DECIMAL(10,4) DEFAULT 0.0,
    split_ratio DECIMAL(10,6) DEFAULT 1.0,
    source VARCHAR(50) DEFAULT 'yahoo_finance',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
) PARTITION BY RANGE (date);

-- Create partitions for market data (monthly partitions)
CREATE TABLE market_data_2024_01 PARTITION OF market_data FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
CREATE TABLE market_data_2024_02 PARTITION OF market_data FOR VALUES FROM ('2024-02-01') TO ('2024-03-01');
CREATE TABLE market_data_2024_03 PARTITION OF market_data FOR VALUES FROM ('2024-03-01') TO ('2024-04-01');
CREATE TABLE market_data_2024_04 PARTITION OF market_data FOR VALUES FROM ('2024-04-01') TO ('2024-05-01');
CREATE TABLE market_data_2024_05 PARTITION OF market_data FOR VALUES FROM ('2024-05-01') TO ('2024-06-01');
CREATE TABLE market_data_2024_06 PARTITION OF market_data FOR VALUES FROM ('2024-06-01') TO ('2024-07-01');
CREATE TABLE market_data_2024_07 PARTITION OF market_data FOR VALUES FROM ('2024-07-01') TO ('2024-08-01');
CREATE TABLE market_data_2024_08 PARTITION OF market_data FOR VALUES FROM ('2024-08-01') TO ('2024-09-01');
CREATE TABLE market_data_2024_09 PARTITION OF market_data FOR VALUES FROM ('2024-09-01') TO ('2024-10-01');
CREATE TABLE market_data_2024_10 PARTITION OF market_data FOR VALUES FROM ('2024-10-01') TO ('2024-11-01');
CREATE TABLE market_data_2024_11 PARTITION OF market_data FOR VALUES FROM ('2024-11-01') TO ('2024-12-01');
CREATE TABLE market_data_2024_12 PARTITION OF market_data FOR VALUES FROM ('2024-12-01') TO ('2025-01-01');

-- ============================================================================
-- RISK AND PERFORMANCE TABLES
-- ============================================================================

-- Risk metrics table for storing calculated risk measures
CREATE TABLE risk_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    calculation_date DATE NOT NULL,
    volatility DECIMAL(10,6),
    var_95 DECIMAL(10,6),
    var_99 DECIMAL(10,6),
    cvar_95 DECIMAL(10,6),
    cvar_99 DECIMAL(10,6),
    sharpe_ratio DECIMAL(10,6),
    sortino_ratio DECIMAL(10,6),
    max_drawdown DECIMAL(10,6),
    beta DECIMAL(10,6),
    alpha DECIMAL(10,6),
    treynor_ratio DECIMAL(10,6),
    information_ratio DECIMAL(10,6),
    quantum_enhanced_metrics JSONB,
    calculation_method VARCHAR(50) DEFAULT 'classical' CHECK (calculation_method IN ('classical', 'quantum_enhanced', 'hybrid')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(portfolio_id, calculation_date)
);

-- Performance metrics for tracking portfolio performance over time
CREATE TABLE performance_metrics (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    total_value DECIMAL(15,2),
    daily_return DECIMAL(10,6),
    cumulative_return DECIMAL(10,6),
    benchmark_return DECIMAL(10,6),
    excess_return DECIMAL(10,6),
    tracking_error DECIMAL(10,6),
    information_ratio DECIMAL(10,6),
    quantum_score DECIMAL(5,4),
    rebalancing_needed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(portfolio_id, date)
);

-- ============================================================================
-- COMPLIANCE AND AUDIT TABLES
-- ============================================================================

-- Compliance logs for regulatory and audit purposes
CREATE TABLE compliance_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    portfolio_id UUID REFERENCES portfolios(id) ON DELETE SET NULL,
    action_type VARCHAR(100) NOT NULL,
    action_description TEXT,
    ip_address INET,
    user_agent TEXT,
    risk_level VARCHAR(20) DEFAULT 'low' CHECK (risk_level IN ('low', 'medium', 'high', 'critical')),
    compliance_status VARCHAR(50) DEFAULT 'compliant' CHECK (compliance_status IN ('compliant', 'warning', 'violation', 'pending_review')),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- INDEXES FOR PERFORMANCE
-- ============================================================================

-- Users indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_active ON users(is_active) WHERE is_active = TRUE;

-- Assets indexes
CREATE INDEX idx_assets_symbol ON assets(symbol);
CREATE INDEX idx_assets_type ON assets(asset_type);
CREATE INDEX idx_assets_sector ON assets(sector);
CREATE INDEX idx_assets_active ON assets(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_assets_quantum_score ON assets(quantum_score DESC);

-- Portfolios indexes
CREATE INDEX idx_portfolios_user_id ON portfolios(user_id);
CREATE INDEX idx_portfolios_strategy ON portfolios(strategy_type);
CREATE INDEX idx_portfolios_active ON portfolios(is_active) WHERE is_active = TRUE;
CREATE INDEX idx_portfolios_risk_tolerance ON portfolios(risk_tolerance);

-- Allocations indexes
CREATE INDEX idx_allocations_portfolio_id ON allocations(portfolio_id);
CREATE INDEX idx_allocations_asset_id ON allocations(asset_id);
CREATE INDEX idx_allocations_type ON allocations(allocation_type);
CREATE INDEX idx_allocations_effective_date ON allocations(effective_date);
CREATE INDEX idx_allocations_portfolio_asset ON allocations(portfolio_id, asset_id);

-- Market data indexes (on each partition)
CREATE INDEX idx_market_data_asset_date ON market_data(asset_id, date);
CREATE INDEX idx_market_data_date ON market_data(date);
CREATE INDEX idx_market_data_close_price ON market_data(close_price);

-- Quantum sessions indexes
CREATE INDEX idx_quantum_sessions_user_id ON quantum_sessions(user_id);
CREATE INDEX idx_quantum_sessions_type ON quantum_sessions(session_type);
CREATE INDEX idx_quantum_sessions_status ON quantum_sessions(status);
CREATE INDEX idx_quantum_sessions_created_at ON quantum_sessions(created_at);

-- Optimization runs indexes
CREATE INDEX idx_optimization_runs_portfolio_id ON optimization_runs(portfolio_id);
CREATE INDEX idx_optimization_runs_algorithm ON optimization_runs(algorithm_type);
CREATE INDEX idx_optimization_runs_status ON optimization_runs(status);
CREATE INDEX idx_optimization_runs_created_at ON optimization_runs(created_at);

-- Risk metrics indexes
CREATE INDEX idx_risk_metrics_portfolio_id ON risk_metrics(portfolio_id);
CREATE INDEX idx_risk_metrics_date ON risk_metrics(calculation_date);
CREATE INDEX idx_risk_metrics_method ON risk_metrics(calculation_method);

-- Performance metrics indexes
CREATE INDEX idx_performance_metrics_portfolio_id ON performance_metrics(portfolio_id);
CREATE INDEX idx_performance_metrics_date ON performance_metrics(date);
CREATE INDEX idx_performance_metrics_return ON performance_metrics(daily_return);

-- Compliance logs indexes
CREATE INDEX idx_compliance_logs_user_id ON compliance_logs(user_id);
CREATE INDEX idx_compliance_logs_portfolio_id ON compliance_logs(portfolio_id);
CREATE INDEX idx_compliance_logs_action_type ON compliance_logs(action_type);
CREATE INDEX idx_compliance_logs_created_at ON compliance_logs(created_at);
CREATE INDEX idx_compliance_logs_status ON compliance_logs(compliance_status);

-- Full-text search indexes
CREATE INDEX idx_assets_name_gin ON assets USING gin(to_tsvector('english', name));
CREATE INDEX idx_portfolios_name_gin ON portfolios USING gin(to_tsvector('english', name));

-- ============================================================================
-- TRIGGERS FOR UPDATED_AT TIMESTAMPS
-- ============================================================================

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_assets_updated_at BEFORE UPDATE ON assets FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_portfolios_updated_at BEFORE UPDATE ON portfolios FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_market_data_updated_at BEFORE UPDATE ON market_data FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- VIEWS FOR COMMON QUERIES
-- ============================================================================

-- Portfolio summary view
CREATE VIEW portfolio_summary AS
SELECT 
    p.id,
    p.name,
    p.strategy_type,
    p.risk_tolerance,
    p.target_return,
    p.total_value,
    p.currency,
    u.username as owner,
    COUNT(DISTINCT a.asset_id) as num_assets,
    AVG(ass.quantum_score) as avg_quantum_score,
    p.created_at
FROM portfolios p
JOIN users u ON p.user_id = u.id
LEFT JOIN allocations a ON p.id = a.portfolio_id AND a.allocation_type = 'current'
LEFT JOIN assets ass ON a.asset_id = ass.id
WHERE p.is_active = TRUE
GROUP BY p.id, p.name, p.strategy_type, p.risk_tolerance, p.target_return, p.total_value, p.currency, u.username, p.created_at;

-- Asset performance view
CREATE VIEW asset_performance AS
SELECT 
    a.id,
    a.symbol,
    a.name,
    a.asset_type,
    a.quantum_score,
    md.close_price as current_price,
    md.date as price_date,
    LAG(md.close_price) OVER (PARTITION BY a.id ORDER BY md.date) as prev_price,
    (md.close_price - LAG(md.close_price) OVER (PARTITION BY a.id ORDER BY md.date)) / 
    LAG(md.close_price) OVER (PARTITION BY a.id ORDER BY md.date) as daily_return
FROM assets a
JOIN market_data md ON a.id = md.asset_id
WHERE a.is_active = TRUE;

-- ============================================================================
-- FUNCTIONS FOR DATA MAINTENANCE
-- ============================================================================

-- Function to create new market data partitions
CREATE OR REPLACE FUNCTION create_market_data_partition(partition_date DATE)
RETURNS VOID AS $$
DECLARE
    partition_name TEXT;
    start_date DATE;
    end_date DATE;
BEGIN
    partition_name := 'market_data_' || to_char(partition_date, 'YYYY_MM');
    start_date := date_trunc('month', partition_date);
    end_date := start_date + interval '1 month';
    
    EXECUTE format('CREATE TABLE IF NOT EXISTS %I PARTITION OF market_data FOR VALUES FROM (%L) TO (%L)',
                   partition_name, start_date, end_date);
END;
$$ LANGUAGE plpgsql;

-- Function to clean old market data (keep last 5 years)
CREATE OR REPLACE FUNCTION clean_old_market_data()
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM market_data WHERE date < CURRENT_DATE - INTERVAL '5 years';
    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- ============================================================================
-- GRANTS AND PERMISSIONS
-- ============================================================================

-- Create application user (adjust as needed)
-- CREATE USER quantum_app WITH PASSWORD 'secure_password';
-- GRANT CONNECT ON DATABASE quantum_portfolio TO quantum_app;
-- GRANT USAGE ON SCHEMA public TO quantum_app;
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO quantum_app;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO quantum_app;

-- ============================================================================
-- COMMENTS FOR DOCUMENTATION
-- ============================================================================

COMMENT ON TABLE users IS 'User accounts and authentication information';
COMMENT ON TABLE assets IS 'Financial instruments with quantum scores and metadata';
COMMENT ON TABLE portfolios IS 'User portfolios with optimization settings';
COMMENT ON TABLE allocations IS 'Portfolio asset allocations (current and historical)';
COMMENT ON TABLE quantum_sessions IS 'Quantum computing session tracking';
COMMENT ON TABLE optimization_runs IS 'Portfolio optimization execution logs';
COMMENT ON TABLE market_data IS 'Historical market data (partitioned by date)';
COMMENT ON TABLE risk_metrics IS 'Calculated risk measures for portfolios';
COMMENT ON TABLE performance_metrics IS 'Portfolio performance tracking over time';
COMMENT ON TABLE compliance_logs IS 'Regulatory compliance and audit trails';

COMMENT ON COLUMN assets.quantum_score IS 'Quantum-enhanced scoring for asset selection (0-1 scale)';
COMMENT ON COLUMN portfolios.strategy_type IS 'Portfolio optimization strategy type';
COMMENT ON COLUMN portfolios.risk_tolerance IS 'Risk tolerance level (0-1 scale)';
COMMENT ON COLUMN portfolios.esg_weight IS 'ESG factor weight in optimization (0-1 scale)';
COMMENT ON COLUMN quantum_sessions.backend_name IS 'Quantum backend used (aer_simulator, ibm_quantum, etc.)';
COMMENT ON COLUMN optimization_runs.algorithm_type IS 'Optimization algorithm used';
COMMENT ON COLUMN risk_metrics.quantum_enhanced_metrics IS 'JSON object containing quantum-enhanced risk calculations'; 