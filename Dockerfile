# syntax=docker/dockerfile:1

# ---------- base: install dependencies ----------
FROM python:3.11-slim AS base

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY models/ models/
COPY utils/ utils/
COPY routes/ routes/

# ---------- test: run pytest suite inside the container ----------
FROM base AS test

COPY tests/ tests/

RUN pytest tests/ -v --tb=short

# ---------- production: hardened, non-root runtime ----------
FROM base AS production

RUN addgroup --system appgroup \
    && adduser --system --ingroup appgroup appuser

USER appuser

EXPOSE 5000

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]
