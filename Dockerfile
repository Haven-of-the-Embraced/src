FROM ubuntu:24.04 AS build

RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc make libc6-dev libcrypt-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /build/src
COPY src/ ./
RUN make -j2

FROM ubuntu:24.04

LABEL org.opencontainers.image.title="Haven of the Embraced" \
      org.opencontainers.image.description="Haven of the Embraced (ROM 2.4 MUD Server)" \
      org.opencontainers.image.source="https://github.com/Haven-of-the-Embraced/havenmud"

ARG HAVEN_UID=1000
ARG HAVEN_GID=1000

RUN apt-get update \
    && apt-get install -y --no-install-recommends libcrypt1 python3 ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && existing_group="$(getent group "${HAVEN_GID}" | cut -d: -f1 || true)" \
    && if [ -n "$existing_group" ] && [ "$existing_group" != "haven" ]; then \
         groupmod -n haven "$existing_group"; \
       fi \
    && getent group haven >/dev/null || groupadd -g "${HAVEN_GID}" haven \
    && existing_user="$(getent passwd "${HAVEN_UID}" | cut -d: -f1 || true)" \
    && if [ -n "$existing_user" ] && [ "$existing_user" != "haven" ]; then \
         usermod -l haven -d /home/haven -m "$existing_user"; \
       fi \
    && id -u haven >/dev/null 2>&1 || useradd -u "${HAVEN_UID}" -g haven -m -s /bin/sh haven \
    && mkdir -p /opt/haven/src /opt/haven/scripts /opt/haven/memdump /opt/haven/import \
    && chown -R haven:haven /opt/haven

WORKDIR /opt/haven/src
COPY --from=build --chown=haven:haven /build/src/rom ./rom
COPY --chown=haven:haven scripts/send_email.py /opt/haven/scripts/send_email.py

USER haven

EXPOSE 4000 4001
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python3 -c "import socket; s = socket.create_connection(('127.0.0.1', 4000), 3); s.close()"

ENTRYPOINT ["./rom"]
CMD ["4000"]
