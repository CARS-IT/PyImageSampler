#!/usr/bin/python
# ----------------------------------------------------------------------------------
# Project: PyImageSampler
# File: image_sampler/utils/scanner.py
# ----------------------------------------------------------------------------------
# Purpose:
# This file is used to implement the scanner utility for the image sampler.
# ----------------------------------------------------------------------------------
# Author: Christofanis Skordas
#
# Copyright (c) 2026 GSECARS, The University of Chicago
# Copyright (c) 2026 NSF SEES, Synchrotron Earth and Environmental Science
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
# ----------------------------------------------------------------------------------

import os
from pathlib import Path
from typing import Callable, Iterable

__all__ = ["scan_directory"]


# Default image extensions (lowercase, with leading dot)
DEFAULT_IMAGE_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".tif", ".webp"})


def scan_directory(root: str | Path, extensions: Iterable[str] | None = None, on_progress: Callable[[int], None] | None = None) -> list[Path]:
    """Recursively find all image files under root with given extensions and return a list of absolute Paths to image files."""
    root = Path(root).resolve()
    if not root.is_dir():
        return []

    exts = set(extensions) if extensions is not None else set(DEFAULT_IMAGE_EXTENSIONS)
    exts = {e.lower() if e.startswith(".") else f".{e.lower()}" for e in exts}
    found: list[Path] = []

    for dirpath, _dirnames, filenames in os.walk(root, topdown=True):
        for name in filenames:
            suffix = Path(name).suffix.lower()
            if suffix in exts:
                path = Path(dirpath) / name
                try:
                    if path.is_file():
                        found.append(path.resolve())
                        if on_progress:
                            on_progress(len(found))
                except OSError:
                    continue

    return found
