"""
Market Data API Endpoints

Provides RESTful endpoints, WebSocket streams, and GraphQL queries for market data access.
"""

from fastapi import APIRouter, HTTPException, Depends, Query, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json
import asyncio
from pydantic import BaseModel, Field
import structlog
from app.services.market_data_integration import market_data_integration, MarketDataPoint, AlternativeDataPoint
from app.core.auth import get_current_user
from app.schemas.user import User

logger = structlog.get_logger()

router = APIRouter(prefix="/api/v1/market", tags=["market-data"])

# Pydantic models for API requests/responses
class MarketDataRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol")
    start_date: str = Field(..., description="Start date (YYYY-MM-DD)")
    end_date: str = Field(..., description="End date (YYYY-MM-DD)")
    source: str = Field("yahoo_finance", description="Data source")
    interval: str = Field("1d", description="Data interval")

class RealTimeDataRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol")
    source: str = Field("yahoo_finance", description="Data source")

class SentimentDataRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol")
    data_type: str = Field("all", description="Type of sentiment data")
    count: int = Field(100, description="Number of data points")

class MarketDataResponse(BaseModel):
    symbol: str
    timestamp: datetime
    open_price: Optional[float]
    high_price: Optional[float]
    low_price: Optional[float]
    close_price: Optional[float]
    volume: Optional[int]
    adjusted_close: Optional[float]
    source: str
    data_quality_score: float

class SentimentDataResponse(BaseModel):
    symbol: str
    timestamp: datetime
    data_type: str
    value: float
    confidence: float
    source: str
    metadata: Dict[str, Any]

class DataQualityResponse(BaseModel):
    symbol: str
    source: str
    total_points: int
    average_quality_score: float
    last_update: datetime

# Rate limiting and authentication
def check_rate_limit(user: User, endpoint: str) -> bool:
    """Check if user has exceeded rate limits"""
    # Implement rate limiting logic here
    return True

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.subscriptions: Dict[WebSocket, List[str]] = {}

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        self.subscriptions[websocket] = []

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if websocket in self.subscriptions:
            del self.subscriptions[websocket]

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove broken connections
                self.disconnect(connection)

    async def broadcast_to_subscribers(self, symbol: str, message: str):
        for connection, subscriptions in self.subscriptions.items():
            if symbol in subscriptions:
                try:
                    await connection.send_text(message)
                except:
                    self.disconnect(connection)

manager = ConnectionManager()

# ============================================================================
# RESTFUL ENDPOINTS
# ============================================================================

@router.get("/data/{symbol}", response_model=List[MarketDataResponse])
async def get_market_data(
    symbol: str,
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    source: str = Query("yahoo_finance", description="Data source"),
    interval: str = Query("1d", description="Data interval"),
    current_user: User = Depends(get_current_user)
):
    """
    Get historical market data for a symbol
    """
    try:
        # Check rate limit
        if not check_rate_limit(current_user, "get_market_data"):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        # Validate dates
        try:
            datetime.fromisoformat(start_date)
            datetime.fromisoformat(end_date)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format")
        
        # Get market data
        data_points = await market_data_integration.get_historical_data(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            source=source
        )
        
        if not data_points:
            raise HTTPException(status_code=404, detail="No data found for symbol")
        
        # Convert to response format
        response_data = []
        for point in data_points:
            response_data.append(MarketDataResponse(
                symbol=point.symbol,
                timestamp=point.timestamp,
                open_price=point.open_price,
                high_price=point.high_price,
                low_price=point.low_price,
                close_price=point.close_price,
                volume=point.volume,
                adjusted_close=point.adjusted_close,
                source=point.source,
                data_quality_score=point.data_quality_score
            ))
        
        logger.info(f"Retrieved {len(response_data)} data points for {symbol}")
        return response_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting market data for {symbol}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/realtime/{symbol}", response_model=MarketDataResponse)
