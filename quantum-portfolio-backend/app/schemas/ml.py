"""
Machine Learning Schemas

This module defines Pydantic models for ML-related API requests and responses.
"""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any, Union
from datetime import datetime
from enum import Enum


class ModelType(str, Enum):
    """Model types for quantum and classical ML"""
    # Quantum models
    QUANTUM_NEURAL_NETWORK = "quantum_neural_network"
    QUANTUM_SVM = "quantum_svm"
    QUANTUM_PCA = "quantum_pca"
    QUANTUM_RL = "quantum_rl"
    
    # Classical models
    LSTM = "lstm"
    RANDOM_FOREST = "random_forest"
    GRADIENT_BOOSTING = "gradient_boosting"
    XGBOOST = "xgboost"
    LIGHTGBM = "lightgbm"
    CATBOOST = "catboost"
    NEURAL_NETWORK = "neural_network"
    SVM = "svm"
    LINEAR_REGRESSION = "linear_regression"
    LOGISTIC_REGRESSION = "logistic_regression"


class FeatureType(str, Enum):
    """Feature engineering types"""
    TECHNICAL_INDICATORS = "technical_indicators"
    FUNDAMENTAL_ANALYSIS = "fundamental_analysis"
    ALTERNATIVE_DATA = "alternative_data"
    QUANTUM_FEATURES = "quantum_features"
    TEXT_FEATURES = "text_features"
    TIME_SERIES_FEATURES = "time_series_features"


class TaskType(str, Enum):
    """ML task types"""
    REGRESSION = "regression"
    CLASSIFICATION = "classification"
    TIME_SERIES_FORECASTING = "time_series_forecasting"
    ANOMALY_DETECTION = "anomaly_detection"
    CLUSTERING = "clustering"


class ModelTrainingRequest(BaseModel):
    """Request model for training ML models"""
    model_type: str = Field(..., description="Type of model to train")
    task: TaskType = Field(..., description="Type of ML task")
    data: List[List[float]] = Field(..., description="Training data features")
    targets: List[float] = Field(..., description="Training targets")
    input_dim: Optional[int] = Field(None, description="Input dimension for neural networks")
    output_dim: Optional[int] = Field(None, description="Output dimension for neural networks")
    hidden_layers: Optional[List[int]] = Field(None, description="Hidden layer sizes for neural networks")
    num_qubits: Optional[int] = Field(4, description="Number of qubits for quantum models")
    num_layers: Optional[int] = Field(2, description="Number of layers for quantum models")
    learning_rate: Optional[float] = Field(0.01, description="Learning rate")
    batch_size: Optional[int] = Field(32, description="Batch size for training")
    epochs: Optional[int] = Field(100, description="Number of training epochs")
    max_iterations: Optional[int] = Field(1000, description="Maximum iterations for quantum algorithms")
    hyperparameters: Optional[Dict[str, Any]] = Field({}, description="Additional hyperparameters")
    text_data: Optional[List[str]] = Field(None, description="Text data for NLP features")


class ModelTrainingResponse(BaseModel):
    """Response model for training ML models"""
    model_id: str = Field(..., description="Unique model identifier")
    training_result: Dict[str, Any] = Field(..., description="Training results and metrics")
    validation_result: Dict[str, Any] = Field(..., description="Validation results")
    model_info: Dict[str, Any] = Field(..., description="Model information and metadata")


class FeatureEngineeringRequest(BaseModel):
    """Request model for feature engineering"""
    data: List[List[float]] = Field(..., description="Input data for feature engineering")
    feature_types: List[str] = Field(..., description="Types of features to engineer")
    lookback_periods: Optional[List[int]] = Field([5, 10, 20], description="Lookback periods for time series features")
    technical_indicators: Optional[List[str]] = Field([], description="Technical indicators to calculate")
    fundamental_metrics: Optional[List[str]] = Field([], description="Fundamental metrics to include")
    quantum_qubits: Optional[int] = Field(4, description="Number of qubits for quantum features")
    pca_components: Optional[int] = Field(None, description="Number of PCA components")
    feature_selection_k: Optional[int] = Field(None, description="Number of features to select")
    feature_selection_method: Optional[str] = Field("mutual_info", description="Feature selection method")
    targets: Optional[List[float]] = Field(None, description="Target values for supervised feature selection")
    text_data: Optional[List[str]] = Field(None, description="Text data for NLP features")


