FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DJANGO_SETTINGS_MODULE=config.settings.prod \
    PORT=8080

WORKDIR /app

# psycopg2-binary and lxml ship manylinux wheels, so no build toolchain or
# system libpq is required to install the dependencies.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run as an unprivileged user.
RUN addgroup --system app \
    && adduser --system --ingroup app --home /app app \
    && chown -R app:app /app
USER app

EXPOSE 8080

# No migrations and no collectstatic: schema is owned by the ARC repo and the
# API is JSON-only. Serve the WSGI app via gunicorn, binding Cloud Run's $PORT.
CMD ["sh", "-c", "exec gunicorn config.wsgi:application --bind :$PORT --workers 2 --threads 4 --timeout 120"]
