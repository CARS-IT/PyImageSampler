#!/usr/bin/python
# ----------------------------------------------------------------------------------
# Project: PyImageSampler
# File: image_sampler/tui/messages.py
# ----------------------------------------------------------------------------------
# Purpose:
# This file is used to implement the TUI messages for the image sampler.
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

from textual.message import Message

from image_sampler.utils import PipelineResult

__all__ = ["CopyProgress", "PipelineComplete", "ProcessingStarted", "ScanProgress"]


class ScanProgress(Message):
    """Emitted during scan with current file count."""

    def __init__(self, count: int) -> None:
        self.count = count
        super().__init__()


class ProcessingStarted(Message):
    """Emitted after scan completes, before grouping/copy (so UI can show 'Processing…')."""

    def __init__(self, total_found: int) -> None:
        self.total_found = total_found
        super().__init__()


class CopyProgress(Message):
    """Emitted during copy with current and total."""

    def __init__(self, current: int, total: int) -> None:
        self.current = current
        self.total = total
        super().__init__()


class PipelineComplete(Message):
    """Emitted when pipeline finishes."""

    def __init__(self, result: PipelineResult) -> None:
        self.result = result
        super().__init__()
