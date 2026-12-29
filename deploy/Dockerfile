# Caddy is compiled here, because its image waits for the next release to take the
# corrections of Go and of its libraries. When scripts/check_security.py accepts the plain
# image again, this first stage can go.
FROM caddy:2.11.9-builder-alpine AS build
ENV GOTOOLCHAIN=go1.27.5
RUN xcaddy build v2.11.9 --output /caddy \
    --replace golang.org/x/net=golang.org/x/net@v0.64.0 \
    --replace github.com/klauspost/compress=github.com/klauspost/compress@v1.20.2

FROM caddy:2.11.9-alpine
# Corrections of Alpine published after the image.
RUN apk upgrade --no-cache
COPY --from=build /caddy /usr/bin/caddy
COPY Caddyfile /etc/caddy/Caddyfile
