"""
Risk Management and Monitoring System

This module provides:
- Real-time risk monitoring
- Position limits and controls
- Stress testing and scenario analysis
- Regulatory reporting automation
- Anomaly detection
- Risk alerts and notifications
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum
import structlog
from dataclasses import dataclass
from scipy import stats
import asyncio

logger = structlog.get_logger()


class RiskMetric(str, Enum):
    """Risk metrics"""
    VALUE_AT_RISK = "var"
    EXPECTED_SHORTFALL = "es"
    MAX_DRAWDOWN = "max_drawdown"
    VOLATILITY = "volatility"
    SHARPE_RATIO = "sharpe_ratio"
    BETA = "beta"
    CORRELATION = "correlation"
    CONCENTRATION = "concentration"
    LIQUIDITY = "liquidity"
    CREDIT_RISK = "credit_risk"


class RiskLevel(str, Enum):
    """Risk levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class PositionLimit:
    """Position limit configuration"""
    asset_id: str
    max_position_size: float
    max_position_value: float
    max_concentration: float
    currency: str = "USD"
    is_active: bool = True


@dataclass
class RiskThreshold:
    """Risk threshold configuration"""
    metric: RiskMetric
    threshold_value: float
    risk_level: RiskLevel
    is_active: bool = True


class RiskManagementService:
    """Comprehensive risk management service"""
    
    def __init__(self):
        self.position_limits: Dict[str, PositionLimit] = {}
        self.risk_thresholds: Dict[str, RiskThreshold] = {}
        self.alert_subscribers: List[str] = []
        self.risk_history: List[Dict[str, Any]] = []
        
        # Initialize default risk thresholds
        self._initialize_default_thresholds()
    
    def _initialize_default_thresholds(self):
        """Initialize default risk thresholds"""
        default_thresholds = [
            RiskThreshold(RiskMetric.VALUE_AT_RISK, 0.02, RiskLevel.HIGH),  # 2% VaR
            RiskThreshold(RiskMetric.EXPECTED_SHORTFALL, 0.03, RiskLevel.HIGH),  # 3% ES
            RiskThreshold(RiskMetric.MAX_DRAWDOWN, 0.15, RiskLevel.MEDIUM),  # 15% max drawdown
            RiskThreshold(RiskMetric.VOLATILITY, 0.25, RiskLevel.MEDIUM),  # 25% volatility
            RiskThreshold(RiskMetric.CONCENTRATION, 0.20, RiskLevel.HIGH),  # 20% concentration
        ]
        
        for threshold in default_thresholds:
            self.risk_thresholds[threshold.metric] = threshold
    
    def calculate_var(self, returns: np.ndarray, confidence_level: float = 0.95) -> float:
        """Calculate Value at Risk"""
        if len(returns) == 0:
            return 0.0
        
        return np.percentile(returns, (1 - confidence_level) * 100)
    
    def calculate_expected_shortfall(self, returns: np.ndarray, confidence_level: float = 0.95) -> float:
        """Calculate Expected Shortfall (Conditional VaR)"""
        if len(returns) == 0:
            return 0.0
        
        var = self.calculate_var(returns, confidence_level)
        return np.mean(returns[returns <= var])
    
    def calculate_max_drawdown(self, prices: np.ndarray) -> float:
        """Calculate maximum drawdown"""
        if len(prices) == 0:
            return 0.0
        
        peak = prices[0]
        max_dd = 0.0
        
        for price in prices:
            if price > peak:
                peak = price
            dd = (peak - price) / peak
            max_dd = max(max_dd, dd)
        
        return max_dd
    
    def calculate_volatility(self, returns: np.ndarray, annualize: bool = True) -> float:
        """Calculate volatility"""
        if len(returns) == 0:
            return 0.0
        
        vol = np.std(returns)
        if annualize:
            vol *= np.sqrt(252)  # Assuming daily returns
        
        return vol
    
    def calculate_sharpe_ratio(self, returns: np.ndarray, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio"""
        if len(returns) == 0:
            return 0.0
        
        excess_returns = returns - risk_free_rate / 252  # Daily risk-free rate
        if np.std(excess_returns) == 0:
            return 0.0
        
        return np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
    
    def calculate_portfolio_risk_metrics(self, portfolio_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate comprehensive portfolio risk metrics"""
        try:
            returns = np.array(portfolio_data.get("returns", []))
            prices = np.array(portfolio_data.get("prices", []))
            weights = np.array(portfolio_data.get("weights", []))
            
            risk_metrics = {
                "var_95": self.calculate_var(returns, 0.95),
                "var_99": self.calculate_var(returns, 0.99),
                "expected_shortfall_95": self.calculate_expected_shortfall(returns, 0.95),
                "expected_shortfall_99": self.calculate_expected_shortfall(returns, 0.99),
                "max_drawdown": self.calculate_max_drawdown(prices),
                "volatility": self.calculate_volatility(returns),
                "sharpe_ratio": self.calculate_sharpe_ratio(returns),
                "concentration": self.calculate_concentration(weights),
                "beta": self.calculate_beta(returns, portfolio_data.get("market_returns", [])),
                "correlation": self.calculate_correlation(returns, portfolio_data.get("market_returns", [])),
                "liquidity_score": self.calculate_liquidity_score(portfolio_data.get("assets", [])),
                "credit_risk_score": self.calculate_credit_risk_score(portfolio_data.get("assets", [])),
                "calculated_at": datetime.utcnow().isoformat()
            }
            
            # Add risk level assessment
            risk_metrics["risk_level"] = self.assess_risk_level(risk_metrics)
            risk_metrics["risk_score"] = self.calculate_risk_score(risk_metrics)
            
            return risk_metrics
            
        except Exception as e:
            logger.error("Failed to calculate risk metrics", error=str(e))
            return {}
    
    def calculate_concentration(self, weights: np.ndarray) -> float:
        """Calculate portfolio concentration (Herfindahl index)"""
        if len(weights) == 0:
            return 0.0
        
        return np.sum(weights ** 2)
    
    def calculate_beta(self, returns: np.ndarray, market_returns: np.ndarray) -> float:
        """Calculate portfolio beta"""
        if len(returns) == 0 or len(market_returns) == 0:
            return 1.0
        
        if len(returns) != len(market_returns):
            min_len = min(len(returns), len(market_returns))
            returns = returns[:min_len]
            market_returns = market_returns[:min_len]
        
        covariance = np.cov(returns, market_returns)[0, 1]
        market_variance = np.var(market_returns)
        
        if market_variance == 0:
            return 1.0
        
        return covariance / market_variance
    
    def calculate_correlation(self, returns: np.ndarray, market_returns: np.ndarray) -> float:
        """Calculate correlation with market"""
        if len(returns) == 0 or len(market_returns) == 0:
            return 0.0
        
        if len(returns) != len(market_returns):
            min_len = min(len(returns), len(market_returns))
            returns = returns[:min_len]
            market_returns = market_returns[:min_len]
        
        return np.corrcoef(returns, market_returns)[0, 1]
    
    def calculate_liquidity_score(self, assets: List[Dict[str, Any]]) -> float:
        """Calculate portfolio liquidity score"""
        if not assets:
            return 0.0
        
        liquidity_scores = []
        for asset in assets:
            # Simplified liquidity calculation
            volume = asset.get("avg_volume", 0)
            market_cap = asset.get("market_cap", 1)
            
            if market_cap > 0:
                liquidity = min(1.0, volume / market_cap * 100)
                liquidity_scores.append(liquidity)
        
        return np.mean(liquidity_scores) if liquidity_scores else 0.0
    
    def calculate_credit_risk_score(self, assets: List[Dict[str, Any]]) -> float:
        """Calculate portfolio credit risk score"""
        if not assets:
            return 0.0
        
        credit_scores = []
        for asset in assets:
            # Simplified credit risk calculation
            rating = asset.get("credit_rating", "BBB")
            rating_scores = {
                "AAA": 0.0, "AA": 0.1, "A": 0.2, "BBB": 0.3,
                "BB": 0.5, "B": 0.7, "CCC": 0.9, "D": 1.0
            }
            credit_scores.append(rating_scores.get(rating, 0.3))
        
        return np.mean(credit_scores) if credit_scores else 0.0
    
    def assess_risk_level(self, risk_metrics: Dict[str, Any]) -> RiskLevel:
        """Assess overall risk level based on metrics"""
        risk_score = 0
        
        # VaR assessment
        if risk_metrics.get("var_95", 0) > 0.03:  # 3%
            risk_score += 2
        elif risk_metrics.get("var_95", 0) > 0.02:  # 2%
            risk_score += 1
        
        # Volatility assessment
        if risk_metrics.get("volatility", 0) > 0.30:  # 30%
            risk_score += 2
        elif risk_metrics.get("volatility", 0) > 0.20:  # 20%
            risk_score += 1
        
        # Concentration assessment
        if risk_metrics.get("concentration", 0) > 0.30:  # 30%
            risk_score += 2
        elif risk_metrics.get("concentration", 0) > 0.20:  # 20%
            risk_score += 1
        
        # Max drawdown assessment
        if risk_metrics.get("max_drawdown", 0) > 0.20:  # 20%
            risk_score += 2
        elif risk_metrics.get("max_drawdown", 0) > 0.10:  # 10%
            risk_score += 1
        
        # Determine risk level
        if risk_score >= 6:
            return RiskLevel.CRITICAL
        elif risk_score >= 4:
            return RiskLevel.HIGH
        elif risk_score >= 2:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
    
    def calculate_risk_score(self, risk_metrics: Dict[str, Any]) -> float:
        """Calculate numerical risk score (0-100)"""
        score = 0.0
        
        # Normalize and weight different metrics
        score += min(100, risk_metrics.get("var_95", 0) * 1000) * 0.25
        score += min(100, risk_metrics.get("volatility", 0) * 200) * 0.25
        score += min(100, risk_metrics.get("concentration", 0) * 200) * 0.20
        score += min(100, risk_metrics.get("max_drawdown", 0) * 300) * 0.20
        score += min(100, (1 - risk_metrics.get("liquidity_score", 0)) * 100) * 0.10
        
        return min(100, score)
    
    def check_position_limits(self, portfolio_positions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Check portfolio positions against limits"""
        violations = []
        warnings = []
        
        for position in portfolio_positions:
            asset_id = position.get("asset_id")
            position_size = position.get("size", 0)
            position_value = position.get("value", 0)
            
            if asset_id in self.position_limits:
                limit = self.position_limits[asset_id]
                
                # Check position size limit
                if position_size > limit.max_position_size:
                    violations.append({
                        "asset_id": asset_id,
                        "limit_type": "position_size",
                        "current": position_size,
                        "limit": limit.max_position_size,
                        "violation_percent": (position_size / limit.max_position_size - 1) * 100
                    })
                
                # Check position value limit
                if position_value > limit.max_position_value:
                    violations.append({
                        "asset_id": asset_id,
                        "limit_type": "position_value",
                        "current": position_value,
                        "limit": limit.max_position_value,
                        "violation_percent": (position_value / limit.max_position_value - 1) * 100
                    })
                
                # Check concentration limit
                concentration = position_value / sum(p.get("value", 0) for p in portfolio_positions)
                if concentration > limit.max_concentration:
                    violations.append({
                        "asset_id": asset_id,
                        "limit_type": "concentration",
                        "current": concentration,
                        "limit": limit.max_concentration,
                        "violation_percent": (concentration / limit.max_concentration - 1) * 100
                    })
        
        return {
            "violations": violations,
            "warnings": warnings,
            "total_violations": len(violations),
            "checked_at": datetime.utcnow().isoformat()
        }
    
    def run_stress_test(self, portfolio_data: Dict[str, Any], scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Run stress testing scenarios"""
        stress_test_results = {
            "scenarios": [],
            "summary": {},
            "run_at": datetime.utcnow().isoformat()
        }
        
        base_metrics = self.calculate_portfolio_risk_metrics(portfolio_data)
        base_value = portfolio_data.get("total_value", 0)
        
        for scenario in scenarios:
            scenario_name = scenario.get("name", "Unknown")
            scenario_description = scenario.get("description", "")
            
            # Apply scenario shocks
            shocked_data = self._apply_scenario_shocks(portfolio_data, scenario)
            shocked_metrics = self.calculate_portfolio_risk_metrics(shocked_data)
            shocked_value = shocked_data.get("total_value", base_value)
            
            # Calculate impact
            value_impact = (shocked_value - base_value) / base_value * 100
            var_impact = shocked_metrics.get("var_95", 0) - base_metrics.get("var_95", 0)
            
            scenario_result = {
                "scenario_name": scenario_name,
                "description": scenario_description,
                "base_metrics": base_metrics,
                "shocked_metrics": shocked_metrics,
                "value_impact_percent": value_impact,
                "var_impact": var_impact,
                "risk_level_change": self._assess_risk_level_change(
                    base_metrics.get("risk_level", RiskLevel.LOW),
                    shocked_metrics.get("risk_level", RiskLevel.LOW)
                )
            }
            
            stress_test_results["scenarios"].append(scenario_result)
        
        # Generate summary
        stress_test_results["summary"] = self._generate_stress_test_summary(stress_test_results["scenarios"])
        
        return stress_test_results
    
    def _apply_scenario_shocks(self, portfolio_data: Dict[str, Any], scenario: Dict[str, Any]) -> Dict[str, Any]:
        """Apply scenario shocks to portfolio data"""
        shocked_data = portfolio_data.copy()
        
        # Apply market shocks
        market_shock = scenario.get("market_shock", 0)
        if market_shock != 0:
            # Adjust asset prices
            assets = shocked_data.get("assets", [])
            for asset in assets:
                asset["price"] *= (1 + market_shock)
        
        # Apply volatility shocks
        volatility_shock = scenario.get("volatility_shock", 0)
        if volatility_shock != 0:
            # Adjust volatility
            returns = np.array(shocked_data.get("returns", []))
            if len(returns) > 0:
                shocked_returns = returns * (1 + volatility_shock)
                shocked_data["returns"] = shocked_returns.tolist()
        
        # Apply correlation shocks
        correlation_shock = scenario.get("correlation_shock", 0)
        if correlation_shock != 0:
            # This would require more complex correlation matrix manipulation
            pass
        
        # Recalculate portfolio value
        total_value = sum(asset.get("value", 0) for asset in shocked_data.get("assets", []))
        shocked_data["total_value"] = total_value
        
        return shocked_data
    
    def _assess_risk_level_change(self, base_level: RiskLevel, shocked_level: RiskLevel) -> str:
        """Assess change in risk level"""
        level_order = [RiskLevel.LOW, RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.CRITICAL]
        
        base_index = level_order.index(base_level)
        shocked_index = level_order.index(shocked_level)
        
        if shocked_index > base_index:
            return "increased"
        elif shocked_index < base_index:
            return "decreased"
        else:
            return "unchanged"
    
    def _generate_stress_test_summary(self, scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate stress test summary"""
        if not scenarios:
            return {}
        
        value_impacts = [s.get("value_impact_percent", 0) for s in scenarios]
        var_impacts = [s.get("var_impact", 0) for s in scenarios]
        
        return {
            "worst_case_value_impact": min(value_impacts),
            "average_value_impact": np.mean(value_impacts),
            "worst_case_var_impact": max(var_impacts),
            "average_var_impact": np.mean(var_impacts),
            "scenarios_with_risk_increase": len([
                s for s in scenarios 
                if s.get("risk_level_change") == "increased"
            ]),
            "total_scenarios": len(scenarios)
        }
    
    async def monitor_risk_real_time(self, portfolio_id: str) -> Dict[str, Any]:
        """Real-time risk monitoring"""
        # This would integrate with real-time data feeds
        # For now, return a simulated monitoring result
        
        monitoring_result = {
            "portfolio_id": portfolio_id,
            "monitoring_active": True,
            "last_update": datetime.utcnow().isoformat(),
            "current_risk_level": RiskLevel.MEDIUM,
            "risk_score": 45.2,
            "alerts": [],
            "metrics": {
                "var_95": 0.018,
                "volatility": 0.22,
                "concentration": 0.15,
                "liquidity_score": 0.75
            }
        }
        
        # Check for alerts
        if monitoring_result["risk_score"] > 70:
            monitoring_result["alerts"].append({
                "type": "high_risk",
                "message": "Portfolio risk level is high",
                "severity": "warning",
                "timestamp": datetime.utcnow().isoformat()
            })
        
        return monitoring_result
    
    def add_position_limit(self, limit: PositionLimit):
        """Add position limit"""
        self.position_limits[limit.asset_id] = limit
        logger.info("Position limit added", asset_id=limit.asset_id, limit=limit)
    
    def add_risk_threshold(self, threshold: RiskThreshold):
        """Add risk threshold"""
        self.risk_thresholds[threshold.metric] = threshold
        logger.info("Risk threshold added", metric=threshold.metric, threshold=threshold)
    
    def subscribe_to_alerts(self, subscriber_id: str):
        """Subscribe to risk alerts"""
        if subscriber_id not in self.alert_subscribers:
            self.alert_subscribers.append(subscriber_id)
            logger.info("Alert subscriber added", subscriber_id=subscriber_id)


# Global instance
risk_management_service = RiskManagementService() 