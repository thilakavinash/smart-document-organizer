"""
DOCUMENTIQ

Gemini Configuration
"""

from dotenv import load_dotenv
import os

# Load .env
load_dotenv()

MODEL_NAME = os.getenv(
    "LLM_MODEL",
    "gemini-2.5-pro",
)

API_KEY = os.getenv(
    "LLM_API_KEY",
)

TEMPERATURE = float(
    os.getenv(
        "LLM_TEMPERATURE",
        0.1,
    )
)

MAX_OUTPUT_TOKENS = int(
    os.getenv(
        "LLM_MAX_OUTPUT_TOKENS",
        4096,
    )
)

TIMEOUT = int(
    os.getenv(
        "LLM_TIMEOUT_SECONDS",
        30,
    )
)

if not API_KEY:
    raise RuntimeError(
        "LLM_API_KEY not found in .env"
    )