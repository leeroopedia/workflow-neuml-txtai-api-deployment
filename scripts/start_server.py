#!/usr/bin/env python3
"""
Start the txtai API server.

This is the main entry point for running the txtai REST API. It reads
a YAML configuration file, sets up the environment, and launches the
FastAPI application via uvicorn.

Usage:
    # Start with default config
    python scripts/start_server.py

    # Specify a configuration file
    python scripts/start_server.py --config config/full.yml

    # Enable token authentication
    python scripts/start_server.py --token my-secret-token

    # Development mode with auto-reload
    python scripts/start_server.py --reload

    # Production with multiple workers
    python scripts/start_server.py --workers 4 --host 0.0.0.0 --port 8080
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.server import configure_and_start, validate_config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Start the txtai API server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--config",
        default="config/basic.yml",
        help="Path to the YAML configuration file (default: config/basic.yml)",
    )
    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Bind address (default: 0.0.0.0)",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port number (default: 8000)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Number of uvicorn workers (default: 1)",
    )
    parser.add_argument(
        "--token",
        default=None,
        help="API bearer token for authentication (optional)",
    )
    parser.add_argument(
        "--reload",
        action="store_true",
        help="Enable auto-reload for development",
    )
    args = parser.parse_args()

    logger.info("txtai API Deployment")
    logger.info("Configuration: %s", args.config)

    configure_and_start(
        config_path=args.config,
        host=args.host,
        port=args.port,
        workers=args.workers,
        token=args.token,
        reload=args.reload,
    )


if __name__ == "__main__":
    main()
