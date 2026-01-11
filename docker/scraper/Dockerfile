FROM python:3.11-slim

# System deps for Playwright + psycopg2
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

# Install Playwright browsers (chromium only to keep image smaller)
RUN python -m playwright install --with-deps chromium

COPY . /app

ENV PYTHONUNBUFFERED=1

# Default command runs all spiders
CMD ["python", "run_spiders.py", "-o", "output"]
