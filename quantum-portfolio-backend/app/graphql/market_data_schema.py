"""
GraphQL Schema for Market Data

Provides flexible GraphQL queries for market data access with advanced filtering and aggregation.
"""

import graphene
from graphene import relay
from graphene_sqlalchemy import SQLAlchemyObjectType
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import asyncio
from app.services.market_data_integration import (
    MarketDataIntegration, DataSource, DataType, MarketDataPoint, DataQualityMetrics
)

# Initialize market data integration
market_data = MarketDataIntegration()

class DataSourceEnum(graphene.Enum):
    """GraphQL enum for data sources"""
    BLOOMBERG = DataSource.BLOOMBERG
    ALPHA_VANTAGE = DataSource.ALPHA_VANTAGE
    YAHOO_FINANCE = DataSource.YAHOO_FINANCE
    QUANDL = DataSource.QUANDL
    FRED = DataSource.FRED
    TWITTER = DataSource.TWITTER
    REDDIT = DataSource.REDDIT
    NEWS_API = DataSource.NEWS_API
    SATELLITE = DataSource.SATELLITE
    ECONOMIC_INDICATORS = DataSource.ECONOMIC_INDICATORS

class DataTypeEnum(graphene.Enum):
    """GraphQL enum for data types"""
    PRICE = DataType.PRICE
    VOLUME = DataType.VOLUME
    TECHNICAL_INDICATORS = DataType.TECHNICAL_INDICATORS
    FUNDAMENTALS = DataType.FUNDAMENTALS
    SENTIMENT = DataType.SENTIMENT
    ECONOMIC_INDICATORS = DataType.ECONOMIC_INDICATORS
    ALTERNATIVE = DataType.ALTERNATIVE

class MarketDataPointType(graphene.ObjectType):
    """GraphQL type for market data points"""
    symbol = graphene.String(description="Stock symbol")
    timestamp = graphene.DateTime(description="Data timestamp")
    data_type = graphene.Field(DataTypeEnum, description="Type of data")
    source = graphene.Field(DataSourceEnum, description="Data source")
    value = graphene.Float(description="Data value")
    metadata = graphene.JSONString(description="Additional metadata")
    quality_score = graphene.Float(description="Data quality score")

class DataQualityMetricsType(graphene.ObjectType):
    """GraphQL type for data quality metrics"""
    completeness = graphene.Float(description="Data completeness score")
    accuracy = graphene.Float(description="Data accuracy score")
    timeliness = graphene.Float(description="Data timeliness score")
    consistency = graphene.Float(description="Data consistency score")
    overall_score = graphene.Float(description="Overall quality score")

class MarketDataConnection(relay.Connection):
    """GraphQL connection for market data"""
    class Meta:
        node = MarketDataPointType

