"""
Model Management for Portfolio Optimization

This module implements comprehensive model management including:
- MLflow for experiment tracking
- Model versioning and deployment
- A/B testing framework for model comparison
- Automated retraining pipelines
"""

import os
import json
import pickle
import yaml
import mlflow
import mlflow.sklearn
import mlflow.pytorch
import mlflow.tensorflow
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
import structlog
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from pathlib import Path

# MLflow and tracking
import mlflow
from mlflow.tracking import MlflowClient
from mlflow.models import Model
from mlflow.store.artifact.runs_artifact_repo import RunsArtifactRepository

# Model serving
import bentoml
from bentoml import save, load

# A/B Testing
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

logger = structlog.get_logger()


class ModelStatus(Enum):
    """Model status enumeration"""
    TRAINING = "training"
    TRAINED = "trained"
    DEPLOYED = "deployed"
    ARCHIVED = "archived"
    FAILED = "failed"


class ModelType(Enum):
    """Model type enumeration"""
    QUANTUM_NEURAL_NETWORK = "quantum_neural_network"
    QUANTUM_SVM = "quantum_svm"
    LSTM = "lstm"
    RANDOM_FOREST = "random_forest"
    GRADIENT_BOOSTING = "gradient_boosting"
    ENSEMBLE = "ensemble"


@dataclass
class ModelMetadata:
    """Model metadata"""
    model_id: str
    model_type: ModelType
    version: str
    created_at: datetime
    updated_at: datetime
    status: ModelStatus
    performance_metrics: Dict[str, float]
    hyperparameters: Dict[str, Any]
    feature_columns: List[str]
    target_column: str
    training_data_size: int
    model_size_mb: float
    author: str
    description: str


@dataclass
class ExperimentConfig:
    """Experiment configuration"""
    experiment_name: str
    model_type: ModelType
    hyperparameters: Dict[str, Any]
    feature_config: Dict[str, Any]
    training_config: Dict[str, Any]
    evaluation_config: Dict[str, Any]