class ModelValidationRequest(BaseModel):
    """Request model for model validation"""
    model_id: str = Field(..., description="Model ID to validate")
    model_type: str = Field(..., description="Type of model (quantum or classical)")
    data: List[List[float]] = Field(..., description="Validation data")
    targets: List[float] = Field(..., description="Validation targets")
    validation_type: Optional[str] = Field("cross_validation", description="Type of validation")


class ModelValidationResponse(BaseModel):
    """Response model for model validation"""
    validation_result: Dict[str, Any] = Field(..., description="Validation results and metrics")
    individual_explanation: Optional[Dict[str, Any]] = Field(None, description="Individual prediction explanations")
    global_explanation: Optional[Dict[str, Any]] = Field(None, description="Global model explanations")
    feature_importance: Optional[Dict[str, float]] = Field(None, description="Feature importance scores")


class ABTestRequest(BaseModel):
    """Request model for A/B testing"""
    experiment_name: str = Field(..., description="Name of the A/B test experiment")
    model_a: str = Field(..., description="Model A ID")
    model_b: str = Field(..., description="Model B ID")
    traffic_split: float = Field(0.5, description="Traffic split ratio (0.0 to 1.0)")
    metrics: Optional[List[str]] = Field(["accuracy", "latency"], description="Metrics to track")


class ABTestResponse(BaseModel):
    """Response model for A/B testing"""
    experiment_id: str = Field(..., description="Unique experiment identifier")
    status: str = Field(..., description="Experiment status")
    created_at: datetime = Field(..., description="Creation timestamp")


class ModelDeploymentRequest(BaseModel):
    """Request model for model deployment"""
    model_id: str = Field(..., description="Model ID to deploy")
    model_type: str = Field(..., description="Type of model (quantum or classical)")
    version: str = Field(..., description="Model version")
    deployment_config: Dict[str, Any] = Field(..., description="Deployment configuration")


class ModelDeploymentResponse(BaseModel):
    """Response model for model deployment"""
    deployment_id: str = Field(..., description="Unique deployment identifier")
    model_id: str = Field(..., description="Deployed model ID")
    version: str = Field(..., description="Model version")
    status: str = Field(..., description="Deployment status")
    deployed_at: datetime = Field(..., description="Deployment timestamp")


class PerformanceMetrics(BaseModel):
    """Model for performance metrics"""
    model_id: str = Field(..., description="Model identifier")
    total_predictions: int = Field(0, description="Total number of predictions made")
    average_latency: float = Field(0.0, description="Average prediction latency in seconds")
    current_accuracy: float = Field(0.0, description="Current model accuracy")
    memory_usage_mb: float = Field(0.0, description="Memory usage in MB")
    drift_score: float = Field(0.0, description="Model drift score")
    alerts: List[str] = Field([], description="Performance alerts")


class DriftDetectionRequest(BaseModel):
    """Request model for drift detection"""
    model_id: str = Field(..., description="Model ID to check for drift")
    data: List[List[float]] = Field(..., description="Current data distribution")
    predictions: List[float] = Field(..., description="Model predictions on current data")


class RetrainingScheduleRequest(BaseModel):
    """Request model for scheduling retraining"""
    model_id: str = Field(..., description="Model ID to retrain")
    schedule: str = Field(..., description="Cron schedule for retraining")
    config: Dict[str, Any] = Field(..., description="Retraining configuration")


class PredictionRequest(BaseModel):
    """Request model for making predictions"""
    data: List[List[float]] = Field(..., description="Input data for prediction")
    model_id: str = Field(..., description="Model ID to use for prediction")


class PredictionResponse(BaseModel):
    """Response model for predictions"""
    model_id: str = Field(..., description="Model ID used for prediction")
    model_type: str = Field(..., description="Type of model used")
    predictions: List[float] = Field(..., description="Model predictions")
    latency: float = Field(..., description="Prediction latency in seconds")
    timestamp: datetime = Field(..., description="Prediction timestamp")
    confidence_scores: Optional[List[float]] = Field(None, description="Prediction confidence scores") 