class MarketDataQuery(graphene.ObjectType):
    """GraphQL queries for market data"""
    
    # Real-time price query
    real_time_price = graphene.Field(
        MarketDataPointType,
        symbol=graphene.String(required=True, description="Stock symbol"),
        source=graphene.Field(DataSourceEnum, description="Data source")
    )
    
    # Historical data query
    historical_data = graphene.Field(
        graphene.List(MarketDataPointType),
        symbol=graphene.String(required=True, description="Stock symbol"),
        start_date=graphene.DateTime(required=True, description="Start date"),
        end_date=graphene.DateTime(required=True, description="End date"),
        interval=graphene.String(description="Data interval"),
        source=graphene.Field(DataSourceEnum, description="Data source"),
        limit=graphene.Int(description="Maximum number of data points")
    )
    
    # Technical indicators query
    technical_indicators = graphene.Field(
        graphene.List(MarketDataPointType),
        symbol=graphene.String(required=True, description="Stock symbol"),
        indicator=graphene.String(required=True, description="Technical indicator"),
        period=graphene.Int(description="Period for calculation"),
        source=graphene.Field(DataSourceEnum, description="Data source"),
        limit=graphene.Int(description="Maximum number of data points")
    )
    
    # Fundamental data query
    fundamental_data = graphene.Field(
        MarketDataPointType,
        symbol=graphene.String(required=True, description="Stock symbol"),
        data_type=graphene.String(description="Fundamental data type"),
        source=graphene.Field(DataSourceEnum, description="Data source")
    )
    
    # Sentiment data query
    sentiment_data = graphene.Field(
        graphene.List(MarketDataPointType),
        symbol=graphene.String(required=True, description="Stock symbol"),
        source=graphene.Field(DataSourceEnum, description="Sentiment source"),
        limit=graphene.Int(description="Maximum number of sentiment points")
    )
    
    # Economic indicators query
    economic_indicators = graphene.Field(
        graphene.List(MarketDataPointType),
        indicator=graphene.String(required=True, description="Economic indicator"),
        start_date=graphene.DateTime(description="Start date"),
        end_date=graphene.DateTime(description="End date"),
        limit=graphene.Int(description="Maximum number of data points")
    )
    
    # Alternative data query
    alternative_data = graphene.Field(
        graphene.List(MarketDataPointType),
        symbol=graphene.String(required=True, description="Stock symbol"),
        data_type=graphene.String(required=True, description="Alternative data type"),
        limit=graphene.Int(description="Maximum number of data points")
    )
    
    # Bulk prices query
    bulk_prices = graphene.Field(
        graphene.List(MarketDataPointType),
        symbols=graphene.List(graphene.String, required=True, description="List of stock symbols"),
        source=graphene.Field(DataSourceEnum, description="Data source")
    )
    
    # Data quality query
    data_quality = graphene.Field(
        DataQualityMetricsType,
        symbol=graphene.String(required=True, description="Stock symbol"),
        data_type=graphene.Field(DataTypeEnum, description="Data type"),
        source=graphene.Field(DataSourceEnum, description="Data source")
    )
    
    # Search symbols query
    search_symbols = graphene.Field(
        graphene.List(graphene.String),
        query=graphene.String(required=True, description="Search query"),
        limit=graphene.Int(description="Maximum number of results")
    )
    
    # Available indicators query
    available_indicators = graphene.Field(
        graphene.List(graphene.String),
        description="List of available technical indicators"
    )
    
    # Available economic indicators query
    available_economic_indicators = graphene.Field(
        graphene.List(graphene.String),
        description="List of available economic indicators"
    )
    
    # Resolvers
    async def resolve_real_time_price(self, info, symbol, source=DataSource.YAHOO_FINANCE):
        """Resolve real-time price query"""
        try:
            data_point = await market_data.get_real_time_price(symbol, source)
            return MarketDataPointType(
                symbol=data_point.symbol,
                timestamp=data_point.timestamp,
                data_type=data_point.data_type,
                source=data_point.source,
                value=data_point.value,
                metadata=data_point.metadata,
                quality_score=data_point.quality_score
            )
        except Exception as e:
            raise Exception(f"Failed to fetch real-time price: {str(e)}")
    
    async def resolve_historical_data(self, info, symbol, start_date, end_date, 
                                    interval="1d", source=DataSource.YAHOO_FINANCE, limit=None):
        """Resolve historical data query"""
        try:
            data_points = await market_data.get_historical_data(symbol, start_date, end_date, interval, source)
            
            if limit:
                data_points = data_points[:limit]
            
            return [
                MarketDataPointType(
                    symbol=point.symbol,
                    timestamp=point.timestamp,
                    data_type=point.data_type,
                    source=point.source,
                    value=point.value,
                    metadata=point.metadata,
                    quality_score=point.quality_score
                )
                for point in data_points
            ]
        except Exception as e:
            raise Exception(f"Failed to fetch historical data: {str(e)}")
    
    async def resolve_technical_indicators(self, info, symbol, indicator, period=14, 
                                         source=DataSource.ALPHA_VANTAGE, limit=None):
        """Resolve technical indicators query"""
        try:
            data_points = await market_data.get_technical_indicators(symbol, indicator, period, source)
            
            if limit:
                data_points = data_points[:limit]
            
            return [
                MarketDataPointType(
                    symbol=point.symbol,
                    timestamp=point.timestamp,
                    data_type=point.data_type,
                    source=point.source,
                    value=point.value,
                    metadata=point.metadata,
                    quality_score=point.quality_score
                )
                for point in data_points
            ]
        except Exception as e:
            raise Exception(f"Failed to fetch technical indicators: {str(e)}")
    
    async def resolve_fundamental_data(self, info, symbol, data_type="overview", 
                                     source=DataSource.ALPHA_VANTAGE):
        """Resolve fundamental data query"""
        try:
            data_point = await market_data.get_fundamental_data(symbol, data_type, source)
            return MarketDataPointType(
                symbol=data_point.symbol,
                timestamp=data_point.timestamp,
                data_type=data_point.data_type,
                source=data_point.source,
                value=data_point.value,
                metadata=data_point.metadata,
                quality_score=data_point.quality_score
            )
        except Exception as e:
            raise Exception(f"Failed to fetch fundamental data: {str(e)}")
    
    async def resolve_sentiment_data(self, info, symbol, source=DataSource.TWITTER, limit=100):
        """Resolve sentiment data query"""
        try:
            data_points = await market_data.get_sentiment_data(symbol, source)
            
            if limit:
                data_points = data_points[:limit]
            
            return [
                MarketDataPointType(
                    symbol=point.symbol,
                    timestamp=point.timestamp,
                    data_type=point.data_type,
                    source=point.source,
                    value=point.value,
                    metadata=point.metadata,
                    quality_score=point.quality_score
                )
                for point in data_points
            ]
        except Exception as e:
            raise Exception(f"Failed to fetch sentiment data: {str(e)}")
    
    async def resolve_economic_indicators(self, info, indicator, start_date=None, 
                                        end_date=None, limit=None):
        """Resolve economic indicators query"""
        try:
            data_points = await market_data.get_economic_indicators(indicator, start_date, end_date)
            
            if limit:
                data_points = data_points[:limit]
            
            return [
                MarketDataPointType(
                    symbol=point.symbol,
                    timestamp=point.timestamp,
                    data_type=point.data_type,
                    source=point.source,
                    value=point.value,
                    metadata=point.metadata,
                    quality_score=point.quality_score
                )
                for point in data_points
            ]
        except Exception as e:
            raise Exception(f"Failed to fetch economic indicators: {str(e)}")
    
    async def resolve_alternative_data(self, info, symbol, data_type, limit=None):
        """Resolve alternative data query"""
        try:
            data_points = await market_data.get_alternative_data(symbol, data_type)
            
            if limit:
                data_points = data_points[:limit]
            
            return [
                MarketDataPointType(
                    symbol=point.symbol,
                    timestamp=point.timestamp,
                    data_type=point.data_type,
                    source=point.source,
                    value=point.value,
                    metadata=point.metadata,
                    quality_score=point.quality_score
                )
                for point in data_points
            ]
        except Exception as e:
            raise Exception(f"Failed to fetch alternative data: {str(e)}")
    
    async def resolve_bulk_prices(self, info, symbols, source=DataSource.YAHOO_FINANCE):
        """Resolve bulk prices query"""
        try:
            if len(symbols) > 50:
                raise Exception("Maximum 50 symbols allowed per request")
            
            data_points = []
            for symbol in symbols:
                try:
                    data_point = await market_data.get_real_time_price(symbol, source)
                    data_points.append(data_point)
                except Exception as e:
                    # Continue with other symbols if one fails
                    continue
            
            return [
                MarketDataPointType(
                    symbol=point.symbol,
                    timestamp=point.timestamp,
                    data_type=point.data_type,
                    source=point.source,
                    value=point.value,
                    metadata=point.metadata,
                    quality_score=point.quality_score
                )
                for point in data_points
            ]
        except Exception as e:
            raise Exception(f"Failed to fetch bulk prices: {str(e)}")
    
    async def resolve_data_quality(self, info, symbol, data_type=DataType.PRICE, 
                                 source=DataSource.YAHOO_FINANCE):
        """Resolve data quality query"""
        try:
            # Fetch recent data to assess quality
            end_date = datetime.now()
            start_date = end_date - timedelta(days=30)
            
            data_points = await market_data.get_historical_data(symbol, start_date, end_date, "1d", source)
            quality_metrics = market_data.assess_data_quality(data_points)
            
            return DataQualityMetricsType(
                completeness=quality_metrics.completeness,
                accuracy=quality_metrics.accuracy,
                timeliness=quality_metrics.timeliness,
                consistency=quality_metrics.consistency,
                overall_score=quality_metrics.overall_score
            )
        except Exception as e:
            raise Exception(f"Failed to assess data quality: {str(e)}")
    
    def resolve_search_symbols(self, info, query, limit=20):
        """Resolve symbol search query"""
        try:
            # This would integrate with a symbol search service
            # For now, return a mock result
            return [f"{query}_SYMBOL_{i}" for i in range(min(limit, 5))]
        except Exception as e:
            raise Exception(f"Failed to search symbols: {str(e)}")
    
    def resolve_available_indicators(self, info):
        """Resolve available technical indicators query"""
        return ["SMA", "EMA", "RSI", "MACD", "BB", "ATR", "STOCH", "CCI"]
    
    def resolve_available_economic_indicators(self, info):
        """Resolve available economic indicators query"""
        return [
            "GDP", "UNRATE", "CPIAUCSL", "FEDFUNDS", "DGS10", "DGS2",
            "PAYEMS", "INDPRO", "RSAFS", "HOUST", "UMCSENT"
        ]

