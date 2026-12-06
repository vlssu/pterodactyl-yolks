# ---------------------------------------------
# Steam Proton image
# ---------------------------------------------
FROM        debian:trixie-slim

LABEL       author="Torsten Widmann" maintainer="info@goover.de"

# Install required packages
RUN         dpkg --add-architecture i386
RUN         apt update
RUN         apt install -y --no-install-recommends \
                wget \
                iproute2 \
                gnupg2 \
                libntlm0 \
                winbind \
                xvfb \
                xauth \
                libncurses-dev:i386 \
                libncurses6 \
                dbus \
                libgdiplus \
                lib32gcc-s1 \
                libc6
RUN         apt install -y \
                alsa-tools \
                libpulse0 \
                pulseaudio \
                libpulse-dev \
                libasound2-dev \
                libao-common \
                gnutls-bin \
                gnupg \
                locales \
                cabextract \
                curl \
                python3 \
                python3-pip \
                python3-setuptools \
                tini \
                file \
                pipx

# Download Proton GE
# GitHub API 在 CI 里偶发限流，取不到下载地址时重试，避免 curl 拿到空地址直接失败
RUN         set -eux; \
            url=""; \
            for i in 1 2 3; do \
                url=$(curl -fsSL -H 'User-Agent: yolks-build' \
                          https://api.github.com/repos/GloriousEggroll/proton-ge-custom/releases/latest \
                      | grep browser_download_url | cut -d'"' -f4 | grep 'x86_64\.tar\.gz$' | head -n1 || true); \
                if [ -n "$url" ]; then break; fi; \
                sleep $((i * 10)); \
            done; \
            if [ -z "$url" ]; then \
                url="https://github.com/GloriousEggroll/proton-ge-custom/releases/download/GE-Proton11-17/GE-Proton11-17-x86_64.tar.gz"; \
            fi; \
            echo "使用 $url"; \
            curl -fsSL -O "$url"
RUN         tar -xzf GE-Proton*.tar.gz -C /usr/local/bin/ --strip-components=1
RUN         rm GE-Proton*.*

# Proton Fix machine-id
RUN         rm -f /etc/machine-id
RUN         dbus-uuidgen --ensure=/etc/machine-id
RUN         rm /var/lib/dbus/machine-id
RUN         dbus-uuidgen --ensure

# Setup Protontricks
RUN         pipx install protontricks

# Set up Winetricks
RUN	        wget -q -O /usr/sbin/winetricks https://raw.githubusercontent.com/pelican-eggs/winetricks/master/src/winetricks \
            && chmod +x /usr/sbin/winetricks

# Install rcon
RUN         cd /tmp/ \
            && curl -sSL https://github.com/gorcon/rcon-cli/releases/download/v0.10.3/rcon-0.10.3-amd64_linux.tar.gz > rcon.tar.gz \
            && tar xvf rcon.tar.gz \
            && mv rcon-0.10.3-amd64_linux/rcon /usr/local/bin/

# Setup user and working directory
RUN 		apt-get install -y locales
RUN 		sed -i -e 's/# zh_CN.UTF-8 UTF-8/zh_CN.UTF-8 UTF-8/' /etc/locale.gen && sed -i -e 's/# en_US.UTF-8 UTF-8/en_US.UTF-8 UTF-8/' /etc/locale.gen && locale-gen
ENV 		LANG en_US.UTF-8
ENV 		LANGUAGE en_US:zh_CN
ENV 		LC_ALL en_US.UTF-8
RUN         useradd -m -d /home/container -s /bin/bash container
USER        container
ENV         USER=container HOME=/home/container
ENV         XVFB=1
WORKDIR     /home/container

STOPSIGNAL  SIGINT

COPY        --chown=container:container ./../entrypoint.sh /entrypoint.sh
RUN         chmod +x /entrypoint.sh
ENTRYPOINT  ["/usr/bin/tini", "-g", "--"]
CMD         ["/entrypoint.sh"]