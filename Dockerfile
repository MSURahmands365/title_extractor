FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# Install system dependencies (needed for some python wheels)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-install-project

COPY . .

# Expose FastAPI and Streamlit ports
EXPOSE 8000
EXPOSE 8501

# Note: We use the 'uv run' command in docker-compose to ensure 
# the environment is active.