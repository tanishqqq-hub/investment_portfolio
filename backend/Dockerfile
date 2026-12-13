FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

RUN groupadd --system app && useradd --system --gid app --home-dir /app app

COPY --chown=app:app backend/portfolio_api ./portfolio_api

USER app

# Test stage
FROM base AS test

USER root
COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt
COPY --chown=app:app backend/tests ./backend/tests
COPY --chown=app:app pytest.ini .
USER app
CMD ["python", "-m", "pytest", "-q", "-p", "no:cacheprovider"]

# Runtime stage (keep this LAST)
FROM base AS runtime

EXPOSE 8000
CMD ["sh", "-c", "uvicorn portfolio_api.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]