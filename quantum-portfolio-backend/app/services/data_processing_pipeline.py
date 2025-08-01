"""
Data Processing Pipeline

This module provides a comprehensive data processing pipeline for market data including:
- Real-time streaming with Apache Kafka
- Data validation and cleaning
- Normalization and standardization
- Storage in time-series database
- Caching strategy
"""

import asyncio
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import pandas as pd
import numpy as np
from kafka import KafkaProducer, KafkaConsumer
from kafka.errors import KafkaError
import redis
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS, ASYNCHRONOUS
import structlog
from app.core.config import settings
from app.db.redis_cache import RedisCacheManager

logger = structlog.get_logger()

class DataType(Enum):
    """Data types for processing"""
    MARKET_DATA = "market_data"
    SENTIMENT_DATA = "sentiment_data"
    ECONOMIC_DATA = "economic_data"
    ALTERNATIVE_DATA = "alternative_data"

class ProcessingStage(Enum):
    """Processing stages"""
    INGESTION = "ingestion"
    VALIDATION = "validation"
    CLEANING = "cleaning"
    NORMALIZATION = "normalization"
    ENRICHMENT = "enrichment"
    STORAGE = "storage"
    CACHING = "caching"

@dataclass
class ProcessingResult:
    """Result of data processing"""
    success: bool
    stage: ProcessingStage
    data_count: int
    errors: List[str]
    warnings: List[str]
    processing_time: float
    metadata: Dict[str, Any]

@dataclass
class DataValidationRule:
    """Data validation rule"""
    field_name: str
    rule_type: str  # required, range, format, custom
    parameters: Dict[str, Any]
    error_message: str
    severity: str  # error, warning

