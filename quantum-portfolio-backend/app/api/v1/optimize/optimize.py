from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import structlog
import asyncio

from app.db.session import get_db
from app.services.auth_service import get_current_active_user
from app.models.user import User
from app.models.portfolio import OptimizationRun, OptimizationStatus
from app.services.quantum_service import quantum_optimizer
from app.services.market_data_service import market_data_service
from app.schemas.optimization import OptimizationRunCreate, OptimizationParameters

logger = structlog.get_logger()

router = APIRouter()

@router.post("/portfolio")
async def optimize_portfolio(
    optimization_params: OptimizationParameters,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Run quantum portfolio optimization"""
    try:
        # Validate parameters
        if not optimization_params.assets or len(optimization_params.assets) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least 2 assets are required for optimization"
            )
        
        # Create optimization run record
        optimization_run = OptimizationRun(
            user_id=current_user.id,
            portfolio_id=optimization_params.portfolio_id,
            status=OptimizationStatus.PENDING,
            parameters=optimization_params.dict()
        )
        
        db.add(optimization_run)
        db.commit()
        db.refresh(optimization_run)
        
        # Start background optimization task
        background_tasks.add_task(
            run_optimization_background,
            optimization_run.id,
            optimization_params,
            current_user.id,
            db
        )
        
        logger.info("Portfolio optimization started", 
                   run_id=optimization_run.id, 
                   user_id=current_user.id)
        
        return {
            "optimization_id": optimization_run.id,
            "status": "started",
            "message": "Optimization is running in background"
        }
        
    except Exception as e:
        logger.error("Error starting optimization", user_id=current_user.id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start optimization: {str(e)}"
        )

async def run_optimization_background(
    optimization_id: int,
    params: OptimizationParameters,
    user_id: int,
    db: Session
):
    """Background task to run portfolio optimization"""
    try:
        # Update status to running
        optimization_run = db.query(OptimizationRun).filter(
            OptimizationRun.id == optimization_id
        ).first()
        
        if not optimization_run:
            logger.error("Optimization run not found", optimization_id=optimization_id)
            return
        
        optimization_run.status = OptimizationStatus.RUNNING
        db.commit()
        
        # Get market data for assets
        market_data = await market_data_service.get_multiple_stocks_data(
            params.assets, period="1y"
        )
        
        # Prepare price data for optimization
        price_data = {}
        for symbol, data in market_data.items():
            if "error" not in data and "historical_data" in data:
                price_data[symbol] = data["historical_data"]["prices"]
        
        if len(price_data) < 2:
            raise ValueError("Insufficient market data for optimization")
        
        # Convert to pandas DataFrame
        import pandas as pd
        df = pd.DataFrame(price_data)
        
        # Run quantum optimization
        optimization_result = quantum_optimizer.optimize_portfolio_quantum(
            assets=list(price_data.keys()),
            prices=df,
            risk_tolerance=params.risk_tolerance,
            target_return=params.target_return,
            esg_weight=params.esg_weight
        )
        
        # Update optimization run with results
        optimization_run.status = OptimizationStatus.COMPLETED
        optimization_run.results = optimization_result
        optimization_run.quantum_circuit = optimization_result.get("quantum_circuit", {})
        db.commit()
        
        logger.info("Optimization completed successfully", 
                   optimization_id=optimization_id,
                   expected_return=optimization_result["metrics"]["expected_return"])
        
    except Exception as e:
        logger.error("Optimization failed", optimization_id=optimization_id, error=str(e))
        
        # Update status to failed
        optimization_run = db.query(OptimizationRun).filter(
            OptimizationRun.id == optimization_id
        ).first()
        
        if optimization_run:
            optimization_run.status = OptimizationStatus.FAILED
            optimization_run.error_message = str(e)
            db.commit()

@router.get("/status/{optimization_id}")
async def get_optimization_status(
    optimization_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get optimization run status and results"""
    try:
        optimization_run = db.query(OptimizationRun).filter(
            OptimizationRun.id == optimization_id,
            OptimizationRun.user_id == current_user.id
        ).first()
        
        if not optimization_run:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Optimization run not found"
            )
        
        response = {
            "id": optimization_run.id,
            "status": optimization_run.status,
            "start_time": optimization_run.start_time,
            "end_time": optimization_run.end_time,
            "duration": optimization_run.duration,
            "parameters": optimization_run.parameters
        }
        
        if optimization_run.status == OptimizationStatus.COMPLETED:
            response["results"] = optimization_run.results
        elif optimization_run.status == OptimizationStatus.FAILED:
            response["error"] = optimization_run.error_message
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error getting optimization status", 
                    optimization_id=optimization_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.get("/history")
