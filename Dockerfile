# Use Python 3.12 slim bookworm as the base image
FROM python:3.12-slim-bookworm

# Copy the uv executable from the official Astral uv image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set working directory
WORKDIR /app

# Copy dependency definition files to leverage Docker caching layers
COPY pyproject.toml uv.lock ./

# Install dependencies using uv sync
# --frozen ensures we use the exact lockfile without modification
# --no-dev excludes dev dependencies
RUN uv sync --frozen --no-install-project --no-dev

# Set the environment path to use the virtual environment binaries directly
ENV PATH="/app/.venv/bin:$PATH"
ENV FLASK_APP=run.py
ENV PYTHONUNBUFFERED=1

# Copy the rest of the application files into the container
COPY . .

# Ensure entrypoint script is executable
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Expose port 8080
EXPOSE 8080

ENTRYPOINT ["/entrypoint.sh"]

# Run Gunicorn with a single process/worker as requested
CMD ["gunicorn", "-w", "1", "-b", "0.0.0.0:8080", "run:app"]
