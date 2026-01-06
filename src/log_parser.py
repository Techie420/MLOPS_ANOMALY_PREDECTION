"""
Log Parser Module

Parses application log files and extracts structured fields:
- Timestamp
- Log level
- Message content
- Service name, trace IDs, thread info (for jop-core-twid-service format)
- Latency values (if present, for simple format)
"""

import re
import pandas as pd
from datetime import datetime
from typing import Optional


def parse_log_line_simple(line: str) -> Optional[dict]:
    """
    Parse simple log format: YYYY-MM-DD HH:MM:SS LEVEL Message latency=XXXms
    
    Args:
        line: Raw log line string
        
    Returns:
        Dictionary with parsed fields or None if line is malformed
    """
    pattern = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+(\w+)\s+(.+?)(?:\s+latency=(\d+)ms)?$'
    
    match = re.match(pattern, line.strip())
    if not match:
        return None
    
    timestamp_str, level, message, latency_str = match.groups()
    
    try:
        timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
    except ValueError:
        return None
    
    latency = int(latency_str) if latency_str else None
    
    return {
        'timestamp': timestamp,
        'level': level.upper(),
        'message': message.strip(),
        'latency_ms': latency
    }


def parse_log_line_jop_twid(line: str) -> Optional[dict]:
    """
    Parse jop-core-twid-service log format:
    [YYYY-MM-DD HH:MM:SS:ms] LEVEL [service,]-[trace_id,span_id,,] [thread] Class:line - message
    
    Args:
        line: Raw log line string
        
    Returns:
        Dictionary with parsed fields or None if line is malformed
    """
    # Pattern to match jop-core-twid-service format (kept simple, no VERBOSE)
    pattern = re.compile(
        r'^\[(?P<timestamp>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}:\d{3})\]\s+'
        r'(?P<level>\w+)\s+'
        r'\[(?P<service>[^\]]*)\]-\['
        r'(?P<trace_id>[^,]*),'
        r'(?P<span_id>[^,]*),'
        r'[^\]]*\]\s+'
        r'\[(?P<thread>[^\]]+)\]\s+'
        r'(?P<class>[A-Za-z0-9_.$]+):(?P<line>\d+)\s+-\s+'
        r'(?P<message>.*)$'
    )
    
    match = pattern.match(line.strip())
    if not match:
        return None
    
    timestamp_str = match.group('timestamp')
    level = match.group('level')
    service = match.group('service')
    trace_id = match.group('trace_id')
    span_id = match.group('span_id')
    thread = match.group('thread')
    class_name = match.group('class')
    line_num = match.group('line')
    message = match.group('message')
    
    # Parse timestamp with milliseconds
    try:
        # Format: 2026-01-05 08:39:10:940 -> need to convert :940 to .940000
        # Split by last colon and convert milliseconds to microseconds
        parts = timestamp_str.rsplit(':', 1)
        if len(parts) == 2:
            base_time = parts[0]  # "2026-01-05 08:39:10"
            milliseconds = parts[1]  # "940"
            # Convert to microseconds format: "2026-01-05 08:39:10.940000"
            timestamp_str_fixed = f"{base_time}.{milliseconds}000"
            timestamp = datetime.strptime(timestamp_str_fixed, '%Y-%m-%d %H:%M:%S.%f')
        else:
            # Fallback: try without milliseconds
            timestamp = datetime.strptime(timestamp_str[:19], '%Y-%m-%d %H:%M:%S')
    except ValueError:
        # Fallback: try without milliseconds
        try:
            timestamp = datetime.strptime(timestamp_str[:19], '%Y-%m-%d %H:%M:%S')
        except ValueError:
            return None
    
    # Extract service name (first part before comma)
    service_name = service.split(',')[0] if service else None
    
    return {
        'timestamp': timestamp,
        'level': level.upper(),
        'service': service_name,
        'trace_id': trace_id if trace_id else None,
        'span_id': span_id if span_id else None,
        'thread': thread,
        'class': class_name,
        'line': int(line_num),
        'message': message.strip()
    }


def parse_log_line(line: str) -> Optional[dict]:
    """
    Parse a single log line, automatically detecting format.
    
    Tries jop-core-twid-service format first, then falls back to simple format.
    
    Args:
        line: Raw log line string
        
    Returns:
        Dictionary with parsed fields or None if line is malformed
    """
    # Try jop-core-twid-service format first
    parsed = parse_log_line_jop_twid(line)
    if parsed:
        return parsed
    
    # Fall back to simple format
    return parse_log_line_simple(line)


def parse_log_file(file_path: str) -> pd.DataFrame:
    """
    Parse a log file and return a DataFrame with structured fields.
    
    Automatically detects log format (jop-core-twid-service or simple format).
    
    Args:
        file_path: Path to the log file
        
    Returns:
        DataFrame with columns: timestamp, level, message, and optionally:
        - latency_ms (for simple format)
        - service, trace_id, span_id, thread, class, line (for jop-core-twid-service format)
    """
    parsed_entries = []
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                parsed = parse_log_line(line)
                if parsed:
                    parsed_entries.append(parsed)
                # Silently skip malformed lines (could add logging here)
    
    except FileNotFoundError:
        raise FileNotFoundError(f"Log file not found: {file_path}")
    except Exception as e:
        raise RuntimeError(f"Error reading log file {file_path}: {str(e)}")
    
    if not parsed_entries:
        raise ValueError(f"No valid log entries found in {file_path}")
    
    df = pd.DataFrame(parsed_entries)
    
    # Sort by timestamp
    df = df.sort_values('timestamp').reset_index(drop=True)
    
    return df

