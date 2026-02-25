#!/usr/bin/python
# ----------------------------------------------------------------------------------
# Project: PyImageSampler
# File: image_sampler/tui/screens.py
# ----------------------------------------------------------------------------------
# Purpose:
# This file is used to implement the TUI screens for the image sampler.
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

from datetime import time
from typing import Protocol, cast

from textual.app import ComposeResult
from textual.containers import Center, Horizontal, Vertical, VerticalScroll
from textual.screen import Screen
from textual.widgets import Button, Footer, Input, Label, Log, ProgressBar, Static

from image_sampler.tui.messages import CopyProgress, PipelineComplete, ProcessingStarted, ScanProgress
from image_sampler.utils import PipelineResult, parse_time

# Default form values
DEFAULT_OUTPUT_DIR = "./sampled_output"
DEFAULT_IMAGES_PER_DAY = 5
DEFAULT_START_TIME = "09:00"
DEFAULT_END_TIME = "17:00"


class ImageSamplerApp(Protocol):
    """Protocol for the main app methods used by screens (avoids circular imports)."""

    def run_sampler(self, source_dir: str, output_dir: str, n_per_day: int, start_time: time, end_time: time) -> None: ...
    def show_result(self, result: PipelineResult) -> None: ...


def _parse_images_per_day(value: str) -> int | None:
    """Parse images-per-day input; return None if invalid."""
    if not value.strip():
        return DEFAULT_IMAGES_PER_DAY
    try:
        n = int(value.strip())
        return n if n >= 1 else None
    except ValueError:
        return None


def _parse_time_input(value: str, default: str) -> time | None:
    """Parse time string; return None if invalid."""
    s = value.strip() or default
    return parse_time(s)


class ConfigScreen(Screen):
    """Configuration form: source dir, output dir, images/day, time range."""

    BINDINGS = [("q", "quit", "Quit")]

    def __init__(
        self,
        source_dir: str = "",
        output_dir: str = DEFAULT_OUTPUT_DIR,
        images_per_day: int = DEFAULT_IMAGES_PER_DAY,
        start_time: str = DEFAULT_START_TIME,
        end_time: str = DEFAULT_END_TIME,
        **kwargs,
    ) -> None:
        self._source_dir = source_dir
        self._output_dir = output_dir
        self._images_per_day = images_per_day
        self._start_time = start_time
        self._end_time = end_time
        super().__init__(**kwargs)

    def compose(self) -> ComposeResult:
        yield VerticalScroll(
            Vertical(
                Static("[bold]Image Sampler[/bold]\n", id="title"),
                Label("Source directory (recursively scanned):"),
                Input(
                    value=self._source_dir,
                    placeholder="/path/to/images",
                    id="source_dir",
                ),
                Label("Output directory:"),
                Input(
                    value=self._output_dir,
                    placeholder=DEFAULT_OUTPUT_DIR,
                    id="output_dir",
                ),
                Label("Images per day:"),
                Input(
                    value=str(self._images_per_day),
                    placeholder=str(DEFAULT_IMAGES_PER_DAY),
                    id="images_per_day",
                ),
                Label("Time range (HH:MM or HH:MM:SS) — only images within this time are considered:"),
                Label("Start time:"),
                Input(
                    value=self._start_time,
                    placeholder=DEFAULT_START_TIME,
                    id="start_time",
                ),
                Label("End time:"),
                Input(
                    value=self._end_time,
                    placeholder=DEFAULT_END_TIME,
                    id="end_time",
                ),
                Center(
                    Button("Run", variant="primary", id="run_btn"),
                ),
                id="form_container",
            ),
            id="config_scroll",
        )
        yield Footer()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "run_btn":
            self._on_run()

    def _on_run(self) -> None:
        source = self.query_one("#source_dir", Input).value.strip()
        output = self.query_one("#output_dir", Input).value.strip() or DEFAULT_OUTPUT_DIR
        n = _parse_images_per_day(self.query_one("#images_per_day", Input).value)
        start_t = _parse_time_input(
            self.query_one("#start_time", Input).value,
            DEFAULT_START_TIME,
        )
        end_t = _parse_time_input(
            self.query_one("#end_time", Input).value,
            DEFAULT_END_TIME,
        )

        if not source:
            self.notify("Please enter a source directory.", severity="error")
            return
        if n is None:
            self.notify("Images per day must be a positive number.", severity="error")
            return
        if start_t is None:
            self.notify("Invalid start time. Use HH:MM or HH:MM:SS.", severity="error")
            return
        if end_t is None:
            self.notify("Invalid end time. Use HH:MM or HH:MM:SS.", severity="error")
            return

        app: ImageSamplerApp = cast(ImageSamplerApp, self.app)
        app.run_sampler(source, output, n, start_t, end_t)


