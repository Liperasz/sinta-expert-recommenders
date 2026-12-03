FROM debian:bookworm-slim

# wine32 is needed because ExSINTA.exe is a 32-bit Windows program
RUN dpkg --add-architecture i386 \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
        wine wine32 xvfb xdotool imagemagick x11-utils unzip ca-certificates \
    && rm -rf /var/lib/apt/lists/*

ARG UID=1000
ARG GID=1000
RUN groupadd -g ${GID} sinta && useradd -m -u ${UID} -g ${GID} sinta

USER sinta
ENV WINEPREFIX=/home/sinta/.wine \
    WINEDEBUG=-all \
    WINEDLLOVERRIDES="mscoree,mshtml="

# creating the wine prefix at build time so the first run is fast
RUN wineboot --init && wineserver -w

WORKDIR /work
