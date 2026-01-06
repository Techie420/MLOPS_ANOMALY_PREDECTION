"""
Visualization Module

Creates scatter plots to visualize anomalies in table/CSV data:
- Entries over time with anomalies highlighted (scatter chart)
- Anomaly distribution by service name/error code (scatter chart)
"""

import pandas as pd
import matplotlib.pyplot as plt
import os
from typing import Dict


def plot_entries_over_time(
    df: pd.DataFrame,
    anomaly_df: pd.DataFrame,
    output_path: str,
    config: dict
) -> None:
    """
    Plot log entries over time with anomalies highlighted as scatter chart (when latency is not available).
    
    Args:
        df: Original DataFrame with timestamp column
        anomaly_df: DataFrame with is_anomaly and anomaly_score columns
        output_path: Path to save the plot
        config: Configuration dictionary with visualization settings
    """
    viz_config = config.get('visualization', {})
    fig_size = viz_config.get('figure_size', [12, 6])
    dpi = viz_config.get('dpi', 100)
    anomaly_color = viz_config.get('anomaly_color', '#FF4444')
    normal_color = viz_config.get('normal_color', '#4444FF')
    
    # Combine data
    plot_df = df.copy()
    plot_df['is_anomaly'] = anomaly_df['is_anomaly']
    if 'anomaly_score' in anomaly_df.columns:
        plot_df['anomaly_score'] = anomaly_df['anomaly_score']
    else:
        plot_df['anomaly_score'] = 0
    
    # Separate normal and anomalous points
    normal_df = plot_df[plot_df['is_anomaly'] == 0]
    anomaly_df_plot = plot_df[plot_df['is_anomaly'] == 1]
    
    # Create scatter plot
    plt.figure(figsize=fig_size, dpi=dpi)
    
    # Plot normal points - use anomaly score as y-axis (or index if score not available)
    if len(normal_df) > 0:
        y_values = normal_df['anomaly_score'] if 'anomaly_score' in normal_df.columns else range(len(normal_df))
        plt.scatter(
            normal_df['timestamp'],
            y_values,
            c=normal_color,
            alpha=0.6,
            s=30,
            label='Normal',
            edgecolors='none'
        )
    
    # Plot anomalies - use anomaly score as y-axis
    if len(anomaly_df_plot) > 0:
        y_values = anomaly_df_plot['anomaly_score'] if 'anomaly_score' in anomaly_df_plot.columns else range(len(anomaly_df_plot))
        plt.scatter(
            anomaly_df_plot['timestamp'],
            y_values,
            c=anomaly_color,
            alpha=0.8,
            s=80,
            label='Anomaly',
            edgecolors='darkred',
            linewidths=1.5,
            marker='X'
        )
    
    plt.xlabel('Timestamp', fontsize=12)
    plt.ylabel('Anomaly Score', fontsize=12)
    plt.title('Log Entries Over Time with Anomalies Highlighted (Scatter)', fontsize=14, fontweight='bold')
    plt.legend(loc='best')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    # Save plot
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
    plt.close()