class DataProcessingPipeline:
    """
    Comprehensive data processing pipeline for market data
    """
    
    def __init__(self):
        """Initialize the data processing pipeline"""
        self.cache_manager = RedisCacheManager()
        
        # Initialize Kafka components
        self._init_kafka()
        
        # Initialize storage
        self._init_storage()
        
        # Initialize validation rules
        self._init_validation_rules()
        
        # Processing statistics
        self.processing_stats = {
            'total_processed': 0,
            'total_errors': 0,
            'total_warnings': 0,
            'processing_times': [],
            'stage_stats': {}
        }
        
        # Data quality metrics
        self.quality_metrics = {}
        
        logger.info("Data processing pipeline initialized")
    
    def _init_kafka(self):
        """Initialize Kafka producer and consumer"""
        try:
            # Producer for processed data
            self.kafka_producer = KafkaProducer(
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: k.encode('utf-8') if k else None,
                acks='all',
                retries=3,
                batch_size=16384,
                linger_ms=10
            )
            
            # Consumer for raw data
            self.kafka_consumer = KafkaConsumer(
                'raw-market-data',
                'raw-sentiment-data',
                'raw-economic-data',
                bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
                value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                auto_offset_reset='latest',
                enable_auto_commit=True,
                group_id='data-processing-pipeline',
                max_poll_records=100,
                session_timeout_ms=30000
            )
            
            logger.info("Kafka components initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize Kafka: {e}")
            self.kafka_producer = None
            self.kafka_consumer = None
    
    def _init_storage(self):
        """Initialize InfluxDB for time-series storage"""
        try:
            self.influx_client = InfluxDBClient(
                url=settings.INFLUXDB_URL,
                token=settings.INFLUXDB_TOKEN,
                org=settings.INFLUXDB_ORG
            )
            
            # Synchronous write API for critical data
            self.sync_write_api = self.influx_client.write_api(write_options=SYNCHRONOUS)
            
            # Asynchronous write API for bulk data
            self.async_write_api = self.influx_client.write_api(write_options=ASYNCHRONOUS)
            
            self.query_api = self.influx_client.query_api()
            
            logger.info("InfluxDB storage initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize InfluxDB: {e}")
            self.influx_client = None
            self.sync_write_api = None
            self.async_write_api = None
            self.query_api = None
    
    def _init_validation_rules(self):
        """Initialize data validation rules"""
        self.validation_rules = {
            DataType.MARKET_DATA: [
                DataValidationRule(
                    field_name="symbol",
                    rule_type="required",
                    parameters={},
                    error_message="Symbol is required",
                    severity="error"
                ),
                DataValidationRule(
                    field_name="timestamp",
                    rule_type="required",
                    parameters={},
                    error_message="Timestamp is required",
                    severity="error"
                ),
                DataValidationRule(
                    field_name="close_price",
                    rule_type="range",
                    parameters={"min": 0, "max": 1000000},
                    error_message="Close price must be positive and reasonable",
                    severity="error"
                ),
                DataValidationRule(
                    field_name="volume",
                    rule_type="range",
                    parameters={"min": 0, "max": 1000000000},
                    error_message="Volume must be non-negative",
                    severity="error"
                ),
                DataValidationRule(
                    field_name="high_price",
                    rule_type="custom",
                    parameters={"validation_func": "high_greater_than_low"},
                    error_message="High price must be greater than or equal to low price",
                    severity="error"
                )
            ],
            DataType.SENTIMENT_DATA: [
                DataValidationRule(
                    field_name="symbol",
                    rule_type="required",
                    parameters={},
                    error_message="Symbol is required",
                    severity="error"
                ),
                DataValidationRule(
                    field_name="value",
                    rule_type="range",
                    parameters={"min": -1, "max": 1},
                    error_message="Sentiment value must be between -1 and 1",
                    severity="error"
                ),
                DataValidationRule(
                    field_name="confidence",
                    rule_type="range",
                    parameters={"min": 0, "max": 1},
                    error_message="Confidence must be between 0 and 1",
                    severity="error"
                )
            ]
        }
    
    async def process_data_stream(self):
        """Main data processing stream"""
        if not self.kafka_consumer:
            logger.error("Kafka consumer not available")
            return
        
        try:
            logger.info("Starting data processing stream")
            
            for message in self.kafka_consumer:
                try:
                    # Extract message data
                    topic = message.topic
                    data = message.value
                    
                    # Determine data type
                    data_type = self._determine_data_type(topic, data)
                    
                    # Process the data
                    result = await self._process_data(data, data_type)
                    
                    # Update statistics
                    self._update_processing_stats(result)
                    
                    # Handle errors
                    if not result.success:
                        await self._handle_processing_error(data, result)
                    
                except Exception as e:
                    logger.error(f"Error processing message: {e}")
                    self.processing_stats['total_errors'] += 1
                    
        except Exception as e:
            logger.error(f"Error in data processing stream: {e}")
    
    def _determine_data_type(self, topic: str, data: Dict) -> DataType:
        """Determine data type from topic and data"""
        if topic == 'raw-market-data':
            return DataType.MARKET_DATA
        elif topic == 'raw-sentiment-data':
            return DataType.SENTIMENT_DATA
        elif topic == 'raw-economic-data':
            return DataType.ECONOMIC_DATA
        else:
            # Try to determine from data structure
            if 'close_price' in data:
                return DataType.MARKET_DATA
            elif 'sentiment_value' in data or 'value' in data:
                return DataType.SENTIMENT_DATA
            else:
                return DataType.ALTERNATIVE_DATA
    
    async def _process_data(self, data: Dict, data_type: DataType) -> ProcessingResult:
        """Process data through the pipeline"""
        start_time = datetime.now()
        errors = []
        warnings = []
        
        try:
            # Stage 1: Validation
            validation_result = await self._validate_data(data, data_type)
            if not validation_result['valid']:
                errors.extend(validation_result['errors'])
                warnings.extend(validation_result['warnings'])
            
            # Stage 2: Cleaning
            if not errors:
                cleaned_data = await self._clean_data(data, data_type)
                warnings.extend(cleaned_data['warnings'])
                data = cleaned_data['data']
            
            # Stage 3: Normalization
            if not errors:
                normalized_data = await self._normalize_data(data, data_type)
                data = normalized_data['data']
            
            # Stage 4: Enrichment
            if not errors:
                enriched_data = await self._enrich_data(data, data_type)
                data = enriched_data['data']
            
            # Stage 5: Storage
            if not errors:
                storage_result = await self._store_data(data, data_type)
                if not storage_result['success']:
                    errors.extend(storage_result['errors'])
            
            # Stage 6: Caching
            if not errors:
                cache_result = await self._cache_data(data, data_type)
                if not cache_result['success']:
                    warnings.extend(cache_result['warnings'])
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return ProcessingResult(
                success=len(errors) == 0,
                stage=ProcessingStage.STORAGE if len(errors) == 0 else ProcessingStage.VALIDATION,
                data_count=1,
                errors=errors,
                warnings=warnings,
                processing_time=processing_time,
                metadata={'data_type': data_type.value}
            )
            
        except Exception as e:
            processing_time = (datetime.now() - start_time).total_seconds()
            errors.append(f"Processing error: {str(e)}")
            
            return ProcessingResult(
                success=False,
                stage=ProcessingStage.INGESTION,
                data_count=0,
                errors=errors,
                warnings=warnings,
                processing_time=processing_time,
                metadata={'data_type': data_type.value}
            )
    
    async def _validate_data(self, data: Dict, data_type: DataType) -> Dict:
        """Validate data according to rules"""
        errors = []
        warnings = []
        
        if data_type not in self.validation_rules:
            return {'valid': True, 'errors': errors, 'warnings': warnings}
        
        rules = self.validation_rules[data_type]
        
        for rule in rules:
            field_value = data.get(rule.field_name)
            
            if rule.rule_type == "required":
                if field_value is None or field_value == "":
                    if rule.severity == "error":
                        errors.append(rule.error_message)
                    else:
                        warnings.append(rule.error_message)
            
            elif rule.rule_type == "range":
                if field_value is not None:
                    min_val = rule.parameters.get("min")
                    max_val = rule.parameters.get("max")
                    
                    if min_val is not None and field_value < min_val:
                        if rule.severity == "error":
                            errors.append(rule.error_message)
                        else:
                            warnings.append(rule.error_message)
                    
                    if max_val is not None and field_value > max_val:
                        if rule.severity == "error":
                            errors.append(rule.error_message)
                        else:
                            warnings.append(rule.error_message)
            
            elif rule.rule_type == "custom":
                if rule.parameters.get("validation_func") == "high_greater_than_low":
                    high_price = data.get("high_price")
                    low_price = data.get("low_price")
                    
                    if high_price is not None and low_price is not None:
                        if high_price < low_price:
                            if rule.severity == "error":
                                errors.append(rule.error_message)
                            else:
                                warnings.append(rule.error_message)
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }
    
    async def _clean_data(self, data: Dict, data_type: DataType) -> Dict:
        """Clean and sanitize data"""
        warnings = []
        cleaned_data = data.copy()
        
        try:
            # Remove null values for non-critical fields
            if data_type == DataType.MARKET_DATA:
                # Ensure required fields are present
                if 'symbol' not in cleaned_data or not cleaned_data['symbol']:
                    cleaned_data['symbol'] = 'UNKNOWN'
                    warnings.append("Symbol was missing, set to UNKNOWN")
                
                # Clean numeric fields
                numeric_fields = ['open_price', 'high_price', 'low_price', 'close_price', 'volume']
                for field in numeric_fields:
                    if field in cleaned_data:
                        if cleaned_data[field] is None or cleaned_data[field] == '':
                            cleaned_data[field] = None
                        else:
                            try:
                                cleaned_data[field] = float(cleaned_data[field])
                            except (ValueError, TypeError):
                                cleaned_data[field] = None
                                warnings.append(f"Invalid {field} value, set to None")
                
                # Clean timestamp
                if 'timestamp' in cleaned_data:
                    try:
                        if isinstance(cleaned_data['timestamp'], str):
                            cleaned_data['timestamp'] = datetime.fromisoformat(
                                cleaned_data['timestamp'].replace('Z', '+00:00')
                            )
                    except ValueError:
                        cleaned_data['timestamp'] = datetime.now()
                        warnings.append("Invalid timestamp, set to current time")
            
            elif data_type == DataType.SENTIMENT_DATA:
                # Clean sentiment value
                if 'value' in cleaned_data:
                    try:
                        cleaned_data['value'] = float(cleaned_data['value'])
                        # Ensure value is within [-1, 1] range
                        cleaned_data['value'] = max(-1, min(1, cleaned_data['value']))
                    except (ValueError, TypeError):
                        cleaned_data['value'] = 0.0
                        warnings.append("Invalid sentiment value, set to 0.0")
                
                # Clean confidence
                if 'confidence' in cleaned_data:
                    try:
                        cleaned_data['confidence'] = float(cleaned_data['confidence'])
                        # Ensure confidence is within [0, 1] range
                        cleaned_data['confidence'] = max(0, min(1, cleaned_data['confidence']))
                    except (ValueError, TypeError):
                        cleaned_data['confidence'] = 0.5
                        warnings.append("Invalid confidence value, set to 0.5")
            
            return {
                'data': cleaned_data,
                'warnings': warnings
            }
            
        except Exception as e:
            warnings.append(f"Data cleaning error: {str(e)}")
            return {
                'data': cleaned_data,
                'warnings': warnings
            }
    
    async def _normalize_data(self, data: Dict, data_type: DataType) -> Dict:
        """Normalize and standardize data"""
        normalized_data = data.copy()
        
        try:
            if data_type == DataType.MARKET_DATA:
                # Normalize price fields to 2 decimal places
                price_fields = ['open_price', 'high_price', 'low_price', 'close_price', 'adjusted_close']
                for field in price_fields:
                    if field in normalized_data and normalized_data[field] is not None:
                        normalized_data[field] = round(float(normalized_data[field]), 2)
                
                # Normalize volume to integer
                if 'volume' in normalized_data and normalized_data['volume'] is not None:
                    normalized_data['volume'] = int(float(normalized_data['volume']))
                
                # Ensure timestamp is timezone-aware
                if 'timestamp' in normalized_data:
                    if normalized_data['timestamp'].tzinfo is None:
                        normalized_data['timestamp'] = normalized_data['timestamp'].replace(tzinfo=None)
            
            elif data_type == DataType.SENTIMENT_DATA:
                # Normalize sentiment value to 4 decimal places
                if 'value' in normalized_data:
                    normalized_data['value'] = round(float(normalized_data['value']), 4)
                
                # Normalize confidence to 3 decimal places
                if 'confidence' in normalized_data:
                    normalized_data['confidence'] = round(float(normalized_data['confidence']), 3)
            
            return {
                'data': normalized_data,
                'warnings': []
            }
            
        except Exception as e:
            return {
                'data': normalized_data,
                'warnings': [f"Data normalization error: {str(e)}"]
            }
    
    async def _enrich_data(self, data: Dict, data_type: DataType) -> Dict:
        """Enrich data with additional information"""
        enriched_data = data.copy()
        
        try:
            # Add processing metadata
            enriched_data['processed_at'] = datetime.now().isoformat()
            enriched_data['processing_version'] = '1.0.0'
            
            if data_type == DataType.MARKET_DATA:
                # Calculate additional metrics
                if all(field in enriched_data and enriched_data[field] is not None 
                       for field in ['open_price', 'high_price', 'low_price', 'close_price']):
                    
                    # Calculate price change
                    if enriched_data['open_price'] > 0:
                        enriched_data['price_change'] = enriched_data['close_price'] - enriched_data['open_price']
                        enriched_data['price_change_percent'] = (
                            enriched_data['price_change'] / enriched_data['open_price']
                        ) * 100
                    
                    # Calculate price range
                    enriched_data['price_range'] = enriched_data['high_price'] - enriched_data['low_price']
                    
                    # Calculate typical price
                    enriched_data['typical_price'] = (
                        enriched_data['high_price'] + enriched_data['low_price'] + enriched_data['close_price']
                    ) / 3
                
                # Add data quality score
                enriched_data['data_quality_score'] = self._calculate_data_quality_score(enriched_data)
            
            elif data_type == DataType.SENTIMENT_DATA:
                # Add sentiment classification
                if 'value' in enriched_data:
                    sentiment_value = enriched_data['value']
                    if sentiment_value > 0.1:
                        enriched_data['sentiment_class'] = 'positive'
                    elif sentiment_value < -0.1:
                        enriched_data['sentiment_class'] = 'negative'
                    else:
                        enriched_data['sentiment_class'] = 'neutral'
                
                # Add confidence level
                if 'confidence' in enriched_data:
                    confidence = enriched_data['confidence']
                    if confidence > 0.8:
                        enriched_data['confidence_level'] = 'high'
                    elif confidence > 0.5:
                        enriched_data['confidence_level'] = 'medium'
                    else:
                        enriched_data['confidence_level'] = 'low'
            
            return {
                'data': enriched_data,
                'warnings': []
            }
            
        except Exception as e:
            return {
                'data': enriched_data,
                'warnings': [f"Data enrichment error: {str(e)}"]
            }
    
    async def _store_data(self, data: Dict, data_type: DataType) -> Dict:
        """Store data in InfluxDB"""
        if not self.sync_write_api:
            return {'success': False, 'errors': ['InfluxDB not available']}
        
        try:
            # Create InfluxDB point
            if data_type == DataType.MARKET_DATA:
                point = Point("market_data") \
                    .tag("symbol", data.get('symbol', 'UNKNOWN')) \
                    .tag("source", data.get('source', 'unknown')) \
                    .field("open_price", data.get('open_price')) \
                    .field("high_price", data.get('high_price')) \
                    .field("low_price", data.get('low_price')) \
                    .field("close_price", data.get('close_price')) \
                    .field("volume", data.get('volume')) \
                    .field("adjusted_close", data.get('adjusted_close')) \
                    .field("price_change", data.get('price_change')) \
                    .field("price_change_percent", data.get('price_change_percent')) \
                    .field("price_range", data.get('price_range')) \
                    .field("typical_price", data.get('typical_price')) \
                    .field("data_quality_score", data.get('data_quality_score', 1.0)) \
                    .time(data.get('timestamp', datetime.now()))
            
            elif data_type == DataType.SENTIMENT_DATA:
                point = Point("sentiment_data") \
                    .tag("symbol", data.get('symbol', 'UNKNOWN')) \
                    .tag("data_type", data.get('data_type', 'unknown')) \
                    .tag("source", data.get('source', 'unknown')) \
                    .tag("sentiment_class", data.get('sentiment_class', 'unknown')) \
                    .tag("confidence_level", data.get('confidence_level', 'unknown')) \
                    .field("value", data.get('value', 0.0)) \
                    .field("confidence", data.get('confidence', 0.5)) \
                    .time(data.get('timestamp', datetime.now()))
            
            else:
                point = Point("alternative_data") \
                    .tag("symbol", data.get('symbol', 'UNKNOWN')) \
                    .tag("data_type", data_type.value) \
                    .tag("source", data.get('source', 'unknown')) \
                    .field("value", data.get('value', 0.0)) \
                    .time(data.get('timestamp', datetime.now()))
            
            # Write to InfluxDB
            self.sync_write_api.write(
                bucket=settings.INFLUXDB_BUCKET,
                org=settings.INFLUXDB_ORG,
                record=point
            )
            
            return {'success': True, 'errors': []}
            
        except Exception as e:
            logger.error(f"Error storing data in InfluxDB: {e}")
            return {'success': False, 'errors': [str(e)]}
    
    async def _cache_data(self, data: Dict, data_type: DataType) -> Dict:
        """Cache data in Redis"""
        try:
            symbol = data.get('symbol', 'UNKNOWN')
            timestamp = data.get('timestamp', datetime.now())
            
            # Create cache key
            cache_key = f"{data_type.value}:{symbol}:{timestamp.strftime('%Y%m%d')}"
            
            # Cache the data
            self.cache_manager.redis_client.setex(
                cache_key,
                3600,  # 1 hour TTL
                json.dumps(data)
            )
            
            return {'success': True, 'warnings': []}
            
        except Exception as e:
            logger.error(f"Error caching data: {e}")
            return {'success': False, 'warnings': [str(e)]}
    
    def _calculate_data_quality_score(self, data: Dict) -> float:
        """Calculate data quality score"""
        try:
            score = 1.0
            
            # Check for missing values
            required_fields = ['symbol', 'timestamp', 'close_price']
            missing_count = sum(1 for field in required_fields if not data.get(field))
            score -= (missing_count / len(required_fields)) * 0.3
            
            # Check for price consistency
            if all(field in data and data[field] is not None 
                   for field in ['open_price', 'high_price', 'low_price', 'close_price']):
                
                # Check if high >= low
                if data['high_price'] < data['low_price']:
                    score -= 0.2
                
                # Check if close is within high-low range
                if not (data['low_price'] <= data['close_price'] <= data['high_price']):
                    score -= 0.1
            
            # Check for volume consistency
            if 'volume' in data and data['volume'] is not None:
                if data['volume'] < 0:
                    score -= 0.1
            
            return max(0.0, min(1.0, score))
            
        except Exception as e:
            logger.error(f"Error calculating data quality score: {e}")
            return 0.5
    
    def _update_processing_stats(self, result: ProcessingResult):
        """Update processing statistics"""
        self.processing_stats['total_processed'] += result.data_count
        
        if not result.success:
            self.processing_stats['total_errors'] += len(result.errors)
        
        self.processing_stats['total_warnings'] += len(result.warnings)
        self.processing_stats['processing_times'].append(result.processing_time)
        
        # Keep only last 1000 processing times
        if len(self.processing_stats['processing_times']) > 1000:
            self.processing_stats['processing_times'] = self.processing_stats['processing_times'][-1000:]
        
        # Update stage statistics
        stage = result.stage.value
        if stage not in self.processing_stats['stage_stats']:
            self.processing_stats['stage_stats'][stage] = {
                'total': 0,
                'success': 0,
                'errors': 0,
                'avg_time': 0.0
            }
        
        stage_stats = self.processing_stats['stage_stats'][stage]
        stage_stats['total'] += 1
        
        if result.success:
            stage_stats['success'] += 1
        else:
            stage_stats['errors'] += 1
        
        # Update average processing time
        stage_stats['avg_time'] = (
            (stage_stats['avg_time'] * (stage_stats['total'] - 1) + result.processing_time) 
            / stage_stats['total']
        )
    
    async def _handle_processing_error(self, data: Dict, result: ProcessingResult):
        """Handle processing errors"""
        try:
            # Log error
            logger.error(f"Data processing error: {result.errors}")
            
            # Send error to error topic
            if self.kafka_producer:
                error_message = {
                    'timestamp': datetime.now().isoformat(),
                    'data': data,
                    'errors': result.errors,
                    'warnings': result.warnings,
                    'stage': result.stage.value
                }
                
                self.kafka_producer.send(
                    'data-processing-errors',
                    key=data.get('symbol', 'UNKNOWN').encode('utf-8'),
                    value=error_message
                )
                self.kafka_producer.flush()
            
            # Update error metrics
            symbol = data.get('symbol', 'UNKNOWN')
            if symbol not in self.quality_metrics:
                self.quality_metrics[symbol] = {'errors': 0, 'warnings': 0}
            
            self.quality_metrics[symbol]['errors'] += len(result.errors)
            self.quality_metrics[symbol]['warnings'] += len(result.warnings)
            
        except Exception as e:
            logger.error(f"Error handling processing error: {e}")
    
    def get_processing_stats(self) -> Dict:
        """Get processing statistics"""
        try:
            stats = self.processing_stats.copy()
            
            # Calculate additional metrics
            if stats['processing_times']:
                stats['avg_processing_time'] = np.mean(stats['processing_times'])
                stats['max_processing_time'] = np.max(stats['processing_times'])
                stats['min_processing_time'] = np.min(stats['processing_times'])
            else:
                stats['avg_processing_time'] = 0.0
                stats['max_processing_time'] = 0.0
                stats['min_processing_time'] = 0.0
            
            stats['error_rate'] = (
                stats['total_errors'] / max(1, stats['total_processed'])
            ) * 100
            
            stats['success_rate'] = (
                (stats['total_processed'] - stats['total_errors']) / max(1, stats['total_processed'])
            ) * 100
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting processing stats: {e}")
            return {}
    
    def get_quality_metrics(self, symbol: str = None) -> Dict:
        """Get data quality metrics"""
        try:
            if symbol:
                return self.quality_metrics.get(symbol, {})
            else:
                return self.quality_metrics
        except Exception as e:
            logger.error(f"Error getting quality metrics: {e}")
            return {}
    
    async def shutdown(self):
        """Shutdown the processing pipeline"""
        try:
            # Close Kafka connections
            if self.kafka_producer:
                self.kafka_producer.close()
            
            if self.kafka_consumer:
                self.kafka_consumer.close()
            
            # Close InfluxDB connections
            if self.influx_client:
                self.influx_client.close()
            
            logger.info("Data processing pipeline shutdown complete")
            
        except Exception as e:
            logger.error(f"Error during pipeline shutdown: {e}")

# Global instance
data_processing_pipeline = DataProcessingPipeline() 