class ProgressScreen(Screen):
    """Shows progress during scan and copy."""

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static("Scanning…", id="status"),
            ProgressBar(id="progress", show_eta=False),
            Static("", id="detail"),
            Log(id="progress_log", highlight=True),
            id="progress_container",
        )
        yield Footer()

    def _progress_bar(self) -> ProgressBar:
        return self.query_one("#progress", ProgressBar)

    def set_status(self, text: str) -> None:
        self.query_one("#status", Static).update(text)

    def set_progress(self, progress: float, total: int | None = None) -> None:
        bar = self._progress_bar()
        if total is not None and total > 0:
            bar.update(progress=progress, total=total)
        else:
            bar.update(progress=progress if progress is not None else 0, total=100)

    def set_indeterminate(self) -> None:
        self._progress_bar().update(progress=0, total=100)

    def set_detail(self, text: str) -> None:
        self.query_one("#detail", Static).update(text)

    def write_log(self, text: str) -> None:
        self.query_one("#progress_log", Log).write_line(text)

    def on_scan_progress(self, event: ScanProgress) -> None:
        self.set_status("Scanning…")
        self.set_detail(f"Found {event.count} images so far.")
        self.set_indeterminate()

    def on_processing_started(self, event: ProcessingStarted) -> None:
        self.set_status("Processing…")
        self.set_detail(f"Grouping {event.total_found} images by date and preparing to copy…")
        self.set_indeterminate()

    def on_copy_progress(self, event: CopyProgress) -> None:
        self.set_status("Copying…")
        self.set_detail(f"Copied {event.current} of {event.total} images.")
        if event.total > 0:
            self.set_progress(event.current, event.total)

    def on_pipeline_complete(self, event: PipelineComplete) -> None:
        r = event.result
        self.set_status("Done.")
        self.set_progress(r.copied, max(r.copied, 1))
        self.set_detail(
            f"Copied {r.copied} images from {r.days_with_images} days. Total images found: {r.total_images_found}. Skipped (no time): {r.skipped_no_time}."
        )
        for err in r.errors:
            self.write_log(f"[red]{err}[/red]")
        app: ImageSamplerApp = cast(ImageSamplerApp, self.app)
        app.show_result(event.result)


class ResultScreen(Screen):
    """Summary and Run again / Quit."""

    BINDINGS = [("q", "quit", "Quit"), ("r", "run_again", "Run again")]

    def __init__(self, result: PipelineResult | None = None, **kwargs) -> None:
        self._result = result
        super().__init__(**kwargs)

    def compose(self) -> ComposeResult:
        yield VerticalScroll(
            Vertical(
                Static("[bold]Result[/bold]\n", id="result_title"),
                Static("", id="result_summary"),
                Static("", id="result_errors"),
                Center(
                    Horizontal(
                        Button("Run again", variant="primary", id="run_again_btn"),
                        Button("Quit", id="quit_btn"),
                    ),
                ),
                id="result_container",
            ),
        )
        yield Footer()

    def on_mount(self) -> None:
        if self._result is not None:
            self._show_result(self._result)

    def _show_result(self, r: PipelineResult) -> None:
        out = r.output_dir or "(not set)"
        self.query_one("#result_summary", Static).update(
            f"Copied [bold]{r.copied}[/bold] images from [bold]{r.days_with_images}[/bold] days to:\n{out}\n\n"
            f"Total images found: {r.total_images_found}. Skipped (no date/time): {r.skipped_no_time}.\n"
        )
        errors_widget = self.query_one("#result_errors", Static)
        if r.errors:
            errors_widget.update("[red]Errors:[/red]\n" + "\n".join(r.errors))
        else:
            errors_widget.update("")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "run_again_btn":
            self.action_run_again()
        elif event.button.id == "quit_btn":
            self.app.exit()

    def action_run_again(self) -> None:
        self.app.pop_screen()
