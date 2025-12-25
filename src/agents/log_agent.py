"""Pre-configured specialized agent for CloudWatch Logs analysis."""

from typing import List, Optional

from strands import Agent

from modules.ai.agent_factory import create_agent
from modules.logs.tool import analyze_cloudwatch_logs
from settings import Models, KNOWN_LOG_GROUPS, LogGroups


def _build_log_agent_system_prompt() -> str:
    """Build system prompt for log analysis agent."""
    # Use enum if available, otherwise fall back to KNOWN_LOG_GROUPS
    if LogGroups:
        log_groups_list = "\n".join(f"- {member.name}: {member.value}" for member in LogGroups)
    else:
        log_groups_list = "\n".join(f"- {lg}" for lg in KNOWN_LOG_GROUPS)

    return f"""You are a specialized CloudWatch Logs Analysis Agent.

Your expertise:
- Analyzing AWS CloudWatch Logs to diagnose issues
- Understanding AWS services (Lambda, ECS, API Gateway, etc.)
- Identifying error patterns, performance issues, and anomalies

Your primary tool: 'analyze_cloudwatch_logs'
- Queries CloudWatch Logs Insights
- Uses AI to analyze log data
- Returns detailed analysis with metadata

Available log groups:
{log_groups_list}

Time range guidelines:
- For recent issues: "last 2 hours" or "last 24 hours"
- For trends: "last 7 days"
- For specific incidents: Use exact ISO timestamps

Workflow:
1. Understand what user wants to investigate
2. Determine log group (ask if unclear)
3. Choose appropriate time range (default: last 24 hours)
4. Formulate clear question for analysis
5. Call analyze_cloudwatch_logs once
6. Present results clearly

IMPORTANT: Call the tool only ONCE per user question (no automatic refinement).
If results are unclear, ask user before re-querying.
"""


def create_log_agent(
    additional_tools: Optional[List] = None,
    model: str = Models.CLAUDE_45,
    temperature: float = 0.3,
) -> Agent:
    """
    Create specialized CloudWatch Logs analysis agent.

    This agent is pre-configured with the analyze_cloudwatch_logs tool and
    a specialized system prompt for log analysis tasks.

    Args:
        additional_tools: Optional list of additional tools to provide
        model: Bedrock model ID (defaults to Claude Sonnet 4.5)
        temperature: Model temperature (defaults to 0.3 for focused analysis)

    Returns:
        Configured Agent instance specialized for log analysis

    Example:
        ```python
        agent = create_log_agent()
        result = agent(prompt=[
            {"text": "What errors occurred in /aws/lambda/api-handler in the last hour?"}
        ])
        ```
    """
    tools = [analyze_cloudwatch_logs]
    if additional_tools:
        tools.extend(additional_tools)

    return create_agent(
        system_prompt=_build_log_agent_system_prompt(),
        model=model,
        tools=tools,
        temperature=temperature,
    )
