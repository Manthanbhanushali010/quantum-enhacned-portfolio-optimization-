from pydantic import BaseModel, validator
from typing import List, Optional, Dict, Any
from datetime import datetime

class OptimizationParameters(BaseModel):
    portfolio_id: Optional[int] = None
    assets: List[str]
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

class OptimizationRunBase(BaseModel):
    portfolio_id: int
    user_id: int
    status: str
    parameters: Dict[str, Any]

class OptimizationRunCreate(OptimizationRunBase):
    pass

class OptimizationRun(OptimizationRunBase):
    id: int
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: Optional[float] = None
    results: Optional[Dict[str, Any]] = None
    quantum_circuit: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True 
from typing import List, Optional, Dict, Any
from datetime import datetime

class OptimizationParameters(BaseModel):
    portfolio_id: Optional[int] = None
    assets: List[str]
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

class OptimizationRunBase(BaseModel):
    portfolio_id: int
    user_id: int
    status: str
    parameters: Dict[str, Any]

class OptimizationRunCreate(OptimizationRunBase):
    pass

class OptimizationRun(OptimizationRunBase):
    id: int
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: Optional[float] = None
    results: Optional[Dict[str, Any]] = None
    quantum_circuit: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True 