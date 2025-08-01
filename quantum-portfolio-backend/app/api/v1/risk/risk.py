from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, List
import structlog
import numpy as np
import pandas as pd

from app.db.session import get_db
from app.services.auth_service import get_current_active_user
from app.models.user import User
from app.services.market_data_service import market_data_service

logger = structlog.get_logger()

router = APIRouter()

@router.post("/calculate")
async def calculate_portfolio_risk(
    portfolio_data: Dict[str, any],
    current_user: User = Depends(get_current_active_user)
):
    """Calculate portfolio risk metrics"""
    try:
        assets = portfolio_data.get("assets", [])
        allocations = portfolio_data.get("allocations", {})
        
        if not assets or len(assets) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least 2 assets required for risk calculation"
            )
        
        # Get historical data for assets
        market_data = await market_data_service.get_multiple_stocks_data(assets, "1y")
        
        # Prepare price data
        price_data = {}
        for symbol, data in market_data.items():
            if "error" not in data and "historical_data" in data:
                price_data[symbol] = data["historical_data"]["prices"]
        
        if len(price_data) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient market data for risk calculation"
            )
        
        # Calculate risk metrics
        risk_metrics = calculate_risk_metrics(price_data, allocations)
        
        logger.info("Portfolio risk calculated", user_id=current_user.id)
        return risk_metrics
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error calculating portfolio risk", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to calculate portfolio risk"
        )

def calculate_risk_metrics(price_data: Dict[str, List[float]], 
                          allocations: Dict[str, float]) -> Dict:
    """Calculate comprehensive risk metrics for portfolio"""
    try:
        # Convert to DataFrame
        df = pd.DataFrame(price_data)
        
        # Calculate returns
        returns = df.pct_change().dropna()
        
        # Calculate portfolio weights
        weights = np.array([allocations.get(symbol, 0) for symbol in returns.columns])
        weights = weights / weights.sum()  # Normalize
        
        # Calculate metrics
        portfolio_return = np.sum(returns.mean() * weights) * 252  # Annualized
        portfolio_volatility = np.sqrt(np.dot(weights.T, np.dot(returns.cov() * 252, weights)))
        
        # Calculate Sharpe ratio (assuming risk-free rate of 2%)
        risk_free_rate = 0.02
        sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_volatility if portfolio_volatility > 0 else 0
        
        # Calculate maximum drawdown
        cumulative_returns = (1 + returns).cumprod()
        portfolio_cumulative = np.sum(cumulative_returns * weights, axis=1)
        running_max = np.maximum.accumulate(portfolio_cumulative)
        drawdown = (portfolio_cumulative - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # Calculate VaR (Value at Risk) - 95% confidence
        portfolio_returns = np.sum(returns * weights, axis=1)
        var_95 = np.percentile(portfolio_returns, 5)
        
        # Calculate CVaR (Conditional Value at Risk)
        cvar_95 = portfolio_returns[portfolio_returns <= var_95].mean()
        
        # Calculate beta (assuming market is first asset)
        if len(returns.columns) > 0:
            market_returns = returns.iloc[:, 0]  # Use first asset as market proxy
            portfolio_returns_series = pd.Series(portfolio_returns, index=returns.index)
            covariance = np.cov(portfolio_returns_series, market_returns)[0, 1]
            market_variance = np.var(market_returns)
            beta = covariance / market_variance if market_variance > 0 else 1.0
        else:
            beta = 1.0
        
        # Calculate correlation matrix
        correlation_matrix = returns.corr().to_dict()
        
        return {
            "portfolio_return": float(portfolio_return),
            "portfolio_volatility": float(portfolio_volatility),
            "sharpe_ratio": float(sharpe_ratio),
            "max_drawdown": float(max_drawdown),
            "var_95": float(var_95),
            "cvar_95": float(cvar_95),
            "beta": float(beta),
            "correlation_matrix": correlation_matrix,
            "weights": allocations,
            "num_assets": len(returns.columns),
            "calculation_date": pd.Timestamp.now().isoformat()
        }
        
    except Exception as e:
        logger.error("Error in risk calculation", error=str(e))
        raise

@router.post("/stress-test")
async def stress_test_portfolio(
    portfolio_data: Dict[str, any],
    current_user: User = Depends(get_current_active_user)
):
    """Perform stress testing on portfolio"""
    try:
        assets = portfolio_data.get("assets", [])
        allocations = portfolio_data.get("allocations", {})
        
        if not assets or len(assets) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least 2 assets required for stress testing"
            )
        
        # Get market data
        market_data = await market_data_service.get_multiple_stocks_data(assets, "1y")
        
        # Prepare price data
        price_data = {}
        for symbol, data in market_data.items():
            if "error" not in data and "historical_data" in data:
                price_data[symbol] = data["historical_data"]["prices"]
        
        if len(price_data) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient market data for stress testing"
            )
        
        # Perform stress tests
        stress_results = perform_stress_tests(price_data, allocations)
        
        logger.info("Portfolio stress test completed", user_id=current_user.id)
        return stress_results
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error performing stress test", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to perform stress test"
        )

