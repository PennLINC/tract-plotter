"""Atlas and template paths shared by the container commands."""

from __future__ import annotations

import os
from pathlib import Path

ATLAS_FOLDERS = {
    "2026": "autotrack_2026",
    "2022": "autotrack_2022",
}
PREFERRED_FIB = {
    "2026": "ICBM152_adult.fib.gz",
    "2022": "HCP1065.1mm.fib.gz",
}
TRACT_EXTENSIONS = (".trk.gz", ".tt.gz")


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def data_root() -> Path:
    """Directory that holds autotrack_2022 and autotrack_2026.

    The container sets TRACT_DATA_ROOT. A checkout falls back to data/.
    """
    env = os.environ.get("TRACT_DATA_ROOT")
    if env and Path(env).is_dir():
        return Path(env)
    image = Path("/opt/tract_plotter/data")
    if image.is_dir():
        return image
    return repo_root() / "data"


def atlas_directory(which: str) -> Path:
    folder = ATLAS_FOLDERS[which]
    path = data_root() / folder
    if not path.is_dir():
        raise SystemExit(
            f"Atlas {folder} was not found at {path}. "
            "Pass --trk-dir to use tract files from outside the image."
        )
    return path


def abbreviations_path(trk_dir: Path) -> str | None:
    for name in ("abbreviations.xlsx", "abbreviations.csv"):
        candidate = trk_dir / name
        if candidate.is_file():
            return str(candidate)
    return None


def find_fib(trk_dir: Path, explicit: str | None, preferred: str | None) -> Path:
    if explicit:
        path = Path(explicit)
        if not path.is_file():
            raise SystemExit(f"Template not found: {path}")
        return path
    if preferred:
        candidate = trk_dir / preferred
        if candidate.is_file():
            return candidate
    found = sorted(trk_dir.glob("*.fib.gz"))
    if len(found) == 1:
        return found[0]
    if not found:
        raise SystemExit(
            f"No .fib.gz template in {trk_dir}. "
            "Put the DSI Studio template next to left_hem/ and pass it with --fib if the name differs."
        )
    names = ", ".join(path.name for path in found)
    raise SystemExit(f"Several templates in {trk_dir}: {names}. Pass --fib to choose one.")


def iter_tract_files(trk_dir: Path):
    """Yield (folder, file stem, file name) for tract files under trk_dir."""
    for folder in ("left_hem", "right_hem", "bilateral"):
        directory = trk_dir / folder
        if not directory.is_dir():
            continue
        for path in sorted(directory.iterdir()):
            if not path.is_file():
                continue
            for extension in TRACT_EXTENSIONS:
                if path.name.endswith(extension):
                    yield folder, path.name[: -len(extension)], path.name
                    break
