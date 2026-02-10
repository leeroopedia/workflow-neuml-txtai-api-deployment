"""
Server configuration and startup utilities for txtai API deployment.

This module provides helper functions for configuring and launching
the txtai API server with proper environment setup.

Usage:
    from src.server import configure_and_start

    configure_and_start("config/basic.yml", host="0.0.0.0", port=8000)
"""

import logging
import os
from pathlib import Path
from typing import Optional

import yaml

logger = logging.getLogger(__name__)


def validate_config(config_path: str) -> dict:
    """Validate that a YAML configuration file exists and is parseable.

    Args:
        config_path: Path to the YAML configuration file.

    Returns:
        Parsed configuration dictionary.

    Raises:
        FileNotFoundError: If the config file does not exist.
        yaml.YAMLError: If the config file is not valid YAML.
    """
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    with open(path, "r") as f:
        config = yaml.safe_load(f)

    if not isinstance(config, dict):
        raise ValueError(f"Configuration must be a YAML mapping, got: {type(config).__name__}")

    logger.info("Configuration loaded from %s", config_path)
    logger.info("Configured components: %s", ", ".join(config.keys()))

    return config


def setup_environment(config_path: str, token: Optional[str] = None) -> None:
    """Set environment variables required by the txtai API.

    Args:
        config_path: Path to the YAML configuration file.
        token: Optional API bearer token for authentication.
    """
    os.environ["CONFIG"] = str(Path(config_path).resolve())

    if token:
        os.environ["TOKEN"] = token
        logger.info("API token authentication enabled")


def configure_and_start(
    config_path: str,
    host: str = "0.0.0.0",
    port: int = 8000,
    workers: int = 1,
    token: Optional[str] = None,
    reload: bool = False,
) -> None:
    """Configure environment and start the txtai API server.

    This function validates the configuration, sets up environment variables,
    and launches uvicorn to serve the txtai FastAPI application.

    Args:
        config_path: Path to the YAML configuration file.
        host: Bind address for the server.
        port: Port number for the server.
        workers: Number of uvicorn worker processes.
        token: Optional API bearer token for authentication.
        reload: Enable auto-reload for development.
    """
    import uvicorn

    # Validate config before starting
    validate_config(config_path)

    # Set up environment
    setup_environment(config_path, token)

    logger.info("Starting txtai API server on %s:%d", host, port)

    uvicorn.run(
        "txtai.api:app",
        host=host,
        port=port,
        workers=workers,
        reload=reload,
    )
