#!/usr/bin/env python3
"""
Smoke-test a running txtai API server.

Verifies that the API is reachable and core endpoints respond correctly.
Run this after starting the server to confirm the deployment is working.

Usage:
    # Test against default local server
    python scripts/test_api.py

    # Test a specific host
    python scripts/test_api.py --url http://my-server:8000

    # Test with authentication
    python scripts/test_api.py --token my-secret-token
"""

import argparse
import json
import logging
import sys
from typing import Optional

import requests

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def make_headers(token: Optional[str] = None) -> dict:
    """Build request headers, optionally including an auth token."""
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def test_health(base_url: str, headers: dict) -> bool:
    """Check that the server is reachable."""
    try:
        resp = requests.get(base_url, headers=headers, timeout=10)
        logger.info("[PASS] Server reachable (status %d)", resp.status_code)
        return True
    except requests.ConnectionError:
        logger.error("[FAIL] Cannot connect to %s", base_url)
        return False


def test_add_documents(base_url: str, headers: dict) -> bool:
    """Add sample documents to the index."""
    documents = [
        {"id": "0", "text": "US tops 5 million confirmed virus cases"},
        {"id": "1", "text": "Canada's last fully intact ice shelf has suddenly collapsed"},
        {"id": "2", "text": "Beijing launches high-level expenses audit"},
        {"id": "3", "text": "The Nobel Prize in Physics is awarded to Roger Penrose"},
        {"id": "4", "text": "Walmart is]closing its e-commerce headquarters in San Bruno"},
    ]

    try:
        resp = requests.post(f"{base_url}/add", json=documents, headers=headers, timeout=30)
        if resp.status_code == 200:
            logger.info("[PASS] Documents added successfully")
        else:
            logger.warning("[WARN] Add returned status %d: %s", resp.status_code, resp.text)

        # Trigger index build
        resp = requests.get(f"{base_url}/index", headers=headers, timeout=60)
        if resp.status_code == 200:
            logger.info("[PASS] Index built successfully")
            return True
        else:
            logger.error("[FAIL] Index build returned status %d", resp.status_code)
            return False
    except requests.RequestException as e:
        logger.error("[FAIL] Add documents failed: %s", e)
        return False


def test_search(base_url: str, headers: dict) -> bool:
    """Run a semantic search query."""
    try:
        resp = requests.get(
            f"{base_url}/search",
            params={"query": "climate change", "limit": 3},
            headers=headers,
            timeout=30,
        )
        if resp.status_code == 200:
            results = resp.json()
            logger.info("[PASS] Search returned %d results", len(results))
            for r in results:
                text = r.get("text", r.get("id", "N/A"))
                score = r.get("score", "N/A")
                logger.info("  -> %.4f: %s", float(score), text)
            return True
        else:
            logger.error("[FAIL] Search returned status %d: %s", resp.status_code, resp.text)
            return False
    except requests.RequestException as e:
        logger.error("[FAIL] Search failed: %s", e)
        return False


def test_count(base_url: str, headers: dict) -> bool:
    """Check the document count."""
    try:
        resp = requests.get(f"{base_url}/count", headers=headers, timeout=10)
        if resp.status_code == 200:
            count = resp.json()
            logger.info("[PASS] Index contains %d documents", count)
            return True
        else:
            logger.error("[FAIL] Count returned status %d", resp.status_code)
            return False
    except requests.RequestException as e:
        logger.error("[FAIL] Count failed: %s", e)
        return False


def test_openai_embeddings(base_url: str, headers: dict) -> bool:
    """Test the OpenAI-compatible embeddings endpoint."""
    try:
        resp = requests.post(
            f"{base_url}/v1/embeddings",
            json={"input": "test embedding", "model": "embeddings"},
            headers=headers,
            timeout=30,
        )
        if resp.status_code == 200:
            data = resp.json()
            n_embeddings = len(data.get("data", []))
            logger.info("[PASS] OpenAI embeddings endpoint returned %d vectors", n_embeddings)
            return True
        else:
            logger.warning("[SKIP] OpenAI embeddings endpoint returned status %d", resp.status_code)
            return True  # Not a failure - endpoint may not be enabled
    except requests.RequestException as e:
        logger.warning("[SKIP] OpenAI embeddings endpoint: %s", e)
        return True


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Test a running txtai API server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--url",
        default="http://localhost:8000",
        help="Base URL of the txtai API (default: http://localhost:8000)",
    )
    parser.add_argument(
        "--token",
        default=None,
        help="API bearer token (if authentication is enabled)",
    )
    args = parser.parse_args()

    headers = make_headers(args.token)
    base_url = args.url.rstrip("/")
    passed = 0
    total = 0

    tests = [
        ("Health Check", test_health),
        ("Add Documents", test_add_documents),
        ("Search", test_search),
        ("Count", test_count),
        ("OpenAI Embeddings", test_openai_embeddings),
    ]

    logger.info("Testing txtai API at %s", base_url)
    logger.info("-" * 50)

    for name, test_fn in tests:
        total += 1
        logger.info("Running: %s", name)
        if test_fn(base_url, headers):
            passed += 1
        logger.info("")

    logger.info("-" * 50)
    logger.info("Results: %d/%d tests passed", passed, total)

    if passed < total:
        sys.exit(1)


if __name__ == "__main__":
    main()
