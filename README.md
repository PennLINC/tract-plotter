# tract-plotter

Figures of white matter tracts, drawn by DSI Studio inside a Docker container. Pick tracts from the two bundled atlases (2026 ICBM152 adult, 2022 HCP1065) or your own tract files, and color them with one color, a color per tract, or your own values on a colormap.

**User guide: https://OWNER.github.io/REPO/** (source in [`docs/`](docs/index.html)).

```bash
docker pull --platform linux/amd64 ghcr.io/OWNER/REPO:latest
docker tag ghcr.io/OWNER/REPO:latest tract-plotter

docker run --rm tract-plotter list-tracts
docker run --rm -v "$PWD":/work tract-plotter render-tracts --tracts ILF,AF --color steelblue
```

The figure is written to `./results`. To run your own Python script with the library and atlases in the image:

```bash
docker run --rm -v "$PWD":/work tract-plotter python my_plot.py
```

## Repository layout

| Path | Contents |
| --- | --- |
| `tract_visualizer.py` | The `TractVisualizer` class |
| `examples/quickstart.py` | Five worked examples, also inside the image at `/opt/tract_plotter/examples/` |
| `examples/metrics.csv` | Example values table used by the docs |
| `docker/` | Entrypoint, `list-tracts`, `render-tracts`, and a smoke test |
| `data/autotrack_2026`, `data/autotrack_2022` | Bundled atlases (licenses in `NOTICE`) |
| `docs/` | The user guide, served by GitHub Pages |
| `.github/workflows/publish-image.yml` | Builds the image and pushes it to GitHub Container Registry |

## Maintaining the image and docs

Build locally. `--platform linux/amd64` is required on Apple Silicon because the DSI Studio base image is amd64 only.

```bash
docker build --platform linux/amd64 -t tract-plotter .
docker run --rm -v "$PWD":/work tract-plotter python /opt/tract_plotter/docker/smoke_render.py
```

Tract names live in `data/autotrack_<year>/abbreviations.xlsx` (one row per tract file). These spreadsheets set the legend names and are the source of the tract tables on the Atlases page. After editing one, rebuild the tables and the download copies:

```bash
docker run --rm -v "$PWD":/repo tract-plotter python /repo/docs/build_atlas_tables.py
```

Publish:

1. Push this repository to GitHub.
2. Settings → Pages: deploy from branch `main`, folder `/docs`.
3. Actions → Publish container → Run workflow (or publish a GitHub Release). This pushes `ghcr.io/<owner>/<repo>:latest`.
4. On your GitHub profile → Packages → the new package → Package settings, set visibility to Public.
5. Replace `OWNER/REPO` in `docs/getting-started.html`, `docs/examples.html`, and this README.

Outside the container, set `DSI_STUDIO_PATH` to the `dsi_studio` binary. If it is unset, the plotter uses `dsi_studio` on `PATH`, then `/Applications/dsi_studio.app/Contents/MacOS/dsi_studio`. Python packages are listed in `requirements.txt` and `docs/environment.md`.

## Citing

If you use tract-plotter, please cite:

Bagautdinova J, Shafiei G, Luo AC, et al. Anatomical white matter tracts span the cortical hierarchy to support cognitive diversity. *Nature Human Behaviour*. 2026. https://doi.org/10.1038/s41562-026-02559-5

Also cite DSI Studio and the atlas you used; see the [Citing page](docs/citing.html) of the guide.

## License

The tract-plotter code, documentation, and examples are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) (see `LICENSE`), the same license as DSI Studio and the 2026 atlas. You may copy, share, and adapt them for non-commercial purposes, as long as you credit the authors (cite the paper above), link to the license, say if you made changes, and share adapted versions under the same license.

DSI Studio and the bundled atlases keep their own licenses, listed in `NOTICE`. The container may only be used for non-commercial purposes. The 2022 files are derived from Human Connectome Project data and need the WU-Minn acknowledgment.
