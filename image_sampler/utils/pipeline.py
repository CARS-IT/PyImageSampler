#!/usr/bin/python
# ----------------------------------------------------------------------------------
# Project: PyImageSampler
# File: image_sampler/pipeline.py
# ----------------------------------------------------------------------------------
# Purpose:
# This file is used to implement the pipeline for the image sampler.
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

from dataclasses import dataclass
from datetime import date, datetime, time
from pathlib import Path
from typing import Callable

from image_sampler.utils.copier import copy_selected
from image_sampler.utils.scanner import scan_directory
from image_sampler.utils.selector import select_per_day
from image_sampler.utils.time_utils import filter_by_time_range, group_by_date

__all__ = ["PipelineResult", "run_pipeline"]


@dataclass
class PipelineResult:
    """Result of a full pipeline run."""

    copied: int
    days_with_images: int
    total_images_found: int
    errors: list[str]
    skipped_no_time: int
    output_dir: str = ""


def run_pipeline(
    source_dir: str | Path,
    output_dir: str | Path,
    n_per_day: int,
    start_time: time,
    end_time: time,
    on_scan_progress: Callable[[int], None] | None = None,
    on_scan_complete: Callable[[int], None] | None = None,
    on_copy_progress: Callable[[int, int], None] | None = None,
) -> PipelineResult:
    """Runs the full pipeline: scan, group by date, filter by time, select evenly, copy and returns a PipelineResult with counts and any errors. Days with no images in range are skipped."""
    source_dir = Path(source_dir).resolve()
    output_dir = Path(output_dir).resolve()

    if not source_dir.is_dir():
        return PipelineResult(
            copied=0,
            days_with_images=0,
            total_images_found=0,
            errors=[f"Source is not a directory: {source_dir}"],
            skipped_no_time=0,
            output_dir=str(output_dir),
        )

    paths = scan_directory(source_dir, on_progress=on_scan_progress)
    total = len(paths)
    if on_scan_complete:
        on_scan_complete(total)
    by_date = group_by_date(paths)
    skipped_no_time = total - sum(len(items) for items in by_date.values())

    # Filter each day by time range and drop empty days
    by_date_filtered: dict[date, list[tuple[Path, datetime]]] = {}
    for d, items in by_date.items():
        filtered = filter_by_time_range(items, start_time, end_time)
        if filtered:
            by_date_filtered[d] = filtered

    selected = select_per_day(by_date_filtered, n_per_day, start_time, end_time)
    copied, errors = copy_selected(selected, output_dir, on_progress=on_copy_progress)

    return PipelineResult(
        copied=copied,
        days_with_images=len(by_date_filtered),
        total_images_found=total,
        errors=errors,
        skipped_no_time=skipped_no_time,
        output_dir=str(output_dir),
    )
