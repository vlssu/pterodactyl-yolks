FROM        registry.cn-shanghai.aliyuncs.com/pterodactyl-images/yolks:debian

LABEL       author="Manuel Dielacher" maintainer="th3dilli@gmx.at"

LABEL       org.opencontainers.image.source="https://github.com/pelican-eggs/yolks"
LABEL       org.opencontainers.image.licenses=MIT

RUN			dpkg --add-architecture i386 \
			&& apt update && apt upgrade -y \
			&& apt install -y lib32gcc-s1 lib32stdc++6 curl \
			&& curl -fsSL -o /tmp/libstdc++5.deb \
			   http://archive.debian.org/debian/pool/main/g/gcc-3.3/libstdc++5_3.3.6-32_i386.deb \
			&& dpkg -i /tmp/libstdc++5.deb \
			&& rm -f /tmp/libstdc++5.deb


