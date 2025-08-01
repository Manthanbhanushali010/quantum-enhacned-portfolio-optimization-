"""
Classical Machine Learning Models for Portfolio Optimization

This module implements classical ML models including:
- LSTM networks for time series forecasting
- Random Forest for risk factor modeling
- Gradient Boosting for return prediction
- Ensemble methods combining quantum and classical models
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

# Classical ML Libraries
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.ensemble import GradientBoostingRegressor, GradientBoostingClassifier
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.svm import SVR, SVC
from sklearn.neural_network import MLPRegressor, MLPClassifier
from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.metrics import classification_report, confusion_matrix

# Deep Learning
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau

# Time Series Analysis
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.stattools import adfuller
from statsmodels.tsa.seasonal import seasonal_decompose

# Feature Engineering
import ta
from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.volatility import BollingerBands
from ta.volume import VolumeWeightedAveragePrice

logger = structlog.get_logger()


class ClassicalModelType(Enum):
    """Types of classical machine learning models"""
    LSTM = "lstm"
    RANDOM_FOREST = "random_forest"
    GRADIENT_BOOSTING = "gradient_boosting"
    LINEAR_REGRESSION = "linear_regression"
    SUPPORT_VECTOR_MACHINE = "support_vector_machine"
    NEURAL_NETWORK = "neural_network"
    ARIMA = "arima"
    ENSEMBLE = "ensemble"


@dataclass
class ClassicalModelConfig:
    """Configuration for classical machine learning models"""
    model_type: ClassicalModelType
    input_dim: int
    output_dim: int
    hidden_layers: List[int] = None
    learning_rate: float = 0.001
    batch_size: int = 32
    epochs: int = 100
    validation_split: float = 0.2
    random_state: int = 42
    n_estimators: int = 100
    max_depth: int = 10
    min_samples_split: int = 2
    min_samples_leaf: int = 1


@dataclass
class ModelMetrics:
    """Model performance metrics"""
    mse: float
    mae: float
    rmse: float
    r2_score: float
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    training_time: float
    inference_time: float
    model_size: int


class LSTMModel:
    """LSTM Neural Network for time series forecasting"""
    
    def __init__(self, config: ClassicalModelConfig):
        self.config = config
        self.model = None
        self.scaler = MinMaxScaler()
        self.is_trained = False
        self.sequence_length = 60  # Number of time steps to look back
        
        logger.info(f"LSTM model initialized with {config.input_dim} input dimensions")
    
    def prepare_sequences(self, data: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare sequences for LSTM training"""
        X, y = [], []
        
        for i in range(self.sequence_length, len(data)):
            X.append(data[i-self.sequence_length:i])
            y.append(data[i])
        
        return np.array(X), np.array(y)
    
    def build_model(self, input_shape: Tuple[int, int]) -> Sequential:
        """Build LSTM model architecture"""
        model = Sequential([
            LSTM(units=50, return_sequences=True, input_shape=input_shape),
            Dropout(0.2),
            BatchNormalization(),
            
            LSTM(units=50, return_sequences=True),
            Dropout(0.2),
            BatchNormalization(),
            
            LSTM(units=50, return_sequences=False),
            Dropout(0.2),
            BatchNormalization(),
            
            Dense(units=25),
            Dropout(0.2),
            
            Dense(units=self.config.output_dim)
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=self.config.learning_rate),
            loss='mse',
            metrics=['mae']
        )
        
        return model
    
    def train(self, X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
        """Train the LSTM model"""
        start_time = datetime.now()
        
        try:
            # Scale the data
            X_scaled = self.scaler.fit_transform(X)
            
            # Prepare sequences
            X_seq, y_seq = self.prepare_sequences(X_scaled)
            
            # Split data
            X_train, X_val, y_train, y_val = train_test_split(
                X_seq, y_seq, test_size=self.config.validation_split, random_state=self.config.random_state
            )
            
            # Build model
            self.model = self.build_model((X_train.shape[1], X_train.shape[2]))
            
            # Callbacks
            callbacks = [
                EarlyStopping(patience=10, restore_best_weights=True),
                ReduceLROnPlateau(patience=5, factor=0.5)
            ]
            
            # Train model
            history = self.model.fit(
                X_train, y_train,
                validation_data=(X_val, y_val),
                epochs=self.config.epochs,
                batch_size=self.config.batch_size,
                callbacks=callbacks,
                verbose=0
            )
            
            self.is_trained = True
            training_time = (datetime.now() - start_time).total_seconds()
            
            # Calculate metrics
            y_pred = self.predict(X)
            mse = mean_squared_error(y, y_pred)
            mae = mean_absolute_error(y, y_pred)
            r2 = r2_score(y, y_pred)
            
            logger.info(f"LSTM model trained successfully. MSE: {mse:.6f}, R²: {r2:.4f}")
            
            return {
                'mse': mse,
                'mae': mae,
                'r2_score': r2,
                'training_time': training_time,
                'epochs_trained': len(history.history['loss']),
                'status': 'success'
            }
            
        except Exception as e:
            logger.error(f"Error training LSTM model: {e}")
            return {
                'mse': float('inf'),
                'mae': float('inf'),
                'r2_score': 0.0,
                'training_time': 0.0,
                'status': 'error',
                'error': str(e)
            }
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make predictions using the LSTM model"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            # Scale input
            X_scaled = self.scaler.transform(X)
            
            # Prepare sequences for prediction
            if len(X_scaled) < self.sequence_length:
                # Pad with zeros if not enough data
                padding = np.zeros((self.sequence_length - len(X_scaled), X_scaled.shape[1]))
                X_scaled = np.vstack([padding, X_scaled])
            
            # Create sequences
            X_seq = []
            for i in range(self.sequence_length, len(X_scaled) + 1):
                X_seq.append(X_scaled[i-self.sequence_length:i])
            
            X_seq = np.array(X_seq)
            
            # Make predictions
            predictions_scaled = self.model.predict(X_seq, verbose=0)
            
            # Inverse transform
            predictions = self.scaler.inverse_transform(predictions_scaled)
            
            return predictions.flatten()
            
        except Exception as e:
            logger.error(f"Error making predictions: {e}")
            return np.zeros(len(X))


class RandomForestModel:
    """Random Forest for risk factor modeling and classification"""
    
    def __init__(self, config: ClassicalModelConfig, task: str = 'regression'):
        self.config = config
        self.task = task
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        
        if task == 'regression':
            self.model = RandomForestRegressor(
                n_estimators=config.n_estimators,
                max_depth=config.max_depth,
                min_samples_split=config.min_samples_split,
                min_samples_leaf=config.min_samples_leaf,
                random_state=config.random_state,
                n_jobs=-1
            )
        else:
            self.model = RandomForestClassifier(
                n_estimators=config.n_estimators,
                max_depth=config.max_depth,
                min_samples_split=config.min_samples_split,
                min_samples_leaf=config.min_samples_leaf,
                random_state=config.random_state,
                n_jobs=-1
            )
        
        logger.info(f"Random Forest model initialized for {task} task")
    
    def train(self, X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
        """Train the Random Forest model"""
        start_time = datetime.now()
        
        try:
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Train model
            self.model.fit(X_scaled, y)
            self.is_trained = True
            training_time = (datetime.now() - start_time).total_seconds()
            
            # Calculate metrics
            y_pred = self.predict(X)
            
            if self.task == 'regression':
                mse = mean_squared_error(y, y_pred)
                mae = mean_absolute_error(y, y_pred)
                r2 = r2_score(y, y_pred)
                
                logger.info(f"Random Forest trained successfully. MSE: {mse:.6f}, R²: {r2:.4f}")
                
                return {
                    'mse': mse,
                    'mae': mae,
                    'r2_score': r2,
                    'training_time': training_time,
                    'feature_importance': self.model.feature_importances_.tolist(),
                    'status': 'success'
                }
            else:
                accuracy = accuracy_score(y, y_pred)
                precision = precision_score(y, y_pred, average='weighted')
                recall = recall_score(y, y_pred, average='weighted')
                f1 = f1_score(y, y_pred, average='weighted')
                
                logger.info(f"Random Forest trained successfully. Accuracy: {accuracy:.4f}")
                
                return {
                    'accuracy': accuracy,
                    'precision': precision,
                    'recall': recall,
                    'f1_score': f1,
                    'training_time': training_time,
                    'feature_importance': self.model.feature_importances_.tolist(),
                    'status': 'success'
                }
            
        except Exception as e:
            logger.error(f"Error training Random Forest: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make predictions using the Random Forest model"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            X_scaled = self.scaler.transform(X)
            return self.model.predict(X_scaled)
        except Exception as e:
            logger.error(f"Error making predictions: {e}")
            return np.zeros(len(X))
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Get prediction probabilities (for classification)"""
        if not self.is_trained or self.task != 'classification':
            raise ValueError("Model must be trained for classification to get probabilities")
        
        try:
            X_scaled = self.scaler.transform(X)
            return self.model.predict_proba(X_scaled)
        except Exception as e:
            logger.error(f"Error getting prediction probabilities: {e}")
            return np.zeros((len(X), 2))
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance scores"""
        if not self.is_trained:
            raise ValueError("Model must be trained to get feature importance")
        
        return dict(enumerate(self.model.feature_importances_))


class GradientBoostingModel:
    """Gradient Boosting for return prediction"""
    
    def __init__(self, config: ClassicalModelConfig, task: str = 'regression'):
        self.config = config
        self.task = task
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        
        if task == 'regression':
            self.model = GradientBoostingRegressor(
                n_estimators=config.n_estimators,
                learning_rate=config.learning_rate,
                max_depth=config.max_depth,
                min_samples_split=config.min_samples_split,
                min_samples_leaf=config.min_samples_leaf,
                random_state=config.random_state
            )
        else:
            self.model = GradientBoostingClassifier(
                n_estimators=config.n_estimators,
                learning_rate=config.learning_rate,
                max_depth=config.max_depth,
                min_samples_split=config.min_samples_split,
                min_samples_leaf=config.min_samples_leaf,
                random_state=config.random_state
            )
        
        logger.info(f"Gradient Boosting model initialized for {task} task")
    
    def train(self, X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
        """Train the Gradient Boosting model"""
        start_time = datetime.now()
        
        try:
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Train model
            self.model.fit(X_scaled, y)
            self.is_trained = True
            training_time = (datetime.now() - start_time).total_seconds()
            
            # Calculate metrics
            y_pred = self.predict(X)
            
            if self.task == 'regression':
                mse = mean_squared_error(y, y_pred)
                mae = mean_absolute_error(y, y_pred)
                r2 = r2_score(y, y_pred)
                
                logger.info(f"Gradient Boosting trained successfully. MSE: {mse:.6f}, R²: {r2:.4f}")
                
                return {
                    'mse': mse,
                    'mae': mae,
                    'r2_score': r2,
                    'training_time': training_time,
                    'feature_importance': self.model.feature_importances_.tolist(),
                    'status': 'success'
                }
            else:
                accuracy = accuracy_score(y, y_pred)
                precision = precision_score(y, y_pred, average='weighted')
                recall = recall_score(y, y_pred, average='weighted')
                f1 = f1_score(y, y_pred, average='weighted')
                
                logger.info(f"Gradient Boosting trained successfully. Accuracy: {accuracy:.4f}")
                
                return {
                    'accuracy': accuracy,
                    'precision': precision,
                    'recall': recall,
                    'f1_score': f1,
                    'training_time': training_time,
                    'feature_importance': self.model.feature_importances_.tolist(),
                    'status': 'success'
                }
            
        except Exception as e:
            logger.error(f"Error training Gradient Boosting: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make predictions using the Gradient Boosting model"""
        if not self.is_trained:
            raise ValueError("Model must be trained before making predictions")
        
        try:
            X_scaled = self.scaler.transform(X)
            return self.model.predict(X_scaled)
        except Exception as e:
            logger.error(f"Error making predictions: {e}")
            return np.zeros(len(X))
    
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Get prediction probabilities (for classification)"""
        if not self.is_trained or self.task != 'classification':
            raise ValueError("Model must be trained for classification to get probabilities")
        
        try:
            X_scaled = self.scaler.transform(X)
            return self.model.predict_proba(X_scaled)
        except Exception as e:
            logger.error(f"Error getting prediction probabilities: {e}")
            return np.zeros((len(X), 2))


class EnsembleModel:
    """Ensemble method combining quantum and classical models"""
    
    def __init__(self, models: List[Any], weights: List[float] = None):
        self.models = models
        self.weights = weights if weights else [1.0 / len(models)] * len(models)
        self.is_trained = False
        
        if len(self.weights) != len(models):
            raise ValueError("Number of weights must match number of models")
        
        logger.info(f"Ensemble model initialized with {len(models)} models")
    
    def train(self, X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
        """Train all models in the ensemble"""
        start_time = datetime.now()
        
        try:
            # Train all models
            for model in self.models:
                if hasattr(model, 'train'):
                    model.train(X, y)
                elif hasattr(model, 'fit'):
                    model.fit(X, y)
            
            self.is_trained = True
            training_time = (datetime.now() - start_time).total_seconds()
            
            # Calculate ensemble predictions
            y_pred = self.predict(X)
            
            # Calculate metrics
            mse = mean_squared_error(y, y_pred)
            mae = mean_absolute_error(y, y_pred)
            r2 = r2_score(y, y_pred)
            
            logger.info(f"Ensemble model trained successfully. MSE: {mse:.6f}, R²: {r2:.4f}")
            
            return {
                'mse': mse,
                'mae': mae,
                'r2_score': r2,
                'training_time': training_time,
                'num_models': len(self.models),
                'status': 'success'
            }
            
        except Exception as e:
            logger.error(f"Error training ensemble model: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """Make ensemble predictions"""
        if not self.is_trained:
            raise ValueError("Models must be trained before making predictions")
        
        try:
            predictions = []
            
            for model in self.models:
                if hasattr(model, 'predict'):
                    pred = model.predict(X)
                    predictions.append(pred)
            
            # Weighted average of predictions
            ensemble_pred = np.zeros_like(predictions[0])
            for pred, weight in zip(predictions, self.weights):
                ensemble_pred += weight * pred
            
            return ensemble_pred
            
        except Exception as e:
            logger.error(f"Error making ensemble predictions: {e}")
            return np.zeros(len(X))
    
    def get_model_contributions(self, X: np.ndarray) -> Dict[str, np.ndarray]:
        """Get individual model contributions to ensemble prediction"""
        if not self.is_trained:
            raise ValueError("Models must be trained before getting contributions")
        
        contributions = {}
        
        for i, model in enumerate(self.models):
            if hasattr(model, 'predict'):
                pred = model.predict(X)
                contributions[f'model_{i}'] = pred * self.weights[i]
        
        return contributions


class ClassicalMLModelManager:
    """Manager for classical machine learning models"""
    
    def __init__(self):
        self.models = {}
        self.model_performance = {}
        self.feature_importance = {}
    
    def create_model(self, model_type: ClassicalModelType, config: ClassicalModelConfig, 
                    task: str = 'regression') -> str:
        """Create a new classical ML model"""
        model_id = f"{model_type.value}_{task}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        if model_type == ClassicalModelType.LSTM:
            self.models[model_id] = LSTMModel(config)
        elif model_type == ClassicalModelType.RANDOM_FOREST:
            self.models[model_id] = RandomForestModel(config, task)
        elif model_type == ClassicalModelType.GRADIENT_BOOSTING:
            self.models[model_id] = GradientBoostingModel(config, task)
        else:
            raise ValueError(f"Unsupported model type: {model_type}")
        
        logger.info(f"Created {model_type.value} model with ID: {model_id}")
        return model_id
    
    def train_model(self, model_id: str, X: np.ndarray, y: np.ndarray) -> Dict[str, Any]:
        """Train a classical ML model"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
        
        model = self.models[model_id]
        result = model.train(X, y)
        
        # Store performance metrics
        if result['status'] == 'success':
            self.model_performance[model_id] = result
            
            # Store feature importance if available
            if 'feature_importance' in result:
                self.feature_importance[model_id] = result['feature_importance']
        
        return result
    
    def predict(self, model_id: str, X: np.ndarray) -> np.ndarray:
        """Make predictions using a classical ML model"""
        if model_id not in self.models:
            raise ValueError(f"Model {model_id} not found")
        
        return self.models[model_id].predict(X)
    
    def get_feature_importance(self, model_id: str) -> Dict[str, float]:
        """Get feature importance for a model"""
        if model_id not in self.feature_importance:
            raise ValueError(f"Feature importance not available for model {model_id}")
        
        return self.feature_importance[model_id]
    
    def create_ensemble(self, model_ids: List[str], weights: List[float] = None) -> str:
        """Create an ensemble model"""
        models = [self.models[model_id] for model_id in model_ids]
        ensemble = EnsembleModel(models, weights)
        
        ensemble_id = f"ensemble_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.models[ensemble_id] = ensemble
        
        logger.info(f"Created ensemble model with ID: {ensemble_id}")
        return ensemble_id
    
    def list_models(self) -> List[str]:
        """List all available models"""
        return list(self.models.keys())
    
    def delete_model(self, model_id: str):
        """Delete a model"""
        if model_id in self.models:
            del self.models[model_id]
            if model_id in self.model_performance:
                del self.model_performance[model_id]
            if model_id in self.feature_importance:
                del self.feature_importance[model_id]
            logger.info(f"Deleted model: {model_id}")
        else:
            raise ValueError(f"Model {model_id} not found")


# Global model manager instance
classical_ml_manager = ClassicalMLModelManager() 