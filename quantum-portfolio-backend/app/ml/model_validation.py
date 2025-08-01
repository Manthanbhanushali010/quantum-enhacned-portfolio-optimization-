"""
Model Validation and Performance Monitoring

This module implements comprehensive model validation including:
- Cross-validation and holdout testing
- Performance metrics calculation
- Model drift detection
- Explainability and interpretability
- Performance monitoring and alerting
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

# Validation and Metrics
from sklearn.model_selection import cross_val_score, TimeSeriesSplit, StratifiedKFold
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.metrics import roc_auc_score, log_loss, confusion_matrix
from sklearn.metrics import classification_report, roc_curve, precision_recall_curve

# Explainability
import shap
import lime
import lime.lime_tabular
from eli5 import show_weights, show_prediction

# Statistical Analysis
from scipy import stats
from scipy.stats import ks_2samp, chi2_contingency
import matplotlib.pyplot as plt
import seaborn as sns

# Performance Monitoring
from prometheus_client import Counter, Histogram, Gauge, Summary
import psutil
import time

logger = structlog.get_logger()


class ValidationType(Enum):
    """Types of model validation"""
    CROSS_VALIDATION = "cross_validation"
    HOLDOUT = "holdout"
    TIME_SERIES = "time_series"
    STRATIFIED = "stratified"
    BOOTSTRAP = "bootstrap"


@dataclass
class ValidationConfig:
    """Configuration for model validation"""
    validation_type: ValidationType
    cv_folds: int = 5
    test_size: float = 0.2
    random_state: int = 42
    time_series_splits: int = 5
    bootstrap_samples: int = 1000
    confidence_level: float = 0.95


@dataclass
class ValidationResults:
    """Model validation results"""
    model_name: str
    validation_type: ValidationType
    metrics: Dict[str, float]
    confidence_intervals: Dict[str, Tuple[float, float]]
    feature_importance: Dict[str, float]
    predictions: np.ndarray
    actual_values: np.ndarray
    validation_time: float
    created_at: datetime


class ModelValidator:
    """Comprehensive model validation"""
    
    def __init__(self, config: ValidationConfig):
        self.config = config
        self.validation_results = {}
        
        logger.info(f"Model validator initialized with {config.validation_type.value}")
    
    def validate_model(self, model: Any, X: np.ndarray, y: np.ndarray, 
                      model_name: str = "model") -> ValidationResults:
        """Validate model using specified validation strategy"""
        start_time = time.time()
        
        try:
            if self.config.validation_type == ValidationType.CROSS_VALIDATION:
                return self._cross_validation(model, X, y, model_name)
            elif self.config.validation_type == ValidationType.HOLDOUT:
                return self._holdout_validation(model, X, y, model_name)
            elif self.config.validation_type == ValidationType.TIME_SERIES:
                return self._time_series_validation(model, X, y, model_name)
            elif self.config.validation_type == ValidationType.STRATIFIED:
                return self._stratified_validation(model, X, y, model_name)
            elif self.config.validation_type == ValidationType.BOOTSTRAP:
                return self._bootstrap_validation(model, X, y, model_name)
            else:
                raise ValueError(f"Unsupported validation type: {self.config.validation_type}")
                
        except Exception as e:
            logger.error(f"Error validating model: {e}")
            raise
    
    def _cross_validation(self, model: Any, X: np.ndarray, y: np.ndarray, 
                         model_name: str) -> ValidationResults:
        """Cross-validation"""
        from sklearn.model_selection import cross_val_predict
        
        # Perform cross-validation
        cv_scores = cross_val_score(model, X, y, cv=self.config.cv_folds, scoring='neg_mean_squared_error')
        predictions = cross_val_predict(model, X, y, cv=self.config.cv_folds)
        
        # Calculate metrics
        metrics = self._calculate_metrics(y, predictions)
        confidence_intervals = self._calculate_confidence_intervals(cv_scores)
        feature_importance = self._get_feature_importance(model, X, y)
        
        validation_time = time.time() - start_time
        
        return ValidationResults(
            model_name=model_name,
            validation_type=self.config.validation_type,
            metrics=metrics,
            confidence_intervals=confidence_intervals,
            feature_importance=feature_importance,
            predictions=predictions,
            actual_values=y,
            validation_time=validation_time,
            created_at=datetime.now()
        )
    
    def _holdout_validation(self, model: Any, X: np.ndarray, y: np.ndarray, 
                           model_name: str) -> ValidationResults:
        """Holdout validation"""
        from sklearn.model_selection import train_test_split
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=self.config.test_size, random_state=self.config.random_state
        )
        
        # Train and predict
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        
        # Calculate metrics
        metrics = self._calculate_metrics(y_test, predictions)
        confidence_intervals = self._calculate_bootstrap_confidence_intervals(y_test, predictions)
        feature_importance = self._get_feature_importance(model, X_train, y_train)
        
        validation_time = time.time() - start_time
        
        return ValidationResults(
            model_name=model_name,
            validation_type=self.config.validation_type,
            metrics=metrics,
            confidence_intervals=confidence_intervals,
            feature_importance=feature_importance,
            predictions=predictions,
            actual_values=y_test,
            validation_time=validation_time,
            created_at=datetime.now()
        )
    
    def _time_series_validation(self, model: Any, X: np.ndarray, y: np.ndarray, 
                               model_name: str) -> ValidationResults:
        """Time series validation"""
        tscv = TimeSeriesSplit(n_splits=self.config.time_series_splits)
        
        predictions = []
        actual_values = []
        
        for train_idx, test_idx in tscv.split(X):
            X_train, X_test = X[train_idx], X[test_idx]
            y_train, y_test = y[train_idx], y[test_idx]
            
            # Train and predict
            model.fit(X_train, y_train)
            pred = model.predict(X_test)
            
            predictions.extend(pred)
            actual_values.extend(y_test)
        
        predictions = np.array(predictions)
        actual_values = np.array(actual_values)
        
        # Calculate metrics
        metrics = self._calculate_metrics(actual_values, predictions)
        confidence_intervals = self._calculate_bootstrap_confidence_intervals(actual_values, predictions)
        feature_importance = self._get_feature_importance(model, X, y)
        
        validation_time = time.time() - start_time
        
        return ValidationResults(
            model_name=model_name,
            validation_type=self.config.validation_type,
            metrics=metrics,
            confidence_intervals=confidence_intervals,
            feature_importance=feature_importance,
            predictions=predictions,
            actual_values=actual_values,
            validation_time=validation_time,
            created_at=datetime.now()
        )
    
    def _stratified_validation(self, model: Any, X: np.ndarray, y: np.ndarray, 
                              model_name: str) -> ValidationResults:
        """Stratified validation for classification"""
        skf = StratifiedKFold(n_splits=self.config.cv_folds, shuffle=True, 
                             random_state=self.config.random_state)
        
        predictions = []
        actual_values = []
        
        for train_idx, test_idx in skf.split(X, y):
            X_train, X_test = X[train_idx], X[test_idx]
            y_train, y_test = y[train_idx], y[test_idx]
            
            # Train and predict
            model.fit(X_train, y_train)
            pred = model.predict(X_test)
            
            predictions.extend(pred)
            actual_values.extend(y_test)
        
        predictions = np.array(predictions)
        actual_values = np.array(actual_values)
        
        # Calculate metrics
        metrics = self._calculate_metrics(actual_values, predictions)
        confidence_intervals = self._calculate_bootstrap_confidence_intervals(actual_values, predictions)
        feature_importance = self._get_feature_importance(model, X, y)
        
        validation_time = time.time() - start_time
        
        return ValidationResults(
            model_name=model_name,
            validation_type=self.config.validation_type,
            metrics=metrics,
            confidence_intervals=confidence_intervals,
            feature_importance=feature_importance,
            predictions=predictions,
            actual_values=actual_values,
            validation_time=validation_time,
            created_at=datetime.now()
        )
    
    def _bootstrap_validation(self, model: Any, X: np.ndarray, y: np.ndarray, 
                             model_name: str) -> ValidationResults:
        """Bootstrap validation"""
        bootstrap_metrics = []
        predictions = []
        actual_values = []
        
        for i in range(self.config.bootstrap_samples):
            # Bootstrap sample
            indices = np.random.choice(len(X), len(X), replace=True)
            X_boot, y_boot = X[indices], y[indices]
            
            # Train and predict
            model.fit(X_boot, y_boot)
            pred = model.predict(X)
            
            # Calculate metrics for this bootstrap sample
            metrics = self._calculate_metrics(y, pred)
            bootstrap_metrics.append(metrics)
            
            if i == 0:  # Store predictions from first bootstrap
                predictions = pred
                actual_values = y
        
        # Aggregate metrics
        aggregated_metrics = {}
        for metric_name in bootstrap_metrics[0].keys():
            values = [m[metric_name] for m in bootstrap_metrics]
            aggregated_metrics[metric_name] = np.mean(values)
        
        # Calculate confidence intervals
        confidence_intervals = {}
        for metric_name in bootstrap_metrics[0].keys():
            values = [m[metric_name] for m in bootstrap_metrics]
            lower = np.percentile(values, (1 - self.config.confidence_level) / 2 * 100)
            upper = np.percentile(values, (1 + self.config.confidence_level) / 2 * 100)
            confidence_intervals[metric_name] = (lower, upper)
        
        feature_importance = self._get_feature_importance(model, X, y)
        validation_time = time.time() - start_time
        
        return ValidationResults(
            model_name=model_name,
            validation_type=self.config.validation_type,
            metrics=aggregated_metrics,
            confidence_intervals=confidence_intervals,
            feature_importance=feature_importance,
            predictions=predictions,
            actual_values=actual_values,
            validation_time=validation_time,
            created_at=datetime.now()
        )
    
    def _calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
        """Calculate comprehensive performance metrics"""
        metrics = {}
        
        # Regression metrics
        metrics['mse'] = mean_squared_error(y_true, y_pred)
        metrics['rmse'] = np.sqrt(metrics['mse'])
        metrics['mae'] = mean_absolute_error(y_true, y_pred)
        metrics['r2_score'] = r2_score(y_true, y_pred)
        metrics['mape'] = np.mean(np.abs((y_true - y_pred) / y_true)) * 100
        
        # Classification metrics (if applicable)
        if len(np.unique(y_true)) <= 10:  # Assume classification for small number of unique values
            metrics['accuracy'] = accuracy_score(y_true, y_pred)
            metrics['precision'] = precision_score(y_true, y_pred, average='weighted')
            metrics['recall'] = recall_score(y_true, y_pred, average='weighted')
            metrics['f1_score'] = f1_score(y_true, y_pred, average='weighted')
            
            # ROC AUC (if binary classification)
            if len(np.unique(y_true)) == 2:
                try:
                    metrics['roc_auc'] = roc_auc_score(y_true, y_pred)
                except:
                    metrics['roc_auc'] = 0.5
        
        return metrics
    
    def _calculate_confidence_intervals(self, scores: np.ndarray) -> Dict[str, Tuple[float, float]]:
        """Calculate confidence intervals for cross-validation scores"""
        mean_score = np.mean(scores)
        std_score = np.std(scores)
        
        # 95% confidence interval
        confidence_interval = stats.t.interval(
            self.config.confidence_level, 
            len(scores) - 1, 
            loc=mean_score, 
            scale=std_score / np.sqrt(len(scores))
        )
        
        return {'cv_score': confidence_interval}
    
    def _calculate_bootstrap_confidence_intervals(self, y_true: np.ndarray, 
                                                y_pred: np.ndarray) -> Dict[str, Tuple[float, float]]:
        """Calculate bootstrap confidence intervals"""
        bootstrap_metrics = []
        
        for _ in range(1000):
            indices = np.random.choice(len(y_true), len(y_true), replace=True)
            y_true_boot, y_pred_boot = y_true[indices], y_pred[indices]
            
            metrics = self._calculate_metrics(y_true_boot, y_pred_boot)
            bootstrap_metrics.append(metrics)
        
        confidence_intervals = {}
        for metric_name in bootstrap_metrics[0].keys():
            values = [m[metric_name] for m in bootstrap_metrics]
            lower = np.percentile(values, (1 - self.config.confidence_level) / 2 * 100)
            upper = np.percentile(values, (1 + self.config.confidence_level) / 2 * 100)
            confidence_intervals[metric_name] = (lower, upper)
        
        return confidence_intervals
    
    def _get_feature_importance(self, model: Any, X: np.ndarray, y: np.ndarray) -> Dict[str, float]:
        """Get feature importance from model"""
        try:
            if hasattr(model, 'feature_importances_'):
                feature_names = [f'feature_{i}' for i in range(X.shape[1])]
                importance_dict = dict(zip(feature_names, model.feature_importances_))
                return dict(sorted(importance_dict.items(), key=lambda x: x[1], reverse=True))
            else:
                return {}
        except Exception as e:
            logger.warning(f"Could not extract feature importance: {e}")
            return {}


class ModelDriftDetector:
    """Model drift detection"""
    
    def __init__(self):
        self.baseline_data = None
        self.baseline_predictions = None
        self.drift_threshold = 0.05
        
        logger.info("Model drift detector initialized")
    
    def set_baseline(self, data: pd.DataFrame, predictions: np.ndarray):
        """Set baseline data and predictions"""
        self.baseline_data = data.copy()
        self.baseline_predictions = predictions.copy()
        
        logger.info(f"Set baseline with {len(data)} samples")
    
    def detect_drift(self, current_data: pd.DataFrame, current_predictions: np.ndarray) -> Dict[str, Any]:
        """Detect model drift"""
        if self.baseline_data is None:
            raise ValueError("Baseline data not set")
        
        drift_results = {}
        
        # Data drift detection
        drift_results['data_drift'] = self._detect_data_drift(current_data)
        
        # Prediction drift detection
        drift_results['prediction_drift'] = self._detect_prediction_drift(current_predictions)
        
        # Performance drift detection
        drift_results['performance_drift'] = self._detect_performance_drift(current_predictions)
        
        # Overall drift assessment
        drift_results['overall_drift'] = self._assess_overall_drift(drift_results)
        
        return drift_results
    
    def _detect_data_drift(self, current_data: pd.DataFrame) -> Dict[str, Any]:
        """Detect data distribution drift"""
        drift_results = {}
        
        for column in current_data.select_dtypes(include=[np.number]).columns:
            if column in self.baseline_data.columns:
                baseline_values = self.baseline_data[column].dropna()
                current_values = current_data[column].dropna()
                
                if len(baseline_values) > 0 and len(current_values) > 0:
                    # Kolmogorov-Smirnov test
                    ks_stat, ks_pvalue = ks_2samp(baseline_values, current_values)
                    
                    drift_results[column] = {
                        'ks_statistic': ks_stat,
                        'ks_pvalue': ks_pvalue,
                        'drift_detected': ks_pvalue < self.drift_threshold,
                        'baseline_mean': baseline_values.mean(),
                        'current_mean': current_values.mean(),
                        'baseline_std': baseline_values.std(),
                        'current_std': current_values.std()
                    }
        
        return drift_results
    
    def _detect_prediction_drift(self, current_predictions: np.ndarray) -> Dict[str, Any]:
        """Detect prediction distribution drift"""
        if self.baseline_predictions is None:
            return {}
        
        # Kolmogorov-Smirnov test on predictions
        ks_stat, ks_pvalue = ks_2samp(self.baseline_predictions, current_predictions)
        
        return {
            'ks_statistic': ks_stat,
            'ks_pvalue': ks_pvalue,
            'drift_detected': ks_pvalue < self.drift_threshold,
            'baseline_mean': self.baseline_predictions.mean(),
            'current_mean': current_predictions.mean(),
            'baseline_std': self.baseline_predictions.std(),
            'current_std': current_predictions.std()
        }
    
    def _detect_performance_drift(self, current_predictions: np.ndarray) -> Dict[str, Any]:
        """Detect performance drift (if actual values are available)"""
        # This would require actual values for current predictions
        # For now, return empty dict
        return {}
    
    def _assess_overall_drift(self, drift_results: Dict[str, Any]) -> Dict[str, Any]:
        """Assess overall drift status"""
        data_drift_count = sum(1 for result in drift_results['data_drift'].values() 
                              if result.get('drift_detected', False))
        total_features = len(drift_results['data_drift'])
        
        prediction_drift = drift_results['prediction_drift'].get('drift_detected', False)
        
        overall_drift = {
            'data_drift_ratio': data_drift_count / max(total_features, 1),
            'prediction_drift': prediction_drift,
            'overall_drift_detected': (data_drift_count / max(total_features, 1) > 0.3) or prediction_drift,
            'drift_severity': 'high' if data_drift_count / max(total_features, 1) > 0.5 else 'medium' if data_drift_count / max(total_features, 1) > 0.2 else 'low'
        }
        
        return overall_drift


class ModelExplainer:
    """Model explainability and interpretability"""
    
    def __init__(self):
        self.explainer = None
        self.feature_names = None
        
        logger.info("Model explainer initialized")
    
    def create_explainer(self, model: Any, X: np.ndarray, feature_names: List[str] = None):
        """Create SHAP explainer"""
        try:
            self.feature_names = feature_names or [f'feature_{i}' for i in range(X.shape[1])]
            
            # Create SHAP explainer based on model type
            if hasattr(model, 'predict_proba'):
                self.explainer = shap.TreeExplainer(model) if hasattr(model, 'feature_importances_') else shap.KernelExplainer(model.predict_proba, X[:100])
            else:
                self.explainer = shap.TreeExplainer(model) if hasattr(model, 'feature_importances_') else shap.KernelExplainer(model.predict, X[:100])
            
            logger.info("SHAP explainer created successfully")
            
        except Exception as e:
            logger.warning(f"Could not create SHAP explainer: {e}")
            self.explainer = None
    
    def explain_prediction(self, X: np.ndarray, sample_idx: int = 0) -> Dict[str, Any]:
        """Explain individual prediction"""
        if self.explainer is None:
            return {}
        
        try:
            # Get SHAP values
            shap_values = self.explainer.shap_values(X[sample_idx:sample_idx+1])
            
            # Create explanation
            explanation = {
                'feature_names': self.feature_names,
                'feature_values': X[sample_idx].tolist(),
                'shap_values': shap_values[0].tolist() if isinstance(shap_values, list) else shap_values.tolist(),
                'base_value': self.explainer.expected_value if hasattr(self.explainer, 'expected_value') else 0
            }
            
            return explanation
            
        except Exception as e:
            logger.error(f"Error explaining prediction: {e}")
            return {}
    
    def explain_global(self, X: np.ndarray, sample_size: int = 100) -> Dict[str, Any]:
        """Explain global model behavior"""
        if self.explainer is None:
            return {}
        
        try:
            # Sample data for global explanation
            sample_indices = np.random.choice(len(X), min(sample_size, len(X)), replace=False)
            X_sample = X[sample_indices]
            
            # Get SHAP values
            shap_values = self.explainer.shap_values(X_sample)
            
            # Calculate feature importance
            if isinstance(shap_values, list):
                shap_values = np.array(shap_values)
            
            feature_importance = np.mean(np.abs(shap_values), axis=0)
            
            explanation = {
                'feature_names': self.feature_names,
                'feature_importance': dict(zip(self.feature_names, feature_importance)),
                'sample_size': len(X_sample),
                'shap_values': shap_values.tolist()
            }
            
            return explanation
            
        except Exception as e:
            logger.error(f"Error creating global explanation: {e}")
            return {}
    
    def create_lime_explanation(self, model: Any, X: np.ndarray, sample_idx: int = 0) -> Dict[str, Any]:
        """Create LIME explanation"""
        try:
            # Create LIME explainer
            explainer = lime.lime_tabular.LimeTabularExplainer(
                X, 
                feature_names=self.feature_names,
                class_names=['class_0', 'class_1'],
                mode='regression' if len(np.unique(model.predict(X))) > 2 else 'classification'
            )
            
            # Explain prediction
            explanation = explainer.explain_instance(
                X[sample_idx], 
                model.predict_proba if hasattr(model, 'predict_proba') else model.predict,
                num_features=len(self.feature_names)
            )
            
            # Extract explanation
            lime_explanation = {
                'feature_names': [exp[0] for exp in explanation.as_list()],
                'feature_weights': [exp[1] for exp in explanation.as_list()],
                'prediction': explanation.predicted_value,
                'confidence': explanation.score
            }
            
            return lime_explanation
            
        except Exception as e:
            logger.error(f"Error creating LIME explanation: {e}")
            return {}


class PerformanceMonitor:
    """Performance monitoring and alerting"""
    
    def __init__(self):
        # Prometheus metrics
        self.prediction_counter = Counter('model_predictions_total', 'Total model predictions', ['model_name'])
        self.prediction_latency = Histogram('model_prediction_latency_seconds', 'Model prediction latency', ['model_name'])
        self.prediction_accuracy = Gauge('model_accuracy', 'Model accuracy', ['model_name'])
        self.model_memory_usage = Gauge('model_memory_bytes', 'Model memory usage', ['model_name'])
        self.data_drift_score = Gauge('data_drift_score', 'Data drift score', ['model_name'])
        
        self.alert_thresholds = {
            'accuracy_threshold': 0.8,
            'latency_threshold': 1.0,  # seconds
            'memory_threshold': 1024 * 1024 * 1024,  # 1GB
            'drift_threshold': 0.1
        }
        
        logger.info("Performance monitor initialized")
    
    def record_prediction(self, model_name: str, latency: float, accuracy: float = None):
        """Record prediction metrics"""
        self.prediction_counter.labels(model_name=model_name).inc()
        self.prediction_latency.labels(model_name=model_name).observe(latency)
        
        if accuracy is not None:
            self.prediction_accuracy.labels(model_name=model_name).set(accuracy)
        
        # Check for alerts
        self._check_alerts(model_name, latency, accuracy)
    
    def record_memory_usage(self, model_name: str, memory_bytes: int):
        """Record memory usage"""
        self.model_memory_usage.labels(model_name=model_name).set(memory_bytes)
    
    def record_drift_score(self, model_name: str, drift_score: float):
        """Record data drift score"""
        self.data_drift_score.labels(model_name=model_name).set(drift_score)
    
    def _check_alerts(self, model_name: str, latency: float, accuracy: float = None):
        """Check for performance alerts"""
        alerts = []
        
        if latency > self.alert_thresholds['latency_threshold']:
            alerts.append(f"High latency alert: {latency:.2f}s for model {model_name}")
        
        if accuracy is not None and accuracy < self.alert_thresholds['accuracy_threshold']:
            alerts.append(f"Low accuracy alert: {accuracy:.4f} for model {model_name}")
        
        # Log alerts
        for alert in alerts:
            logger.warning(alert)
    
    def get_performance_summary(self, model_name: str) -> Dict[str, Any]:
        """Get performance summary for a model"""
        # This would typically query Prometheus metrics
        # For now, return mock data
        return {
            'model_name': model_name,
            'total_predictions': 1000,
            'average_latency': 0.1,
            'current_accuracy': 0.85,
            'memory_usage_mb': 512,
            'drift_score': 0.05,
            'alerts': []
        }


# Global instances
model_validator = ModelValidator(ValidationConfig(validation_type=ValidationType.CROSS_VALIDATION))
drift_detector = ModelDriftDetector()
model_explainer = ModelExplainer()
performance_monitor = PerformanceMonitor() 