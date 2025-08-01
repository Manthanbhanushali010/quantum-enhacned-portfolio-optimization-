from pydantic_settings import BaseSettings
from typing import List, Optional
import os

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Quantum Portfolio Optimizer"
    DEBUG: bool = False
    VERSION: str = "1.0.0"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/quantum_portfolio"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Quantum Computing
    IBM_QUANTUM_TOKEN: Optional[str] = None
    IBM_QUANTUM_HUB: str = "ibm-q"
    IBM_QUANTUM_GROUP: str = "open"
    IBM_QUANTUM_PROJECT: str = "main"
    
    # Market Data APIs
    ALPHA_VANTAGE_API_KEY: Optional[str] = None
    YAHOO_FINANCE_ENABLED: bool = True
    
    # Optimization
    MAX_PORTFOLIO_SIZE: int = 50
    OPTIMIZATION_TIMEOUT: int = 300  # seconds
    QUANTUM_SHOTS: int = 1000
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    
    # Monitoring
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    
    # WebSocket
    WS_HEARTBEAT_INTERVAL: int = 30
    WS_MAX_CONNECTIONS: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create settings instance
settings = Settings()

# Validate required settings
def validate_settings():
    if not settings.SECRET_KEY or settings.SECRET_KEY == "your-secret-key-change-in-production":
        raise ValueError("SECRET_KEY must be set in production")
    
    if not settings.IBM_QUANTUM_TOKEN:
        print("Warning: IBM_QUANTUM_TOKEN not set. Quantum features will be limited.")
    
    if not settings.ALPHA_VANTAGE_API_KEY:
        print("Warning: ALPHA_VANTAGE_API_KEY not set. Market data features will be limited.")

# Validate on import
validate_settings() 
from typing import List, Optional
import os

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "Quantum Portfolio Optimizer"
    DEBUG: bool = False
    VERSION: str = "1.0.0"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/quantum_portfolio"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Quantum Computing
    IBM_QUANTUM_TOKEN: Optional[str] = None
    IBM_QUANTUM_HUB: str = "ibm-q"
    IBM_QUANTUM_GROUP: str = "open"
    IBM_QUANTUM_PROJECT: str = "main"
    
    # Market Data APIs
    ALPHA_VANTAGE_API_KEY: Optional[str] = None
    YAHOO_FINANCE_ENABLED: bool = True
    
    # Optimization
    MAX_PORTFOLIO_SIZE: int = 50
    OPTIMIZATION_TIMEOUT: int = 300  # seconds
    QUANTUM_SHOTS: int = 1000
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    
    # Monitoring
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    
    # WebSocket
    WS_HEARTBEAT_INTERVAL: int = 30
    WS_MAX_CONNECTIONS: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create settings instance
settings = Settings()

# Validate required settings
def validate_settings():
    if not settings.SECRET_KEY or settings.SECRET_KEY == "your-secret-key-change-in-production":
        raise ValueError("SECRET_KEY must be set in production")
    
    if not settings.IBM_QUANTUM_TOKEN:
        print("Warning: IBM_QUANTUM_TOKEN not set. Quantum features will be limited.")
    
    if not settings.ALPHA_VANTAGE_API_KEY:
        print("Warning: ALPHA_VANTAGE_API_KEY not set. Market data features will be limited.")

# Validate on import
validate_settings() 