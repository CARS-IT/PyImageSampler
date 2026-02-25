#!/usr/bin/python
# ----------------------------------------------------------------------------------
# Project: PyImageSampler
# File: image_sampler/utils/selector.py
# ----------------------------------------------------------------------------------
# Purpose:
# This file is used to implement the selector utility for the image sampler.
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

from datetime import date, datetime, time
from pathlib import Path

__all__ = ["select_per_day"]


def _time_to_seconds(t: time) -> float:
    """Converts time to seconds since midnight for arithmetic operations."""
    return t.hour * 3600 + t.minute * 60 + t.second + t.microsecond / 1_000_000


def _closest_index_to_target(items: list[tuple[Path, datetime]], target_seconds: float, chosen: set[int]) -> int | None:
    """Returns the index of the item whose time-of-day is closest to target_seconds, not in chosen."""
    best_idx: int | None = None
    best_diff: float = float("inf")
    for i, (_path, dt) in enumerate(items):
        if i in chosen:
            continue
        item_seconds = _time_to_seconds(dt.time())
        diff = abs(item_seconds - target_seconds)
        if diff < best_diff:
            best_diff = diff
            best_idx = i
    return best_idx


def select_evenly(items: list[tuple[Path, datetime]], n: int, start: time, end: time) -> list[tuple[Path, datetime]]:
    """Selects up to n images from items (path, dt) evenly spaced in [start, end]."""
    if n <= 0 or not items:
        return []

    start_sec = _time_to_seconds(start)
    end_sec = _time_to_seconds(end)
    span = end_sec - start_sec
    if span <= 0:
        return []

    # N target times evenly spaced in [start, end]
    if n == 1:
        target_seconds_list = [start_sec + span / 2]
    else:
        target_seconds_list = [start_sec + span * i / (n - 1) for i in range(n)]

    chosen: set[int] = set()
    result: list[tuple[Path, datetime]] = []
    for target_sec in target_seconds_list:
        idx = _closest_index_to_target(items, target_sec, chosen)
        if idx is not None:
            chosen.add(idx)
            result.append(items[idx])
    return result


def select_per_day(by_date: dict[date, list[tuple[Path, datetime]]], n_per_day: int, start: time, end: time) -> list[tuple[Path, datetime]]:
    """For each date in by_date, select up to n_per_day images evenly in [start, end] and returns a flat list of selected items."""
    result: list[tuple[Path, datetime]] = []
    for d in sorted(by_date.keys()):
        items = by_date[d]
        selected = select_evenly(items, n_per_day, start, end)
        result.extend(selected)
    return result
