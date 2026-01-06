# Log Anomaly Detection System

A production-ready log anomaly detection system for Dockerized microservices using Isolation Forest. This system parses application logs, extracts features, detects anomalies, and visualizes results.

## Features

- **Log Parsing**: Extracts structured fields (timestamp, log level, message, latency) from plain text logs
- **Feature Engineering**: Creates numerical features from log data (latency, log level encoding, time-based features, message statistics)
- **Anomaly Detection**: Uses Isolation Forest algorithm from scikit-learn to identify anomalous log entries
- **Visualization**: Generates plots showing latency over time with anomalies highlighted and anomaly distribution by log level
- **Config-Driven**: Easy to extend to new services by adding YAML configuration files
- **API Error Table Support**: Integrated support for Oracle table structure tracking API errors with automatic feature extraction from API names, error codes, service names, and request/response objects

## Project Structure

```
first-mlops-project/
├── src/
│   ├── __init__.py
│   ├── log_parser.py          # Parse log files and extract structured fields
│   ├── feature_engineer.py    # Extract features (latency, log level, time features)
│   ├── anomaly_detector.py    # Isolation Forest-based anomaly detection
│   ├── visualizer.py          # Matplotlib visualizations
│   └── main.py                # Main orchestrator script
├── config/
│   ├── payment-api.yaml       # Service configuration
│   └── api-errors-table.yaml  # API error table configuration
├── logs/
│   ├── payment-api.log         # Sample log file
│   └── api_errors_table.csv    # Sample API error table (CSV export)
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd first-mlops-project
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Usage

Run the anomaly detection system with the default configuration:

```bash
python src/main.py
```

This will:
- Load configuration from `config/payment-api.yaml`
- Parse logs from `logs/payment-api.log`
- Detect anomalies using Isolation Forest
- Generate visualizations in the `output/` directory
- Print a summary report to the console

### Custom Configuration

Specify a different configuration file:

```bash
python src/main.py --config config/payment-api.yaml
```

### Override Log File

Override the log file path from the configuration:

```bash
python src/main.py --log-file /path/to/your/logfile.log
```

### Structured Data Input

The system supports structured data from various sources:

**CSV files:**
```bash
python src/main.py --config config/jop-core-twid-service.yaml --log-file data.csv --input-type csv --timestamp-column timestamp
```

**JSON files:**
```bash
python src/main.py --config config/jop-core-twid-service.yaml --log-file data.json --input-type json --timestamp-column timestamp
```

**Database (requires sqlalchemy):**
```bash
python src/main.py --log-file "sqlite:///mydb.db" --input-type database --timestamp-column timestamp --query "SELECT * FROM logs"
```

**Note:** For structured data, ensure your CSV/JSON has columns like:
- `timestamp` (or specify with `--timestamp-column`)
- `level` (log level: INFO, ERROR, etc.)
- `message` (log message)
- Any other fields you want to use for feature engineering

### API Error Table Integration

The system now supports Oracle table structure for API error tracking. This is useful when you have a database table tracking API errors with the following structure:

**Oracle Table Structure:**
- `APINAME` (VARCHAR2): Name of the API
- `API_ENDPOINT_URL` (VARCHAR2): API endpoint URL
- `REQUEST_OBJ` (CLOB): Request object (JSON string)
- `RESPONSE_OBJ` (CLOB): Response object (JSON string)
- `ERROR_CODE` (VARCHAR2): Error code (if any)
- `ERROR_MSG` (VARCHAR2): Error message
- `CREATE_DATE` (DATE): Timestamp of the error
- `SERVICE_NAME` (VARCHAR2): Service name
- `ORDER_REF_NUM` (VARCHAR2): Order reference number

**Usage with CSV export from Oracle:**

**Train Mode (fit model on historical data):**
```bash
python src/main.py --config config/api-errors-table.yaml \
  --input-type csv --timestamp-column CREATE_DATE \
  --mode train \
  --model-path models/api_errors_model.pkl
