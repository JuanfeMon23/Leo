# syntax=docker/dockerfile:1
# Contexto: raíz del repo (el frontend extiende ../client por ruta local).
FROM node:24-alpine@sha256:116b800c3754b440ee0aa3ed2f20f5bf3d99a554bfd9adeea09ea8017f6e85f5 AS base
RUN corepack enable
WORKDIR /app

FROM base AS deps
RUN apk add --no-cache git
COPY client/package.json client/pnpm-lock.yaml client/pnpm-workspace.yaml ./client/
COPY frontend/package.json frontend/pnpm-lock.yaml frontend/pnpm-workspace.yaml ./frontend/
RUN --mount=type=cache,id=pnpm,target=/root/.local/share/pnpm/store \
    cd client && pnpm install --frozen-lockfile --ignore-scripts
RUN --mount=type=cache,id=pnpm,target=/root/.local/share/pnpm/store \
    cd frontend && pnpm install --frozen-lockfile --ignore-scripts

FROM base AS build
COPY --from=deps /app/client/node_modules ./client/node_modules
COPY --from=deps /app/frontend/node_modules ./frontend/node_modules
COPY client ./client
COPY frontend ./frontend
RUN cd client && pnpm run prepare:playground
WORKDIR /app/frontend
ENV NUXT_TELEMETRY_DISABLED=1
RUN pnpm run build

FROM alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf
RUN apk add --no-cache nodejs \
 && addgroup -S node && adduser -S -G node -h /app node
WORKDIR /app
ENV NODE_ENV=production PORT=3100 HOST=0.0.0.0
COPY --from=build --chown=node:node /app/frontend/.output ./
USER node
EXPOSE 3100
HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=5 \
  CMD ["wget", "-qO-", "http://127.0.0.1:3100/"]
CMD ["node", "server/index.mjs"]
