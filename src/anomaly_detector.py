"""
Anomaly Detection Module

Uses Isolation Forest algorithm from scikit-learn to detect anomalies in table/CSV data.
Supports model training, saving, loading, and prediction on new data.
"""

import pandas as pd
import numpy as np
import joblib
import os
from sklearn.ensemble import IsolationForest
from typing import Dict, Tuple, Optional


def train_model(features_df: pd.DataFrame, config: dict, model_save_path: Optional[str] = None) -> IsolationForest:
    """
    Train Isolation Forest model and optionally save it.
    
    Args:
        features_df: DataFrame with engineered features for training
        config: Configuration dictionary with model parameters
        model_save_path: Optional path to save the trained model
        
    Returns:
        Trained IsolationForest model
    """
    model_config = config.get('model', {})
    
    # Extract model parameters
    contamination = model_config.get('contamination', 0.1)
    random_state = model_config.get('random_state', 42)
    n_estimators = model_config.get('n_estimators', 100)
    max_samples = model_config.get('max_samples', 'auto')
    
    # Initialize Isolation Forest
    isolation_forest = IsolationForest(
        contamination=contamination,
        random_state=random_state,
        n_estimators=n_estimators,
        max_samples=max_samples
    )
    
    # Train the model
    print(f"  Training model on {len(features_df)} samples with {len(features_df.columns)} features...")
    isolation_forest.fit(features_df)
    
    # Save model if path provided
    if model_save_path:
        os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
        joblib.dump(isolation_forest, model_save_path)
        print(f"  Model saved to: {model_save_path}")
    
    return isolation_forest


def predict_anomalies(
    features_df: pd.DataFrame, 
    model_path: Optional[str] = None, 
    model: Optional[IsolationForest] = None
) -> Tuple[pd.DataFrame, Dict]:
    """
    Predict anomalies using a trained model.
    
    Either provide model_path (to load) or model (already loaded).
    
    Args:
        features_df: DataFrame with engineered features for prediction
        model_path: Path to load the trained model from
        model: Pre-loaded IsolationForest model (optional)
        
    Returns:
        Tuple of (DataFrame with anomaly labels and scores, summary statistics dict)
    """
    # Load model if path provided
    if model_path and model is None:
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")
        model = joblib.load(model_path)
        print(f"  Model loaded from: {model_path}")
    
    if model is None:
        raise ValueError("Either model_path or model must be provided")
    
    # Predict on new data
    print(f"  Predicting anomalies on {len(features_df)} samples...")
    anomaly_labels = model.predict(features_df)
    anomaly_scores = model.score_samples(features_df)
    
    # Convert labels: -1 (anomaly) -> 1, 1 (normal) -> 0
    is_anomaly = (anomaly_labels == -1).astype(int)
    
    # Create results DataFrame
    results_df = pd.DataFrame({
        'is_anomaly': is_anomaly,
        'anomaly_score': anomaly_scores,
        'anomaly_label': anomaly_labels
    })
    
    # Calculate summary statistics
    anomaly_count = int(is_anomaly.sum())
    total_count = len(is_anomaly)
    anomaly_percentage = (anomaly_count / total_count * 100) if total_count > 0 else 0
    
    summary = {
        'total_entries': total_count,
        'anomaly_count': anomaly_count,
        'normal_count': total_count - anomaly_count,
        'anomaly_percentage': round(anomaly_percentage, 2),
        'mean_anomaly_score': float(np.mean(anomaly_scores)),
        'min_anomaly_score': float(np.min(anomaly_scores)),
        'max_anomaly_score': float(np.max(anomaly_scores))
    }
    
    return results_df, summary


def detect_anomalies(features_df: pd.DataFrame, config: dict) -> Tuple[pd.DataFrame, Dict]:
    """
    Detect anomalies using Isolation Forest algorithm (legacy function for backward compatibility).
    Trains and predicts on the same data.
    
    Args:
        features_df: DataFrame with engineered features
        config: Configuration dictionary with model parameters
        
    Returns:
        Tuple of (DataFrame with anomaly labels and scores, summary statistics dict)
    """
    # Train model
    model = train_model(features_df, config, model_save_path=None)
    
    # Predict on same data
    return predict_anomalies(features_df, model=model)