```

**Predict Mode (score new data using saved model):**
```bash
python src/main.py --config config/api-errors-table.yaml \
  --data-file logs/new_data.csv \
  --input-type csv --timestamp-column CREATE_DATE \
  --mode predict \
  --model-path models/api_errors_model.pkl
```

The system automatically:
- Detects `CREATE_DATE` as the timestamp column
- Extracts features from API names, error codes, service names, and request/response objects
- Creates visualizations showing anomalies by service name or error code
- Identifies anomalous API calls based on patterns in error codes, messages, and service behavior

**Train vs Predict Modes:**
- **Train mode**: Fits a new model on your data, saves the model and feature metadata for future use
- **Predict mode**: Loads a previously trained model and feature metadata to score new data consistently

**Sample CSV file:** `logs/api_errors_table.csv` contains 50 sample records demonstrating the format.

### Command-Line Options

- `--config`: Path to configuration YAML file (default: `config/api-errors-table.yaml`)
- `--data-file`: Override data file path from config (optional)
- `--input-type`: Input data type - `csv`, `json`, or `database` (default: auto-detect from file extension)
- `--timestamp-column`: Name of timestamp column for structured data (default: `timestamp`, auto-detects CREATE_DATE)
- `--mode`: Operation mode - `train` (fit model) or `predict` (score new data) (default: `train`)
- `--model-path`: Path to save/load the trained model (default: `models/isolation_forest_model.pkl`)
- `--feature-metadata-path`: Path to save/load feature metadata (default: `models/feature_metadata.json`)

## Log Format

The system expects logs in the following format:

```
YYYY-MM-DD HH:MM:SS LEVEL Message latency=XXXms
```

Example:
```
2025-01-02 14:21:33 INFO Payment success latency=120ms
2025-01-02 14:21:35 ERROR Redis timeout latency=2300ms
```

**Note:** The latency field is optional. Logs without latency will have their latency filled with the median value.

## Configuration

Configuration files are YAML format and include:

- **Service settings**: Name, log file path, output directory
- **Feature extraction**: Log level mappings, latency patterns, time features
- **Model parameters**: Isolation Forest settings (contamination, random_state, etc.)
- **Visualization settings**: Figure size, colors, output format

See `config/payment-api.yaml` for a complete example.

## Output

The system generates:

1. **Console Summary**: 
   - Total entries processed
   - Number of anomalies detected
   - Anomaly score statistics
   - Sample anomalous entries

2. **Visualizations** (saved to `output/` directory):
   - `payment-api_latency_over_time.png`: Latency over time with anomalies highlighted
   - `payment-api_anomaly_distribution.png`: Anomaly distribution by log level

## Extending to New Services

To add a new service:

1. **Create a new configuration file** in `config/`:
   ```yaml
   service:
     name: your-service-name
     log_file: logs/your-service.log
     output_dir: output
   # ... rest of configuration
   ```

2. **Run with the new config**:
   ```bash
   python src/main.py --config config/your-service.yaml
   ```

## Dependencies

- **pandas**: Data manipulation and analysis
- **scikit-learn**: Machine learning (Isolation Forest)
- **matplotlib**: Visualization
- **pyyaml**: Configuration file parsing
- **numpy**: Numerical operations (dependency of pandas/scikit-learn)

## Algorithm: Isolation Forest

Isolation Forest is an unsupervised anomaly detection algorithm that:
- Works well with high-dimensional data
- Doesn't require labeled data
- Is efficient for batch processing
- Identifies anomalies as data points that are "easy to isolate"

The contamination parameter controls the expected proportion of anomalies in the data (default: 10%).

## Limitations

- Batch processing only (no real-time streaming)
- Requires logs to follow the specified format
- Latency values must be in milliseconds
- Designed for single-service analysis (can be extended)

## License

This is a learning/portfolio project. Feel free to use and modify as needed.

## Contributing

This is a portfolio project, but suggestions and improvements are welcome!

