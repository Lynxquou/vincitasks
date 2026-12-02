# Premiere partie

FROM python:3.12-slim AS build

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Deuxieme partie

FROM python:3.12-slim

WORKDIR /app

ARG APP_VERSION=0.0.1

ENV APP_VERSION=${APP_VERSION}
ENV VINCITASKS_DB=/tmp/vincitasks.db

COPY --from=build /install /usr/local

RUN apt-get update \
    && apt-get install -y --no-install-recommends --only-upgrade libzstd1 \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --uid 10001 --no-create-home appuser

COPY --chown=10001:10001 app ./app
COPY --chown=10001:10001 wsgi.py ./wsgi.py

USER 10001

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"

CMD ["gunicorn", "-b", "0.0.0.0:8000", "wsgi:app"]
