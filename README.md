# tract-plotter

Figures of white matter tracts, drawn by DSI Studio inside a Docker container. Pick tracts from the two bundled atlases (2026 ICBM152 adult, 2022 HCP1065) or your own tract files, and color them with one color, a color per tract, or your own values on a colormap.

## Documentation

**User guide: https://pennlinc.github.io/tract-plotter/**

The user guide covers everything about running the container: installing Docker, choosing tracts, colors and colormaps, layouts and views, legends, using your own tract files, and writing your own Python scripts.

## Quick start

The commands below download the image, list the available tracts, and draw a first figure. For anything beyond this, see the user guide.

```bash
docker pull --platform linux/amd64 ghcr.io/pennlinc/tract-plotter:latest
docker tag ghcr.io/pennlinc/tract-plotter:latest tract-plotter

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
| `data/autotrack_2026`, `data/autotrack_2022` | Bundled atlases and their tract names spreadsheets (licenses in `NOTICE`) |
| `docs/` | The user guide, served by GitHub Pages |
| `.github/workflows/publish-image.yml` | Builds the image and pushes it to GitHub Container Registry |
| `MAINTAINING.md` | How to build, test, and publish the image and the user guide |

## Citing

If you use tract-plotter, please cite:

Bagautdinova J, Shafiei G, Luo AC, et al. Anatomical white matter tracts span the cortical hierarchy to support cognitive diversity. *Nature Human Behaviour*. 2026. https://doi.org/10.1038/s41562-026-02559-5

Also cite DSI Studio and the atlas you used; see the [Citing page](https://pennlinc.github.io/tract-plotter/citing.html) of the user guide.

## License

The tract-plotter code, documentation, and examples are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) (see `LICENSE`), the same license as DSI Studio and the 2026 atlas. You may copy, share, and adapt them for non-commercial purposes, as long as you credit the authors (cite the paper above), link to the license, say if you made changes, and share adapted versions under the same license.

DSI Studio and the bundled atlases keep their own licenses, listed in `NOTICE`. The container may only be used for non-commercial purposes. The 2022 files are derived from Human Connectome Project data and need the WU-Minn acknowledgment.

## Maintainers

To build, test, or publish the image and the user guide, see [MAINTAINING.md](MAINTAINING.md).
