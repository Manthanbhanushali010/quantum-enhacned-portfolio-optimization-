from pydantic import BaseModel, validator
from typing import Optional, List
from datetime import datetime

class PortfolioAssetBase(BaseModel):
    symbol: str
    name: str
    allocation: float
    price: float
    quantity: float
    quantum_score: Optional[float] = 0.0
    sharpe_ratio: Optional[float] = 0.0
    volatility: Optional[float] = 0.0
    esg_score: Optional[float] = 0.0
    beta: Optional[float] = 0.0

class PortfolioAssetCreate(PortfolioAssetBase):
    pass

class PortfolioAsset(PortfolioAssetBase):
    id: int
    portfolio_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class PortfolioBase(BaseModel):
    name: str
    description: Optional[str] = None
    risk_tolerance: float = 0.5
    target_return: float = 0.08
    esg_weight: float = 0.3
    max_drawdown: float = 0.15
    time_horizon: int = 12
    rebalance_frequency: int = 30

    @validator('risk_tolerance')
    def validate_risk_tolerance(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Risk tolerance must be between 0 and 1')
        return v

    @validator('target_return')
    def validate_target_return(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Target return must be between 0 and 1')
        return v

    @validator('esg_weight')
    def validate_esg_weight(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('ESG weight must be between 0 and 1')
        return v

class PortfolioCreate(PortfolioBase):
    pass

class PortfolioUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    risk_tolerance: Optional[float] = None
    target_return: Optional[float] = None
    esg_weight: Optional[float] = None
    max_drawdown: Optional[float] = None
    time_horizon: Optional[int] = None
    rebalance_frequency: Optional[int] = None

class Portfolio(PortfolioBase):
    id: int
    user_id: int
    total_value: float = 0.0
    total_return: float = 0.0
    sharpe_ratio: float = 0.0
    max_drawdown_actual: float = 0.0
    volatility: float = 0.0
    beta: float = 0.0
    alpha: float = 0.0
    information_ratio: float = 0.0
    quantum_enhancement: float = 0.0
    created_at: datetime
    updated_at: Optional[datetime] = None
    assets: List[PortfolioAsset] = []

    class Config:
        from_attributes = True 
from typing import Optional, List
from datetime import datetime

class PortfolioAssetBase(BaseModel):
    symbol: str
    name: str
    allocation: float
    price: float
    quantity: float
    quantum_score: Optional[float] = 0.0
    sharpe_ratio: Optional[float] = 0.0
    volatility: Optional[float] = 0.0
    esg_score: Optional[float] = 0.0
    beta: Optional[float] = 0.0

class PortfolioAssetCreate(PortfolioAssetBase):
    pass

class PortfolioAsset(PortfolioAssetBase):
    id: int
    portfolio_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class PortfolioBase(BaseModel):
    name: str
    description: Optional[str] = None
    risk_tolerance: float = 0.5
    target_return: float = 0.08
    esg_weight: float = 0.3
    max_drawdown: float = 0.15
    time_horizon: int = 12
    rebalance_frequency: int = 30

    @validator('risk_tolerance')
    def validate_risk_tolerance(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Risk tolerance must be between 0 and 1')
        return v

    @validator('target_return')
    def validate_target_return(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('Target return must be between 0 and 1')
        return v

    @validator('esg_weight')
    def validate_esg_weight(cls, v):
        if not 0 <= v <= 1:
            raise ValueError('ESG weight must be between 0 and 1')
        return v

class PortfolioCreate(PortfolioBase):
    pass

class PortfolioUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    risk_tolerance: Optional[float] = None
    target_return: Optional[float] = None
    esg_weight: Optional[float] = None
    max_drawdown: Optional[float] = None
    time_horizon: Optional[int] = None
    rebalance_frequency: Optional[int] = None

class Portfolio(PortfolioBase):
    id: int
    user_id: int
    total_value: float = 0.0
    total_return: float = 0.0
    sharpe_ratio: float = 0.0
    max_drawdown_actual: float = 0.0
    volatility: float = 0.0
    beta: float = 0.0
    alpha: float = 0.0
    information_ratio: float = 0.0
    quantum_enhancement: float = 0.0
    created_at: datetime
    updated_at: Optional[datetime] = None
    assets: List[PortfolioAsset] = []

    class Config:
        from_attributes = True 