def perform_stress_tests(price_data: Dict[str, List[float]], 
                        allocations: Dict[str, float]) -> Dict:
    """Perform various stress tests on portfolio"""
    try:
        df = pd.DataFrame(price_data)
        returns = df.pct_change().dropna()
        weights = np.array([allocations.get(symbol, 0) for symbol in returns.columns])
        weights = weights / weights.sum()
        
        # Scenario 1: Market crash (-20% across all assets)
        crash_scenario = returns * 0.8
        crash_portfolio_return = np.sum(crash_scenario.mean() * weights) * 252
        
        # Scenario 2: High volatility (2x volatility)
        high_vol_scenario = returns * 2
        high_vol_portfolio_vol = np.sqrt(np.dot(weights.T, np.dot(high_vol_scenario.cov() * 252, weights)))
        
        # Scenario 3: Interest rate shock (bond-like assets -10%, equity +5%)
        rate_shock = returns.copy()
        for i, symbol in enumerate(returns.columns):
            if any(bond_keyword in symbol.lower() for bond_keyword in ['bond', 'treasury', 'govt']):
                rate_shock.iloc[:, i] = returns.iloc[:, i] * 0.9  # -10%
            else:
                rate_shock.iloc[:, i] = returns.iloc[:, i] * 1.05  # +5%
        
        rate_shock_return = np.sum(rate_shock.mean() * weights) * 252
        
        # Scenario 4: Sector rotation (tech -15%, others +5%)
        sector_rotation = returns.copy()
        for i, symbol in enumerate(returns.columns):
            if any(tech_keyword in symbol.lower() for tech_keyword in ['aapl', 'msft', 'googl', 'amzn', 'meta', 'nvda']):
                sector_rotation.iloc[:, i] = returns.iloc[:, i] * 0.85  # -15%
            else:
                sector_rotation.iloc[:, i] = returns.iloc[:, i] * 1.05  # +5%
        
        sector_rotation_return = np.sum(sector_rotation.mean() * weights) * 252
        
        return {
            "stress_tests": {
                "market_crash": {
                    "scenario": "Market crash (-20% across all assets)",
                    "portfolio_return": float(crash_portfolio_return),
                    "impact": "negative"
                },
                "high_volatility": {
                    "scenario": "High volatility (2x normal volatility)",
                    "portfolio_volatility": float(high_vol_portfolio_vol),
                    "impact": "increased_risk"
                },
                "interest_rate_shock": {
                    "scenario": "Interest rate shock (bonds -10%, equity +5%)",
                    "portfolio_return": float(rate_shock_return),
                    "impact": "mixed"
                },
                "sector_rotation": {
                    "scenario": "Sector rotation (tech -15%, others +5%)",
                    "portfolio_return": float(sector_rotation_return),
                    "impact": "sector_dependent"
                }
            },
            "summary": {
                "worst_case_return": min(crash_portfolio_return, rate_shock_return, sector_rotation_return),
                "best_case_return": max(crash_portfolio_return, rate_shock_return, sector_rotation_return),
                "risk_level": "medium" if high_vol_portfolio_vol > 0.2 else "low"
            }
        }
        
    except Exception as e:
        logger.error("Error in stress testing", error=str(e))
        raise 