async def get_real_time_data(
    symbol: str,
    source: str = Query("yahoo_finance", description="Data source"),
    current_user: User = Depends(get_current_user)
):
    """
    Get real-time market data for a symbol
    """
    try:
        # Check rate limit
        if not check_rate_limit(current_user, "get_real_time_data"):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        # Get real-time data
        data_point = await market_data_integration.get_real_time_data(symbol)
        
        if not data_point:
            raise HTTPException(status_code=404, detail="No real-time data found for symbol")
        
        # Convert to response format
        response_data = MarketDataResponse(
            symbol=data_point.symbol,
            timestamp=data_point.timestamp,
            open_price=data_point.open_price,
            high_price=data_point.high_price,
            low_price=data_point.low_price,
            close_price=data_point.close_price,
            volume=data_point.volume,
            adjusted_close=data_point.adjusted_close,
            source=data_point.source,
            data_quality_score=data_point.data_quality_score
        )
        
        logger.info(f"Retrieved real-time data for {symbol}")
        return response_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting real-time data for {symbol}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/sentiment/{symbol}", response_model=List[SentimentDataResponse])
async def get_sentiment_data(
    symbol: str,
    data_type: str = Query("all", description="Type of sentiment data"),
    count: int = Query(100, description="Number of data points"),
    current_user: User = Depends(get_current_user)
):
    """
    Get sentiment data for a symbol
    """
    try:
        # Check rate limit
        if not check_rate_limit(current_user, "get_sentiment_data"):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        # Get sentiment data
        sentiment_points = await market_data_integration.get_sentiment_data(
            symbol=symbol,
            data_type=data_type
        )
        
        if not sentiment_points:
            raise HTTPException(status_code=404, detail="No sentiment data found for symbol")
        
        # Limit results
        sentiment_points = sentiment_points[:count]
        
        # Convert to response format
        response_data = []
        for point in sentiment_points:
            response_data.append(SentimentDataResponse(
                symbol=point.symbol,
                timestamp=point.timestamp,
                data_type=point.data_type,
                value=point.value,
                confidence=point.confidence,
                source=point.source,
                metadata=point.metadata or {}
            ))
        
        logger.info(f"Retrieved {len(response_data)} sentiment points for {symbol}")
        return response_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting sentiment data for {symbol}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/quality/{symbol}", response_model=Dict[str, DataQualityResponse])
async def get_data_quality(
    symbol: str,
    current_user: User = Depends(get_current_user)
):
    """
    Get data quality metrics for a symbol
    """
    try:
        # Check rate limit
        if not check_rate_limit(current_user, "get_data_quality"):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        # Get data quality metrics
        quality_metrics = market_data_integration.get_data_quality_metrics(symbol)
        
        if not quality_metrics:
            raise HTTPException(status_code=404, detail="No quality metrics found for symbol")
        
        # Convert to response format
        response_data = {}
        for source, metrics in quality_metrics.items():
            avg_quality = sum(metrics['quality_scores']) / len(metrics['quality_scores']) if metrics['quality_scores'] else 0.0
            
            response_data[source] = DataQualityResponse(
                symbol=symbol,
                source=source,
                total_points=metrics['total_points'],
                average_quality_score=avg_quality,
                last_update=metrics['last_update']
            )
        
        logger.info(f"Retrieved quality metrics for {symbol}")
        return response_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting quality metrics for {symbol}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/sources")
async def get_available_sources(
    current_user: User = Depends(get_current_user)
):
    """
    Get list of available data sources
    """
    try:
        sources = [
            {
                "name": "Yahoo Finance",
                "id": "yahoo_finance",
                "description": "Real-time and historical stock data",
                "supported_intervals": ["1m", "5m", "15m", "30m", "1h", "1d", "1wk", "1mo"],
                "rate_limit": "1000 requests per hour"
            },
            {
                "name": "Alpha Vantage",
                "id": "alpha_vantage",
                "description": "Real-time and historical stock data with technical indicators",
                "supported_intervals": ["1min", "5min", "15min", "30min", "60min", "daily", "weekly", "monthly"],
                "rate_limit": "500 requests per day (free), 1200 per minute (premium)"
            },
            {
                "name": "Quandl",
                "id": "quandl",
                "description": "Financial and economic data",
                "supported_intervals": ["daily", "weekly", "monthly"],
                "rate_limit": "1000 requests per day"
            },
            {
                "name": "FRED",
                "id": "fred",
                "description": "Federal Reserve Economic Data",
                "supported_intervals": ["daily", "weekly", "monthly", "quarterly", "annual"],
                "rate_limit": "120 requests per minute"
            }
        ]
        
        return {"sources": sources}
        
    except Exception as e:
        logger.error(f"Error getting available sources: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/symbols/search")
