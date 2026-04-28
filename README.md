# Langfuse Traces to S3 Pipeline

Pipeline to collect traces from langfuse-skills + claude-cli and batch upload them to S3.

## Overview

```
[langfuse-skills + claude-cli] → [Local JSON files] → [S3 Batch Upload]
```

## Prerequisites

- Python 3.12+
- AWS credentials configured (`aws configure`)
- boto3 library

### Install Dependencies

```bash
pip3 install --break-system-packages boto3
```

### Configure AWS

```bash
aws configure
# Enter your AWS Access Key ID
# Enter your AWS Secret Access Key
# Enter default region name (e.g., ap-southeast-1)
# Enter default output format (json)
```

## Folder Structure

```
project/
├── traces/                    # Output from langfuse-skills + claude-cli
│   ├── 3a087bc3.json
│   └── ...
├── scripts/
│   └── upload_traces_to_s3.py # Batch upload script
└── README.md
```

## Step-by-Step Process

### Step 1: Generate Traces

Run langfuse-skills with claude-cli to generate traces:

```bash
# Example: using langfuse-skills to get traces
claude [command to generate traces]
```

Traces will be saved to the `traces/` folder as JSON files.

### Step 2: Create S3 Bucket (First Time Only)

```bash
# Create a new bucket
aws s3 mb s3://your-bucket-name
```

### Step 3: Upload to S3

```bash
# Set your bucket name and run the script
S3_BUCKET=your-bucket-name python3 scripts/upload_traces_to_s3.py
```

### Step 4: Verify Upload

```bash
# List files in S3
aws s3 ls s3://your-bucket-name/traces/2026/04/28/
```

## Script Options

```bash
python3 scripts/upload_traces_to_s3.py --batch-size N
```

| Option | Default | Description |
|--------|---------|-------------|
| `--batch-size` | 10 | Log progress every N files |

## S3 Output Structure

Traces are organized by date:

```
s3://your-bucket/traces/YYYY/MM/DD/trace_id.json
```

Example:
```
s3://poridhian-traces-20260428/traces/2026/04/28/3a087bc3.json
s3://poridhian-traces-20260428/traces/2026/04/28/fce5582c.json
```

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `S3_BUCKET` | Yes | S3 bucket name |

## Complete Workflow Example

```bash
# 1. Generate traces (your existing process)
# claude [your command]

# 2. Upload to S3
S3_BUCKET=poridhian-traces-20260428 python3 scripts/upload_traces_to_s3.py

# 3. Verify
aws s3 ls s3://poridhian-traces-20260428/traces/$(date +%Y/%m/%d)/
```

## Troubleshooting

### No trace files found
- Ensure JSON files exist in `./traces/` directory
- Check file permissions

### AWS Access Denied
- Verify AWS credentials: `aws configure list`
- Check S3 bucket permissions

### boto3 not installed
```bash
pip3 install --break-system-packages boto3
```

## Future Enhancements

- [ ] Add trace processing/transformation before upload
- [ ] Move processed files to archive folder
- [ ] Upload manifest file with batch metadata
- [ ] Add cron scheduling for automated uploads

