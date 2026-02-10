"""
Security utilities for txtai API deployment.

Provides helpers for generating and validating API tokens,
and for configuring token-based authentication.

Usage:
    from src.security import generate_token, hash_token

    token = generate_token()
    print(f"Set TOKEN={token} before starting the server")
"""

import hashlib
import logging
import secrets
from typing import Optional

logger = logging.getLogger(__name__)


def generate_token(length: int = 32) -> str:
    """Generate a cryptographically secure API token.

    Args:
        length: Number of random bytes (token will be hex-encoded, so
                the resulting string is twice this length).

    Returns:
        Hex-encoded random token string.
    """
    return secrets.token_hex(length)


def hash_token(token: str) -> str:
    """Compute the SHA-256 hash of a token.

    txtai stores and compares token hashes rather than plaintext tokens.
    This function replicates the hashing logic used by txtai's
    Authorization class.

    Args:
        token: Plaintext token string.

    Returns:
        Hex-encoded SHA-256 hash.
    """
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def validate_token_format(token: Optional[str]) -> bool:
    """Check whether a token string is non-empty and printable.

    Args:
        token: Token string to validate.

    Returns:
        True if the token is valid, False otherwise.
    """
    if not token or not token.strip():
        return False
    return token.isprintable()
