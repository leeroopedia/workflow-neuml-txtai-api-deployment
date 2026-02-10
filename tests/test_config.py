"""
Tests for configuration validation and server setup utilities.
"""

import os
import sys
from pathlib import Path

import pytest
import yaml

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.server import validate_config
from src.security import generate_token, hash_token, validate_token_format


class TestConfigValidation:
    """Tests for YAML configuration validation."""

    def test_basic_config_loads(self, tmp_path: Path) -> None:
        """Basic config file loads without errors."""
        config_file = tmp_path / "test.yml"
        config_file.write_text("embeddings:\n  path: sentence-transformers/all-MiniLM-L6-v2\n")
        result = validate_config(str(config_file))
        assert "embeddings" in result

    def test_missing_config_raises(self) -> None:
        """Missing config file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            validate_config("/nonexistent/path.yml")

    def test_invalid_yaml_raises(self, tmp_path: Path) -> None:
        """Invalid YAML raises an error."""
        config_file = tmp_path / "bad.yml"
        config_file.write_text(":\n  :\n  - :\n  bad: [")
        with pytest.raises(Exception):
            validate_config(str(config_file))

    def test_non_dict_config_raises(self, tmp_path: Path) -> None:
        """Config that parses to a non-dict raises ValueError."""
        config_file = tmp_path / "list.yml"
        config_file.write_text("- item1\n- item2\n")
        with pytest.raises(ValueError, match="YAML mapping"):
            validate_config(str(config_file))

    def test_full_config_loads(self) -> None:
        """Full config file from the project loads successfully."""
        config_path = Path(__file__).resolve().parent.parent / "config" / "basic.yml"
        if config_path.exists():
            result = validate_config(str(config_path))
            assert isinstance(result, dict)

    def test_config_with_pipelines(self, tmp_path: Path) -> None:
        """Config with pipeline section loads correctly."""
        config_file = tmp_path / "pipeline.yml"
        config_file.write_text(
            "embeddings:\n"
            "  path: sentence-transformers/all-MiniLM-L6-v2\n"
            "  content: true\n"
            "pipeline:\n"
            "  summary:\n"
            "    path: sshleifer/distilbart-cnn-12-6\n"
        )
        result = validate_config(str(config_file))
        assert "pipeline" in result
        assert "summary" in result["pipeline"]


class TestSecurity:
    """Tests for security utilities."""

    def test_generate_token_length(self) -> None:
        """Generated token has expected length."""
        token = generate_token(16)
        assert len(token) == 32  # hex encoding doubles the byte count

    def test_generate_token_uniqueness(self) -> None:
        """Each generated token is unique."""
        tokens = {generate_token() for _ in range(100)}
        assert len(tokens) == 100

    def test_hash_token_deterministic(self) -> None:
        """Hashing the same token produces the same result."""
        token = "test-token-123"
        assert hash_token(token) == hash_token(token)

    def test_hash_token_differs(self) -> None:
        """Different tokens produce different hashes."""
        assert hash_token("token-a") != hash_token("token-b")

    def test_validate_token_format_valid(self) -> None:
        """Valid tokens pass format validation."""
        assert validate_token_format("abc123") is True
        assert validate_token_format(generate_token()) is True

    def test_validate_token_format_invalid(self) -> None:
        """Invalid tokens fail format validation."""
        assert validate_token_format("") is False
        assert validate_token_format(None) is False
        assert validate_token_format("   ") is False
