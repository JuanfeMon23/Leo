# syntax=docker/dockerfile:1
# Contexto: raíz del repo (el backend depende de ../sdk/python por ruta local).
FROM python:3.13-slim@sha256:7249d5587b78209a006dc4a3b5340678f84ea729239193aa559962cd8c1fce50 AS build
COPY --from=ghcr.io/astral-sh/uv:0.9@sha256:538e0b39736e7feae937a65983e49d2ab75e1559d35041f9878b7b7e51de91e4 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=0 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
WORKDIR /app
COPY sdk/python ./sdk/python
WORKDIR /app/backend
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=backend/uv.lock,target=uv.lock \
    --mount=type=bind,source=backend/pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-dev --no-install-project --no-editable
# Recorte del venv: símbolos de las extensiones nativas, fuentes Cython/C y caché.
RUN apt-get update && apt-get install -y --no-install-recommends binutils  && find .venv -name '*.so*' -exec strip --strip-unneeded {} +  && find .venv \( -name '*.pyx' -o -name '*.pxd' -o -name '*.c' -o -name '*.h' -o -name '__pycache__' \) -prune -exec rm -rf {} +

FROM python:3.13-slim@sha256:7249d5587b78209a006dc4a3b5340678f84ea729239193aa559962cd8c1fce50 AS runtime
RUN apt-get update && apt-get install -y --no-install-recommends --only-upgrade libzstd1 \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt /var/log/apt /var/log/dpkg.log /var/log/alternatives.log \
 && rm -rf /usr/local/lib/python3.13/site-packages/pip* /usr/local/lib/python3.13/ensurepip \
    /usr/local/bin/pip* /usr/lib/ssl/cert.pem \n    /usr/local/lib/python3.13/idlelib /usr/local/lib/python3.13/pydoc_data \
 && groupadd -r app && useradd -r --no-log-init -g app -d /app app
WORKDIR /app/backend
COPY --from=build --chown=app:app /app/backend/.venv ./.venv
COPY --chown=app:app backend/app ./app
COPY --chown=app:app backend/migrations ./migrations
COPY --chown=app:app backend/alembic.ini ./alembic.ini

FROM scratch
COPY --from=runtime / /
WORKDIR /app/backend
ENV PATH=/app/backend/.venv/bin:/usr/local/bin:/usr/local/sbin:/usr/sbin:/usr/bin:/sbin:/bin LANG=C.UTF-8 \
    PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER app
EXPOSE 8100
HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8100/api/v1/health', timeout=2)"]
# --no-proxy-headers: la IP real la resuelve la app (LEO_TRUSTED_PROXIES).
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8100", "--no-proxy-headers"]