async def search_symbols(
    query: str = Query(..., description="Search query"),
    limit: int = Query(10, description="Maximum number of results"),
    current_user: User = Depends(get_current_user)
):
    """
    Search for stock symbols
    """
    try:
        # Check rate limit
        if not check_rate_limit(current_user, "search_symbols"):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        # Mock search results (in production, this would query a database)
        mock_symbols = [
            {"symbol": "AAPL", "name": "Apple Inc.", "exchange": "NASDAQ"},
            {"symbol": "MSFT", "name": "Microsoft Corporation", "exchange": "NASDAQ"},
            {"symbol": "GOOGL", "name": "Alphabet Inc.", "exchange": "NASDAQ"},
            {"symbol": "TSLA", "name": "Tesla Inc.", "exchange": "NASDAQ"},
            {"symbol": "AMZN", "name": "Amazon.com Inc.", "exchange": "NASDAQ"}
        ]
        
        # Filter by query
        filtered_symbols = [
            symbol for symbol in mock_symbols
            if query.upper() in symbol["symbol"].upper() or query.lower() in symbol["name"].lower()
        ]
        
        return {"symbols": filtered_symbols[:limit]}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching symbols: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# ============================================================================
# WEBSOCKET ENDPOINTS
# ============================================================================

@router.websocket("/ws/realtime/{symbol}")
async def websocket_real_time_data(websocket: WebSocket, symbol: str):
    """
    WebSocket endpoint for real-time market data
    """
    await manager.connect(websocket)
    manager.subscriptions[websocket].append(symbol)
    
    try:
        logger.info(f"WebSocket connection established for {symbol}")
        
        # Send initial data
        initial_data = await market_data_integration.get_real_time_data(symbol)
        if initial_data:
            await websocket.send_text(json.dumps({
                "type": "initial_data",
                "symbol": symbol,
                "data": {
                    "timestamp": initial_data.timestamp.isoformat(),
                    "open_price": initial_data.open_price,
                    "high_price": initial_data.high_price,
                    "low_price": initial_data.low_price,
                    "close_price": initial_data.close_price,
                    "volume": initial_data.volume,
                    "adjusted_close": initial_data.adjusted_close,
                    "source": initial_data.source,
                    "data_quality_score": initial_data.data_quality_score
                }
            }))
        
        # Keep connection alive and send updates
        while True:
            try:
                # Wait for client message (ping/pong)
                data = await websocket.receive_text()
                message = json.loads(data)
                
                if message.get("type") == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}))
                
            except WebSocketDisconnect:
                break
                
    except WebSocketDisconnect:
        logger.info(f"WebSocket connection closed for {symbol}")
    except Exception as e:
        logger.error(f"WebSocket error for {symbol}: {e}")
    finally:
        manager.disconnect(websocket)

@router.websocket("/ws/sentiment/{symbol}")
async def websocket_sentiment_data(websocket: WebSocket, symbol: str):
    """
    WebSocket endpoint for real-time sentiment data
    """
    await manager.connect(websocket)
    manager.subscriptions[websocket].append(f"sentiment_{symbol}")
    
    try:
        logger.info(f"Sentiment WebSocket connection established for {symbol}")
        
        # Send initial sentiment data
        sentiment_data = await market_data_integration.get_sentiment_data(symbol, "all")
        if sentiment_data:
            # Group by data type
            grouped_sentiment = {}
            for point in sentiment_data:
                if point.data_type not in grouped_sentiment:
                    grouped_sentiment[point.data_type] = []
                grouped_sentiment[point.data_type].append({
                    "timestamp": point.timestamp.isoformat(),
                    "value": point.value,
                    "confidence": point.confidence,
                    "source": point.source
                })
            
            await websocket.send_text(json.dumps({
                "type": "initial_sentiment",
                "symbol": symbol,
                "data": grouped_sentiment
            }))
        
        # Keep connection alive
        while True:
            try:
                data = await websocket.receive_text()
                message = json.loads(data)
                
                if message.get("type") == "ping":
                    await websocket.send_text(json.dumps({"type": "pong"}))
                
            except WebSocketDisconnect:
                break
                
    except WebSocketDisconnect:
        logger.info(f"Sentiment WebSocket connection closed for {symbol}")
    except Exception as e:
        logger.error(f"Sentiment WebSocket error for {symbol}: {e}")
    finally:
        manager.disconnect(websocket)

