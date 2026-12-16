# Tract plotter runtime pinned to DSI Studio Hou, compiled 2025-05-27.
# The code name "Hou" covers many builds; screen capture and camera commands
# in tract_visualizer.py were checked against this compilation date.
FROM --platform=linux/amd64 dsistudio/dsistudio:hou-2025-05-27

USER root
ENV DEBIAN_FRONTEND=noninteractive \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    MPLBACKEND=Agg \
    LIBGL_ALWAYS_SOFTWARE=1 \
    GALLIUM_DRIVER=llvmpipe \
    QT_QPA_PLATFORM=xcb \
    QT_PLUGIN_PATH=/opt/dsi-studio/plugins \
    LD_LIBRARY_PATH=/opt/dsi-studio/lib \
    DSI_STUDIO_PATH=/opt/dsi-studio/dsi_studio \
    DSI_STUDIO_TIMEOUT=180 \
    PYTHONPATH=/opt/tract_plotter \
    PATH=/opt/venv/bin:/opt/dsi-studio:${PATH}

# Ubuntu 20.04 has no libxcb-cursor0. Qt 6.5's xcb plugin needs it, so the
# Jammy package is installed on its own. Its other dependencies come from Focal.
# The base image's Kitware apt repo has an expired signing key and breaks apt-get update.
RUN rm -f /etc/apt/sources.list.d/*kitware* \
    && apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        python3 \
        python3-pip \
        python3-venv \
        python3-distutils \
        xvfb \
        libgl1-mesa-glx \
        libgl1-mesa-dri \
        libglib2.0-0 \
        libxrender1 \
        libxi6 \
        libsm6 \
        libxext6 \
        libxcb-icccm4 \
        libxcb-image0 \
        libxcb-keysyms1 \
        libxcb-randr0 \
        libxcb-render-util0 \
        libxcb-render0 \
        libxcb-shape0 \
        libxcb-xinerama0 \
        libxcb-xfixes0 \
        libxkbcommon-x11-0 \
    && curl -fsSL -o /tmp/libxcb-cursor0.deb \
        http://archive.ubuntu.com/ubuntu/pool/universe/x/xcb-util-cursor/libxcb-cursor0_0.1.1-4ubuntu1_amd64.deb \
    && apt-get install -y --no-install-recommends /tmp/libxcb-cursor0.deb \
    && rm -f /tmp/libxcb-cursor0.deb \
    && rm -rf /var/lib/apt/lists/*

# dsi_studio's qt.conf looks for plugins next to the binary. The image stores
# them under the Qt prefix instead.
RUN mkdir -p /opt/dsi-studio/plugins \
    && ln -sfn /opt/qt6/6.5.0/gcc_64/plugins/platforms /opt/dsi-studio/plugins/platforms \
    && ln -sfn /opt/qt6/6.5.0/gcc_64/plugins/xcbglintegrations /opt/dsi-studio/plugins/xcbglintegrations \
    && ln -sfn /opt/qt6/6.5.0/gcc_64/plugins/imageformats /opt/dsi-studio/plugins/imageformats

RUN python3 -m venv /opt/venv
COPY requirements.txt /opt/tract_plotter/requirements.txt
RUN /opt/venv/bin/pip install --no-cache-dir -r /opt/tract_plotter/requirements.txt

ENV TRACT_DATA_ROOT=/opt/tract_plotter/data
COPY data/autotrack_2022 /opt/tract_plotter/data/autotrack_2022
COPY data/autotrack_2026 /opt/tract_plotter/data/autotrack_2026
COPY tract_visualizer.py /opt/tract_plotter/tract_visualizer.py
COPY docker/__init__.py /opt/tract_plotter/docker/__init__.py
COPY docker/container_paths.py /opt/tract_plotter/docker/container_paths.py
COPY docker/entrypoint.sh /opt/tract_plotter/entrypoint.sh
COPY docker/list_tracts.py /opt/tract_plotter/docker/list_tracts.py
COPY docker/render_tracts.py /opt/tract_plotter/docker/render_tracts.py
COPY docker/smoke_render.py /opt/tract_plotter/docker/smoke_render.py
COPY examples/metrics.csv /opt/tract_plotter/examples/metrics.csv
COPY examples/quickstart.py /opt/tract_plotter/examples/quickstart.py
COPY NOTICE LICENSE /opt/tract_plotter/
RUN chmod +x /opt/tract_plotter/entrypoint.sh \
        /opt/tract_plotter/docker/list_tracts.py \
        /opt/tract_plotter/docker/render_tracts.py \
    && ln -s /opt/tract_plotter/docker/list_tracts.py /usr/local/bin/list-tracts \
    && ln -s /opt/tract_plotter/docker/render_tracts.py /usr/local/bin/render-tracts \
    && mkdir -p /work

WORKDIR /work
LABEL org.opencontainers.image.title="tract-plotter" \
      org.opencontainers.image.description="Colored tract screenshots using DSI Studio Hou 2025-05-27" \
      org.opencontainers.image.licenses="CC-BY-NC-SA-4.0 AND CC-BY-SA-4.0 AND CC-BY-4.0" \
      dsi.studio.version="hou-2025-05-27"

ENTRYPOINT ["/opt/tract_plotter/entrypoint.sh"]
CMD ["python", "--version"]