class MLflowModelManager:
    """MLflow-based model management"""
    
    def __init__(self, tracking_uri: str = None, registry_uri: str = None):
        self.tracking_uri = tracking_uri or "sqlite:///mlflow.db"
        self.registry_uri = registry_uri or "sqlite:///mlflow.db"
        
        # Setup MLflow
        mlflow.set_tracking_uri(self.tracking_uri)
        self.client = MlflowClient()
        
        # Create default experiment
        self.default_experiment = "quantum_portfolio_optimization"
        mlflow.set_experiment(self.default_experiment)
        
        logger.info(f"MLflow model manager initialized with tracking URI: {self.tracking_uri}")
    
    def start_experiment(self, config: ExperimentConfig) -> str:
        """Start a new MLflow experiment"""
        try:
            # Set experiment
            experiment_name = f"{self.default_experiment}_{config.experiment_name}"
            mlflow.set_experiment(experiment_name)
            
            # Start run
            with mlflow.start_run() as run:
                # Log parameters
                mlflow.log_params(config.hyperparameters)
                mlflow.log_params(config.feature_config)
                mlflow.log_params(config.training_config)
                
                # Log experiment config
                mlflow.log_dict(asdict(config), "experiment_config.json")
                
                logger.info(f"Started experiment: {experiment_name}, Run ID: {run.info.run_id}")
                return run.info.run_id
                
        except Exception as e:
            logger.error(f"Error starting experiment: {e}")
            raise
    
    def log_model(self, model, model_name: str, model_type: ModelType, 
                  run_id: str, artifacts: Dict[str, str] = None) -> str:
        """Log model to MLflow"""
        try:
            with mlflow.start_run(run_id=run_id):
                # Log model based on type
                if model_type in [ModelType.QUANTUM_NEURAL_NETWORK, ModelType.QUANTUM_SVM]:
                    mlflow.sklearn.log_model(model, model_name, registered_model_name=model_name)
                elif model_type == ModelType.LSTM:
                    mlflow.tensorflow.log_model(model, model_name, registered_model_name=model_name)
                elif model_type in [ModelType.RANDOM_FOREST, ModelType.GRADIENT_BOOSTING]:
                    mlflow.sklearn.log_model(model, model_name, registered_model_name=model_name)
                else:
                    # Generic model logging
                    mlflow.sklearn.log_model(model, model_name, registered_model_name=model_name)
                
                # Log artifacts
                if artifacts:
                    for artifact_name, artifact_path in artifacts.items():
                        mlflow.log_artifact(artifact_path, artifact_name)
                
                logger.info(f"Logged model {model_name} to MLflow")
                return model_name
                
        except Exception as e:
            logger.error(f"Error logging model: {e}")
            raise
    
    def log_metrics(self, run_id: str, metrics: Dict[str, float], step: int = None):
        """Log metrics to MLflow"""
        try:
            with mlflow.start_run(run_id=run_id):
                for metric_name, metric_value in metrics.items():
                    if step is not None:
                        mlflow.log_metric(metric_name, metric_value, step=step)
                    else:
                        mlflow.log_metric(metric_name, metric_value)
                
                logger.info(f"Logged {len(metrics)} metrics to run {run_id}")
                
        except Exception as e:
            logger.error(f"Error logging metrics: {e}")
            raise
    
    def load_model(self, model_name: str, version: str = None) -> Any:
        """Load model from MLflow"""
        try:
            if version:
                model_uri = f"models:/{model_name}/{version}"
            else:
                model_uri = f"models:/{model_name}/latest"
            
            model = mlflow.sklearn.load_model(model_uri)
            logger.info(f"Loaded model {model_name} version {version}")
            return model
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def list_models(self) -> List[Dict[str, Any]]:
        """List all registered models"""
        try:
            models = self.client.list_registered_models()
            model_info = []
            
            for model in models:
                latest_version = self.client.get_latest_versions(model.name, stages=["None"])[0]
                model_info.append({
                    'name': model.name,
                    'version': latest_version.version,
                    'status': latest_version.status,
                    'created_at': latest_version.creation_timestamp
                })
            
            return model_info
            
        except Exception as e:
            logger.error(f"Error listing models: {e}")
            return []
    
    def get_model_metadata(self, model_name: str, version: str = None) -> ModelMetadata:
        """Get model metadata"""
        try:
            if version:
                model_version = self.client.get_model_version(model_name, version)
            else:
                model_version = self.client.get_latest_versions(model_name, stages=["None"])[0]
            
            # Extract metadata from model version
            metadata = ModelMetadata(
                model_id=model_version.run_id,
                model_type=ModelType(model_name.split('_')[0]),
                version=model_version.version,
                created_at=datetime.fromtimestamp(model_version.creation_timestamp / 1000),
                updated_at=datetime.fromtimestamp(model_version.last_updated_timestamp / 1000),
                status=ModelStatus(model_version.status),
                performance_metrics={},  # Will be populated from run data
                hyperparameters={},  # Will be populated from run data
                feature_columns=[],  # Will be populated from run data
                target_column="",
                training_data_size=0,
                model_size_mb=0.0,
                author=model_version.user_id,
                description=model_version.description or ""
            )
            
            return metadata
            
        except Exception as e:
            logger.error(f"Error getting model metadata: {e}")
            raise


class ModelVersioning:
    """Model versioning and deployment management"""
    
    def __init__(self, model_registry_path: str = "models"):
        self.model_registry_path = Path(model_registry_path)
        self.model_registry_path.mkdir(exist_ok=True)
        
        logger.info(f"Model versioning initialized with registry path: {model_registry_path}")
    
    def save_model(self, model: Any, model_name: str, version: str, 
                   metadata: ModelMetadata) -> str:
        """Save model with versioning"""
        try:
            # Create model directory
            model_dir = self.model_registry_path / model_name / version
            model_dir.mkdir(parents=True, exist_ok=True)
            
            # Save model
            model_path = model_dir / "model.pkl"
            with open(model_path, 'wb') as f:
                pickle.dump(model, f)
            
            # Save metadata
            metadata_path = model_dir / "metadata.json"
            with open(metadata_path, 'w') as f:
                json.dump(asdict(metadata), f, default=str, indent=2)
            
            # Save model info
            info_path = model_dir / "info.yaml"
            info = {
                'model_name': model_name,
                'version': version,
                'created_at': metadata.created_at.isoformat(),
                'model_type': metadata.model_type.value,
                'status': metadata.status.value
            }
            with open(info_path, 'w') as f:
                yaml.dump(info, f)
            
            logger.info(f"Saved model {model_name} version {version}")
            return str(model_path)
            
        except Exception as e:
            logger.error(f"Error saving model: {e}")
            raise
    
    def load_model(self, model_name: str, version: str) -> Tuple[Any, ModelMetadata]:
        """Load model and metadata"""
        try:
            model_dir = self.model_registry_path / model_name / version
            
            # Load model
            model_path = model_dir / "model.pkl"
            with open(model_path, 'rb') as f:
                model = pickle.load(f)
            
            # Load metadata
            metadata_path = model_dir / "metadata.json"
            with open(metadata_path, 'r') as f:
                metadata_dict = json.load(f)
                metadata = ModelMetadata(**metadata_dict)
            
            logger.info(f"Loaded model {model_name} version {version}")
            return model, metadata
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def list_versions(self, model_name: str) -> List[Dict[str, Any]]:
        """List all versions of a model"""
        try:
            model_dir = self.model_registry_path / model_name
            if not model_dir.exists():
                return []
            
            versions = []
            for version_dir in model_dir.iterdir():
                if version_dir.is_dir():
                    info_path = version_dir / "info.yaml"
                    if info_path.exists():
                        with open(info_path, 'r') as f:
                            info = yaml.safe_load(f)
                            versions.append(info)
            
            return sorted(versions, key=lambda x: x['created_at'], reverse=True)
            
        except Exception as e:
            logger.error(f"Error listing versions: {e}")
            return []
    
    def delete_version(self, model_name: str, version: str):
        """Delete a specific model version"""
        try:
            model_dir = self.model_registry_path / model_name / version
            if model_dir.exists():
                import shutil
                shutil.rmtree(model_dir)
                logger.info(f"Deleted model {model_name} version {version}")
            else:
                logger.warning(f"Model version {model_name}/{version} not found")
                
        except Exception as e:
            logger.error(f"Error deleting model version: {e}")
            raise