async def get_optimization_history(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    limit: int = 10,
    offset: int = 0
):
    """Get user's optimization history"""
    try:
        optimization_runs = db.query(OptimizationRun).filter(
            OptimizationRun.user_id == current_user.id
        ).order_by(OptimizationRun.created_at.desc()).offset(offset).limit(limit).all()
        
        history = []
        for run in optimization_runs:
            history.append({
                "id": run.id,
                "status": run.status,
                "start_time": run.start_time,
                "end_time": run.end_time,
                "duration": run.duration,
                "portfolio_id": run.portfolio_id,
                "created_at": run.created_at
            })
        
        return {"optimization_runs": history, "total": len(history)}
        
    except Exception as e:
        logger.error("Error getting optimization history", user_id=current_user.id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.delete("/{optimization_id}")
async def cancel_optimization(
    optimization_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Cancel an optimization run"""
    try:
        optimization_run = db.query(OptimizationRun).filter(
            OptimizationRun.id == optimization_id,
            OptimizationRun.user_id == current_user.id
        ).first()
        
        if not optimization_run:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Optimization run not found"
            )
        
        if optimization_run.status not in [OptimizationStatus.PENDING, OptimizationStatus.RUNNING]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot cancel completed or failed optimization"
            )
        
        optimization_run.status = OptimizationStatus.CANCELLED
        db.commit()
        
        logger.info("Optimization cancelled", optimization_id=optimization_id)
        return {"message": "Optimization cancelled successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error cancelling optimization", 
                    optimization_id=optimization_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        ) 
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import structlog
import asyncio

from app.db.session import get_db
from app.services.auth_service import get_current_active_user
from app.models.user import User
from app.models.portfolio import OptimizationRun, OptimizationStatus
from app.services.quantum_service import quantum_optimizer
from app.services.market_data_service import market_data_service
from app.schemas.optimization import OptimizationRunCreate, OptimizationParameters

logger = structlog.get_logger()

router = APIRouter()

@router.post("/portfolio")
async def optimize_portfolio(
    optimization_params: OptimizationParameters,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Run quantum portfolio optimization"""
    try:
        # Validate parameters
        if not optimization_params.assets or len(optimization_params.assets) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least 2 assets are required for optimization"
            )
        
        # Create optimization run record
        optimization_run = OptimizationRun(
            user_id=current_user.id,
            portfolio_id=optimization_params.portfolio_id,
            status=OptimizationStatus.PENDING,
            parameters=optimization_params.dict()
        )
        
        db.add(optimization_run)
        db.commit()
        db.refresh(optimization_run)
        
        # Start background optimization task
        background_tasks.add_task(
            run_optimization_background,
            optimization_run.id,
            optimization_params,
            current_user.id,
            db
        )
        
        logger.info("Portfolio optimization started", 
                   run_id=optimization_run.id, 
                   user_id=current_user.id)
        
        return {
            "optimization_id": optimization_run.id,
            "status": "started",
            "message": "Optimization is running in background"
        }
        
    except Exception as e:
        logger.error("Error starting optimization", user_id=current_user.id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start optimization: {str(e)}"
        )

async def run_optimization_background(
    optimization_id: int,
    params: OptimizationParameters,
    user_id: int,
    db: Session
):
    """Background task to run portfolio optimization"""
    try:
        # Update status to running
        optimization_run = db.query(OptimizationRun).filter(
            OptimizationRun.id == optimization_id
        ).first()
        
        if not optimization_run:
            logger.error("Optimization run not found", optimization_id=optimization_id)
            return
        
        optimization_run.status = OptimizationStatus.RUNNING
        db.commit()
        
        # Get market data for assets
        market_data = await market_data_service.get_multiple_stocks_data(
            params.assets, period="1y"
        )
        
        # Prepare price data for optimization
        price_data = {}
        for symbol, data in market_data.items():
            if "error" not in data and "historical_data" in data:
                price_data[symbol] = data["historical_data"]["prices"]
        
        if len(price_data) < 2:
            raise ValueError("Insufficient market data for optimization")
        
        # Convert to pandas DataFrame
        import pandas as pd
        df = pd.DataFrame(price_data)
        
        # Run quantum optimization
        optimization_result = quantum_optimizer.optimize_portfolio_quantum(
            assets=list(price_data.keys()),
            prices=df,
            risk_tolerance=params.risk_tolerance,
            target_return=params.target_return,
            esg_weight=params.esg_weight
        )
        
        # Update optimization run with results
        optimization_run.status = OptimizationStatus.COMPLETED
        optimization_run.results = optimization_result
        optimization_run.quantum_circuit = optimization_result.get("quantum_circuit", {})
        db.commit()
        
        logger.info("Optimization completed successfully", 
                   optimization_id=optimization_id,
                   expected_return=optimization_result["metrics"]["expected_return"])
        
    except Exception as e:
        logger.error("Optimization failed", optimization_id=optimization_id, error=str(e))
        
        # Update status to failed
        optimization_run = db.query(OptimizationRun).filter(
            OptimizationRun.id == optimization_id
        ).first()
        
        if optimization_run:
            optimization_run.status = OptimizationStatus.FAILED
            optimization_run.error_message = str(e)
            db.commit()

@router.get("/status/{optimization_id}")
async def get_optimization_status(
    optimization_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get optimization run status and results"""
    try:
        optimization_run = db.query(OptimizationRun).filter(
            OptimizationRun.id == optimization_id,
            OptimizationRun.user_id == current_user.id
        ).first()
        
        if not optimization_run:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Optimization run not found"
            )
        
        response = {
            "id": optimization_run.id,
            "status": optimization_run.status,
            "start_time": optimization_run.start_time,
            "end_time": optimization_run.end_time,
            "duration": optimization_run.duration,
            "parameters": optimization_run.parameters
        }
        
        if optimization_run.status == OptimizationStatus.COMPLETED:
            response["results"] = optimization_run.results
        elif optimization_run.status == OptimizationStatus.FAILED:
            response["error"] = optimization_run.error_message
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error getting optimization status", 
                    optimization_id=optimization_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.get("/history")
async def get_optimization_history(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
    limit: int = 10,
    offset: int = 0
):
    """Get user's optimization history"""
    try:
        optimization_runs = db.query(OptimizationRun).filter(
            OptimizationRun.user_id == current_user.id
        ).order_by(OptimizationRun.created_at.desc()).offset(offset).limit(limit).all()
        
        history = []
        for run in optimization_runs:
            history.append({
                "id": run.id,
                "status": run.status,
                "start_time": run.start_time,
                "end_time": run.end_time,
                "duration": run.duration,
                "portfolio_id": run.portfolio_id,
                "created_at": run.created_at
            })
        
        return {"optimization_runs": history, "total": len(history)}
        
    except Exception as e:
        logger.error("Error getting optimization history", user_id=current_user.id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )

@router.delete("/{optimization_id}")
async def cancel_optimization(
    optimization_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Cancel an optimization run"""
    try:
        optimization_run = db.query(OptimizationRun).filter(
            OptimizationRun.id == optimization_id,
            OptimizationRun.user_id == current_user.id
        ).first()
        
        if not optimization_run:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Optimization run not found"
            )
        
        if optimization_run.status not in [OptimizationStatus.PENDING, OptimizationStatus.RUNNING]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot cancel completed or failed optimization"
            )
        
        optimization_run.status = OptimizationStatus.CANCELLED
        db.commit()
        
        logger.info("Optimization cancelled", optimization_id=optimization_id)
        return {"message": "Optimization cancelled successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error cancelling optimization", 
                    optimization_id=optimization_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        ) 