from .log import run as log
from .agent import run as agent


def setup_commands(cli):
    cli.add_command(cmd=log, name="log")
    cli.add_command(cmd=agent, name="agent")
