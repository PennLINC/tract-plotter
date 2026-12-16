#!/usr/bin/env python3
"""Render one tract to confirm DSI Studio screen capture works.

The 2026 atlas is baked into the image. A checkout copy under data/ is used
when that directory exists. The image is written to results/container_smoke
in the current folder.

    docker run --rm -v "$PWD":/work tract-plotter python /opt/tract_plotter/docker/smoke_render.py
"""

import os
import sys

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from tract_visualizer import TractVisualizer, resolve_atlas_dir

trk_dir = resolve_atlas_dir(_REPO_ROOT, "autotrack_2026")
fib_file = os.path.join(trk_dir, "ICBM152_adult.fib.gz")
output_dir = os.path.join(os.getcwd(), "results", "container_smoke")

if not os.path.isfile(fib_file):
    raise SystemExit(f"FIB file not found: {fib_file}")

print(f"Data: {trk_dir}")
print(f"Output: {output_dir}")

viz = TractVisualizer(
    root_dir=_REPO_ROOT,
    trk_dir=trk_dir,
    fib_file=fib_file,
    output_dir=output_dir,
)
viz.visualize_tracts(
    tract_list=["ILF_L"],
    single_color="steelblue",
    output_name="smoke_ilf",
    colorbar=False,
)

images = [name for name in os.listdir(output_dir) if name.endswith(".jpg")]
if not images:
    raise SystemExit(f"Smoke test failed: no image in {output_dir}")
print(f"Smoke test passed: {os.path.join(output_dir, images[0])}")