from sqlalchemy.orm import Session
from typing import Dict, List
import structlog
import numpy as np
import pandas as pd

from app.db.session import get_db
from app.services.auth_service import get_current_active_user
from app.models.user import User
from app.services.market_data_service import market_data_service

logger = structlog.get_logger()

router = APIRouter()

@router.post("/calculate")
async def calculate_portfolio_risk(
    portfolio_data: Dict[str, any],
    current_user: User = Depends(get_current_active_user)
):
    """Calculate portfolio risk metrics"""
    try:
        assets = portfolio_data.get("assets", [])
        allocations = portfolio_data.get("allocations", {})
        
        if not assets or len(assets) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least 2 assets required for risk calculation"
            )
        
        # Get historical data for assets
        market_data = await market_data_service.get_multiple_stocks_data(assets, "1y")
        
        # Prepare price data
        price_data = {}
        for symbol, data in market_data.items():
            if "error" not in data and "historical_data" in data:
                price_data[symbol] = data["historical_data"]["prices"]
        
        if len(price_data) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient market data for risk calculation"
            )
        
        # Calculate risk metrics
        risk_metrics = calculate_risk_metrics(price_data, allocations)
        
        logger.info("Portfolio risk calculated", user_id=current_user.id)
        return risk_metrics
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error calculating portfolio risk", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to calculate portfolio risk"
        )

def calculate_risk_metrics(price_data: Dict[str, List[float]], 
                          allocations: Dict[str, float]) -> Dict:
    """Calculate comprehensive risk metrics for portfolio"""
    try:
        # Convert to DataFrame
        df = pd.DataFrame(price_data)
        
        # Calculate returns
        returns = df.pct_change().dropna()
        
        # Calculate portfolio weights
        weights = np.array([allocations.get(symbol, 0) for symbol in returns.columns])
        weights = weights / weights.sum()  # Normalize
        
        # Calculate metrics
        portfolio_return = np.sum(returns.mean() * weights) * 252  # Annualized
        portfolio_volatility = np.sqrt(np.dot(weights.T, np.dot(returns.cov() * 252, weights)))
        
        # Calculate Sharpe ratio (assuming risk-free rate of 2%)
        risk_free_rate = 0.02
        sharpe_ratio = (portfolio_return - risk_free_rate) / portfolio_volatility if portfolio_volatility > 0 else 0
        
        # Calculate maximum drawdown
        cumulative_returns = (1 + returns).cumprod()
        portfolio_cumulative = np.sum(cumulative_returns * weights, axis=1)
        running_max = np.maximum.accumulate(portfolio_cumulative)
        drawdown = (portfolio_cumulative - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # Calculate VaR (Value at Risk) - 95% confidence
        portfolio_returns = np.sum(returns * weights, axis=1)
        var_95 = np.percentile(portfolio_returns, 5)
        
        # Calculate CVaR (Conditional Value at Risk)
        cvar_95 = portfolio_returns[portfolio_returns <= var_95].mean()
        
        # Calculate beta (assuming market is first asset)
        if len(returns.columns) > 0:
            market_returns = returns.iloc[:, 0]  # Use first asset as market proxy
            portfolio_returns_series = pd.Series(portfolio_returns, index=returns.index)
            covariance = np.cov(portfolio_returns_series, market_returns)[0, 1]
            market_variance = np.var(market_returns)
            beta = covariance / market_variance if market_variance > 0 else 1.0
        else:
            beta = 1.0
        
        # Calculate correlation matrix
        correlation_matrix = returns.corr().to_dict()
        
        return {
            "portfolio_return": float(portfolio_return),
            "portfolio_volatility": float(portfolio_volatility),
            "sharpe_ratio": float(sharpe_ratio),
            "max_drawdown": float(max_drawdown),
            "var_95": float(var_95),
            "cvar_95": float(cvar_95),
            "beta": float(beta),
            "correlation_matrix": correlation_matrix,
            "weights": allocations,
            "num_assets": len(returns.columns),
            "calculation_date": pd.Timestamp.now().isoformat()
        }
        
    except Exception as e:
        logger.error("Error in risk calculation", error=str(e))
        raise

@router.post("/stress-test")
async def stress_test_portfolio(
    portfolio_data: Dict[str, any],
    current_user: User = Depends(get_current_active_user)
):
    """Perform stress testing on portfolio"""
    try:
        assets = portfolio_data.get("assets", [])
        allocations = portfolio_data.get("allocations", {})
        
        if not assets or len(assets) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least 2 assets required for stress testing"
            )
        
        # Get market data
        market_data = await market_data_service.get_multiple_stocks_data(assets, "1y")
        
        # Prepare price data
        price_data = {}
        for symbol, data in market_data.items():
            if "error" not in data and "historical_data" in data:
                price_data[symbol] = data["historical_data"]["prices"]
        
        if len(price_data) < 2:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Insufficient market data for stress testing"
            )
        
        # Perform stress tests
        stress_results = perform_stress_tests(price_data, allocations)
        
        logger.info("Portfolio stress test completed", user_id=current_user.id)
        return stress_results
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error performing stress test", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to perform stress test"
        )

