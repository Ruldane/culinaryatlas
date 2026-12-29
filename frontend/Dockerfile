# syntax=docker/dockerfile:1
FROM node:24.24.0-bookworm-slim AS deps
WORKDIR /srv/frontend
RUN chown node:node /srv/frontend
USER node
COPY --chown=node:node package.json package-lock.json ./
RUN npm ci --no-audit --no-fund

# Development server with hot reload. `docker compose watch` copies the changed files.
FROM deps AS dev
COPY --chown=node:node . .
EXPOSE 5173
CMD ["npm", "run", "dev"]

FROM deps AS build
COPY --chown=node:node . .
RUN npm run build

# Static files behind nginx, which also forwards the API paths: one origin for the browser.
# The official image, because the one without root waits for weeks after a security release.
FROM nginx:1.30.9-alpine AS production
# Corrections of Alpine published after the image, then what a start without root needs.
RUN apk upgrade --no-cache \
    && sed -i -e '/^user /d' -e 's#^pid .*#pid /tmp/nginx.pid;#' /etc/nginx/nginx.conf \
    && chown -R nginx /etc/nginx/conf.d /var/cache/nginx
USER nginx
COPY nginx/default.conf.template /etc/nginx/templates/default.conf.template
COPY nginx/security-headers.conf /etc/nginx/snippets/security-headers.conf
COPY --from=build /srv/frontend/dist /usr/share/nginx/html
ENV API_UPSTREAM=http://api:8000
EXPOSE 8080
