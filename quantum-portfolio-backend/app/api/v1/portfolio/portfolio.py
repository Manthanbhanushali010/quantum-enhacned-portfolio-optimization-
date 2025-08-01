from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import structlog

from app.db.session import get_db
from app.services.auth_service import get_current_active_user
from app.models.user import User
from app.models.portfolio import Portfolio, PortfolioAsset
from app.schemas.portfolio import Portfolio as PortfolioSchema, PortfolioCreate, PortfolioUpdate

logger = structlog.get_logger()

router = APIRouter()

@router.post("/", response_model=PortfolioSchema)
async def create_portfolio(
    portfolio_data: PortfolioCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new portfolio"""
    try:
        portfolio = Portfolio(
            user_id=current_user.id,
            name=portfolio_data.name,
            description=portfolio_data.description,
            risk_tolerance=portfolio_data.risk_tolerance,
            target_return=portfolio_data.target_return,
            esg_weight=portfolio_data.esg_weight,
            max_drawdown=portfolio_data.max_drawdown,
            time_horizon=portfolio_data.time_horizon,
            rebalance_frequency=portfolio_data.rebalance_frequency
        )
        
        db.add(portfolio)
        db.commit()
        db.refresh(portfolio)
        
        logger.info("Portfolio created", portfolio_id=portfolio.id, user_id=current_user.id)
        return PortfolioSchema.from_orm(portfolio)
        
    except Exception as e:
        db.rollback()
        logger.error("Error creating portfolio", user_id=current_user.id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create portfolio"
        )

@router.get("/{portfolio_id}", response_model=PortfolioSchema)
async def get_portfolio(
    portfolio_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get portfolio by ID"""
    try:
        portfolio = db.query(Portfolio).filter(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id
        ).first()
        
        if not portfolio:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Portfolio not found"
            )
        
        return PortfolioSchema.from_orm(portfolio)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error getting portfolio", portfolio_id=portfolio_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get portfolio"
        )

@router.get("/", response_model=List[PortfolioSchema])
async def get_user_portfolios(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all portfolios for current user"""
    try:
        portfolios = db.query(Portfolio).filter(
            Portfolio.user_id == current_user.id
        ).all()
        
        return [PortfolioSchema.from_orm(portfolio) for portfolio in portfolios]
        
    except Exception as e:
        logger.error("Error getting user portfolios", user_id=current_user.id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get portfolios"
        )

@router.put("/{portfolio_id}", response_model=PortfolioSchema)
async def update_portfolio(
    portfolio_id: int,
    portfolio_data: PortfolioUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update portfolio"""
    try:
        portfolio = db.query(Portfolio).filter(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id
        ).first()
        
        if not portfolio:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Portfolio not found"
            )
        
        # Update fields
        update_data = portfolio_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(portfolio, field, value)
        
        db.commit()
        db.refresh(portfolio)
        
        logger.info("Portfolio updated", portfolio_id=portfolio_id, user_id=current_user.id)
        return PortfolioSchema.from_orm(portfolio)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Error updating portfolio", portfolio_id=portfolio_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update portfolio"
        )

@router.delete("/{portfolio_id}")
async def delete_portfolio(
    portfolio_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete portfolio"""
    try:
        portfolio = db.query(Portfolio).filter(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id
        ).first()
        
        if not portfolio:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Portfolio not found"
            )
        
        db.delete(portfolio)
        db.commit()
        
        logger.info("Portfolio deleted", portfolio_id=portfolio_id, user_id=current_user.id)
        return {"message": "Portfolio deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Error deleting portfolio", portfolio_id=portfolio_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete portfolio"
        ) 
from sqlalchemy.orm import Session
from typing import List
import structlog

from app.db.session import get_db
from app.services.auth_service import get_current_active_user
from app.models.user import User
from app.models.portfolio import Portfolio, PortfolioAsset
from app.schemas.portfolio import Portfolio as PortfolioSchema, PortfolioCreate, PortfolioUpdate

logger = structlog.get_logger()

router = APIRouter()

@router.post("/", response_model=PortfolioSchema)
async def create_portfolio(
    portfolio_data: PortfolioCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new portfolio"""
    try:
        portfolio = Portfolio(
            user_id=current_user.id,
            name=portfolio_data.name,
            description=portfolio_data.description,
            risk_tolerance=portfolio_data.risk_tolerance,
            target_return=portfolio_data.target_return,
            esg_weight=portfolio_data.esg_weight,
            max_drawdown=portfolio_data.max_drawdown,
            time_horizon=portfolio_data.time_horizon,
            rebalance_frequency=portfolio_data.rebalance_frequency
        )
        
        db.add(portfolio)
        db.commit()
        db.refresh(portfolio)
        
        logger.info("Portfolio created", portfolio_id=portfolio.id, user_id=current_user.id)
        return PortfolioSchema.from_orm(portfolio)
        
    except Exception as e:
        db.rollback()
        logger.error("Error creating portfolio", user_id=current_user.id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create portfolio"
        )

@router.get("/{portfolio_id}", response_model=PortfolioSchema)
async def get_portfolio(
    portfolio_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get portfolio by ID"""
    try:
        portfolio = db.query(Portfolio).filter(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id
        ).first()
        
        if not portfolio:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Portfolio not found"
            )
        
        return PortfolioSchema.from_orm(portfolio)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error getting portfolio", portfolio_id=portfolio_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get portfolio"
        )

@router.get("/", response_model=List[PortfolioSchema])
async def get_user_portfolios(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all portfolios for current user"""
    try:
        portfolios = db.query(Portfolio).filter(
            Portfolio.user_id == current_user.id
        ).all()
        
        return [PortfolioSchema.from_orm(portfolio) for portfolio in portfolios]
        
    except Exception as e:
        logger.error("Error getting user portfolios", user_id=current_user.id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get portfolios"
        )

@router.put("/{portfolio_id}", response_model=PortfolioSchema)
async def update_portfolio(
    portfolio_id: int,
    portfolio_data: PortfolioUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update portfolio"""
    try:
        portfolio = db.query(Portfolio).filter(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id
        ).first()
        
        if not portfolio:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Portfolio not found"
            )
        
        # Update fields
        update_data = portfolio_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(portfolio, field, value)
        
        db.commit()
        db.refresh(portfolio)
        
        logger.info("Portfolio updated", portfolio_id=portfolio_id, user_id=current_user.id)
        return PortfolioSchema.from_orm(portfolio)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Error updating portfolio", portfolio_id=portfolio_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update portfolio"
        )

@router.delete("/{portfolio_id}")
async def delete_portfolio(
    portfolio_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete portfolio"""
    try:
        portfolio = db.query(Portfolio).filter(
            Portfolio.id == portfolio_id,
            Portfolio.user_id == current_user.id
        ).first()
        
        if not portfolio:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Portfolio not found"
            )
        
        db.delete(portfolio)
        db.commit()
        
        logger.info("Portfolio deleted", portfolio_id=portfolio_id, user_id=current_user.id)
        return {"message": "Portfolio deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error("Error deleting portfolio", portfolio_id=portfolio_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete portfolio"
        ) 