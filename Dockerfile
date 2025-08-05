# Main Dockerfile for PantryPal - Multi-stage build with optimized layers
# This Dockerfile builds both frontend and backend images efficiently

# =============================================================================
# STAGE 1: Base image with common dependencies
# =============================================================================
FROM python:3.12-slim-bullseye AS base

# Set environment variables for Python optimization
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DEBIAN_FRONTEND=noninteractive

# Create non-root user for security (UID/GID 1000)
RUN groupadd --gid 1000 pantrypal && \
    useradd --uid 1000 --gid pantrypal --shell /bin/bash --create-home pantrypal

# Install system dependencies (things that change less frequently)
RUN apt-get update && apt-get install -y \
    curl \
    git \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Set working directory
WORKDIR /app

# Copy dependency files first (for better layer caching)
COPY pyproject.toml poetry.lock ./

# Install Poetry and production dependencies
RUN pip install poetry==1.7.1 && \
    poetry config virtualenvs.create false && \
    poetry install --only=main --no-dev --no-interaction --no-ansi

# Create necessary directories with proper permissions
RUN mkdir -p /app/logs /app/data && \
    chown -R pantrypal:pantrypal /app

# Switch to non-root user for security
USER pantrypal

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# =============================================================================
# STAGE 2: Backend image (FastAPI)
# =============================================================================
FROM base AS backend

# Set backend-specific environment variables
ENV APP_MODULE=app.api.main:app \
    HOST=0.0.0.0 \
    PORT=8000

# Copy application code (this changes frequently, so it's in a later layer)
COPY --chown=pantrypal:pantrypal app/ ./app/
COPY --chown=pantrypal:pantrypal scripts/ ./scripts/

# Expose port
EXPOSE 8000

# Set the default command
CMD ["uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

# =============================================================================
# STAGE 3: Frontend image (Streamlit)
# =============================================================================
FROM base AS frontend

# Set frontend-specific environment variables
ENV STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_SERVER_ENABLE_CORS=false \
    STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=false

# Copy application code (this changes frequently, so it's in a later layer)
COPY --chown=pantrypal:pantrypal app/ ./app/
COPY --chown=pantrypal:pantrypal scripts/ ./scripts/

# Expose port
EXPOSE 8501

# Set the default command
CMD ["streamlit", "run", "app/main.py", "--server.port=8501", "--server.address=0.0.0.0"]

# =============================================================================
# STAGE 4: Development image (with dev dependencies)
# =============================================================================
FROM base AS development

# Install development dependencies
USER root
RUN poetry install --with dev --no-interaction --no-ansi
USER pantrypal

# Copy application code
COPY --chown=pantrypal:pantrypal app/ ./app/
COPY --chown=pantrypal:pantrypal scripts/ ./scripts/
COPY --chown=pantrypal:pantrypal tests/ ./tests/

# Expose both ports for development
EXPOSE 8000 8501

# Set the default command for development
CMD ["uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"] 