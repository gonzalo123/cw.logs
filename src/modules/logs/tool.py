"""CloudWatch Logs analysis tool for Strands agents."""

import logging
from datetime import datetime, timezone
from typing import Annotated, Optional, Union

from strands import tool

from modules.logs.main import ask_to_log, DEFAULT_CW_SQL
from modules.logs.time_parser import parse_time_range
from settings import MAX_CHUNKS_TO_PROCESS, LogGroups

logger = logging.getLogger(__name__)


@tool
def analyze_cloudwatch_logs(
    log_group: Annotated[
        Union[LogGroups, str],
        "CloudWatch log group name to query. Can use LogGroups enum or string (e.g., '/aws/lambda/my-function')",
    ],
    question: Annotated[str, "Question to answer about the logs"],
    time_range: Annotated[
        Optional[str],
        "Time range to analyze. Examples: 'last 2 hours', 'last 24 hours', 'since yesterday', "
        "'2025-12-10 to 2025-12-12', '2025-12-14T10:00:00 to 2025-12-14T12:00:00'. "
        "Defaults to 'last 24 hours' if not specified.",
    ] = None,
    start_time: Annotated[
        Optional[str],
        "Start datetime in ISO format (e.g., '2025-12-14T10:00:00'). "
        "Use this OR time_range, not both. Timezone assumed UTC if not specified.",
    ] = None,
    end_time: Annotated[
        Optional[str],
        "End datetime in ISO format (e.g., '2025-12-14T12:00:00'). "
        "Defaults to now if start_time provided but end_time is not. Timezone assumed UTC.",
    ] = None,
    cloudwatch_sql: Annotated[
        Optional[str],
        "CloudWatch Insights query string. Examples: 'fields @timestamp, @message | sort @timestamp asc', "
        "'fields @timestamp, @message | filter @message like /ERROR/', "
        "'fields @timestamp, level, userId | filter level = \"ERROR\"'. "
        "Defaults to retrieving timestamp and message fields sorted by time.",
    ] = None,
) -> dict:
    """
    Analyze AWS CloudWatch Logs to answer questions about application behavior, errors, and patterns.

    This tool queries CloudWatch Logs Insights, retrieves log data, and uses AI analysis to answer
    your questions. It automatically handles large datasets through parallel chunking (up to 10,000 records)
    and provides intelligent insights about your logs.

    Use cases:
    - Investigate errors or exceptions in your applications
    - Analyze user behavior patterns
    - Identify performance bottlenecks
    - Track specific events or transactions
    - Generate summaries of log activity

    Time specification options:
    1. Natural language: "last 2 hours", "since yesterday", "last 7 days"
    2. Time range string: "2025-12-10 to 2025-12-12"
    3. Explicit start/end: Use start_time and end_time parameters
    4. Default: If nothing specified, analyzes last 24 hours

    Cost and safety limits:
    - Maximum dataset size: {MAX_CHUNKS_TO_PROCESS} chunks (configurable via MAX_CHUNKS_TO_PROCESS env var)
    - Each chunk = 2000 log records
    - Large queries are automatically split into parallel workers for efficient processing

    Returns:
        Dictionary with status, analysis content, and metadata
    """
    logger.debug(f"cloudwatch_sql: {cloudwatch_sql}")
    try:
        # Handle LogGroups enum
        log_group_str = log_group.value if isinstance(log_group, LogGroups) else log_group

        # Parse time range
        if time_range and (start_time or end_time):
            return {
                "status": "error",
                "content": [
                    {
                        "text": "Cannot specify both 'time_range' and 'start_time/end_time'. Use one or the other."
                    }
                ],
            }

        if time_range:
            # Parse natural language or structured time range
            start_dt, end_dt = parse_time_range(time_range)
        elif start_time:
            # Parse explicit ISO times
            start_dt = _parse_iso_datetime(start_time)
            end_dt = _parse_iso_datetime(end_time) if end_time else datetime.now(timezone.utc)
        else:
            # Default: last 24 hours
            logger.info("No time range specified, defaulting to last 24 hours")
            start_dt, end_dt = parse_time_range("last 24 hours")

        # Validate time range
        if start_dt >= end_dt:
            return {
                "status": "error",
                "content": [
                    {
                        "text": f"Invalid time range: start ({start_dt.isoformat()}) must be before end ({end_dt.isoformat()})"
                    }
                ],
            }

        # Log the query for observability
        duration_hours = (end_dt - start_dt).total_seconds() / 3600
        logger.info(
            f"Analyzing CloudWatch logs: group={log_group_str}, "
            f"range={start_dt.isoformat()} to {end_dt.isoformat()} ({duration_hours:.1f} hours), "
            f"question='{question[:50]}...'"
        )

        # Call the existing analysis function
        query = cloudwatch_sql if cloudwatch_sql else DEFAULT_CW_SQL
        analysis, metadata = ask_to_log(log_group_str, question, start_dt, end_dt, cloudwatch_sql=query)

        # Return structured response with analysis and metadata
        return {
            "status": "success",
            "content": [
                {
                    "text": f"Analysis for log group '{log_group_str}' "
                    f"from {start_dt.isoformat()} to {end_dt.isoformat()}:\n\n{analysis}"
                }
            ],
            "metadata": {
                "log_group": log_group_str,
                "time_range": f"{start_dt.isoformat()} to {end_dt.isoformat()}",
                "chunks_processed": metadata["chunks_processed"],
                "records_analyzed": metadata["records_analyzed"],
                "processing_time_seconds": metadata["processing_time_seconds"],
                "chunks_failed": metadata["chunks_failed"],
            },
        }

    except ValueError as e:
        error_msg = f"Invalid input: {str(e)}"
        logger.error(error_msg)
        return {"status": "error", "content": [{"text": error_msg}]}
    except Exception as e:
        error_msg = f"Failed to analyze logs: {type(e).__name__}: {str(e)}"
        logger.error(error_msg, exc_info=True)
        return {"status": "error", "content": [{"text": error_msg}]}


def _parse_iso_datetime(dt_str: str) -> datetime:
    """Parse ISO format datetime string, ensuring UTC timezone."""
    # Try with timezone first
    for fmt in ["%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"]:
        try:
            dt = datetime.strptime(dt_str, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt
        except ValueError:
            continue

    raise ValueError(
        f"Cannot parse datetime '{dt_str}'. "
        f"Expected formats: 'YYYY-MM-DDTHH:MM:SS', 'YYYY-MM-DD', or with timezone offset"
    )
