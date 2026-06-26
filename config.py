import os

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
MODEL_NAME = "claude-sonnet-4-20250514"
MAX_TOKENS = 4096
BATCH_SIZE = 30
DATA_DIR = "data"
REPORTS_DIR = "reports"
