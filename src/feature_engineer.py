"""
Feature Engineering Module

Extracts numerical features from table/CSV data for anomaly detection:
- Time-based features (hour, day, minute)
- API error table features (error codes, service names, request/response patterns)

Supports saving/loading feature metadata for consistent encoding on new data.
"""

import pandas as pd
import numpy as np
import json
import os
from typing import Dict, List, Optional, Tuple


def extract_time_features(df: pd.DataFrame, features: List[str]) -> pd.DataFrame:
    """
    Extract time-based features from timestamp column.
    
    Args:
        df: DataFrame with 'timestamp' column
        features: List of time features to extract ('hour_of_day', 'day_of_week', 'minute_of_hour')
        
    Returns:
        DataFrame with additional time feature columns
    """
    time_df = pd.DataFrame(index=df.index)
    
    if 'hour_of_day' in features:
        time_df['hour_of_day'] = df['timestamp'].dt.hour
    
    if 'day_of_week' in features:
        time_df['day_of_week'] = df['timestamp'].dt.dayofweek  # 0=Monday, 6=Sunday
    
    if 'minute_of_hour' in features:
        time_df['minute_of_hour'] = df['timestamp'].dt.minute
    
    return time_df


def extract_api_error_table_features(
    df: pd.DataFrame, 
    feature_metadata: Optional[Dict] = None
) -> Tuple[pd.DataFrame, Dict]:
    """
    Extract features from API error table structure.
    
    Handles Oracle table format with:
    - APINAME, API_ENDPOINT_URL, REQUEST_OBJ, RESPONSE_OBJ
    - ERROR_CODE, ERROR_MSG, CREATE_DATE, SERVICE_NAME, ORDER_REF_NUM
    
    Args:
        df: DataFrame with API error table columns
        feature_metadata: Optional dictionary with categorical mappings for consistent encoding
        
    Returns:
        Tuple of (DataFrame with additional feature columns, metadata dictionary)
    """
    features_df = pd.DataFrame(index=df.index)
    metadata = {}
    
    # API Name encoding
    if 'APINAME' in df.columns:
        api_names = df['APINAME'].fillna('Unknown')
        if feature_metadata and 'api_name_categories' in feature_metadata:
            # Use existing categories for consistent encoding
            api_categories = feature_metadata['api_name_categories']
            api_encoded = pd.Categorical(api_names, categories=api_categories).codes
            # Map unknown categories to -1
            api_encoded = np.where(api_encoded == -1, len(api_categories), api_encoded)
        else:
            # Create new categories (training mode)
            api_encoded = pd.Categorical(api_names).codes
            metadata['api_name_categories'] = sorted(api_names.unique().tolist())
        features_df['api_name_encoded'] = api_encoded
        features_df['api_name_length'] = df['APINAME'].str.len().fillna(0)
    
    # API Endpoint URL features
    if 'API_ENDPOINT_URL' in df.columns:
        features_df['endpoint_length'] = df['API_ENDPOINT_URL'].str.len().fillna(0)
        features_df['has_post'] = df['API_ENDPOINT_URL'].str.contains('/post|/create|/process', case=False, na=False).astype(int)
        features_df['has_get'] = df['API_ENDPOINT_URL'].str.contains('/get|/list|/fetch|/retrieve', case=False, na=False).astype(int)
        features_df['has_put'] = df['API_ENDPOINT_URL'].str.contains('/put|/update', case=False, na=False).astype(int)
        features_df['has_delete'] = df['API_ENDPOINT_URL'].str.contains('/delete|/remove', case=False, na=False).astype(int)
        version_nums = df['API_ENDPOINT_URL'].str.extract(r'/v(\d+)/', expand=False)
        features_df['api_version'] = pd.to_numeric(version_nums, errors='coerce').fillna(0)
    
    # Error Code features
    if 'ERROR_CODE' in df.columns:
        features_df['has_error_code'] = df['ERROR_CODE'].notna().astype(int)
        error_codes = df['ERROR_CODE'].fillna('SUCCESS')
        if feature_metadata and 'error_code_categories' in feature_metadata:
            error_code_categories = feature_metadata['error_code_categories']
            error_code_encoded = pd.Categorical(error_codes, categories=error_code_categories).codes
            error_code_encoded = np.where(error_code_encoded == -1, len(error_code_categories), error_code_encoded)
        else:
            error_code_encoded = pd.Categorical(error_codes).codes
            metadata['error_code_categories'] = sorted(error_codes.unique().tolist())
        features_df['error_code_encoded'] = error_code_encoded
        
        error_prefix = df['ERROR_CODE'].str.extract(r'^([A-Z]+)', expand=False)
        if feature_metadata and 'error_prefix_categories' in feature_metadata:
            error_prefix_categories = feature_metadata['error_prefix_categories']
            error_prefix_encoded = pd.Categorical(error_prefix.fillna('NONE'), categories=error_prefix_categories).codes
            error_prefix_encoded = np.where(error_prefix_encoded == -1, len(error_prefix_categories), error_prefix_encoded)
        else:
            error_prefix_encoded = pd.Categorical(error_prefix.fillna('NONE')).codes
            metadata['error_prefix_categories'] = sorted(error_prefix.fillna('NONE').unique().tolist())
        features_df['error_prefix_encoded'] = error_prefix_encoded
    
    # Error Message features
    if 'ERROR_MSG' in df.columns:
        features_df['error_msg_length'] = df['ERROR_MSG'].str.len().fillna(0)
        features_df['error_msg_word_count'] = df['ERROR_MSG'].str.split().str.len().fillna(0)
        features_df['has_timeout'] = df['ERROR_MSG'].str.contains('timeout', case=False, na=False).astype(int)
        features_df['has_not_found'] = df['ERROR_MSG'].str.contains('not found', case=False, na=False).astype(int)
        features_df['has_invalid'] = df['ERROR_MSG'].str.contains('invalid', case=False, na=False).astype(int)
        features_df['has_failed'] = df['ERROR_MSG'].str.contains('failed', case=False, na=False).astype(int)
        features_df['has_declined'] = df['ERROR_MSG'].str.contains('declined', case=False, na=False).astype(int)
        features_df['has_success'] = df['ERROR_MSG'].str.contains('success', case=False, na=False).astype(int)
    
    # Service Name encoding
    if 'SERVICE_NAME' in df.columns:
        service_names = df['SERVICE_NAME'].fillna('Unknown')
        if feature_metadata and 'service_name_categories' in feature_metadata:
            service_categories = feature_metadata['service_name_categories']
            service_encoded = pd.Categorical(service_names, categories=service_categories).codes
            service_encoded = np.where(service_encoded == -1, len(service_categories), service_encoded)
        else:
            service_encoded = pd.Categorical(service_names).codes
            metadata['service_name_categories'] = sorted(service_names.unique().tolist())
        features_df['service_name_encoded'] = service_encoded
    
    # Request/Response Object features (CLOB fields)
    if 'REQUEST_OBJ' in df.columns:
        features_df['request_is_json'] = df['REQUEST_OBJ'].str.contains(r'\{.*\}', case=False, na=False).astype(int)
        features_df['request_length'] = df['REQUEST_OBJ'].str.len().fillna(0)
        features_df['request_has_order'] = df['REQUEST_OBJ'].str.contains('orderId|order_id', case=False, na=False).astype(int)
        features_df['request_has_amount'] = df['REQUEST_OBJ'].str.contains('amount', case=False, na=False).astype(int)
        features_df['request_has_user'] = df['REQUEST_OBJ'].str.contains('userId|user_id', case=False, na=False).astype(int)
    
    if 'RESPONSE_OBJ' in df.columns:
        features_df['response_is_json'] = df['RESPONSE_OBJ'].str.contains(r'\{.*\}', case=False, na=False).astype(int)
        features_df['response_length'] = df['RESPONSE_OBJ'].str.len().fillna(0)
        features_df['response_has_status'] = df['RESPONSE_OBJ'].str.contains('status', case=False, na=False).astype(int)
        features_df['response_has_error'] = df['RESPONSE_OBJ'].str.contains('error', case=False, na=False).astype(int)
        features_df['response_has_success'] = df['RESPONSE_OBJ'].str.contains('success', case=False, na=False).astype(int)
    
    # Order Reference Number features
    if 'ORDER_REF_NUM' in df.columns:
        features_df['has_order_ref'] = df['ORDER_REF_NUM'].notna().astype(int)
        features_df['order_ref_length'] = df['ORDER_REF_NUM'].str.len().fillna(0)
        order_nums = df['ORDER_REF_NUM'].str.extract(r'(\d+)', expand=False)
        features_df['order_num'] = pd.to_numeric(order_nums, errors='coerce').fillna(0)
    
    return features_df, metadata