class ABTestingFramework:
    """A/B testing framework for model comparison"""
    
    def __init__(self):
        self.experiments = {}
        self.results = {}
        
        logger.info("A/B testing framework initialized")
    
    def create_experiment(self, experiment_name: str, model_a: str, model_b: str,
                         traffic_split: float = 0.5) -> str:
        """Create A/B testing experiment"""
        try:
            experiment_id = f"{experiment_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            experiment_config = {
                'experiment_name': experiment_name,
                'model_a': model_a,
                'model_b': model_b,
                'traffic_split': traffic_split,
                'created_at': datetime.now(),
                'status': 'active',
                'results_a': [],
                'results_b': []
            }
            
            self.experiments[experiment_id] = experiment_config
            logger.info(f"Created A/B experiment: {experiment_id}")
            
            return experiment_id
            
        except Exception as e:
            logger.error(f"Error creating A/B experiment: {e}")
            raise
    
    def log_prediction(self, experiment_id: str, model_prediction: str, 
                      actual_value: float, prediction_value: float):
        """Log prediction result for A/B testing"""
        try:
            if experiment_id not in self.experiments:
                raise ValueError(f"Experiment {experiment_id} not found")
            
            experiment = self.experiments[experiment_id]
            
            result = {
                'timestamp': datetime.now(),
                'model_prediction': model_prediction,
                'actual_value': actual_value,
                'prediction_value': prediction_value,
                'error': abs(actual_value - prediction_value),
                'squared_error': (actual_value - prediction_value) ** 2
            }
            
            if model_prediction == experiment['model_a']:
                experiment['results_a'].append(result)
            elif model_prediction == experiment['model_b']:
                experiment['results_b'].append(result)
            
            logger.debug(f"Logged prediction for experiment {experiment_id}")
            
        except Exception as e:
            logger.error(f"Error logging prediction: {e}")
            raise
    
    def analyze_experiment(self, experiment_id: str) -> Dict[str, Any]:
        """Analyze A/B testing experiment results"""
        try:
            if experiment_id not in self.experiments:
                raise ValueError(f"Experiment {experiment_id} not found")
            
            experiment = self.experiments[experiment_id]
            
            # Extract results
            results_a = experiment['results_a']
            results_b = experiment['results_b']
            
            if not results_a or not results_b:
                return {'status': 'insufficient_data'}
            
            # Calculate metrics
            errors_a = [r['error'] for r in results_a]
            errors_b = [r['error'] for r in results_b]
            
            mae_a = np.mean(errors_a)
            mae_b = np.mean(errors_b)
            
            mse_a = np.mean([r['squared_error'] for r in results_a])
            mse_b = np.mean([r['squared_error'] for r in results_b])
            
            # Statistical significance test
            t_stat, p_value = stats.ttest_ind(errors_a, errors_b)
            
            # Effect size
            effect_size = (mae_a - mae_b) / np.sqrt((np.var(errors_a) + np.var(errors_b)) / 2)
            
            analysis = {
                'experiment_id': experiment_id,
                'model_a': experiment['model_a'],
                'model_b': experiment['model_b'],
                'sample_size_a': len(results_a),
                'sample_size_b': len(results_b),
                'mae_a': mae_a,
                'mae_b': mae_b,
                'mse_a': mse_a,
                'mse_b': mse_b,
                'improvement': (mae_a - mae_b) / mae_a * 100,
                't_statistic': t_stat,
                'p_value': p_value,
                'significant': p_value < 0.05,
                'effect_size': effect_size,
                'recommendation': self._get_recommendation(mae_a, mae_b, p_value)
            }
            
            self.results[experiment_id] = analysis
            logger.info(f"Analyzed experiment {experiment_id}")
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing experiment: {e}")
            raise
    
    def _get_recommendation(self, mae_a: float, mae_b: float, p_value: float) -> str:
        """Get recommendation based on A/B test results"""
        if p_value >= 0.05:
            return "No significant difference between models"
        
        if mae_b < mae_a:
            return f"Model B is significantly better (p={p_value:.4f})"
        else:
            return f"Model A is significantly better (p={p_value:.4f})"
    
    def plot_experiment_results(self, experiment_id: str, save_path: str = None):
        """Plot A/B testing results"""
        try:
            if experiment_id not in self.results:
                raise ValueError(f"Experiment {experiment_id} results not found")
            
            experiment = self.experiments[experiment_id]
            results_a = experiment['results_a']
            results_b = experiment['results_b']
            
            # Create plots
            fig, axes = plt.subplots(2, 2, figsize=(15, 10))
            
            # Error distribution
            errors_a = [r['error'] for r in results_a]
            errors_b = [r['error'] for r in results_b]
            
            axes[0, 0].hist(errors_a, alpha=0.7, label=experiment['model_a'], bins=20)
            axes[0, 0].hist(errors_b, alpha=0.7, label=experiment['model_b'], bins=20)
            axes[0, 0].set_title('Error Distribution')
            axes[0, 0].legend()
            
            # Cumulative error over time
            cumulative_a = np.cumsum(errors_a)
            cumulative_b = np.cumsum(errors_b)
            
            axes[0, 1].plot(cumulative_a, label=experiment['model_a'])
            axes[0, 1].plot(cumulative_b, label=experiment['model_b'])
            axes[0, 1].set_title('Cumulative Error Over Time')
            axes[0, 1].legend()
            
            # Box plot
            axes[1, 0].boxplot([errors_a, errors_b], labels=[experiment['model_a'], experiment['model_b']])
            axes[1, 0].set_title('Error Distribution Comparison')
            
            # Performance metrics
            metrics = ['MAE', 'MSE']
            values_a = [self.results[experiment_id]['mae_a'], self.results[experiment_id]['mse_a']]
            values_b = [self.results[experiment_id]['mae_b'], self.results[experiment_id]['mse_b']]
            
            x = np.arange(len(metrics))
            width = 0.35
            
            axes[1, 1].bar(x - width/2, values_a, width, label=experiment['model_a'])
            axes[1, 1].bar(x + width/2, values_b, width, label=experiment['model_b'])
            axes[1, 1].set_title('Performance Metrics Comparison')
            axes[1, 1].set_xticks(x)
            axes[1, 1].set_xticklabels(metrics)
            axes[1, 1].legend()
            
            plt.tight_layout()
            
            if save_path:
                plt.savefig(save_path)
                logger.info(f"Saved experiment plot to {save_path}")
            else:
                plt.show()
                
        except Exception as e:
            logger.error(f"Error plotting experiment results: {e}")
            raise


