#!/usr/bin/env python3
"""
Fetch traces from Langfuse API and upload to S3.
Usage: python fetch_traces_to_s3.py [--limit N] [--from-timestamp DATE]
"""

import argparse
import json
import os
import subprocess
import boto3
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

TRACES_DIR = Path("./traces")
S3_BUCKET = os.environ.get("S3_BUCKET", "your-traces-bucket")
S3_PREFIX = "traces"


def run_langfuse_command(args: List[str]) -> Dict[str, Any]:
    """Run langfuse CLI command and return JSON output."""
    cmd = ["langfuse", "--env", ".env", "--json"] + args
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise Exception(f"langfuse error: {result.stderr}")
    return json.loads(result.stdout)


def fetch_traces(limit: int = 10, from_timestamp: str = None) -> List[Dict[str, Any]]:
    """Fetch traces from Langfuse API."""
    args = ["api", "traces", "list", "--limit", str(limit)]
    if from_timestamp:
        args.extend(["--from-timestamp", from_timestamp])

    response = run_langfuse_command(args)
    return response.get("data", [])


def save_traces(traces: List[Dict[str, Any]]) -> int:
    """Save traces to local files."""
    TRACES_DIR.mkdir(exist_ok=True)
    saved = 0

    for trace in traces:
        trace_id = trace.get("id", "unknown")
        file_path = TRACES_DIR / f"{trace_id}.json"

        with open(file_path, "w") as f:
            json.dump(trace, f, indent=2)
        saved += 1
        print(f"Saved: {file_path}")

    return saved


def upload_to_s3() -> int:
    """Upload all traces in traces/ to S3."""
    s3_client = boto3.client("s3")

    trace_files = sorted(TRACES_DIR.glob("*.json"))
    if not trace_files:
        print("No trace files found")
        return 0

    uploaded = 0
    for file_path in trace_files:
        try:
            with open(file_path) as f:
                trace = json.load(f)

            timestamp = trace.get("timestamp", datetime.now().isoformat())
            try:
                date = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            except:
                date = datetime.now()

            s3_key = f"{S3_PREFIX}/{date.strftime('%Y/%m/%d')}/{file_path.name}"
            s3_client.upload_file(str(file_path), S3_BUCKET, s3_key)
            print(f"Uploaded: s3://{S3_BUCKET}/{s3_key}")
            uploaded += 1

        except Exception as e:
            print(f"Error processing {file_path}: {e}")

    return uploaded


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=10, help="Number of traces to fetch")
    parser.add_argument("--from-timestamp", type=str, help="Fetch traces from date (ISO 8601)")
    parser.add_argument("--skip-upload", action="store_true", help="Skip S3 upload")
    args = parser.parse_args()

    print(f"Fetching up to {args.limit} traces from Langfuse...")
    traces = fetch_traces(args.limit, args.from_timestamp)
    print(f"Found {len(traces)} traces")

    print(f"\nSaving traces to {TRACES_DIR}/...")
    saved = save_traces(traces)
    print(f"Saved {saved} trace files")

    if not args.skip_upload:
        print(f"\nUploading to S3...")
        uploaded = upload_to_s3()
        print(f"Uploaded {uploaded} files to s3://{S3_BUCKET}")
    else:
        print("\nSkipping S3 upload")


if __name__ == "__main__":
    main()