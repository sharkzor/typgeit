# syntax=docker/dockerfile:1

FROM node:26.12.0-trixie-slim AS css
WORKDIR /src
COPY package.json package-lock.json ./
RUN npm ci --ignore-scripts
COPY static_src static_src
COPY templates templates
COPY static/js static/js
RUN npx tailwindcss -i static_src/input.css -o static/css/app.css --minify

FROM python:3.15.2-slim-trixie
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TYPGEIT_DATA_DIR=/data

RUN useradd --system --uid 10001 --user-group --home-dir /app --shell /usr/sbin/nologin typgeit \
    && mkdir -p /app /data \
    && chown typgeit:typgeit /app /data
WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY manage.py ./
COPY config config
COPY apps apps
COPY templates templates
COPY static static
COPY --from=css /src/static/css/app.css static/css/app.css
COPY deploy/entrypoint.sh /usr/local/bin/typgeit-entrypoint

# Tijdelijke waarden alleen voor deze stap; ze komen niet in de image-omgeving.
RUN TYPGEIT_SECRET_KEY=build-only TYPGEIT_ALLOWED_HOSTS=localhost TYPGEIT_DATA_DIR=/tmp/build-data \
    python manage.py collectstatic --noinput \
    && chmod 755 /usr/local/bin/typgeit-entrypoint \
    && chown -R typgeit:typgeit /app

USER typgeit
VOLUME /data
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD ["python", "-c", "import os, urllib.request as u; h = os.environ['TYPGEIT_ALLOWED_HOSTS'].split(',')[0]; u.urlopen(u.Request('http://127.0.0.1:8000/healthz', headers={'Host': h, 'X-Forwarded-Proto': 'https'}), timeout=4)"]
ENTRYPOINT ["typgeit-entrypoint"]
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "--access-logfile", "-", "--no-control-socket"]
