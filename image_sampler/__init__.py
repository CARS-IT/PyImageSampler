#!/usr/bin/python
# ----------------------------------------------------------------------------------
# Project: PyImageSampler
# File: image_sampler/__init__.py
# ----------------------------------------------------------------------------------
# Purpose:
# This file is used to initialize the image_sampler package.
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

from textual import work
from textual.app import App

from image_sampler.tui import ConfigScreen, CopyProgress, PipelineComplete, ProcessingStarted, ProgressScreen, ResultScreen, ScanProgress
from image_sampler.utils import PipelineResult, run_pipeline

__all__ = ["main"]


class ImageSamplerApp(App[None]):
    """Main Textual TUI application for the image sampler."""

    TITLE = "Image Sampler"
    CSS_PATH = "tui/app.tcss"

    def on_mount(self) -> None:
        self.push_screen(ConfigScreen())

    def run_sampler(
        self,
        source_dir: str,
        output_dir: str,
        n_per_day: int,
        start_time: time,
        end_time: time,
    ) -> None:
        """Switch to progress screen and run the pipeline in a worker thread."""
        self.push_screen(ProgressScreen())
        self._run_pipeline_worker(source_dir, output_dir, n_per_day, start_time, end_time)

    @work(thread=True, exclusive=True, exit_on_error=False)
    def _run_pipeline_worker(
        self,
        source_dir: str,
        output_dir: str,
        n_per_day: int,
        start_time: time,
        end_time: time,
    ) -> PipelineResult:
        """Run pipeline in a thread; post progress and result via messages."""

        def on_scan(n: int) -> None:
            self.post_message(ScanProgress(n))

        def on_scan_complete(total: int) -> None:
            self.post_message(ProcessingStarted(total))

        def on_copy(current: int, total: int) -> None:
            self.post_message(CopyProgress(current, total))

        try:
            result = run_pipeline(
                source_dir,
                output_dir,
                n_per_day,
                start_time,
                end_time,
                on_scan_progress=on_scan,
                on_scan_complete=on_scan_complete,
                on_copy_progress=on_copy,
            )
            self.post_message(PipelineComplete(result))
            return result
        except Exception as e:
            result = PipelineResult(
                copied=0,
                days_with_images=0,
                total_images_found=0,
                errors=[str(e)],
                skipped_no_time=0,
                output_dir=output_dir,
            )
            self.post_message(PipelineComplete(result))
            return result

    def show_result(self, result: PipelineResult) -> None:
        """Replace progress screen with result screen."""
        self.pop_screen()
        self.push_screen(ResultScreen(result=result))

    def on_scan_progress(self, event: ScanProgress) -> None:
        """Forwards the scan progress event to the progress screen if it is visible."""
        if isinstance(self.screen, ProgressScreen):
            self.screen.on_scan_progress(event)

    def on_processing_started(self, event: ProcessingStarted) -> None:
        """Forwards the processing started event to the progress screen if it is visible."""
        if isinstance(self.screen, ProgressScreen):
            self.screen.on_processing_started(event)

    def on_copy_progress(self, event: CopyProgress) -> None:
        """Forwards the copy progress event to the progress screen if it is visible."""
        if isinstance(self.screen, ProgressScreen):
            self.screen.on_copy_progress(event)

    def on_pipeline_complete(self, event: PipelineComplete) -> None:
        """Forwards the pipeline complete event to the progress screen if it is visible."""
        if isinstance(self.screen, ProgressScreen):
            self.screen.on_pipeline_complete(event)


def main() -> None:
    """Run the Textual TUI."""

    app = ImageSamplerApp()
    app.run()


if __name__ == "__main__":
    main()
