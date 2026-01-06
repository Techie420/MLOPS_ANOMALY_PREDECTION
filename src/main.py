"""
Main Script

Orchestrates the table anomaly detection pipeline:
1. Load configuration
2. Load CSV/table data
3. Engineer features
4. Detect anomalies
5. Visualize results
6. Print summary
"""

import argparse
import yaml
import sys
import os
import pandas as pd
from pathlib import Path

# Add src directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_loader import load_structured_data
from feature_engineer import engineer_features, save_feature_metadata, load_feature_metadata
from anomaly_detector import train_model, predict_anomalies, detect_anomalies
from visualizer import create_visualizations


def load_config(config_path: str) -> dict:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to YAML configuration file
        
    Returns:
        Configuration dictionary
    """
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return config
    except FileNotFoundError:
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    except yaml.YAMLError as e:
        raise ValueError(f"Error parsing YAML configuration: {str(e)}")


def print_anomaly_summary(df: pd.DataFrame, anomaly_df: pd.DataFrame, summary: dict) -> None:
    """
    Print anomaly detection summary to console.
    
    Args:
        df: Original DataFrame with table data
        anomaly_df: DataFrame with anomaly detection results
        summary: Summary statistics dictionary
    """
    
    print("\n" + "="*70)
    print("ANOMALY DETECTION SUMMARY")
    print("="*70)
    print(f"\nTotal entries processed: {summary['total_entries']}")
    print(f"Anomalies detected: {summary['anomaly_count']} ({summary['anomaly_percentage']}%)")
    print(f"Normal entries: {summary['normal_count']}")
    print(f"\nAnomaly Score Statistics:")
    print(f"  Mean: {summary['mean_anomaly_score']:.4f}")
    print(f"  Min:  {summary['min_anomaly_score']:.4f}")
    print(f"  Max:  {summary['max_anomaly_score']:.4f}")
    
    # Show sample anomalous entries
    if summary['anomaly_count'] > 0:
        print("\n" + "-"*70)
        print("SAMPLE ANOMALOUS ENTRIES:")
        print("-"*70)
        
        # Combine dataframes to show anomalies
        combined_df = df.copy()
        combined_df['is_anomaly'] = anomaly_df['is_anomaly']
        combined_df['anomaly_score'] = anomaly_df['anomaly_score']
        
        anomalies_df = combined_df[combined_df['is_anomaly'] == 1].copy()
        anomalies_df = anomalies_df.sort_values('anomaly_score')  # Most anomalous first
        
        # Show up to 10 anomalies
        sample_size = min(10, len(anomalies_df))
        sample_anomalies = anomalies_df.head(sample_size)
        
        for idx, row in sample_anomalies.iterrows():
            timestamp = row['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
            score = row['anomaly_score']
            
            print(f"\n[{timestamp}]")
            
            # Handle API error table format fields
            if 'APINAME' in row:
                print(f"  API: {row['APINAME']}")
            if 'API_ENDPOINT_URL' in row:
                print(f"  Endpoint: {row['API_ENDPOINT_URL']}")
            if 'ERROR_CODE' in row and pd.notna(row.get('ERROR_CODE')):
                print(f"  Error Code: {row['ERROR_CODE']}")
            if 'ERROR_MSG' in row and pd.notna(row.get('ERROR_MSG')):
                error_msg = str(row['ERROR_MSG'])[:60] + "..." if len(str(row['ERROR_MSG'])) > 60 else str(row['ERROR_MSG'])
                print(f"  Error Message: {error_msg}")
            if 'SERVICE_NAME' in row:
                print(f"  Service: {row['SERVICE_NAME']}")
            if 'ORDER_REF_NUM' in row and pd.notna(row.get('ORDER_REF_NUM')):
                print(f"  Order Ref: {row['ORDER_REF_NUM']}")
            
            print(f"  Anomaly Score: {score:.4f}")
        
        if summary['anomaly_count'] > sample_size:
            print(f"\n... and {summary['anomaly_count'] - sample_size} more anomalies")
    
    print("\n" + "="*70 + "\n")


def main():
    """Main entry point for the table anomaly detection system."""
    parser = argparse.ArgumentParser(
        description='Detect anomalies in table/CSV data using Isolation Forest'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='config/api-errors-table.yaml',
        help='Path to configuration YAML file (default: config/api-errors-table.yaml)'
    )
    parser.add_argument(
        '--data-file',
        type=str,
        default=None,
        help='Override data file path from config (optional)'
    )
    parser.add_argument(
        '--input-type',
        type=str,
        default=None,
        choices=['csv', 'json', 'database'],
        help='Input data type: csv, json, or database (default: auto-detect from file extension)'
    )
    parser.add_argument(
        '--timestamp-column',
        type=str,
        default='timestamp',
        help='Name of timestamp column for structured data (default: timestamp, auto-detects CREATE_DATE)'
    )
    parser.add_argument(
        '--mode',
        type=str,
        choices=['train', 'predict'],
        default='train',
        help='Mode: train (fit model on data) or predict (score new data using saved model)'
    )
    parser.add_argument(
        '--model-path',
        type=str,
        default='models/isolation_forest_model.pkl',
        help='Path to save/load the trained model (default: models/isolation_forest_model.pkl)'
    )
    parser.add_argument(
        '--feature-metadata-path',
        type=str,
        default='models/feature_metadata.json',
        help='Path to save/load feature metadata (default: models/feature_metadata.json)'
    )
    
    args = parser.parse_args()
    
    try:
        # Load configuration
        print(f"Loading configuration from: {args.config}")
        config = load_config(args.config)
        
        # Determine input type and data source
        input_type = args.input_type
        data_file_path = config['service']['log_file']

        # If database mode, prefer connection string from CLI or config
        db_config = config.get('database', {})
        if input_type == 'database':
            # data_file (if provided) is treated as connection string override
            if args.data_file:
                connection_string = args.data_file
                print(f"Using database connection string override: {connection_string}")
            else:
                connection_string = db_config.get('connection_string')
                if not connection_string:
                    raise ValueError(
                        "Database input type selected but no connection string provided.\n"
                        "Set service.log_file to the connection string or define database.connection_string in the config."
                    )
            data_source = connection_string
        else:
            # Non-database: override data file path if provided
            if args.data_file:
                data_file_path = args.data_file
                print(f"Using data file override: {data_file_path}")
            data_source = data_file_path

        # Auto-detect input type if not provided explicitly (for file-based sources)
        if input_type is None:
            if data_file_path.endswith('.csv'):
                input_type = 'csv'
            elif data_file_path.endswith('.json'):
                input_type = 'json'
            else:
                input_type = 'csv'  # Default to CSV
        
        # Auto-detect timestamp column for table-based data
        timestamp_column = args.timestamp_column
        if input_type in ['csv', 'json', 'database'] and timestamp_column == 'timestamp':
            # Check if CREATE_DATE exists (Oracle table format)
            try:
                if input_type == 'csv':
                    sample_df = pd.read_csv(data_file_path, nrows=1)
                elif input_type == 'json':
                    sample_df = pd.read_json(data_file_path, nrows=1)
                else:
                    sample_df = None
                
                if sample_df is not None and 'CREATE_DATE' in sample_df.columns:
                    timestamp_column = 'CREATE_DATE'
                    print(f"  Auto-detected timestamp column: CREATE_DATE")
            except Exception:
                pass  # Fall back to default
        
        # Step 1: Load data
        print(f"\nStep 1: Loading data from: {data_source} (type: {input_type})")
        
        # Load structured data
        load_kwargs = {}
        if input_type == 'database':
            # Expect SQL query in config.database.query
            query = db_config.get('query')
            if not query:
                raise ValueError(
                    "Database input type selected but no SQL query provided in config.\n"
                    "Please add a 'database.query' field to your YAML config."
                )
            load_kwargs['query'] = query

        df = load_structured_data(
            data_source,
            source_type=input_type,
            timestamp_column=timestamp_column,
            **load_kwargs
        )
        
        print(f"  Loaded {len(df)} entries")
        print(f"  Columns: {', '.join(df.columns)}")
        
        # Step 2: Engineer features
        print("\nStep 2: Engineering features...")
        
        # Load feature metadata if in predict mode
        feature_metadata = None
        if args.mode == 'predict':
            try:
                feature_metadata = load_feature_metadata(args.feature_metadata_path)
            except FileNotFoundError:
                print(f"  Warning: Feature metadata not found at {args.feature_metadata_path}")
                print("  Proceeding without metadata (may cause inconsistent encodings)")
        
        features_df, new_metadata = engineer_features(df, config, feature_metadata)
        print(f"  Extracted {len(features_df.columns)} features: {', '.join(features_df.columns[:10])}...")
        
        # Save feature metadata if in train mode
        if args.mode == 'train' and new_metadata:
            save_feature_metadata(new_metadata, args.feature_metadata_path)
        
        # Step 3: Train or Predict anomalies
        if args.mode == 'train':
            print("\nStep 3: Training Isolation Forest model...")
            train_model(features_df, config, args.model_path)
            
            # Also predict on training data for visualization
            print("\nStep 4: Predicting on training data...")
            anomaly_df, summary = predict_anomalies(features_df, model_path=args.model_path)
            print(f"  Prediction complete")
        else:  # predict mode
            print("\nStep 3: Predicting anomalies using saved model...")
            anomaly_df, summary = predict_anomalies(features_df, model_path=args.model_path)
            print(f"  Prediction complete")
        
        # Step 4/5: Create visualizations
        step_num = 4 if args.mode == 'train' else 4
        print(f"\nStep {step_num}: Creating visualizations...")
        plot_paths = create_visualizations(df, anomaly_df, config)
        for plot_name, plot_path in plot_paths.items():
            print(f"  Saved {plot_name}: {plot_path}")
        
        # Step 5/6: Print summary
        print_anomaly_summary(df, anomaly_df, summary)
        
        mode_msg = "Training" if args.mode == 'train' else "Prediction"
        print(f"{mode_msg} pipeline completed successfully!")
        
    except Exception as e:
        print(f"\nERROR: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()

