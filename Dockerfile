# AEGIS Backend - Production Dockerfile
# Optimized for deployment on Render, Railway, or any container platform.

# Build stage
FROM python:3.11-slim as builder

WORKDIR /app

# Install build dependencies if needed (e.g., for certain Python packages)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install dependencies
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# Final runtime stage
FROM python:3.11-slim

# Create a non-root user for security
RUN useradd -m -s /bin/bash aegis_user

WORKDIR /app

# Copy wheels from builder and install
COPY --from=builder /app/wheels /wheels
RUN pip install --no-cache /wheels/* && rm -rf /wheels

# Copy application code
COPY --chown=aegis_user:aegis_user app/ app/
COPY --chown=aegis_user:aegis_user scripts/ scripts/

# Switch to non-root user
USER aegis_user

# Expose port (Cloud platforms usually map $PORT, default to 8000 if not set)
ENV PORT=8000
EXPOSE $PORT

# Command to run the application using uvicorn directly
# Cloud platforms like Render and Railway inject the PORT environment variable.
CMD uvicorn app.main:app --host 0.0.0.1 --port ${PORT:-8000}
