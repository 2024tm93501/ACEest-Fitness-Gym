FROM python:3.11-slim

RUN groupadd -r aceest && useradd -r -g aceest aceest

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py business_logic.py ./
COPY templates/ ./templates/

RUN mkdir -p /data && chown aceest:aceest /data

USER aceest

ENV DB_PATH=/data/aceest.db
ENV SECRET_KEY=change-me-in-production

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"

CMD ["python", "app.py"]