def perform_stress_tests(price_data: Dict[str, List[float]], 
                        allocations: Dict[str, float]) -> Dict:
    """Perform various stress tests on portfolio"""
    try:
        df = pd.DataFrame(price_data)
        returns = df.pct_change().dropna()
        weights = np.array([allocations.get(symbol, 0) for symbol in returns.columns])
        weights = weights / weights.sum()
        
        # Scenario 1: Market crash (-20% across all assets)
        crash_scenario = returns * 0.8
        crash_portfolio_return = np.sum(crash_scenario.mean() * weights) * 252
        
        # Scenario 2: High volatility (2x volatility)
        high_vol_scenario = returns * 2
        high_vol_portfolio_vol = np.sqrt(np.dot(weights.T, np.dot(high_vol_scenario.cov() * 252, weights)))
        
        # Scenario 3: Interest rate shock (bond-like assets -10%, equity +5%)
        rate_shock = returns.copy()
        for i, symbol in enumerate(returns.columns):
            if any(bond_keyword in symbol.lower() for bond_keyword in ['bond', 'treasury', 'govt']):
                rate_shock.iloc[:, i] = returns.iloc[:, i] * 0.9  # -10%
            else:
                rate_shock.iloc[:, i] = returns.iloc[:, i] * 1.05  # +5%
        
        rate_shock_return = np.sum(rate_shock.mean() * weights) * 252
        
        # Scenario 4: Sector rotation (tech -15%, others +5%)
        sector_rotation = returns.copy()
        for i, symbol in enumerate(returns.columns):
            if any(tech_keyword in symbol.lower() for tech_keyword in ['aapl', 'msft', 'googl', 'amzn', 'meta', 'nvda']):
                sector_rotation.iloc[:, i] = returns.iloc[:, i] * 0.85  # -15%
            else:
                sector_rotation.iloc[:, i] = returns.iloc[:, i] * 1.05  # +5%
        
        sector_rotation_return = np.sum(sector_rotation.mean() * weights) * 252
        
        return {
            "stress_tests": {
                "market_crash": {
                    "scenario": "Market crash (-20% across all assets)",
                    "portfolio_return": float(crash_portfolio_return),
                    "impact": "negative"
                },
                "high_volatility": {
                    "scenario": "High volatility (2x normal volatility)",
                    "portfolio_volatility": float(high_vol_portfolio_vol),
                    "impact": "increased_risk"
                },
                "interest_rate_shock": {
                    "scenario": "Interest rate shock (bonds -10%, equity +5%)",
                    "portfolio_return": float(rate_shock_return),
                    "impact": "mixed"
                },
                "sector_rotation": {
                    "scenario": "Sector rotation (tech -15%, others +5%)",
                    "portfolio_return": float(sector_rotation_return),
                    "impact": "sector_dependent"
                }
            },
            "summary": {
                "worst_case_return": min(crash_portfolio_return, rate_shock_return, sector_rotation_return),
                "best_case_return": max(crash_portfolio_return, rate_shock_return, sector_rotation_return),
                "risk_level": "medium" if high_vol_portfolio_vol > 0.2 else "low"
            }
        }
        
    except Exception as e:
        logger.error("Error in stress testing", error=str(e))
        raise 