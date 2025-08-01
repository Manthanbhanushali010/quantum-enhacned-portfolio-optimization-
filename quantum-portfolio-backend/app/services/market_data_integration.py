"""
Market Data Integration System

This module provides comprehensive market data integration capabilities including:
- Real-time data feeds from multiple sources
- Alternative data integration
- Data processing pipeline
- Caching and storage management
- API endpoints for data access
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass
from enum import Enum
import aiohttp
import pandas as pd
import numpy as np
from kafka import KafkaProducer, KafkaConsumer
from kafka.admin import KafkaAdminClient, NewTopic
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS
import redis
import yfinance as yf
from alpha_vantage.timeseries import TimeSeries
from alpha_vantage.techindicators import TechIndicators
from alpha_vantage.fundamentaldata import FundamentalData
import quandl
import tweepy
import praw
import requests
from textblob import TextBlob
import structlog
from app.core.config import settings
from app.db.redis_cache import RedisCacheManager

logger = structlog.get_logger()

class DataSource(Enum):
    """Enumeration of data sources"""
    BLOOMBERG = "bloomberg"
    ALPHA_VANTAGE = "alpha_vantage"
    YAHOO_FINANCE = "yahoo_finance"
    QUANDL = "quandl"
    FRED = "fred"
    TWITTER = "twitter"
    REDDIT = "reddit"
    NEWS = "news"
    SATELLITE = "satellite"

@dataclass
class MarketDataPoint:
    """Market data point structure"""
    symbol: str
    timestamp: datetime
    open_price: Optional[float] = None
    high_price: Optional[float] = None
    low_price: Optional[float] = None
    close_price: Optional[float] = None
    volume: Optional[int] = None
    adjusted_close: Optional[float] = None
    dividend_amount: Optional[float] = None
    split_ratio: Optional[float] = None
    source: str = ""
    data_quality_score: float = 1.0
    metadata: Dict[str, Any] = None

@dataclass
class AlternativeDataPoint:
    """Alternative data point structure"""
    symbol: str
    timestamp: datetime
    data_type: str  # sentiment, news, satellite, economic
    value: float
    confidence: float
    source: str
    metadata: Dict[str, Any] = None

class MarketDataIntegration:
    """
    Comprehensive market data integration system
    """
    
    def __init__(self):
        """Initialize market data integration system"""
        self.cache_manager = RedisCacheManager()
        
        # Initialize data source clients
        self._init_data_sources()
        
        # Initialize streaming infrastructure
        self._init_streaming_infrastructure()
        
        # Initialize storage
        self._init_storage()
        
        # Data quality monitoring
        self.data_quality_metrics = {}
        
        logger.info("Market data integration system initialized")
    
    def _init_data_sources(self):
        """Initialize data source clients"""
        # Alpha Vantage
        self.alpha_vantage_ts = TimeSeries(
            key=settings.ALPHA_VANTAGE_API_KEY,
            output_format='pandas'
        )
        self.alpha_vantage_ti = TechIndicators(
            key=settings.ALPHA_VANTAGE_API_KEY,
            output_format='pandas'
        )
        self.alpha_vantage_fd = FundamentalData(
            key=settings.ALPHA_VANTAGE_API_KEY,
            output_format='pandas'
        )
        
        # Quandl
        quandl.ApiConfig.api_key = settings.QUANDL_API_KEY
        
        # Twitter API
        self.twitter_auth = tweepy.OAuthHandler(
            settings.TWITTER_CONSUMER_KEY,
            settings.TWITTER_CONSUMER_SECRET
        )
        self.twitter_auth.set_access_token(
            settings.TWITTER_ACCESS_TOKEN,
            settings.TWITTER_ACCESS_TOKEN_SECRET
        )
        self.twitter_api = tweepy.API(self.twitter_auth)
        
        # Reddit API
        self.reddit = praw.Reddit(
            client_id=settings.REDDIT_CLIENT_ID,
            client_secret=settings.REDDIT_CLIENT_SECRET,
            user_agent=settings.REDDIT_USER_AGENT
        )
        
        logger.info("Data source clients initialized")
    
    def _init_streaming_infrastructure(self):
        """Initialize Kafka streaming infrastructure"""
        try:
            # Kafka producer for publishing market data
            self.kafka_producer = KafkaProducer(
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None
            )
            
            # Kafka consumer for processing market data
            self.kafka_consumer = KafkaConsumer(
                'market-data',
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                auto_offset_reset='latest',
                enable_auto_commit=True,
                group_id='market-data-processor'
            )
            
            # Create Kafka topics if they don't exist
            self._create_kafka_topics()
            
            logger.info("Kafka streaming infrastructure initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize Kafka: {e}")
            self.kafka_producer = None
            self.kafka_consumer = None
    
    def _create_kafka_topics(self):
        """Create Kafka topics for market data streaming"""
        try:
            admin_client = KafkaAdminClient(
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS
            )
            
            topics = [
                NewTopic(name='market-data', num_partitions=3, replication_factor=1),
                NewTopic(name='alternative-data', num_partitions=3, replication_factor=1),
                NewTopic(name='data-quality-alerts', num_partitions=1, replication_factor=1),
                NewTopic(name='market-events', num_partitions=2, replication_factor=1)
            ]
            
            admin_client.create_topics(topics, validate_only=False)
            logger.info("Kafka topics created successfully")
            
        except Exception as e:
            logger.warning(f"Failed to create Kafka topics: {e}")
    
    def _init_storage(self):
        """Initialize InfluxDB for time-series data storage"""
        try:
            self.influx_client = InfluxDBClient(
                url=settings.INFLUXDB_URL,
                token=settings.INFLUXDB_TOKEN,
                org=settings.INFLUXDB_ORG
            )
            
            self.write_api = self.influx_client.write_api(write_options=SYNCHRONOUS)
            self.query_api = self.influx_client.query_api()
            
            logger.info("InfluxDB storage initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize InfluxDB: {e}")
            self.influx_client = None
            self.write_api = None
            self.query_api = None

    # ============================================================================
    # REAL-TIME DATA FEEDS
    # ============================================================================
    
    async def get_yahoo_finance_data(self, symbol: str, period: str = "1d", interval: str = "1m") -> List[MarketDataPoint]:
        """Get real-time data from Yahoo Finance"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval)
            
            market_data_points = []
            for timestamp, row in data.iterrows():
                data_point = MarketDataPoint(
                    symbol=symbol,
                    timestamp=timestamp.to_pydatetime(),
                    open_price=row.get('Open'),
                    high_price=row.get('High'),
                    low_price=row.get('Low'),
                    close_price=row.get('Close'),
                    volume=row.get('Volume'),
                    adjusted_close=row.get('Adj Close'),
                    source=DataSource.YAHOO_FINANCE.value,
                    data_quality_score=self._calculate_data_quality(row)
                )
                market_data_points.append(data_point)
            
            # Cache the data
            await self._cache_market_data(symbol, market_data_points)
            
            # Publish to Kafka
            await self._publish_market_data(market_data_points)
            
            logger.info(f"Retrieved {len(market_data_points)} data points for {symbol} from Yahoo Finance")
            return market_data_points
            
        except Exception as e:
            logger.error(f"Error fetching Yahoo Finance data for {symbol}: {e}")
            return []
    
    async def get_alpha_vantage_data(self, symbol: str, function: str = "TIME_SERIES_INTRADAY") -> List[MarketDataPoint]:
        """Get data from Alpha Vantage"""
        try:
            if function == "TIME_SERIES_INTRADAY":
                data, meta_data = self.alpha_vantage_ts.get_intraday(symbol, interval='1min')
            elif function == "TIME_SERIES_DAILY":
                data, meta_data = self.alpha_vantage_ts.get_daily(symbol)
            elif function == "TIME_SERIES_WEEKLY":
                data, meta_data = self.alpha_vantage_ts.get_weekly(symbol)
            else:
                raise ValueError(f"Unsupported Alpha Vantage function: {function}")
            
            market_data_points = []
            for timestamp, row in data.iterrows():
                data_point = MarketDataPoint(
                    symbol=symbol,
                    timestamp=timestamp.to_pydatetime(),
                    open_price=row.get('1. open'),
                    high_price=row.get('2. high'),
                    low_price=row.get('3. low'),
                    close_price=row.get('4. close'),
                    volume=row.get('5. volume'),
                    source=DataSource.ALPHA_VANTAGE.value,
                    data_quality_score=self._calculate_data_quality(row)
                )
                market_data_points.append(data_point)
            
            # Cache and publish
            await self._cache_market_data(symbol, market_data_points)
            await self._publish_market_data(market_data_points)
            
            logger.info(f"Retrieved {len(market_data_points)} data points for {symbol} from Alpha Vantage")
            return market_data_points
            
        except Exception as e:
            logger.error(f"Error fetching Alpha Vantage data for {symbol}: {e}")
            return []
    
    async def get_quandl_data(self, dataset: str, start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """Get data from Quandl/Nasdaq Data Link"""
        try:
            data = quandl.get(dataset, start_date=start_date, end_date=end_date)
            
            # Convert to market data points
            market_data_points = []
            for timestamp, row in data.iterrows():
                data_point = MarketDataPoint(
                    symbol=dataset,
                    timestamp=timestamp.to_pydatetime(),
                    close_price=row.iloc[0] if len(row) > 0 else None,
                    source=DataSource.QUANDL.value,
                    metadata={'dataset': dataset, 'columns': list(row.index)}
                )
                market_data_points.append(data_point)
            
            await self._cache_market_data(dataset, market_data_points)
            await self._publish_market_data(market_data_points)
            
            logger.info(f"Retrieved {len(market_data_points)} data points for {dataset} from Quandl")
            return data
            
        except Exception as e:
            logger.error(f"Error fetching Quandl data for {dataset}: {e}")
            return pd.DataFrame()
    
    async def get_fred_data(self, series_id: str, start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """Get economic data from Federal Reserve Economic Data (FRED)"""
        try:
            url = f"https://api.stlouisfed.org/fred/series/observations"
            params = {
                'series_id': series_id,
                'api_key': settings.FRED_API_KEY,
                'file_type': 'json'
            }
            
            if start_date:
                params['observation_start'] = start_date
            if end_date:
                params['observation_end'] = end_date
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        # Convert to DataFrame
                        observations = data.get('observations', [])
                        df_data = []
                        for obs in observations:
                            df_data.append({
                                'date': obs.get('date'),
                                'value': float(obs.get('value')) if obs.get('value') != '.' else None
                            })
                        
                        df = pd.DataFrame(df_data)
                        df['date'] = pd.to_datetime(df['date'])
                        df.set_index('date', inplace=True)
                        
                        # Convert to market data points
                        market_data_points = []
                        for timestamp, row in df.iterrows():
                            data_point = MarketDataPoint(
                                symbol=series_id,
                                timestamp=timestamp.to_pydatetime(),
                                close_price=row.get('value'),
                                source=DataSource.FRED.value,
                                metadata={'series_id': series_id}
                            )
                            market_data_points.append(data_point)
                        
                        await self._cache_market_data(series_id, market_data_points)
                        await self._publish_market_data(market_data_points)
                        
                        logger.info(f"Retrieved {len(market_data_points)} data points for {series_id} from FRED")
                        return df
                    else:
                        logger.error(f"FRED API error: {response.status}")
                        return pd.DataFrame()
                        
        except Exception as e:
            logger.error(f"Error fetching FRED data for {series_id}: {e}")
            return pd.DataFrame()

    # ============================================================================
    # ALTERNATIVE DATA SOURCES
    # ============================================================================
    
    async def get_twitter_sentiment(self, symbol: str, count: int = 100) -> List[AlternativeDataPoint]:
        """Get Twitter sentiment data for a symbol"""
        try:
            # Search for tweets about the symbol
            query = f"${symbol} OR #{symbol} OR {symbol}"
            tweets = self.twitter_api.search_tweets(q=query, count=count, lang='en')
            
            sentiment_points = []
            for tweet in tweets:
                # Analyze sentiment
                analysis = TextBlob(tweet.text)
                sentiment_score = analysis.sentiment.polarity
                
                data_point = AlternativeDataPoint(
                    symbol=symbol,
                    timestamp=tweet.created_at,
                    data_type='sentiment',
                    value=sentiment_score,
                    confidence=abs(sentiment_score),
                    source=DataSource.TWITTER.value,
                    metadata={
                        'tweet_id': tweet.id,
                        'tweet_text': tweet.text,
                        'user_followers': tweet.user.followers_count,
                        'retweet_count': tweet.retweet_count,
                        'favorite_count': tweet.favorite_count
                    }
                )
                sentiment_points.append(data_point)
            
            # Calculate aggregate sentiment
            if sentiment_points:
                avg_sentiment = np.mean([p.value for p in sentiment_points])
                aggregate_point = AlternativeDataPoint(
                    symbol=symbol,
                    timestamp=datetime.now(),
                    data_type='aggregate_sentiment',
                    value=avg_sentiment,
                    confidence=len(sentiment_points) / 100,  # Confidence based on sample size
                    source=DataSource.TWITTER.value,
                    metadata={'sample_size': len(sentiment_points)}
                )
                sentiment_points.append(aggregate_point)
            
            # Cache and publish
            await self._cache_alternative_data(symbol, sentiment_points)
            await self._publish_alternative_data(sentiment_points)
            
            logger.info(f"Retrieved {len(sentiment_points)} sentiment points for {symbol} from Twitter")
            return sentiment_points
            
        except Exception as e:
            logger.error(f"Error fetching Twitter sentiment for {symbol}: {e}")
            return []
    
    async def get_reddit_sentiment(self, symbol: str, subreddits: List[str] = None) -> List[AlternativeDataPoint]:
        """Get Reddit sentiment data for a symbol"""
        try:
            if subreddits is None:
                subreddits = ['stocks', 'investing', 'wallstreetbets']
            
            sentiment_points = []
            
            for subreddit_name in subreddits:
                subreddit = self.reddit.subreddit(subreddit_name)
                
                # Search for posts about the symbol
                search_query = f"{symbol}"
                posts = subreddit.search(search_query, limit=50, sort='hot')
                
                for post in posts:
                    # Analyze post title sentiment
                    title_analysis = TextBlob(post.title)
                    title_sentiment = title_analysis.sentiment.polarity
                    
                    # Analyze post body sentiment
                    body_analysis = TextBlob(post.selftext)
                    body_sentiment = body_analysis.sentiment.polarity
                    
                    # Combined sentiment
                    combined_sentiment = (title_sentiment + body_sentiment) / 2
                    
                    data_point = AlternativeDataPoint(
                        symbol=symbol,
                        timestamp=datetime.fromtimestamp(post.created_utc),
                        data_type='reddit_sentiment',
                        value=combined_sentiment,
                        confidence=abs(combined_sentiment),
                        source=DataSource.REDDIT.value,
                        metadata={
                            'post_id': post.id,
                            'subreddit': subreddit_name,
                            'title': post.title,
                            'score': post.score,
                            'upvote_ratio': post.upvote_ratio,
                            'num_comments': post.num_comments
                        }
                    )
                    sentiment_points.append(data_point)
            
            # Calculate aggregate sentiment
            if sentiment_points:
                avg_sentiment = np.mean([p.value for p in sentiment_points])
                aggregate_point = AlternativeDataPoint(
                    symbol=symbol,
                    timestamp=datetime.now(),
                    data_type='aggregate_reddit_sentiment',
                    value=avg_sentiment,
                    confidence=len(sentiment_points) / 150,  # Confidence based on sample size
                    source=DataSource.REDDIT.value,
                    metadata={'sample_size': len(sentiment_points)}
                )
                sentiment_points.append(aggregate_point)
            
            # Cache and publish
            await self._cache_alternative_data(symbol, sentiment_points)
            await self._publish_alternative_data(sentiment_points)
            
            logger.info(f"Retrieved {len(sentiment_points)} sentiment points for {symbol} from Reddit")
            return sentiment_points
            
        except Exception as e:
            logger.error(f"Error fetching Reddit sentiment for {symbol}: {e}")
            return []
    
    async def get_news_sentiment(self, symbol: str, api_key: str = None) -> List[AlternativeDataPoint]:
        """Get news sentiment data for a symbol"""
        try:
            # Using NewsAPI for news sentiment
            if api_key is None:
                api_key = settings.NEWS_API_KEY
            
            url = "https://newsapi.org/v2/everything"
            params = {
                'q': symbol,
                'apiKey': api_key,
                'language': 'en',
                'sortBy': 'publishedAt',
                'pageSize': 100
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        articles = data.get('articles', [])
                        
                        sentiment_points = []
                        for article in articles:
                            # Analyze title and description sentiment
                            title_analysis = TextBlob(article.get('title', ''))
                            description_analysis = TextBlob(article.get('description', ''))
                            
                            title_sentiment = title_analysis.sentiment.polarity
                            description_sentiment = description_analysis.sentiment.polarity
                            
                            # Combined sentiment
                            combined_sentiment = (title_sentiment + description_sentiment) / 2
                            
                            data_point = AlternativeDataPoint(
                                symbol=symbol,
                                timestamp=datetime.fromisoformat(article.get('publishedAt', '').replace('Z', '+00:00')),
                                data_type='news_sentiment',
                                value=combined_sentiment,
                                confidence=abs(combined_sentiment),
                                source=DataSource.NEWS.value,
                                metadata={
                                    'title': article.get('title'),
                                    'description': article.get('description'),
                                    'source': article.get('source', {}).get('name'),
                                    'url': article.get('url')
                                }
                            )
                            sentiment_points.append(data_point)
                        
                        # Calculate aggregate sentiment
                        if sentiment_points:
                            avg_sentiment = np.mean([p.value for p in sentiment_points])
                            aggregate_point = AlternativeDataPoint(
                                symbol=symbol,
                                timestamp=datetime.now(),
                                data_type='aggregate_news_sentiment',
                                value=avg_sentiment,
                                confidence=len(sentiment_points) / 100,
                                source=DataSource.NEWS.value,
                                metadata={'sample_size': len(sentiment_points)}
                            )
                            sentiment_points.append(aggregate_point)
                        
                        # Cache and publish
                        await self._cache_alternative_data(symbol, sentiment_points)
                        await self._publish_alternative_data(sentiment_points)
                        
                        logger.info(f"Retrieved {len(sentiment_points)} sentiment points for {symbol} from News API")
                        return sentiment_points
                    else:
                        logger.error(f"News API error: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error fetching news sentiment for {symbol}: {e}")
            return []

    # ============================================================================
    # DATA PROCESSING PIPELINE
    # ============================================================================
    
    async def _publish_market_data(self, data_points: List[MarketDataPoint]):
        """Publish market data to Kafka"""
        if not self.kafka_producer:
            return
        
        try:
            for data_point in data_points:
                message = {
                    'symbol': data_point.symbol,
                    'timestamp': data_point.timestamp.isoformat(),
                    'open_price': data_point.open_price,
                    'high_price': data_point.high_price,
                    'low_price': data_point.low_price,
                    'close_price': data_point.close_price,
                    'volume': data_point.volume,
                    'adjusted_close': data_point.adjusted_close,
                    'source': data_point.source,
                    'data_quality_score': data_point.data_quality_score,
                    'metadata': data_point.metadata or {}
                }
                
                self.kafka_producer.send(
                    'market-data',
                    key=data_point.symbol.encode('utf-8'),
                    value=message
                )
            
            self.kafka_producer.flush()
            logger.debug(f"Published {len(data_points)} market data points to Kafka")
            
        except Exception as e:
            logger.error(f"Error publishing market data to Kafka: {e}")
    
    async def _publish_alternative_data(self, data_points: List[AlternativeDataPoint]):
        """Publish alternative data to Kafka"""
        if not self.kafka_producer:
            return
        
        try:
            for data_point in data_points:
                message = {
                    'symbol': data_point.symbol,
                    'timestamp': data_point.timestamp.isoformat(),
                    'data_type': data_point.data_type,
                    'value': data_point.value,
                    'confidence': data_point.confidence,
                    'source': data_point.source,
                    'metadata': data_point.metadata or {}
                }
                
                self.kafka_producer.send(
                    'alternative-data',
                    key=data_point.symbol.encode('utf-8'),
                    value=message
                )
            
            self.kafka_producer.flush()
            logger.debug(f"Published {len(data_points)} alternative data points to Kafka")
            
        except Exception as e:
            logger.error(f"Error publishing alternative data to Kafka: {e}")
    
    async def _cache_market_data(self, symbol: str, data_points: List[MarketDataPoint]):
        """Cache market data in Redis"""
        try:
            cache_key = f"market_data:{symbol}:{datetime.now().strftime('%Y%m%d')}"
            
            # Convert to serializable format
            cache_data = []
            for point in data_points:
                cache_data.append({
                    'symbol': point.symbol,
                    'timestamp': point.timestamp.isoformat(),
                    'open_price': point.open_price,
                    'high_price': point.high_price,
                    'low_price': point.low_price,
                    'close_price': point.close_price,
                    'volume': point.volume,
                    'adjusted_close': point.adjusted_close,
                    'source': point.source,
                    'data_quality_score': point.data_quality_score,
                    'metadata': point.metadata or {}
                })
            
            # Cache for 1 hour
            self.cache_manager.redis_client.setex(
                cache_key,
                3600,  # 1 hour TTL
                json.dumps(cache_data)
            )
            
            logger.debug(f"Cached {len(data_points)} market data points for {symbol}")
            
        except Exception as e:
            logger.error(f"Error caching market data for {symbol}: {e}")
    
    async def _cache_alternative_data(self, symbol: str, data_points: List[AlternativeDataPoint]):
        """Cache alternative data in Redis"""
        try:
            cache_key = f"alternative_data:{symbol}:{datetime.now().strftime('%Y%m%d')}"
            
            # Convert to serializable format
            cache_data = []
            for point in data_points:
                cache_data.append({
                    'symbol': point.symbol,
                    'timestamp': point.timestamp.isoformat(),
                    'data_type': point.data_type,
                    'value': point.value,
                    'confidence': point.confidence,
                    'source': point.source,
                    'metadata': point.metadata or {}
                })
            
            # Cache for 1 hour
            self.cache_manager.redis_client.setex(
                cache_key,
                3600,  # 1 hour TTL
                json.dumps(cache_data)
            )
            
            logger.debug(f"Cached {len(data_points)} alternative data points for {symbol}")
            
        except Exception as e:
            logger.error(f"Error caching alternative data for {symbol}: {e}")
    
    def _calculate_data_quality(self, data_row: pd.Series) -> float:
        """Calculate data quality score for a data point"""
        try:
            quality_score = 1.0
            
            # Check for missing values
            missing_count = data_row.isnull().sum()
            total_fields = len(data_row)
            if total_fields > 0:
                quality_score -= (missing_count / total_fields) * 0.3
            
            # Check for zero or negative prices
            price_fields = ['Open', 'High', 'Low', 'Close', 'Adj Close']
            for field in price_fields:
                if field in data_row and data_row[field] is not None:
                    if data_row[field] <= 0:
                        quality_score -= 0.2
            
            # Check for volume consistency
            if 'Volume' in data_row and data_row['Volume'] is not None:
                if data_row['Volume'] < 0:
                    quality_score -= 0.1
            
            # Ensure quality score is between 0 and 1
            return max(0.0, min(1.0, quality_score))
            
        except Exception as e:
            logger.error(f"Error calculating data quality: {e}")
            return 0.5
    
    async def store_in_influxdb(self, data_points: List[Union[MarketDataPoint, AlternativeDataPoint]]):
        """Store data points in InfluxDB"""
        if not self.write_api:
            return
        
        try:
            points = []
            
            for data_point in data_points:
                if isinstance(data_point, MarketDataPoint):
                    point = Point("market_data") \
                        .tag("symbol", data_point.symbol) \
                        .tag("source", data_point.source) \
                        .field("open_price", data_point.open_price) \
                        .field("high_price", data_point.high_price) \
                        .field("low_price", data_point.low_price) \
                        .field("close_price", data_point.close_price) \
                        .field("volume", data_point.volume) \
                        .field("adjusted_close", data_point.adjusted_close) \
                        .field("data_quality_score", data_point.data_quality_score) \
                        .time(data_point.timestamp)
                    
                    points.append(point)
                
                elif isinstance(data_point, AlternativeDataPoint):
                    point = Point("alternative_data") \
                        .tag("symbol", data_point.symbol) \
                        .tag("data_type", data_point.data_type) \
                        .tag("source", data_point.source) \
                        .field("value", data_point.value) \
                        .field("confidence", data_point.confidence) \
                        .time(data_point.timestamp)
                    
                    points.append(point)
            
            # Write to InfluxDB
            self.write_api.write(
                bucket=settings.INFLUXDB_BUCKET,
                org=settings.INFLUXDB_ORG,
                record=points
            )
            
            logger.info(f"Stored {len(points)} data points in InfluxDB")
            
        except Exception as e:
            logger.error(f"Error storing data in InfluxDB: {e}")
    
    async def process_market_data_stream(self):
        """Process incoming market data stream from Kafka"""
        if not self.kafka_consumer:
            return
        
        try:
            logger.info("Starting market data stream processing")
            
            for message in self.kafka_consumer:
                try:
                    data = message.value
                    
                    # Validate data
                    if self._validate_market_data(data):
                        # Process and store data
                        await self._process_market_data_message(data)
                    else:
                        logger.warning(f"Invalid market data received: {data}")
                        
                except Exception as e:
                    logger.error(f"Error processing market data message: {e}")
                    
        except Exception as e:
            logger.error(f"Error in market data stream processing: {e}")
    
    def _validate_market_data(self, data: Dict) -> bool:
        """Validate market data message"""
        required_fields = ['symbol', 'timestamp', 'close_price']
        
        for field in required_fields:
            if field not in data:
                return False
        
        # Check data types
        if not isinstance(data['symbol'], str):
            return False
        
        if not isinstance(data['close_price'], (int, float)) or data['close_price'] <= 0:
            return False
        
        return True
    
    async def _process_market_data_message(self, data: Dict):
        """Process individual market data message"""
        try:
            # Convert to MarketDataPoint
            data_point = MarketDataPoint(
                symbol=data['symbol'],
                timestamp=datetime.fromisoformat(data['timestamp']),
                open_price=data.get('open_price'),
                high_price=data.get('high_price'),
                low_price=data.get('low_price'),
                close_price=data['close_price'],
                volume=data.get('volume'),
                adjusted_close=data.get('adjusted_close'),
                source=data.get('source', 'unknown'),
                data_quality_score=data.get('data_quality_score', 1.0),
                metadata=data.get('metadata', {})
            )
            
            # Store in InfluxDB
            await self.store_in_influxdb([data_point])
            
            # Update data quality metrics
            self._update_data_quality_metrics(data_point)
            
        except Exception as e:
            logger.error(f"Error processing market data message: {e}")
    
    def _update_data_quality_metrics(self, data_point: MarketDataPoint):
        """Update data quality monitoring metrics"""
        try:
            symbol = data_point.symbol
            source = data_point.source
            
            if symbol not in self.data_quality_metrics:
                self.data_quality_metrics[symbol] = {}
            
            if source not in self.data_quality_metrics[symbol]:
                self.data_quality_metrics[symbol][source] = {
                    'total_points': 0,
                    'quality_scores': [],
                    'last_update': None
                }
            
            metrics = self.data_quality_metrics[symbol][source]
            metrics['total_points'] += 1
            metrics['quality_scores'].append(data_point.data_quality_score)
            metrics['last_update'] = datetime.now()
            
            # Keep only last 1000 scores for memory efficiency
            if len(metrics['quality_scores']) > 1000:
                metrics['quality_scores'] = metrics['quality_scores'][-1000:]
            
            # Alert if quality score is too low
            if data_point.data_quality_score < 0.5:
                self._send_quality_alert(symbol, source, data_point.data_quality_score)
                
        except Exception as e:
            logger.error(f"Error updating data quality metrics: {e}")
    
    def _send_quality_alert(self, symbol: str, source: str, quality_score: float):
        """Send data quality alert"""
        try:
            alert_message = {
                'type': 'data_quality_alert',
                'symbol': symbol,
                'source': source,
                'quality_score': quality_score,
                'timestamp': datetime.now().isoformat(),
                'severity': 'warning' if quality_score < 0.3 else 'info'
            }
            
            if self.kafka_producer:
                self.kafka_producer.send(
                    'data-quality-alerts',
                    key=symbol.encode('utf-8'),
                    value=alert_message
                )
                self.kafka_producer.flush()
            
            logger.warning(f"Data quality alert for {symbol} from {source}: {quality_score}")
            
        except Exception as e:
            logger.error(f"Error sending quality alert: {e}")

    # ============================================================================
    # API METHODS
    # ============================================================================
    
    async def get_historical_data(self, symbol: str, start_date: str, end_date: str, 
                                source: str = "yahoo_finance") -> List[MarketDataPoint]:
        """Get historical market data"""
        try:
            # Try cache first
            cache_key = f"historical_data:{symbol}:{start_date}:{end_date}:{source}"
            cached_data = self.cache_manager.redis_client.get(cache_key)
            
            if cached_data:
                data = json.loads(cached_data)
                return [MarketDataPoint(**point) for point in data]
            
            # Fetch from source
            if source == "yahoo_finance":
                data_points = await self.get_yahoo_finance_data(symbol, period="max")
            elif source == "alpha_vantage":
                data_points = await self.get_alpha_vantage_data(symbol, "TIME_SERIES_DAILY")
            else:
                raise ValueError(f"Unsupported source: {source}")
            
            # Filter by date range
            start_dt = datetime.fromisoformat(start_date)
            end_dt = datetime.fromisoformat(end_date)
            
            filtered_points = [
                point for point in data_points
                if start_dt <= point.timestamp <= end_dt
            ]
            
            # Cache the result
            cache_data = [point.__dict__ for point in filtered_points]
            self.cache_manager.redis_client.setex(
                cache_key,
                3600,  # 1 hour TTL
                json.dumps(cache_data)
            )
            
            return filtered_points
            
        except Exception as e:
            logger.error(f"Error getting historical data for {symbol}: {e}")
            return []
    
    async def get_real_time_data(self, symbol: str) -> Optional[MarketDataPoint]:
        """Get real-time market data"""
        try:
            # Try cache first
            cache_key = f"realtime_data:{symbol}"
            cached_data = self.cache_manager.redis_client.get(cache_key)
            
            if cached_data:
                data = json.loads(cached_data)
                return MarketDataPoint(**data)
            
            # Fetch real-time data
            data_points = await self.get_yahoo_finance_data(symbol, period="1d", interval="1m")
            
            if data_points:
                latest_point = data_points[-1]
                
                # Cache for 1 minute
                self.cache_manager.redis_client.setex(
                    cache_key,
                    60,  # 1 minute TTL
                    json.dumps(latest_point.__dict__)
                )
                
                return latest_point
            
            return None
            
        except Exception as e:
            logger.error(f"Error getting real-time data for {symbol}: {e}")
            return None
    
    async def get_sentiment_data(self, symbol: str, data_type: str = "all") -> List[AlternativeDataPoint]:
        """Get sentiment data for a symbol"""
        try:
            sentiment_points = []
            
            if data_type in ["all", "twitter"]:
                twitter_sentiment = await self.get_twitter_sentiment(symbol)
                sentiment_points.extend(twitter_sentiment)
            
            if data_type in ["all", "reddit"]:
                reddit_sentiment = await self.get_reddit_sentiment(symbol)
                sentiment_points.extend(reddit_sentiment)
            
            if data_type in ["all", "news"]:
                news_sentiment = await self.get_news_sentiment(symbol)
                sentiment_points.extend(news_sentiment)
            
            return sentiment_points
            
        except Exception as e:
            logger.error(f"Error getting sentiment data for {symbol}: {e}")
            return []
    
    def get_data_quality_metrics(self, symbol: str = None) -> Dict:
        """Get data quality metrics"""
        try:
            if symbol:
                return self.data_quality_metrics.get(symbol, {})
            else:
                return self.data_quality_metrics
        except Exception as e:
            logger.error(f"Error getting data quality metrics: {e}")
            return {}

# Global instance
market_data_integration = MarketDataIntegration() 