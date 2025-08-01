import yfinance as yf
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import structlog
from datetime import datetime, timedelta
import asyncio
import aiohttp
from app.core.config import settings

logger = structlog.get_logger()

class MarketDataService:
    def __init__(self):
        self.cache = {}
        self.cache_duration = timedelta(minutes=5)  # Cache for 5 minutes
        
    async def get_stock_data(self, symbol: str, period: str = "1y") -> Dict:
        """Get stock data using yfinance"""
        try:
            # Check cache first
            cache_key = f"{symbol}_{period}"
            if cache_key in self.cache:
                cached_data, timestamp = self.cache[cache_key]
                if datetime.now() - timestamp < self.cache_duration:
                    return cached_data
            
            # Fetch data from yfinance
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)
            
            if hist.empty:
                raise ValueError(f"No data found for symbol {symbol}")
            
            # Calculate metrics
            current_price = hist['Close'].iloc[-1]
            prev_price = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
            change_24h = ((current_price - prev_price) / prev_price) * 100
            
            # Calculate volatility (30-day rolling)
            returns = hist['Close'].pct_change().dropna()
            volatility = returns.rolling(window=30).std().iloc[-1] * np.sqrt(252)  # Annualized
            
            # Calculate beta (if market data available)
            beta = self._calculate_beta(returns)
            
            # Get additional info
            info = ticker.info
            market_cap = info.get('marketCap', 0)
            volume_24h = info.get('volume', 0)
            
            data = {
                "symbol": symbol,
                "current_price": float(current_price),
                "change_24h": float(change_24h),
                "market_cap": float(market_cap) if market_cap else None,
                "volume_24h": float(volume_24h) if volume_24h else None,
                "volatility": float(volatility) if not np.isnan(volatility) else 0.0,
                "beta": float(beta) if not np.isnan(beta) else 1.0,
                "name": info.get('longName', symbol),
                "sector": info.get('sector', 'Unknown'),
                "industry": info.get('industry', 'Unknown'),
                "currency": info.get('currency', 'USD'),
                "timestamp": datetime.now().isoformat(),
                "historical_data": {
                    "dates": hist.index.strftime('%Y-%m-%d').tolist(),
                    "prices": hist['Close'].tolist(),
                    "volumes": hist['Volume'].tolist()
                }
            }
            
            # Cache the data
            self.cache[cache_key] = (data, datetime.now())
            
            logger.info("Fetched stock data", symbol=symbol, price=current_price)
            return data
            
        except Exception as e:
            logger.error("Error fetching stock data", symbol=symbol, error=str(e))
            raise Exception(f"Failed to fetch data for {symbol}: {str(e)}")
    
    async def get_multiple_stocks_data(self, symbols: List[str], period: str = "1y") -> Dict[str, Dict]:
        """Get data for multiple stocks concurrently"""
        tasks = [self.get_stock_data(symbol, period) for symbol in symbols]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        data = {}
        for symbol, result in zip(symbols, results):
            if isinstance(result, Exception):
                logger.error("Failed to fetch data for symbol", symbol=symbol, error=str(result))
                data[symbol] = {"error": str(result)}
            else:
                data[symbol] = result
        
        return data
    
    def _calculate_beta(self, returns: pd.Series) -> float:
        """Calculate beta relative to market (S&P 500)"""
        try:
            # Get S&P 500 data for comparison
            sp500 = yf.Ticker("^GSPC")
            sp500_hist = sp500.history(period="1y")
            sp500_returns = sp500_hist['Close'].pct_change().dropna()
            
            # Align the data
            aligned_data = pd.concat([returns, sp500_returns], axis=1).dropna()
            if len(aligned_data) < 30:  # Need at least 30 days
                return 1.0
            
            # Calculate beta
            covariance = np.cov(aligned_data.iloc[:, 0], aligned_data.iloc[:, 1])[0, 1]
            market_variance = np.var(aligned_data.iloc[:, 1])
            
            beta = covariance / market_variance if market_variance > 0 else 1.0
            return beta
            
        except Exception as e:
            logger.warning("Failed to calculate beta", error=str(e))
            return 1.0
    
    async def get_market_overview(self) -> Dict:
        """Get overall market overview"""
        try:
            # Get major indices
            indices = {
                "S&P 500": "^GSPC",
                "NASDAQ": "^IXIC", 
                "DOW": "^DJI",
                "VIX": "^VIX"
            }
            
            market_data = {}
            for name, symbol in indices.items():
                try:
                    data = await self.get_stock_data(symbol, "1d")
                    market_data[name] = {
                        "symbol": symbol,
                        "price": data["current_price"],
                        "change": data["change_24h"],
                        "name": name
                    }
                except Exception as e:
                    logger.warning(f"Failed to fetch {name}", error=str(e))
            
            return {
                "timestamp": datetime.now().isoformat(),
                "indices": market_data,
                "market_status": "open" if datetime.now().hour < 16 else "closed"
            }
            
        except Exception as e:
            logger.error("Error fetching market overview", error=str(e))
            raise
    
    async def get_correlation_matrix(self, symbols: List[str]) -> Dict:
        """Calculate correlation matrix for given symbols"""
        try:
            # Get historical data for all symbols
            all_data = await self.get_multiple_stocks_data(symbols, "6mo")
            
            # Extract price data
            price_data = {}
            for symbol, data in all_data.items():
                if "error" not in data and "historical_data" in data:
                    prices = data["historical_data"]["prices"]
                    dates = data["historical_data"]["dates"]
                    price_data[symbol] = pd.Series(prices, index=dates)
            
            if len(price_data) < 2:
                raise ValueError("Need at least 2 symbols for correlation matrix")
            
            # Create DataFrame and calculate correlations
            df = pd.DataFrame(price_data)
            returns = df.pct_change().dropna()
            correlation_matrix = returns.corr()
            
            return {
                "symbols": symbols,
                "correlation_matrix": correlation_matrix.to_dict(),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error("Error calculating correlation matrix", error=str(e))
            raise
    
    async def get_esg_scores(self, symbols: List[str]) -> Dict[str, float]:
        """Get ESG scores for symbols (mock implementation)"""
        # In a real implementation, this would connect to an ESG data provider
        # For now, we'll generate mock scores
        esg_scores = {}
        for symbol in symbols:
            # Generate realistic ESG scores
            environmental = np.random.normal(0.7, 0.2)
            social = np.random.normal(0.6, 0.25)
            governance = np.random.normal(0.8, 0.15)
            
            # Weighted average
            esg_score = (environmental * 0.4 + social * 0.3 + governance * 0.3)
            esg_score = max(0.0, min(1.0, esg_score))  # Clamp between 0 and 1
            
            esg_scores[symbol] = float(esg_score)
        
        return esg_scores
    
    def get_popular_stocks(self) -> List[str]:
        """Get list of popular stocks for portfolio optimization"""
        return [
            "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "NFLX",
            "JPM", "JNJ", "V", "PG", "UNH", "HD", "MA", "PYPL", "BAC", "ADBE",
            "CRM", "ABT", "KO", "PEP", "TMO", "AVGO", "COST", "MRK", "WMT",
            "DIS", "ABBV", "VZ", "ACN", "LLY", "DHR", "NEE", "TXN", "HON"
        ]
    
    def clear_cache(self):
        """Clear the data cache"""
        self.cache.clear()
        logger.info("Market data cache cleared")

# Global market data service instance
market_data_service = MarketDataService() 
import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import structlog
from datetime import datetime, timedelta
import asyncio
import aiohttp
from app.core.config import settings

logger = structlog.get_logger()

class MarketDataService:
    def __init__(self):
        self.cache = {}
        self.cache_duration = timedelta(minutes=5)  # Cache for 5 minutes
        
    async def get_stock_data(self, symbol: str, period: str = "1y") -> Dict:
        """Get stock data using yfinance"""
        try:
            # Check cache first
            cache_key = f"{symbol}_{period}"
            if cache_key in self.cache:
                cached_data, timestamp = self.cache[cache_key]
                if datetime.now() - timestamp < self.cache_duration:
                    return cached_data
            
            # Fetch data from yfinance
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period)
            
            if hist.empty:
                raise ValueError(f"No data found for symbol {symbol}")
            
            # Calculate metrics
            current_price = hist['Close'].iloc[-1]
            prev_price = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
            change_24h = ((current_price - prev_price) / prev_price) * 100
            
            # Calculate volatility (30-day rolling)
            returns = hist['Close'].pct_change().dropna()
            volatility = returns.rolling(window=30).std().iloc[-1] * np.sqrt(252)  # Annualized
            
            # Calculate beta (if market data available)
            beta = self._calculate_beta(returns)
            
            # Get additional info
            info = ticker.info
            market_cap = info.get('marketCap', 0)
            volume_24h = info.get('volume', 0)
            
            data = {
                "symbol": symbol,
                "current_price": float(current_price),
                "change_24h": float(change_24h),
                "market_cap": float(market_cap) if market_cap else None,
                "volume_24h": float(volume_24h) if volume_24h else None,
                "volatility": float(volatility) if not np.isnan(volatility) else 0.0,
                "beta": float(beta) if not np.isnan(beta) else 1.0,
                "name": info.get('longName', symbol),
                "sector": info.get('sector', 'Unknown'),
                "industry": info.get('industry', 'Unknown'),
                "currency": info.get('currency', 'USD'),
                "timestamp": datetime.now().isoformat(),
                "historical_data": {
                    "dates": hist.index.strftime('%Y-%m-%d').tolist(),
                    "prices": hist['Close'].tolist(),
                    "volumes": hist['Volume'].tolist()
                }
            }
            
            # Cache the data
            self.cache[cache_key] = (data, datetime.now())
            
            logger.info("Fetched stock data", symbol=symbol, price=current_price)
            return data
            
        except Exception as e:
            logger.error("Error fetching stock data", symbol=symbol, error=str(e))
            raise Exception(f"Failed to fetch data for {symbol}: {str(e)}")
    
    async def get_multiple_stocks_data(self, symbols: List[str], period: str = "1y") -> Dict[str, Dict]:
        """Get data for multiple stocks concurrently"""
        tasks = [self.get_stock_data(symbol, period) for symbol in symbols]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        data = {}
        for symbol, result in zip(symbols, results):
            if isinstance(result, Exception):
                logger.error("Failed to fetch data for symbol", symbol=symbol, error=str(result))
                data[symbol] = {"error": str(result)}
            else:
                data[symbol] = result
        
        return data
    
    def _calculate_beta(self, returns: pd.Series) -> float:
        """Calculate beta relative to market (S&P 500)"""
        try:
            # Get S&P 500 data for comparison
            sp500 = yf.Ticker("^GSPC")
            sp500_hist = sp500.history(period="1y")
            sp500_returns = sp500_hist['Close'].pct_change().dropna()
            
            # Align the data
            aligned_data = pd.concat([returns, sp500_returns], axis=1).dropna()
            if len(aligned_data) < 30:  # Need at least 30 days
                return 1.0
            
            # Calculate beta
            covariance = np.cov(aligned_data.iloc[:, 0], aligned_data.iloc[:, 1])[0, 1]
            market_variance = np.var(aligned_data.iloc[:, 1])
            
            beta = covariance / market_variance if market_variance > 0 else 1.0
            return beta
            
        except Exception as e:
            logger.warning("Failed to calculate beta", error=str(e))
            return 1.0
    
    async def get_market_overview(self) -> Dict:
        """Get overall market overview"""
        try:
            # Get major indices
            indices = {
                "S&P 500": "^GSPC",
                "NASDAQ": "^IXIC", 
                "DOW": "^DJI",
                "VIX": "^VIX"
            }
            
            market_data = {}
            for name, symbol in indices.items():
                try:
                    data = await self.get_stock_data(symbol, "1d")
                    market_data[name] = {
                        "symbol": symbol,
                        "price": data["current_price"],
                        "change": data["change_24h"],
                        "name": name
                    }
                except Exception as e:
                    logger.warning(f"Failed to fetch {name}", error=str(e))
            
            return {
                "timestamp": datetime.now().isoformat(),
                "indices": market_data,
                "market_status": "open" if datetime.now().hour < 16 else "closed"
            }
            
        except Exception as e:
            logger.error("Error fetching market overview", error=str(e))
            raise
    
    async def get_correlation_matrix(self, symbols: List[str]) -> Dict:
        """Calculate correlation matrix for given symbols"""
        try:
            # Get historical data for all symbols
            all_data = await self.get_multiple_stocks_data(symbols, "6mo")
            
            # Extract price data
            price_data = {}
            for symbol, data in all_data.items():
                if "error" not in data and "historical_data" in data:
                    prices = data["historical_data"]["prices"]
                    dates = data["historical_data"]["dates"]
                    price_data[symbol] = pd.Series(prices, index=dates)
            
            if len(price_data) < 2:
                raise ValueError("Need at least 2 symbols for correlation matrix")
            
            # Create DataFrame and calculate correlations
            df = pd.DataFrame(price_data)
            returns = df.pct_change().dropna()
            correlation_matrix = returns.corr()
            
            return {
                "symbols": symbols,
                "correlation_matrix": correlation_matrix.to_dict(),
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error("Error calculating correlation matrix", error=str(e))
            raise
    
    async def get_esg_scores(self, symbols: List[str]) -> Dict[str, float]:
        """Get ESG scores for symbols (mock implementation)"""
        # In a real implementation, this would connect to an ESG data provider
        # For now, we'll generate mock scores
        esg_scores = {}
        for symbol in symbols:
            # Generate realistic ESG scores
            environmental = np.random.normal(0.7, 0.2)
            social = np.random.normal(0.6, 0.25)
            governance = np.random.normal(0.8, 0.15)
            
            # Weighted average
            esg_score = (environmental * 0.4 + social * 0.3 + governance * 0.3)
            esg_score = max(0.0, min(1.0, esg_score))  # Clamp between 0 and 1
            
            esg_scores[symbol] = float(esg_score)
        
        return esg_scores
    
    def get_popular_stocks(self) -> List[str]:
        """Get list of popular stocks for portfolio optimization"""
        return [
            "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "META", "NVDA", "NFLX",
            "JPM", "JNJ", "V", "PG", "UNH", "HD", "MA", "PYPL", "BAC", "ADBE",
            "CRM", "ABT", "KO", "PEP", "TMO", "AVGO", "COST", "MRK", "WMT",
            "DIS", "ABBV", "VZ", "ACN", "LLY", "DHR", "NEE", "TXN", "HON"
        ]
    
    def clear_cache(self):
        """Clear the data cache"""
        self.cache.clear()
        logger.info("Market data cache cleared")

# Global market data service instance
market_data_service = MarketDataService() 