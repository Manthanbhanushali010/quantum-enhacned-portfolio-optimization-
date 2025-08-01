"""
Feature Engineering for Portfolio Optimization

This module implements comprehensive feature engineering including:
- Technical indicators calculation
- Fundamental analysis metrics
- Alternative data feature extraction
- Quantum feature maps for enhanced representation
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass
from enum import Enum
import structlog
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Technical Analysis
import ta
from ta.trend import SMAIndicator, EMAIndicator, MACD, ADXIndicator
from ta.momentum import RSIIndicator, StochasticOscillator, WilliamsRIndicator
from ta.volatility import BollingerBands, AverageTrueRange
from ta.volume import VolumeWeightedAveragePrice, OnBalanceVolumeIndicator
from ta.others import DailyReturnIndicator, CumulativeReturnIndicator

# Statistical Analysis
from scipy import stats
from scipy.signal import savgol_filter
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
from sklearn.decomposition import PCA
from sklearn.feature_selection import SelectKBest, f_regression, mutual_info_regression

# Text Processing
import re
from textblob import TextBlob
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer

# Quantum Computing
try:
    from qiskit import QuantumCircuit, Aer, execute
    from qiskit.circuit import Parameter
    from qiskit.circuit.library import ZZFeatureMap, PauliFeatureMap
    from qiskit.algorithms.optimizers import SPSA
    QISKIT_AVAILABLE = True
except ImportError:
    QISKIT_AVAILABLE = False
    print("Warning: Qiskit not available. Quantum feature maps will be mocked.")

logger = structlog.get_logger()


class FeatureType(Enum):
    """Types of features"""
    TECHNICAL = "technical"
    FUNDAMENTAL = "fundamental"
    ALTERNATIVE = "alternative"
    QUANTUM = "quantum"
    STATISTICAL = "statistical"
    SENTIMENT = "sentiment"


@dataclass
class FeatureConfig:
    """Configuration for feature engineering"""
    feature_types: List[FeatureType]
    lookback_periods: List[int] = None
    technical_indicators: List[str] = None
    fundamental_metrics: List[str] = None
    quantum_qubits: int = 4
    pca_components: int = 10
    feature_selection_k: int = 20


class TechnicalFeatureEngineer:
    """Technical indicators feature engineering"""
    
    def __init__(self, config: FeatureConfig):
        self.config = config
        self.lookback_periods = config.lookback_periods or [5, 10, 20, 50, 100]
        self.technical_indicators = config.technical_indicators or [
            'sma', 'ema', 'macd', 'rsi', 'bollinger', 'stochastic', 'atr', 'obv'
        ]
    
    def calculate_technical_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical indicators"""
        features = data.copy()
        
        # Ensure required columns exist
        required_columns = ['open', 'high', 'low', 'close', 'volume']
        for col in required_columns:
            if col not in features.columns:
                logger.warning(f"Column {col} not found, using close price as fallback")
                features[col] = features['close']
        
        # Moving Averages
        if 'sma' in self.technical_indicators:
            for period in self.lookback_periods:
                features[f'sma_{period}'] = SMAIndicator(
                    close=features['close'], window=period
                ).sma_indicator()
                
                features[f'ema_{period}'] = EMAIndicator(
                    close=features['close'], window=period
                ).ema_indicator()
        
        # MACD
        if 'macd' in self.technical_indicators:
            macd = MACD(close=features['close'])
            features['macd'] = macd.macd()
            features['macd_signal'] = macd.macd_signal()
            features['macd_histogram'] = macd.macd_diff()
        
        # RSI
        if 'rsi' in self.technical_indicators:
            for period in [14, 21]:
                features[f'rsi_{period}'] = RSIIndicator(
                    close=features['close'], window=period
                ).rsi()
        
        # Bollinger Bands
        if 'bollinger' in self.technical_indicators:
            bb = BollingerBands(close=features['close'])
            features['bb_upper'] = bb.bollinger_hband()
            features['bb_lower'] = bb.bollinger_lband()
            features['bb_middle'] = bb.bollinger_mavg()
            features['bb_width'] = features['bb_upper'] - features['bb_lower']
            features['bb_position'] = (features['close'] - features['bb_lower']) / features['bb_width']
        
        # Stochastic Oscillator
        if 'stochastic' in self.technical_indicators:
            stoch = StochasticOscillator(
                high=features['high'], low=features['low'], close=features['close']
            )
            features['stoch_k'] = stoch.stoch()
            features['stoch_d'] = stoch.stoch_signal()
        
        # Average True Range
        if 'atr' in self.technical_indicators:
            for period in [14, 21]:
                features[f'atr_{period}'] = AverageTrueRange(
                    high=features['high'], low=features['low'], close=features['close'], window=period
                ).average_true_range()
        
        # On Balance Volume
        if 'obv' in self.technical_indicators:
            features['obv'] = OnBalanceVolumeIndicator(
                close=features['close'], volume=features['volume']
            ).on_balance_volume()
        
        # Price-based features
        features['returns'] = features['close'].pct_change()
        features['log_returns'] = np.log(features['close'] / features['close'].shift(1))
        features['volatility'] = features['returns'].rolling(window=20).std()
        
        # Momentum features
        for period in [5, 10, 20]:
            features[f'momentum_{period}'] = features['close'] / features['close'].shift(period) - 1
            features[f'volatility_{period}'] = features['returns'].rolling(window=period).std()
        
        # Volume features
        features['volume_sma'] = features['volume'].rolling(window=20).mean()
        features['volume_ratio'] = features['volume'] / features['volume_sma']
        
        return features
    
    def calculate_advanced_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate advanced technical features"""
        features = data.copy()
        
        # Support and Resistance levels
        features['support_level'] = features['low'].rolling(window=20).min()
        features['resistance_level'] = features['high'].rolling(window=20).max()
        features['price_position'] = (features['close'] - features['support_level']) / \
                                   (features['resistance_level'] - features['support_level'])
        
        # Trend strength
        adx = ADXIndicator(high=features['high'], low=features['low'], close=features['close'])
        features['adx'] = adx.adx()
        features['di_plus'] = adx.adx_pos()
        features['di_minus'] = adx.adx_neg()
        
        # Price patterns
        features['higher_high'] = (features['high'] > features['high'].shift(1)).astype(int)
        features['lower_low'] = (features['low'] < features['low'].shift(1)).astype(int)
        features['higher_close'] = (features['close'] > features['close'].shift(1)).astype(int)
        
        # Volatility features
        features['realized_volatility'] = features['returns'].rolling(window=20).std() * np.sqrt(252)
        features['volatility_of_volatility'] = features['realized_volatility'].rolling(window=20).std()
        
        return features


class FundamentalFeatureEngineer:
    """Fundamental analysis feature engineering"""
    
    def __init__(self, config: FeatureConfig):
        self.config = config
        self.fundamental_metrics = config.fundamental_metrics or [
            'pe_ratio', 'pb_ratio', 'debt_to_equity', 'roe', 'roa', 'profit_margin'
        ]
    
    def calculate_fundamental_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate fundamental analysis features"""
        features = data.copy()
        
        # Mock fundamental data (in real implementation, this would come from financial APIs)
        features['pe_ratio'] = np.random.uniform(10, 30, len(features))
        features['pb_ratio'] = np.random.uniform(1, 5, len(features))
        features['debt_to_equity'] = np.random.uniform(0.1, 2.0, len(features))
        features['roe'] = np.random.uniform(0.05, 0.25, len(features))
        features['roa'] = np.random.uniform(0.02, 0.15, len(features))
        features['profit_margin'] = np.random.uniform(0.05, 0.20, len(features))
        
        # Sector and industry features
        features['sector_technology'] = np.random.choice([0, 1], len(features), p=[0.7, 0.3])
        features['sector_financial'] = np.random.choice([0, 1], len(features), p=[0.8, 0.2])
        features['sector_healthcare'] = np.random.choice([0, 1], len(features), p=[0.9, 0.1])
        
        # Market cap features
        features['market_cap'] = np.random.uniform(1e9, 1e12, len(features))
        features['market_cap_log'] = np.log(features['market_cap'])
        
        # Dividend features
        features['dividend_yield'] = np.random.uniform(0, 0.05, len(features))
        features['dividend_payout_ratio'] = np.random.uniform(0, 0.8, len(features))
        
        return features
    
    def calculate_valuation_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate valuation-based features"""
        features = data.copy()
        
        # Discounted Cash Flow features
        features['dcf_value'] = features['close'] * np.random.uniform(0.8, 1.2, len(features))
        features['dcf_premium'] = (features['dcf_value'] - features['close']) / features['close']
        
        # Relative valuation
        features['pe_percentile'] = np.random.uniform(0, 1, len(features))
        features['pb_percentile'] = np.random.uniform(0, 1, len(features))
        
        # Growth metrics
        features['revenue_growth'] = np.random.uniform(-0.1, 0.3, len(features))
        features['earnings_growth'] = np.random.uniform(-0.15, 0.25, len(features))
        
        return features


class AlternativeDataFeatureEngineer:
    """Alternative data feature engineering"""
    
    def __init__(self, config: FeatureConfig):
        self.config = config
        self.sentiment_analyzer = SentimentIntensityAnalyzer()
    
    def calculate_sentiment_features(self, text_data: List[str]) -> pd.DataFrame:
        """Calculate sentiment analysis features"""
        features = pd.DataFrame()
        
        # Sentiment scores
        sentiment_scores = []
        for text in text_data:
            if isinstance(text, str) and len(text) > 0:
                scores = self.sentiment_analyzer.polarity_scores(text)
                sentiment_scores.append(scores)
            else:
                sentiment_scores.append({'compound': 0, 'pos': 0, 'neg': 0, 'neu': 1})
        
        features['sentiment_compound'] = [score['compound'] for score in sentiment_scores]
        features['sentiment_positive'] = [score['pos'] for score in sentiment_scores]
        features['sentiment_negative'] = [score['neg'] for score in sentiment_scores]
        features['sentiment_neutral'] = [score['neu'] for score in sentiment_scores]
        
        # Text-based features
        features['text_length'] = [len(str(text)) for text in text_data]
        features['word_count'] = [len(str(text).split()) for text in text_data]
        
        return features
    
    def calculate_social_media_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate social media features"""
        features = data.copy()
        
        # Mock social media data
        features['twitter_mentions'] = np.random.poisson(10, len(features))
        features['reddit_posts'] = np.random.poisson(5, len(features))
        features['news_articles'] = np.random.poisson(3, len(features))
        
        # Engagement metrics
        features['social_engagement'] = features['twitter_mentions'] + features['reddit_posts'] * 2
        features['news_sentiment'] = np.random.uniform(-1, 1, len(features))
        
        return features
    
    def calculate_economic_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate economic indicator features"""
        features = data.copy()
        
        # Mock economic data
        features['interest_rate'] = np.random.uniform(0.01, 0.05, len(features))
        features['inflation_rate'] = np.random.uniform(0.01, 0.04, len(features))
        features['gdp_growth'] = np.random.uniform(-0.02, 0.04, len(features))
        features['unemployment_rate'] = np.random.uniform(0.03, 0.08, len(features))
        
        # Market sentiment indicators
        features['vix_index'] = np.random.uniform(10, 30, len(features))
        features['fear_greed_index'] = np.random.uniform(0, 100, len(features))
        
        return features


class QuantumFeatureEngineer:
    """Quantum feature maps for enhanced representation"""
    
    def __init__(self, config: FeatureConfig):
        self.config = config
        self.num_qubits = config.quantum_qubits
        self.feature_map = None
        
        if QISKIT_AVAILABLE:
            self._setup_quantum_feature_map()
        else:
            logger.warning("Qiskit not available. Using mock quantum feature map.")
    
    def _setup_quantum_feature_map(self):
        """Setup quantum feature map"""
        try:
            # Create ZZ feature map
            self.feature_map = ZZFeatureMap(
                feature_dimension=self.num_qubits,
                reps=2,
                entanglement='linear'
            )
            
            logger.info(f"Quantum feature map initialized with {self.num_qubits} qubits")
            
        except Exception as e:
            logger.error(f"Error setting up quantum feature map: {e}")
            self.feature_map = None
    
    def create_quantum_features(self, X: np.ndarray) -> np.ndarray:
        """Create quantum-enhanced features"""
        if self.feature_map is None:
            # Mock quantum features
            return self._create_mock_quantum_features(X)
        
        try:
            # Prepare data for quantum feature map
            if X.shape[1] > self.num_qubits:
                # Use PCA to reduce dimensionality
                pca = PCA(n_components=self.num_qubits)
                X_reduced = pca.fit_transform(X)
            else:
                X_reduced = X
            
            # Create quantum features
            quantum_features = []
            
            for i in range(len(X_reduced)):
                # Bind parameters to feature map
                circuit = self.feature_map.bind_parameters(X_reduced[i])
                
                # Execute circuit
                backend = Aer.get_backend('qasm_simulator')
                job = execute(circuit, backend, shots=1000)
                result = job.result()
                counts = result.get_counts()
                
                # Extract features from measurement results
                feature_vector = self._extract_quantum_features(counts)
                quantum_features.append(feature_vector)
            
            return np.array(quantum_features)
            
        except Exception as e:
            logger.error(f"Error creating quantum features: {e}")
            return self._create_mock_quantum_features(X)
    
    def _create_mock_quantum_features(self, X: np.ndarray) -> np.ndarray:
        """Create mock quantum features for testing"""
        # Create quantum-inspired features
        quantum_features = []
        
        for i in range(len(X)):
            # Create features based on data patterns
            features = []
            
            # Amplitude encoding inspired features
            features.extend([
                np.sin(X[i, 0]) if len(X[i]) > 0 else 0,
                np.cos(X[i, 0]) if len(X[i]) > 0 else 0,
                np.sin(X[i, 1]) if len(X[i]) > 1 else 0,
                np.cos(X[i, 1]) if len(X[i]) > 1 else 0
            ])
            
            # Quantum superposition inspired features
            features.extend([
                np.sum(X[i]) / len(X[i]) if len(X[i]) > 0 else 0,
                np.std(X[i]) if len(X[i]) > 0 else 0,
                np.max(X[i]) if len(X[i]) > 0 else 0,
                np.min(X[i]) if len(X[i]) > 0 else 0
            ])
            
            quantum_features.append(features)
        
        return np.array(quantum_features)
    
    def _extract_quantum_features(self, counts: Dict[str, int]) -> List[float]:
        """Extract features from quantum measurement results"""
        total_shots = sum(counts.values())
        features = []
        
        # Extract probability amplitudes
        for bitstring in sorted(counts.keys()):
            probability = counts[bitstring] / total_shots
            features.append(probability)
        
        # Pad to fixed length if necessary
        while len(features) < 2**self.num_qubits:
            features.append(0.0)
        
        return features[:2**self.num_qubits]


class StatisticalFeatureEngineer:
    """Statistical feature engineering"""
    
    def __init__(self, config: FeatureConfig):
        self.config = config
    
    def calculate_statistical_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate statistical features"""
        features = data.copy()
        
        # Rolling statistics
        for window in [5, 10, 20]:
            features[f'mean_{window}'] = features['close'].rolling(window=window).mean()
            features[f'std_{window}'] = features['close'].rolling(window=window).std()
            features[f'skew_{window}'] = features['close'].rolling(window=window).skew()
            features[f'kurt_{window}'] = features['close'].rolling(window=window).kurt()
        
        # Z-score features
        features['z_score_5'] = (features['close'] - features['close'].rolling(5).mean()) / \
                               features['close'].rolling(5).std()
        features['z_score_20'] = (features['close'] - features['close'].rolling(20).mean()) / \
                                features['close'].rolling(20).std()
        
        # Percentile features
        features['percentile_5'] = features['close'].rolling(20).quantile(0.05)
        features['percentile_95'] = features['close'].rolling(20).quantile(0.95)
        features['percentile_position'] = (features['close'] - features['percentile_5']) / \
                                        (features['percentile_95'] - features['percentile_5'])
        
        # Autocorrelation features
        for lag in [1, 5, 10]:
            features[f'autocorr_{lag}'] = features['returns'].rolling(20).apply(
                lambda x: x.autocorr(lag=lag)
            )
        
        return features
    
    def calculate_fourier_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate Fourier transform features"""
        features = data.copy()
        
        # FFT features
        for window in [20, 50]:
            fft_features = []
            for i in range(window, len(data)):
                window_data = data['close'].iloc[i-window:i].values
                fft = np.fft.fft(window_data)
                # Extract dominant frequencies
                dominant_freq = np.argmax(np.abs(fft[1:window//2])) + 1
                fft_features.append(dominant_freq)
            
            # Pad with NaN for initial values
            fft_features = [np.nan] * window + fft_features
            features[f'dominant_freq_{window}'] = fft_features
        
        return features


class FeatureEngineeringPipeline:
    """Complete feature engineering pipeline"""
    
    def __init__(self, config: FeatureConfig):
        self.config = config
        self.technical_engineer = TechnicalFeatureEngineer(config)
        self.fundamental_engineer = FundamentalFeatureEngineer(config)
        self.alternative_engineer = AlternativeDataFeatureEngineer(config)
        self.quantum_engineer = QuantumFeatureEngineer(config)
        self.statistical_engineer = StatisticalFeatureEngineer(config)
        
        self.scaler = StandardScaler()
        self.feature_names = []
    
    def create_features(self, data: pd.DataFrame, text_data: List[str] = None) -> pd.DataFrame:
        """Create comprehensive feature set"""
        features = data.copy()
        
        # Technical features
        if FeatureType.TECHNICAL in self.config.feature_types:
            logger.info("Calculating technical features...")
            features = self.technical_engineer.calculate_technical_features(features)
            features = self.technical_engineer.calculate_advanced_features(features)
        
        # Fundamental features
        if FeatureType.FUNDAMENTAL in self.config.feature_types:
            logger.info("Calculating fundamental features...")
            features = self.fundamental_engineer.calculate_fundamental_features(features)
            features = self.fundamental_engineer.calculate_valuation_features(features)
        
        # Alternative data features
        if FeatureType.ALTERNATIVE in self.config.feature_types:
            logger.info("Calculating alternative data features...")
            features = self.alternative_engineer.calculate_social_media_features(features)
            features = self.alternative_engineer.calculate_economic_features(features)
            
            if text_data:
                sentiment_features = self.alternative_engineer.calculate_sentiment_features(text_data)
                features = pd.concat([features, sentiment_features], axis=1)
        
        # Statistical features
        if FeatureType.STATISTICAL in self.config.feature_types:
            logger.info("Calculating statistical features...")
            features = self.statistical_engineer.calculate_statistical_features(features)
            features = self.statistical_engineer.calculate_fourier_features(features)
        
        # Quantum features
        if FeatureType.QUANTUM in self.config.feature_types:
            logger.info("Calculating quantum features...")
            # Prepare data for quantum features
            numeric_features = features.select_dtypes(include=[np.number]).fillna(0)
            quantum_features = self.quantum_engineer.create_quantum_features(numeric_features.values)
            
            # Add quantum features to dataframe
            quantum_df = pd.DataFrame(
                quantum_features,
                columns=[f'quantum_feature_{i}' for i in range(quantum_features.shape[1])],
                index=features.index
            )
            features = pd.concat([features, quantum_df], axis=1)
        
        # Clean up features
        features = self._clean_features(features)
        
        # Store feature names
        self.feature_names = features.columns.tolist()
        
        logger.info(f"Feature engineering completed. Total features: {len(self.feature_names)}")
        
        return features
    
    def _clean_features(self, features: pd.DataFrame) -> pd.DataFrame:
        """Clean and preprocess features"""
        # Remove infinite values
        features = features.replace([np.inf, -np.inf], np.nan)
        
        # Fill missing values
        features = features.fillna(method='ffill').fillna(method='bfill').fillna(0)
        
        # Remove constant features
        constant_features = features.columns[features.nunique() == 1]
        if len(constant_features) > 0:
            logger.info(f"Removing {len(constant_features)} constant features")
            features = features.drop(columns=constant_features)
        
        # Remove highly correlated features
        correlation_matrix = features.corr().abs()
        upper_triangle = correlation_matrix.where(
            np.triu(np.ones(correlation_matrix.shape), k=1).astype(bool)
        )
        high_correlation_features = [
            column for column in upper_triangle.columns 
            if any(upper_triangle[column] > 0.95)
        ]
        
        if len(high_correlation_features) > 0:
            logger.info(f"Removing {len(high_correlation_features)} highly correlated features")
            features = features.drop(columns=high_correlation_features)
        
        return features
    
    def select_features(self, features: pd.DataFrame, target: pd.Series, 
                       method: str = 'mutual_info', k: int = None) -> pd.DataFrame:
        """Select most important features"""
        if k is None:
            k = self.config.feature_selection_k
        
        # Prepare data
        X = features.select_dtypes(include=[np.number]).fillna(0)
        y = target.fillna(0)
        
        # Feature selection
        if method == 'mutual_info':
            selector = SelectKBest(score_func=mutual_info_regression, k=min(k, X.shape[1]))
        elif method == 'f_regression':
            selector = SelectKBest(score_func=f_regression, k=min(k, X.shape[1]))
        else:
            raise ValueError(f"Unsupported feature selection method: {method}")
        
        # Fit and transform
        X_selected = selector.fit_transform(X, y)
        selected_features = X.columns[selector.get_support()].tolist()
        
        logger.info(f"Selected {len(selected_features)} features using {method}")
        
        return features[selected_features]
    
    def scale_features(self, features: pd.DataFrame, fit: bool = True) -> pd.DataFrame:
        """Scale features"""
        numeric_features = features.select_dtypes(include=[np.number])
        
        if fit:
            scaled_features = self.scaler.fit_transform(numeric_features)
        else:
            scaled_features = self.scaler.transform(numeric_features)
        
        scaled_df = pd.DataFrame(
            scaled_features,
            columns=numeric_features.columns,
            index=features.index
        )
        
        # Add back non-numeric features
        non_numeric_features = features.select_dtypes(exclude=[np.number])
        if not non_numeric_features.empty:
            scaled_df = pd.concat([scaled_df, non_numeric_features], axis=1)
        
        return scaled_df
    
    def get_feature_importance(self, model) -> Dict[str, float]:
        """Get feature importance from trained model"""
        if hasattr(model, 'feature_importances_'):
            importance_dict = dict(zip(self.feature_names, model.feature_importances_))
            return dict(sorted(importance_dict.items(), key=lambda x: x[1], reverse=True))
        else:
            logger.warning("Model does not have feature_importances_ attribute")
            return {}


# Global feature engineering pipeline
feature_pipeline = FeatureEngineeringPipeline(FeatureConfig(
    feature_types=[FeatureType.TECHNICAL, FeatureType.FUNDAMENTAL, FeatureType.ALTERNATIVE, FeatureType.QUANTUM, FeatureType.STATISTICAL],
    quantum_qubits=4,
    pca_components=10,
    feature_selection_k=20
)) 