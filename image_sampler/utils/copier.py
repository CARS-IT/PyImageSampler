#!/usr/bin/python
# ----------------------------------------------------------------------------------
# Project: PyImageSampler
# File: image_sampler/utils/copier.py
# ----------------------------------------------------------------------------------
# Purpose:
# This file is used to implement the copier utility for the image sampler.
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

import shutil
from datetime import datetime
from pathlib import Path
from typing import Callable

__all__ = ["copy_selected"]


def _safe_filename(dt: datetime, original_name: str) -> str:
    """Build unique filename: YYYY-MM-DD_HH-MM-SS_originalname."""
    prefix = dt.strftime("%Y-%m-%d_%H-%M-%S")
    return f"{prefix}_{original_name}"


def copy_selected(
    selected: list[tuple[Path, datetime]], output_dir: str | Path, on_progress: Callable[[int, int], None] | None = None
) -> tuple[int, list[str]]:
    """Copy each (path, datetime) to output_dir with date+time prefix. Preserves mtime via copy2.

    Returns (copied_count, list of error messages). Creates output_dir if needed.
    """
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    copied = 0
    errors: list[str] = []

    for i, (src, dt) in enumerate(selected):
        try:
            name = _safe_filename(dt, src.name)
            dest = output_dir / name
            # Avoid overwriting: if exists, append a suffix
            if dest.exists():
                stem = dest.stem
                suffix = dest.suffix
                n = 1
                while dest.exists():
                    dest = output_dir / f"{stem}_{n}{suffix}"
                    n += 1
            shutil.copy2(src, dest)
            copied += 1
            if on_progress:
                on_progress(copied, len(selected))
        except OSError as e:
            errors.append(f"{src}: {e}")

    return copied, errors