class AutomatedRetrainingPipeline:
    """Automated model retraining pipeline"""
    
    def __init__(self, mlflow_manager: MLflowModelManager, 
                 versioning: ModelVersioning):
        self.mlflow_manager = mlflow_manager
        self.versioning = versioning
        self.retraining_schedules = {}
        
        logger.info("Automated retraining pipeline initialized")
    
    def schedule_retraining(self, model_name: str, schedule: str, 
                           retraining_config: Dict[str, Any]):
        """Schedule model retraining"""
        try:
            schedule_id = f"{model_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            schedule_config = {
                'model_name': model_name,
                'schedule': schedule,  # cron expression
                'config': retraining_config,
                'last_retraining': None,
                'next_retraining': self._calculate_next_retraining(schedule),
                'status': 'scheduled'
            }
            
            self.retraining_schedules[schedule_id] = schedule_config
            logger.info(f"Scheduled retraining for model {model_name}")
            
            return schedule_id
            
        except Exception as e:
            logger.error(f"Error scheduling retraining: {e}")
            raise
    
    def _calculate_next_retraining(self, schedule: str) -> datetime:
        """Calculate next retraining time based on schedule"""
        # Simple implementation - in production, use cron parser
        if schedule == 'daily':
            return datetime.now() + timedelta(days=1)
        elif schedule == 'weekly':
            return datetime.now() + timedelta(weeks=1)
        elif schedule == 'monthly':
            return datetime.now() + timedelta(days=30)
        else:
            return datetime.now() + timedelta(days=1)
    
    def check_retraining_schedules(self) -> List[str]:
        """Check which models need retraining"""
        models_to_retrain = []
        
        for schedule_id, schedule_config in self.retraining_schedules.items():
            if (schedule_config['next_retraining'] and 
                datetime.now() >= schedule_config['next_retraining']):
                models_to_retrain.append(schedule_id)
        
        return models_to_retrain
    
    def retrain_model(self, schedule_id: str, new_data: pd.DataFrame) -> str:
        """Retrain a model with new data"""
        try:
            if schedule_id not in self.retraining_schedules:
                raise ValueError(f"Schedule {schedule_id} not found")
            
            schedule_config = self.retraining_schedules[schedule_id]
            model_name = schedule_config['model_name']
            config = schedule_config['config']
            
            # Load current model
            current_model, metadata = self.versioning.load_model(
                model_name, metadata.version
            )
            
            # Retrain model (this would be model-specific)
            # For now, we'll just create a new version
            new_version = f"v{int(metadata.version[1:]) + 1}"
            
            # Update metadata
            metadata.version = new_version
            metadata.updated_at = datetime.now()
            metadata.training_data_size = len(new_data)
            
            # Save new model version
            self.versioning.save_model(
                current_model, model_name, new_version, metadata
            )
            
            # Update schedule
            schedule_config['last_retraining'] = datetime.now()
            schedule_config['next_retraining'] = self._calculate_next_retraining(
                schedule_config['schedule']
            )
            
            logger.info(f"Retrained model {model_name} to version {new_version}")
            return new_version
            
        except Exception as e:
            logger.error(f"Error retraining model: {e}")
            raise