def plot_api_error_distribution(
    df: pd.DataFrame,
    anomaly_df: pd.DataFrame,
    output_path: str,
    config: dict
) -> None:
    """
    Plot anomaly distribution by service name or error code as scatter chart (for API error table).
    
    Args:
        df: Original DataFrame with SERVICE_NAME or ERROR_CODE column
        anomaly_df: DataFrame with is_anomaly and anomaly_score columns
        output_path: Path to save the plot
        config: Configuration dictionary with visualization settings
    """
    viz_config = config.get('visualization', {})
    fig_size = viz_config.get('figure_size', [12, 6])
    dpi = viz_config.get('dpi', 100)
    anomaly_color = viz_config.get('anomaly_color', '#FF4444')
    normal_color = viz_config.get('normal_color', '#4444FF')
    
    # Combine data
    plot_df = df.copy()
    plot_df['is_anomaly'] = anomaly_df['is_anomaly']
    if 'anomaly_score' in anomaly_df.columns:
        plot_df['anomaly_score'] = anomaly_df['anomaly_score']
    else:
        plot_df['anomaly_score'] = 0
    
    # Determine which column to use for grouping
    group_column = None
    title_suffix = ""
    
    if 'SERVICE_NAME' in plot_df.columns:
        group_column = 'SERVICE_NAME'
        title_suffix = "by Service Name"
    elif 'ERROR_CODE' in plot_df.columns:
        group_column = 'ERROR_CODE'
        title_suffix = "by Error Code"
    elif 'APINAME' in plot_df.columns:
        group_column = 'APINAME'
        title_suffix = "by API Name"
    else:
        # Fallback: just plot overall distribution
        return
    
    # Get unique values and create numeric mapping for x-axis
    unique_values = plot_df[group_column].fillna('Unknown').unique()
    value_to_num = {val: i for i, val in enumerate(sorted(unique_values))}
    plot_df['group_num'] = plot_df[group_column].fillna('Unknown').map(value_to_num)
    
    # Separate normal and anomalous points
    normal_df = plot_df[plot_df['is_anomaly'] == 0]
    anomaly_df_plot = plot_df[plot_df['is_anomaly'] == 1]
    
    # Create scatter plot
    plt.figure(figsize=fig_size, dpi=dpi)
    
    # Plot normal points
    if len(normal_df) > 0:
        plt.scatter(
            normal_df['group_num'],
            normal_df['anomaly_score'],
            c=normal_color,
            alpha=0.6,
            s=40,
            label='Normal',
            edgecolors='none'
        )
    
    # Plot anomalies
    if len(anomaly_df_plot) > 0:
        plt.scatter(
            anomaly_df_plot['group_num'],
            anomaly_df_plot['anomaly_score'],
            c=anomaly_color,
            alpha=0.8,
            s=100,
            label='Anomaly',
            edgecolors='darkred',
            linewidths=1.5,
            marker='X'
        )
    
    # Set x-axis labels
    sorted_values = sorted(unique_values)
    plt.xticks(range(len(sorted_values)), sorted_values, rotation=45, ha='right')
    plt.xlabel(group_column.replace('_', ' ').title(), fontsize=12)
    plt.ylabel('Anomaly Score', fontsize=12)
    plt.title(f'Anomaly Distribution {title_suffix} (Scatter)', fontsize=14, fontweight='bold')
    plt.legend(loc='best')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    # Save plot
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
    plt.close()


def plot_feature_scatter(
    df: pd.DataFrame,
    anomaly_df: pd.DataFrame,
    output_path: str,
    config: dict
) -> None:
    """
    Create a scatter chart showing feature relationships with anomalies highlighted.
    
    For API error tables, plots ERROR_CODE vs SERVICE_NAME (or similar feature pairs)
    with points colored by anomaly status.
    
    Args:
        df: Original DataFrame with feature columns
        anomaly_df: DataFrame with is_anomaly and anomaly_score columns
        output_path: Path to save the plot
        config: Configuration dictionary with visualization settings
    """
    viz_config = config.get('visualization', {})
    fig_size = viz_config.get('figure_size', [14, 8])
    dpi = viz_config.get('dpi', 100)
    anomaly_color = viz_config.get('anomaly_color', '#FF4444')
    normal_color = viz_config.get('normal_color', '#4444FF')
    
    # Combine data
    plot_df = df.copy()
    plot_df['is_anomaly'] = anomaly_df['is_anomaly']
    if 'anomaly_score' in anomaly_df.columns:
        plot_df['anomaly_score'] = anomaly_df['anomaly_score']
    else:
        plot_df['anomaly_score'] = 0
    
    # Determine x and y axes based on available columns
    x_col = None
    y_col = None
    x_label = ""
    y_label = ""
    
    # Priority: ERROR_CODE vs SERVICE_NAME, or APINAME vs ERROR_CODE
    if 'ERROR_CODE' in plot_df.columns and 'SERVICE_NAME' in plot_df.columns:
        x_col = 'ERROR_CODE'
        y_col = 'SERVICE_NAME'
        x_label = "Error Code"
        y_label = "Service Name"
    elif 'APINAME' in plot_df.columns and 'ERROR_CODE' in plot_df.columns:
        x_col = 'APINAME'
        y_col = 'ERROR_CODE'
        x_label = "API Name"
        y_label = "Error Code"
    elif 'SERVICE_NAME' in plot_df.columns and 'APINAME' in plot_df.columns:
        x_col = 'SERVICE_NAME'
        y_col = 'APINAME'
        x_label = "Service Name"
        y_label = "API Name"
    else:
        # Fallback: use timestamp vs anomaly score if no categorical pairs available
        if 'timestamp' in plot_df.columns:
            x_col = 'timestamp'
            y_col = 'anomaly_score'
            x_label = "Timestamp"
            y_label = "Anomaly Score"
        else:
            return  # Can't create meaningful scatter without suitable columns
    
    # Convert categorical columns to numeric for plotting
    if x_col in plot_df.columns and plot_df[x_col].dtype == 'object':
        x_unique = plot_df[x_col].fillna('Unknown').unique()
        x_map = {val: i for i, val in enumerate(sorted(x_unique))}
        plot_df['x_numeric'] = plot_df[x_col].fillna('Unknown').map(x_map)
        x_ticks = sorted(x_unique)
        x_tick_positions = [x_map[v] for v in x_ticks]
    else:
        plot_df['x_numeric'] = plot_df[x_col]
        x_ticks = None
        x_tick_positions = None
    
    if y_col in plot_df.columns and plot_df[y_col].dtype == 'object':
        y_unique = plot_df[y_col].fillna('Unknown').unique()
        y_map = {val: i for i, val in enumerate(sorted(y_unique))}
        plot_df['y_numeric'] = plot_df[y_col].fillna('Unknown').map(y_map)
        y_ticks = sorted(y_unique)
        y_tick_positions = [y_map[v] for v in y_ticks]
    else:
        plot_df['y_numeric'] = plot_df[y_col]
        y_ticks = None
        y_tick_positions = None
    
    # Separate normal and anomalous points
    normal_df = plot_df[plot_df['is_anomaly'] == 0]
    anomaly_df_plot = plot_df[plot_df['is_anomaly'] == 1]
    
    # Create scatter plot
    plt.figure(figsize=fig_size, dpi=dpi)
    
    # Plot normal points - size based on anomaly score (lower = smaller)
    if len(normal_df) > 0:
        sizes = 30 + (normal_df['anomaly_score'] - normal_df['anomaly_score'].min()) * 20 if len(normal_df) > 0 else 30
        plt.scatter(
            normal_df['x_numeric'],
            normal_df['y_numeric'],
            c=normal_color,
            alpha=0.5,
            s=sizes,
            label='Normal',
            edgecolors='none'
        )
    
    # Plot anomalies - larger size, different marker
    if len(anomaly_df_plot) > 0:
        sizes = 100 + (anomaly_df_plot['anomaly_score'] - anomaly_df_plot['anomaly_score'].min()) * 50 if len(anomaly_df_plot) > 0 else 100
        plt.scatter(
            anomaly_df_plot['x_numeric'],
            anomaly_df_plot['y_numeric'],
            c=anomaly_color,
            alpha=0.8,
            s=sizes,
            label='Anomaly',
            edgecolors='darkred',
            linewidths=2,
            marker='X'
        )
    
    # Set axis labels and ticks
    plt.xlabel(x_label, fontsize=12)
    plt.ylabel(y_label, fontsize=12)
    plt.title(f'Anomaly Scatter Chart: {x_label} vs {y_label}', fontsize=14, fontweight='bold')
    
    if x_ticks is not None and x_tick_positions is not None:
        plt.xticks(x_tick_positions, x_ticks, rotation=45, ha='right')
    if y_ticks is not None and y_tick_positions is not None:
        plt.yticks(y_tick_positions, y_ticks)
    
    plt.legend(loc='best')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    # Save plot
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
    plt.close()


