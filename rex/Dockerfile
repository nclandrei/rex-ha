FROM ghcr.io/home-assistant/base-debian:trixie

ARG HA_CLI_VERSION=6.1.1
SHELL ["/bin/bash", "-o", "pipefail", "-c"]

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      ca-certificates curl git jq sudo util-linux libcap2-bin procps less nano \
      openssh-client ripgrep python3 iputils-ping dnsutils sqlite3 unzip xz-utils \
      docker-cli qrencode \
 && rm -rf /var/lib/apt/lists/*

# Rex (server and CLI in one binary) and its terminal type
RUN curl -fsSL https://pkgs.superlogical.com/rex/install.sh | sh -s -- --tarball \
 && (rex terminfo setup --system || true)

# Home Assistant CLI
RUN case "$(dpkg --print-architecture)" in arm64) a=aarch64 ;; amd64) a=amd64 ;; esac \
 && curl -fsSLo /usr/bin/ha "https://github.com/home-assistant/cli/releases/download/${HA_CLI_VERSION}/ha_${a}" \
 && chmod +x /usr/bin/ha

# uv, to run the Home Assistant MCP server
RUN curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR=/usr/local/bin UV_NO_MODIFY_PATH=1 sh

# The account everything runs as: not root, but with every capability the
# container has (see /usr/local/bin/as-ha) and passwordless sudo.
RUN useradd -u 1000 -U -d /data/home -M -s /bin/bash ha \
 && echo 'ha ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/ha && chmod 440 /etc/sudoers.d/ha

ENV LANG=C.UTF-8
COPY rootfs /
RUN chmod +x /usr/local/bin/* /etc/cont-init.d/* /etc/services.d/*/run
