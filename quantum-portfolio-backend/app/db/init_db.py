"""
Database Initialization Script

This script initializes the quantum portfolio optimization database with:
- Database schema creation
- Initial data seeding
- Index creation
- User setup
"""

import asyncio
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models import Base
from app.models.user import User
from app.models.portfolio import Portfolio, PortfolioAsset
from app.models.market_data import Asset, MarketData
from app.services.auth_service import get_password_hash
import structlog

logger = structlog.get_logger()

class DatabaseInitializer:
    """Database initialization and setup"""
    
    def __init__(self):
        self.engine = create_engine(settings.DATABASE_URL)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_database(self):
        """Create database if it doesn't exist"""
        try:
            # Connect to PostgreSQL server (not specific database)
            server_engine = create_engine(
                f"postgresql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/postgres"
            )
            
            with server_engine.connect() as conn:
                # Check if database exists
                result = conn.execute(text(
                    "SELECT 1 FROM pg_database WHERE datname = :db_name"
                ), {"db_name": settings.DB_NAME})
                
                if not result.fetchone():
                    # Create database
                    conn.execute(text(f"CREATE DATABASE {settings.DB_NAME}"))
                    logger.info(f"Database {settings.DB_NAME} created successfully")
                else:
                    logger.info(f"Database {settings.DB_NAME} already exists")
            
            server_engine.dispose()
            
        except Exception as e:
            logger.error(f"Failed to create database: {e}")
            raise
    
    def create_tables(self):
        """Create all database tables"""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("All database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            raise
    
    def create_indexes(self):
        """Create database indexes for performance"""
        try:
            with self.engine.connect() as conn:
                # Create additional indexes for performance
                indexes = [
                    "CREATE INDEX IF NOT EXISTS idx_market_data_asset_date_btree ON market_data USING btree (asset_id, date);",
                    "CREATE INDEX IF NOT EXISTS idx_allocations_portfolio_asset_btree ON allocations USING btree (portfolio_id, asset_id);",
                    "CREATE INDEX IF NOT EXISTS idx_quantum_sessions_user_status ON quantum_sessions USING btree (user_id, status);",
                    "CREATE INDEX IF NOT EXISTS idx_optimization_runs_portfolio_algorithm ON optimization_runs USING btree (portfolio_id, algorithm_type);",
                    "CREATE INDEX IF NOT EXISTS idx_risk_metrics_portfolio_date ON risk_metrics USING btree (portfolio_id, calculation_date);",
                    "CREATE INDEX IF NOT EXISTS idx_performance_metrics_portfolio_date ON performance_metrics USING btree (portfolio_id, date);"
                ]
                
                for index_sql in indexes:
                    conn.execute(text(index_sql))
                
                conn.commit()
                logger.info("Database indexes created successfully")
                
        except Exception as e:
            logger.error(f"Failed to create indexes: {e}")
            raise
    
    def seed_initial_data(self):
        """Seed database with initial data"""
        try:
            db = self.SessionLocal()
            
            # Create admin user
            admin_user = User(
                email="admin@quantumportfolio.com",
                username="admin",
                hashed_password=get_password_hash("admin123"),
                first_name="Admin",
                last_name="User",
                is_active=True,
                is_verified=True,
                role="admin"
            )
            
            # Check if admin user already exists
            existing_admin = db.query(User).filter(User.email == admin_user.email).first()
            if not existing_admin:
                db.add(admin_user)
                logger.info("Admin user created")
            else:
                logger.info("Admin user already exists")
            
            # Create sample assets
            sample_assets = [
                {
                    "symbol": "AAPL",
                    "name": "Apple Inc.",
                    "asset_type": "stock",
                    "sector": "Technology",
                    "market_cap": 2500000000000,
                    "quantum_score": 0.85,
                    "volatility": 0.25,
                    "beta": 1.15,
                    "sharpe_ratio": 1.8,
                    "esg_score": 0.75
                },
                {
                    "symbol": "MSFT",
                    "name": "Microsoft Corporation",
                    "asset_type": "stock",
                    "sector": "Technology",
                    "market_cap": 2200000000000,
                    "quantum_score": 0.82,
                    "volatility": 0.22,
                    "beta": 1.05,
                    "sharpe_ratio": 1.9,
                    "esg_score": 0.80
                },
                {
                    "symbol": "GOOGL",
                    "name": "Alphabet Inc.",
                    "asset_type": "stock",
                    "sector": "Technology",
                    "market_cap": 1800000000000,
                    "quantum_score": 0.78,
                    "volatility": 0.28,
                    "beta": 1.10,
                    "sharpe_ratio": 1.6,
                    "esg_score": 0.70
                },
                {
                    "symbol": "TSLA",
                    "name": "Tesla Inc.",
                    "asset_type": "stock",
                    "sector": "Automotive",
                    "market_cap": 800000000000,
                    "quantum_score": 0.90,
                    "volatility": 0.45,
                    "beta": 1.8,
                    "sharpe_ratio": 1.2,
                    "esg_score": 0.95
                },
                {
                    "symbol": "SPY",
                    "name": "SPDR S&P 500 ETF Trust",
                    "asset_type": "etf",
                    "sector": "ETF",
                    "market_cap": 400000000000,
                    "quantum_score": 0.65,
                    "volatility": 0.18,
                    "beta": 1.0,
                    "sharpe_ratio": 1.5,
                    "esg_score": 0.60
                },
                {
                    "symbol": "QQQ",
                    "name": "Invesco QQQ Trust",
                    "asset_type": "etf",
                    "sector": "ETF",
                    "market_cap": 200000000000,
                    "quantum_score": 0.70,
                    "volatility": 0.22,
                    "beta": 1.1,
                    "sharpe_ratio": 1.7,
                    "esg_score": 0.65
                },
                {
                    "symbol": "BTC-USD",
                    "name": "Bitcoin",
                    "asset_type": "crypto",
                    "sector": "Cryptocurrency",
                    "market_cap": 1000000000000,
                    "quantum_score": 0.95,
                    "volatility": 0.80,
                    "beta": 2.5,
                    "sharpe_ratio": 0.8,
                    "esg_score": 0.40
                },
                {
                    "symbol": "ETH-USD",
                    "name": "Ethereum",
                    "asset_type": "crypto",
                    "sector": "Cryptocurrency",
                    "market_cap": 400000000000,
                    "quantum_score": 0.88,
                    "volatility": 0.75,
                    "beta": 2.2,
                    "sharpe_ratio": 0.9,
                    "esg_score": 0.45
                }
            ]
            
            # Add sample assets
            for asset_data in sample_assets:
                existing_asset = db.query(Asset).filter(Asset.symbol == asset_data["symbol"]).first()
                if not existing_asset:
                    asset = Asset(**asset_data)
                    db.add(asset)
                    logger.info(f"Asset {asset_data['symbol']} created")
                else:
                    logger.info(f"Asset {asset_data['symbol']} already exists")
            
            # Create sample portfolio for admin user
            if not existing_admin:
                sample_portfolio = Portfolio(
                    user_id=admin_user.id,
                    name="Quantum Optimized Portfolio",
                    description="Sample portfolio demonstrating quantum optimization",
                    strategy_type="quantum_optimized",
                    risk_tolerance=0.6,
                    target_return=0.12,
                    esg_weight=0.4,
                    total_value=100000.00
                )
                db.add(sample_portfolio)
                db.flush()  # Get the portfolio ID
                
                # Add sample allocations
                sample_allocations = [
                    {"symbol": "AAPL", "weight": 0.25, "quantity": 100, "value": 25000.00},
                    {"symbol": "MSFT", "weight": 0.20, "quantity": 80, "value": 20000.00},
                    {"symbol": "GOOGL", "weight": 0.15, "quantity": 50, "value": 15000.00},
                    {"symbol": "TSLA", "weight": 0.10, "quantity": 200, "value": 10000.00},
                    {"symbol": "SPY", "weight": 0.20, "quantity": 200, "value": 20000.00},
                    {"symbol": "QQQ", "weight": 0.10, "quantity": 100, "value": 10000.00}
                ]
                
                for allocation_data in sample_allocations:
                    asset = db.query(Asset).filter(Asset.symbol == allocation_data["symbol"]).first()
                    if asset:
                        allocation = PortfolioAsset(
                            portfolio_id=sample_portfolio.id,
                            asset_id=asset.id,
                            weight=allocation_data["weight"],
                            quantity=allocation_data["quantity"],
                            value=allocation_data["value"],
                            allocation_type="current",
                            source="manual"
                        )
                        db.add(allocation)
                
                logger.info("Sample portfolio created for admin user")
            
            db.commit()
            logger.info("Initial data seeded successfully")
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to seed initial data: {e}")
            raise
        finally:
            db.close()
    
    def create_partitions(self):
        """Create table partitions for market data"""
        try:
            with self.engine.connect() as conn:
                # Create partitions for the next 12 months
                from datetime import datetime, timedelta
                import calendar
                
                current_date = datetime.now()
                for i in range(12):
                    partition_date = current_date + timedelta(days=30*i)
                    year = partition_date.year
                    month = partition_date.month
                    
                    # Calculate start and end dates for the partition
                    start_date = datetime(year, month, 1).date()
                    if month == 12:
                        end_date = datetime(year + 1, 1, 1).date()
                    else:
                        end_date = datetime(year, month + 1, 1).date()
                    
                    partition_name = f"market_data_{year}_{month:02d}"
                    
                    # Create partition if it doesn't exist
                    partition_sql = f"""
                    CREATE TABLE IF NOT EXISTS {partition_name} 
                    PARTITION OF market_data 
                    FOR VALUES FROM ('{start_date}') TO ('{end_date}');
                    """
                    
                    conn.execute(text(partition_sql))
                
                conn.commit()
                logger.info("Market data partitions created successfully")
                
        except Exception as e:
            logger.error(f"Failed to create partitions: {e}")
            raise
    
    def initialize_database(self):
        """Complete database initialization"""
        try:
            logger.info("Starting database initialization...")
            
            # Create database
            self.create_database()
            
            # Create tables
            self.create_tables()
            
            # Create indexes
            self.create_indexes()
            
            # Create partitions
            self.create_partitions()
            
            # Seed initial data
            self.seed_initial_data()
            
            logger.info("Database initialization completed successfully!")
            
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise
        finally:
            self.engine.dispose()

def main():
    """Main function to run database initialization"""
    initializer = DatabaseInitializer()
    initializer.initialize_database()

if __name__ == "__main__":
    main() 
Database Initialization Script

This script initializes the quantum portfolio optimization database with:
- Database schema creation
- Initial data seeding
- Index creation
- User setup
"""

import asyncio
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models import Base
from app.models.user import User
from app.models.portfolio import Portfolio, PortfolioAsset
from app.models.market_data import Asset, MarketData
from app.services.auth_service import get_password_hash
import structlog

logger = structlog.get_logger()

class DatabaseInitializer:
    """Database initialization and setup"""
    
    def __init__(self):
        self.engine = create_engine(settings.DATABASE_URL)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_database(self):
        """Create database if it doesn't exist"""
        try:
            # Connect to PostgreSQL server (not specific database)
            server_engine = create_engine(
                f"postgresql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/postgres"
            )
            
            with server_engine.connect() as conn:
                # Check if database exists
                result = conn.execute(text(
                    "SELECT 1 FROM pg_database WHERE datname = :db_name"
                ), {"db_name": settings.DB_NAME})
                
                if not result.fetchone():
                    # Create database
                    conn.execute(text(f"CREATE DATABASE {settings.DB_NAME}"))
                    logger.info(f"Database {settings.DB_NAME} created successfully")
                else:
                    logger.info(f"Database {settings.DB_NAME} already exists")
            
            server_engine.dispose()
            
        except Exception as e:
            logger.error(f"Failed to create database: {e}")
            raise
    
    def create_tables(self):
        """Create all database tables"""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("All database tables created successfully")
        except Exception as e:
            logger.error(f"Failed to create tables: {e}")
            raise
    
    def create_indexes(self):
        """Create database indexes for performance"""
        try:
            with self.engine.connect() as conn:
                # Create additional indexes for performance
                indexes = [
                    "CREATE INDEX IF NOT EXISTS idx_market_data_asset_date_btree ON market_data USING btree (asset_id, date);",
                    "CREATE INDEX IF NOT EXISTS idx_allocations_portfolio_asset_btree ON allocations USING btree (portfolio_id, asset_id);",
                    "CREATE INDEX IF NOT EXISTS idx_quantum_sessions_user_status ON quantum_sessions USING btree (user_id, status);",
                    "CREATE INDEX IF NOT EXISTS idx_optimization_runs_portfolio_algorithm ON optimization_runs USING btree (portfolio_id, algorithm_type);",
                    "CREATE INDEX IF NOT EXISTS idx_risk_metrics_portfolio_date ON risk_metrics USING btree (portfolio_id, calculation_date);",
                    "CREATE INDEX IF NOT EXISTS idx_performance_metrics_portfolio_date ON performance_metrics USING btree (portfolio_id, date);"
                ]
                
                for index_sql in indexes:
                    conn.execute(text(index_sql))
                
                conn.commit()
                logger.info("Database indexes created successfully")
                
        except Exception as e:
            logger.error(f"Failed to create indexes: {e}")
            raise
    
    def seed_initial_data(self):
        """Seed database with initial data"""
        try:
            db = self.SessionLocal()
            
            # Create admin user
            admin_user = User(
                email="admin@quantumportfolio.com",
                username="admin",
                hashed_password=get_password_hash("admin123"),
                first_name="Admin",
                last_name="User",
                is_active=True,
                is_verified=True,
                role="admin"
            )
            
            # Check if admin user already exists
            existing_admin = db.query(User).filter(User.email == admin_user.email).first()
            if not existing_admin:
                db.add(admin_user)
                logger.info("Admin user created")
            else:
                logger.info("Admin user already exists")
            
            # Create sample assets
            sample_assets = [
                {
                    "symbol": "AAPL",
                    "name": "Apple Inc.",
                    "asset_type": "stock",
                    "sector": "Technology",
                    "market_cap": 2500000000000,
                    "quantum_score": 0.85,
                    "volatility": 0.25,
                    "beta": 1.15,
                    "sharpe_ratio": 1.8,
                    "esg_score": 0.75
                },
                {
                    "symbol": "MSFT",
                    "name": "Microsoft Corporation",
                    "asset_type": "stock",
                    "sector": "Technology",
                    "market_cap": 2200000000000,
                    "quantum_score": 0.82,
                    "volatility": 0.22,
                    "beta": 1.05,
                    "sharpe_ratio": 1.9,
                    "esg_score": 0.80
                },
                {
                    "symbol": "GOOGL",
                    "name": "Alphabet Inc.",
                    "asset_type": "stock",
                    "sector": "Technology",
                    "market_cap": 1800000000000,
                    "quantum_score": 0.78,
                    "volatility": 0.28,
                    "beta": 1.10,
                    "sharpe_ratio": 1.6,
                    "esg_score": 0.70
                },
                {
                    "symbol": "TSLA",
                    "name": "Tesla Inc.",
                    "asset_type": "stock",
                    "sector": "Automotive",
                    "market_cap": 800000000000,
                    "quantum_score": 0.90,
                    "volatility": 0.45,
                    "beta": 1.8,
                    "sharpe_ratio": 1.2,
                    "esg_score": 0.95
                },
                {
                    "symbol": "SPY",
                    "name": "SPDR S&P 500 ETF Trust",
                    "asset_type": "etf",
                    "sector": "ETF",
                    "market_cap": 400000000000,
                    "quantum_score": 0.65,
                    "volatility": 0.18,
                    "beta": 1.0,
                    "sharpe_ratio": 1.5,
                    "esg_score": 0.60
                },
                {
                    "symbol": "QQQ",
                    "name": "Invesco QQQ Trust",
                    "asset_type": "etf",
                    "sector": "ETF",
                    "market_cap": 200000000000,
                    "quantum_score": 0.70,
                    "volatility": 0.22,
                    "beta": 1.1,
                    "sharpe_ratio": 1.7,
                    "esg_score": 0.65
                },
                {
                    "symbol": "BTC-USD",
                    "name": "Bitcoin",
                    "asset_type": "crypto",
                    "sector": "Cryptocurrency",
                    "market_cap": 1000000000000,
                    "quantum_score": 0.95,
                    "volatility": 0.80,
                    "beta": 2.5,
                    "sharpe_ratio": 0.8,
                    "esg_score": 0.40
                },
                {
                    "symbol": "ETH-USD",
                    "name": "Ethereum",
                    "asset_type": "crypto",
                    "sector": "Cryptocurrency",
                    "market_cap": 400000000000,
                    "quantum_score": 0.88,
                    "volatility": 0.75,
                    "beta": 2.2,
                    "sharpe_ratio": 0.9,
                    "esg_score": 0.45
                }
            ]
            
            # Add sample assets
            for asset_data in sample_assets:
                existing_asset = db.query(Asset).filter(Asset.symbol == asset_data["symbol"]).first()
                if not existing_asset:
                    asset = Asset(**asset_data)
                    db.add(asset)
                    logger.info(f"Asset {asset_data['symbol']} created")
                else:
                    logger.info(f"Asset {asset_data['symbol']} already exists")
            
            # Create sample portfolio for admin user
            if not existing_admin:
                sample_portfolio = Portfolio(
                    user_id=admin_user.id,
                    name="Quantum Optimized Portfolio",
                    description="Sample portfolio demonstrating quantum optimization",
                    strategy_type="quantum_optimized",
                    risk_tolerance=0.6,
                    target_return=0.12,
                    esg_weight=0.4,
                    total_value=100000.00
                )
                db.add(sample_portfolio)
                db.flush()  # Get the portfolio ID
                
                # Add sample allocations
                sample_allocations = [
                    {"symbol": "AAPL", "weight": 0.25, "quantity": 100, "value": 25000.00},
                    {"symbol": "MSFT", "weight": 0.20, "quantity": 80, "value": 20000.00},
                    {"symbol": "GOOGL", "weight": 0.15, "quantity": 50, "value": 15000.00},
                    {"symbol": "TSLA", "weight": 0.10, "quantity": 200, "value": 10000.00},
                    {"symbol": "SPY", "weight": 0.20, "quantity": 200, "value": 20000.00},
                    {"symbol": "QQQ", "weight": 0.10, "quantity": 100, "value": 10000.00}
                ]
                
                for allocation_data in sample_allocations:
                    asset = db.query(Asset).filter(Asset.symbol == allocation_data["symbol"]).first()
                    if asset:
                        allocation = PortfolioAsset(
                            portfolio_id=sample_portfolio.id,
                            asset_id=asset.id,
                            weight=allocation_data["weight"],
                            quantity=allocation_data["quantity"],
                            value=allocation_data["value"],
                            allocation_type="current",
                            source="manual"
                        )
                        db.add(allocation)
                
                logger.info("Sample portfolio created for admin user")
            
            db.commit()
            logger.info("Initial data seeded successfully")
            
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to seed initial data: {e}")
            raise
        finally:
            db.close()
    
    def create_partitions(self):
        """Create table partitions for market data"""
        try:
            with self.engine.connect() as conn:
                # Create partitions for the next 12 months
                from datetime import datetime, timedelta
                import calendar
                
                current_date = datetime.now()
                for i in range(12):
                    partition_date = current_date + timedelta(days=30*i)
                    year = partition_date.year
                    month = partition_date.month
                    
                    # Calculate start and end dates for the partition
                    start_date = datetime(year, month, 1).date()
                    if month == 12:
                        end_date = datetime(year + 1, 1, 1).date()
                    else:
                        end_date = datetime(year, month + 1, 1).date()
                    
                    partition_name = f"market_data_{year}_{month:02d}"
                    
                    # Create partition if it doesn't exist
                    partition_sql = f"""
                    CREATE TABLE IF NOT EXISTS {partition_name} 
                    PARTITION OF market_data 
                    FOR VALUES FROM ('{start_date}') TO ('{end_date}');
                    """
                    
                    conn.execute(text(partition_sql))
                
                conn.commit()
                logger.info("Market data partitions created successfully")
                
        except Exception as e:
            logger.error(f"Failed to create partitions: {e}")
            raise
    
    def initialize_database(self):
        """Complete database initialization"""
        try:
            logger.info("Starting database initialization...")
            
            # Create database
            self.create_database()
            
            # Create tables
            self.create_tables()
            
            # Create indexes
            self.create_indexes()
            
            # Create partitions
            self.create_partitions()
            
            # Seed initial data
            self.seed_initial_data()
            
            logger.info("Database initialization completed successfully!")
            
        except Exception as e:
            logger.error(f"Database initialization failed: {e}")
            raise
        finally:
            self.engine.dispose()

def main():
    """Main function to run database initialization"""
    initializer = DatabaseInitializer()
    initializer.initialize_database()

if __name__ == "__main__":
    main() 