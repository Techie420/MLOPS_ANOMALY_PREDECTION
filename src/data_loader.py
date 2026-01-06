"""
Data Loader Module

Handles loading structured data from various sources:
- CSV files
- JSON files
- Database queries (SQL)
- Already-parsed DataFrames
"""

import pandas as pd
import json
import os
from pathlib import Path
from typing import Optional, Union
from datetime import datetime


def load_from_csv(file_path: str, **kwargs) -> pd.DataFrame:
    """
    Load data from CSV file.
    
    Args:
        file_path: Path to CSV file
        **kwargs: Additional arguments passed to pd.read_csv()
        
    Returns:
        DataFrame with loaded data
    """
    # Our CSVs contain JSON strings with commas and backslash-escaped quotes.
    # Use the Python engine with an explicit escape character to avoid
    # "Error tokenizing data" issues.
    default_kwargs = {
        "engine": "python",
        # Single backslash escape character; must be 1-char string
        "escapechar": "\\",
        # Skip malformed lines like unmatched quotes instead of failing
        "on_bad_lines": "skip",
    }
    for k, v in default_kwargs.items():
        kwargs.setdefault(k, v)
    return pd.read_csv(file_path, **kwargs)


def load_from_json(file_path: str, **kwargs) -> pd.DataFrame:
    """
    Load data from JSON file.
    
    Supports:
    - JSON array of objects: [{...}, {...}]
    - JSON lines (one JSON object per line)
    - Single JSON object: {...}
    
    Args:
        file_path: Path to JSON file
        **kwargs: Additional arguments passed to pd.read_json()
        
    Returns:
        DataFrame with loaded data
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read().strip()
    
    # Try to detect format
    if content.startswith('['):
        # JSON array
        return pd.read_json(file_path, **kwargs)
    elif content.startswith('{'):
        # Single JSON object - wrap in array
        data = json.loads(content)
        return pd.DataFrame([data])
    else:
        # JSON Lines format
        return pd.read_json(file_path, lines=True, **kwargs)


def load_from_database(connection_string: str, query: str, **kwargs) -> pd.DataFrame:
    """
    Load data from database using SQL query.
    
    Requires appropriate database driver (sqlalchemy).
    
    Args:
        connection_string: Database connection string (e.g., 'sqlite:///mydb.db')
        query: SQL SELECT query
        **kwargs: Additional arguments passed to pd.read_sql()
        
    Returns:
        DataFrame with query results
    """
    try:
        from sqlalchemy import create_engine
    except ImportError:
        raise ImportError("sqlalchemy is required for database support. Install with: pip install sqlalchemy")
    
    engine = create_engine(connection_string)
    return pd.read_sql(query, engine, **kwargs)


def normalize_timestamp(df: pd.DataFrame, timestamp_column: str = 'timestamp') -> pd.DataFrame:
    """
    Normalize timestamp column to datetime type.
    
    Supports multiple timestamp column names:
    - 'timestamp' (default)
    - 'CREATE_DATE' (Oracle table format)
    - Any other datetime column name
    
    Args:
        df: DataFrame with timestamp column
        timestamp_column: Name of timestamp column
        
    Returns:
        DataFrame with normalized timestamp (also creates 'timestamp' column if different name used)
    """
    # Try common timestamp column names if specified one doesn't exist
    timestamp_columns = [timestamp_column, 'CREATE_DATE', 'create_date', 'timestamp', 'TIMESTAMP']
    
    found_column = None
    for col in timestamp_columns:
        if col in df.columns:
            found_column = col
            break
    
    if found_column is None:
        return df
    
    df = df.copy()
    
    # Try to parse timestamp if it's a string
    if df[found_column].dtype == 'object':
        df[found_column] = pd.to_datetime(df[found_column], errors='coerce')
    
    # If the found column is different from 'timestamp', create a 'timestamp' column
    # This ensures compatibility with the rest of the pipeline
    if found_column != 'timestamp':
        df['timestamp'] = df[found_column]
    
    return df


def load_structured_data(
    source: Union[str, pd.DataFrame],
    source_type: Optional[str] = None,
    timestamp_column: str = 'timestamp',
    **kwargs
) -> pd.DataFrame:
    """
    Load structured data from various sources.
    
    Args:
        source: Data source - can be:
            - File path (CSV, JSON)
            - DataFrame (already parsed)
            - Database connection string (if source_type='database')
        source_type: Type of source - 'csv', 'json', 'database', 'dataframe', or None (auto-detect)
        timestamp_column: Name of timestamp column to normalize
        **kwargs: Additional arguments for specific loaders
        
    Returns:
        DataFrame with loaded and normalized data
    """
    # If already a DataFrame, return it
    if isinstance(source, pd.DataFrame):
        df = source.copy()
    elif source_type == 'csv' or (source_type is None and source.endswith('.csv')):
        df = load_from_csv(source, **kwargs)
    elif source_type == 'json' or (source_type is None and source.endswith('.json')):
        df = load_from_json(source, **kwargs)
    elif source_type == 'database':
        if 'query' not in kwargs:
            raise ValueError("Database source requires 'query' parameter")
        df = load_from_database(source, kwargs.pop('query'), **kwargs)
    else:
        # Try to auto-detect
        if isinstance(source, str) and os.path.exists(source):
            ext = Path(source).suffix.lower()
            if ext == '.csv':
                df = load_from_csv(source, **kwargs)
            elif ext == '.json':
                df = load_from_json(source, **kwargs)
            else:
                raise ValueError(f"Unsupported file format: {ext}. Use source_type parameter.")
        else:
            raise ValueError(f"Cannot determine source type for: {source}")
    
    # Normalize timestamp column
    df = normalize_timestamp(df, timestamp_column)
    
    # Sort by timestamp if available
    if timestamp_column in df.columns:
        df = df.sort_values(timestamp_column).reset_index(drop=True)
    
    return df

