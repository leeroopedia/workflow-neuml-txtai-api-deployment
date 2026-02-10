# txtai API Deployment

> Deploy txtai semantic search, NLP pipelines, and AI agents as a production-ready REST API using YAML configuration and FastAPI.

## Overview

### What is this?

This project provides a ready-to-use setup for deploying [txtai](https://github.com/neuml/txtai) as an HTTP API service. txtai is an all-in-one embeddings database for semantic search, LLM orchestration, and language model workflows. Instead of writing custom server code, you describe your entire application in a YAML file and this deployment handles the rest: endpoint generation, authentication, clustering, and containerization.

### Why use this?

Building a semantic search or NLP API from scratch requires wiring up model loading, HTTP routing, authentication, serialization, and deployment infrastructure. This workflow eliminates that boilerplate. You write a declarative configuration, and txtai automatically exposes REST endpoints for every component you define - embeddings search, text summarization, translation, RAG pipelines, AI agents, and more. It also provides OpenAI-compatible endpoints (`/v1/chat/completions`, `/v1/embeddings`), so existing tools and SDKs work without modification.

### When to use this?

Use this workflow when you need to:

- Expose a semantic search index to multiple clients over HTTP
- Serve NLP pipelines (summarization, translation, etc.) as microservices
- Deploy a RAG system with an OpenAI-compatible chat API
- Run distributed search across sharded indexes
- Provide a shared AI backend for web applications or mobile apps

**Example use cases:**
- Internal knowledge base search API for a company wiki
- Document retrieval service backing a chatbot
- Multi-language translation microservice
- Serverless semantic search on AWS Lambda

---

## Quick Start

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-neuml-txtai-api-deployment.git
cd workflow-neuml-txtai-api-deployment
pip install -r requirements.txt
```

### Basic Usage

```bash
# Start the API with the basic embeddings configuration
python scripts/start_server.py --config config/basic.yml

# In another terminal, test the running API
python scripts/test_api.py
```

The server starts on `http://localhost:8000`. You can immediately:

```bash
# Add documents
curl -X POST http://localhost:8000/add \
  -H "Content-Type: application/json" \
  -d '[{"id":"0","text":"Machine learning transforms industries"},
       {"id":"1","text":"Climate change impacts global agriculture"}]'

# Build the index
curl http://localhost:8000/index

# Search
curl "http://localhost:8000/search?query=artificial+intelligence&limit=5"
```

---

## Project Structure

```
workflow-neuml-txtai-api-deployment/
├── README.md
├── requirements.txt
├── Dockerfile
├── .gitignore
├── config/
│   ├── basic.yml             # Minimal embeddings API
│   ├── full.yml              # Embeddings + pipelines + workflows
│   └── cluster.yml           # Distributed cluster coordinator
├── src/
│   ├── __init__.py
│   ├── server.py             # Server startup and config validation
│   ├── security.py           # Token generation and hashing utilities
│   └── extensions/
│       ├── __init__.py
│       └── cors.py           # CORS middleware extension
├── scripts/
│   ├── start_server.py       # Main entry point
│   ├── test_api.py           # API smoke tests
│   └── deploy_lambda.py      # AWS Lambda handler generator
└── tests/
    ├── __init__.py
    └── test_config.py        # Unit tests for config and security
```

**Why this structure?** This is an inference/serving workflow, so the repository is organized around deployment concerns: configuration variants in `config/`, server and security logic in `src/`, operational scripts in `scripts/`, and tests in `tests/`. Each config file represents a different deployment profile (basic, full-featured, distributed).

---

## Configuration

The txtai API is entirely configured via YAML files. Each top-level key enables a set of REST endpoints.

### Configuration Sections

| Section | Purpose | Endpoints Generated |
|---------|---------|-------------------|
| `embeddings` | Vector index for semantic search | `/search`, `/batchsearch`, `/count` |
| `writable` | Enable index modification | `/add`, `/index`, `/upsert`, `/delete` |
| `pipeline` | Named NLP pipelines | `/<pipeline-name>` |
| `workflow` | Multi-step task chains | `/workflow` |
| `agent` | AI agents with tools | `/agent` |
| `cluster` | Distributed sharding | Proxies to shard endpoints |

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `embeddings.path` | Sentence-transformers model name | Required |
| `embeddings.content` | Store document text alongside vectors | `false` |
| `writable` | Allow index modification via API | `false` |
| `pipeline.<name>.path` | HuggingFace model for the pipeline | Varies |
| `cluster.shards` | List of shard API URLs | None |

### Example: Basic Embeddings API

```yaml
embeddings:
  path: sentence-transformers/all-MiniLM-L6-v2
  content: true
writable: true
```

### Example: Full-Featured API

```yaml
embeddings:
  path: sentence-transformers/all-MiniLM-L6-v2
  content: true
writable: true

pipeline:
  summary:
    path: sshleifer/distilbart-cnn-12-6
  llm:
    path: google/flan-t5-base
```

---

## Detailed Usage

### Step-by-Step Guide

#### 1. Write the YAML Configuration

Choose or create a config file in `config/`. See `config/basic.yml` for a minimal example or `config/full.yml` for all options.

#### 2. Configure Security (Optional)

Enable token-based authentication by passing the `--token` flag:

```bash
python scripts/start_server.py --config config/basic.yml --token my-secret-token
```

Or set the `TOKEN` environment variable:

```bash
export TOKEN=my-secret-token
python scripts/start_server.py
```

Clients must then include `Authorization: Bearer my-secret-token` in requests.

#### 3. Start the API Server

```bash
python scripts/start_server.py --config config/basic.yml
```

Available flags:

| Flag | Description | Default |
|------|-------------|---------|
| `--config` | YAML config file path | `config/basic.yml` |
| `--host` | Bind address | `0.0.0.0` |
| `--port` | Port number | `8000` |
| `--workers` | Uvicorn worker count | `1` |
| `--token` | Bearer token for auth | None |
| `--reload` | Auto-reload on file changes | Off |

#### 4. Access API Endpoints

**Semantic Search:**
```bash
# Single query
curl "http://localhost:8000/search?query=your+query&limit=5"

# Batch queries
curl -X POST http://localhost:8000/batchsearch \
  -H "Content-Type: application/json" \
  -d '{"queries": ["query one", "query two"], "limit": 3}'
```

**Index Management (when `writable: true`):**
```bash
# Add documents
curl -X POST http://localhost:8000/add \
  -H "Content-Type: application/json" \
  -d '[{"id":"0","text":"Document text here"}]'

# Build/rebuild index
curl http://localhost:8000/index

# Get document count
curl http://localhost:8000/count

# Delete documents
curl -X POST http://localhost:8000/delete \
  -H "Content-Type: application/json" \
  -d '["0", "1"]'
```

**OpenAI-Compatible Endpoints:**
```bash
# Chat completions (requires LLM or agent configured)
curl -X POST http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "llm", "messages": [{"role": "user", "content": "Hello"}]}'

# Embeddings
curl -X POST http://localhost:8000/v1/embeddings \
  -H "Content-Type: application/json" \
  -d '{"input": "text to embed", "model": "embeddings"}'
```

#### 5. Deploy to Production

**Docker:**
```bash
docker build -t txtai-api .
docker run -p 8000:8000 -e CONFIG=/app/config/basic.yml txtai-api
```

**AWS Lambda:**
```bash
python scripts/deploy_lambda.py --config config/basic.yml --output lambda_handler.py
# Follow the printed instructions to package and deploy
```

**Distributed Cluster:**
```bash
# Start shards on separate machines
CONFIG=config/basic.yml python scripts/start_server.py --port 8001  # shard 1
CONFIG=config/basic.yml python scripts/start_server.py --port 8002  # shard 2

# Start coordinator
python scripts/start_server.py --config config/cluster.yml --port 8000
```

---

## Development

### Running Tests

```bash
pytest tests/ -v
```

### Testing Against a Live Server

```bash
# Terminal 1: Start the server
python scripts/start_server.py --config config/basic.yml

# Terminal 2: Run smoke tests
python scripts/test_api.py --url http://localhost:8000
```

---

## References

- [txtai GitHub Repository](https://github.com/neuml/txtai)
- [txtai API Documentation](https://neuml.github.io/txtai/api/)
- [txtai API Configuration Guide](https://neuml.github.io/txtai/api/configuration)
- [txtai Cloud Deployment Guide](https://neuml.github.io/txtai/cloud)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

---

## License

This project is released under the Apache 2.0 License, consistent with the txtai project.
