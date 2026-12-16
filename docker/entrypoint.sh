#!/bin/bash
# Start a virtual display, then run the user's command.
# DSI Studio's save_hd_screen command captures an OpenGL window, so the
# process needs a framebuffer even when nobody is looking at it.
# xvfb-run waits on SIGUSR1 from Xvfb, which never arrives under emulation,
# so the server is started directly.
set -euo pipefail

export LIBGL_ALWAYS_SOFTWARE="${LIBGL_ALWAYS_SOFTWARE:-1}"
export GALLIUM_DRIVER="${GALLIUM_DRIVER:-llvmpipe}"
export MPLBACKEND="${MPLBACKEND:-Agg}"
export PYTHONUNBUFFERED=1
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-xcb}"
export QT_PLUGIN_PATH="${QT_PLUGIN_PATH:-/opt/dsi-studio/plugins}"
export DSI_STUDIO_PATH="${DSI_STUDIO_PATH:-/opt/dsi-studio/dsi_studio}"
export LD_LIBRARY_PATH="/opt/dsi-studio/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

# Print on every run, including when a display is already set.
echo "----- Citations and acknowledgements -----" >&2
cat /opt/tract_plotter/NOTICE >&2
echo "------------------------------------------" >&2
export TRACT_PLOTTER_NOTICE_SHOWN=1

if [[ $# -eq 0 ]]; then
    echo "Usage: docker run --rm -v \"\$PWD\":/work tract-plotter list-tracts" >&2
    exit 1
fi

if [[ -n "${DISPLAY:-}" ]]; then
    exec "$@"
fi

display_num=99
export DISPLAY=":${display_num}"
rm -f "/tmp/.X${display_num}-lock"
Xvfb "$DISPLAY" -screen 0 1280x1024x24 -nolisten tcp >/tmp/xvfb.log 2>&1 &
xvfb_pid=$!

cleanup() {
    if kill -0 "$xvfb_pid" 2>/dev/null; then
        kill "$xvfb_pid" 2>/dev/null || true
        wait "$xvfb_pid" 2>/dev/null || true
    fi
}
trap cleanup EXIT

ready=0
for _ in $(seq 1 50); do
    if [[ -S "/tmp/.X11-unix/X${display_num}" ]]; then
        ready=1
        break
    fi
    sleep 0.1
done
if [[ "$ready" -ne 1 ]]; then
    echo "Xvfb did not open a display. Log:" >&2
    cat /tmp/xvfb.log >&2 || true
    exit 1
fi

"$@"