# ============================================================================
# GRAPHQL ENDPOINTS (using Strawberry)
# ============================================================================

try:
    import strawberry
    from strawberry.fastapi import GraphQLRouter
    from typing import List, Optional
    from datetime import datetime
    
    @strawberry.type
    class MarketData:
        symbol: str
        timestamp: datetime
        open_price: Optional[float]
        high_price: Optional[float]
        low_price: Optional[float]
        close_price: Optional[float]
        volume: Optional[int]
        adjusted_close: Optional[float]
        source: str
        data_quality_score: float
    
    @strawberry.type
    class SentimentData:
        symbol: str
        timestamp: datetime
        data_type: str
        value: float
        confidence: float
        source: str
    
    @strawberry.type
    class Query:
        @strawberry.field
        async def market_data(
            self,
            symbol: str,
            start_date: str,
            end_date: str,
            source: str = "yahoo_finance"
        ) -> List[MarketData]:
            """Get historical market data"""
            data_points = await market_data_integration.get_historical_data(
                symbol=symbol,
                start_date=start_date,
                end_date=end_date,
                source=source
            )
            
            return [
                MarketData(
                    symbol=point.symbol,
                    timestamp=point.timestamp,
                    open_price=point.open_price,
                    high_price=point.high_price,
                    low_price=point.low_price,
                    close_price=point.close_price,
                    volume=point.volume,
                    adjusted_close=point.adjusted_close,
                    source=point.source,
                    data_quality_score=point.data_quality_score
                )
                for point in data_points
            ]
        
        @strawberry.field
        async def real_time_data(self, symbol: str) -> Optional[MarketData]:
            """Get real-time market data"""
            data_point = await market_data_integration.get_real_time_data(symbol)
            
            if data_point:
                return MarketData(
                    symbol=data_point.symbol,
                    timestamp=data_point.timestamp,
                    open_price=data_point.open_price,
                    high_price=data_point.high_price,
                    low_price=data_point.low_price,
                    close_price=data_point.close_price,
                    volume=data_point.volume,
                    adjusted_close=data_point.adjusted_close,
                    source=data_point.source,
                    data_quality_score=data_point.data_quality_score
                )
            return None
        
        @strawberry.field
        async def sentiment_data(
            self,
            symbol: str,
            data_type: str = "all"
        ) -> List[SentimentData]:
            """Get sentiment data"""
            sentiment_points = await market_data_integration.get_sentiment_data(
                symbol=symbol,
                data_type=data_type
            )
            
            return [
                SentimentData(
                    symbol=point.symbol,
                    timestamp=point.timestamp,
                    data_type=point.data_type,
                    value=point.value,
                    confidence=point.confidence,
                    source=point.source
                )
                for point in sentiment_points
            ]
    
    # Create GraphQL schema
    schema = strawberry.Schema(query=Query)
    graphql_app = GraphQLRouter(schema)
    
    # Add GraphQL endpoint to router
    router.include_router(graphql_app, prefix="/graphql")
    
except ImportError:
    logger.warning("Strawberry GraphQL not available. GraphQL endpoints disabled.")

# ============================================================================
# BULK DATA ENDPOINTS
# ============================================================================

