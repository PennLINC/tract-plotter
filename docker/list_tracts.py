#!/usr/bin/env python3
"""List tracts, named colors, and colormaps available to tract-plotter.

Usage:

    docker run --rm tract-plotter list-tracts
    docker run --rm tract-plotter list-tracts --colors
    docker run --rm -v "$HOME/my_tracts":/data/my_tracts:ro tract-plotter \
        list-tracts --trk-dir /data/my_tracts

To test an edited copy from a clone without rebuilding:

    docker run --rm -v "$PWD":/work tract-plotter python /work/docker/list_tracts.py
"""

from __future__ import annotations

import argparse
import contextlib
import io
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

# tract_visualizer prints a notice when optional colormaps are absent.
_import_log = io.StringIO()
with contextlib.redirect_stdout(_import_log):
    from tract_visualizer import TractVisualizer  # noqa: E402


def short_name(stem: str) -> str:
    return TractVisualizer._canonical_to_short_name(None, stem)


def print_notice() -> None:
    if os.environ.get("TRACT_PLOTTER_NOTICE_SHOWN"):
        return
    for candidate in (_REPO_ROOT / "NOTICE", Path("/opt/tract_plotter/NOTICE")):
        if candidate.is_file():
            print(candidate.read_text())
            print("-" * 42)
            return


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="List tract names, matplotlib color names, and colormaps."
    )
    parser.add_argument(
        "--atlas",
        choices=("2026", "2022", "both"),
        default="both",
        help="Bundled atlas to list (default: both).",
    )
    parser.add_argument(
        "--trk-dir",
        type=Path,
        help="List this tract folder instead of the bundled atlases.",
    )
    parser.add_argument(
        "--names",
        type=Path,
        help="Tract names spreadsheet (.xlsx or .csv) to show full names from. Use with --atlas 2026, --atlas 2022, or --trk-dir.",
    )
    parser.add_argument(
        "--colors",
        action="store_true",
        help="List matplotlib color names and colormaps, and skip the tract catalog.",
    )
    return parser.parse_args()


def load_aliases(trk_dir: Path) -> dict[str, tuple[str, str]]:
    """Map a file stem to (abbreviation, long name) from the abbreviations file, when present."""
    path = abbreviations_path(trk_dir)
    if path is None:
        return {}
    import pandas as pd

    try:
        table = pd.read_csv(path) if path.lower().endswith(".csv") else pd.read_excel(path)
    except Exception as exc:
        print(f"  (abbreviations file could not be read: {exc})")
        return {}
    if "HCPYA_1065" not in table.columns:
        return {}
    aliases: dict[str, tuple[str, str]] = {}
    for _, row in table.iterrows():
        stem = row["HCPYA_1065"]
        if not isinstance(stem, str) or not stem:
            continue
        abbreviation = row.get("Abbreviation")
        long_name = row.get("Tract_Long_Name")
        aliases[stem] = (
            abbreviation if isinstance(abbreviation, str) else "",
            long_name if isinstance(long_name, str) else "",
        )
    return aliases


def load_full_names(trk_dir: Path, names: Path | None = None) -> dict[str, str]:
    """Map a file stem to its full name from a tract names table with file_stem and full_name."""
    path = str(names) if names is not None else abbreviations_path(trk_dir)
    if path is None:
        return {}
    import pandas as pd

    table = pd.read_csv(path) if path.lower().endswith(".csv") else pd.read_excel(path)
    if not {"file_stem", "full_name"}.issubset(table.columns):
        return {}
    return {
        str(stem): str(name)
        for stem, name in zip(table["file_stem"], table["full_name"])
        if isinstance(stem, str) and isinstance(name, str)
    }


