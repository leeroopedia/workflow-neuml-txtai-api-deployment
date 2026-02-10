"""
CORS middleware extension for the txtai API.

Adds Cross-Origin Resource Sharing headers so that browser-based
clients (e.g., a React frontend) can call the API.

Usage:
    Set the environment variable before starting the server:
        EXTENSIONS=src.extensions.cors.CORSExtension

    Or import and use directly:
        from src.extensions.cors import CORSExtension
        extension = CORSExtension()
        extension(app)
"""

import logging
import os
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

logger = logging.getLogger(__name__)

# Default allowed origins (override via CORS_ORIGINS env var)
DEFAULT_ORIGINS = ["http://localhost:3000", "http://localhost:8080"]


class CORSExtension:
    """FastAPI extension that adds CORS middleware.

    Reads allowed origins from the CORS_ORIGINS environment variable
    (comma-separated). Falls back to DEFAULT_ORIGINS if not set.
    """

    def __init__(self, origins: Optional[list[str]] = None):
        """Initialize the CORS extension.

        Args:
            origins: List of allowed origin URLs. If None, reads from
                     CORS_ORIGINS env var or uses defaults.
        """
        if origins is not None:
            self.origins = origins
        else:
            env_origins = os.environ.get("CORS_ORIGINS", "")
            self.origins = (
                [o.strip() for o in env_origins.split(",") if o.strip()]
                if env_origins
                else DEFAULT_ORIGINS
            )

    def __call__(self, app: FastAPI) -> None:
        """Add CORS middleware to the FastAPI application.

        Args:
            app: The FastAPI application instance.
        """
        app.add_middleware(
            CORSMiddleware,
            allow_origins=self.origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        logger.info("CORS enabled for origins: %s", self.origins)
