import os
from enum import StrEnum
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DEBUG = os.getenv("DEBUG", "False") == "True"
APP_ID = "cv.logs"

AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", False)
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", False)
AWS_PROFILE_NAME = os.getenv("AWS_PROFILE_NAME", False)
AWS_REGION = os.getenv("AWS_REGION", "eu-central-1")
AWS_ASSUME_ROLE = os.getenv("AWS_ASSUME_ROLE", False)

# Parallel processing limits
MAX_CHUNKS_TO_PROCESS = int(os.getenv("MAX_CHUNKS_TO_PROCESS", "5"))

# CloudWatch Logs configuration
class LogGroups(StrEnum):
    """Known CloudWatch log groups for type-safe references."""
    RISPRO1 = "/aws/rds/instance/risproola/postgresql"
    PROJECT = "/mi-proyecto/app"
    KUKA = "/aws/rds/instance/kuka/postgresql"


def get_known_log_groups() -> list[str]:
    """
    Get list of known log groups from environment variable or defaults.

    Combines:
    1. Environment variable KNOWN_LOG_GROUPS (comma-separated)
    2. Default log groups from LogGroups enum

    Returns:
        List of log group names
    """
    env_groups = [
        group.strip()
        for group in os.getenv("KNOWN_LOG_GROUPS", "").split(",")
        if group.strip()
    ]

    if env_groups:
        return env_groups

    # Default: all values from LogGroups enum
    return [group.value for group in LogGroups]


# For backward compatibility and convenience
KNOWN_LOG_GROUPS = get_known_log_groups()


class Models(StrEnum):
    CLAUDE_45 = "eu.anthropic.claude-sonnet-4-5-20250929-v1:0"
