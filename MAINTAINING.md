# Maintaining tract-plotter

Notes for building and publishing the image and the user guide. To use tract-plotter, see the [user guide](https://pennlinc.github.io/tract-plotter/).

## Build and test the image locally

`--platform linux/amd64` is required on Apple Silicon because the DSI Studio base image is amd64 only.

```bash
docker build --platform linux/amd64 -t tract-plotter .
docker run --rm -v "$PWD":/work tract-plotter python /opt/tract_plotter/docker/smoke_render.py
```

## Tract names

This section is about changing the names shipped with the image. Users who want different legend names for their own figures do not need it: they pass an edited copy with `--names`, as described in [Change the names in the legend](https://pennlinc.github.io/tract-plotter/atlases.html#change-the-names-in-the-legend).

Tract names live in `data/autotrack_<year>/abbreviations.xlsx` (one row per tract file). These spreadsheets set the legend names and are the source of the tract tables on the Atlases page. After editing one, rebuild the tables and the download copies, then rebuild the image:

```bash
docker run --rm -v "$PWD":/repo tract-plotter python /repo/docs/build_atlas_tables.py
```

## Preview the user guide

```bash
cd docs
python3 -m http.server 8000
```

Then open http://localhost:8000. After changing `docs/_static/site.js`, bump the `?v=` tag in the `<script>` line of every page so browsers load the new file.

## Publish

1. Push to `main` on GitHub.
2. Settings → Pages: deploy from branch `main`, folder `/docs`. The guide is served at https://pennlinc.github.io/tract-plotter/.
3. Actions → Publish container → Run workflow (or publish a GitHub Release). This pushes `ghcr.io/pennlinc/tract-plotter:latest` and a tag with the commit ID.
4. The first time only: on the PennLINC organization page → Packages → tract-plotter → Package settings, set visibility to Public.

## Running outside the container

Set `DSI_STUDIO_PATH` to the `dsi_studio` binary. If it is unset, the plotter uses `dsi_studio` on `PATH`, then `/Applications/dsi_studio.app/Contents/MacOS/dsi_studio`. Python packages are listed in `requirements.txt` and `docs/environment.md`.
