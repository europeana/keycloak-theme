FROM node:16-alpine AS build

WORKDIR /build

COPY package*.json ./

RUN npm ci

COPY . .

RUN npm run build


FROM alpine AS theme

WORKDIR /opt/keycloak/themes/europeana

COPY --from=build /build/theme ./
COPY --from=build /build/theme-v2 ../europeana-v2/


FROM quay.io/keycloak/keycloak:26.8.2 AS keycloak

WORKDIR /opt/keycloak

COPY --from=theme /opt/keycloak/themes/europeana ./themes/europeana
COPY --from=theme /opt/keycloak/themes/europeana-v2 ./themes/europeana-v2
COPY ./keycloak/keycloak.conf ./conf/

RUN /opt/keycloak/bin/kc.sh build --http-relative-path=/auth


FROM quay.io/keycloak/keycloak:26.8.2

WORKDIR /opt/keycloak

COPY --from=keycloak /opt/keycloak ./
COPY ./keycloak/europeana-realm.json ./data/import/

HEALTHCHECK --start-period=120s --interval=10s --timeout=5s \
  CMD ["bash", "-ec", "exec 3<>/dev/tcp/localhost/9000; printf 'GET /health/ready HTTP/1.0\\r\\nHost: localhost\\r\\n\\r\\n' >&3; grep -q '^HTTP/1\\.[01] 200' <&3"]

CMD ["start", "--optimized", "--import-realm", "--spi-login-protocol-openid-connect-legacy-logout-redirect-uri=true"]
