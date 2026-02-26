import argparse
import logging
import json
import yaml
import pandas as pd
import numpy as np
import time
import sys
import os

def setup_logging(log_file):
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    if logger.hasHandlers():
        logger.handlers.clear()
        
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    
    fh = logging.FileHandler(log_file)
    fh.setFormatter(formatter)
    logger.addHandler(fh)
    
    sh = logging.StreamHandler(sys.stdout)
    sh.setFormatter(formatter)
    logger.addHandler(sh)

def write_error_metrics(output_file, error_message, version="unknown"):
    metrics = {
        "version": version,
        "status": "error",
        "error_message": str(error_message)
    }
    try:
        with open(output_file, 'w') as f:
            json.dump(metrics, f, indent=4)
        print(json.dumps(metrics, indent=4))
    except Exception as e:
        logging.error(f"Failed to write error metrics: {e}")

def write_success_metrics(output_file, version, rows_processed, signal_rate, latency_ms, seed):
    metrics = {
        "version": version,
        "rows_processed": int(rows_processed),
        "metric": "signal_rate",
        "value": float(round(signal_rate, 4)),
        "latency_ms": int(latency_ms),
        "seed": seed,
        "status": "success"
    }
    with open(output_file, 'w') as f:
        json.dump(metrics, f, indent=4)
    print(json.dumps(metrics, indent=4))

def main():
    start_time = time.time()
    
    parser = argparse.ArgumentParser(description="MLOps Batch Job")
    parser.add_argument('--input', required=True, help='Input CSV file')
    parser.add_argument('--config', required=True, help='Config YAML file')
    parser.add_argument('--output', required=True, help='Output JSON file')
    parser.add_argument('--log-file', required=True, dest='log_file', help='Log file')
    args = parser.parse_args()

    setup_logging(args.log_file)
    logging.info("Job started")

    version = "unknown"
    try:
        if not os.path.exists(args.config):
            raise FileNotFoundError(f"Config file not found: {args.config}")
            
        with open(args.config, 'r') as f:
            try:
                config = yaml.safe_load(f)
            except yaml.YAMLError as e:
                raise ValueError(f"Invalid YAML config: {e}")
                
        if not isinstance(config, dict):
            raise ValueError("Config must be a YAML dictionary")
            
        if 'version' in config:
            version = str(config['version'])
            
        for key in ['seed', 'window', 'version']:
            if key not in config:
                raise ValueError(f"Missing required config field: {key}")
                
        seed = int(config['seed'])
        window = int(config['window'])
        logging.info("Config loaded and validated")
        
        np.random.seed(seed)
        
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Input file not found: {args.input}")
            
        try:
            df = pd.read_csv(args.input)
        except pd.errors.EmptyDataError:
            raise ValueError("Empty input file")
        except Exception as e:
            raise ValueError(f"Invalid CSV file structure: {e}")
            
        if df.empty:
            raise ValueError("Empty dataset")
            
        if 'close' not in df.columns:
            raise ValueError("Required column 'close' missing")
            
        rows_processed = len(df)
        logging.info(f"Dataset loaded successfully. Rows: {rows_processed}")
        
        logging.info("Computing rolling mean")
        rolling_mean = df['close'].rolling(window=window).mean()
        
        logging.info("Generating signals")
        valid_idx = df['close'].notna() & rolling_mean.notna()
        df['signal'] = np.nan
        df.loc[valid_idx, 'signal'] = (df.loc[valid_idx, 'close'] > rolling_mean[valid_idx]).astype(int)
        
        signal_rate = float(df.loc[valid_idx, 'signal'].mean()) if valid_idx.sum() > 0 else 0.0
        
        end_time = time.time()
        latency_ms = int((end_time - start_time) * 1000)
        
        logging.info(f"Metrics summary - rows_processed: {rows_processed}, signal_rate: {signal_rate:.4f}, latency_ms: {latency_ms}")
        write_success_metrics(args.output, version, rows_processed, signal_rate, latency_ms, seed)
        logging.info("Job completed successfully")
        sys.exit(0)
        
    except Exception as e:
        error_msg = str(e)
        logging.error(f"Job failed: {error_msg}")
        write_error_metrics(args.output, error_msg, version)
        sys.exit(1)

if __name__ == "__main__":
    main()
