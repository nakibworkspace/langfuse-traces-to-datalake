#!/usr/bin/env python3
"""
Batch upload traces to S3.
Usage: python upload_traces_to_s3.py [--batch-size N]
"""

import argparse
import json
import os
import boto3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

# Configuration
TRACES_DIR = Path("./traces")
S3_BUCKET = os.environ.get("S3_BUCKET", "your-traces-bucket")
S3_PREFIX = "traces"


def load_trace(file_path: Path) -> Dict[str, Any]:
    with open(file_path) as f:
        return json.load(f)


def get_s3_key(trace: Dict[str, Any], file_name: str) -> str:
    """Generate S3 key with date partitioning."""
    # Use trace timestamp or current date
    timestamp = trace.get("timestamp", datetime.now().isoformat())
    date = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    return f"{S3_PREFIX}/{date.strftime('%Y/%m/%d')}/{file_name}"


def upload_to_s3(s3_client, file_path: Path, s3_key: str) -> None:
    s3_client.upload_file(str(file_path), S3_BUCKET, s3_key)
    print(f"Uploaded: {s3_key}")


def process_batch(traces_dir: Path, batch_size: int = 10) -> int:
    """Upload all traces in batches."""
    s3_client = boto3.client("s3")

    trace_files = sorted(traces_dir.glob("*.json"))
    if not trace_files:
        print("No trace files found")
        return 0

    uploaded = 0
    for file_path in trace_files:
        try:
            trace = load_trace(file_path)
            s3_key = get_s3_key(trace, file_path.name)
            upload_to_s3(s3_client, file_path, s3_key)
            uploaded += 1

            if uploaded % batch_size == 0:
                print(f"Processed {uploaded} files...")

        except Exception as e:
            print(f"Error processing {file_path}: {e}")

    print(f"Completed: {uploaded} files uploaded to s3://{S3_PREFIX}/")
    return uploaded


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch-size", type=int, default=10, help="Batch size for logging")
    args = parser.parse_args()

    process_batch(TRACES_DIR, args.batch_size)