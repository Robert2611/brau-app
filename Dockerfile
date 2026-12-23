FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 TZ=Europe/Berlin
RUN apt-get update && apt-get install -y --no-install-recommends tzdata && rm -rf /var/lib/apt/lists/*
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
# description file and compose file that app-host reads from the image
COPY app-host /app-host
# release tag (e.g. v1.4.0), set by the release workflow; last, so a new version keeps the layers above
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION
LABEL org.opencontainers.image.title="Brau-App" \
      org.opencontainers.image.source="https://github.com/Robert2611/brau-app" \
      org.opencontainers.image.version=$APP_VERSION
EXPOSE 8000
HEALTHCHECK --interval=60s --timeout=5s --start-period=30s --start-interval=2s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:8000/healthz')"]
# app-host runs the container under its own uid, so the app writes only to /data.
# One worker only: writes take turns within the process (app/db/connection.py).
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
