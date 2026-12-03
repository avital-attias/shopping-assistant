# The AI service as a container image (built in the cloud by Cloud Build, run by Cloud Run).
# Build locally (needs Docker):  docker build -t ai-service .

# 1. Start from a ready Linux image that already has Python 3.12 ("slim" = small, without extras)
FROM python:3.12-slim

# 2. Python settings for a container:
#    PYTHONDONTWRITEBYTECODE=1 → don't write .pyc cache files (nobody reuses them here)
#    PYTHONUNBUFFERED=1        → print logs at once, so they show up in Cloud Run's log immediately
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. The working folder inside the container (like "cd /app"; created if missing)
WORKDIR /app

# 4. Install the packages first, and only then copy the code.
#    Docker keeps every step as a "layer" and reuses it while its input is unchanged,
#    so a code change does not reinstall all the packages (a much faster rebuild).
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the service's code (tests, .venv and .env stay out — see .dockerignore)
COPY app ./app

# 6. Run as a regular user, not as the all-powerful "root" (a basic security habit)
RUN useradd --create-home appuser
USER appuser

# 7. Start the web server. Cloud Run sends requests to port 8080 by default.
#    --host 0.0.0.0 = accept requests from outside the container (localhost would accept only from inside)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
