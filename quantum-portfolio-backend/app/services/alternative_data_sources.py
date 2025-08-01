"""
Alternative Data Sources

This module provides comprehensive alternative data integration including:
- Social media sentiment analysis
- News sentiment analysis
- Satellite imagery for commodities
- Economic indicators and central bank data
- Machine learning models for data processing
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
import tweepy
import praw
import requests
from textblob import TextBlob
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
import yfinance as yf
from alpha_vantage.timeseries import TimeSeries
import quandl
import structlog
from app.core.config import settings
from app.db.redis_cache import RedisCacheManager

logger = structlog.get_logger()

class AlternativeDataType(Enum):
    """Types of alternative data"""
    SOCIAL_MEDIA_SENTIMENT = "social_media_sentiment"
    NEWS_SENTIMENT = "news_sentiment"
    SATELLITE_IMAGERY = "satellite_imagery"
    ECONOMIC_INDICATORS = "economic_indicators"
    CENTRAL_BANK_DATA = "central_bank_data"
    WEATHER_DATA = "weather_data"
    SUPPLY_CHAIN_DATA = "supply_chain_data"
    ESG_DATA = "esg_data"

@dataclass
class AlternativeDataPoint:
    """Alternative data point structure"""
    symbol: str
    timestamp: datetime
    data_type: AlternativeDataType
    value: float
    confidence: float
    source: str
    metadata: Dict[str, Any]
    sentiment_score: Optional[float] = None
    sentiment_class: Optional[str] = None

class AlternativeDataSources:
    """
    Comprehensive alternative data sources integration
    """
    
    def __init__(self):
        """Initialize alternative data sources"""
        self.cache_manager = RedisCacheManager()
        
        # Initialize NLTK for sentiment analysis
        self._init_nltk()
        
        # Initialize sentiment analyzer
        self.sentiment_analyzer = SentimentIntensityAnalyzer()
        
        # Initialize API clients
        self._init_api_clients()
        
        # Data processing models
        self._init_ml_models()
        
        logger.info("Alternative data sources initialized")
    
    def _init_nltk(self):
        """Initialize NLTK components"""
        try:
            # Download required NLTK data
            nltk.download('vader_lexicon', quiet=True)
            nltk.download('punkt', quiet=True)
            nltk.download('stopwords', quiet=True)
            logger.info("NLTK components initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize NLTK: {e}")
    
    def _init_api_clients(self):
        """Initialize API clients for various data sources"""
        try:
            # Twitter API
            self.twitter_auth = tweepy.OAuthHandler(
                settings.TWITTER_CONSUMER_KEY,
                settings.TWITTER_CONSUMER_SECRET
            )
            self.twitter_auth.set_access_token(
                settings.TWITTER_ACCESS_TOKEN,
                settings.TWITTER_ACCESS_TOKEN_SECRET
            )
            self.twitter_api = tweepy.API(self.twitter_auth, wait_on_rate_limit=True)
            
            # Reddit API
            self.reddit = praw.Reddit(
                client_id=settings.REDDIT_CLIENT_ID,
                client_secret=settings.REDDIT_CLIENT_SECRET,
                user_agent=settings.REDDIT_USER_AGENT
            )
            
            # Alpha Vantage
            self.alpha_vantage = TimeSeries(
                key=settings.ALPHA_VANTAGE_API_KEY,
                output_format='pandas'
            )
            
            # Quandl
            quandl.ApiConfig.api_key = settings.QUANDL_API_KEY
            
            logger.info("API clients initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize API clients: {e}")
    
    def _init_ml_models(self):
        """Initialize machine learning models for data processing"""
        try:
            # Sentiment analysis models
            self.sentiment_models = {
                'vader': self.sentiment_analyzer,
                'textblob': TextBlob
            }
            
            # Text preprocessing
            self.stop_words = set(nltk.corpus.stopwords.words('english'))
            
            logger.info("ML models initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize ML models: {e}")

    # ============================================================================
    # SOCIAL MEDIA SENTIMENT ANALYSIS
    # ============================================================================
    
    async def get_twitter_sentiment(self, symbol: str, count: int = 100, 
                                  include_retweets: bool = False) -> List[AlternativeDataPoint]:
        """Get Twitter sentiment data for a symbol"""
        try:
            # Search for tweets about the symbol
            query = f"${symbol} OR #{symbol} OR {symbol}"
            tweets = self.twitter_api.search_tweets(
                q=query, 
                count=count, 
                lang='en',
                include_rts=include_retweets
            )
            
            sentiment_points = []
            
            for tweet in tweets:
                # Skip retweets if not included
                if not include_retweets and hasattr(tweet, 'retweeted_status'):
                    continue
                
                # Analyze sentiment using multiple models
                sentiment_scores = self._analyze_sentiment_multi_model(tweet.text)
                
                # Calculate weighted sentiment score
                weighted_score = (
                    sentiment_scores['vader'] * 0.4 +
                    sentiment_scores['textblob'] * 0.3 +
                    sentiment_scores['custom'] * 0.3
                )
                
                # Calculate confidence based on tweet engagement
                engagement_score = (
                    tweet.favorite_count + tweet.retweet_count * 2
                ) / max(1, tweet.user.followers_count)
                confidence = min(1.0, engagement_score * 10)
                
                data_point = AlternativeDataPoint(
                    symbol=symbol,
                    timestamp=tweet.created_at,
                    data_type=AlternativeDataType.SOCIAL_MEDIA_SENTIMENT,
                    value=weighted_score,
                    confidence=confidence,
                    source="twitter",
                    metadata={
                        'tweet_id': tweet.id,
                        'tweet_text': tweet.text,
                        'user_followers': tweet.user.followers_count,
                        'retweet_count': tweet.retweet_count,
                        'favorite_count': tweet.favorite_count,
                        'is_retweet': hasattr(tweet, 'retweeted_status'),
                        'sentiment_scores': sentiment_scores
                    },
                    sentiment_score=weighted_score,
                    sentiment_class=self._classify_sentiment(weighted_score)
                )
                
                sentiment_points.append(data_point)
            
            # Calculate aggregate sentiment
            if sentiment_points:
                aggregate_point = self._calculate_aggregate_sentiment(
                    sentiment_points, symbol, "twitter_aggregate"
                )
                sentiment_points.append(aggregate_point)
            
            # Cache the data
            await self._cache_alternative_data(symbol, sentiment_points)
            
            logger.info(f"Retrieved {len(sentiment_points)} Twitter sentiment points for {symbol}")
            return sentiment_points
            
        except Exception as e:
            logger.error(f"Error fetching Twitter sentiment for {symbol}: {e}")
            return []
    
    async def get_reddit_sentiment(self, symbol: str, subreddits: List[str] = None, 
                                 limit_per_subreddit: int = 50) -> List[AlternativeDataPoint]:
        """Get Reddit sentiment data for a symbol"""
        try:
            if subreddits is None:
                subreddits = ['stocks', 'investing', 'wallstreetbets', 'StockMarket']
            
            sentiment_points = []
            
            for subreddit_name in subreddits:
                try:
                    subreddit = self.reddit.subreddit(subreddit_name)
                    
                    # Search for posts about the symbol
                    search_query = f"{symbol}"
                    posts = subreddit.search(
                        search_query, 
                        limit=limit_per_subreddit, 
                        sort='hot',
                        time_filter='week'
                    )
                    
                    for post in posts:
                        # Analyze post title and body sentiment
                        title_sentiment = self._analyze_sentiment_multi_model(post.title)
                        body_sentiment = self._analyze_sentiment_multi_model(post.selftext)
                        
                        # Combine sentiment scores
                        combined_sentiment = {
                            'vader': (title_sentiment['vader'] + body_sentiment['vader']) / 2,
                            'textblob': (title_sentiment['textblob'] + body_sentiment['textblob']) / 2,
                            'custom': (title_sentiment['custom'] + body_sentiment['custom']) / 2
                        }
                        
                        weighted_score = (
                            combined_sentiment['vader'] * 0.4 +
                            combined_sentiment['textblob'] * 0.3 +
                            combined_sentiment['custom'] * 0.3
                        )
                        
                        # Calculate confidence based on post engagement
                        engagement_score = (
                            post.score + post.num_comments * 0.5
                        ) / max(1, post.upvote_ratio)
                        confidence = min(1.0, engagement_score * 0.1)
                        
                        data_point = AlternativeDataPoint(
                            symbol=symbol,
                            timestamp=datetime.fromtimestamp(post.created_utc),
                            data_type=AlternativeDataType.SOCIAL_MEDIA_SENTIMENT,
                            value=weighted_score,
                            confidence=confidence,
                            source="reddit",
                            metadata={
                                'post_id': post.id,
                                'subreddit': subreddit_name,
                                'title': post.title,
                                'body_length': len(post.selftext),
                                'score': post.score,
                                'upvote_ratio': post.upvote_ratio,
                                'num_comments': post.num_comments,
                                'sentiment_scores': combined_sentiment
                            },
                            sentiment_score=weighted_score,
                            sentiment_class=self._classify_sentiment(weighted_score)
                        )
                        
                        sentiment_points.append(data_point)
                        
                except Exception as e:
                    logger.warning(f"Error processing subreddit {subreddit_name}: {e}")
                    continue
            
            # Calculate aggregate sentiment
            if sentiment_points:
                aggregate_point = self._calculate_aggregate_sentiment(
                    sentiment_points, symbol, "reddit_aggregate"
                )
                sentiment_points.append(aggregate_point)
            
            # Cache the data
            await self._cache_alternative_data(symbol, sentiment_points)
            
            logger.info(f"Retrieved {len(sentiment_points)} Reddit sentiment points for {symbol}")
            return sentiment_points
            
        except Exception as e:
            logger.error(f"Error fetching Reddit sentiment for {symbol}: {e}")
            return []

    # ============================================================================
    # NEWS SENTIMENT ANALYSIS
    # ============================================================================
    
    async def get_news_sentiment(self, symbol: str, days_back: int = 7) -> List[AlternativeDataPoint]:
        """Get news sentiment data for a symbol"""
        try:
            # Using NewsAPI for news sentiment
            url = "https://newsapi.org/v2/everything"
            params = {
                'q': symbol,
                'apiKey': settings.NEWS_API_KEY,
                'language': 'en',
                'sortBy': 'publishedAt',
                'pageSize': 100,
                'from': (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d'),
                'to': datetime.now().strftime('%Y-%m-%d')
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        articles = data.get('articles', [])
                        
                        sentiment_points = []
                        
                        for article in articles:
                            # Analyze title and description sentiment
                            title_sentiment = self._analyze_sentiment_multi_model(article.get('title', ''))
                            description_sentiment = self._analyze_sentiment_multi_model(article.get('description', ''))
                            
                            # Combine sentiment scores
                            combined_sentiment = {
                                'vader': (title_sentiment['vader'] + description_sentiment['vader']) / 2,
                                'textblob': (title_sentiment['textblob'] + description_sentiment['textblob']) / 2,
                                'custom': (title_sentiment['custom'] + description_sentiment['custom']) / 2
                            }
                            
                            weighted_score = (
                                combined_sentiment['vader'] * 0.4 +
                                combined_sentiment['textblob'] * 0.3 +
                                combined_sentiment['custom'] * 0.3
                            )
                            
                            # Calculate confidence based on source reliability
                            source_reliability = self._get_source_reliability(article.get('source', {}).get('name', ''))
                            confidence = source_reliability * 0.8 + 0.2  # Base confidence of 0.2
                            
                            data_point = AlternativeDataPoint(
                                symbol=symbol,
                                timestamp=datetime.fromisoformat(article.get('publishedAt', '').replace('Z', '+00:00')),
                                data_type=AlternativeDataType.NEWS_SENTIMENT,
                                value=weighted_score,
                                confidence=confidence,
                                source="news_api",
                                metadata={
                                    'title': article.get('title'),
                                    'description': article.get('description'),
                                    'source_name': article.get('source', {}).get('name'),
                                    'url': article.get('url'),
                                    'url_to_image': article.get('urlToImage'),
                                    'sentiment_scores': combined_sentiment,
                                    'source_reliability': source_reliability
                                },
                                sentiment_score=weighted_score,
                                sentiment_class=self._classify_sentiment(weighted_score)
                            )
                            
                            sentiment_points.append(data_point)
                        
                        # Calculate aggregate sentiment
                        if sentiment_points:
                            aggregate_point = self._calculate_aggregate_sentiment(
                                sentiment_points, symbol, "news_aggregate"
                            )
                            sentiment_points.append(aggregate_point)
                        
                        # Cache the data
                        await self._cache_alternative_data(symbol, sentiment_points)
                        
                        logger.info(f"Retrieved {len(sentiment_points)} news sentiment points for {symbol}")
                        return sentiment_points
                    else:
                        logger.error(f"News API error: {response.status}")
                        return []
                        
        except Exception as e:
            logger.error(f"Error fetching news sentiment for {symbol}: {e}")
            return []

    # ============================================================================
    # ECONOMIC INDICATORS AND CENTRAL BANK DATA
    # ============================================================================
    
    async def get_economic_indicators(self, indicators: List[str] = None) -> List[AlternativeDataPoint]:
        """Get economic indicators data"""
        try:
            if indicators is None:
                indicators = [
                    'GDP', 'UNRATE', 'CPIAUCSL', 'FEDFUNDS', 'DGS10', 'DGS2',
                    'VIXCLS', 'DEXUSEU', 'DEXCHUS', 'DCOILWTICO'
                ]
            
            data_points = []
            
            for indicator in indicators:
                try:
                    # Get data from FRED
                    fred_data = await self._get_fred_data(indicator)
                    
                    if fred_data is not None and not fred_data.empty:
                        # Get latest value
                        latest_value = fred_data.iloc[-1]['value']
                        latest_date = fred_data.index[-1]
                        
                        # Calculate change from previous period
                        if len(fred_data) > 1:
                            previous_value = fred_data.iloc[-2]['value']
                            change_percent = ((latest_value - previous_value) / previous_value) * 100
                        else:
                            change_percent = 0.0
                        
                        data_point = AlternativeDataPoint(
                            symbol=indicator,
                            timestamp=latest_date.to_pydatetime(),
                            data_type=AlternativeDataType.ECONOMIC_INDICATORS,
                            value=latest_value,
                            confidence=0.95,  # High confidence for official data
                            source="fred",
                            metadata={
                                'indicator_name': indicator,
                                'change_percent': change_percent,
                                'data_points': len(fred_data),
                                'description': self._get_indicator_description(indicator)
                            }
                        )
                        
                        data_points.append(data_point)
                        
                except Exception as e:
                    logger.warning(f"Error fetching indicator {indicator}: {e}")
                    continue
            
            # Cache the data
            for point in data_points:
                await self._cache_alternative_data(point.symbol, [point])
            
            logger.info(f"Retrieved {len(data_points)} economic indicator points")
            return data_points
            
        except Exception as e:
            logger.error(f"Error fetching economic indicators: {e}")
            return []
    
    async def get_central_bank_data(self, symbols: List[str] = None) -> List[AlternativeDataPoint]:
        """Get central bank data"""
        try:
            if symbols is None:
                symbols = ['FEDFUNDS', 'DFF', 'DGS10', 'DGS2', 'DGS30']
            
            data_points = []
            
            for symbol in symbols:
                try:
                    # Get data from FRED
                    fred_data = await self._get_fred_data(symbol)
                    
                    if fred_data is not None and not fred_data.empty:
                        latest_value = fred_data.iloc[-1]['value']
                        latest_date = fred_data.index[-1]
                        
                        data_point = AlternativeDataPoint(
                            symbol=symbol,
                            timestamp=latest_date.to_pydatetime(),
                            data_type=AlternativeDataType.CENTRAL_BANK_DATA,
                            value=latest_value,
                            confidence=0.98,  # Very high confidence for central bank data
                            source="fred_central_bank",
                            metadata={
                                'central_bank': self._get_central_bank_name(symbol),
                                'data_frequency': 'daily',
                                'last_update': latest_date.isoformat()
                            }
                        )
                        
                        data_points.append(data_point)
                        
                except Exception as e:
                    logger.warning(f"Error fetching central bank data for {symbol}: {e}")
                    continue
            
            # Cache the data
            for point in data_points:
                await self._cache_alternative_data(point.symbol, [point])
            
            logger.info(f"Retrieved {len(data_points)} central bank data points")
            return data_points
            
        except Exception as e:
            logger.error(f"Error fetching central bank data: {e}")
            return []

    # ============================================================================
    # SATELLITE IMAGERY DATA (MOCKED)
    # ============================================================================
    
    async def get_satellite_data(self, commodity: str, region: str = "global") -> List[AlternativeDataPoint]:
        """Get satellite imagery data for commodities (mocked implementation)"""
        try:
            # Mock satellite data - in production, this would integrate with actual satellite APIs
            satellite_data = {
                'oil': {
                    'storage_levels': np.random.normal(0.5, 0.1),
                    'production_activity': np.random.normal(0.6, 0.15),
                    'transport_activity': np.random.normal(0.7, 0.1)
                },
                'agriculture': {
                    'crop_health': np.random.normal(0.8, 0.1),
                    'harvest_progress': np.random.normal(0.6, 0.2),
                    'weather_impact': np.random.normal(0.5, 0.15)
                },
                'shipping': {
                    'port_activity': np.random.normal(0.7, 0.1),
                    'cargo_volume': np.random.normal(0.6, 0.15),
                    'route_efficiency': np.random.normal(0.8, 0.1)
                }
            }
            
            data_points = []
            
            if commodity in satellite_data:
                for metric, value in satellite_data[commodity].items():
                    # Ensure value is within [0, 1] range
                    normalized_value = max(0.0, min(1.0, value))
                    
                    data_point = AlternativeDataPoint(
                        symbol=f"{commodity}_{metric}",
                        timestamp=datetime.now(),
                        data_type=AlternativeDataType.SATELLITE_IMAGERY,
                        value=normalized_value,
                        confidence=0.85,  # High confidence for satellite data
                        source="satellite_imagery",
                        metadata={
                            'commodity': commodity,
                            'metric': metric,
                            'region': region,
                            'data_type': 'satellite_imagery',
                            'processing_method': 'computer_vision'
                        }
                    )
                    
                    data_points.append(data_point)
            
            # Cache the data
            for point in data_points:
                await self._cache_alternative_data(point.symbol, [point])
            
            logger.info(f"Retrieved {len(data_points)} satellite data points for {commodity}")
            return data_points
            
        except Exception as e:
            logger.error(f"Error fetching satellite data for {commodity}: {e}")
            return []

    # ============================================================================
    # WEATHER DATA
    # ============================================================================
    
    async def get_weather_data(self, location: str, days: int = 7) -> List[AlternativeDataPoint]:
        """Get weather data for a location"""
        try:
            # Mock weather data - in production, this would integrate with weather APIs
            weather_metrics = {
                'temperature': np.random.normal(20, 10),  # Celsius
                'humidity': np.random.normal(60, 20),     # Percentage
                'precipitation': np.random.exponential(5), # mm
                'wind_speed': np.random.exponential(10),  # km/h
                'pressure': np.random.normal(1013, 20)    # hPa
            }
            
            data_points = []
            
            for metric, value in weather_metrics.items():
                data_point = AlternativeDataPoint(
                    symbol=f"weather_{location}_{metric}",
                    timestamp=datetime.now(),
                    data_type=AlternativeDataType.WEATHER_DATA,
                    value=float(value),
                    confidence=0.9,
                    source="weather_api",
                    metadata={
                        'location': location,
                        'metric': metric,
                        'unit': self._get_weather_unit(metric),
                        'forecast_days': days
                    }
                )
                
                data_points.append(data_point)
            
            # Cache the data
            for point in data_points:
                await self._cache_alternative_data(point.symbol, [point])
            
            logger.info(f"Retrieved {len(data_points)} weather data points for {location}")
            return data_points
            
        except Exception as e:
            logger.error(f"Error fetching weather data for {location}: {e}")
            return []

    # ============================================================================
    # HELPER METHODS
    # ============================================================================
    
    def _analyze_sentiment_multi_model(self, text: str) -> Dict[str, float]:
        """Analyze sentiment using multiple models"""
        try:
            # Clean text
            cleaned_text = self._clean_text(text)
            
            # VADER sentiment
            vader_scores = self.sentiment_analyzer.polarity_scores(cleaned_text)
            vader_score = vader_scores['compound']
            
            # TextBlob sentiment
            blob = TextBlob(cleaned_text)
            textblob_score = blob.sentiment.polarity
            
            # Custom sentiment analysis
            custom_score = self._custom_sentiment_analysis(cleaned_text)
            
            return {
                'vader': vader_score,
                'textblob': textblob_score,
                'custom': custom_score
            }
            
        except Exception as e:
            logger.error(f"Error in sentiment analysis: {e}")
            return {'vader': 0.0, 'textblob': 0.0, 'custom': 0.0}
    
    def _clean_text(self, text: str) -> str:
        """Clean and preprocess text"""
        try:
            # Convert to lowercase
            text = text.lower()
            
            # Remove URLs
            import re
            text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
            
            # Remove special characters but keep basic punctuation
            text = re.sub(r'[^\w\s\.\!\?]', '', text)
            
            # Remove extra whitespace
            text = ' '.join(text.split())
            
            return text
            
        except Exception as e:
            logger.error(f"Error cleaning text: {e}")
            return text
    
    def _custom_sentiment_analysis(self, text: str) -> float:
        """Custom sentiment analysis using keyword-based approach"""
        try:
            # Define sentiment keywords
            positive_words = {
                'bull', 'bullish', 'buy', 'buying', 'up', 'rise', 'gain', 'profit',
                'strong', 'growth', 'positive', 'good', 'great', 'excellent',
                'moon', 'rocket', 'pump', 'surge', 'rally', 'breakout'
            }
            
            negative_words = {
                'bear', 'bearish', 'sell', 'selling', 'down', 'fall', 'loss', 'crash',
                'weak', 'decline', 'negative', 'bad', 'terrible', 'awful',
                'dump', 'crash', 'plunge', 'drop', 'breakdown'
            }
            
            # Count sentiment words
            words = text.split()
            positive_count = sum(1 for word in words if word in positive_words)
            negative_count = sum(1 for word in words if word in negative_words)
            
            # Calculate sentiment score
            total_sentiment_words = positive_count + negative_count
            if total_sentiment_words == 0:
                return 0.0
            
            sentiment_score = (positive_count - negative_count) / total_sentiment_words
            return max(-1.0, min(1.0, sentiment_score))
            
        except Exception as e:
            logger.error(f"Error in custom sentiment analysis: {e}")
            return 0.0
    
    def _classify_sentiment(self, score: float) -> str:
        """Classify sentiment based on score"""
        if score > 0.1:
            return 'positive'
        elif score < -0.1:
            return 'negative'
        else:
            return 'neutral'
    
    def _calculate_aggregate_sentiment(self, data_points: List[AlternativeDataPoint], 
                                     symbol: str, source: str) -> AlternativeDataPoint:
        """Calculate aggregate sentiment from multiple data points"""
        try:
            # Filter out aggregate points
            individual_points = [p for p in data_points if 'aggregate' not in p.metadata.get('type', '')]
            
            if not individual_points:
                return None
            
            # Calculate weighted average
            total_weight = sum(p.confidence for p in individual_points)
            weighted_sum = sum(p.value * p.confidence for p in individual_points)
            
            aggregate_value = weighted_sum / total_weight if total_weight > 0 else 0.0
            
            # Calculate aggregate confidence
            aggregate_confidence = np.mean([p.confidence for p in individual_points])
            
            return AlternativeDataPoint(
                symbol=symbol,
                timestamp=datetime.now(),
                data_type=individual_points[0].data_type,
                value=aggregate_value,
                confidence=aggregate_confidence,
                source=source,
                metadata={
                    'type': 'aggregate',
                    'data_points_count': len(individual_points),
                    'calculation_method': 'weighted_average'
                },
                sentiment_score=aggregate_value,
                sentiment_class=self._classify_sentiment(aggregate_value)
            )
            
        except Exception as e:
            logger.error(f"Error calculating aggregate sentiment: {e}")
            return None
    
    def _get_source_reliability(self, source_name: str) -> float:
        """Get reliability score for a news source"""
        reliable_sources = {
            'Reuters': 0.95,
            'Bloomberg': 0.95,
            'CNBC': 0.90,
            'MarketWatch': 0.85,
            'Yahoo Finance': 0.80,
            'Seeking Alpha': 0.75,
            'Reddit': 0.60,
            'Twitter': 0.50
        }
        
        return reliable_sources.get(source_name, 0.70)
    
    async def _get_fred_data(self, series_id: str) -> Optional[pd.DataFrame]:
        """Get data from FRED API"""
        try:
            url = f"https://api.stlouisfed.org/fred/series/observations"
            params = {
                'series_id': series_id,
                'api_key': settings.FRED_API_KEY,
                'file_type': 'json',
                'limit': 100
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        observations = data.get('observations', [])
                        df_data = []
                        
                        for obs in observations:
                            value = obs.get('value')
                            if value != '.':
                                df_data.append({
                                    'date': obs.get('date'),
                                    'value': float(value)
                                })
                        
                        if df_data:
                            df = pd.DataFrame(df_data)
                            df['date'] = pd.to_datetime(df['date'])
                            df.set_index('date', inplace=True)
                            return df
                    
                    return None
                    
        except Exception as e:
            logger.error(f"Error fetching FRED data for {series_id}: {e}")
            return None
    
    def _get_indicator_description(self, indicator: str) -> str:
        """Get description for economic indicator"""
        descriptions = {
            'GDP': 'Gross Domestic Product',
            'UNRATE': 'Unemployment Rate',
            'CPIAUCSL': 'Consumer Price Index',
            'FEDFUNDS': 'Federal Funds Rate',
            'DGS10': '10-Year Treasury Rate',
            'DGS2': '2-Year Treasury Rate',
            'VIXCLS': 'VIX Volatility Index',
            'DEXUSEU': 'US Dollar to Euro Exchange Rate',
            'DCOILWTICO': 'WTI Crude Oil Price'
        }
        
        return descriptions.get(indicator, indicator)
    
    def _get_central_bank_name(self, symbol: str) -> str:
        """Get central bank name for symbol"""
        central_banks = {
            'FEDFUNDS': 'Federal Reserve',
            'DFF': 'Federal Reserve',
            'DGS10': 'US Treasury',
            'DGS2': 'US Treasury',
            'DGS30': 'US Treasury'
        }
        
        return central_banks.get(symbol, 'Unknown')
    
    def _get_weather_unit(self, metric: str) -> str:
        """Get unit for weather metric"""
        units = {
            'temperature': 'celsius',
            'humidity': 'percentage',
            'precipitation': 'mm',
            'wind_speed': 'km/h',
            'pressure': 'hPa'
        }
        
        return units.get(metric, 'unknown')
    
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
                    'data_type': point.data_type.value,
                    'value': point.value,
                    'confidence': point.confidence,
                    'source': point.source,
                    'metadata': point.metadata,
                    'sentiment_score': point.sentiment_score,
                    'sentiment_class': point.sentiment_class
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

# Global instance
alternative_data_sources = AlternativeDataSources() 