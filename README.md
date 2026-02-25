# PyImageSampler

A terminal UI application that recursively scans a directory for images, selects a configurable number of images per day within a time range (evenly spaced), and copies them to an output folder.

## Requirements

- **With uv:** [uv](https://docs.astral.sh/uv/) (recommended)
- **Without uv:** Python 3.14 and pip

## Installation

Clone the repository and move into the project directory:

```bash
git clone https://github.com/CARS-IT/PyImageSampler.git
cd PyImageSampler
```

Then follow either **Setup and run (uv)** or **Setup and run (without uv)** below.

## Setup and run (uv)

From the project root (after cloning and `cd PyImageSampler`):

```bash
# Create venv and install dependencies (uses .python-version if present)
uv sync

# Run the app
uv run image-sampler
```

Or run without syncing first (uv will install on demand):

```bash
uv run image-sampler
```

To lock dependencies after changing `pyproject.toml`:

```bash
uv lock
```

## Setup and run (without uv)

From the project root (after cloning and `cd PyImageSampler`):

```bash
# Create a virtual environment (Python 3.14 required)
python3 -m venv .venv

# Activate it (Unix/macOS)
source .venv/bin/activate

# On Windows (Command Prompt): .venv\Scripts\activate.bat
# On Windows (PowerShell):    .venv\Scripts\Activate.ps1

# Install the project and its dependencies in editable mode
pip install -e .

# Run the app
image-sampler
```

To install for production only (non-editable), use `pip install .` instead of `pip install -e .`.

## Usage

1. **Source directory**: Path to the folder to scan recursively for images (e.g. `.jpg`, `.png`, `.gif`, etc.).
2. **Output directory**: Where to copy selected images (default: `./sampled_output`). Files are named with a date and time prefix to avoid collisions (e.g. `2025-02-24_09-12-34_photo.jpg`).
3. **Images per day**: How many images to pick per calendar day (e.g. 5).
4. **Time range**: Start and end time of day (e.g. 09:00–17:00). Only images whose capture time falls within this range are considered; then N are chosen evenly across the range.

Image time is taken from EXIF `DateTimeOriginal` when available, otherwise from the file modification time. All times are interpreted in the local timezone.

## Contributing

All contributions to the PyImageSampler project are welcome! Here are some ways you can help:
- Report a bug by opening an [issue](https://github.com/CARS-IT/PyImageSampler/issues).
- Add new features, fix bugs or improve documentation by submitting a [pull request](https://github.com/CARS-IT/PyImageSampler/pulls).

Please adhere to the [GitHub flow](https://docs.github.com/en/get-started/quickstart/github-flow) model when making your contributions! This means creating a new branch for each feature of bug fix, and submitting your changes as a pull request against the main branch. If you're not sure how to contribute, please open an issue and we'll be happy to help you out.

By contributing to the PyImageSampler project, you agree that your contributions will be licensed under the MIT License.

## License

PyImageSampler is distributed under the MIT License. You should have received a [copy](LICENSE) of the MIT License along with this program. If not, see https://mit-license.org/ for additional details.