"""Command-line entry point: `poe2-tools serve` runs the local web UI."""

import argparse

import uvicorn

from poe2_tools.web_app import create_app

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765


def main(argv: list[str] | None = None) -> None:
    """Parse arguments and start the web server bound to localhost."""
    parser = argparse.ArgumentParser(prog="poe2-tools")
    subcommands = parser.add_subparsers(dest="command", required=True)
    serve = subcommands.add_parser("serve", help="Run the local web UI")
    serve.add_argument("--port", type=int, default=DEFAULT_PORT)
    arguments = parser.parse_args(argv)
    if arguments.command == "serve":
        port: int = arguments.port
        uvicorn.run(create_app(), host=DEFAULT_HOST, port=port)
