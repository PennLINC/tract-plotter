# Environment

The supported way to run the plotter is the container, which already contains DSI Studio Hou compiled on 2025-05-27 and the `autotrack_2022` and `autotrack_2026` atlas folders. That image is Ubuntu 20.04, so the container uses its Python 3.8. `requirements.txt` is pinned to releases that install on Python 3.8. Author credits and licenses for the bundled atlases are in `NOTICE`.

- Image: `tract-plotter`
- Build: `docker build --platform linux/amd64 -t tract-plotter .`
- Run: `docker run --rm -v "$PWD":/work tract-plotter python examples/quickstart.py`
- User guide (own tracts and colors): [`docs/index.html`](index.html)

A local virtualenv can import the Python code, and it does not include DSI Studio:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Set `DSI_STUDIO_PATH` to a local DSI Studio binary when you are not using the container.

## Packages

| Package | Why | Used in |
|---------|-----|---------|
| numpy | Tract values and color scaling | tract_visualizer.py |
| pandas | Metric tables and abbreviation files | tract_visualizer.py, examples/quickstart.py |
| matplotlib | Colormaps and colorbars | tract_visualizer.py |
| seaborn | Extra colormaps (such as mako) for your own scripts | your own scripts |
| pillow | Resize DSI Studio screenshots to 1024x800 | tract_visualizer.py |
| openpyxl | Read abbreviation workbooks (.xlsx) | tract_visualizer.py |