@router.post("/bulk/data")
async def get_bulk_market_data(
    request: List[MarketDataRequest],
    current_user: User = Depends(get_current_user)
):
    """
    Get market data for multiple symbols in bulk
    """
    try:
        # Check rate limit
        if not check_rate_limit(current_user, "bulk_market_data"):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        results = {}
        
        for req in request:
            try:
                data_points = await market_data_integration.get_historical_data(
                    symbol=req.symbol,
                    start_date=req.start_date,
                    end_date=req.end_date,
                    source=req.source
                )
                
                results[req.symbol] = [
                    {
                        "timestamp": point.timestamp.isoformat(),
                        "open_price": point.open_price,
                        "high_price": point.high_price,
                        "low_price": point.low_price,
                        "close_price": point.close_price,
                        "volume": point.volume,
                        "adjusted_close": point.adjusted_close,
                        "source": point.source,
                        "data_quality_score": point.data_quality_score
                    }
                    for point in data_points
                ]
                
            except Exception as e:
                results[req.symbol] = {"error": str(e)}
        
        return {"results": results}
        
    except Exception as e:
        logger.error(f"Error in bulk market data request: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/bulk/sentiment")
async def get_bulk_sentiment_data(
    request: List[SentimentDataRequest],
    current_user: User = Depends(get_current_user)
):
    """
    Get sentiment data for multiple symbols in bulk
    """
    try:
        # Check rate limit
        if not check_rate_limit(current_user, "bulk_sentiment_data"):
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        results = {}
        
        for req in request:
            try:
                sentiment_points = await market_data_integration.get_sentiment_data(
                    symbol=req.symbol,
                    data_type=req.data_type
                )
                
                # Limit results
                sentiment_points = sentiment_points[:req.count]
                
                results[req.symbol] = [
                    {
                        "timestamp": point.timestamp.isoformat(),
                        "data_type": point.data_type,
                        "value": point.value,
                        "confidence": point.confidence,
                        "source": point.source,
                        "metadata": point.metadata or {}
                    }
                    for point in sentiment_points
                ]
                
            except Exception as e:
                results[req.symbol] = {"error": str(e)}
        
        return {"results": results}
        
    except Exception as e:
        logger.error(f"Error in bulk sentiment data request: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# ============================================================================
# HEALTH CHECK ENDPOINTS
# ============================================================================

@router.get("/health")
async def health_check():
    """
    Health check for market data service
    """
    try:
        # Check data sources
        sources_status = {
            "yahoo_finance": True,  # Mock status
            "alpha_vantage": True,  # Mock status
            "quandl": True,         # Mock status
            "fred": True,           # Mock status
            "twitter": True,        # Mock status
            "reddit": True,         # Mock status
            "news": True            # Mock status
        }
        
        # Check storage systems
        storage_status = {
            "redis": market_data_integration.cache_manager.health_check(),
            "influxdb": market_data_integration.influx_client is not None,
            "kafka": market_data_integration.kafka_producer is not None
        }
        
        overall_status = all(sources_status.values()) and all(storage_status.values())
        
        return {
            "status": "healthy" if overall_status else "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "sources": sources_status,
            "storage": storage_status
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }
        )

@router.get("/status")
async def service_status():
    """
    Detailed service status
    """
    try:
        # Get data quality metrics
        quality_metrics = market_data_integration.get_data_quality_metrics()
        
        # Get active WebSocket connections
        active_connections = len(manager.active_connections)
        
        # Get subscription counts
        total_subscriptions = sum(len(subscriptions) for subscriptions in manager.subscriptions.values())
        
        return {
            "service": "market-data-api",
            "version": "1.0.0",
            "status": "running",
            "timestamp": datetime.now().isoformat(),
            "metrics": {
                "active_websocket_connections": active_connections,
                "total_subscriptions": total_subscriptions,
                "data_quality_metrics": len(quality_metrics)
            },
            "data_sources": {
                "total_symbols_tracked": len(quality_metrics),
                "average_quality_score": sum(
                    sum(metrics['quality_scores']) / len(metrics['quality_scores'])
                    for symbol_metrics in quality_metrics.values()
                    for metrics in symbol_metrics.values()
                    if metrics['quality_scores']
                ) / max(1, sum(
                    len(metrics['quality_scores'])
                    for symbol_metrics in quality_metrics.values()
                    for metrics in symbol_metrics.values()
                ))
            }
        }
        
    except Exception as e:
        logger.error(f"Service status check failed: {e}")
        raise HTTPException(status_code=500, detail="Internal server error") 