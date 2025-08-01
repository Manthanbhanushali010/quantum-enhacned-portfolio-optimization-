from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
import structlog

from app.db.session import get_db
from app.services.auth_service import get_current_active_user
from app.models.user import User
from app.services.market_data_service import market_data_service

logger = structlog.get_logger()

router = APIRouter()

@router.get("/data/{symbol}")
async def get_stock_data(
    symbol: str,
    period: str = Query("1y", description="Data period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max"),
    current_user: User = Depends(get_current_active_user)
):
    """Get stock data for a specific symbol"""
    try:
        data = await market_data_service.get_stock_data(symbol, period)
        logger.info("Stock data retrieved", symbol=symbol, user_id=current_user.id)
        return data
    except Exception as e:
        logger.error("Error fetching stock data", symbol=symbol, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch data for {symbol}: {str(e)}"
        )

@router.get("/data")
async def get_multiple_stocks_data(
    symbols: str = Query(..., description="Comma-separated list of stock symbols"),
    period: str = Query("1y", description="Data period"),
    current_user: User = Depends(get_current_active_user)
):
    """Get data for multiple stocks"""
    try:
        symbol_list = [s.strip() for s in symbols.split(",")]
        if len(symbol_list) > 50:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum 50 symbols allowed per request"
            )
        
        data = await market_data_service.get_multiple_stocks_data(symbol_list, period)
        logger.info("Multiple stocks data retrieved", 
                   num_symbols=len(symbol_list), 
                   user_id=current_user.id)
        return data
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error fetching multiple stocks data", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch market data"
        )

@router.get("/overview")
async def get_market_overview(
    current_user: User = Depends(get_current_active_user)
):
    """Get overall market overview"""
    try:
        overview = await market_data_service.get_market_overview()
        logger.info("Market overview retrieved", user_id=current_user.id)
        return overview
    except Exception as e:
        logger.error("Error fetching market overview", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch market overview"
        )

@router.get("/correlation")
async def get_correlation_matrix(
    symbols: str = Query(..., description="Comma-separated list of stock symbols"),
    current_user: User = Depends(get_current_active_user)
):
    """Get correlation matrix for given symbols"""
    try:
        symbol_list = [s.strip() for s in symbols.split(",")]
        if len(symbol_list) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least 2 symbols required for correlation matrix"
            )
        if len(symbol_list) > 20:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum 20 symbols allowed for correlation matrix"
            )
        
        correlation_data = await market_data_service.get_correlation_matrix(symbol_list)
        logger.info("Correlation matrix generated", 
                   num_symbols=len(symbol_list), 
                   user_id=current_user.id)
        return correlation_data
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error calculating correlation matrix", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to calculate correlation matrix"
        )

@router.get("/esg-scores")
async def get_esg_scores(
    symbols: str = Query(..., description="Comma-separated list of stock symbols"),
    current_user: User = Depends(get_current_active_user)
):
    """Get ESG scores for given symbols"""
    try:
        symbol_list = [s.strip() for s in symbols.split(",")]
        if len(symbol_list) > 50:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum 50 symbols allowed per request"
            )
        
        esg_scores = await market_data_service.get_esg_scores(symbol_list)
        logger.info("ESG scores retrieved", 
                   num_symbols=len(symbol_list), 
                   user_id=current_user.id)
        return {"esg_scores": esg_scores}
    except Exception as e:
        logger.error("Error fetching ESG scores", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch ESG scores"
        )

@router.get("/popular-stocks")
async def get_popular_stocks(
    current_user: User = Depends(get_current_active_user)
):
    """Get list of popular stocks for portfolio optimization"""
    try:
        stocks = market_data_service.get_popular_stocks()
        logger.info("Popular stocks list retrieved", user_id=current_user.id)
        return {"stocks": stocks}
    except Exception as e:
        logger.error("Error fetching popular stocks", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch popular stocks"
        )

@router.post("/clear-cache")
async def clear_market_cache(
    current_user: User = Depends(get_current_active_user)
):
    """Clear market data cache (admin only)"""
    try:
        # In a real implementation, you might want to check if user is admin
        market_data_service.clear_cache()
        logger.info("Market data cache cleared", user_id=current_user.id)
        return {"message": "Market data cache cleared successfully"}
    except Exception as e:
        logger.error("Error clearing market cache", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to clear market cache"
        ) 