class MarketDataSubscription(graphene.ObjectType):
    """GraphQL subscriptions for real-time market data"""
    
    # Real-time price subscription
    price_updates = graphene.Field(
        MarketDataPointType,
        symbol=graphene.String(required=True, description="Stock symbol"),
        source=graphene.Field(DataSourceEnum, description="Data source")
    )
    
    # Bulk price updates subscription
    bulk_price_updates = graphene.Field(
        graphene.List(MarketDataPointType),
        symbols=graphene.List(graphene.String, required=True, description="List of stock symbols"),
        source=graphene.Field(DataSourceEnum, description="Data source")
    )
    
    # Sentiment updates subscription
    sentiment_updates = graphene.Field(
        graphene.List(MarketDataPointType),
        symbol=graphene.String(required=True, description="Stock symbol"),
        source=graphene.Field(DataSourceEnum, description="Sentiment source")
    )
    
    # Resolvers for subscriptions
    async def resolve_price_updates(self, info, symbol, source=DataSource.YAHOO_FINANCE):
        """Resolve real-time price subscription"""
        while True:
            try:
                data_point = await market_data.get_real_time_price(symbol, source)
                yield MarketDataPointType(
                    symbol=data_point.symbol,
                    timestamp=data_point.timestamp,
                    data_type=data_point.data_type,
                    source=data_point.source,
                    value=data_point.value,
                    metadata=data_point.metadata,
                    quality_score=data_point.quality_score
                )
                await asyncio.sleep(30)  # Update every 30 seconds
            except Exception as e:
                yield None
                await asyncio.sleep(60)  # Wait longer on error
    
    async def resolve_bulk_price_updates(self, info, symbols, source=DataSource.YAHOO_FINANCE):
        """Resolve bulk price updates subscription"""
        while True:
            try:
                if len(symbols) > 20:
                    yield []
                    continue
                
                data_points = []
                for symbol in symbols:
                    try:
                        data_point = await market_data.get_real_time_price(symbol, source)
                        data_points.append(data_point)
                    except Exception:
                        continue
                
                yield [
                    MarketDataPointType(
                        symbol=point.symbol,
                        timestamp=point.timestamp,
                        data_type=point.data_type,
                        source=point.source,
                        value=point.value,
                        metadata=point.metadata,
                        quality_score=point.quality_score
                    )
                    for point in data_points
                ]
                await asyncio.sleep(60)  # Update every minute
            except Exception as e:
                yield []
                await asyncio.sleep(120)  # Wait longer on error
    
    async def resolve_sentiment_updates(self, info, symbol, source=DataSource.TWITTER):
        """Resolve sentiment updates subscription"""
        while True:
            try:
                data_points = await market_data.get_sentiment_data(symbol, source)
                
                yield [
                    MarketDataPointType(
                        symbol=point.symbol,
                        timestamp=point.timestamp,
                        data_type=point.data_type,
                        source=point.source,
                        value=point.value,
                        metadata=point.metadata,
                        quality_score=point.quality_score
                    )
                    for point in data_points[:10]  # Limit to 10 most recent
                ]
                await asyncio.sleep(300)  # Update every 5 minutes
            except Exception as e:
                yield []
                await asyncio.sleep(600)  # Wait longer on error

# Create GraphQL schema
schema = graphene.Schema(
    query=MarketDataQuery,
    subscription=MarketDataSubscription,
    types=[MarketDataPointType, DataQualityMetricsType]
) 