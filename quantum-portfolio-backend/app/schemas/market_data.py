from pydantic import BaseModel
from typing import Dict, List, Optional, Any
from datetime import datetime

class MarketData(BaseModel):
    symbol: str
    timestamp: datetime
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    volume: float
    returns: Optional[float] = None
    volatility: Optional[float] = None
    beta: Optional[float] = None

class AssetPrice(BaseModel):
    symbol: str
    timestamp: datetime
    price: float
    change_24h: Optional[float] = None
    market_cap: Optional[float] = None
    volume_24h: Optional[float] = None 
from typing import Dict, List, Optional, Any
from datetime import datetime

class MarketData(BaseModel):
    symbol: str
    timestamp: datetime
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    volume: float
    returns: Optional[float] = None
    volatility: Optional[float] = None
    beta: Optional[float] = None

class AssetPrice(BaseModel):
    symbol: str
    timestamp: datetime
    price: float
    change_24h: Optional[float] = None
    market_cap: Optional[float] = None
    volume_24h: Optional[float] = None 