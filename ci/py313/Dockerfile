# Python 3.13 runtime for XQueue, used by the local devstack sidecar.
#
# The image carries the interpreter and the toolchain only. The virtualenv is built at
# install time into a volume (see the devstack sidecar), so it can be reset without
# rebuilding the image and the image stays identical across runs.
#
# Build:  docker build -f ci/py313/Dockerfile -t ltdps/xqueue:py313-local .
FROM python:3.13-slim-bookworm

# Mirrors are arguments, not defaults baked in silently: the same three the platform's
# py313 devstack images accept, for the same reason (a build from inside China needs
# them, and a build elsewhere must not be forced through them).
ARG DEBIAN_MIRROR=
ARG DEBIAN_SECURITY_MIRROR=
ARG PIP_INDEX_URL=
ARG UV_VERSION=0.13.8

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    LANG=C.UTF-8

RUN set -eux; \
    if [ -n "$DEBIAN_MIRROR" ]; then \
        sed -i "s|http://deb.debian.org/debian|$DEBIAN_MIRROR|g" /etc/apt/sources.list.d/debian.sources; \
    fi; \
    if [ -n "$DEBIAN_SECURITY_MIRROR" ]; then \
        sed -i "s|http://deb.debian.org/debian-security|$DEBIAN_SECURITY_MIRROR|g" /etc/apt/sources.list.d/debian.sources; \
    fi; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
        build-essential \
        ca-certificates \
        curl \
        git \
        libffi-dev \
        libssl-dev \
        pkg-config \
        # mysqlclient builds against these; without them the install fails at
        # "Error loading MySQLdb module" only once a test tries to connect.
        default-libmysqlclient-dev \
    ; \
    if [ -n "$PIP_INDEX_URL" ]; then \
        pip config set global.index-url "$PIP_INDEX_URL"; \
    fi; \
    pip install --no-cache-dir "uv==$UV_VERSION"; \
    apt-get clean; \
    rm -rf /var/lib/apt/lists/*

# The layout matches production (playbooks/roles/xqueue): code under the app dir, the
# virtualenv beside it, so a path that works here also works there.
ENV XQUEUE_APP_ROOT=/edx/app/xqueue \
    XQUEUE_CODE_DIR=/edx/app/xqueue/xqueue \
    XQUEUE_VENV=/edx/app/xqueue/venvs/xqueue \
    PATH=/edx/app/xqueue/venvs/xqueue/bin:/usr/local/bin:/usr/local/sbin:/usr/sbin:/usr/bin:/sbin:/bin

# settings.py configures a RotatingFileHandler on `ENV_ROOT/log` at import time, where
# ROOT_PATH is the settings package (/edx/app/xqueue/xqueue/xqueue) so ENV_ROOT is
# /edx/app/xqueue. The base settings module runs before xqueue.production recomputes
# LOGGING from LOG_DIR, so the directory has to exist or every entry point dies with
# "Unable to configure handler 'local'". Derived from the variables above so the two
# cannot drift.
RUN mkdir -p "$XQUEUE_APP_ROOT" "$XQUEUE_APP_ROOT/log" /edx/var/log/xqueue \
    && chmod 0777 "$XQUEUE_APP_ROOT/log" /edx/var/log/xqueue

WORKDIR $XQUEUE_CODE_DIR

# Idle forever: every command runs through `docker exec`, exactly like the other py313
# sidecars, so one container serves shell/migrate/test without being restarted.
CMD ["sleep", "infinity"]
