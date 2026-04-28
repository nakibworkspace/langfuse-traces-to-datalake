# Langfuse Traces to S3 Pipeline

Pipeline to fetch traces from Langfuse API and batch upload them to S3.

## Two Workflow Options

| Option | Description |
|--------|-------------|
| **Option A: CLI + Script** | Use langfuse-cli + Python script for automated fetching |
| **Option B: Claude Code + Skill** | Use Claude Code with langfuse skill to manually get traces |

---

## Option A: CLI + Script (Automated)

```
[Langfuse CLI] → [Python Script] → [Local JSON] → [S3]
```

### Overview

```
[Langfuse API] → [Fetch Script] → [Local JSON files] → [S3 Batch Upload]
```

## Prerequisites

- Node.js + npm (for langfuse-cli)
- Python 3.12+
- AWS credentials configured (`aws configure`)
- boto3 library

### Install Dependencies

```bash
# Install langfuse-cli
npm install -g langfuse-cli

# Install boto3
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

### Configure Langfuse

Copy `.env.example` to `.env` and add your Langfuse credentials:

```bash
cp .env.example .env
```

Then edit `.env` with your values:
- `LANGFUSE_PUBLIC_KEY` - Your Langfuse public key
- `LANGFUSE_SECRET_KEY` - Your Langfuse secret key
- `LANGFUSE_HOST` - Your Langfuse host (default: https://cloud.langfuse.com)
- `S3_BUCKET` - Your S3 bucket name

## Folder Structure

```
project/
├── traces/                        # Output from fetch script
│   └── *.json
├── scripts/
│   ├── upload_traces_to_s3.py    # Upload existing local traces to S3
│   └── fetch_traces_to_s3.py      # Fetch from Langfuse + upload to S3
├── .env                           # Your credentials (not in git)
├── .env.example                   # Template for credentials
└── README.md
```

## Step-by-Step Process

### Step 1: Set Up Credentials

```bash
# Copy example env file
cp .env.example .env

# Edit with your credentials
nano .env
```

### Step 2: Test Langfuse Connection

```bash
# List your traces
langfuse --env .env api traces list --limit 5
```

### Step 3: Fetch and Upload to S3

```bash
# Fetch latest 10 traces and upload to S3
python3 scripts/fetch_traces_to_s3.py

# Or fetch with custom limit
python3 scripts/fetch_traces_to_s3.py --limit 50

# Fetch traces from a specific date
python3 scripts/fetch_traces_to_s3.py --from-timestamp 2026-04-01T00:00:00Z

# Fetch only (skip S3 upload)
python3 scripts/fetch_traces_to_s3.py --skip-upload
```

### Step 4: Verify Upload

```bash
# List files in S3
aws s3 ls s3://your-bucket-name/traces/2026/04/28/
```

## Script Options

### fetch_traces_to_s3.py

| Option | Default | Description |
|--------|---------|-------------|
| `--limit` | 10 | Number of traces to fetch |
| `--from-timestamp` | - | Fetch traces from date (ISO 8601) |
| `--skip-upload` | false | Skip S3 upload |

### upload_traces_to_s3.py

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
s3://poridhian-traces-20260428/traces/2026/04/28/abc123.json
s3://poridhian-traces-20260428/traces/2026/04/28/def456.json
```

## Complete Workflow Example

```bash
# 1. Configure credentials
cp .env.example .env
nano .env

# 2. Fetch traces from Langfuse and upload to S3
python3 scripts/fetch_traces_to_s3.py --limit 100

# 3. Verify
aws s3 ls s3://your-bucket/traces/$(date +%Y/%m/%d)/
```

## Troubleshooting

### Langfuse authentication error
- Verify credentials in `.env` file
- Check public/secret key format

### No traces found
- Try increasing `--limit`
- Check `--from-timestamp` filter

### AWS Access Denied
- Verify AWS credentials: `aws configure list`
- Check S3 bucket permissions

### boto3 not installed
```bash
pip3 install --break-system-packages boto3
```

---

## Option B: Claude Code + Skill (Manual)

Use Claude Code with the langfuse skill to interactively get traces.

### Setup

The langfuse skill is already installed in `skills/langfuse/`.

### Workflow

1. **Start Claude Code** in your project:
   ```bash
   claude
   ```

2. **The skill activates automatically** when you ask about Langfuse. You can then:
   - Query traces from Langfuse
   - Get trace details
   - Export traces to files

3. **Save traces to local files** - the skill will help you save them to `traces/` folder

4. **Upload to S3** using the upload script:
   ```bash
   S3_BUCKET=your-bucket python3 scripts/upload_traces_to_s3.py
   ```

### Example Prompts for Claude Code

Once the skill is active, try:

```
# List recent traces
"List my recent traces from Langfuse"

# Get a specific trace
"Get trace details for trace_id_123"

# Export traces to files
"Export the last 10 traces to the traces/ folder"
```

### Skill Files

| File | Description |
|------|-------------|
| `skills/langfuse/SKILL.md` | Main skill definition |
| `skills/langfuse/references/` | Additional reference docs |

---

## Future Enhancements

- [ ] Add trace processing/transformation before upload
- [ ] Move processed files to archive folder
- [ ] Upload manifest file with batch metadata
- [ ] Add cron scheduling for automated fetches