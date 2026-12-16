#!/usr/bin/env python3
"""Render tract screenshots from a bundled atlas or from your own tract folder.

The image entrypoint starts the virtual display, so do not override --entrypoint.

Bundled tracts, one built-in color:

    docker run --rm -v "$PWD":/work tract-plotter render-tracts \
        --atlas 2026 --tracts ILF,AF --color steelblue --output-name ilf_af

Bundled tracts, a built-in colormap, and your numbers:

    docker run --rm -v "$PWD":/work tract-plotter render-tracts \
        --atlas 2026 --values-csv /work/my_metrics.csv \
        --values-column metric --colormap viridis --output-name metrics

Your colors on bundled tracts:

    docker run --rm -v "$PWD":/work tract-plotter render-tracts \
        --atlas 2026 --values-csv /work/my_metrics.csv \
        --color-column color --output-name custom_colors

Your tract folder:

    docker run --rm -v "$PWD":/work -v "$HOME/my_tracts":/data/my_tracts:ro \
        tract-plotter render-tracts \
        --trk-dir /data/my_tracts --tracts ILF_L --color steelblue --output-name mine

To test an edited copy from a clone without rebuilding, call
python /work/docker/render_tracts.py instead of render-tracts.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from docker.container_paths import (  # noqa: E402
    PREFERRED_FIB,
    abbreviations_path,
    atlas_directory,
    find_fib,
    iter_tract_files,
)
from tract_visualizer import TractVisualizer  # noqa: E402


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render colored tract screenshots with the tracts and colors you choose.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--atlas",
        choices=("2026", "2022"),
        help="Bundled atlas. 2026 is the ICBM152 adult atlas. 2022 is the HCP1065 atlas.",
    )
    source.add_argument(
        "--trk-dir",
        type=Path,
        help="Folder with left_hem/, right_hem/, and a .fib.gz template.",
    )
    parser.add_argument("--fib", help="DSI Studio .fib.gz template. Default: the one in the tract folder.")
    parser.add_argument(
        "--names",
        type=Path,
        help="Tract names spreadsheet (.xlsx or .csv) for legend names. Default: abbreviations.xlsx in the tract folder.",
    )
    parser.add_argument(
        "--tracts",
        help="Comma-separated tract names. Omit to use every tract in the atlas or every row in the CSV.",
    )
    parser.add_argument("--color", help="One matplotlib color name, hex color, or 'R G B' for every tract.")
    parser.add_argument(
        "--colors",
        help="Comma-separated colors, one per name in --tracts. A name that selects both hemispheres keeps one color.",
    )
    parser.add_argument(
        "--colormap",
        help="Matplotlib colormap, such as viridis or coolwarm. See list-tracts --colors.",
    )
    parser.add_argument("--values-csv", type=Path, help="CSV of tract names and, optionally, values or colors.")
    parser.add_argument("--name-column", default="Tract_Short_Name", help="Tract-name column in the CSV.")
    parser.add_argument("--values-column", help="Numeric column colored with --colormap.")
    parser.add_argument("--color-column", help="Column of hex colors or matplotlib color names.")
    parser.add_argument(
        "--value-range",
        nargs=2,
        type=float,
        metavar=("MIN", "MAX"),
        help="Fix the ends of the colormap, such as -0.5 0.5.",
    )
    parser.add_argument(
        "--center",
        type=float,
        metavar="VALUE",
        help="Give this value the middle color of the colormap, such as 0 to make zero white in coolwarm.",
    )
    parser.add_argument("--colorbar-title", help="Legend title. Default: the value column or colormap name.")
    parser.add_argument(
        "--plot-mode",
        choices=("all_tracts", "iterative"),
        default="all_tracts",
        help="all_tracts (default): one figure. iterative: one image per tract.",
    )
    parser.add_argument(
        "--view",
        choices=("lateral", "medial"),
        help="Draw only this camera. Omit it and all_tracts draws lateral and medial together.",
    )
    parser.add_argument("--no-colorbar", action="store_true", help="Leave out the legend or color bar.")
    parser.add_argument(
        "--separate-colorbar",
        action="store_true",
        help="Save the legend or color bar as its own image (NAME_..._legend.jpg or _colorbar.jpg).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("/work/results"),
        help="Folder for the JPEGs. Default: /work/results, the results folder in your shared folder.",
    )
    parser.add_argument("--output-name", default="tract_render", help="Start of each file name.")
    args = parser.parse_args()
    if args.atlas is None and args.trk_dir is None:
        args.atlas = "2026"
    return args


def split_csv_arg(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


def check_color_choice(args: argparse.Namespace) -> None:
    chosen = [name for name in ("color", "colors", "colormap", "color_column") if getattr(args, name)]
    if len(chosen) > 1:
        raise SystemExit("Choose one of --color, --colors, --colormap, or --color-column.")
    if args.values_column and not args.colormap:
        raise SystemExit("Pass --colormap with --values-column. Example: --colormap viridis")
    if args.colors and not args.tracts:
        raise SystemExit("--colors needs the same number of names in --tracts, in the same order.")
    if args.colors and args.tracts and len(split_csv_arg(args.colors)) != len(split_csv_arg(args.tracts)):
        raise SystemExit("--colors and --tracts must list the same number of items, in the same order.")
    if not chosen:
        raise SystemExit(
            "Choose a color: --color steelblue, --colormap viridis, or --color-column in a CSV. "
            "Names are listed by list-tracts --colors."
        )
    if args.no_colorbar and args.separate_colorbar:
        raise SystemExit("Choose one of --no-colorbar or --separate-colorbar.")
    if args.value_range and not args.values_column:
        raise SystemExit("--value-range applies to --values-column. Pass both, with --colormap.")
    if args.center is not None and not args.values_column:
        raise SystemExit("--center applies to --values-column. Pass both, with --colormap.")
    if args.center is not None and args.value_range:
        raise SystemExit("Choose one of --center or --value-range.")
    if args.colormap and args.values_csv and not args.values_column:
        raise SystemExit("Pass --values-column for the numeric column --colormap should paint.")
    if (args.color_column or args.values_column) and args.values_csv is None:
        raise SystemExit("Pass --values-csv for the table that holds that column.")
    if args.colors and args.values_csv:
        raise SystemExit("Put your colors in the CSV and pass --color-column, or drop the CSV and use --colors.")
    if args.values_csv is not None and not args.values_csv.is_file():
        raise SystemExit(f"CSV not found: {args.values_csv}")
    if args.colormap:
        import matplotlib.pyplot as plt

        if args.colormap not in list(plt.colormaps):
            raise SystemExit(
                f"Unknown colormap '{args.colormap}'. "
                "Run list-tracts --colors to see the names in this image."
            )


def warn_shared_names(viz: TractVisualizer, requested: list[str]) -> None:
    if not viz.abbreviations.empty:
        return
    stems = [stem for _folder, stem, _file_name in iter_tract_files(Path(viz.trk_dir))]
    by_short: dict[str, list[str]] = {}
    for stem in stems:
        by_short.setdefault(viz._canonical_to_short_name(stem), []).append(stem)
    for name in requested:
        if name in stems:
            continue
        hits = by_short.get(name, [])
        if len(hits) > 1:
            print(f"Warning: '{name}' matches {len(hits)} files. All of them will be drawn:")
            for hit in hits:
                print(f"  {hit}")
            print("Pass the file stem to draw one of them.")


def load_table(args: argparse.Namespace):
    import pandas as pd

    table = pd.read_csv(args.values_csv)
    if args.name_column not in table.columns:
        raise SystemExit(
            f"Column '{args.name_column}' is not in {args.values_csv}. "
            f"Columns: {', '.join(table.columns)}"
        )
    for column in (args.values_column, args.color_column):
        if column and column not in table.columns:
            raise SystemExit(
                f"Column '{column}' is not in {args.values_csv}. "
                f"Columns: {', '.join(table.columns)}"
            )
    print(f"Read {len(table)} rows from {args.values_csv}")
    return table


def main() -> None:
    args = parse_args()
    check_color_choice(args)

    if args.trk_dir is not None:
        if not args.trk_dir.is_dir():
            raise SystemExit(f"Tract folder not found: {args.trk_dir}")
        trk_dir = args.trk_dir
        preferred = None
    else:
        trk_dir = atlas_directory(args.atlas)
        preferred = PREFERRED_FIB[args.atlas]
    fib = find_fib(trk_dir, args.fib, preferred)
    print(f"Tracts:   {trk_dir}")
    print(f"Template: {fib}")
    print(f"Output:   {args.output_dir}")

    if args.names is not None and not args.names.is_file():
        raise SystemExit(f"Names spreadsheet not found: {args.names}")
    abbreviations = str(args.names) if args.names is not None else abbreviations_path(trk_dir)
    try:
        viz = TractVisualizer(
            root_dir=str(_REPO_ROOT if (_REPO_ROOT / "tract_visualizer.py").is_file() else Path("/work")),
            trk_dir=str(trk_dir),
            fib_file=str(fib),
            output_dir=str(args.output_dir),
            abbreviations_file=abbreviations,
        )
    except FileNotFoundError as exc:
        raise SystemExit(str(exc)) from exc

    tract_list = split_csv_arg(args.tracts) if args.tracts else None
    if tract_list:
        report = viz.validate_tract_names(tract_list)
        if report["invalid"]:
            joined = ", ".join(report["invalid"])
            raise SystemExit(
                f"No tract file matched: {joined}\n"
                "Run list-tracts (or list-tracts --trk-dir for your own folder) to see valid names."
            )
        warn_shared_names(viz, tract_list)

    call = {
        "plot_mode": args.plot_mode,
        "view": args.view or "lateral",
        # all_tracts draws both cameras only when grid_orientation is omitted.
        # Setting it limits the figure to --view.
        "grid_orientation": "horizontal" if args.plot_mode == "all_tracts" and args.view else None,
        "colorbar": "separate" if args.separate_colorbar else not args.no_colorbar,
        "colorbar_title": args.colorbar_title,
        "output_name": args.output_name,
        "output_dir": str(args.output_dir),
    }
    if args.color_column:
        # tract_df + color_column draws a continuous colorbar; a color list gets a tract-name legend.
        table = load_table(args)
        if tract_list:
            table = table[table[args.name_column].isin(tract_list)]
            if table.empty:
                raise SystemExit(f"None of --tracts is in column '{args.name_column}' of {args.values_csv}.")
        call["tract_list"] = table[args.name_column].astype(str).tolist()
        call["single_color"] = table[args.color_column].astype(str).str.strip().tolist()
    elif args.values_csv is not None and (args.values_column or args.color):
        call["tract_df"] = load_table(args)
        call["tract_name_column"] = args.name_column
        if tract_list:
            call["tract_list"] = tract_list
        if args.values_column:
            call["values_column"] = args.values_column
            call["color_scheme"] = args.colormap
            if args.value_range:
                call["value_range_override"] = tuple(args.value_range)
            if args.center is not None:
                call["colormap_center"] = args.center
        else:
            call["single_color"] = args.color
    else:
        call["tract_list"] = tract_list if tract_list else "all"
        if args.colors:
            call["single_color"] = split_csv_arg(args.colors)
        elif args.color:
            call["single_color"] = args.color
        elif args.colormap:
            call["color_scheme"] = args.colormap

    try:
        viz.visualize_tracts(**call)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    print(f"JPEG files are in {args.output_dir}")


if __name__ == "__main__":
    main()