class ModelDeployment:
    """Model deployment management"""
    
    def __init__(self, deployment_path: str = "deployments"):
        self.deployment_path = Path(deployment_path)
        self.deployment_path.mkdir(exist_ok=True)
        self.active_deployments = {}
        
        logger.info(f"Model deployment initialized with path: {deployment_path}")
    
    def deploy_model(self, model_name: str, version: str, 
                    deployment_config: Dict[str, Any]) -> str:
        """Deploy a model"""
        try:
            deployment_id = f"{model_name}_{version}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            # Create deployment directory
            deployment_dir = self.deployment_path / deployment_id
            deployment_dir.mkdir(parents=True, exist_ok=True)
            
            # Save deployment config
            config_path = deployment_dir / "deployment_config.yaml"
            with open(config_path, 'w') as f:
                yaml.dump(deployment_config, f)
            
            # Create deployment info
            deployment_info = {
                'deployment_id': deployment_id,
                'model_name': model_name,
                'version': version,
                'deployed_at': datetime.now().isoformat(),
                'status': 'active',
                'config': deployment_config
            }
            
            info_path = deployment_dir / "deployment_info.json"
            with open(info_path, 'w') as f:
                json.dump(deployment_info, f, indent=2)
            
            self.active_deployments[deployment_id] = deployment_info
            logger.info(f"Deployed model {model_name} version {version}")
            
            return deployment_id
            
        except Exception as e:
            logger.error(f"Error deploying model: {e}")
            raise
    
    def undeploy_model(self, deployment_id: str):
        """Undeploy a model"""
        try:
            if deployment_id in self.active_deployments:
                deployment_info = self.active_deployments[deployment_id]
                deployment_info['status'] = 'inactive'
                deployment_info['undeployed_at'] = datetime.now().isoformat()
                
                # Update deployment info file
                deployment_dir = self.deployment_path / deployment_id
                info_path = deployment_dir / "deployment_info.json"
                with open(info_path, 'w') as f:
                    json.dump(deployment_info, f, indent=2)
                
                del self.active_deployments[deployment_id]
                logger.info(f"Undeployed model {deployment_id}")
            else:
                logger.warning(f"Deployment {deployment_id} not found")
                
        except Exception as e:
            logger.error(f"Error undeploying model: {e}")
            raise
    
    def list_deployments(self) -> List[Dict[str, Any]]:
        """List all deployments"""
        return list(self.active_deployments.values())


# Global model management instances
mlflow_manager = MLflowModelManager()
model_versioning = ModelVersioning()
ab_testing = ABTestingFramework()
retraining_pipeline = AutomatedRetrainingPipeline(mlflow_manager, model_versioning)
model_deployment = ModelDeployment() 