"""
Machine Learning API Endpoints

This module provides API endpoints for:
- Quantum and classical ML model training
- Feature engineering
- Model validation and evaluation
- Model management and deployment
- A/B testing
- Performance monitoring
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import Dict, List, Optional, Any
import numpy as np
import pandas as pd
from datetime import datetime
import structlog

from app.ml.quantum_ml_models import quantum_ml_manager, QuantumModelType, QuantumModelConfig
from app.ml.classical_ml_models import classical_ml_manager, ClassicalModelType, ClassicalModelConfig
from app.ml.feature_engineering import feature_pipeline, FeatureType, FeatureConfig
from app.ml.model_management import mlflow_manager, model_versioning, ab_testing, retraining_pipeline
from app.ml.model_validation import model_validator, drift_detector, model_explainer, performance_monitor
from app.schemas.ml import (
    ModelTrainingRequest, ModelTrainingResponse, FeatureEngineeringRequest,
    ModelValidationRequest, ModelValidationResponse, ABTestRequest, ABTestResponse,
    ModelDeploymentRequest, ModelDeploymentResponse, PerformanceMetrics
)

logger = structlog.get_logger()

router = APIRouter(prefix="/api/v1/ml", tags=["Machine Learning"])


@router.post("/train/quantum", response_model=ModelTrainingResponse)
async def train_quantum_model(request: ModelTrainingRequest):
    """Train a quantum machine learning model"""
    try:
        # Create quantum model configuration
        config = QuantumModelConfig(
            model_type=QuantumModelType(request.model_type),
            num_qubits=request.num_qubits,
            num_layers=request.num_layers,
            learning_rate=request.learning_rate,
            max_iterations=request.max_iterations
        )
        
        # Create model
        model_id = quantum_ml_manager.create_model(config.model_type, config)
        
        # Prepare features
        features = feature_pipeline.create_features(
            pd.DataFrame(request.data),
            request.text_data if hasattr(request, 'text_data') else None
        )
        
        # Prepare targets
        targets = np.array(request.targets)
        
        # Train model
        training_result = quantum_ml_manager.train_model(model_id, features.values, targets)
        
        # Validate model
        validation_result = model_validator.validate_model(
            quantum_ml_manager.models[model_id], features.values, targets, model_id
        )
        
        # Log to MLflow
        experiment_config = {
            'experiment_name': f"quantum_{request.model_type}",
            'model_type': request.model_type,
            'hyperparameters': request.hyperparameters,
            'feature_config': {'num_features': features.shape[1]},
            'training_config': {'data_size': len(request.data)},
            'evaluation_config': {'validation_type': 'cross_validation'}
        }
        
        run_id = mlflow_manager.start_experiment(experiment_config)
        mlflow_manager.log_metrics(run_id, training_result)
        
        return ModelTrainingResponse(
            model_id=model_id,
            training_result=training_result,
            validation_result=validation_result.__dict__,
            model_info=quantum_ml_manager.get_model_info(model_id)
        )
        
    except Exception as e:
        logger.error(f"Error training quantum model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/train/classical", response_model=ModelTrainingResponse)
async def train_classical_model(request: ModelTrainingRequest):
    """Train a classical machine learning model"""
    try:
        # Create classical model configuration
        config = ClassicalModelConfig(
            model_type=ClassicalModelType(request.model_type),
            input_dim=request.input_dim,
            output_dim=request.output_dim,
            hidden_layers=request.hidden_layers,
            learning_rate=request.learning_rate,
            batch_size=request.batch_size,
            epochs=request.epochs
        )
        
        # Create model
        model_id = classical_ml_manager.create_model(config.model_type, config, request.task)
        
        # Prepare features
        features = feature_pipeline.create_features(
            pd.DataFrame(request.data),
            request.text_data if hasattr(request, 'text_data') else None
        )
        
        # Prepare targets
        targets = np.array(request.targets)
        
        # Train model
        training_result = classical_ml_manager.train_model(model_id, features.values, targets)
        
        # Validate model
        validation_result = model_validator.validate_model(
            classical_ml_manager.models[model_id], features.values, targets, model_id
        )
        
        # Log to MLflow
        experiment_config = {
            'experiment_name': f"classical_{request.model_type}",
            'model_type': request.model_type,
            'hyperparameters': request.hyperparameters,
            'feature_config': {'num_features': features.shape[1]},
            'training_config': {'data_size': len(request.data)},
            'evaluation_config': {'validation_type': 'cross_validation'}
        }
        
        run_id = mlflow_manager.start_experiment(experiment_config)
        mlflow_manager.log_metrics(run_id, training_result)
        
        return ModelTrainingResponse(
            model_id=model_id,
            training_result=training_result,
            validation_result=validation_result.__dict__,
            model_info=classical_ml_manager.get_model_info(model_id)
        )
        
    except Exception as e:
        logger.error(f"Error training classical model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/features/engineer", response_model=Dict[str, Any])
async def engineer_features(request: FeatureEngineeringRequest):
    """Engineer features for machine learning"""
    try:
        # Create feature configuration
        config = FeatureConfig(
            feature_types=[FeatureType(ft) for ft in request.feature_types],
            lookback_periods=request.lookback_periods,
            technical_indicators=request.technical_indicators,
            fundamental_metrics=request.fundamental_metrics,
            quantum_qubits=request.quantum_qubits,
            pca_components=request.pca_components,
            feature_selection_k=request.feature_selection_k
        )
        
        # Create feature pipeline
        pipeline = feature_pipeline.__class__(config)
        
        # Engineer features
        features = pipeline.create_features(
            pd.DataFrame(request.data),
            request.text_data if hasattr(request, 'text_data') else None
        )
        
        # Select features if target is provided
        if request.targets:
            targets = pd.Series(request.targets)
            features = pipeline.select_features(features, targets, request.feature_selection_method)
        
        # Scale features
        features_scaled = pipeline.scale_features(features)
        
        return {
            "feature_names": features_scaled.columns.tolist(),
            "feature_values": features_scaled.values.tolist(),
            "num_features": len(features_scaled.columns),
            "feature_importance": pipeline.get_feature_importance(None)  # Will be empty for now
        }
        
    except Exception as e:
        logger.error(f"Error engineering features: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/validate", response_model=ModelValidationResponse)
async def validate_model(request: ModelValidationRequest):
    """Validate a trained model"""
    try:
        # Get model
        if request.model_type == "quantum":
            model = quantum_ml_manager.models.get(request.model_id)
        else:
            model = classical_ml_manager.models.get(request.model_id)
        
        if not model:
            raise HTTPException(status_code=404, detail="Model not found")
        
        # Prepare data
        features = pd.DataFrame(request.data)
        targets = np.array(request.targets)
        
        # Validate model
        validation_result = model_validator.validate_model(
            model, features.values, targets, request.model_id
        )
        
        # Create explainer
        model_explainer.create_explainer(model, features.values, features.columns.tolist())
        
        # Get explanations
        individual_explanation = model_explainer.explain_prediction(features.values)
        global_explanation = model_explainer.explain_global(features.values)
        
        return ModelValidationResponse(
            validation_result=validation_result.__dict__,
            individual_explanation=individual_explanation,
            global_explanation=global_explanation,
            feature_importance=validation_result.feature_importance
        )
        
    except Exception as e:
        logger.error(f"Error validating model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ab-test/create", response_model=ABTestResponse)
async def create_ab_test(request: ABTestRequest):
    """Create an A/B testing experiment"""
    try:
        # Create A/B test
        experiment_id = ab_testing.create_experiment(
            request.experiment_name,
            request.model_a,
            request.model_b,
            request.traffic_split
        )
        
        return ABTestResponse(
            experiment_id=experiment_id,
            status="created",
            created_at=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error creating A/B test: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ab-test/{experiment_id}/log")
async def log_ab_test_prediction(experiment_id: str, prediction_data: Dict[str, Any]):
    """Log a prediction for A/B testing"""
    try:
        ab_testing.log_prediction(
            experiment_id,
            prediction_data["model_prediction"],
            prediction_data["actual_value"],
            prediction_data["prediction_value"]
        )
        
        return {"status": "logged"}
        
    except Exception as e:
        logger.error(f"Error logging A/B test prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ab-test/{experiment_id}/analyze", response_model=Dict[str, Any])
async def analyze_ab_test(experiment_id: str):
    """Analyze A/B testing results"""
    try:
        analysis = ab_testing.analyze_experiment(experiment_id)
        return analysis
        
    except Exception as e:
        logger.error(f"Error analyzing A/B test: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/deploy", response_model=ModelDeploymentResponse)
async def deploy_model(request: ModelDeploymentRequest):
    """Deploy a trained model"""
    try:
        # Get model
        if request.model_type == "quantum":
            model = quantum_ml_manager.models.get(request.model_id)
        else:
            model = classical_ml_manager.models.get(request.model_id)
        
        if not model:
            raise HTTPException(status_code=404, detail="Model not found")
        
        # Deploy model
        deployment_id = model_versioning.deploy_model(
            request.model_id,
            request.version,
            request.deployment_config
        )
        
        return ModelDeploymentResponse(
            deployment_id=deployment_id,
            model_id=request.model_id,
            version=request.version,
            status="deployed",
            deployed_at=datetime.now()
        )
        
    except Exception as e:
        logger.error(f"Error deploying model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models", response_model=List[Dict[str, Any]])
async def list_models():
    """List all trained models"""
    try:
        quantum_models = quantum_ml_manager.list_models()
        classical_models = classical_ml_manager.list_models()
        
        all_models = []
        
        for model_id in quantum_models:
            model_info = quantum_ml_manager.get_model_info(model_id)
            all_models.append({
                "model_id": model_id,
                "model_type": "quantum",
                **model_info
            })
        
        for model_id in classical_models:
            model_info = classical_ml_manager.get_model_info(model_id)
            all_models.append({
                "model_id": model_id,
                "model_type": "classical",
                **model_info
            })
        
        return all_models
        
    except Exception as e:
        logger.error(f"Error listing models: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/models/{model_id}", response_model=Dict[str, Any])
async def get_model_info(model_id: str):
    """Get information about a specific model"""
    try:
        # Try quantum models first
        if model_id in quantum_ml_manager.models:
            return {
                "model_id": model_id,
                "model_type": "quantum",
                **quantum_ml_manager.get_model_info(model_id)
            }
        
        # Try classical models
        if model_id in classical_ml_manager.models:
            return {
                "model_id": model_id,
                "model_type": "classical",
                **classical_ml_manager.get_model_info(model_id)
            }
        
        raise HTTPException(status_code=404, detail="Model not found")
        
    except Exception as e:
        logger.error(f"Error getting model info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/models/{model_id}/predict")
async def predict(model_id: str, data: List[List[float]]):
    """Make predictions using a trained model"""
    try:
        start_time = datetime.now()
        
        # Try quantum models first
        if model_id in quantum_ml_manager.models:
            predictions = quantum_ml_manager.predict(model_id, np.array(data))
            model_type = "quantum"
        elif model_id in classical_ml_manager.models:
            predictions = classical_ml_manager.predict(model_id, np.array(data))
            model_type = "classical"
        else:
            raise HTTPException(status_code=404, detail="Model not found")
        
        # Calculate latency
        latency = (datetime.now() - start_time).total_seconds()
        
        # Record metrics
        performance_monitor.record_prediction(model_id, latency)
        
        return {
            "model_id": model_id,
            "model_type": model_type,
            "predictions": predictions.tolist(),
            "latency": latency,
            "timestamp": datetime.now()
        }
        
    except Exception as e:
        logger.error(f"Error making predictions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance/{model_id}", response_model=PerformanceMetrics)
async def get_performance_metrics(model_id: str):
    """Get performance metrics for a model"""
    try:
        performance_summary = performance_monitor.get_performance_summary(model_id)
        
        return PerformanceMetrics(
            model_id=model_id,
            total_predictions=performance_summary["total_predictions"],
            average_latency=performance_summary["average_latency"],
            current_accuracy=performance_summary["current_accuracy"],
            memory_usage_mb=performance_summary["memory_usage_mb"],
            drift_score=performance_summary["drift_score"],
            alerts=performance_summary["alerts"]
        )
        
    except Exception as e:
        logger.error(f"Error getting performance metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/drift/detect")
async def detect_drift(model_id: str, data: List[List[float]], predictions: List[float]):
    """Detect model drift"""
    try:
        # Convert data to DataFrame
        data_df = pd.DataFrame(data)
        predictions_array = np.array(predictions)
        
        # Set baseline if not set
        if drift_detector.baseline_data is None:
            drift_detector.set_baseline(data_df, predictions_array)
            return {"status": "baseline_set", "message": "Baseline data set for drift detection"}
        
        # Detect drift
        drift_results = drift_detector.detect_drift(data_df, predictions_array)
        
        # Record drift score
        overall_drift = drift_results.get('overall_drift', {})
        drift_score = overall_drift.get('data_drift_ratio', 0.0)
        performance_monitor.record_drift_score(model_id, drift_score)
        
        return {
            "model_id": model_id,
            "drift_detected": overall_drift.get('overall_drift_detected', False),
            "drift_severity": overall_drift.get('drift_severity', 'low'),
            "drift_score": drift_score,
            "details": drift_results
        }
        
    except Exception as e:
        logger.error(f"Error detecting drift: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/retrain/schedule")
async def schedule_retraining(model_id: str, schedule: str, config: Dict[str, Any]):
    """Schedule model retraining"""
    try:
        schedule_id = retraining_pipeline.schedule_retraining(
            model_id, schedule, config
        )
        
        return {
            "schedule_id": schedule_id,
            "model_id": model_id,
            "schedule": schedule,
            "status": "scheduled"
        }
        
    except Exception as e:
        logger.error(f"Error scheduling retraining: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/mlflow/experiments")
async def list_mlflow_experiments():
    """List MLflow experiments"""
    try:
        experiments = mlflow_manager.client.list_experiments()
        return [{"experiment_id": exp.experiment_id, "name": exp.name} for exp in experiments]
        
    except Exception as e:
        logger.error(f"Error listing MLflow experiments: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/mlflow/models")
async def list_mlflow_models():
    """List MLflow registered models"""
    try:
        models = mlflow_manager.list_models()
        return models
        
    except Exception as e:
        logger.error(f"Error listing MLflow models: {e}")
        raise HTTPException(status_code=500, detail=str(e)) 