from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base
from enum import Enum

class OptimizationStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class Portfolio(Base):
    __tablename__ = "portfolios"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    
    # Optimization parameters
    risk_tolerance = Column(Float, default=0.5)  # 0-1 scale
    target_return = Column(Float, default=0.08)  # 8% annual return
    esg_weight = Column(Float, default=0.3)  # 30% ESG weight
    max_drawdown = Column(Float, default=0.15)  # 15% max drawdown
    time_horizon = Column(Integer, default=12)  # months
    rebalance_frequency = Column(Integer, default=30)  # days
    
    # Portfolio metrics
    total_value = Column(Float, default=0.0)
    total_return = Column(Float, default=0.0)
    sharpe_ratio = Column(Float, default=0.0)
    max_drawdown_actual = Column(Float, default=0.0)
    volatility = Column(Float, default=0.0)
    beta = Column(Float, default=0.0)
    alpha = Column(Float, default=0.0)
    information_ratio = Column(Float, default=0.0)
    quantum_enhancement = Column(Float, default=0.0)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    assets = relationship("PortfolioAsset", back_populates="portfolio", cascade="all, delete-orphan")
    optimization_runs = relationship("OptimizationRun", back_populates="portfolio", cascade="all, delete-orphan")

class PortfolioAsset(Base):
    __tablename__ = "portfolio_assets"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    symbol = Column(String, nullable=False)
    name = Column(String, nullable=False)
    allocation = Column(Float, nullable=False)  # percentage
    price = Column(Float, nullable=False)
    quantity = Column(Float, nullable=False)
    
    # Asset metrics
    quantum_score = Column(Float, default=0.0)
    sharpe_ratio = Column(Float, default=0.0)
    volatility = Column(Float, default=0.0)
    esg_score = Column(Float, default=0.0)
    beta = Column(Float, default=0.0)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    portfolio = relationship("Portfolio", back_populates="assets")

class OptimizationRun(Base):
    __tablename__ = "optimization_runs"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Run details
    status = Column(String, default=OptimizationStatus.PENDING)
    start_time = Column(DateTime(timezone=True), server_default=func.now())
    end_time = Column(DateTime(timezone=True))
    duration = Column(Float)  # seconds
    
    # Parameters used
    parameters = Column(JSON)  # Store optimization parameters
    
    # Results
    results = Column(JSON)  # Store optimization results
    quantum_circuit = Column(JSON)  # Store quantum circuit data
    error_message = Column(Text)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    portfolio = relationship("Portfolio", back_populates="optimization_runs") 
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base
from enum import Enum

class OptimizationStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class Portfolio(Base):
    __tablename__ = "portfolios"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    
    # Optimization parameters
    risk_tolerance = Column(Float, default=0.5)  # 0-1 scale
    target_return = Column(Float, default=0.08)  # 8% annual return
    esg_weight = Column(Float, default=0.3)  # 30% ESG weight
    max_drawdown = Column(Float, default=0.15)  # 15% max drawdown
    time_horizon = Column(Integer, default=12)  # months
    rebalance_frequency = Column(Integer, default=30)  # days
    
    # Portfolio metrics
    total_value = Column(Float, default=0.0)
    total_return = Column(Float, default=0.0)
    sharpe_ratio = Column(Float, default=0.0)
    max_drawdown_actual = Column(Float, default=0.0)
    volatility = Column(Float, default=0.0)
    beta = Column(Float, default=0.0)
    alpha = Column(Float, default=0.0)
    information_ratio = Column(Float, default=0.0)
    quantum_enhancement = Column(Float, default=0.0)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    assets = relationship("PortfolioAsset", back_populates="portfolio", cascade="all, delete-orphan")
    optimization_runs = relationship("OptimizationRun", back_populates="portfolio", cascade="all, delete-orphan")

class PortfolioAsset(Base):
    __tablename__ = "portfolio_assets"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    symbol = Column(String, nullable=False)
    name = Column(String, nullable=False)
    allocation = Column(Float, nullable=False)  # percentage
    price = Column(Float, nullable=False)
    quantity = Column(Float, nullable=False)
    
    # Asset metrics
    quantum_score = Column(Float, default=0.0)
    sharpe_ratio = Column(Float, default=0.0)
    volatility = Column(Float, default=0.0)
    esg_score = Column(Float, default=0.0)
    beta = Column(Float, default=0.0)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    portfolio = relationship("Portfolio", back_populates="assets")

class OptimizationRun(Base):
    __tablename__ = "optimization_runs"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Run details
    status = Column(String, default=OptimizationStatus.PENDING)
    start_time = Column(DateTime(timezone=True), server_default=func.now())
    end_time = Column(DateTime(timezone=True))
    duration = Column(Float)  # seconds
    
    # Parameters used
    parameters = Column(JSON)  # Store optimization parameters
    
    # Results
    results = Column(JSON)  # Store optimization results
    quantum_circuit = Column(JSON)  # Store quantum circuit data
    error_message = Column(Text)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    portfolio = relationship("Portfolio", back_populates="optimization_runs") 