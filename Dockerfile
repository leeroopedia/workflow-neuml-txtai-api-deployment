FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Default configuration path
ENV CONFIG=/app/config/basic.yml

# Expose default port
EXPOSE 8000

# Start the API server
CMD ["python", "scripts/start_server.py"]