def print_catalog(
    trk_dir: Path, title: str, preferred_fib: str | None, use_aliases: bool = False, names: Path | None = None
) -> None:
    rows = []
    for folder, stem, _file_name in iter_tract_files(trk_dir):
        rows.append((short_name(stem), folder, stem))
    if not rows:
        raise SystemExit(
            f"No .trk.gz or .tt.gz files under {trk_dir}/left_hem, right_hem, or bilateral."
        )

    try:
        fib = find_fib(trk_dir, None, preferred_fib)
        fib_line = fib.name
    except SystemExit as exc:
        fib_line = str(exc)

    full_names = load_full_names(trk_dir, names)
    aliases = load_aliases(trk_dir) if use_aliases and not full_names else {}
    print(title)
    print(f"  directory: {trk_dir}")
    print(f"  template:  {fib_line}")
    print(f"  tracts:    {len(rows)}")

    # With an abbreviations file, names are matched through its columns, not inferred short names.
    if aliases:
        print("  names:     file_stem picks one tract. abbreviation picks both hemispheres.")
        print("             Tract_Long_Name and the other abbreviations columns also work.")
        print()
        header = f"  {'file_stem':<12} {'hemisphere':<12} {'abbreviation':<14} long_name"
        print(header)
        print(f"  {'-' * (len(header) - 2)}")
        for _name, folder, stem in sorted(rows, key=lambda row: (row[2], row[1])):
            abbreviation, long_name = aliases.get(stem, ("", ""))
            print(f"  {stem:<12} {folder:<12} {abbreviation:<14} {long_name}")
        print()
        return

    shared = {}
    for name, _folder, _stem in rows:
        shared[name] = shared.get(name, 0) + 1
    print("  names:     short name or the full file stem")
    print()
    name_width = max([len(full_names.get(stem, "")) for _n, _f, stem in rows] + [len("full_name")])
    header = f"  {'short_name':<16} {'hemisphere':<12} "
    if full_names:
        header += f"{'full_name':<{name_width}}  "
    header += "file_stem"
    print(header)
    print(f"  {'-' * (len(header) - 2)}")
    for name, folder, stem in sorted(rows, key=lambda row: (row[0], row[1], row[2])):
        flag = "  SHARED" if shared[name] > 1 else ""
        full = f"{full_names.get(stem, ''):<{name_width}}  " if full_names else ""
        print(f"  {name:<16} {folder:<12} {full}{stem}{flag}")
    print()
    print("  A short name with no _L or _R, such as ILF, selects both hemispheres.")
    if any(count > 1 for count in shared.values()):
        print("  SHARED means that acronym is used by more than one file.")
        print("  Pass the file stem to draw one of those tracts.")
    print()


def print_colors() -> None:
    import matplotlib.pyplot as plt
    from matplotlib import colors as mcolors

    print("Colormaps")
    print("  Pass one of these names as render-tracts --colormap.")
    print("  With --values-csv, the colormap scales to your numbers.")
    print("  With --tracts and no table, colors are spread evenly across that list.")
    names = sorted(plt.colormaps())
    print("  " + ", ".join(names))
    print()
    print("Color names")
    print("  Pass one name as render-tracts --color, or several as --colors.")
    print("  Hex colors such as #4E79A7 and RGB such as '255 80 40' are also accepted.")
    color_names = sorted(mcolors.CSS4_COLORS)
    print("  " + ", ".join(color_names))
    print()


def main() -> None:
    args = parse_args()
    print_notice()
    if args.colors:
        print_colors()
        return
    if args.names is not None and not args.names.is_file():
        raise SystemExit(f"Names spreadsheet not found: {args.names}")
    if args.names is not None and args.trk_dir is None and args.atlas == "both":
        raise SystemExit("Pass --atlas 2026 or --atlas 2022 with --names.")
    if args.trk_dir is not None:
        if not args.trk_dir.is_dir():
            raise SystemExit(f"Tract folder not found: {args.trk_dir}")
        print_catalog(args.trk_dir, "Your tract folder", None, use_aliases=True, names=args.names)
    else:
        years = ("2026", "2022") if args.atlas == "both" else (args.atlas,)
        for year in years:
            print_catalog(
                atlas_directory(year),
                f"Bundled atlas autotrack_{year}",
                PREFERRED_FIB[year],
                names=args.names,
            )
    print("Named colors and colormaps: add --colors")


if __name__ == "__main__":
    main()