def create_visualizations(
    df: pd.DataFrame,
    anomaly_df: pd.DataFrame,
    config: dict
) -> Dict[str, str]:
    """
    Create all visualizations and save them.
    
    Args:
        df: Original DataFrame with table data
        anomaly_df: DataFrame with anomaly detection results
        config: Configuration dictionary
        
    Returns:
        Dictionary mapping plot names to output file paths
    """
    service_config = config.get('service', {})
    output_dir = service_config.get('output_dir', 'output')
    viz_config = config.get('visualization', {})
    output_prefix = viz_config.get('output_prefix', 'anomaly')
    plot_format = viz_config.get('plot_format', 'png')
    
    output_paths = {}
    
    # Plot 1: Entries over time (scatter chart)
    if 'timestamp' in df.columns:
        timestamp_plot_path = os.path.join(
            output_dir,
            f'{output_prefix}_entries_over_time.{plot_format}'
        )
        plot_entries_over_time(df, anomaly_df, timestamp_plot_path, config)
        output_paths['entries_over_time'] = timestamp_plot_path
    
    # Plot 2: Anomaly distribution by API error table fields
    if 'SERVICE_NAME' in df.columns or 'ERROR_CODE' in df.columns or 'APINAME' in df.columns:
        distribution_plot_path = os.path.join(
            output_dir,
            f'{output_prefix}_anomaly_distribution.{plot_format}'
        )
        plot_api_error_distribution(df, anomaly_df, distribution_plot_path, config)
        output_paths['anomaly_distribution'] = distribution_plot_path
    
    # Plot 3: Feature relationship scatter chart
    if ('ERROR_CODE' in df.columns or 'SERVICE_NAME' in df.columns or 'APINAME' in df.columns):
        scatter_plot_path = os.path.join(
            output_dir,
            f'{output_prefix}_feature_scatter.{plot_format}'
        )
        plot_feature_scatter(df, anomaly_df, scatter_plot_path, config)
        output_paths['feature_scatter'] = scatter_plot_path
    
    return output_paths