def engineer_features(
    df: pd.DataFrame, 
    config: dict, 
    feature_metadata: Optional[Dict] = None
) -> Tuple[pd.DataFrame, Dict]:
    """
    Perform complete feature engineering on table/CSV data.
    
    Args:
        df: DataFrame with table data
        config: Configuration dictionary with feature settings
        feature_metadata: Optional dictionary with categorical mappings for consistent encoding
        
    Returns:
        Tuple of (DataFrame with all engineered features ready for ML, metadata dictionary)
    """
    feature_list = []
    all_metadata = {}
    
    # 1. Time-based features
    time_features = config.get('features', {}).get('time_features', [])
    if time_features:
        time_df = extract_time_features(df, time_features)
        feature_list.append(time_df)
    
    # 2. API error table specific features (Oracle table format)
    if 'APINAME' in df.columns or 'ERROR_CODE' in df.columns or 'SERVICE_NAME' in df.columns:
        api_table_features, api_metadata = extract_api_error_table_features(df, feature_metadata)
        feature_list.append(api_table_features)
        all_metadata.update(api_metadata)
    
    # Combine all features
    if feature_list:
        features_df = pd.concat(feature_list, axis=1)
    else:
        raise ValueError("No features could be extracted from the data")
    
    # Ensure no NaN values remain (fill with 0 as fallback)
    features_df = features_df.fillna(0)
    
    return features_df, all_metadata


def save_feature_metadata(metadata: Dict, file_path: str) -> None:
    """
    Save feature metadata to JSON file.
    
    Args:
        metadata: Dictionary with feature metadata (categorical mappings, etc.)
        file_path: Path to save the metadata file
    """
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"  Feature metadata saved to: {file_path}")


def load_feature_metadata(file_path: str) -> Dict:
    """
    Load feature metadata from JSON file.
    
    Args:
        file_path: Path to load the metadata file from
        
    Returns:
        Dictionary with feature metadata
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Feature metadata file not found: {file_path}")
    with open(file_path, 'r') as f:
        metadata = json.load(f)
    print(f"  Feature metadata loaded from: {file_path}")
    return metadata

