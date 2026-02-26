# MLOps Batch Job

A minimal MLOps-style batch processing pipeline that demonstrates reproducibility, observability, and containerized execution.

## Project Structure
- `run.py`: The core python script performing batch processing on OHLCV data.
- `config.yaml`: Configuration defining pipeline params (seed, window, version).
- `data.csv`: Synthetic dataset mimicking OHLCV data.
- `requirements.txt`: Python package dependencies.
- `Dockerfile`: Defines the Docker image for isolated and consistent execution.
- `metrics.json`: Sample output mapping the success result.
- `run.log`: Sample log execution trace.

## Local Execution
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the job locally:
   ```bash
   python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
   ```

## Docker Execution
1. Build the Docker image:
   ```bash
   docker build -t mlops-task .
   ```
2. Run the container:
   ```bash
   docker run --rm mlops-task
   ```

## Example `metrics.json`
```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.4990,
    "latency_ms": 127,
    "seed": 42,
    "status": "success"
}
```
