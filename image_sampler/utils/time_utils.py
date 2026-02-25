#!/usr/bin/python
# ----------------------------------------------------------------------------------
# Project: PyImageSampler
# File: image_sampler/utils/time_utils.py
# ----------------------------------------------------------------------------------
# Purpose:
# This file is used to implement the time utilities for the image sampler.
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
from datetime import date, datetime, time
from pathlib import Path
from typing import Callable

from PIL import Image

__all__ = ["group_by_date", "filter_by_time_range", "parse_time"]


# EXIF tag id for DateTimeOriginal
EXIF_DATETIME_ORIGINAL = 36867


def _parse_exif_datetime(value: str) -> datetime | None:
    """Parse EXIF datetime string 'YYYY:MM:DD HH:MM:SS' to datetime (naive, local)."""
    try:
        dt = datetime.strptime(value.strip(), "%Y:%m:%d %H:%M:%S")
        return dt
    except ValueError, TypeError:
        return None


def get_capture_time(path: str | Path) -> datetime | None:
    """Gets the capture time for an image: EXIF DateTimeOriginal, else file mtime (local). Returns None if path is not readable or time cannot be determined."""
    path = Path(path)
    if not path.is_file():
        return None

    # Try to get the capture time from the EXIF data first
    try:
        with Image.open(path) as img:
            exif = img.getexif()
            if exif is None:
                raise ValueError("No EXIF")
            for tag_id, value in exif.items():
                if tag_id == EXIF_DATETIME_ORIGINAL and value:
                    parsed = _parse_exif_datetime(str(value))
                    if parsed is not None:
                        return parsed
                    break
    except Exception:
        pass

    # Fallback to the file modification time (local)
    try:
        mtime = os.path.getmtime(path)
        return datetime.fromtimestamp(mtime)
    except OSError:
        return None


def group_by_date(paths: list[Path], get_time: Callable[[Path], datetime | None] = get_capture_time) -> dict[date, list[tuple[Path, datetime]]]:
    """Groups (path, datetime) by calendar date and skips paths with no valid time and returns a dictionary of date groups."""
    groups: dict[date, list[tuple[Path, datetime]]] = {}
    for p in paths:
        dt = get_time(p)
        if dt is None:
            continue
        d = dt.date()
        groups.setdefault(d, []).append((p, dt))
    for d in groups:
        groups[d].sort(key=lambda x: x[1])
    return groups


def time_in_range(t: time, start: time, end: time) -> bool:
    """Returns True if t is within [start, end] (inclusive). No day wrap around is implemented."""
    if start <= end:
        return start <= t <= end
    # e.g. 22:00 - 06:00: wrap not implemented per plan
    return start <= t or t <= end


def filter_by_time_range(items: list[tuple[Path, datetime]], start: time, end: time) -> list[tuple[Path, datetime]]:
    """Keeps only (path, dt) where dt's time-of-day is in [start, end] and returns a list of filtered items."""
    return [(p, dt) for p, dt in items if time_in_range(dt.time(), start, end)]


def parse_time(s: str) -> time | None:
    """Parses 'HH:MM' or 'HH:MM:SS' to time and returns None on failure and supports parsing time strings with or without seconds."""
    s = s.strip()
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            return datetime.strptime(s, fmt).time()
        except ValueError:
            continue
    return None