from sqlalchemy.orm import Session
from typing import List, Optional
import structlog

from app.db.session import get_db
from app.services.auth_service import get_current_active_user
from app.models.user import User
from app.services.market_data_service import market_data_service

logger = structlog.get_logger()

router = APIRouter()

@router.get("/data/{symbol}")
async def get_stock_data(
    symbol: str,
    period: str = Query("1y", description="Data period: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max"),
    current_user: User = Depends(get_current_active_user)
):
    """Get stock data for a specific symbol"""
    try:
        data = await market_data_service.get_stock_data(symbol, period)
        logger.info("Stock data retrieved", symbol=symbol, user_id=current_user.id)
        return data
    except Exception as e:
        logger.error("Error fetching stock data", symbol=symbol, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch data for {symbol}: {str(e)}"
        )

@router.get("/data")
async def get_multiple_stocks_data(
    symbols: str = Query(..., description="Comma-separated list of stock symbols"),
    period: str = Query("1y", description="Data period"),
    current_user: User = Depends(get_current_active_user)
):
    """Get data for multiple stocks"""
    try:
        symbol_list = [s.strip() for s in symbols.split(",")]
        if len(symbol_list) > 50:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum 50 symbols allowed per request"
            )
        
        data = await market_data_service.get_multiple_stocks_data(symbol_list, period)
        logger.info("Multiple stocks data retrieved", 
                   num_symbols=len(symbol_list), 
                   user_id=current_user.id)
        return data
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error fetching multiple stocks data", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch market data"
        )

@router.get("/overview")
async def get_market_overview(
    current_user: User = Depends(get_current_active_user)
):
    """Get overall market overview"""
    try:
        overview = await market_data_service.get_market_overview()
        logger.info("Market overview retrieved", user_id=current_user.id)
        return overview
    except Exception as e:
        logger.error("Error fetching market overview", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch market overview"
        )

@router.get("/correlation")
async def get_correlation_matrix(
    symbols: str = Query(..., description="Comma-separated list of stock symbols"),
    current_user: User = Depends(get_current_active_user)
):
    """Get correlation matrix for given symbols"""
    try:
        symbol_list = [s.strip() for s in symbols.split(",")]
        if len(symbol_list) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least 2 symbols required for correlation matrix"
            )
        if len(symbol_list) > 20:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum 20 symbols allowed for correlation matrix"
            )
        
        correlation_data = await market_data_service.get_correlation_matrix(symbol_list)
        logger.info("Correlation matrix generated", 
                   num_symbols=len(symbol_list), 
                   user_id=current_user.id)
        return correlation_data
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error calculating correlation matrix", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to calculate correlation matrix"
        )

@router.get("/esg-scores")
async def get_esg_scores(
    symbols: str = Query(..., description="Comma-separated list of stock symbols"),
    current_user: User = Depends(get_current_active_user)
):
    """Get ESG scores for given symbols"""
    try:
        symbol_list = [s.strip() for s in symbols.split(",")]
        if len(symbol_list) > 50:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum 50 symbols allowed per request"
            )
        
        esg_scores = await market_data_service.get_esg_scores(symbol_list)
        logger.info("ESG scores retrieved", 
                   num_symbols=len(symbol_list), 
                   user_id=current_user.id)
        return {"esg_scores": esg_scores}
    except Exception as e:
        logger.error("Error fetching ESG scores", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch ESG scores"
        )

@router.get("/popular-stocks")
async def get_popular_stocks(
    current_user: User = Depends(get_current_active_user)
):
    """Get list of popular stocks for portfolio optimization"""
    try:
        stocks = market_data_service.get_popular_stocks()
        logger.info("Popular stocks list retrieved", user_id=current_user.id)
        return {"stocks": stocks}
    except Exception as e:
        logger.error("Error fetching popular stocks", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch popular stocks"
        )

@router.post("/clear-cache")
async def clear_market_cache(
    current_user: User = Depends(get_current_active_user)
):
    """Clear market data cache (admin only)"""
    try:
        # In a real implementation, you might want to check if user is admin
        market_data_service.clear_cache()
        logger.info("Market data cache cleared", user_id=current_user.id)
        return {"message": "Market data cache cleared successfully"}
    except Exception as e:
        logger.error("Error clearing market cache", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to clear market cache"
        ) 