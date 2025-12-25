import click
import logging

from agents.log_agent import create_log_agent

logger = logging.getLogger(__name__)


@click.command()
def run():
    """Start interactive CloudWatch Logs analysis agent."""
    agent = create_log_agent()

    click.echo("=" * 60)
    click.echo("CloudWatch Logs Analysis Agent")
    click.echo("=" * 60)
    click.echo("Ask me about your CloudWatch logs!")
    click.echo()
    click.echo("Examples:")
    click.echo("  - What errors occurred in /aws/lambda/api in the last hour?")
    click.echo("  - Analyze /aws/ecs/backend-service from last 2 hours for memory issues")
    click.echo("  - Show me exceptions in /aws/lambda/payment-api since yesterday")
    click.echo()
    click.echo("Type 'exit', 'quit', or 'q' to quit.")
    click.echo("=" * 60)

    while True:
        try:
            user_input = click.prompt("\n>", prompt_suffix=" ", default="", show_default=False)
            user_input = user_input.strip()

            if not user_input:
                continue

            if user_input.lower() in ["exit", "quit", "q"]:
                click.echo("Goodbye!")
                break

            result = agent(prompt=[{"text": user_input}])
            click.echo(f"\n{result}")

        except click.exceptions.Abort:
            # Handle Ctrl+C gracefully
            click.echo("\nGoodbye!")
            break
        except Exception as e:
            logger.error(f"Error: {e}", exc_info=True)
            click.echo(f"\nError: {e}", err=True)
