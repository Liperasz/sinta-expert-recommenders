#!/usr/bin/env bash
# Runs Expert SINTA (vendor/sinta32.zip) with Wine inside Docker.
#
#   docker/run-sinta.sh [base.bcm]            opens a window on the host display (X11/Xwayland)
#   docker/run-sinta.sh --headless [base.bcm] runs on a virtual display (for automated checks)
#
# The image is built on the first run (docker build -t sinta-wine docker/).
set -euo pipefail

IMAGE=sinta-wine
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

HEADLESS=0
if [[ "${1:-}" == "--headless" ]]; then
    HEADLESS=1
    shift
fi
BASE="${1:-}"

if ! docker image inspect "$IMAGE" > /dev/null 2>&1; then
    docker build -t "$IMAGE" --build-arg UID="$(id -u)" --build-arg GID="$(id -g)" "$REPO_DIR/docker"
fi

# the base path is passed relative to the repository, mounted at /work
BASE_ARG=""
if [[ -n "$BASE" ]]; then
    BASE_ABS="$(realpath "$BASE")"
    case "$BASE_ABS" in
        "$REPO_DIR"/*) BASE_ARG="Z:/work/${BASE_ABS#"$REPO_DIR"/}" ;;
        *) echo "the base must be inside $REPO_DIR" >&2; exit 1 ;;
    esac
fi

# unzips the untouched SINTA package inside the container and starts it
START='mkdir -p /tmp/sinta && unzip -oq /work/vendor/sinta32.zip -d /tmp/sinta && cd /tmp/sinta && wine ExSINTA.exe "$@"'

if [[ "$HEADLESS" == 1 ]]; then
    docker run --rm -i -v "$REPO_DIR":/work "$IMAGE" bash -c \
        "Xvfb :99 -screen 0 1280x900x24 & export DISPLAY=:99; sleep 1; $START" _ $BASE_ARG
else
    docker run --rm -i \
        -e DISPLAY="${DISPLAY:-:0}" \
        -v /tmp/.X11-unix:/tmp/.X11-unix \
        -v "$REPO_DIR":/work \
        "$IMAGE" bash -c "$START" _ $BASE_ARG
fi
